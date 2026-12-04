"""Closed, model-free inspection proposals. No execution or inferred authority."""
import re
from time import monotonic

from geoagent_harness.contracts.planning import WorkflowPlan, PlanStep, PlannerResult
from geoagent_harness.contracts.paths import relative_path
from geoagent_harness.workspaces.sandbox.inspection import source_skill

# Separate from the older inspection contract so an already-running process
# cannot advertise analytical routing that was added after it started.
ANALYTICAL_PLANNING_REVISION = 'table-profile-routing-v2'

FIELDS={
    'inspect_csv':{'metadata','row count','column names','columns','preview','a preview'},
    'inspect_vector':{'metadata','feature count','fields','crs','bounds','geometry type','layer names','cad layer names','driver'},
    'inspect_raster':{'metadata','crs','width','height','dimensions','band count','bands','bounds','resolution','driver','nodata'},
}
FILENAME=r'[^\s,;]+\.(?:csv|tsv|xlsx|jsonl|ndjson|json|geojson|gpkg|shp|tiff|tif|dxf)'
FIELD='|'.join(sorted(set.union(*FIELDS.values()),key=len,reverse=True))
PATTERN=re.compile(r'\s*inspect\s+(?P<files>'+FILENAME+r'(?:\s*,\s*'+FILENAME+r'|\s+and\s+'+FILENAME+r'){0,3})\.?\s*'
    r'(?:return\s+(?P<fields>(?:'+FIELD+r')(?:\s*(?:,|and)\s*(?:'+FIELD+r'))*)\.\s*)?(?:no writes\.?\s*)?',re.I)


def explicit_vector_conversion(message, available):
    """Map an exact single-layer file conversion request into a proposal."""
    dxf = re.fullmatch(
        r'\s*(?:please\s+)?convert\s+(?P<source>[\w./-]+\.dxf)\s+'
        r'(?:to|into)\s+(?P<target>data/output/[\w./-]+\.gpkg)\s+'
        r'using source CRS EPSG:(?P<epsg>[1-9][0-9]{0,8}) with deterministic validation\.?\s*',
        message, re.I)
    match = re.fullmatch(
        r'\s*(?:please\s+)?convert\s+(?P<source>[\w./-]+\.(?:geojson|shp))\s+'
        r'(?:to|into)\s+(?P<target>data/output/[\w./-]+\.gpkg)\s+with deterministic validation\.?\s*',
        message, re.I) or dxf
    if not match or 'convert_vector' not in available:
        return None
    try:
        source = relative_path(match['source'], 'input')
        target = relative_path(match['target'], 'output')
    except ValueError:
        return None
    arguments = {'path': source, 'target_path': target}
    if dxf:
        arguments['source_epsg'] = int(dxf['epsg'])
    return WorkflowPlan(summary='Convert vector format and verify the output', steps=[
        PlanStep(step_id='step_1', skill='convert_vector', purpose='Convert the selected layer and validate the GeoPackage',
                 arguments=arguments, requires_approval=True,
                 validation_required=True, expected_artifacts=[target], depends_on=[]),
    ])


