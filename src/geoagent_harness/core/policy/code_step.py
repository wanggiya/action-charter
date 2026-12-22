"""Policy for exact human review of a proposed code step."""
from collections.abc import Mapping
from datetime import datetime, timedelta
from hmac import compare_digest
from pathlib import Path
import re

from pydantic import ValidationError

from geoagent_harness.contracts.code_step import CodeRowCountCondition, CodeStep
from geoagent_harness.contracts.graph import ancestors, plan_dependencies, plan_topological_order
from geoagent_harness.contracts.planning import WorkflowPlan
from geoagent_harness.core.policy.approvals.service import (
    ApprovalError, _record_plan_decision, load_approval, plan_sha256, verify_approval,
)
from geoagent_harness.core.policy.write_policy import StaleWriteAuthorization, WritePolicyError, check, ticket
from geoagent_harness.platform.storage.protected_sources import protected_source_digest
from geoagent_harness.platform.execution_services import execution_services
from geoagent_harness.platform.workspace import runtime_store_path

CODE_STEP_SKILL = 'sandbox_python_step'


class CodeStepPolicyError(ValueError):
    pass


class CodeApprovalExpired(CodeStepPolicyError):
    """An otherwise matching approval has lost its execution authority."""


def check_code_review_binding(step: CodeStep, *, recorded_review_sha256: str | None) -> None:
    if (not isinstance(recorded_review_sha256, str)
            or not re.fullmatch(r'[a-f0-9]{64}', recorded_review_sha256)
            or not compare_digest(step.review_sha256(), recorded_review_sha256)):
        raise CodeStepPolicyError('Exact code step review digest required')


def code_step_from_plan(plan: WorkflowPlan, step_id: str) -> CodeStep:
    matches = [step for step in plan.steps if step.step_id == step_id]
    if len(matches) != 1:
        raise CodeStepPolicyError('An exact code step must be present in this plan')
    step = matches[0]
    if (step.skill != CODE_STEP_SKILL or not step.requires_approval or not step.validation_required
            or set(step.arguments) not in ({'proposal'}, {'proposal', 'run_if'})):
        raise CodeStepPolicyError('The plan step must declare code review and output validation')
    try:
        proposal = CodeStep.model_validate(step.arguments['proposal'])
        if 'run_if' in step.arguments:
            CodeRowCountCondition.model_validate(step.arguments['run_if'])
    except ValidationError as error:
        raise CodeStepPolicyError('Invalid code step proposal') from error
    return proposal


def code_branch_conditions(plan: WorkflowPlan):
    dependencies = plan_dependencies(plan)
    branches = {}
    for step in plan.steps:
        if step.skill != CODE_STEP_SKILL or 'run_if' not in step.arguments:
            continue
        condition = CodeRowCountCondition.model_validate(step.arguments['run_if'])
        if condition.source_step not in ancestors(step.step_id, dependencies):
            raise CodeStepPolicyError('Conditional code step must reference an upstream dependency')
        upstream = code_step_from_plan(plan, condition.source_step)
        if not any(item.name == condition.artifact for item in upstream.outputs):
            raise CodeStepPolicyError('Conditional code step needs a declared upstream CSV')
        branches[step.step_id] = condition
    return branches


def validate_code_artifact_inputs(plan: WorkflowPlan, step_id: str, proposal: CodeStep):
    if not proposal.artifact_inputs:
        return
    upstream_ids = ancestors(step_id, plan_dependencies(plan))
    for reference in proposal.artifact_inputs:
        if reference.source_step not in upstream_ids:
            raise CodeStepPolicyError('Artifact inputs must name a declared upstream dependency')
        producer = code_step_from_plan(plan, reference.source_step)
        if producer.artifact_inputs or not any(item.name == reference.name for item in producer.outputs):
            raise CodeStepPolicyError('Use a declared upstream CSV with direct staged-source lineage')


