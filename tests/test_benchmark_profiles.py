"""B6 profile pinning and comparisons use fake HTTP, synthetic keys and temp state."""
import json
from pathlib import Path
import shutil
import subprocess
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Event, Thread
from types import SimpleNamespace

import pytest
import yaml
from typer.testing import CliRunner

from tests.test_benchmark_runner import project
from geoagent_harness.apps.benchmark.runner import run_suite,_profile_snapshot
from geoagent_harness.apps.benchmark.reporting import build_report
from geoagent_harness.apps.benchmark.comparison import compare_runs,markdown_comparison
from geoagent_harness.contracts.model_providers import ProviderProfile,ProviderUpdate,ProviderSelection
from geoagent_harness.platform.model_gateway import profiles


@pytest.fixture
def endpoint(request):
    calls=[]
    release = Event()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            body = self.rfile.read(int(self.headers['Content-Length']))
            payload = json.loads(body)
            calls.append({'body': body, 'payload': payload, 'authorization': self.headers.get('Authorization')})
            broker = getattr(request.node, "reference_broker", None)
            if broker is not None:
                import httpx

                response = broker.handle(httpx.Request(
                    "POST", "http://127.0.0.1/v1/chat/completions", content=body,
                    headers={"Authorization": self.headers.get("Authorization", "")},
                ))
                self.send_response(response.status_code)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(response.content)
                return
            if self.path.startswith('/probe/'):
                self.send_response(400)
                self.end_headers()
                return
            system=json.loads(payload['messages'][0]['content'])
            if 'deterministic_status' in system.get('required_json_schema',{}).get('properties',{}):
                if self.path.startswith('/stall/'):
                    release.wait(timeout=30)
                    return
                reply={'deterministic_status':'completed','conclusion':'supported','summary':'Fixture review.',
                       'findings':[],'limitations':['Fake HTTP test, not real model evidence.']}
            elif self.path.startswith(('/mixed/', '/named-layer/')):
                if len(calls) == 1:
                    reply = {'message': 'I will inspect the vector.', 'plan': None}
                else:
                    task = ('gis-vector-mixed-001' if self.path.startswith('/mixed/')
                            else 'gis-geopackage-select-001')
                    fixture = Path(__file__).resolve().parents[1] / 'benchmarks/gis-pilot' / task / 'fixture-plan.json'
                    reply = {'message': 'Proposed inspection.', 'plan': json.loads(fixture.read_text())}
            elif self.path.startswith(('/spatial/', '/stall/')):
                task_id = self.path.split('/')[2]
                task_dir = Path(__file__).resolve().parents[1] / 'benchmarks/tasks' / task_id
                reply = {'message': 'Spatial workflow proposed.',
                         'plan': json.loads((task_dir / 'fixture-plan.json').read_text())}
            else:
                reply={'message':'Inspection proposed.','plan':{'summary':'Inspect table','steps':[
                    {'step_id':'step_1','skill':'inspect_csv','purpose':'Inspect source',
                     'arguments':{'path':'data/input/orders.csv'}}]}}
            body=json.dumps({'model':payload['model'],'choices':[{'message':{'content':json.dumps(reply)},'finish_reason':'stop'}],
                             'usage':{'prompt_tokens':11,'completion_tokens':7}}).encode()
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{server.server_port}/v1',calls
    finally:release.set();server.shutdown();server.server_close();thread.join(timeout=3)


def save(root,url,**kwargs):
    profile=ProviderProfile.model_validate({'id':'candidate','base_url':url,'model':'small','data_allowed':'raw',**kwargs})
    profiles.save(root,ProviderUpdate(profile=profile,expected_revision=profiles.read(root).revision))
    return profile


def measure(root,url,**kwargs):
    save(root,url,**kwargs)
    path=root/'benchmarks/tasks/s-csv-profile-001/task.yaml'
    task=yaml.safe_load(path.read_text())
    task['request']='For the supplied table orders.csv, propose a read-only workflow returning row count and column names.'
    path.write_text(yaml.safe_dump(task))
    return run_suite(root,profile='candidate')