def plan_for_request(message,available):
    worksheet = re.fullmatch(
        r'\s*inspect\s+(?P<path>[^\s,;]+\.xlsx),\s*worksheet\s+(?P<sheet>[\w-]+)\.\s*'
        r'(?:set analysis\.source_options\.sheet to (?P<explicit>[\w-]+)\.\s*)?'
        r'(?:return row count and column names, and recommend fields from this sheet\.\s*)?'
        r'no writes\.?\s*', message, re.I)
    if worksheet and 'inspect_csv' in available and worksheet['explicit'] in (None, worksheet['sheet']):
        try:
            path = relative_path(worksheet['path'], 'input')
        except ValueError:
            return None
        return WorkflowPlan(summary=f"Inspect worksheet {worksheet['sheet']}", steps=[
            PlanStep(step_id='step_1', skill='inspect_csv', purpose='Profile the selected worksheet',
                     arguments={'path': path, 'analysis': {'source_options': {'sheet': worksheet['sheet']}}},
                     depends_on=[])])
    aggregate = re.fullmatch(
        r'\s*aggregate (?P<path>[^\s;]+\.(?:csv|tsv))\.\s*'
        r'group by (?P<groups>[a-zA-Z0-9_, ]+)\.\s*'
        r'count (?P<count>[a-zA-Z0-9_]+) as (?P<count_out>[a-zA-Z0-9_]+)\.\s*'
        r'(?:mean (?P<mean>[a-zA-Z0-9_]+) as (?P<mean_out>[a-zA-Z0-9_]+)\.\s*)?'
        r'save to (?P<target>[^\s;]+\.csv)\.?\s*', message, re.I)
    if aggregate and 'aggregate_csv' in available:
        try:
            from geoagent_harness.contracts.tabular import Aggregate
            metrics = [{'column':aggregate['count'],'function':'count','output_column':aggregate['count_out']}]
            if aggregate['mean']:
                metrics.append({'column':aggregate['mean'],'function':'mean','output_column':aggregate['mean_out']})
            arguments = Aggregate(path=relative_path(aggregate['path'],'input'), streaming=True,
                by=[s.strip() for s in aggregate['groups'].split(',')], aggregations=metrics,
                target_path=relative_path(aggregate['target'],'output'),
                delimiter='\t' if aggregate['path'].endswith('.tsv') else ',').model_dump(mode='json',exclude_none=True)
        except ValueError:
            return None
        return WorkflowPlan(summary='Full-file grouped CSV export', steps=[PlanStep(step_id='step_1',skill='aggregate_csv',
            purpose='Aggregate the complete source into a fresh CSV; explicit authorization required',arguments=arguments,depends_on=[])])
    profile = re.fullmatch(
        r'\s*(?:profile|inspect)\s+(?:the full\s+)?(?P<path>[^\s;]+\.(?:csv|tsv))'
        r'(?:\s+read[- ]only)?,?(?:\s+using\s+(?P<codebook>[^\s;]+\.csv)(?:\s+as (?:a|the) codebook)?)?\.\s*'
        r'(?:group by (?P<groups>[a-zA-Z0-9_, ]+)\.\s*)?'
        r'(?:summarize (?P<numeric>[a-zA-Z0-9_, ]+)\.\s*)?'
        r'(?:count distinct (?P<distinct>[a-zA-Z0-9_, ]+)\.\s*)?'
        r'(?:(?:report data quality and )?recommend fields and (?:a|one) descriptive analysis'
        r'(?: based on what you find)?\.\s*)?'
        r'(?:include (?:your )?reasons and (?:important )?limitations\.\s*)?'
        r'(?:no writes\.?\s*)?', message, re.I)
    if profile and 'inspect_csv' in available and (profile['codebook'] or re.match(r'\s*profile\b', message, re.I)):
        try:
            from geoagent_harness.contracts.analysis_options import AnalysisOptions
            analysis = {'codebook_path': relative_path(profile['codebook'], 'input') if profile['codebook'] else None}
            for field, group in [('group_by', 'groups'), ('numeric_columns', 'numeric'), ('distinct_columns', 'distinct')]:
                analysis[field] = [s.strip() for s in profile[group].split(',')] if profile[group] else []
            options = AnalysisOptions.model_validate(analysis)
            path = relative_path(profile['path'], 'input')
        except ValueError:
            return None
        return WorkflowPlan(summary='Full-file analytical profile of ' + path.rsplit('/',1)[-1], steps=[
            PlanStep(step_id='step_1', skill='inspect_csv', purpose='Profile the full table with source-linked code definitions',
                arguments={'path':path, 'delimiter':'\t' if path.endswith('.tsv') else ',',
                           'analysis': options.model_dump(mode='json', exclude_none=True)}, depends_on=[])])
    from geoagent_harness.agents.roles.planner.request_coverage import metadata_request_text
    match=PATTERN.fullmatch(metadata_request_text(message))
    if not match:return None
    try:
        paths=[relative_path(item,'input') for item in re.split(r'\s*,\s*|\s+and\s+',match['files'])]
    except ValueError:return None
    if len(set(paths))!=len(paths) or any(len(path)>960 for path in paths):return None
    requested=set(re.split(r'\s*,\s*|\s+and\s+',match['fields'].casefold())) if match['fields'] else {'metadata'}
    steps=[]
    for index,path in enumerate(paths):
        skill=source_skill(path)
        if skill not in available or not requested.issubset(FIELDS[skill]):return None
        arguments={'path':path}
        if path.lower().endswith('.tsv'):arguments['delimiter']='\t'
        steps.append(PlanStep(step_id=f'step_{index+1}',skill=skill,purpose='Inspect local dataset metadata',arguments=arguments,depends_on=[]))
    return WorkflowPlan(summary=('Inspect '+', '.join(path.rsplit('/',1)[-1] for path in paths))[:2000],steps=steps)


