"""Read-only analytical requests retain real analysis but avoid writer schemas."""
from geoagent_harness.agents.roles.planner.prompt_scope import schema_scope
import json
import pytest
from tests.test_task_agents import project

REQUEST = '''Inspect data/input/test/diabetic_sample_5000.csv.
Return row count, column names, observed types, missing-value counts,
distinct encounter_id and patient_nbr counts, and descriptive statistics
for time_in_hospital. Treat encounter_id and patient_nbr as identifiers,
not numerical measurements. Preserve all rows. No writes.'''
AVAILABLE=['inspect_csv','select_csv_columns','aggregate_csv','export_csv',
           'inspect_vector','import_csv_to_postgres']

def test_analytical_inspection_focuses_only_schema_even_with_explicit_selection():
    for selected in (False,True):
        assert schema_scope(REQUEST,AVAILABLE,selected=selected)==['inspect_csv']
    assert len(AVAILABLE)==6  # This is descriptive scope, not an authority allowlist.

def test_analytical_inspection_does_not_hide_existing_workflow_or_new_actions():
    assert 'select_csv_columns' in schema_scope(REQUEST,AVAILABLE,['select_csv_columns'])
    assert 'export_csv' in schema_scope(REQUEST+' Export the results.',AVAILABLE)
    assert 'inspect_vector' in schema_scope(REQUEST+' Also inspect vector lines.geojson.',AVAILABLE)
    assert 'import_csv_to_postgres' in schema_scope(REQUEST+' Load it into PostgreSQL.',AVAILABLE)

def test_actual_model_request_keeps_analysis_and_timeout_is_not_retried(project):
    from geoagent_harness.task_actions.conversation import conversation_turn, TurnRequest
    from geoagent_harness.platform.model_gateway.client import ModelClientError
    requests=[]
    class TimeoutClient:
        def complete(self,request):
            requests.append(request)
            raise ModelClientError.timeout()
    with pytest.raises(ModelClientError):
        conversation_turn(TurnRequest(action='turn',conversation_id='f'*32,
            message=REQUEST.replace('data/input/test/diabetic_sample_5000.csv','data/input/sample_orders.csv')),
            project_root=project,model_client=TimeoutClient())
    assert len(requests)==1
    system=json.loads(requests[0].messages[0].content)
    assert set(system['operation_argument_schemas'])=={'inspect_csv'}
    assert 'analysis' in system['operation_argument_schemas']['inspect_csv']['properties']
    assert 'select_csv_columns' in system['available_skills']
    assert 'select_csv_columns' not in system['operation_argument_schemas']
    if 'deferred_operation_schema_ids' in system:
        assert 'select_csv_columns' in system['deferred_operation_schema_ids']
    else:
        assert 'correction' in system['schema_scope_note']
    assert not (project/'approvals').exists()

def test_raster_reprojection_focus_keeps_mixed_and_existing_workflows_broad():
    available = ["inspect_raster", "convert_raster", "inspect_csv", "inspect_vector"]
    request = "Reproject grid.tif to EPSG:3857 and save data/output/grid.tif."
    assert schema_scope(request, available) == ["inspect_raster", "convert_raster"]
    assert schema_scope(request, available, ["inspect_csv"]) == available
    assert schema_scope(request, available, selected=True) == ["inspect_raster", "convert_raster"]
    assert schema_scope(request + " Also inspect points.geojson.", available) == available

def test_named_geopackage_layer_describes_vector_contracts_only():
    available = ["inspect_vector", "convert_vector", "inspect_csv", "inspect_raster"]
    request = "Convert only the survey layer in layers.gpkg to data/output/points.gpkg."
    assert schema_scope(request, available, selected=True) == available[:2]
    assert schema_scope(request + " Also inspect grid.tif.", available) == available
    assert schema_scope(request, available, ["inspect_csv"]) == available


GIS_REQUEST = (
    "Inspect `gis_demo_layers.gpkg`, then export only the `survey` layer to "
    "`data/output/gis_demo_survey.gpkg` and verify the result. In the outcome, "
    "summarize the source layer and output feature counts, CRS, geometry type, extent, "
    "and counts of missing or invalid geometries. List the checks that actually ran "
    "and flag any facts you couldn’t verify."
)


def test_demo_inspect_then_export_focuses_vector_contracts():
    available = ["inspect_vector", "convert_vector", "inspect_csv", "inspect_raster", "generate_report"]
    assert schema_scope(GIS_REQUEST, available) == available[:2]
    assert schema_scope(GIS_REQUEST + " Generate a report file.", available) == available
    assert schema_scope(GIS_REQUEST + " Also inspect grid.tif.", available) == available