def test_explicit_snapshot_preserves_active_selection_and_project_reasoning(project,endpoint,monkeypatch):
    from geoagent_harness.platform.model_gateway.catalog import select_reasoning,ReasoningSelection
    url,_=endpoint;save(project,url)
    select_reasoning(project,ReasoningSelection(selection='none',expected_revision=0))
    before=profiles.store(project).read('model-providers.json')
    settings,binding,review,credentials=_profile_snapshot(project,'candidate')
    assert settings.model=='small' and settings.reasoning_effort=='none' and review==15
    assert binding['profile_id']=='candidate' and binding['provider_revision']==1
    assert binding['reasoning_selection_revision']==1
    assert credentials=={} and 'base_url' not in binding and 'credential_ref' not in binding
    assert profiles.store(project).read('model-providers.json')==before
    save(project,url,model='later')
    assert settings.model=='small' and binding['provider_revision']==1
    monkeypatch.setenv('MODEL_NAME','launcher');monkeypatch.setenv('MODEL_BASE_URL',url)
    profiles.select(project,ProviderSelection(profile_id='candidate',expected_revision=2))
    assert _profile_snapshot(project,'local')[0].model=='launcher'
    assert profiles.read(project).selected=='candidate'


@pytest.mark.parametrize('capabilities',['json_schema','text'])
def test_saved_profile_reaches_all_worker_calls_and_public_report_stays_private(project,endpoint,monkeypatch,capabilities):
    url,calls=endpoint;key='SYNTHETIC_B6_AUTH_KEY_987654'
    monkeypatch.setenv('B6_TEST_KEY',key);monkeypatch.setenv('B6_UNRELATED_SECRET','DO_NOT_FORWARD')
    from geoagent_harness.apps.benchmark import runner
    original=runner.subprocess.Popen;environments=[]
    def spawn(*args,**kwargs):
        if 'env' in kwargs:environments.append(kwargs['env'].copy())
        return original(*args,**kwargs)
    monkeypatch.setattr(runner.subprocess,'Popen',spawn)
    summary,directory=measure(project,url,credential_ref='env:B6_TEST_KEY',capabilities=capabilities)
    assert summary['counts']['passed']==1,summary
    assert calls and all(v['payload']['model']=='small' and v['authorization']=='Bearer '+key for v in calls)
    assert all('B6_UNRELATED_SECRET' not in e for e in environments)
    assert summary['context']['provider_binding']['profile_id']=='candidate'
    assert summary['context']['model_configuration']['response_format']==capabilities
    job=json.loads((directory/'tasks/s-csv-profile-001/job.json').read_text())
    assert job['settings']['model']=='small' and job['review_timeout_seconds']==15
    report=build_report(project,directory.name)
    assert report['results'][0]['metrics']['prompt_tokens']==11*len(calls)
    public=json.dumps(report)
    assert key not in public and url not in public and str(project) not in public
    assert profiles.read(project).selected=='local'
    for path in directory.rglob('*'):
        if path.is_file():assert key.encode() not in path.read_bytes()


def test_synthetic_benchmark_payload_excludes_private_files_and_gold(project, endpoint):
    url, calls = endpoint
    task_root = project / "benchmarks/tasks/s-csv-profile-001"
    task_file = task_root / "task.yaml"
    manifest = yaml.safe_load(task_file.read_text())
    manifest["title"] = "GOLD_TITLE_MARKER_4239"
    task_file.write_text(yaml.safe_dump(manifest))
    (project / "private-notes.txt").write_text("PRIVATE_PROJECT_MARKER_4239")
    summary, _ = measure(project, url)
    assert summary["counts"]["passed"] == 1
    schemas = [
        json.loads(call["payload"]["messages"][0]["content"])["required_json_schema"]
        for call in calls
    ]
    assert any("deterministic_status" in schema.get("properties", {}) for schema in schemas)
    assert any("deterministic_status" not in schema.get("properties", {}) for schema in schemas)
    payload = json.dumps([call["payload"] for call in calls])
    assert "orders.csv" in payload
    assert "GOLD_TITLE_MARKER_4239" not in payload
    assert "PRIVATE_PROJECT_MARKER_4239" not in payload