def save_turn(root,path,state,request,base,selected,available,models,plan):
    # Use the existing revision lease, policy and persistence. Called only inside
    # conversation_turn's active-turn guard; never from a model reply.
    from geoagent_harness.task_actions import conversation as c
    from geoagent_harness.task_actions.planning_tasks import write_turn
    started=monotonic()
    from geoagent_harness.data.tabular.bindings import bind_required_gates
    from geoagent_harness.platform.skill_registry import load_skill_registry
    bind_required_gates(plan,load_skill_registry(root))
    if base:
        for step in plan.steps:
            for previous in base.plan.steps:
                if step.skill==previous.skill and step.arguments==previous.arguments:
                    step.requires_approval |= previous.requires_approval
                    step.validation_required |= previous.validation_required
    read_only = all(s.skill.startswith('inspect_') for s in plan.steps)
    vector_conversion = plan.steps[0].skill == 'convert_vector'
    stage = 'deterministic_inspection' if read_only else 'deterministic_conversion' if vector_conversion else 'deterministic_table'
    result=PlannerResult(model=stage.replace('_', '-') + '-v1',original_request=request.message,
        context_references=[],plan=plan)
    c._check(result,root)
    from geoagent_harness.core.policy.plan import validate_plan_policy
    validate_plan_policy(plan,available_skills=set(available))
    changed=base is None or c.plan_sha256(base.plan)!=c.plan_sha256(plan)
    with c._LOCK:
        latest=c._read(path,request.conversation_id, project_root=root)
        if latest.revision!=request.expected_revision:
            from geoagent_harness.contracts.errors import InterfaceApiError
            raise InterfaceApiError('Conversation changed; reload before sending')
        provenance={'task_id':state.active_task_id,'conversation_id':request.conversation_id if state.active_task_id else None}
        reply = ('Exact inspection workflow prepared without a model call. Execution status is recorded separately in Outcome.' if read_only
                 else 'Exact file workflow prepared without a model call. Review the output, enable writes, Authorize and Execute.')
        state.messages.extend([c.Entry(role='user',content=request.message,selected_skill_ids=selected,**provenance),
            c.Entry(role='assistant',content=reply,plan_skill_ids=list(dict.fromkeys(step.skill for step in plan.steps)),**provenance)])
        state.planner_result=result;state.selected_skill_ids=selected;state.allowed_skill_ids=available
        state.capability_candidate=None
        if changed:state.recipe_candidate=None
        state.selected_skill_ids=selected
        state.context_usage={'history_enabled':request.use_history,'included_messages':0,'omitted_messages':len(state.messages)-2,
            'excerpts_truncated':False,'prompt_bytes':0,'prompt_limit_bytes':c.MAX_PROMPT_BYTES,
            'current_workflow_included':False,'opening_message_included':False,
            'model_request':{'planner_contract':c.PLANNER_CONTRACT_REVISION,'stage':stage,
                'prompt_bytes':0,'supplied_schema_count':0,'available_operation_count':len(available),
                'retrieved_method_count':0,'elapsed_seconds':monotonic()-started,'model_calls':0}}
        state.revision+=1;state.task_title=state.messages[0].content[:160]
        if state.active_task_id:
            value=state.model_dump(mode='json')
            write_turn(root,value,expected_revision=request.expected_revision,expected_task_revision=request.expected_task_revision if request.expected_task_revision is not None else request.expected_revision)
            state.task_revision=value['task_revision']
        else:c._write(path,state)
    return c._response(state,changed,models,root)