def test_gis_demo_request_uses_focused_model_instructions(project):
    from pathlib import Path
    from geoagent_harness.task_actions.conversation import conversation_turn, TurnRequest
    from geoagent_harness.platform.model_gateway.client import ModelClientError

    source = Path(__file__).resolve().parents[1] / "benchmarks/gis-pilot/gis-geopackage-select-001/input/layers.gpkg"
    (project / "data/input/gis_demo_layers.gpkg").write_bytes(source.read_bytes())
    payloads = []

    class TimeoutClient:
        def complete(self, request):
            payloads.append((json.loads(request.messages[0].content), request.response_schema))
            raise ModelClientError.timeout()

    with pytest.raises(ModelClientError):
        conversation_turn(TurnRequest(action="turn", conversation_id="e"*32, message=GIS_REQUEST),
                          project_root=project, model_client=TimeoutClient())
    assert len(payloads) == 1
    payload, response_schema = payloads[0]
    assert payload["prompt_profile"] == "geopackage-layer-focused-v1"
    assert set(payload["operation_argument_schemas"]) == {"inspect_vector", "convert_vector"}
    assert any("source_layer" in rule for rule in payload["mandatory_rules"])
    assert "tabular_dataflow_example" not in payload
    branches = response_schema["$defs"]["PlanStep"]["anyOf"]
    for skill in ("inspect_vector", "convert_vector"):
        branch = next(item for item in branches if item["properties"]["skill"].get("const") == skill)
        assert branch["properties"]["arguments"]["properties"]["path"]["const"] == "data/input/gis_demo_layers.gpkg"


def test_geopackage_source_substitution_is_rejected_without_approval(project):
    from pathlib import Path
    from geoagent_harness.platform.model_gateway.schemas import ModelResult
    from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn
    from geoagent_harness.agents.roles.planner.agent import PlannerAgentError

    source = Path(__file__).resolve().parents[1] / "benchmarks/gis-pilot/gis-geopackage-select-001/input/layers.gpkg"
    for name in ("gis_demo_layers.gpkg", "decoy.gpkg"):
        (project / "data/input" / name).write_bytes(source.read_bytes())

    class SubstitutingClient:
        def complete(self, request):
            return ModelResult(model="fixture", content=json.dumps({
                "message": "Proposed layer export.",
                "plan": {"summary": "Layer export", "steps": [{
                    "step_id": "step_1", "skill": "inspect_vector", "purpose": "Inspect source",
                    "arguments": {"path": "data/input/gis_demo_layers.gpkg"},
                }, {
                    "step_id": "step_2", "skill": "convert_vector", "purpose": "Export survey",
                    "arguments": {"path": "data/input/decoy.gpkg", "source_layer": "survey",
                                  "target_path": "data/output/gis_demo_survey.gpkg"},
                }]},
            }))

    with pytest.raises(PlannerAgentError) as failure:
        conversation_turn(TurnRequest(action="turn", conversation_id="c"*32, message=GIS_REQUEST),
                          project_root=project, model_client=SubstitutingClient())
    assert any("step_2 (convert_vector) field path" in finding and "gis_demo_layers.gpkg" in finding
               for finding in failure.value.findings), failure.value.findings
    assert not (project / "data/output/gis_demo_survey.gpkg").exists()


ROAD_LENGTH_REQUEST = (
    "Calculate the total length of all roads in `roads.gpkg`. Follow the road geometries, "
    "report the total in kilometres, and state which layer and CRS you used. Keep the source read-only."
)


def test_road_length_scope_distinguishes_total_from_other_spatial_requests():
    available = ["inspect_vector", "measure_vector_geometry", "turf_analysis", "measure_lines_by_region"]
    assert schema_scope(ROAD_LENGTH_REQUEST, available) == ["measure_vector_geometry"]
    assert schema_scope("Calculate the distance of all the roads in roads.gpkg.", available) == ["measure_vector_geometry"]
    for message in (
        "Calculate the length of each road in roads.gpkg.",
        "Calculate the distance between two points in roads.gpkg.",
        "Calculate the total length of all roads in roads.gpkg using Turf.",
        "Calculate the total length of roads in roads.gpkg by district.",
    ):
        assert schema_scope(message, available) == available


