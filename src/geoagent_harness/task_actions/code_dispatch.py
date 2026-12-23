"""Internal preflight for a reviewed Python step."""
from dataclasses import dataclass
from pathlib import Path

from geoagent_harness.contracts.code_step import CodeRejectionRecord, CodeRunBinding, CodeStep
from geoagent_harness.contracts.planning import WorkflowPlan
from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import CodeStepPolicyError, code_branch_conditions, verify_code_step_approval
from geoagent_harness.platform.storage.contracts import RepositoryError
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.platform.workspace import runtime_store_path
from geoagent_harness.workspaces.code_artifacts import mount_verified_code_artifacts, resolve_code_artifact_inputs
from geoagent_harness.workspaces.run_workspace import PreparedRunStep, RunWorkspaceStore
from geoagent_harness.workspaces.sandbox.docker_runtime import resolve_code_image


@dataclass(frozen=True)
class PreparedCodeDispatch:
    binding: CodeRunBinding
    proposal: CodeStep
    image_id: str
    workspace: PreparedRunStep


def _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image):
    manifest = store.load(run_id)
    inputs = {event.snapshot.source_path: event.snapshot.sha256
              for event in manifest.events if event.snapshot is not None}
    proposal = verify_code_step_approval(
        plan, step_id, project_root=store.project, approval_id=approval_id,
        allowed_image=allowed_image, available_inputs=inputs,
    )
    resolved = resolved_binding_inputs(store, run_id, proposal)
    return CodeRunBinding(
        approval_id=approval_id, run_id=run_id, step_id=step_id,
        plan_sha256=plan_sha256(plan), review_sha256=proposal.review_sha256(),
        manifest_sha256=manifest.events[-1].sha256, resolved_artifact_inputs=resolved,
    ), proposal


def resolved_binding_inputs(store, run_id, proposal):
    resolved = resolve_code_artifact_inputs(store, run_id, proposal.artifact_inputs)
    return resolved if any(item.sha256 is None for item in proposal.artifact_inputs) else ()


def _binding_records(root):
    return FileJsonRecords(runtime_store_path(root, 'workflow-state', 'code-run-bindings'),
                           max_bytes=4096, immutable=True)


def bind_code_run(plan: WorkflowPlan, step_id: str, *, project_root: Path,
                  run_id: str, approval_id: str, allowed_image: str,
                  confirmed_artifacts=()) -> CodeRunBinding:
    plan = plan.model_copy(deep=True)
    store = RunWorkspaceStore(project_root)
    binding, _ = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
    if tuple(confirmed_artifacts) != binding.resolved_artifact_inputs:
        raise CodeStepPolicyError('Dynamic artifact digests require exact confirmation')
    records = _binding_records(store.project)
    name = f'{binding.approval_id}.json'
    try:
        records.create(name, binding.model_dump_json())
    except FileExistsError:
        _require_binding(records, binding)
    return binding


def _require_binding(records, binding):
    try:
        saved = CodeRunBinding.model_validate(records.read(f'{binding.approval_id}.json'))
    except (OSError, RepositoryError, ValueError) as error:
        raise CodeStepPolicyError('A valid stored code-run binding is required') from error
    if saved != binding:
        raise CodeStepPolicyError('Code approval is reserved for different run evidence')


def prepare_code_dispatch(plan: WorkflowPlan, step_id: str, *, project_root: Path,
                          run_id: str, approval_id: str, allowed_image: str) -> PreparedCodeDispatch:
    plan = plan.model_copy(deep=True)
    store = RunWorkspaceStore(project_root)
    binding, proposal = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
    records = _binding_records(store.project)
    _require_binding(records, binding)
    image_id = resolve_code_image(proposal.image)
    workspace = store.prepare_step(run_id, step_id, [item.path for item in proposal.inputs])
    try:
        current, _ = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
        _require_binding(records, current)
        if current != binding or any(item.snapshot.sha256 != declared.sha256
                                     for item, declared in zip(workspace.inputs, proposal.inputs, strict=True)):
            raise CodeStepPolicyError('Prepared workspace evidence changed')
    except (OSError, RepositoryError, ValueError):
        store.record_rejected_scratch(run_id, step_id)
        raise
    return PreparedCodeDispatch(binding, proposal, image_id, workspace)


def publish_prepared_code_outputs(plan: WorkflowPlan, prepared: PreparedCodeDispatch, *,
                                  project_root: Path, allowed_image: str, stream):
    """Publish output from the trusted runtime after its successful exit and cleanup."""
    from geoagent_harness.workspaces.code_artifacts import promote_code_outputs

    plan = plan.model_copy(deep=True)
    store = RunWorkspaceStore(project_root)
    binding = prepared.binding

    def check():
        current, _ = _verified_binding(plan, binding.step_id, store, binding.run_id,
                                       binding.approval_id, allowed_image)
        _require_binding(_binding_records(store.project), current)
        if current != binding or resolve_code_image(allowed_image) != prepared.image_id:
            raise CodeStepPolicyError('Publication authority or worker image changed')

    check()
    return promote_code_outputs(store, binding, prepared.proposal, prepared.image_id, stream, check=check)