def resolve_followup(message, plan):
    """Resolve only a closed metadata follow-up against active workflow inputs."""
    request = re.fullmatch(
        r'\s*(?:please\s+)?(?:(?:do|run|perform)\s+(?:(?:a|another)\s+)?(?:new\s+)?(?:read[- ]only\s+)?inspection(?:\s+again)?'
        r'|inspect\s+(?:it|this|the current (?:file|source)|the same (?:file|source))(?:\s+again)?'
        r'|repeat\s+(?:the\s+)?inspection)\.?\s*(?:no writes\.?\s*)?', message, re.I)
    if not request:return None
    paths=[]
    for step in plan.steps if plan else []:
        for key in ('path','right_path','mask_path'):
            value=step.arguments.get(key)
            if not isinstance(value,str):continue
            try:path=relative_path(value,'input')
            except ValueError:continue
            if path not in paths:paths.append(path)
    if len(paths)!=1:
        return {'question':'Which input file should I inspect? '+('The active workflow has multiple inputs: '+', '.join(paths[:8])+'.' if paths else 'Name a file under data/input.'),'source':None}
    skill=source_skill(paths[0])
    if not skill:return {'question':'The active source needs a registered compatible inspector. Which supported input file should I inspect?','source':None}
    return {'message':'Inspect '+paths[0]+'. Return metadata. No writes.','source':paths[0],'skill':skill}


def clarification_usage(usage, *, message_count, available_count):
    """Complete known no-model clarification receipts, without editing stored history.

    Only this stage had an incomplete response contract. Do not invent missing
    measurements for model-backed requests or relax their validation.
    """
    diagnostic = (usage or {}).get('model_request') or {}
    if diagnostic.get('stage') != 'inspection_clarification' or diagnostic.get('model_calls') != 0:
        return usage
    from geoagent_harness.task_actions.conversation import MAX_PROMPT_BYTES, PLANNER_CONTRACT_REVISION
    return {'omitted_messages':max(0,message_count-2),'excerpts_truncated':False,
            'prompt_bytes':0,'prompt_limit_bytes':MAX_PROMPT_BYTES, **usage,
            'model_request':{'planner_contract':PLANNER_CONTRACT_REVISION,
                'supplied_schema_count':0,'available_operation_count':available_count,
                'retrieved_method_count':0,'elapsed_seconds':0, **diagnostic}}


def save_clarification(root,path,state,request,selected,models,question):
    """Persist a question without replacing a plan or dispatching any operation."""
    from geoagent_harness.task_actions import conversation as c
    from geoagent_harness.task_actions.planning_tasks import write_turn
    with c._LOCK:
        latest=c._read(path,request.conversation_id,project_root=root)
        if latest.revision!=request.expected_revision:
            from geoagent_harness.contracts.errors import InterfaceApiError
            raise InterfaceApiError('Conversation changed; reload before sending')
        provenance={'task_id':state.active_task_id,'conversation_id':request.conversation_id if state.active_task_id else None}
        state.messages.extend([c.Entry(role='user',content=request.message,selected_skill_ids=selected,**provenance),
                               c.Entry(role='assistant',content=question,**provenance)])
        state.context_usage=clarification_usage(
            {'history_enabled':request.use_history,'included_messages':0,
             'model_request':{'stage':'inspection_clarification','model_calls':0,'prompt_bytes':0}},
            message_count=len(state.messages),available_count=len(state.allowed_skill_ids))
        state.revision+=1
        if state.active_task_id:
            value=state.model_dump(mode='json')
            write_turn(root,value,expected_revision=request.expected_revision,expected_task_revision=request.expected_task_revision if request.expected_task_revision is not None else request.expected_revision)
            state.task_revision=value['task_revision']
        else:c._write(path,state)
    return c._response(state,False,models,root)


def plan_for_followup(followup, available):
    """Build typed metadata arguments from a resolved source, not interpolated prose."""
    if not followup or followup.get('question') or followup['skill'] not in available:return None
    path=followup['source'];arguments={'path':path}
    if path.lower().endswith('.tsv'):arguments['delimiter']='\t'
    return WorkflowPlan(summary='Inspect '+path.rsplit('/',1)[-1],steps=[
        PlanStep(step_id='step_1',skill=followup['skill'],purpose='Inspect active workflow input metadata',arguments=arguments,depends_on=[])])
