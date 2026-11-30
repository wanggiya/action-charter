"""Run pinned Turf operations through the bounded, data-only worker."""

import json
from pathlib import Path
import shutil
import subprocess

from geoagent_harness.contracts.recipes import TurfAnalysisArguments
from geoagent_harness.contracts.graph import turf_step_references
from geoagent_harness.data.discovery.input import check_task_input

RUNTIME = Path(__file__).resolve().parents[5] / 'interface'
WORKER = RUNTIME / 'runtime/turf-worker.mjs'
CATALOG = RUNTIME / 'runtime/turf-exports.json'
INPUT_LIMIT = 1_000_000


class TurfDependencyError(ValueError):
    """A selected upstream calculation cannot supply a value."""


def turf_catalog():
    try:
        return json.loads(CATALOG.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {'version': '7.4.0', 'exports': {}}


def _input_values(value, sources, step_results=None, depth=0):
    if depth > 32:
        raise ValueError('Turf argument nesting exceeds 32 levels.')
    if isinstance(value, list):
        return [_input_values(item, sources, step_results, depth + 1) for item in value]
    if isinstance(value, dict):
        if '$step' in value and step_results is not None:
            result = step_results.get(value['$step'])
            if (not isinstance(result, dict) or result.get('turf_version') != '7.4.0'
                    or result.get('empty') is not False or 'result' not in result):
                raise TurfDependencyError(f"Upstream Turf step {value['$step']} has no usable result.")
            return result['result']
        if '$input' in value:
            index = value['$input']
            if set(value) != {'$input'} or type(index) is not int or not 0 <= index < len(sources):
                raise ValueError('Turf input references must select a declared input by index.')
            return sources[index]
        if {'__proto__', 'constructor', 'prototype'}.intersection(value):
            raise ValueError('Turf payload contains a reserved object key.')
        return {key: _input_values(item, sources, step_results, depth + 1) for key, item in value.items()}
    return value


def validate_turf_analysis(arguments, project_root):
    args = TurfAnalysisArguments.model_validate(arguments)
    catalog = turf_catalog()
    if not catalog['exports']:
        raise ValueError('Turf requires the pinned runtime assets in the ActionCharter checkout.')
    mode = catalog['exports'].get(args.operation)
    if mode not in {'operation', 'seeded', 'adapted'}:
        raise ValueError('Select a supported Turf operation from the catalog.')
    if mode == 'seeded' and args.seed is None:
        raise ValueError('Supply an explicit seed for a randomized Turf operation.')
    paths = [project_root / check_task_input(project_root=project_root, input_path=raw_path)
             for raw_path in args.input_paths]
    for path in paths:
        if path.suffix.lower() not in {'.json', '.geojson'}:
            raise ValueError('Turf file inputs must be JSON or GeoJSON.')
    return args, catalog['version'], paths


def turf_analysis(arguments, project_root, *, step_results=None):
    args, version, paths = validate_turf_analysis(arguments, project_root)
    executable = shutil.which('node')
    if not executable or not (RUNTIME / 'node_modules/@turf/turf/package.json').is_file():
        raise ValueError('Turf requires Node.js and the pinned project dependencies.')
    sources = []
    for path in paths:
        with path.open('rb') as stream:
            content = stream.read(INPUT_LIMIT + 1)
        if len(content) > INPUT_LIMIT:
            raise ValueError('Turf input exceeds the file size limit.')
        try:
            sources.append(_input_values(json.loads(content), []))
        except (UnicodeError, ValueError, RecursionError) as error:
            raise ValueError('Turf input must be bounded JSON data.') from error
    references = turf_step_references(args.parameters)
    parameters = _input_values(args.parameters, sources, step_results or {})
    # A list of explicit input references can represent one overlay collection.
    if (args.operation in {'intersect', 'union', 'difference'} and len(args.parameters) >= 2
            and all(isinstance(item, dict) and set(item) in ({'$input'}, {'$step'})
                    for item in args.parameters)):
        if not all(isinstance(item, dict) and item.get('type') == 'Feature' for item in parameters):
            raise ValueError('Overlay shorthand requires each reference to resolve to a GeoJSON Feature.')
        parameters = [{'type': 'FeatureCollection', 'features': parameters}]
    request = {'operation': args.operation, 'parameters': parameters, 'seed': args.seed}
    try:
        payload = json.dumps(request, allow_nan=False, separators=(',', ':')).encode()
    except (ValueError, RecursionError) as error:
        raise ValueError('Turf arguments must contain finite JSON values.') from error
    if len(payload) > INPUT_LIMIT:
        raise ValueError('Combined Turf arguments exceed the 1 MB input budget.')
    try:
        completed = subprocess.run(
            [executable, '--max-old-space-size=192', '--permission',
             f'--allow-fs-read={WORKER.parent}', f'--allow-fs-read={RUNTIME / "node_modules"}',
             str(WORKER)],
            input=payload, capture_output=True, timeout=15, cwd=RUNTIME,
            env={},
        )
    except FileNotFoundError as error:
        raise ValueError('Turf requires Node.js and the pinned project dependencies.') from error
    except subprocess.TimeoutExpired as error:
        raise ValueError('Turf exceeded the 15-second computation budget.') from error
    if completed.returncode:
        raise ValueError('Turf could not compute this result. Check argument order, geometry, units and output size.')
    try:
        result = json.loads(completed.stdout)
    except (ValueError, RecursionError) as error:
        raise ValueError('Turf did not return a bounded JSON result.') from error
    return {
        'operation': args.operation, 'turf_version': version, 'seed': args.seed,
        'input_paths': args.input_paths,
        **({'source_steps': sorted(references)} if references else {}),
        **result,
    }
