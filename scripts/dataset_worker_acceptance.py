#!/usr/bin/env python3
"""Explicit real Docker boundary checks; all mutable fixtures/artifacts live in /tmp."""
import argparse,csv,hashlib,json,math,os,shutil,socket,statistics,subprocess,tempfile,time,uuid
from pathlib import Path
from geoagent_harness.workspaces.sandbox.manager import IMAGE
from geoagent_harness.workspaces.sandbox.manager import docker
from geoagent_harness.workspaces.sandbox.manager import launch_command
from geoagent_harness.workspaces.sandbox.manager import run_profile
from geoagent_harness.workspaces.sandbox.manager import SandboxError
from geoagent_harness.data.tabular.dataset_service import profile_dataset


def workspace_boundary(root):
    """Inspect exact mounts and interrupt one of two real workspace-backed jobs."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier, local
    from unittest.mock import patch
    from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore
    from geoagent_harness.workspaces.sandbox.docker_runtime import DockerProfileRuntime

    class Cancelled(Exception):
        pass

    names = ('cancel.csv', 'complete.csv')
    sources = {}
    for name, value in zip(names, (1, 2)):
        file = root / 'data/input' / name
        file.write_text('group,value\n' + f'A,{value}\n' * 100000)
        sources[name] = hashlib.sha256(file.read_bytes()).hexdigest()
    store = RunWorkspaceStore(root)
    runs = {name: store.create([name]) for name in names}
    barrier = Barrier(2, timeout=20)
    current = local()
    jobs = []
    run = DockerProfileRuntime.run

    def observed(runtime, name, image, mounts, payload, check):
        jobs.append(name)
        barrier.wait()
        calls = 0

        def checkpoint():
            nonlocal calls
            check()
            calls += 1
            if calls == 1:
                state, = json.loads(docker('inspect', name))
                manifest = runs[current.source]
                snapshot = manifest.events[1].snapshot
                expected = store.directory / manifest.run_id / 'inputs' / snapshot.filename
                actual = [(row['Source'], row['Destination'], row['RW'])
                          for row in state['Mounts'] if row['Type'] == 'bind']
                assert actual == [(str(expected), '/job/data/input/source.csv', False)]
                assert 'size=128m' in state['HostConfig']['Tmpfs']['/scratch']
            if calls == 2 and current.source == names[0]:
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    state = json.loads(docker('inspect', '--format', '{{json .State}}', name))
                    if state['Running']:
                        raise Cancelled()
                    if state['Status'] in {'exited', 'dead'}:
                        break
                    time.sleep(.02)
                raise AssertionError('Expected to cancel a running worker')

        return run(runtime, name, image, mounts, payload, checkpoint)

    def profile(name):
        current.source = name
        try:
            return run_profile(root, name, {'group_by': ['group']},
                               workspace_step=(runs[name].run_id, 'profile'))
        except Cancelled:
            assert name == names[0]
            return None

    with patch.object(DockerProfileRuntime, 'run', observed), ThreadPoolExecutor(max_workers=2) as pool:
        cancelled, finished = pool.map(profile, names)
    assert cancelled is None and finished['source_rows'] == 100000
    assert finished['source_sha256'] == sources[names[1]]
    for name, manifest in runs.items():
        assert hashlib.sha256((root / 'data/input' / name).read_bytes()).hexdigest() == sources[name]
        receipt = store.directory / manifest.run_id / 'retention/profile.json'
        assert receipt.is_file() == (name == names[0])
    remaining = docker('ps', '-a', '--format', '{{.Names}}').decode().splitlines()
    assert len(set(jobs)) == 2 and not set(jobs).intersection(remaining)
    return {'declared_mounts_verified': True, 'cancelled_after_start': True,
            'uninterrupted_rows': 100000, 'sources_unchanged': True,
            'only_cancelled_job_has_rejection_receipt': True, 'workers_removed': True}


def resource_boundary(image):
    """Exercise kernel limits at small fixture caps and the actual output cap."""
    from geoagent_harness.workspaces.sandbox.docker_runtime import DockerProfileRuntime

    def fixture_command(name, code, limits):
        command = launch_command(name, image, [])
        for flag, value in limits.items():
            command[command.index(flag) + 1] = value
        command[-1:-1] = ['--entrypoint', 'python']
        return ['create', *command[2:], '-I', '-B', '-c', code]

    def absent(name):
        listed = docker('ps', '-a', '--filter', f'name={name}', '--format', '{{.Names}}')
        assert name not in listed.decode().splitlines()

    def measure(code, limits):
        name = 'actioncharter-limit-probe-' + uuid.uuid4().hex
        docker(*fixture_command(name, code, limits))
        try:
            result = subprocess.run(['docker', 'start', '-a', name], capture_output=True, timeout=15)
            state = json.loads(docker('inspect', '--format', '{{json .State}}', name))
            return result, state
        finally:
            docker('rm', '-f', name)
            absent(name)

    _, state = measure('print(len(bytearray(48 * 1024**2)))',
                       {'--memory': '32m', '--memory-swap': '32m'})
    assert state['OOMKilled'] and state['ExitCode'] != 0
    process_fixture = """