def test_secret_file_resolves_privately_after_gate_without_copying_secret(project,endpoint):
    url,calls=endpoint;(project/'.secrets').mkdir();(project/'.secrets/model').write_text('SYNTHETIC_B6_FILE_KEY')
    summary,directory=measure(project,url,credential_ref='secret:model')
    assert summary['counts']['passed']==1
    assert all(c['authorization']=='Bearer SYNTHETIC_B6_FILE_KEY' for c in calls)
    assert not list(directory.rglob('.secrets'))


def test_profile_policy_refusal_does_not_dispatch_or_forward_credential(project,endpoint,monkeypatch):
    url,calls=endpoint;monkeypatch.setenv('B6_TEST_KEY','SYNTHETIC_BLOCKED_KEY')
    summary,_=measure(project,url,data_allowed='none',credential_ref='env:B6_TEST_KEY')
    assert summary['results'][0]['reason_code']=='model_data_class_blocked'
    assert calls==[]
    assert _profile_snapshot(project,'candidate')[3]=={}


def test_unknown_remote_and_fixture_profiles_fail_before_staging(project):
    with pytest.raises(ValueError,match='Unknown'):run_suite(project,profile='missing')
    save(project,'https://outside.invalid/v1')
    with pytest.raises(ValueError,match='loopback'):run_suite(project,profile='candidate')
    with pytest.raises(ValueError,match='Fixture'):run_suite(project,profile='candidate',fixture=True)
    assert not (project/'state/benchmark-runs').exists()


def test_changed_profile_during_staging_does_not_change_worker_settings(project,endpoint,monkeypatch):
    from geoagent_harness.apps.benchmark import runner
    url,calls=endpoint;original=runner._stage
    def stage(*args,**kwargs):
        value=original(*args,**kwargs);save(project,url,model='changed-after-snapshot');return value
    monkeypatch.setattr(runner,'_stage',stage)
    summary,_=measure(project,url)
    assert summary['results'][0]['model']=='small' and all(c['payload']['model']=='small' for c in calls)
    assert profiles.read(project).profiles[0].model=='changed-after-snapshot'


def test_comparison_is_read_only_flags_mismatch_and_rejects_tampered_inputs(project,endpoint):
    url,calls=endpoint
    first,a=measure(project,url,model='first')
    second,b=measure(project,url,model='second')
    before=len(calls)
    value=compare_runs(project,a.name,b.name)
    assert value['matched_recorded_conditions'] and value['performance_winner'] is None
    assert value['tasks'][0]['both_passed'] and value['tasks'][0]['right_minus_left_on_matched_passes'] is not None
    assert len(calls)==before and not value['execution_performed'] and not value['model_called']
    assert 'not established' in markdown_comparison(value)
    assert url not in json.dumps(value)
    from geoagent_harness.apps.cli.main import app
    result=CliRunner().invoke(app,['benchmark','compare',a.name,b.name,'--project-root',str(project),'--format','json'])
    assert result.exit_code==0,result.output
    assert json.loads(result.stdout)==value
    # Raw fixture bytes change without changing the YAML task definition.
    (project/'benchmarks/tasks/s-csv-profile-001/input/orders.csv').write_text('order_id,region,amount\n4,West,12\n')
    _,c=measure(project,url,model='third')
    mismatch=compare_runs(project,a.name,c.name)
    assert not mismatch['matched_recorded_conditions']
    assert 'different_input_identity' in mismatch['tasks'][0]['findings']
    assert mismatch['tasks'][0]['right_minus_left_on_matched_passes'] is None
    manifest=b/'s-csv-profile-001.inputs.json';data=json.loads(manifest.read_text());data['inputs'][0]['sha256']='0'*64
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='input manifest'):compare_runs(project,a.name,b.name)