def execute_approved_code_step(plan: WorkflowPlan, step_id: str, *, project_root: Path,
                               run_id: str, approval_id: str, allowed_image: str,
                               verify_upstream=None):
    """Internal executor entry point for the approved step of a pre-bound run."""
    from geoagent_harness.workspaces.code_outputs import CodeOutputError
    from geoagent_harness.workspaces.code_progress import record_code_stage
    from geoagent_harness.workspaces.sandbox.code_runtime import cleaned_code_output
    from geoagent_harness.workspaces.sandbox.docker_runtime import WorkerCleanupError

    plan = plan.model_copy(deep=True)
    from geoagent_harness.core.policy.code_step import code_step_from_plan

    step = code_step_from_plan(plan, step_id)
    if (step_id in code_branch_conditions(plan) or step.artifact_inputs) and verify_upstream is None:
        raise CodeStepPolicyError('Conditional steps and artifact inputs must use verified workflow continuation')
    prepared = prepare_code_dispatch(plan, step_id, project_root=project_root, run_id=run_id,
                                     approval_id=approval_id, allowed_image=allowed_image)
    store = RunWorkspaceStore(project_root)

    def before_start():
        if verify_upstream is not None:
            verify_upstream()
        store.recheck_step_inputs(run_id, prepared.workspace.inputs)
        current, _ = _verified_binding(plan, step_id, store, run_id, approval_id, allowed_image)
        _require_binding(_binding_records(store.project), current)
        if current != prepared.binding or resolve_code_image(allowed_image) != prepared.image_id:
            raise CodeStepPolicyError('Dispatch authority or worker image changed')

    stage = 'launch_rejected'

    def check_at_start():
        nonlocal stage
        before_start()
        record_code_stage(store, prepared.binding, 'starting_worker')
        stage = 'worker_failed'

    try:
        record_code_stage(store, prepared.binding, 'prepared')
        references = prepared.binding.resolved_artifact_inputs or prepared.proposal.artifact_inputs
        runtime_proposal = prepared.proposal.model_copy(update={'artifact_inputs': references})
        with mount_verified_code_artifacts(store, run_id, references) as artifacts:
            with cleaned_code_output(prepared.image_id, runtime_proposal, (*prepared.workspace.inputs, *artifacts),
                                     before_start=check_at_start) as stream:
                stage = 'publication_failed'
                record_code_stage(store, prepared.binding, 'verifying_output')
                if verify_upstream is not None:
                    verify_upstream()
                return publish_prepared_code_outputs(plan, prepared, project_root=project_root,
                                                     allowed_image=allowed_image, stream=stream)
    except (OSError, RepositoryError, ValueError) as error:
        cleanup_confirmed = not isinstance(error, WorkerCleanupError)
        if not cleanup_confirmed:
            stage = 'cleanup_unconfirmed'
        elif isinstance(error, CodeOutputError) and stage == 'publication_failed':
            stage = 'invalid_output'
        record = CodeRejectionRecord(binding=prepared.binding, image_id=prepared.image_id,
                                     outcome=stage, cleanup_confirmed=cleanup_confirmed)
        records = FileJsonRecords(store.directory / run_id / 'code-rejections',
                                  max_bytes=4096, immutable=True)
        records.create(f'{step_id}.json', record.model_dump_json())
        if cleanup_confirmed:
            store.record_rejected_scratch(run_id, step_id)
        raise


def latest_code_run_binding(store: RunWorkspaceStore, plan_filename: str, plan_digest: str,
                            step_id: str, review_digest: str):
    """Find the latest recorded workspace for this exact proposal."""
    records = _binding_records(store.project)
    for name in records.names(order='recent', limit=store.max_runs):
        try:
            binding = CodeRunBinding.model_validate(records.read(name))
            if (name != f'{binding.approval_id}.json' or binding.plan_sha256 != plan_digest
                    or binding.step_id != step_id or binding.review_sha256 != review_digest):
                continue
            workspace = store.directory / binding.run_id
            try:
                origin = FileJsonRecords(workspace / 'code-review-origins', max_bytes=4096).read(name)
            except FileNotFoundError:
                origin = FileJsonRecords(workspace, max_bytes=4096).read('code-review-origin.json')
            if (origin == {'plan_filename': plan_filename, 'approval_id': binding.approval_id}
                    and store.load(binding.run_id).events[-1].sha256 == binding.manifest_sha256):
                return binding
        except (OSError, RepositoryError, ValueError):
            continue
    return None