def test_road_length_request_binds_path_metric_and_kilometres(project):
    import geopandas as gpd
    from shapely.geometry import LineString
    from geoagent_harness.platform.model_gateway.client import ModelClientError
    from geoagent_harness.task_actions.conversation import conversation_turn, TurnRequest

    gpd.GeoDataFrame(geometry=[LineString([(0, 0), (300, 400)])], crs=32618).to_file(
        project / "data/input/roads.gpkg", layer="roads")
    calls = []

    class TimeoutClient:
        def complete(self, request):
            calls.append((json.loads(request.messages[0].content), request.response_schema))
            raise ModelClientError.timeout()

    with pytest.raises(ModelClientError):
        conversation_turn(TurnRequest(action="turn", conversation_id="d"*32, message=ROAD_LENGTH_REQUEST),
                          project_root=project, model_client=TimeoutClient())
    [(system, schema)] = calls
    assert system["prompt_profile"] == "vector-length-focused-v1"
    assert set(system["operation_argument_schemas"]) == {"measure_vector_geometry"}
    [step] = schema["$defs"]["WorkflowPlan"]["properties"]["steps"]["prefixItems"]
    props = step["properties"]["arguments"]["properties"]
    assert {key: props[key]["const"] for key in ("path", "metric", "length_unit")} == {
        "path": "data/input/roads.gpkg", "metric": "length", "length_unit": "km",
    }


def test_inline_geographic_distance_focuses_turf_with_exact_positions():
    from geoagent_harness.agents.roles.planner.prompt_scope import requested_geographic_distance

    request = "How far apart are the WGS84 points [179, 0] and [-179, 0]? Give the distance in kilometres."
    available = ["measure_vector_geometry", "turf_analysis"]
    assert schema_scope(request, available) == ["turf_analysis"]
    assert requested_geographic_distance(request) == [[179, 0], [-179, 0], {"units": "kilometers"}]
    assert schema_scope(request + " Also report bearing.", available) == available
    assert requested_geographic_distance(request.replace("[179, 0]", "[200, 0]")) is None


def test_inline_distance_cannot_return_an_unmeasured_answer(project):
    from geoagent_harness.agents.roles.planner.agent import PlannerAgentError
    from geoagent_harness.platform.model_gateway.schemas import ModelResult
    from geoagent_harness.task_actions.conversation import conversation_turn, TurnRequest

    class GuessingClient:
        def complete(self, request):
            return ModelResult(model="fixture", content=json.dumps({
                "message": "It is 39,940.5 km.", "plan": None,
            }))

    request = "How far apart are the WGS84 points [179, 0] and [-179, 0]? Give the distance in km."
    with pytest.raises(PlannerAgentError) as failure:
        conversation_turn(TurnRequest(action="turn", conversation_id="a"*32, message=request),
                          project_root=project, model_client=GuessingClient())
    assert any("not a recorded calculation" in finding for finding in failure.value.findings)


def test_turf_planner_repairs_missing_file_and_intermediate_bindings(project):
    from geoagent_harness.platform.model_gateway.schemas import ModelResult
    from geoagent_harness.task_actions.conversation import conversation_turn, TurnRequest

    for filename in ('district.geojson', 'zone.geojson'):
        (project / 'data/input' / filename).write_text('{"type":"FeatureCollection","features":[]}')
    observed = []

    class Client:
        def complete(self, request):
            observed.append(json.loads(request.messages[0].content))
            first = {'operation': 'intersect', 'parameters': []}
            second = {'operation': 'area', 'parameters': []}
            if len(observed) == 2:
                first['input_paths'] = ['data/input/district.geojson', 'data/input/zone.geojson']
                first['parameters'] = [{'type': 'FeatureCollection', 'features': [{'$input': 0}, {'$input': 1}]}]
                second['parameters'] = [{'$step': 'step_1'}]
            return ModelResult(model='fixture', content=json.dumps({
                'message': 'Review the two-step plan.',
                'plan': {'summary': 'Measure overlap', 'steps': [
                    {'step_id': 'step_1', 'skill': 'turf_analysis', 'purpose': 'Intersect', 'arguments': first},
                    {'step_id': 'step_2', 'skill': 'turf_analysis', 'purpose': 'Measure', 'arguments': second,
                     'depends_on': ['step_1']},
                ]},
            }))

    response = conversation_turn(TurnRequest(
        action='turn', conversation_id='b'*32, allowed_skill_ids=['turf_analysis'],
        message='Using Turf, intersect district.geojson and zone.geojson. Feed the computed intersection into the area step.',
    ), project_root=project, model_client=Client())
    assert observed[0]['prompt_profile'] == 'turf-workflow-focused-v1'
    assert len(observed) == 2
    assert response['planner_result']['plan']['steps'][1]['arguments']['parameters'] == [{'$step': 'step_1'}]
    assert not response['execution_performed']


