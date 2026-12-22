"""Read-only recovery assessment for a Phase 3 approved code step."""
from pathlib import Path

from geoagent_harness.contracts.code_step import CodeRunBinding
from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import CodeApprovalExpired, code_step_from_plan
from geoagent_harness.data.discovery.source import fingerprint
from geoagent_harness.task_actions.code_dispatch import _binding_records, _require_binding, _verified_binding, resolved_binding_inputs
from geoagent_harness.workspaces.code_artifacts import verify_published_code_step
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore, StagedInput
from geoagent_harness.workspaces.sandbox.docker_runtime import resolve_code_image


def assess_code_resume(plan, step_id, *, project_root: Path, run_id: str,
                       approval_id: str, allowed_image: str):
    """Check current authority and bytes without reserving scratch or launching."""
    plan = plan.model_copy(deep=True)
    store = RunWorkspaceStore(project_root)
    expired = False
    try:
        binding, proposal = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
    except CodeApprovalExpired:
        expired = True
        proposal = code_step_from_plan(plan, step_id)
        binding = CodeRunBinding(
            approval_id=approval_id, run_id=run_id, step_id=step_id, plan_sha256=plan_sha256(plan),
            review_sha256=proposal.review_sha256(), manifest_sha256=store.load(run_id).events[-1].sha256,
            resolved_artifact_inputs=resolved_binding_inputs(store, run_id, proposal),
        )
    _require_binding(_binding_records(store.project), binding)
    image_id = resolve_code_image(proposal.image)
    manifest = store.load(run_id)
    snapshots = {event.snapshot.source_path: event.snapshot for event in manifest.events if event.snapshot}
    workspace = store.directory / run_id
    for item in proposal.inputs:
        source = fingerprint(store.project, item.path, max_bytes=512 * 1024**2)
        if source.get('source_sha256') != item.sha256 or source.get('identity_basis') != 'file_sha256':
            raise ValueError('Original input bytes changed since approval')
    store.recheck_step_inputs(run_id, tuple(
        StagedInput(snapshots[item.path], workspace / 'inputs' / snapshots[item.path].filename)
        for item in proposal.inputs
    ))
    record = verify_published_code_step(store, binding, proposal, image_id)
    if record is not None:
        disposition = 'skip_verified' if not expired else 'completed_approval_expired'
    elif execution_evidence_exists(workspace, step_id):
        disposition = 'manual_review_required'
    else:
        disposition = 'approval_expired' if expired else 'ready_to_start'
    if not expired:
        current, _ = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
        _require_binding(_binding_records(store.project), current)
        if current != binding:
            raise ValueError('Run binding changed during resume assessment')
    return {'run_id': run_id, 'step_id': step_id, 'disposition': disposition,
            'execution_performed': False,
            'verified_csv_rows': {output.contract.name: output.row_count for output in record.outputs}
            if record is not None else {}}



def execution_evidence_exists(workspace, step_id):
    return any(path.exists() or path.is_symlink() for path in (
        workspace / 'process' / step_id,
        workspace / 'code-rejections' / f'{step_id}.json',
        workspace / 'code-progress' / step_id,
        workspace / 'outcomes' / step_id,
    ))
