"""Deterministic continuation of reviewed Python dependencies in one workspace."""
from collections.abc import Mapping
from pathlib import Path

from geoagent_harness.contracts.graph import plan_dependencies, plan_topological_order
from geoagent_harness.contracts.planning import WorkflowPlan
from geoagent_harness.core.policy.code_step import CodeStepPolicyError, code_branch_conditions, code_step_from_plan
from geoagent_harness.task_actions.code_dispatch import execute_approved_code_step
from geoagent_harness.task_actions.code_resume import assess_code_resume, execution_evidence_exists
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore

_VERIFIED = {'skip_verified', 'completed_approval_expired'}


def assess_code_workflow(plan: WorkflowPlan, *, project_root: Path, run_id: str,
                         approvals: Mapping[str, str], allowed_image: str):
    """Return the verified prefix and first boundary without executing any step."""
    plan = plan.model_copy(deep=True)
    approvals = dict(approvals)
    order = plan_topological_order(plan)
    dependencies = plan_dependencies(plan)
    branches = code_branch_conditions(plan)
    if not approvals.keys() <= set(order):
        raise CodeStepPolicyError('An approval refers to an unknown workflow step')
    for step_id in order:
        code_step_from_plan(plan, step_id)
    store = RunWorkspaceStore(project_root)
    store.load(run_id)
    verified = []
    verified_rows = {}
    skipped = {}
    disposition = 'completed'
    next_step = None
    for step_id in order:
        reason = None
        if any(parent in skipped for parent in dependencies[step_id]):
            reason = 'upstream_step_skipped'
        elif step_id in branches:
            condition = branches[step_id]
            if condition.source_step in skipped:
                reason = 'condition_source_skipped'
            else:
                count = verified_rows[condition.source_step][condition.artifact]
                met = count >= condition.row_count if condition.comparison == 'at_least' else count < condition.row_count
                if not met:
                    reason = 'row_count_condition_false'
        if reason is not None:
            if execution_evidence_exists(store.directory / run_id, step_id):
                disposition, next_step = 'manual_review_required', step_id
                break
            skipped[step_id] = reason
            continue
        approval_id = approvals.get(step_id)
        if approval_id is None:
            disposition = ('manual_review_required' if execution_evidence_exists(store.directory / run_id, step_id)
                           else 'awaiting_approval')
        else:
            result = assess_code_resume(plan, step_id, project_root=project_root, run_id=run_id,
                                        approval_id=approval_id, allowed_image=allowed_image)
            disposition = result['disposition']
            if disposition in _VERIFIED:
                verified.append(step_id)
                verified_rows[step_id] = result['verified_csv_rows']
                disposition = 'completed'
                continue
        next_step = step_id
        break
    return {'run_id': run_id, 'verified_step_ids': verified, 'next_step_id': next_step,
            'disposition': disposition, 'skipped_steps': skipped,
            'verified_csv_rows': verified_rows, 'execution_performed': False}


def continue_code_workflow(plan: WorkflowPlan, *, project_root: Path, run_id: str,
                           approvals: Mapping[str, str], allowed_image: str, expected_step_id: str):
    """Execute exactly the requested next step after checking the verified prefix."""
    plan = plan.model_copy(deep=True)
    approvals = dict(approvals)
    scope = dict(project_root=project_root, run_id=run_id, allowed_image=allowed_image)
    assessment = assess_code_workflow(plan, approvals=approvals, **scope)
    if assessment['disposition'] != 'ready_to_start' or assessment['next_step_id'] != expected_step_id:
        raise CodeStepPolicyError('The requested step is not the next approved workflow step')

    def verify_upstream():
        for step in assessment['verified_step_ids']:
            current = assess_code_resume(plan, step, approval_id=approvals[step], **scope)
            if (current['disposition'] not in _VERIFIED
                    or current['verified_csv_rows'] != assessment['verified_csv_rows'][step]):
                raise CodeStepPolicyError('Upstream execution evidence changed before continuation')

    return execute_approved_code_step(plan, expected_step_id, approval_id=approvals[expected_step_id],
                                      verify_upstream=verify_upstream, **scope)


def review_code_workflow_artifact_inputs(plan: WorkflowPlan, *, project_root: Path, run_id: str,
                                         approvals: Mapping[str, str], allowed_image: str, step_id: str,
                                         confirmed_artifact_review_sha256=None, approver=None, reason=None):
    """Inspect or explicitly approve a pending step's exact materialized inputs."""
    from hashlib import sha256
    import json

    from geoagent_harness.core.policy.approvals.service import plan_sha256
    from geoagent_harness.core.policy.code_step import issue_code_step_approval
    from geoagent_harness.task_actions.code_dispatch import bind_code_run, resolved_binding_inputs
    from geoagent_harness.workspaces.code_artifacts import open_code_artifact
    from geoagent_harness.workspaces.run_workspace import _exclusive

    plan = plan.model_copy(deep=True)
    approvals = dict(approvals)
    scope = dict(project_root=project_root, run_id=run_id, allowed_image=allowed_image)
    store = RunWorkspaceStore(project_root)
    store.load(run_id)
    with _exclusive(store.directory / run_id):
        pending = assess_code_workflow(plan, approvals=approvals, **scope)
        if pending['disposition'] != 'awaiting_approval' or pending['next_step_id'] != step_id:
            raise CodeStepPolicyError('Only the next unstarted step can have its artifact inputs reviewed')
        proposal = code_step_from_plan(plan, step_id)
        resolved = resolved_binding_inputs(store, run_id, proposal)
        if not resolved:
            raise CodeStepPolicyError('This step has no dynamic artifact inputs to review')
        for item in resolved:
            with open_code_artifact(store, run_id, item.source_step, item.name, reader_run_id=run_id):
                pass
        evidence = {'run_id': run_id, 'step_id': step_id, 'plan_sha256': plan_sha256(plan),
                    'review_sha256': proposal.review_sha256(),
                    'artifact_inputs': [item.model_dump(mode='json') for item in resolved]}
        digest = sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        result = {**evidence, 'artifact_review_sha256': digest,
                  'approval_performed': False, 'execution_performed': False}
        confirmation = (confirmed_artifact_review_sha256, approver, reason)
        if all(value is None for value in confirmation):
            return result
        if not all(confirmation) or confirmed_artifact_review_sha256 != digest:
            raise CodeStepPolicyError('Exact artifact review digest, approver and reason are required')
        manifest = store.load(run_id)
        available = {event.snapshot.source_path: event.snapshot.sha256
                     for event in manifest.events if event.snapshot is not None}
        approval, _ = issue_code_step_approval(
            plan, step_id, project_root=project_root, available_inputs=available, allowed_image=allowed_image,
            confirmed_plan_sha256=evidence['plan_sha256'], confirmed_review_sha256=evidence['review_sha256'],
            approver=approver, reason=reason,
        )
        bind_code_run(plan, step_id, approval_id=approval.approval_id, confirmed_artifacts=resolved, **scope)
        return {**result, 'approval_performed': True, 'approval_id': approval.approval_id}