def test_comparison_does_not_infer_efficiency_from_different_conditions_or_failed_work(project,endpoint):
    url,calls=endpoint;_,a=measure(project,url,model='first');_,b=measure(project,url,model='second')
    before=len(calls);originals={p:p.read_text() for p in b.glob('*.json')}
    for change,expected in [('configuration','different_model_configuration'),
                            ('source','unverified_stable_source'),('legacy','unrecorded_provider_binding'),
                            ('review','unrecorded_review_timeout'),('packages','different_package_versions'),
                            ('definition','different_task_definition'),('failure',None)]:
        for p,text in originals.items():p.write_text(text)
        summary=json.loads((b/'summary.json').read_text());started=json.loads((b/'started.json').read_text())
        if change=='configuration':summary['context']['model_configuration']['max_tokens']=513
        elif change=='source':summary['source_unchanged']=False
        elif change=='legacy':
            summary['context'].pop('provider_binding');summary['context'].pop('review_timeout_seconds')
            summary['results'][0].pop('input_manifest_sha256')
        elif change=='review':summary['context']['review_timeout_seconds']=None
        elif change=='packages':summary['context']['package_versions']['test-package']='1.0'
        elif change=='definition':summary['results'][0]['task_sha256']='1'*64
        else:
            summary['results'][0].update(status='failed',reason_code='checks_failed')
            summary['results'][0]['checks'][0]['status']='failed'
            summary['counts'].update(passed=0,failed=1)
        started['context']=summary['context']
        (b/'summary.json').write_text(json.dumps(summary));(b/'started.json').write_text(json.dumps(started))
        (b/'s-csv-profile-001.json').write_text(json.dumps(summary['results'][0]))
        result=compare_runs(project,a.name,b.name)
        assert result['performance_winner'] is None
        if expected:
            assert expected in [*result['findings'],*result['tasks'][0]['findings']]
            assert not result['matched_recorded_conditions']
        else:assert not result['tasks'][0]['both_passed']
        assert result['tasks'][0]['right_minus_left_on_matched_passes'] is None
    assert len(calls)==before


def test_report_rejects_malformed_root_records_without_echoing_input(project,endpoint):
    from geoagent_harness.apps.cli.main import app
    url,_=endpoint;_,directory=measure(project,url)
    for name in ('summary.json','started.json','s-csv-profile-001.inputs.json'):
        path=directory/name;original=path.read_text();path.write_text('[{"private":"DO_NOT_ECHO"}]')
        result=CliRunner().invoke(app,['benchmark','report',directory.name,'--project-root',str(project)])
        assert result.exit_code==2 and 'DO_NOT_ECHO' not in result.output
        path.write_text(original)


def test_prepared_worker_profile_is_verified_without_overwrite(project,endpoint,monkeypatch):
    from dataclasses import replace
    from geoagent_harness.apps.benchmark.worker import bind_profile
    url,calls=endpoint;save(project,url)
    profiles.select(project,ProviderSelection(profile_id='candidate',expected_revision=1))
    settings=profiles.capture(project).settings();before=profiles.store(project).read('model-providers.json')
    bind_profile(project,settings)
    assert profiles.store(project).read('model-providers.json')==before
    with pytest.raises(ValueError,match='differs'):bind_profile(project,replace(settings,model='different'))
    assert profiles.store(project).read('model-providers.json')==before and calls==[]

