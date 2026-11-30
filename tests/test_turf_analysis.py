"""Pinned Turf coverage and governed JSON-only workflow behavior."""

import json
import shutil
import subprocess

import pytest

from geoagent_harness.data.spatial.skills.turf_analysis import RUNTIME, turf_analysis, turf_catalog
from tests.test_current_workflow import project, result, stored_request, execute_request
from geoagent_harness.task_actions.workflow import prepare_workflow, execute_workflow


@pytest.fixture
def turf_runtime():
    if not shutil.which('node') or not (RUNTIME / 'node_modules/@turf/turf').exists():
        pytest.skip('Install the pinned interface dependencies to exercise Turf')


def test_pinned_catalog_accounts_for_every_top_level_export(turf_runtime):
    script = "import * as turf from '@turf/turf'; console.log(JSON.stringify(Object.fromEntries(Object.entries(turf).map(([name,value])=>[name,typeof value]))));"
    exports = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', script], cwd=RUNTIME))
    catalog = turf_catalog()
    assert catalog['version'] == '7.4.0'
    assert set(catalog['exports']) == set(exports)
    assert {name for name, mode in catalog['exports'].items() if mode != 'internal'} == {
        name for name, kind in exports.items() if kind == 'function'
    }
    assert set(catalog['exports'].values()) == {'operation', 'seeded', 'adapted', 'internal'}


def test_turf_distance_through_review_execute_and_report(project, turf_runtime):
    from geoagent_harness.capabilities.recipes.execution.handoff import handoff

    (project / 'data/input/station.geojson').write_text(json.dumps({
        'type': 'Point', 'coordinates': [179, 0],
    }))
    proposal = result()
    proposal.plan.steps[0].skill = 'turf_analysis'
    proposal.plan.steps[0].arguments = {
        'operation': 'distance', 'input_paths': ['data/input/station.geojson'],
        'parameters': [{'$input': 0}, [-179, 0], {'units': 'kilometers'}],
    }
    request = stored_request(project, proposal)
    review = prepare_workflow(request, project_root=project)
    assert review['approval_required_step_ids'] == []
    run = execute_workflow(execute_request(request, review), project_root=project)
    assert run['status'] == 'completed', run
    outcome = run['step_results'][0]['outcome']
    assert outcome['result'] == pytest.approx(222.39016)
    assert '| distance | 7.4.0 |' in handoff({**run, 'steps': run['step_results']})['analytical_markdown']
    assert not list((project / 'data/output').iterdir())


def polygon(x):
    return {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Polygon', 'coordinates': [
        [[x, 0], [x + 1, 0], [x + 1, 1], [x, 1], [x, 0]],
    ]}}