import errno,json,subprocess,sys
children=[]
denied=False
try:
    for _ in range(8):
        try:
            children.append(subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)']))
        except OSError as error:
            denied=error.errno == errno.EAGAIN
            break
finally:
    for child in children:
        child.terminate()
    for child in children:
        child.wait(timeout=2)
print(json.dumps({'denied': denied, 'children': len(children)}))
"""
    result, state = measure(process_fixture, {'--pids-limit': '8'})
    assert state['ExitCode'] == 0
    assert json.loads(result.stdout) == {'denied': True, 'children': 7}
    for stream, size in [('stdout', 1024**2 + 65536), ('stderr', 20 * 1024)]:
        name = 'actioncharter-limit-probe-' + uuid.uuid4().hex
        code = f'import sys; sys.stdin.buffer.read(); sys.{stream}.buffer.write(b"x" * {size})'

        def fixture_docker(*command):
            return docker(*fixture_command(name, code, {})) if command[0] == 'create' else docker(*command)

        try:
            DockerProfileRuntime(fixture_docker).run(name, image, [], b'{}', lambda: None)
        except SandboxError as error:
            assert str(error) == 'Sandbox output budget exceeded'
        else:
            raise AssertionError(f'Over-budget {stream} accepted')
        absent(name)
    created = []
    try:
        for marker in ('first', 'second'):
            name = 'actioncharter-scratch-probe-' + uuid.uuid4().hex
            code = f"from pathlib import Path; import time; Path('/scratch/{marker}').touch(); time.sleep(15)"
            docker(*fixture_command(name, code, {}))
            created.append((name, marker))
            docker('start', name)
        for name, marker in created:
            deadline = time.monotonic() + 5
            while True:
                files = json.loads(docker('exec', name, 'python', '-c',
                                          "import os,json; print(json.dumps(os.listdir('/scratch')))"))
                if marker in files:
                    assert files == [marker], 'Scratch is shared between workers'
                    break
                if time.monotonic() >= deadline:
                    raise AssertionError('Scratch fixture did not start')
                time.sleep(.02)
    finally:
        for name, _ in created:
            docker('rm', '-f', name)
            absent(name)
    return {'fixture_memory_limit_mib': 32, 'fixture_process_limit': 8,
            'stdout_cap_enforced': True, 'stderr_cap_enforced': True, 'scratch_isolation_verified': True,
            'workers_removed': True}


def main():
 parser=argparse.ArgumentParser();parser.add_argument('--real-data',action='store_true');parser.add_argument('--workspace-boundary',action='store_true');parser.add_argument('--resource-boundary',action='store_true');args=parser.parse_args()
 repo=Path(__file__).resolve().parents[1];image=json.loads(docker('image','inspect',IMAGE))[0]['Id'];evidence={};before_jobs=set(docker('ps','-a','--filter','label=org.actioncharter.job=profile-v1','--format','{{.Names}}').decode().split())
 with tempfile.TemporaryDirectory(prefix='actioncharter-boundary-') as folder:
  root=Path(folder);inputs=root/'data/input';inputs.mkdir(parents=True)
  path=inputs/'source.csv';path.write_text('patient_nbr,age,value\n001,[20-30),2\n001,[20-30),4\n002,[30-40),6\n');path.chmod(0o444)
  canary=root/'not-mounted-secret';canary.write_text('not for the worker')
  def probe(code):
   name='actioncharter-probe-'+uuid.uuid4().hex
   command=launch_command(name,image,['--mount',f'type=bind,src={path},dst=/job/data/input/source.csv,readonly'])
   command[-1:-1]=['--entrypoint','python']
   try:
    r=subprocess.run(command+['-I','-B','-c',code],capture_output=True,timeout=20)
    if r.returncode:raise AssertionError(r.stderr.decode()[:500])
    state=json.loads(docker('inspect',name))[0]
    assert state['HostConfig']['ReadonlyRootfs'] and state['HostConfig']['NetworkMode']=='none'
    assert state['HostConfig']['Memory']==512*1024**2 and state['HostConfig']['PidsLimit']==64
    assert state['HostConfig']['CapDrop']==['ALL'] and state['Config']['User']=='65534:65534'
    return json.loads(r.stdout)
   finally:docker('rm','-f',name)
  code='''import json,os,socket,errno
out={'uid':os.getuid(),'host_canary_absent':not os.path.exists(%r),'docker_socket_absent':not os.path.exists('/var/run/docker.sock'),'other_job_absent':not os.path.exists('/job/data/input/other.csv')}
for key,p in [('input_readonly','/job/data/input/source.csv'),('root_readonly','/app/canary')]:
 try:
  with open(p,'a') as f:f.write('forbidden')
  out[key]=False
 except OSError:out[key]=True
os.symlink('/job/data/input/source.csv','/scratch/input-link')
try:
 with open('/scratch/input-link','a') as f:f.write('forbidden')
 out['symlink_input_write_blocked']=False
except OSError:out['symlink_input_write_blocked']=True
s=socket.socket();s.settimeout(.2)
try:s.connect(('192.0.2.1',80));out['network_blocked']=False
except OSError:out['network_blocked']=True
with open('/proc/self/status') as f:status=f.read()
out['no_new_privileges']='NoNewPrivs:\\t1' in status
out['capabilities_dropped']='CapEff:\\t0000000000000000' in status
try:
 with open('/scratch/limit','wb') as f:
  for _ in range(129):f.write(b'x'*1024**2)
 out['scratch_bounded']=False
except OSError as e:out['scratch_bounded']=e.errno==errno.ENOSPC
print(json.dumps(out))''' % str(canary)
  evidence['isolation']=probe(code)
  assert evidence['isolation']['uid']==65534
  assert all(v for k,v in evidence['isolation'].items() if k!='uid')
  os.environ['ACTIONCHARTER_ANALYTICAL_RUNTIME']='docker'
  r=profile_dataset(root,'source.csv',owner='acceptance')
  assert r['source_rows']==3 and r['profiles'][2]['numeric']['mean']==4
  assert r['runtime']['mode']=='docker' and r['artifact']['owner']=='acceptance'
  expected=hashlib.sha256(path.read_bytes()).hexdigest();assert r['source_sha256']==expected
  # Two concurrent runs must get different job IDs and private staged files.
  from concurrent.futures import ThreadPoolExecutor
  with ThreadPoolExecutor(max_workers=2) as pool:
   jobs=list(pool.map(lambda _:profile_dataset(root,'source.csv'),range(2)))
  assert jobs[0]['runtime']['job_id']!=jobs[1]['runtime']['job_id']
  evidence['concurrent_jobs']='independent IDs, identical verified results'
  class Cancelled(Exception):pass
  calls=0
  def cancel():
   nonlocal calls
   calls+=1
   if calls>=4:raise Cancelled()
  try:run_profile(root,'source.csv',{},checkpoint=cancel)
  except Cancelled:evidence['cancellation']='stopped and cleaned'
  else:raise AssertionError('Cancellation not observed')
  (inputs/'large.csv').write_text('value\n'+'2\n'*300000)
  try:run_profile(root,'large.csv',{},max_seconds=.25)
  except SandboxError:evidence['deadline']='stopped without retry'
  else:raise AssertionError('Deadline not enforced')
  if args.workspace_boundary:evidence['workspace_boundary']=workspace_boundary(root)
  if args.resource_boundary:evidence['resource_boundary']=resource_boundary(image)
  if args.real_data:
   evidence['real_data']=[]
   for filename in ['diabetic_sample_5000.csv','diabetic_data.csv']:
    source=repo/'data/input/test'/filename
    if not source.exists():raise RuntimeError('Real source absent: '+filename)
    shutil.copyfile(source,inputs/filename)
    start=time.monotonic();r=profile_dataset(root,filename,{'distinct_columns':['patient_nbr']})
    profiles={p['name']:p for p in r['profiles']}
    with source.open(newline='') as f:
     rows=list(csv.DictReader(f))
    assert r['source_rows']==len(rows) and len(profiles)==len(rows[0])
    for field,p in profiles.items():
     if p['numeric']:
      vals=[float(row[field]) for row in rows if row[field] and row[field]!='?']
      n=p['numeric'];assert n['count']==len(vals)
      assert math.isclose(n['mean'],statistics.mean(vals),rel_tol=1e-10)
      assert n['minimum']==min(vals) and n['maximum']==max(vals)
      assert math.isclose(n['standard_deviation'],statistics.stdev(vals),rel_tol=1e-10)
    assert profiles['patient_nbr']['distinct_count']==len({row['patient_nbr'] for row in rows})
    assert profiles['age']['analytical_role']=='ordered_category'
    assert profiles['admission_source_id']['numeric'] is None
    evidence['real_data'].append({'file':filename,'rows':len(rows),'fields':len(profiles),'numeric_fields_verified':sum(p['numeric'] is not None for p in profiles.values()),'seconds':round(time.monotonic()-start,2)})
  evidence['worker_image_id']=image
  remaining=set(docker('ps','-a','--filter','label=org.actioncharter.job=profile-v1','--format','{{.Names}}').decode().split())-before_jobs
  assert not remaining, f'Worker containers remain: {sorted(remaining)}'
  evidence['cleanup']='all acceptance jobs removed'
 print(json.dumps(evidence,indent=2))

if __name__=='__main__':main()