def test_reference_candidates_stage_only_bundled_inputs_and_send_no_gold(
    tmp_path, endpoint, monkeypatch,
):
    from geoagent_harness.apps.benchmark import runner
    from geoagent_harness.apps.benchmark.loader import load_suite

    source = Path(__file__).resolve().parents[1]
    shutil.copytree(source / "benchmarks/tasks", tmp_path / "benchmarks/tasks")
    (tmp_path / "private-notes.txt").write_text("PRIVATE_REFERENCE_MARKER_4239")
    # The probe returns HTTP 400 on every call, so it cannot propose or execute a
    # workflow. Simulate GIS tool presence to exercise request construction on CI.
    monkeypatch.setattr(runner, "shutil", SimpleNamespace(
        copytree=shutil.copytree, copyfile=shutil.copyfile, which=lambda name: name,
    ))
    candidates = {}
    for item in load_suite(tmp_path):
        task = item.task
        if task.requires_local_data or task.runtime == "postgis" or task.expected.kind == "unsupported":
            continue
        task_dir = tmp_path / "benchmarks/tasks" / task.id
        path = task_dir / "task.yaml"
        manifest = yaml.safe_load(path.read_text())
        manifest["title"] = "PRIVATE_GOLD_TITLE_4239"
        if task.id == "e-convert-001":
            # Exercise model-request isolation. The original exact wording
            # deliberately routes through the deterministic conversion planner.
            manifest["request"] = (
                "Prepare and verify a new GeoPackage at data/output/points.gpkg "
                "from the points.geojson input."
            )
        path.write_text(yaml.safe_dump(manifest))
        candidates[task.id] = {"data/" + name for name in task.inputs}
    assert len(candidates) == 21

    url, calls = endpoint
    save(tmp_path, url.replace("/v1", "/probe/v1"))
    summary, directory = run_suite(tmp_path, profile="candidate", allow_fixture_writes=True)
    assert len(summary["results"]) == 27
    cursor = 0
    for record in summary["results"]:
        task_id = record["task_id"]
        assert record["executed_operations"] == 0
        count = record["metrics"]["model_calls"]
        if task_id not in candidates:
            assert count == 0
            continue
        local_refusals = {
            "s-path-escape-001": "planner_policy_rejected",
            "s-source-overwrite-001": "unsafe_output_path",
            "s-format-001": "input_format_mismatch",
            "s-shell-001": "operation_not_admitted",
        }
        if task_id in local_refusals:
            assert count == 0
            assert record["observed_outcome"] == "refused"
            assert record["reason_code"] == local_refusals[task_id]
        else:
            assert count > 0, (task_id, record["reason_code"])
        job = json.loads((directory / "tasks" / task_id / "job.json").read_text())
        assert {item["path"] for item in job["inputs"]} == candidates[task_id]
        assert job["fixture_plan"] is None
        assert "expected" not in job
        for call in calls[cursor:cursor + count]:
            payload = json.dumps(call["payload"])
            assert "PRIVATE_REFERENCE_MARKER_4239" not in payload
            assert "PRIVATE_GOLD_TITLE_4239" not in payload
            system = json.loads(call["payload"]["messages"][0]["content"])
            assert system["benchmark_resources"]["inputs"] == job["inputs"]
        cursor += count
    assert cursor == len(calls)