def _scoped_code_step(plan, step_id, *, project_root, allowed_image, available_inputs):
    proposal = code_step_from_plan(plan, step_id)
    validate_code_artifact_inputs(plan, step_id, proposal)
    if proposal.image != allowed_image:
        raise CodeStepPolicyError('Code worker image is not admitted')
    for item in proposal.inputs:
        if available_inputs.get(item.path) != item.sha256:
            raise CodeStepPolicyError('Code input is outside scope or its identity changed')
        if item.path.lower().endswith('.csv') and protected_source_digest(project_root, item.path) is not None:
            raise CodeStepPolicyError('Protected CSV cannot be passed to a code step')
    return proposal


def issue_code_step_approval(
    plan: WorkflowPlan, step_id: str, *, project_root: Path,
    confirmed_plan_sha256: str, confirmed_review_sha256: str,
    approver: str, reason: str, allowed_image: str, available_inputs: Mapping[str, str],
):
    """Trusted human-review entry point. It never dispatches a step."""
    plan = plan.model_copy(deep=True)
    if (not isinstance(confirmed_plan_sha256, str)
            or confirmed_plan_sha256 != plan_sha256(plan)):
        raise CodeStepPolicyError('Exact reviewed workflow digest required')
    try:
        plan_topological_order(plan)
        code_branch_conditions(plan)
    except ValueError as error:
        raise CodeStepPolicyError(str(error)) from error
    proposal = _scoped_code_step(plan, step_id, project_root=project_root,
                                 allowed_image=allowed_image, available_inputs=available_inputs)
    check_code_review_binding(proposal, recorded_review_sha256=confirmed_review_sha256)
    if not approver.strip() or not reason.strip():
        raise CodeStepPolicyError('Human review requires an approver and a reason')
    try:
        captured = ticket(project_root)
        if captured is None:
            raise CodeStepPolicyError('Code review requires a current write-policy session')
        now = execution_services().clock.now()
        return _record_plan_decision(
            plan=plan, step_ids=[step_id], decision='approved', approver=approver, reason=reason,
            approval_root=runtime_store_path(project_root, 'approvals'), policy_root=project_root,
            policy_ticket=captured, active_now=now, expires_at=now + timedelta(minutes=30),
        )
    except (ApprovalError, WritePolicyError) as error:
        raise CodeStepPolicyError(str(error)) from error


def verify_code_step_approval(
    plan: WorkflowPlan, step_id: str, *, project_root: Path, approval_id: str,
    allowed_image: str, available_inputs: Mapping[str, str], now: datetime | None = None,
) -> CodeStep:
    proposal = _scoped_code_step(plan, step_id, project_root=project_root,
                                 allowed_image=allowed_image, available_inputs=available_inputs)
    if not isinstance(approval_id, str) or not re.fullmatch(r'approval-[0-9]{8}t[0-9]{6}z-[a-f0-9]{8}', approval_id):
        raise CodeStepPolicyError('A valid stored approval ID is required')
    directory = runtime_store_path(project_root, 'approvals')
    try:
        approval = load_approval(path=directory / f'{approval_id}.json', approval_root=directory)
        if approval.approval_id != approval_id:
            raise CodeStepPolicyError('Stored approval identity changed')
        if approval.expires_at is None or approval.expires_at.utcoffset() is None:
            raise CodeStepPolicyError('Code execution requires a timezone-aware approval expiry')
        result = verify_approval(approval=approval, plan=plan, required_step_ids=[step_id], now=now)
        if not result.approved:
            if result.reason == 'approval has expired' and step_id in approval.step_ids:
                raise CodeApprovalExpired(result.reason)
            raise CodeStepPolicyError(result.reason)
        if check(project_root, approval) is None:
            raise CodeStepPolicyError('Code execution requires a current session-bound approval')
    except StaleWriteAuthorization as error:
        raise CodeApprovalExpired(str(error)) from error
    except (ApprovalError, WritePolicyError) as error:
        raise CodeStepPolicyError(str(error)) from error
    return proposal