@pytest.mark.parametrize('name,parameters,expected', [
    ('bearing', [[0, 0], [1, 0]], 90),
    ('booleanTouches', [polygon(0), polygon(1)], True),
    ('intersect', [{'type': 'FeatureCollection', 'features': [polygon(0), polygon(2)]}], None),
    ('union', [{'type': 'FeatureCollection', 'features': [polygon(0), polygon(1)]}], 'Feature'),
    ('buffer', [{'type': 'Point', 'coordinates': [0, 0]}, 2, {'units': 'kilometers'}], 'Feature'),
    ('pointGrid', [[0, 0, 0.1, 0.1], 5], 'FeatureCollection'),
    ('nearestPoint', [[0, 0], {'type': 'FeatureCollection', 'features': [
        {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Point', 'coordinates': [1, 0]}},
        {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Point', 'coordinates': [2, 0]}},
    ]}], 'Feature'),
])
def test_turf_representative_families(tmp_path, turf_runtime, name, parameters, expected):
    outcome = turf_analysis({'operation': name, 'parameters': parameters}, tmp_path)
    observed = outcome['result']
    assert (observed.get('type') if isinstance(observed, dict) else observed) == expected
    assert outcome['empty'] == (expected is None)


def test_turf_seed_and_authority_limits(tmp_path, turf_runtime):
    arguments = {'operation': 'randomPoint', 'parameters': [2]}
    with pytest.raises(ValueError, match='explicit seed'):
        turf_analysis(arguments, tmp_path)
    one = turf_analysis({**arguments, 'seed': 42}, tmp_path)
    assert one == turf_analysis({**arguments, 'seed': 42}, tmp_path)
    assert len(one['result']['features']) == 2
    for operation in ('exec', 'meta', 'constructor'):
        with pytest.raises(ValueError, match='supported Turf operation'):
            turf_analysis({'operation': operation, 'parameters': []}, tmp_path)
    with pytest.raises(ValueError, match='under data/input'):
        turf_analysis({'operation': 'bbox', 'parameters': [{'$input': 0}],
                       'input_paths': ['/etc/passwd']}, tmp_path)
    with pytest.raises(ValueError, match='reserved object key'):
        turf_analysis({'operation': 'bbox', 'parameters': [{'__proto__': {}}]}, tmp_path)


def test_turf_data_adapters_cover_iterators_validators_and_index(tmp_path, turf_runtime):
    point = {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Point', 'coordinates': [0, 0]}}
    collection = {'type': 'FeatureCollection', 'features': [point]}

    def call(operation, *parameters):
        return turf_analysis({'operation': operation, 'parameters': list(parameters)}, tmp_path)['result']

    assert call('featureEach', collection) == [[point, 0]]
    assert call('coordReduce', collection, 'count') == 1
    assert call('validateBBox', [-1, -1, 1, 1]) == {'valid': True}
    assert call('geojsonRbush', collection, [-1, -1, 1, 1])['features'] == [{**point, 'bbox': [0, 0, 0, 0]}]
    assert call('geojsonRbush', collection, [1, 1, 2, 2])['features'] == []


def test_turf_moran_index_preserves_upstream_statistics(tmp_path, turf_runtime):
    coordinates = [[0, 0], [0.01, 0], [0, 0.01], [0.01, 0.01], [0.02, 0], [0.02, 0.01]]
    features = [{'type': 'Feature', 'properties': {'v': index + 1},
                 'geometry': {'type': 'Point', 'coordinates': position}}
                for index, position in enumerate(coordinates)]
    output = turf_analysis({'operation': 'moranIndex', 'parameters': [
        {'type': 'FeatureCollection', 'features': features},
        {'inputField': 'v', 'threshold': 1_000_000, 'binary': True},
    ]}, tmp_path)['result']
    assert output['moranIndex'] == pytest.approx(-0.2)
    assert output['expectedMoranIndex'] == pytest.approx(-0.2)


def overlay_proposal(project, *, disjoint=False):
    for name, x in [('district', 0), ('zone', 2 if disjoint else 0.5)]:
        (project / 'data/input' / f'{name}.geojson').write_text(json.dumps(polygon(x)))
    proposal = result()
    from geoagent_harness.contracts.planning import PlanStep
    proposal.plan.steps = [
        PlanStep(step_id='step_1', skill='turf_analysis', purpose='Find the overlapping polygon',
                 arguments={'operation': 'intersect',
                            'input_paths': ['data/input/district.geojson', 'data/input/zone.geojson'],
                            'parameters': [{'type': 'FeatureCollection', 'features': [{'$input': 0}, {'$input': 1}]}]}),
        PlanStep(step_id='step_2', skill='turf_analysis', purpose='Measure the computed intersection',
                 depends_on=['step_1'], arguments={'operation': 'area', 'parameters': [{'$step': 'step_1'}]}),
    ]
    return proposal


@pytest.mark.parametrize('shorthand', [False, True])
def test_turf_intersection_area_chains_results_through_workflow(project, turf_runtime, shorthand):
    import math
    from geoagent_harness.capabilities.recipes.execution.handoff import handoff

    proposal = overlay_proposal(project)
    if shorthand:
        proposal.plan.steps[0].arguments['parameters'] = [{'$input': 0}, {'$input': 1}]
    request = stored_request(project, proposal)
    review = prepare_workflow(request, project_root=project)
    assert review['approval_required_step_ids'] == []
    run = execute_workflow(execute_request(request, review), project_root=project)
    assert run['status'] == 'completed', run
    first, second = run['step_results']
    assert first['outcome']['result']['geometry']['type'] == 'Polygon'
    expected = 6371008.8**2 * math.radians(0.5) * math.sin(math.radians(1))
    assert second['outcome']['result'] == pytest.approx(expected, rel=1e-12)
    assert second['outcome']['source_steps'] == ['step_1']
    report = handoff({**run, 'steps': run['step_results']})['analytical_markdown']
    assert 'Upstream Turf results: step_1' in report
    assert not list((project / 'data/output').iterdir())


@pytest.mark.parametrize('reference,dependencies', [
    ({'$step': 'step_1'}, []),
    ({'$step': 'step_2'}, ['step_1']),
    ({'$step': 'step_999'}, ['step_1']),
    ({'$step': 'step_1', 'result': 10}, ['step_1']),
])
def test_turf_invalid_step_binding_is_rejected_before_execution(project, reference, dependencies):
    proposal = overlay_proposal(project)
    proposal.plan.steps[1].depends_on = dependencies
    proposal.plan.steps[1].arguments['parameters'] = [reference]
    with pytest.raises(ValueError, match='Turf.*reference'):
        stored_request(project, proposal)
    assert not (project / 'inspection-runs').exists()


def test_turf_empty_result_stops_before_downstream_calculation(project, turf_runtime):
    from geoagent_harness.contracts.errors import InterfaceApiError
    from geoagent_harness.task_actions.workflow import inspection_inventory

    request = stored_request(project, overlay_proposal(project, disjoint=True))
    review = prepare_workflow(request, project_root=project)
    with pytest.raises(InterfaceApiError, match='step_2: Upstream Turf step step_1 has no usable result'):
        execute_workflow(execute_request(request, review), project_root=project)
    [run] = inspection_inventory(project_root=project)['records']
    assert run['status'] == 'failed'
    assert len(run['step_results']) == 1
    assert run['step_results'][0]['outcome']['empty'] is True
    assert 'Upstream Turf step step_1 has no usable result' in run['finding']


def test_turf_line_buffer_can_feed_polygon_overlay(project, turf_runtime):
    import math
    from geoagent_harness.contracts.planning import PlanStep

    proposal = overlay_proposal(project)
    (project / 'data/input/road.geojson').write_text(json.dumps({
        'type': 'LineString', 'coordinates': [[-1, 0.5], [2, 0.5]],
    }))
    proposal.plan.steps.insert(0, PlanStep(
        step_id='step_1', skill='turf_analysis', purpose='Buffer the road corridor',
        arguments={'operation': 'buffer', 'input_paths': ['data/input/road.geojson'],
                   'parameters': [{'$input': 0}, 100, {'units': 'kilometers'}]},
    ))
    intersection = proposal.plan.steps[1]
    intersection.step_id = 'step_2'
    intersection.depends_on = ['step_1']
    intersection.arguments['input_paths'] = ['data/input/district.geojson']
    intersection.arguments['parameters'] = [{
        'type': 'FeatureCollection', 'features': [{'$input': 0}, {'$step': 'step_1'}],
    }]
    measurement = proposal.plan.steps[2]
    measurement.step_id = 'step_3'
    measurement.depends_on = ['step_2']
    measurement.arguments['parameters'] = [{'$step': 'step_2'}]
    request = stored_request(project, proposal)
    review = prepare_workflow(request, project_root=project)
    run = execute_workflow(execute_request(request, review), project_root=project)
    assert run['status'] == 'completed', run
    assert [step['step_id'] for step in run['step_results']] == ['step_1', 'step_2', 'step_3']
    expected = 6371008.8**2 * math.radians(1) * math.sin(math.radians(1))
    assert run['step_results'][-1]['outcome']['result'] == pytest.approx(expected, rel=1e-12)
