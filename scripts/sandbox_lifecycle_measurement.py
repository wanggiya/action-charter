"""Compare fresh and reused containers on a fixed, synthetic profile job."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import tempfile
import time
import uuid

from geoagent_harness.workspaces.sandbox.contracts import DatasetOptions
from geoagent_harness.workspaces.sandbox.manager import IMAGE, launch_command


WORKER = """
import sys
from pathlib import Path
try:
    exec(sys.argv[1], {'__name__': '__main__'})
finally:
    cgroup = Path('/sys/fs/cgroup/memory.peak')
    if cgroup.is_file():
        print('memory_peak_bytes=' + cgroup.read_text().strip(), file=sys.stderr)
"""
IDLE = "import time; time.sleep(90)"


def call(*args, payload=None):
    result = subprocess.run(['docker', *args], input=payload, capture_output=True,
                          text=True, timeout=30, check=False)
    if result.returncode:
        raise RuntimeError(f'Docker {args[0]} failed: {result.stderr.strip()}')
    return result


def milliseconds(start):
    return round((time.monotonic() - start) * 1000, 1)


def measure(image, runtime, fixture, payload, digest, attempts, worker_entry, *, reused, interrupt=False):
    name = 'actioncharter-p3-measure-' + uuid.uuid4().hex
    mount = ['--mount', f'type=bind,src={fixture},dst=/job/data/input/source.csv,readonly']
    flags = launch_command(name, image, mount)[2:-1]
    program = [IDLE] if reused or interrupt else [WORKER, worker_entry]
    start = time.monotonic()
    call('create', '--runtime', runtime, *flags, '--entrypoint', 'python',
         image, '-I', '-B', '-c', *program)
    create_ms = milliseconds(start)
    jobs = []
    startup_ms = None
    try:
        if reused or interrupt:
            start = time.monotonic()
            call('start', name)
            startup_ms = milliseconds(start)
        if interrupt:
            start = time.monotonic()
            call('kill', name)
            kill_ms = milliseconds(start)
        else:
            kill_ms = None
            for _ in range(attempts):
                start = time.monotonic()
                if reused:
                    result = call('exec', '-i', name, 'python', '-I', '-B', '-c', WORKER, worker_entry, payload=payload)
                else:
                    result = call('start', '-a', '-i', name, payload=payload)
                elapsed_ms = milliseconds(start)
                data = json.loads(result.stdout)
                if (data['source_sha256'] != digest or data['source_rows'] != 20000
                        or len(data['groups']) != 4):
                    raise RuntimeError('Profile failed synthetic fixture verification')
                memory = next((line.split('=', 1)[1] for line in result.stderr.splitlines()
                               if line.startswith('memory_peak_bytes=')), None)
                jobs.append({'job_ms': elapsed_ms, 'cgroup_peak_bytes': int(memory) if memory else None})
    finally:
        start = time.monotonic()
        call('rm', '-f', name)
        cleanup_ms = milliseconds(start)
        if call('ps', '-a', '--filter', f'name=^{name}$', '--format', '{{.Names}}').stdout.strip():
            raise RuntimeError('Measurement container remains after cleanup')
    return {'create_ms': create_ms, 'warm_container_start_ms': startup_ms, 'jobs': jobs,
            'kill_ms': kill_ms, 'cleanup_ms': cleanup_ms, 'container_removed': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', default='runc', choices=('runc', 'runsc', 'kata'))
    parser.add_argument('--attempts', type=int, choices=range(2, 11), default=5)
    parser.add_argument('--concurrent-fresh', action='store_true',
                        help='Measure a pair of fresh workers on the same fixture')
    args = parser.parse_args()
    host = json.loads(call('info', '--format', '{{json .Runtimes}}').stdout)
    if args.runtime not in host:
        parser.exit(2, f'Runtime {args.runtime} is not installed on the Docker host.\n')
    image = call('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip()
    entrypoint = json.loads(call('image', 'inspect', image, '--format', '{{json .Config.Entrypoint}}').stdout)
    if len(entrypoint) != 5 or entrypoint[:4] != ['python', '-I', '-B', '-c']:
        raise RuntimeError('Unsupported analytical worker entrypoint')
    worker_entry = entrypoint[4]
    options = DatasetOptions(group_by=['group'], numeric_columns=['value']).model_dump(mode='json')
    payload = json.dumps({'options': options, 'delimiter': ','})
    with tempfile.TemporaryDirectory(prefix='actioncharter-p3-fixture-') as directory:
        fixture = Path(directory) / 'profile.csv'
        fixture.write_text('group,value\n' + ''.join(f'{i % 4},{i}\n' for i in range(20000)))
        fixture.chmod(0o444)
        digest = hashlib.sha256(fixture.read_bytes()).hexdigest()
        fresh = [measure(image, args.runtime, fixture, payload, digest, 1, worker_entry, reused=False)
                 for _ in range(args.attempts)]
        reused = measure(image, args.runtime, fixture, payload, digest, args.attempts, worker_entry, reused=True)
        stopped = measure(image, args.runtime, fixture, payload, digest, 0, worker_entry, reused=False, interrupt=True)
        concurrent = None
        if args.concurrent_fresh:
            start = time.monotonic()
            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(measure, image, args.runtime, fixture, payload, digest,
                                    1, worker_entry, reused=False) for _ in range(2)]
                workers = [job.result() for job in jobs]
            concurrent = {'elapsed_ms': milliseconds(start), 'workers': workers}
        if hashlib.sha256(fixture.read_bytes()).hexdigest() != digest:
            raise RuntimeError('Measurement fixture changed')
    print(json.dumps({
        'runtime': args.runtime, 'image': image, 'fixture_sha256': digest,
        'concurrent_fresh': concurrent,
        'fresh': fresh, 'reused': reused, 'interruption_probe': stopped,
        'fresh_median_create_and_job_ms': statistics.median(row['create_ms'] + row['jobs'][0]['job_ms'] for row in fresh),
        'reused_median_job_ms': statistics.median(row['job_ms'] for row in reused['jobs']),
    }, indent=2))


if __name__ == '__main__':
    main()
