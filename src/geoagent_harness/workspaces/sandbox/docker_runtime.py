"""Fixed Docker lifecycle for the analytical profile worker."""
import json
import os
import selectors
import subprocess
import uuid

IMAGE='actioncharter-analytical-worker:local'
class SandboxError(ValueError):pass


def docker(*args,timeout=10):
    try:
        r=subprocess.run(['docker',*args],capture_output=True,timeout=timeout,check=False)
    except (OSError,subprocess.TimeoutExpired) as e:raise SandboxError('Docker unavailable. Start Docker and build the analytical worker; no host fallback was used.') from e
    if r.returncode:raise SandboxError('Docker command failed. Check daemon access and build scripts/build_analytical_worker.sh; no host fallback was used.')
    return r.stdout


class WorkerCleanupError(SandboxError):
    """The owned worker was not confirmed removed."""


def launch_command(name,image_id,mounts):
    """Fixed trusted worker boundary; never receives agent-supplied Docker flags."""
    return ['docker','run','--name',name,'--label','org.actioncharter.job=profile-v1','--read-only','--network','none',
            '--user','65534:65534','--cap-drop','ALL','--security-opt','no-new-privileges:true','--pids-limit','64',
            '--memory','512m','--memory-swap','512m','--cpus','1','--ulimit','nofile=64:64',
            '--tmpfs','/scratch:rw,noexec,nosuid,nodev,size=128m,mode=1777','--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=32m,mode=1777',
            *mounts,'-i',image_id]



class DockerProfileRuntime:
    def __init__(self, docker_command=docker):
        self.docker = docker_command

    def prepare(self):
        image, = json.loads(self.docker('image', 'inspect', IMAGE))
        labels = image['Config'].get('Labels') or {}
        if labels.get('org.actioncharter.worker.protocol') != 'dataset-profile-v1':
            raise SandboxError('Worker protocol mismatch; rebuild the analytical worker')
        return 'actioncharter-profile-' + uuid.uuid4().hex, image['Id']

    def run(self, name, image_id, mounts, payload, check):
        command = launch_command(name, image_id, mounts)
        outputs = { 'stdout': bytearray(), 'stderr': bytearray() }
        process = None
        created = False
        try:
            self.docker('create', *command[2:])
            created = True
            check()
            process = subprocess.Popen(['docker', 'start', '-a', '-i', name],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            process.stdin.write(payload)
            process.stdin.close()
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ, ('stdout', 1024**2))
                selector.register(process.stderr, selectors.EVENT_READ, ('stderr', 16384))
                while selector.get_map():
                    check()
                    for key, _ in selector.select(.1):
                        chunk = os.read(key.fileobj.fileno(), 65536)
                        if not chunk:
                            selector.unregister(key.fileobj)
                            continue
                        stream, limit = key.data
                        outputs[stream].extend(chunk)
                        if len(outputs[stream]) > limit:
                            raise SandboxError('Sandbox output budget exceeded')
            process.wait(timeout=2)
            state = json.loads(self.docker('inspect', '--format', '{{json .State}}', name))
            if process.returncode or state.get('ExitCode') != 0:
                raise SandboxError('Calculation worker failed or exceeded resources; no partial result published')
            return outputs['stdout'], state
        finally:
            try:
                if created:
                    self.docker('rm', '-f', name)
            except SandboxError as error:
                raise WorkerCleanupError('Worker cleanup could not be verified. Inspect owned profile containers before retrying.') from error
            finally:
                if process is not None:
                    try:
                        if process.poll() is None:
                            process.kill()
                        process.wait(timeout=5)
                    finally:
                        for stream in (process.stdin, process.stdout, process.stderr):
                            if not stream.closed:
                                stream.close()


def resolve_code_image(reference):
    """Resolve the admitted code image from local Docker metadata."""
    import re

    from geoagent_harness.contracts.code_step import CODE_IMAGE_PATTERN

    if not re.fullmatch(CODE_IMAGE_PATTERN, reference):
        raise SandboxError('An exact code worker image digest is required')
    try:
        records = json.loads(docker('image', 'inspect', reference))
        record, = records
        image_id = record['Id']
        digests = record.get('RepoDigests') or []
        labels = (record.get('Config') or {}).get('Labels') or {}
        pinned = image_id == reference if reference.startswith('sha256:') else (
            isinstance(digests, list) and reference in digests
        )
        if (pinned and isinstance(image_id, str) and re.fullmatch(r'sha256:[a-f0-9]{64}', image_id)
                and labels.get('org.actioncharter.worker.protocol') == 'sandbox-python-v1'):
            return image_id
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        if isinstance(error, SandboxError):
            raise
        raise SandboxError('Code worker image metadata is invalid') from error
    raise SandboxError('Local code worker image does not match the admitted digest')