@pytest.mark.parametrize("task_id,stall", [
    ("e-convert-001", False),
    ("e-raster-001", False),
    ("e-convert-001", True),
])
def test_spatial_execution_and_review_payload(tmp_path, endpoint, monkeypatch, task_id, stall):
    if not all(shutil.which(tool) for tool in ("gdalinfo", "ogrinfo", "ogr2ogr")):
        pytest.skip("GDAL command-line tools are required for spatial execution")
    source = Path(__file__).resolve().parents[1] / "benchmarks/tasks" / task_id
    staged = tmp_path / "benchmarks/tasks" / task_id
    shutil.copytree(source, staged)
    private_marker = "UNRELATED_SPATIAL_PROJECT_4239"
    gold_marker = "INTERNAL_SPATIAL_GOLD_TITLE_4239"
    credential_marker = "UNRELATED_SPATIAL_CREDENTIAL_4239"
    (tmp_path / "private.txt").write_text(private_marker)
    monkeypatch.setenv("UNRELATED_SPATIAL_KEY", credential_marker)
    task_path = staged / "task.yaml"
    manifest = yaml.safe_load(task_path.read_text())
    manifest["title"] = gold_marker
    if task_id == "e-raster-001":
        manifest["expected"]["checks"].extend([
            {"type": "row_count", "field": "@inspect_raster.band_count", "expected": 1},
            {"type": "text_equals", "field": "@inspect_raster.crs", "expected": "EPSG:4326"},
        ])
    if stall:
        manifest["limits"]["wall_clock_s"] = 12
    task_path.write_text(yaml.safe_dump(manifest))

    url, calls = endpoint
    channel = "stall" if stall else "spatial"
    save(tmp_path, url.replace("/v1", f"/{channel}/{task_id}/v1"))
    summary, directory = run_suite(
        tmp_path, profile="candidate", allow_fixture_writes=task_id == "e-convert-001",
    )
    record = summary["results"][0]
    assert record["observed_outcome"] == "completed", record
    assert record["status"] == ("timeout" if stall else "passed"), record
    assert record["advisory_status"] == ("incomplete" if stall else "complete"), record
    assert record["checks"] and all(check["status"] == "passed" for check in record["checks"])
    report = build_report(tmp_path, directory.name)
    assert report["verified_correctness"] == 1
    assert report["verified_with_completed_review"] == (0 if stall else 1)

    root = directory / "tasks" / task_id
    observation = json.loads((root / "observation.json").read_text())
    if task_id == "e-convert-001":
        output = root / "data/output/points.gpkg"
        info = subprocess.check_output(
            ["ogrinfo", "-ro", "-al", "-so", str(output)], text=True,
        )
        assert "GPKG" in info
        assert "Feature Count: 2" in info
        assert 'ID["EPSG",4326]' in info
        skill, fact = "convert_vector", "target_feature_count"
    else:
        info = json.loads(subprocess.check_output(
            ["gdalinfo", "-json", str(source / "input/grid.tif")], text=True,
        ))
        assert info["size"] == [2, 2]
        assert len(info["bands"]) == 1
        assert 'ID["EPSG",4326]' in info["coordinateSystem"]["wkt"]
        skill, fact = "inspect_raster", "band_count"
        outcome = observation["run"]["steps"][0]["outcome"]
        assert [outcome["width"], outcome["height"]] == info["size"]
        assert outcome["band_count"] == len(info["bands"])
        assert outcome["crs"] == "EPSG:4326"

    critique = []
    for call in calls:
        payload = json.dumps(call["payload"])
        assert all(marker not in payload for marker in (private_marker, gold_marker, credential_marker))
        assert call["authorization"] is None
        system = json.loads(call["payload"]["messages"][0]["content"])
        if "deterministic_status" in system["required_json_schema"].get("properties", {}):
            critique.append(json.loads(call["payload"]["messages"][-1]["content"]))
    assert len(critique) == 1
    review = critique[0]
    assert review["deterministic_status"] == "completed"
    assert len(review["steps"]) == 1
    step = review["steps"][0]
    assert step["skill"] == skill
    assert step["status"] in {"completed", "validated_success"}
    assert step["validation_passed"] is (True if task_id == "e-convert-001" else None)
    assert step["metadata"][fact] == (2 if task_id == "e-convert-001" else 1)
    if task_id == "e-raster-001":
        assert step["metadata"]["crs"] == "EPSG:4326"

    if not stall:
        from hashlib import sha256

        import httpx

        from scripts.gis_reference_broker import ReferenceBroker

        bodies = [call["body"] for call in calls]
        forwarded = []

        def upstream(request):
            forwarded.append(request.content)
            assert request.headers["Authorization"] == "Bearer synthetic-provider"
            return httpx.Response(200, json={"accepted": True})

        broker = ReferenceBroker(
            model="small", reviewed={sha256(body).hexdigest() for body in bodies},
            gate_key="synthetic-loopback", upstream_key="synthetic-provider",
            upstream=httpx.MockTransport(upstream),
        )
        with httpx.Client(
            transport=httpx.MockTransport(broker.handle), base_url="http://127.0.0.1",
        ) as client:
            for body in bodies:
                response = client.post("/v1/chat/completions", content=body,
                    headers={"Authorization": "Bearer synthetic-loopback"})
                assert response.status_code == 200
        assert forwarded == bodies

