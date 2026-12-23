"""Bind a Planner-authored Python draft to trusted input and worker scope."""
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from geoagent_harness.agents.roles.planner.python_proposal import PythonDraft
from geoagent_harness.contracts.code_step import CodeLimits, CodeStep
from geoagent_harness.contracts.paths import relative_path
from geoagent_harness.contracts.planning import PlannerResult, PlanStep, WorkflowPlan
from geoagent_harness.core.policy.code_step import CODE_STEP_SKILL, CodeStepPolicyError
from geoagent_harness.data.discovery.source import fingerprint
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.platform.storage.protected_sources import protected_source_digest
from geoagent_harness.platform.workspace import runtime_store_path
from geoagent_harness.workspaces.sandbox.docker_runtime import resolve_code_image


def save_python_proposal(root: Path, request: str, input_path: str, draft: PythonDraft, *, worker_image: str, model: str):
    source = relative_path(input_path, 'input')
    if not source.lower().endswith('.csv'):
        raise CodeStepPolicyError('The Python pilot requires a CSV input')
    if protected_source_digest(root, source) is not None:
        raise CodeStepPolicyError('Protected CSV cannot be used for this draft')
    resolve_code_image(worker_image)
    observed = fingerprint(root, source, max_bytes=512 * 1024**2)
    if observed['identity_basis'] != 'file_sha256':
        raise CodeStepPolicyError('A verified single-file input is required')
    step = CodeStep(
        kind='code', language='python', image=worker_image, code=draft.code,
        code_sha256=sha256(draft.code.encode()).hexdigest(),
        inputs=[{'path': source, 'sha256': observed['source_sha256']}],
        outputs=[draft.output],
        limits=CodeLimits(cpu_seconds=15, memory_mb=128, scratch_mb=1, wall_seconds=30),
    )
    proposal = PlannerResult(
        model=model, original_request=request, context_references=[],
        plan=WorkflowPlan(summary='Review proposed Python data step', steps=[PlanStep(
            step_id='step_1', skill=CODE_STEP_SKILL, purpose='Calculate the requested CSV result',
            arguments={'proposal': step.model_dump(mode='json')},
            requires_approval=True, validation_required=True,
        )]),
    )
    name = f'python-draft.{uuid4().hex}.json'
    FileJsonRecords(runtime_store_path(root, 'plans'), max_bytes=128 * 1024, immutable=True).create(
        name, proposal.model_dump_json(),
    )
    return {'plan_filename': name, 'approval_performed': False, 'execution_performed': False}
