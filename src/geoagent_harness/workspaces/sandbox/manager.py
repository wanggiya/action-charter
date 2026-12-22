"""Trusted fixed Docker launcher, selected-file staging and immutable report artifacts."""
from contextlib import contextmanager
import hashlib,json,os,shutil,tempfile,time
from pathlib import Path
from geoagent_harness.contracts.table_sources import CSV_MAX_BYTES
from geoagent_harness.contracts.paths import relative_path

from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore
from geoagent_harness.workspaces.sandbox.docker_runtime import (
    DockerProfileRuntime, IMAGE, SandboxError, WorkerCleanupError, docker, launch_command,
)


@contextmanager
def _profile_inputs(root, slots, check, workspace_step):
    paths = [relative_path(path, 'input') for _, path in slots]
    if any(Path(path).suffix.lower() not in {'.csv', '.tsv'} for path in paths):
        raise SandboxError('Docker profiling requires CSV or TSV inputs')
    requested = list(dict.fromkeys(paths))
    temporary = None
    keep_for_recovery = False
    try:
        if workspace_step is None:
            temporary = Path(tempfile.mkdtemp(prefix='actioncharter-job-'))
            store = RunWorkspaceStore(Path(root), temporary_root=temporary, max_runs=1,
                                      max_snapshot_bytes=2 * CSV_MAX_BYTES)
            run = store.create(requested, checkpoint=check, max_input_bytes=CSV_MAX_BYTES)
            run_id, step_id = run.run_id, 'profile'
        else:
            run_id, step_id = workspace_step
            store = RunWorkspaceStore(Path(root))
        prepared = store.prepare_step(run_id, step_id, requested, checkpoint=check)
        staged = {item.snapshot.source_path: item for item in prepared.inputs}
        try:
            yield [(slot, staged[path]) for (slot, _), path in zip(slots, paths)]
        except WorkerCleanupError:
            keep_for_recovery = True
            raise
        except BaseException:
            if temporary is None:
                store.record_rejected_scratch(run_id, step_id)
            raise
    finally:
        if temporary is not None and not keep_for_recovery:
            shutil.rmtree(temporary)


def run_profile(root, path, options, *, delimiter=',', checkpoint=None, max_seconds=120,
                workspace_step: tuple[str, str] | None = None):
    started=time.monotonic()
    def check():
        if checkpoint:checkpoint()
        if time.monotonic()-started>max_seconds:raise SandboxError('Sandbox deadline exceeded; nothing retried')
    check()
    runtime = DockerProfileRuntime(docker)
    name, image_id = runtime.prepare()
    job_options = dict(options)
    slots = [('source.csv', path)]
    if options.get('codebook_path'):
        slots.append(('codebook.csv', options['codebook_path']))
        job_options['codebook_path'] = 'data/input/codebook.csv'
    payload = json.dumps({'options': job_options, 'delimiter': delimiter}).encode()
    if len(payload) > 16384:
        raise SandboxError('Profile options exceed job limit')
    with _profile_inputs(root, slots, check, workspace_step) as inputs:
        source = inputs[0][1].snapshot
        original, source_sha = source.source_path, source.sha256
        bindings = [{'path': item.snapshot.source_path, 'sha256': item.snapshot.sha256}
                    for _, item in inputs]
        mounts = []
        for slot, item in inputs:
            mounts.extend(('--mount', f'type=bind,src={item.path},dst=/job/data/input/{slot},readonly'))
        check()
        stdout, state = runtime.run(name, image_id, mounts, payload, check)
        result=json.loads(stdout)
        if result.get('source_sha256')!=source_sha or result.get('schema_version')!='dataset-profile-v1':raise SandboxError('Worker source/result binding mismatch')
        if len(result.get('profiles',[]))!=len(result.get('columns',[])):raise SandboxError('Worker profile coverage mismatch')
        if len(bindings)>1 and (result.get('codebook') or {}).get('sha256')!=bindings[1]['sha256']:raise SandboxError('Worker codebook binding mismatch')
        result['source']=original;result['query']=options
        if result.get('field_guidance'):result['field_guidance']['source']=original
        if result.get('codebook'):result['codebook']['path']=bindings[1]['path']
        result['runtime']={'mode':'docker','job_id':name,'image_id':image_id,'protocol':'dataset-profile-v1',
            'network':'none','root_read_only':True,'user':'65534:65534','memory_bytes':512*1024**2,
            'scratch_bytes':128*1024**2,'pids_limit':64,'exit_code':state.get('ExitCode'),'oom_killed':state.get('OOMKilled'),
            'elapsed_seconds':round(time.monotonic()-started,3),'input_bindings':bindings}
        return result


def record_artifact(root,result,owner=None):
    root=Path(root).resolve(strict=True)
    from geoagent_harness.platform.workspace import runtime_store_path
    directory=runtime_store_path(root, 'workflow-state', 'analytical-artifacts')
    if directory.parent.is_symlink() or directory.is_symlink():raise SandboxError('Unsafe analytical artifact storage')
    directory.mkdir(parents=True,exist_ok=True,mode=0o700)
    payload=json.dumps({'owner':owner,'result':result},sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    if len(payload)>1024**2:raise SandboxError('Dataset profile exceeds artifact limit')
    digest=hashlib.sha256(payload).hexdigest();path=directory/(digest+'.json')
    if path.is_symlink():raise SandboxError('Unsafe artifact reference')
    if not path.exists():
        files=list(directory.glob('*.json'))
        if len(files)>=128 or sum(f.stat().st_size for f in files)+len(payload)>128*1024**2:raise SandboxError('Analytical artifact quota reached; retain/export or clean older artifacts explicitly')
        fd,temporary=tempfile.mkstemp(dir=directory,prefix='.artifact-')
        try:
            with os.fdopen(fd,'wb') as output:output.write(payload);output.flush();os.fsync(output.fileno())
            os.replace(temporary,path)
        finally:
            if os.path.exists(temporary):os.unlink(temporary)
    return {'sha256':digest,'kind':'dataset_profile','owner':owner,'scope':'project_and_owning_conversation','bytes':len(payload),'execution_authority':False}