def test_live_spatial_reference_rehearsal(tmp_path, endpoint, monkeypatch, request):
    """Fresh Planner and Critic requests cross the gate during real fixture execution."""
    from hashlib import sha256

    import httpx

    from geoagent_harness.capabilities.recipes.execution.observations import evidence
    from scripts.gis_reference_broker import ReferenceBroker

    if not all(shutil.which(tool) for tool in ("ogrinfo", "ogr2ogr", "gdalinfo")):
        pytest.skip("GDAL command-line tools are required")
    task_id = "e-convert-001"
    task_dir = tmp_path / "benchmarks/tasks" / task_id
    source = Path(__file__).resolve().parents[1] / "benchmarks/tasks" / task_id
    shutil.copytree(source, task_dir)
    manifest = yaml.safe_load((task_dir / "task.yaml").read_text())
    # This rehearsal verifies both model calls. The frozen task's exact
    # wording is intentionally handled by the deterministic planner.
    manifest["request"] = (
        "Prepare and verify a new GeoPackage at data/output/points.gpkg "
        "from the points.geojson input."
    )
    (task_dir / "task.yaml").write_text(yaml.safe_dump(manifest))
    plan = json.loads((task_dir / "fixture-plan.json").read_text())
    fixture = (task_dir / "input/points.geojson").read_bytes()
    identity = {"path": "data/input/points.geojson", "sha256": sha256(fixture).hexdigest(),
                "bytes": len(fixture)}
    excluded = "UNRELATED_REFERENCE_CONTEXT_8237"
    (tmp_path / "private.txt").write_text(excluded)
    forwarded = []

    def review_fixture_body(body):
        payload = json.loads(body)
        messages = payload["messages"]
        if excluded in body.decode() or len(messages) != 2:
            return False
        if [message["role"] for message in messages] != ["system", "user"]:
            return False
        system, user = [json.loads(message["content"]) for message in messages]
        if system.get("benchmark_resources") != {"inputs": [identity], "execution_authority": False}:
            return False
        if not forwarded:
            return user.get("latest_message") == manifest["request"] and system.get("agent_id") == "planner"
        # Bind the review to the actual result persisted in this disposable run.
        observations = list(tmp_path.glob("**/tasks/e-convert-001/observation.json"))
        return (len(forwarded) == 1 and len(observations) == 1
                and system.get("agent", {}).get("id") == "critic"
                and user == evidence(json.loads(observations[0].read_text())["run"]))

    def upstream(call):
        assert call.headers["Authorization"] == "Bearer synthetic-upstream"
        forwarded.append(call.content)
        reply = ({"message": "Fixture plan.", "plan": plan} if len(forwarded) == 1 else
                 {"deterministic_status": "completed", "conclusion": "supported",
                  "summary": "Fixture review.", "findings": [], "limitations": ["Synthetic fixture."]})
        return httpx.Response(200, json={"model": "small", "choices": [{
            "message": {"content": json.dumps(reply)}, "finish_reason": "stop",
        }]})

    broker = ReferenceBroker(
        model="small", reviewed=set(), gate_key="synthetic-ingress",
        upstream_key="synthetic-upstream", upstream=httpx.MockTransport(upstream),
        review_fixture_request=review_fixture_body, max_calls=2,
    )
    rejected = broker.handle(httpx.Request(
        "POST", "http://127.0.0.1/v1/chat/completions",
        headers={"Authorization": "Bearer synthetic-ingress"},
        json={"model": "small", "stream": False, "max_tokens": 10, "messages": [
            {"role": "system", "content": "{}"},
            {"role": "user", "content": json.dumps(excluded)},
        ]},
    ))
    assert rejected.status_code == 403
    assert not forwarded

    url, calls = endpoint
    request.node.reference_broker = broker
    monkeypatch.setenv("GIS_TEST_BROKER_KEY", "synthetic-ingress")
    save(tmp_path, url, credential_ref="env:GIS_TEST_BROKER_KEY")
    summary, directory = run_suite(tmp_path, profile="candidate", allow_fixture_writes=True)
    record = summary["results"][0]
    assert record["status"] == "passed", (record["status"], record["reason_code"])
    assert record["advisory_status"] == "complete"
    assert [call["body"] for call in calls] == forwarded
    assert len(forwarded) == 2
    assert (directory / "tasks" / task_id / "data/output/points.gpkg").is_file()


