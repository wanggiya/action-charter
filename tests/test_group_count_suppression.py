import pytest
from tests.test_planner_conversation import project

from geoagent_harness.data.tabular.suppression import release_group_counts


def test_withhold_partition_with_a_small_cell():
    first = release_group_counts({('Small',): 10, ('Large',): 31})
    second = release_group_counts({('Different label',): 1, ('Large',): 550})
    assert first == second == {
        'minimum_cell_size': 11, 'status': 'withheld',
        'groups': [], 'denominator': None,
    }


def test_release_threshold_boundary_and_explicit_zero():
    result = release_group_counts({('B',): 11, ('A',): 22, ('C',): 0})
    assert result['status'] == 'released'
    assert result['denominator'] == 33
    assert result['groups'] == [
        {'key': ['A'], 'row_count': 22, 'proportion': 22 / 33},
        {'key': ['B'], 'row_count': 11, 'proportion': 11 / 33},
        {'key': ['C'], 'row_count': 0, 'proportion': 0},
    ]


def test_custom_threshold_and_empty_partition():
    assert release_group_counts({('A',): 10}, minimum=10)['status'] == 'released'
    assert release_group_counts({})['groups'] == []
    assert release_group_counts({('A',): 0})['groups'][0]['proportion'] is None


@pytest.mark.parametrize('count', [-1, True, 1.5])
def test_reject_invalid_counts(count):
    with pytest.raises(ValueError, match='nonnegative integers'):
        release_group_counts({('A',): count})


@pytest.mark.parametrize('minimum', [0, 1, True, 11.5])
def test_reject_invalid_minimum(minimum):
    with pytest.raises(ValueError, match='at least two'):
        release_group_counts({}, minimum=minimum)


def test_cli_release_never_echoes_withheld_data():
    import json

    from typer.testing import CliRunner

    from geoagent_harness.apps.cli.main import app

    partition = {'group_by': ['band'], 'cells': [
        {'key': ['Hidden label'], 'row_count': 10},
        {'key': ['Other label'], 'row_count': 29},
    ]}
    result = CliRunner().invoke(app, ['protected-group-counts', '-'], input=json.dumps(partition))
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout) == {
        'schema_version': 'protected-group-counts-v1', 'group_by': ['band'],
        'minimum_cell_size': 11, 'status': 'withheld', 'groups': [], 'denominator': None,
    }
    report = CliRunner().invoke(app, ['protected-group-counts', '-', '--markdown'], input=json.dumps(partition))
    assert report.exit_code == 0, report.output
    assert 'Withheld under the small-cell rule.' in report.stdout
    assert all(text not in report.stdout for text in ('Hidden label', 'Other label', '29', '39'))

    partition['cells'][0]['row_count'] = 11
    result = CliRunner().invoke(app, ['protected-group-counts', '-'], input=json.dumps(partition))
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)['denominator'] == 40


def test_recorded_release_refuses_replacement_and_keeps_only_public_result(tmp_path):
    import json

    from geoagent_harness.platform.storage.metadata import transaction
    from geoagent_harness.task_actions.protected_releases import read_release, record_release

    digest = 'a' * 64
    partition = {'group_by': ['band'], 'cells': [{'key': ['Private label'], 'row_count': 10}]}
    release = record_release(tmp_path, digest, partition)
    assert release == read_release(tmp_path, digest) == record_release(tmp_path, digest, partition)
    with transaction(tmp_path) as unit:
        stored = unit.records('protected_group_releases_v1').get(digest)
    assert json.loads(stored) == release
    assert 'Private label' not in stored
    with pytest.raises(ValueError, match='No verified protected release'):
        read_release(tmp_path, digest, verified_only=True)
    partition['cells'][0]['row_count'] = 11
    with pytest.raises(ValueError, match='already recorded'):
        record_release(tmp_path, digest, partition)
    assert read_release(tmp_path, digest)['status'] == 'withheld'


