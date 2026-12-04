"""Pure analytical and technical documents from recorded workflow evidence."""
import hashlib
import json
from geoagent_harness.data.tabular.readiness import _cell, _table
from geoagent_harness.data.tabular.basic_profile import recorded_report


def _vector_conversion_section(identity, outcome, validation):
    checks = {check['name']: check for check in validation.get('checks', [])
              if isinstance(check, dict) and isinstance(check.get('name'), str)}
    metrics = (
        ('Features', 'feature_count_preserved'),
        ('CRS', 'crs_preserved'),
        ('Geometry types', 'geometry_type_preserved'),
        ('Extent', 'extent_preserved'),
        ('Null geometries', 'null_geometry_count_preserved'),
        ('Invalid geometries', 'invalid_geometry_count_preserved'),
    )
    metrics += tuple((label, key) for label, key in (
        ('Coordinate values, including Z', 'coordinates_preserved'),
        ('Attribute values, including CAD layer names', 'attribute_values_preserved'),
    ) if key in checks)
    return [
        '## ' + _cell(identity + ' · Vector layer conversion'),
        _table(['Recorded scope', 'Selected source', 'Output'], [
            ['File', validation.get('source', outcome.get('source')), validation.get('target', outcome.get('target'))],
            ['Layer', validation.get('source_layer', outcome.get('source_layer')),
             validation.get('target_layer', outcome.get('target_layer'))],
        ]),
        _table(['Measured fact', 'Source', 'Output'], [
            [label, checks.get(key, {}).get('expected'), checks.get(key, {}).get('actual')]
            for label, key in metrics
        ]),
        _table(['Recorded validation check', 'Result'], [
            [key.replace('_', ' '), {True: 'Passed', False: 'Failed'}.get(check.get('passed'))]
            for key, check in checks.items()
        ]) if checks else 'No validation checks were recorded for this step.',
    ]