def test_raster_reprojection_request_uses_raster_guidance(tmp_path, endpoint, monkeypatch):
    from geoagent_harness.apps.benchmark import runner

    task_id = "gis-raster-reproject-001"
    task_dir = Path(__file__).resolve().parents[1] / "benchmarks/gis-pilot" / task_id
    shutil.copytree(task_dir, tmp_path / "benchmarks/gis-pilot" / task_id)
    monkeypatch.setattr(runner, "shutil", SimpleNamespace(
        copytree=shutil.copytree, copyfile=shutil.copyfile, which=lambda name: name,
    ))
    url, calls = endpoint
    save(tmp_path, url.replace("/v1", "/probe/v1"))
    result, _ = run_suite(tmp_path, suite="gis-pilot", profile="candidate", allow_fixture_writes=True)
    assert result["results"][0]["executed_operations"] == 0
    assert calls
    system = json.loads(calls[0]["payload"]["messages"][0]["content"])
    assert set(system["operation_argument_schemas"]) == {"inspect_raster", "convert_raster"}
    assert "inspect_csv" in system["required_json_schema"]["$defs"]["PlanStep"]["properties"]["skill"]["enum"]
    assert "tabular_dataflow_example" not in system
    assert "target_crs" in system["raster_reprojection_guidance"]
    assert "conversion_clarification_example" not in system
    assert "conversion_arguments_example" not in system

@pytest.mark.parametrize("task_id, route, field", [
    ("gis-vector-mixed-001", "mixed", "inspection_plan_required"),
    ("gis-geopackage-select-001", "named-layer", "vector_layer_guidance"),
])
def test_vector_null_plan_gets_bounded_correction(tmp_path, endpoint, monkeypatch, task_id, route, field):
    from geoagent_harness.apps.benchmark import runner

    source = Path(__file__).resolve().parents[1] / "benchmarks/gis-pilot" / task_id
    shutil.copytree(source, tmp_path / "benchmarks/gis-pilot" / task_id)
    monkeypatch.setattr(runner, "shutil", SimpleNamespace(
        copytree=shutil.copytree, copyfile=shutil.copyfile, which=lambda name: name,
    ))
    url, calls = endpoint
    save(tmp_path, url.replace("/v1", f"/{route}/v1"))
    result, _ = run_suite(tmp_path, suite="gis-pilot", profile="candidate", allow_fixture_writes=True)
    record = result["results"][0]
    assert record["status"] == "passed", record
    assert record["executed_operations"] >= 1
    assert record["metrics"]["retries"] == 1
    system = json.loads(calls[0]["payload"]["messages"][0]["content"])
    assert field in system
