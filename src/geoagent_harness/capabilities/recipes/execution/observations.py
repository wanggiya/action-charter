"""Bounded recorded-run facts for advisory assessment and method indexing."""
import hashlib, json
import re


def _spatial_facts(skill, outcome, validation):
    """Project bounded scalars from recorded spatial operations."""
    fields = {
        'inspect_raster': ('width', 'height', 'band_count', 'crs'),
        'convert_raster': ('target_width', 'target_height', 'target_band_count', 'target_crs'),
        'convert_vector': ('source_feature_count', 'target_feature_count',
                           'target_invalid_geometry_count', 'target_null_geometry_count'),
    }
    if skill == 'reproject_vector':
        return _spatial_facts('convert_vector', outcome, validation)
    source = validation if skill == 'convert_vector' else outcome
    if not isinstance(source, dict):
        return {}
    facts = {}
    for key in fields.get(skill, ()):
        value = source.get(key)
        if type(value) is int and 0 <= value < 2**63:
            facts[key] = value
        elif key.endswith('crs') and isinstance(value, str) and re.fullmatch(r'EPSG:[1-9][0-9]{0,8}', value):
            facts[key] = value
    return facts


def evidence(record):
    steps=[]
    for step in record['steps']:
        outcome=step.get('outcome') or {}
        validation=step.get('validation_outcome') or {}
        metadata={key:outcome[key] for key in ('row_count','column_count','columns','missing_counts') if key in outcome} if isinstance(outcome,dict) else {}
        from geoagent_harness.data.tabular.statistics import statistical_evidence
        statistical=statistical_evidence(outcome) if isinstance(outcome,dict) else None
        if statistical:metadata['statistics']=statistical
        if isinstance(outcome,dict) and outcome.get('readiness_assessment'):
            from geoagent_harness.data.tabular.readiness import compact_assessment
            metadata['readiness']=compact_assessment(outcome['readiness_assessment'])
        if step['status'] in {'completed', 'validated_success'}:
            metadata.update(_spatial_facts(step['skill_id'], outcome, validation))
        steps.append({'step_id':step['step_id'],'skill':step['skill_id'],'status':step['status'],
                      'validation_passed':validation.get('passed') if isinstance(validation,dict) else None,'metadata':metadata})
    value={'evidence_kind':'recorded_run_observations','run_id':record['run_id'],'plan_sha256':record['plan_sha256'],
           'deterministic_status':record['status'],'failed_step_id':record['failed_step_id'],'steps':steps,
           'limitations':['Historical observations are not current target verification, general recipe validation or execution authority.']}
    if len(json.dumps(value).encode())>12_000:
        for step in value['steps']:
            statistical=step['metadata'].get('statistics')
            step['metadata']={'statistics':statistical} if statistical else {}
        value['limitations'].append('Other metadata exceeded the review budget and was omitted.')
    if len(json.dumps(value).encode())>12_000:
        for step in value['steps']:
            step['metadata']={}
        value['limitations'].append('Detailed statistics exceeded the combined review budget; consult recorded reports before analytical conclusions.')
    return value

def _digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
