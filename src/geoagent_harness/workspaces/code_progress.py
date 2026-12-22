"""Content-free, persisted progress for reviewed Python steps."""
from datetime import datetime, timezone
import re
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict

from geoagent_harness.contracts.code_step import CodeRejectionRecord, CodeRunBinding
from geoagent_harness.platform.storage.contracts import RepositoryError
from geoagent_harness.platform.storage.files import FileJsonRecords

CodeStage = Literal['prepared', 'starting_worker', 'verifying_output']
STAGES: tuple[CodeStage, ...] = ('prepared', 'starting_worker', 'verifying_output')


class CodeProgress(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    binding: CodeRunBinding
    stage: CodeStage
    recorded_at: AwareDatetime


def record_code_stage(store, binding: CodeRunBinding, stage: CodeStage):
    directory = store.directory / binding.run_id / 'code-progress' / binding.step_id
    record = CodeProgress(binding=binding, stage=stage, recorded_at=datetime.now(timezone.utc))
    records = FileJsonRecords(directory, max_bytes=4096)
    records.ensure()
    records.replace(f'{stage}.json', record.model_dump_json())


def list_code_progress(store, run_id, published_steps):
    """Read observations. Only promotion or a rejection receipt establishes a terminal state."""
    manifest = store.load(run_id)
    workspace = store.directory / run_id
    directory = workspace / 'code-progress'
    if not directory.exists() or directory.is_symlink():
        return []
    result = []
    for step in sorted(directory.iterdir())[:128]:
        if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', step.name):
            continue
        events = []
        binding = None
        records = FileJsonRecords(step, max_bytes=4096)
        try:
            for stage in STAGES:
                try:
                    event = CodeProgress.model_validate(records.read(f'{stage}.json'))
                except FileNotFoundError:
                    break
                if (event.binding.run_id != run_id or event.binding.step_id != step.name
                        or event.binding.manifest_sha256 != manifest.events[-1].sha256 or event.stage != stage
                        or (binding is not None and event.binding != binding)):
                    raise ValueError('Progress binding changed')
                binding = event.binding
                events.append({'stage': stage, 'recorded_at': event.recorded_at.isoformat()})
            if not events:
                continue
            if step.name in published_steps:
                status = 'published'
            else:
                try:
                    rejection = CodeRejectionRecord.model_validate(
                        FileJsonRecords(workspace / 'code-rejections', max_bytes=4096).read(f'{step.name}.json')
                    )
                except FileNotFoundError:
                    status = 'incomplete'
                else:
                    if rejection.binding != binding:
                        continue
                    status = rejection.outcome
            result.append({'step_id': step.name, 'status': status, 'events': events})
        except (OSError, RepositoryError, ValueError):
            continue
    return result
