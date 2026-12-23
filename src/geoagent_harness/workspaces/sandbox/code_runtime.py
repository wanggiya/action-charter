"""Fresh Docker runc lifecycle for the Python worker qualification pilot."""
from contextlib import contextmanager
import csv
import io
import json
import os
import selectors
import re
import subprocess
import uuid
from tempfile import TemporaryFile
from time import monotonic

from geoagent_harness.contracts.code_step import CodeStep
from geoagent_harness.workspaces.code_artifacts import MountedCodeArtifact
from geoagent_harness.workspaces.code_outputs import VerifiedCodeOutput, verify_code_output_stream
from geoagent_harness.workspaces.run_workspace import StagedInput
from geoagent_harness.workspaces.sandbox.docker_runtime import SandboxError, WorkerCleanupError, docker


def _input_mount(item: StagedInput | MountedCodeArtifact, index: int) -> str:
    encoded = io.StringIO()
    csv.writer(encoded, lineterminator='\n').writerow(
        ('type=bind', f'src={item.path}', f'dst=/inputs/{index}', 'readonly')
    )
    return encoded.getvalue().removesuffix('\n')


def _receive(name, proposal, transfer):
    limits = proposal.limits
    budget = min(limits.scratch_mb * 1024**2, sum(item.max_bytes for item in proposal.outputs))
    budget += 8 * len(proposal.outputs)
    deadline = monotonic() + min(limits.wall_seconds, limits.cpu_seconds)
    with TemporaryFile() as code:
        code.write(proposal.code.encode())
        code.seek(0)
        with subprocess.Popen(
            ['docker', 'start', '--attach', '--interactive', name],
            stdin=code, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as process:
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    while selector.get_map():
                        remaining = deadline - monotonic()
                        if remaining <= 0:
                            raise SandboxError('Code worker exceeded its time budget')
                        for key, _ in selector.select(remaining):
                            chunk = os.read(key.fd, min(65536, budget + 1))
                            if not chunk:
                                selector.unregister(key.fileobj)
                                continue
                            budget -= len(chunk)
                            if budget < 0:
                                raise SandboxError('Code worker exceeded its transfer budget')
                            transfer.write(chunk)
                if process.wait(timeout=max(0, deadline - monotonic())):
                    raise SandboxError('Code worker failed')
            except subprocess.TimeoutExpired as error:
                raise SandboxError('Code worker exceeded its time budget') from error
            finally:
                if process.poll() is None:
                    process.kill()
        transfer.seek(0)


@contextmanager
def cleaned_code_output(image_id: str, proposal: CodeStep, inputs: tuple[StagedInput | MountedCodeArtifact, ...], *, before_start):
    """Yield candidate output only after the successful container is removed."""
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', image_id):
        raise SandboxError('A local image ID is required')
    source_count = len(proposal.inputs)
    sources, artifacts = inputs[:source_count], inputs[source_count:]
    if (not all(isinstance(item, StagedInput) for item in sources)
            or [(item.snapshot.source_path, item.snapshot.sha256) for item in sources]
            != [(item.path, item.sha256) for item in proposal.inputs]
            or not all(isinstance(item, MountedCodeArtifact) for item in artifacts)
            or tuple(item.reference for item in artifacts) != proposal.artifact_inputs):
        raise SandboxError('Worker inputs do not match the reviewed order and identity')
    limits = proposal.limits
    memory = f'{limits.memory_mb}m'
    name = 'actioncharter-code-qualification-' + uuid.uuid4().hex
    mounts = [argument for index, item in enumerate(inputs)
              for argument in ('--mount', _input_mount(item, index))]
    with TemporaryFile() as transfer:
        try:
            docker(
                'create', '--name', name, '--label', 'org.actioncharter.job=code-qualification',
                '--runtime', 'runc', '--pull', 'never', '--network', 'none', '--read-only',
                '--user', '65534:65534', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true',
                '--pids-limit', '32', '--memory', memory, '--memory-swap', memory, '--cpus', '1',
                '--ulimit', f'cpu={limits.cpu_seconds}:{limits.cpu_seconds}', '--ulimit', 'nofile=64:64',
                '--log-driver', 'none', '--workdir', '/scratch',
                '--tmpfs', f'/scratch:rw,noexec,nosuid,nodev,size={limits.scratch_mb}m,mode=1777',
                *mounts, '--entrypoint', '/usr/local/bin/python', '-i', image_id, '-I', '-B', '/collect.py',
                json.dumps([(item.name, item.max_bytes) for item in proposal.outputs]),
            )
            before_start()
            _receive(name, proposal, transfer)
            if docker('inspect', '--format', '{{.State.ExitCode}}', name).strip() != b'0':
                raise SandboxError('Code worker failed')
        finally:
            try:
                docker('rm', '-f', name)
            except SandboxError:
                try:
                    present = docker('ps', '-a', '--filter', f'name=^/{name}$', '--format', '{{.Names}}')
                except SandboxError as error:
                    raise WorkerCleanupError(f'Code worker cleanup could not be confirmed for {name}') from error
                if present.strip():
                    raise WorkerCleanupError(f'Code worker cleanup could not be confirmed for {name}')
        yield transfer


def run_qualification_worker(image_id: str, proposal: CodeStep,
                             inputs: tuple[StagedInput, ...]) -> tuple[str, tuple[VerifiedCodeOutput, ...]]:
    """Exercise a fixed fixture without persisting an artifact."""
    with cleaned_code_output(image_id, proposal, inputs, before_start=lambda: None) as stream:
        return image_id, verify_code_output_stream(stream, proposal)
