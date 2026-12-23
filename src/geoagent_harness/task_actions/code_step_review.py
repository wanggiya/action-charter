"""Trusted operator review of a saved code proposal."""
from pathlib import Path

from geoagent_harness.core.policy.approvals.service import load_planner_result, plan_sha256
from geoagent_harness.core.policy.code_step import (
    CodeStepPolicyError, code_step_from_plan, issue_code_step_approval,
)
from geoagent_harness.data.discovery.source import fingerprint
from geoagent_harness.platform.storage.protected_sources import protected_source_digest
from geoagent_harness.platform.workspace import runtime_store_path


def load_saved_code_plan(project_root: Path, plan_filename: str):
    if Path(plan_filename).name != plan_filename or not plan_filename.endswith('.json'):
        raise CodeStepPolicyError('Choose a saved plan filename')
    plan_root = runtime_store_path(project_root, 'plans')
    plan = load_planner_result(path=plan_root / plan_filename, plan_root=plan_root).plan
    return plan


def code_step_review(
    project_root: Path, plan_filename: str, step_id: str, *, worker_image: str,
    confirmed_plan_sha256: str | None = None, confirmed_review_sha256: str | None = None,
    approver: str | None = None, reason: str | None = None,
) -> dict:
    plan = load_saved_code_plan(project_root, plan_filename)
    step = code_step_from_plan(plan, step_id)
    if step.image != worker_image:
        raise CodeStepPolicyError('The proposed image does not match the operator-selected image')

    available = {}
    for item in step.inputs:
        if item.path.lower().endswith('.csv') and protected_source_digest(project_root, item.path) is not None:
            raise CodeStepPolicyError('Protected CSV cannot be passed to a code step')
        observed = fingerprint(project_root, item.path)
        if observed['identity_basis'] != 'file_sha256' or observed['source_sha256'] != item.sha256:
            raise CodeStepPolicyError('A verified, matching single-file input hash is required')
        available[item.path] = observed['source_sha256']

    result = {'step_id': step_id, 'plan_sha256': plan_sha256(plan),
              'review_sha256': step.review_sha256(), 'proposal': step.model_dump(mode='json'),
              'approval_performed': False, 'execution_performed': False}
    confirmation = (confirmed_plan_sha256, confirmed_review_sha256, approver, reason)
    if any(value is not None for value in confirmation):
        if not all(confirmation):
            raise CodeStepPolicyError('Authorization needs both digests, an approver and a reason')
        approval, _ = issue_code_step_approval(
            plan, step_id, project_root=project_root, confirmed_plan_sha256=confirmed_plan_sha256,
            confirmed_review_sha256=confirmed_review_sha256, approver=approver, reason=reason,
            allowed_image=worker_image, available_inputs=available,
        )
        result.update(approval_performed=True, approval_id=approval.approval_id,
                      expires_at=approval.expires_at.isoformat())
    return result