def handoff(record):
    from geoagent_harness.contracts.redaction import redact_value
    record=redact_value(record)
    technical=['# Workflow technical handoff',_table(['Run','Plan SHA-256','Recorded status'],[[record.get('run_id','not recorded'),record.get('plan_sha256','not recorded'),record.get('status','unknown')]]),
        'Historical evidence, not a current target check or execution authority. A completed operation is not proof of analytical validity.']
    analytical=['# Analytical findings',
        'Each section preserves its own source, filters and denominator. Counts from repeated inspections are not added together. Interpretations and Critic assessments remain separate advisory records.']
    sources={};artifacts=[];omissions=[];reported=False
    exposure_map = None
    steps=record.get('steps',[])
    for step in steps:
        outcome=step.get('outcome') or {};identity=step['step_id'];skill=step.get('skill_id',step.get('skill','unknown'))
        technical += ['## '+_cell(identity+' · '+skill), 'Status: '+_cell(step.get('status','unknown'))]
        if outcome.get('preview_omitted'):
            technical += ['Recorded step detail was omitted by its display budget; consult original durable evidence. Missing detail is not a passing check.']
        for source in outcome.get('sources',[]):
            sources[source['path'],source['sha256']]=source
        if outcome.get('source_sha256') and outcome.get('source'):
            sources[outcome['source'],outcome['source_sha256']]={'path':outcome['source'],'sha256':outcome['source_sha256']}
        if outcome.get('output'):
            artifacts.append({'step_id':identity,**outcome['output']})
        if outcome.get('streaming_preparation'):
            technical += ['Preparation: '+_cell(json.dumps(outcome['streaming_preparation'],sort_keys=True))]
        if outcome.get('codebook_coverage'):
            technical += ['Codebook coverage: '+_cell(json.dumps(outcome['codebook_coverage'],sort_keys=True))]
        validation=step.get('validation_outcome') or {}
        technical += ['Validation: '+_cell(json.dumps(validation,sort_keys=True))]
        if skill == 'inspect_vector' and outcome.get('driver') == 'DXF' and outcome.get('layers'):
            analytical += [
                '## ' + _cell(identity + ' · CAD survey inspection'),
                _table(['Source', 'Features', 'Geometry', 'Native extent (min X, min Y, max X, max Y)', 'CRS'], [
                    [outcome.get('source'), layer.get('feature_count'), layer.get('geometry_type'),
                     ', '.join(str((layer.get('extent') or {}).get(key, '—'))
                               for key in ('min_x', 'min_y', 'max_x', 'max_y')),
                     layer.get('crs') or 'Unconfirmed']
                    for layer in outcome['layers']
                ]),
                'Recorded CAD layers: ' + _cell(outcome.get('cad_layer_count')),
            ]
            counts = outcome.get('cad_layer_counts') or {}
            if counts:
                analytical += ['Layer counts shown for up to 50 names.',
                               _table(['CAD layer', 'Features'], list(counts.items()))]
            recommendation = outcome.get('cad_crs_recommendation')
            if recommendation:
                analytical += [
                    '### CRS recommendation',
                    _table(['Candidate', 'Status', 'Reason', 'Publisher source'], [[
                        recommendation['candidate'] + ' · ' + recommendation['name'],
                        recommendation['status'], recommendation['reason'], recommendation['source_url'],
                    ]]),
                    'Candidate WGS84 extent (west, south, east, north): '
                    + _cell(', '.join(map(str, recommendation['candidate_wgs84_bounds']))),
                ]
            else:
                analytical.append('No source-backed CRS recommendation was recorded. Obtain the publisher’s CRS or surveyed control points.')
            reported = True
        if outcome.get('proposed_ddl'):
            technical += ['Proposed table definition (preflight only):',_cell(outcome['proposed_ddl'])]
        if outcome.get('column_metadata'):
            if outcome.get('executed_ddl'):
                technical += ['Executed CREATE statement (generated from the reviewed typed mapping):',_cell(outcome['executed_ddl'])]
            technical += ['Recorded database table: '+_cell(str(outcome.get('target_schema'))+'.'+str(outcome.get('target_table'))),
                _table(['Column','Observed PostgreSQL type','Nullable'],[[c['name'],c['type'],c['nullable']] for c in outcome['column_metadata']]),
                'Recorded keys: '+_cell(json.dumps(outcome.get('key_constraints',[]),sort_keys=True)),
                _table(['Rows','Table SHA-256','Semantic SHA-256','Committed'],[[outcome.get(k) for k in ('row_count','table_sha256','semantic_sha256','committed')]]),
                'Column defaults, foreign keys, non-key indexes and grants are not fully captured by this adapter; this is a recorded schema description, not a complete database backup.']
        if outcome.get('arguments'):
            technical += ['Executed mapping/parameters: '+_cell(json.dumps(outcome['arguments'],sort_keys=True))]
        if outcome.get('projection_truncated') or outcome.get('preview_omitted'):
            analytical += ['## ' + _cell(identity + ' · Result details unavailable'),
                           'The recorded outcome exceeded the result retention limit. '
                           'This report can show the recorded run status and checks.']
            reported = True
        ready=outcome.get('readiness_assessment') or {}
        stats=((outcome.get('table_analysis') or {}).get('statistics') or {})
        if ready.get('report_markdown'):
            analytical += ['## '+_cell(identity),ready['report_markdown']]
            reported=True
        basic=recorded_report(outcome)
        if basic and ready.get('omissions',{}).get('basic_quality_report') != 0:
            analytical += ['## '+_cell(identity+' · recorded inspection quality'),basic]
            reported=True
        if stats.get('report_markdown') and '\n## Statistical method details\n' not in ready.get('report_markdown', ''):
            analytical += ['## '+_cell(identity+' · statistical method details'),stats['report_markdown']]
            reported=True
        guidance = outcome.get('field_guidance')
        if isinstance(guidance, dict) and guidance.get('schema_version') == 'field-guidance-v1':
            candidates = guidance.get('candidates') or {}
            labels = {'measurement': 'Numerical measures', 'grouping': 'Grouping fields',
                      'identifier': 'Identifiers to check for uniqueness or repeated entities'}
            rows = [[label, ', '.join(candidates.get(role) or []) or 'None established']
                    for role, label in labels.items()]
            analytical += ['## ' + _cell(identity + ' · Suggested statistical fields'),
                           _table(['Candidate role', 'Fields'], rows),
                           'Choose a question, outcome and comparison before computing a P-value. '
                           'Check missingness and repeated entities. Identifier candidates may repeat '
                           'and are intended for checking grain or clustering.']
            for option in guidance.get('analysis_opportunities', []):
                fields = ', '.join(option.get('fields') or [])
                analytical.append(_cell(f"{option['title']} ({fields}). {option['reason']} "
                                        + ' '.join(option.get('requirements') or [])))
            if len(candidates.get('measurement') or []) >= 2:
                analytical.append('For an association question, consider correlation between two relevant numerical measures. '
                                  'For a regression question, identify the outcome and predictors explicitly '
                                  'and account for repeated observations before interpreting inference.')
            if not (stats.get('regression') or stats.get('correlations')):
                analytical.append('Inferential P-values were not calculated for this operation.')
            reported = True
        if skill == 'turf_analysis' and 'result' in outcome:
            turf_result = outcome['result']
            if isinstance(turf_result, dict) and turf_result.get('type') == 'FeatureCollection' and isinstance(turf_result.get('features'), list):
                description = f"FeatureCollection with {len(turf_result['features'])} features"
            elif isinstance(turf_result, dict) and isinstance(turf_result.get('type'), str):
                description = turf_result['type']
            elif isinstance(turf_result, (dict, list)):
                description = 'Structured JSON result'
            else:
                description = json.dumps(turf_result, ensure_ascii=False)
            analytical += [
                '## ' + _cell(identity + ' · Turf spatial analysis'),
                _table(['Operation', 'Turf version', 'Seed', 'Result'], [[
                    outcome.get('operation'), outcome.get('turf_version'), outcome.get('seed'), description
                ]]),
                'Declared input files: ' + _cell(', '.join(outcome.get('input_paths', [])) or 'Inline arguments'),
                *(['Upstream Turf results: ' + _cell(', '.join(outcome['source_steps']))] if outcome.get('source_steps') else []),
                'See the recorded JSON result for exact outputs. Distances, areas and statistical methods follow the selected operation and reviewed parameters.',
            ]
            if isinstance(turf_result, dict):
                scalar_facts = [[key, value] for key, value in turf_result.items()
                                if type(value) in {str, int, float, bool}][:20]
                if scalar_facts:
                    analytical.append(_table(['Recorded field', 'Value'], scalar_facts))
            reported = True
        if skill == 'measure_vector_geometry' and 'metric' in outcome:
            analytical += [
                '## ' + _cell(identity + ' · Vector measurement'),
                _table(['Source', 'Layer', 'CRS', 'Metric', 'Unit'], [[
                    outcome.get(key) for key in ('source', 'layer', 'crs', 'metric', 'unit')
                ]]),
                _table(['Features', 'Total', 'Minimum per feature', 'Maximum per feature'], [[
                    outcome.get(key) for key in ('feature_count', 'total', 'minimum', 'maximum')
                ]]),
                _cell(outcome.get('measurement_rule')),
            ]
            reported = True
        if skill == 'measure_polygon_coverage' and 'region_coverage' in outcome:
            analytical += [
                '## ' + _cell(identity + ' · Polygon coverage by region'),
                _table(['Input', 'File', 'Layer'], [
                    ['Zones', outcome.get('source'), outcome.get('zone_layer')],
                    ['Regions', outcome.get('regions'), outcome.get('region_layer')],
                ]),
                'Recorded CRS: ' + _cell(outcome.get('crs')) + '. ' + _cell(outcome.get('measurement_rule')),
                _table(['Region (' + str(outcome['region_key']) + ')', 'Total m²', 'Covered m²', 'Covered (%)'],
                       [[row['region'], row['total_m2'], row['covered_m2'], f"{row['covered_percent']:.6g}"]
                        for row in outcome['region_coverage']]),
            ]
            reported = True
        if skill == 'measure_lines_by_region' and 'region_lengths' in outcome:
            masked = bool(outcome.get('mask_path'))
            analytical.append('## ' + _cell(identity + (' · Line exposure by region' if masked else ' · Line length by region')))
            methods = [
                _table(['Input', 'File', 'Layer'], [
                    ['Lines', outcome.get('source'), outcome.get('line_layer')],
                    ['Regions', outcome.get('regions'), outcome.get('region_layer')],
                ]),
                'Recorded CRS: ' + _cell(outcome.get('crs')) + '. ' + _cell(outcome.get('measurement_rule')),
                _table(['Input features', 'Input metres', 'Assigned metres'],
                       [[outcome['line_count'], outcome['total_metres'], outcome['assigned_metres']]]),
                _table(['Unassigned reason', 'Metres'], list(outcome['unassigned_metres'].items())),
                'Projection distortion depends on the selected CRS and study area.',
            ]
            if not masked:
                methods.insert(-1, _table(['Region (' + str(outcome['region_key']) + ')', 'Metres'],
                                          [[row['region'], row['metres']] for row in outcome['region_lengths']]))
            if masked:
                if exposure_map is None and isinstance(outcome.get('exposure_map'), dict):
                    exposure_map = {**outcome['exposure_map'], 'step': identity, 'crs': outcome.get('crs')}
                rows = outcome['region_lengths']
                by_length = sorted(rows, key=lambda row: -row['masked_metres'])
                by_share = sorted(
                    (row for row in rows if row['masked_percent'] is not None),
                    key=lambda row: -row['masked_percent'],
                )
                if by_share:
                    length_leaders = [row for row in by_length if row['masked_metres'] == by_length[0]['masked_metres']]
                    share_leaders = [row for row in by_share if row['masked_percent'] == by_share[0]['masked_percent']]
                    if by_length[0]['masked_metres'] == 0:
                        analytical.append('The supplied mask covers no uniquely allocated line length.')
                    else:
                        length_names = ', '.join(_cell(row['region']) for row in length_leaders)
                        share_names = ', '.join(_cell(row['region']) for row in share_leaders)
                        analytical.append(
                            f"Highest exposed length is {by_length[0]['masked_metres'] / 1000:.6g} km ({length_names}). "
                            f"Highest exposed share is {by_share[0]['masked_percent']:.6g}% ({share_names})."
                        )
                        reversal = next((
                            (longer, higher_share) for longer, higher_share in zip(by_length, by_share)
                            if (longer['masked_metres'] > higher_share['masked_metres']
                                and longer['masked_percent'] is not None
                                and longer['masked_percent'] < higher_share['masked_percent'])
                        ), None)
                        if reversal is not None:
                            longer, higher_share = reversal
                            analytical.append(
                                f"Region {_cell(higher_share['region'])} has fewer exposed kilometres "
                                f"({higher_share['masked_metres'] / 1000:.6g} versus {longer['masked_metres'] / 1000:.6g}) "
                                f"than region {_cell(longer['region'])}. Its smaller assigned network "
                                f"({higher_share['metres'] / 1000:.6g} versus {longer['metres'] / 1000:.6g} km) "
                                f"gives it a higher exposed share ({higher_share['masked_percent']:.6g}% "
                                f"versus {longer['masked_percent']:.6g}%)."
                            )
                share_ranks = {}
                preceding_share = None
                for position, row in enumerate(by_share, 1):
                    if row['masked_percent'] != preceding_share:
                        rank = position
                        preceding_share = row['masked_percent']
                    share_ranks[row['region']] = rank
                analytical += [
                    'Mask source: ' + _cell(outcome['mask_path']) + ' · ' + _cell(outcome['mask_layer']),
                    'Rows are ordered by exposed length. Share ranks use the unrounded percentages. '
                    'Overlapping mask polygons count once per input line component. '
                    'Shares use only length uniquely allocated to a region.',
                    _table(['Region', 'Total km', 'Exposed km', 'Exposed share %', 'Share rank'], [
                        [row['region'], f"{row['metres'] / 1000:.6g}", f"{row['masked_metres'] / 1000:.6g}",
                         'Undefined' if row['masked_percent'] is None else f"{row['masked_percent']:.6g}",
                         share_ranks.get(row['region'], '—')]
                        for row in by_length
                    ]),
                ]
                analytical += [
                    'Exposure measures where input lines intersect the supplied polygon extent. '
                    'Flood depth, observed damage, road closures and passability require separate evidence.',
                    '### Sources and measurement method',
                ]
            analytical += methods
            reported = True
        if skill == 'count_points_by_region' and 'region_counts' in outcome:
            analytical += [
                '## ' + _cell(identity + ' · Point counts by region'),
                _table(['Input', 'File', 'Layer'], [
                    ['Points', outcome.get('source'), outcome.get('point_layer')],
                    ['Regions', outcome.get('regions'), outcome.get('region_layer')],
                ]),
                'Recorded CRS: ' + _cell(outcome.get('crs')) + '. ' + _cell(outcome.get('assignment_rule')),
                _table(['Input points', 'Assigned'], [[outcome.get('point_count'), outcome.get('assigned_count')]]),
                _table(['Unassigned reason', 'Count'], list(outcome.get('unassigned', {}).items())),
                _table(['Region (' + str(outcome.get('region_key', 'identifier')) + ')', 'Observations'],
                       [[row['region'], row['count']] for row in outcome['region_counts']]),
                'These are counts of input features. The operation does not estimate exposure, rates or statistical significance.',
            ]
            reported = True
        if skill == 'convert_vector' and (outcome.get('source_layer') or validation.get('source_layer')):
            analytical += _vector_conversion_section(identity, outcome, validation)
            reported = True
    technical += ['## Source identities',_table(['Source','SHA-256'],[[p,h] for p,h in sources]),
        '## Produced files',_table(['Step','Path','SHA-256'],[[a['step_id'],a['path'],a['sha256']] for a in artifacts]),
        '## Reproduction and recovery',
        'Use the saved exact workflow and declared source/codebook identities. Review actual operation arguments, types, null policy and source scope before a new run. Fresh targets and fresh write authorization are required; this document never replays a workflow.',
        'If a write committed before a later failure, preserve its receipt and inspect the actual target. An uncertain commit is not proof of rollback. Never automatically retry writes or reuse expired/mismatched authority. No passwords, connection strings or secret file contents are embedded here.']
    if not reported:
        analytical += ['No source-bound statistical/readiness report was recorded in these steps. No findings were invented or recomputed.']
    documents={}
    for name,parts in [('technical_markdown',technical),('analytical_markdown',analytical)]:
        retained=[];used=0
        for part in parts:
            size=len(part.encode())+2
            if used+size>256000:
                omissions.append(name);break
            retained.append(part);used+=size
        if len(retained)<len(parts):retained.append('Document display budget reached. Consult original saved step evidence; omitted material is not a passing check.')
        documents[name]='\n\n'.join(retained)+'\n'
    return {'schema_version':'workflow-handoff-v1','run_id':record.get('run_id','not recorded'),'plan_sha256':record.get('plan_sha256'),
        'status':record.get('status','unknown'),**documents,'exposure_map':exposure_map,'omitted_documents':omissions,'execution_performed':False,'authority_granted':False,
        'report_sha256':hashlib.sha256(json.dumps(documents,sort_keys=True).encode()).hexdigest()}