def test_csv_release_binds_the_actual_file_and_rejects_regrouping(tmp_path):
    import hashlib

    from geoagent_harness.task_actions.protected_releases import read_release, record_csv_release

    folder = tmp_path / 'data/input'
    folder.mkdir(parents=True)
    source = folder / 'fixture.csv'
    source.write_text('band,cohort\n' + 'Small,A\n' * 10 + 'Large,A\n' * 11)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()

    result = record_csv_release(tmp_path, 'fixture.csv', ['band'])
    assert result['source_sha256'] == digest
    assert result['source_binding'] == 'verified_full_csv'
    assert result['status'] == 'withheld'
    assert result['groups'] == [] and result['denominator'] is None
    assert result == read_release(tmp_path, digest, verified_only=True)
    with pytest.raises(ValueError, match='already recorded'):
        record_csv_release(tmp_path, 'fixture.csv', ['cohort'])
    assert read_release(tmp_path, digest) == result


def test_registered_csv_blocks_bounded_reads_even_if_bytes_change(tmp_path):
    from geoagent_harness.contracts.errors import InterfaceApiError
    from geoagent_harness.task_actions.protected_releases import record_csv_release
    from geoagent_harness.workspaces.sandbox.inspection import bounded_read

    folder = tmp_path / 'data/input'
    folder.mkdir(parents=True)
    path = folder / 'registered.csv'
    path.write_text('band\nA\n')
    record_csv_release(tmp_path, 'registered.csv', ['band'])
    for name in ('registered.csv', 'data/input/registered.csv'):
        with pytest.raises(InterfaceApiError, match='CSV is protected'):
            bounded_read(tmp_path, action='csv_discover', path=name)
    path.write_text('band\nB\n')
    with pytest.raises(InterfaceApiError, match='CSV is protected'):
        bounded_read(tmp_path, action='csv_discover', path='registered.csv')


@pytest.mark.parametrize('count', [10, 11])
def test_registered_csv_planner_replies_from_release_without_model(project, count):
    from geoagent_harness.task_actions.conversation import TurnRequest, conversation_turn
    from geoagent_harness.task_actions.protected_releases import record_csv_release

    folder = project / 'data/input'
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / 'registered.csv'
    source.write_text('band\n' + 'Small group\n' * count + 'Large group\n' * 11)
    saved = record_csv_release(project, 'registered.csv', ['band'])
    source.write_text('band\nChanged value\n')

    class NoModel:
        def complete(self, request):
            pytest.fail('Opening the saved release should not call the model')

    response = conversation_turn(TurnRequest(
        action='turn', conversation_id='d' * 32,
        message='Inspect registered.csv. Return row count. No writes.',
    ), project_root=project, model_client=NoModel())
    reply = response['messages'][-1]['content']
    assert saved['source_sha256'] in reply
    assert 'Changed value' not in reply
    if count == 10:
        assert 'Withheld under the small-cell rule' in reply
        assert 'Small group' not in reply and 'Total rows' not in reply
    else:
        assert 'Small group: 11 rows (50.00%)' in reply
    assert response['planner_result'] is None and not response['execution_performed']


def test_protected_csv_blocks_direct_reads_and_historical_run_surfaces(tmp_path):
    import json

    from geoagent_harness.contracts.errors import InterfaceApiError
    from geoagent_harness.contracts.paths import TabularError
    from geoagent_harness.data.tabular.service import read_bytes
    from geoagent_harness.task_actions.protected_releases import record_csv_release
    from geoagent_harness.task_actions.workflow_runs import RunRequest, run_action

    folder = tmp_path / 'data/input'
    folder.mkdir(parents=True)
    (folder / 'example.csv').write_text('band\nSmall group\n')
    directory = tmp_path / 'workflow-state/interface-runs'
    directory.mkdir(parents=True)
    run = {
        'run_id': 'a' * 32, 'status': 'completed', 'started_at': '2026-11-29T00:00:00+00:00',
        'plan_sha256': 'b' * 64, 'steps': [
            {'arguments': {'path': 'data/input/example.csv'}, 'outcome': {'preview': ['Small group']}},
        ],
    }
    (directory / (run['run_id'] + '.json')).write_text(json.dumps(run))

    record_csv_release(tmp_path, 'example.csv', ['band'])
    with pytest.raises(TabularError, match='CSV is protected'):
        read_bytes(tmp_path, 'example.csv')

    for action in ('read', 'report', 'preview', 'table_analysis', 'execution_assistance', 'assess'):
        with pytest.raises(InterfaceApiError, match='references a protected CSV'):
            run_action(RunRequest(action=action, run_id=run['run_id']), project_root=tmp_path)
    assert run_action(RunRequest(action='list'), project_root=tmp_path)['records'] == []