def test_three_layer_exposure_focus_preserves_explicit_export():
    from geoagent_harness.agents.roles.planner.prompt_scope import schema_scope

    available = ["inspect_vector", "measure_lines_by_region", "convert_vector"]
    request = (
        "Using roads.gpkg, districts.gpkg and hazards.gpkg, calculate total road length "
        "and percentage exposed within each district."
    )
    assert schema_scope(request, available) == ["measure_lines_by_region"]
    assert schema_scope(request + " Also export the clipped roads.", available) == available


def test_exposure_planner_repairs_prose_only_reply(project):
    from geoagent_harness.platform.model_gateway.schemas import ModelResult
    from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn

    for filename in ("roads.geojson", "districts.geojson", "hazards.geojson"):
        (project / "data/input" / filename).write_text('{"type":"FeatureCollection","features":[]}')
    calls = []

    class Client:
        def complete(self, request):
            calls.append(request)
            plan = None if len(calls) == 1 else {"summary": "Measure exposure", "steps": [{
                "step_id": "step_1", "skill": "measure_lines_by_region", "purpose": "Measure exposure",
                "arguments": {"path": "roads.geojson", "right_path": "districts.geojson",
                              "mask_path": "hazards.geojson", "region_key": "district"},
            }]}
            return ModelResult(model="fixture", content=json.dumps({
                "message": "The analysis would measure roads within each district.", "plan": plan,
            }))

    reply = conversation_turn(TurnRequest(
        action="turn", conversation_id="e" * 32,
        message="Using roads.geojson, districts.geojson and hazards.geojson, calculate road length "
                "and percentage exposed within each district. District identifier is district.",
    ), project_root=project, model_client=Client())
    assert len(calls) == 2
    assert reply["proposal_changed"]
    assert reply["planner_result"]["plan"]["steps"][0]["skill"] == "measure_lines_by_region"
    assert not reply["execution_performed"]


def test_exposure_planner_repairs_reused_source(project):
    from geoagent_harness.platform.model_gateway.schemas import ModelResult
    from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn

    for filename in ("roads.geojson", "districts.geojson", "hazards.geojson"):
        (project / "data/input" / filename).write_text('{"type":"FeatureCollection","features":[]}')
    calls = []

    class Client:
        def complete(self, request):
            calls.append(request)
            return ModelResult(model="fixture", content=json.dumps({
                "message": "Review the proposed measurement.",
                "plan": {"summary": "Measure district exposure", "steps": [{
                    "step_id": "step_1", "skill": "measure_lines_by_region", "purpose": "Measure exposure",
                    "arguments": {"path": "roads.geojson", "right_path": "districts.geojson",
                                  "mask_path": "districts.geojson" if len(calls) == 1 else "hazards.geojson",
                                  "region_key": "district"},
                }]},
            }))

    reply = conversation_turn(TurnRequest(
        action="turn", conversation_id="f" * 32,
        message="Using roads.geojson, districts.geojson and hazards.geojson, calculate road length "
                "and percentage exposed within each district. District identifier is district.",
    ), project_root=project, model_client=Client())
    assert len(calls) == 2
    assert reply["planner_result"]["plan"]["steps"][0]["arguments"]["mask_path"] == "data/input/hazards.geojson"


def test_boston_managed_street_exposure_uses_focused_schema():
    available = ["inspect_vector", "measure_lines_by_region"]
    request = (
        "Use test/boston/boston_roads.gpkg, test/boston/boston_districts.gpkg (district identifier DISTRICT), "
        "and test/boston/boston_hazards.gpkg. For each district, calculate total managed-street kilometres, "
        "kilometres inside the modeled 2070 1% coastal flood extent, and the percentage exposed. "
        "Rank the districts by both measures and explain the difference. Keep the workflow read-only."
    )
    assert schema_scope(request, available) == ["measure_lines_by_region"]


def test_explicit_dxf_conversion_uses_vector_schemas():
    from geoagent_harness.agents.roles.planner.prompt_scope import focus_geopackage_layer_instructions

    request = (
        'Convert data/input/test/JPII-c.dxf to data/output/jpii_c_phase2_final.gpkg '
        'using source CRS EPSG:25830 with deterministic validation. Create a new file only. '
        'Do not overwrite an existing file or write to a database.'
    )
    available = ['inspect_vector', 'convert_vector', 'inspect_csv', 'load_vector_to_postgis']
    assert schema_scope(request, available) == available[:2]
    assert schema_scope(request + ' Then load it into PostGIS.', available) == available
    system = {'operation_argument_schemas': dict.fromkeys(available[:2])}
    focus_geopackage_layer_instructions(system, dxf=True)
    assert system['prompt_profile'] == 'dxf-conversion-focused-v1'
    assert any('source_epsg' in rule for rule in system['mandatory_rules'])
