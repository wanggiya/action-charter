"""Portable structural decoding; authoritative validators keep all field rules."""
from copy import deepcopy


def require_statistical_methods(schema, methods, *, covariance=None):
    """Constrain a single CSV statistical proposal, keeping clarification possible.

    This constrains generation, never fills a missing operation/argument afterwards.
    Variables, source and semantics remain model output; policy still validates them.
    """
    result=deepcopy(schema);definitions=result['$defs']
    analysis=definitions['operation_inspect_csv_AnalysisOptions']
    statistics=definitions['operation_inspect_csv_StatisticsSpec']
    regression=definitions['operation_inspect_csv_RegressionSpec']
    def require(value, name):value['required']=list(dict.fromkeys([*value.get('required',[]),name]))
    analysis['properties']['statistics']={'$ref':'#/$defs/operation_inspect_csv_StatisticsSpec'}
    require(analysis,'statistics')
    statistics['properties']['methods']={'type':'array','const':methods}
    require(statistics,'methods')
    if 'linear_regression' in methods:
        statistics['properties']['regression']={'$ref':'#/$defs/operation_inspect_csv_RegressionSpec'}
        require(statistics,'regression')
        regression['properties']['predictors']['minItems']=1
        regression['properties']['predictors']['maxItems']=12
        if covariance:
            regression['properties']['covariance']={'type':'string','const':covariance}
            require(regression,'covariance')
            if covariance=='cluster':
                regression['properties']['cluster_column']={'type':'string'}
                require(regression,'cluster_column')
    else:
        statistics['properties'].pop('regression',None)
    if 'describe' not in methods:
        for name in ('by','percentiles'):statistics['properties'].pop(name,None)
    if set(methods)-{'linear_regression'}:
        require(statistics,'columns')
        statistics['properties']['columns']['minItems']=2 if set(methods)&{'pearson','spearman','covariance'} else 1
    else:
        # OLS derives numeric fields only from outcome/predictors. A grouping ID
        # must not be added as a numeric descriptive field by an unused option.
        for name in ('columns','by','percentiles','ddof'):
            statistics['properties'].pop(name,None)
    # Both PlanStep and a requested sequence contain copies of the operation branch.
    branches=definitions['PlanStep']['anyOf']+definitions['WorkflowPlan']['properties']['steps']['prefixItems']
    for branch in branches:
        if branch['properties']['skill'].get('const')!='inspect_csv':continue
        arguments=branch['properties']['arguments']
        arguments['properties']['analysis']={'$ref':'#/$defs/operation_inspect_csv_AnalysisOptions'}
        require(arguments,'analysis')
    return result


def require_source_options(schema,options):
    """Bind explicitly supplied selector values during decoding, not after it."""
    result=deepcopy(schema);defs=result['$defs']
    if 'operation_inspect_csv_TableSourceOptions' not in defs:return result
    analysis=defs['operation_inspect_csv_AnalysisOptions'];selection=defs['operation_inspect_csv_TableSourceOptions']
    def require(value,key):value['required']=list(dict.fromkeys([*value.get('required',[]),key]))
    analysis['properties']['source_options']={'$ref':'#/$defs/operation_inspect_csv_TableSourceOptions'};require(analysis,'source_options')
    for key,value in options.items():
        selection['properties'][key]={'type':'integer' if isinstance(value,int) else 'null' if value is None else 'string','const':value};require(selection,key)
    branches=defs.get('PlanStep',{}).get('anyOf',[])+defs['WorkflowPlan']['properties']['steps'].get('prefixItems',[])
    for branch in branches:
        if branch['properties']['skill'].get('const')=='inspect_csv':
            arguments=branch['properties']['arguments'];arguments['properties']['analysis']={'$ref':'#/$defs/operation_inspect_csv_AnalysisOptions'};require(arguments,'analysis')
    return result


def require_statistical_arguments(schema,arguments,source=None,*,allow_missing_markers=True):
    result=deepcopy(schema);spec=result['$defs'].get('operation_inspect_csv_StatisticsSpec')
    if not spec:return result
    if not allow_missing_markers:
        analysis = result['$defs']['operation_inspect_csv_AnalysisOptions']
        analysis['properties'].pop('missing_values', None)
    for key,value in arguments.items():
        if key == 'regression' and isinstance(value, dict):
            regression = result['$defs'].get('operation_inspect_csv_RegressionSpec')
            if regression:
                for name, item in value.items():
                    regression['properties'][name] = {'const': item}
                regression['required'] = list(dict.fromkeys([*regression.get('required', []), *value]))
            continue
        kind='array' if isinstance(value,list) else 'integer' if isinstance(value,int) else 'null' if value is None else 'string'
        spec['properties'][key]={'type':kind,'const':value}
        spec['required']=list(dict.fromkeys([*spec.get('required',[]),key]))
    if source is not None:
        from pathlib import Path
        suffix=Path(source).suffix.lower();selection=result['$defs'].get('operation_inspect_csv_TableSourceOptions')
        if selection:
            fixed={'records_key':None} if suffix=='.xlsx' else {'sheet':None,'header_row':1,'cell_range':None} if suffix in {'.json','.jsonl','.ndjson'} else {}
            if suffix in {'.jsonl','.ndjson'}:fixed['records_key']=None
            for key,value in fixed.items():selection['properties'][key]={'type':'integer' if isinstance(value,int) else 'null','const':value}
        branches=result['$defs'].get('PlanStep',{}).get('anyOf',[])+result['$defs']['WorkflowPlan']['properties']['steps'].get('prefixItems',[])
        for branch in branches:
            if branch['properties']['skill'].get('const')=='inspect_csv':
                branch['properties']['arguments']['properties']['path']={'type':'string','const':source}
    return result


def decoder_schema(schema, operation_schemas=None, *, step_sequence=None, inspection_source=None, inspection_arguments=None, original_vector_source=None, excluded_operations=()):
    # Older local grammar compilers reject some regexes/bounds in full Pydantic
    # schemas. Keep structure, enums/consts and closed objects; validate patterns,
    # limits and cross-field policy independently after generation. This is not
    # an execution schema or an automatic downgrade to unstructured generation.
    omitted = {'pattern', 'title', 'default', 'description', 'maxLength', 'minLength',
               'maxItems', 'minItems', 'minimum', 'maximum', 'exclusiveMinimum',
               'exclusiveMaximum', 'format'}
    def walk(value, mapping=False):
        if isinstance(value, list):
            return [walk(item) for item in value]
        if not isinstance(value, dict):
            return value
        return {key: walk(item, key in {'properties', '$defs', 'definitions', 'patternProperties'})
                for key, item in value.items() if mapping or key not in omitted}
    result = walk(deepcopy(schema))
    if not operation_schemas:
        return result

    step = result['$defs']['PlanStep']
    available = [skill for skill in step['properties']['skill']['enum'] if skill not in excluded_operations]
    alternatives = []
    for skill, source in operation_schemas.items():
        if skill not in available:
            continue
        argument = walk(deepcopy(source))
        # Each argument model owns a separate definition namespace. Recursive
        # expression references must not resolve against another model's defs.
        names = {name: f'operation_{skill}_{name}' for name in argument.pop('$defs', {})}
        definitions = source.get('$defs', {})

        def refs(value):
            if isinstance(value, list):
                return [refs(item) for item in value]
            if not isinstance(value, dict):
                return value
            return {key: ('#/$defs/' + names[item[8:]] if key == '$ref' and item.startswith('#/$defs/') and item[8:] in names else refs(item)) for key, item in value.items()}

        for name, definition in definitions.items():
            result['$defs'][names[name]] = refs(walk(deepcopy(definition)))
        argument = refs(argument)
        # Materialize the trusted Source model's exclusive choices as closed
        # objects. Grammar compilers need not interpret intersecting allOf /
        # oneOf property overrides to keep path and source_step exclusive.
        variants = [argument]
        for left, right in (('path', 'source_step'), ('right_path', 'right_step')):
            if not {left, right}.issubset(argument.get('properties', {})):
                continue
            constraint = next((item for item in argument.get('allOf', [])
                               if item.get('oneOf') and {tuple(choice.get('required', [])) for choice in item['oneOf']} == {(left,), (right,)}), None)
            if constraint is None:
                continue
            expanded = []
            for variant in variants:
                for chosen, unused in ((left, right), (right, left)):
                    choice = deepcopy(variant)
                    choice['properties'].pop(unused)
                    choice['properties'][chosen] = {'type': 'string'}
                    choice['required'] = list(dict.fromkeys([*choice.get('required', []), chosen]))
                    choice['allOf'] = [item for item in choice.get('allOf', []) if item != constraint]
                    if not choice['allOf']:
                        choice.pop('allOf')
                    expanded.append(choice)
            variants = expanded
        branch = deepcopy(step)
        branch['properties']['skill'] = {'type': 'string', 'const': skill}
        branch['properties']['arguments'] = variants[0] if len(variants) == 1 else {'anyOf': variants}
        branch['required'] = list(dict.fromkeys([*branch['required'], 'arguments']))
        alternatives.append(branch)
    remaining = [skill for skill in available if skill not in operation_schemas]
    if remaining:
        branch = deepcopy(step)
        branch['properties']['skill']['enum'] = remaining
        alternatives.append(branch)
    result['$defs']['PlanStep'] = {'anyOf': alternatives}
    if step_sequence:
        # A small requested workflow skeleton, not a generated fallback plan.
        # Every argument/expression still comes from the model and is validated.
        by_skill = {branch['properties']['skill'].get('const'): branch for branch in alternatives}
        result['$defs']['WorkflowPlan']['properties']['steps'] = {
            'type': 'array', 'prefixItems': [deepcopy(by_skill[skill]) for skill in step_sequence],
            'minItems': len(step_sequence), 'maxItems': len(step_sequence),
        }
        if inspection_source is not None and len(step_sequence)==2 and step_sequence[0]=='inspect_csv':
            # "Keep the inspection" binds its existing source, not the generic
            # example filename. Inspection is not a table-producing source_step.
            for branch in result['$defs']['WorkflowPlan']['properties']['steps']['prefixItems']:
                arguments = branch['properties']['arguments']
                if branch['properties']['skill'].get('const') == 'inspect_csv':
                    if inspection_arguments is not None:
                        branch['properties']['arguments'] = {
                            'type': 'object', 'properties': {key: {'const': value} for key, value in inspection_arguments.items()},
                            'required': list(inspection_arguments), 'additionalProperties': False,
                        }
                    else:
                        arguments['properties']['path']={'type':'string','const':inspection_source}
                    continue
                if 'anyOf' in arguments:
                    arguments = next(item for item in arguments['anyOf'] if 'path' in item['properties'])
                    branch['properties']['arguments'] = arguments
                arguments['properties']['path'] = {'type': 'string', 'const': inspection_source}
                branch['properties']['depends_on'] = {'type': 'array', 'items': {'type': 'string', 'const': 'step_1'}, 'minItems': 1, 'maxItems': 1}
                branch['required'] = list(dict.fromkeys([*branch['required'], 'depends_on']))
    if original_vector_source is not None and step_sequence==['inspect_vector','vector_attributes_to_csv','aggregate_csv']:
        for branch in result['$defs']['WorkflowPlan']['properties']['steps']['prefixItems']:
            skill=branch['properties']['skill']['const']
            arguments=branch['properties']['arguments']
            if skill in {'inspect_vector','vector_attributes_to_csv'}:
                arguments['properties']['path']={'type':'string','const':original_vector_source}
            else:
                arguments=next(item for item in arguments['anyOf'] if 'source_step' in item['properties'])
                arguments['properties']['source_step']={'type':'string','const':'step_2'}
                branch['properties']['arguments']=arguments
            if skill!='inspect_vector':
                dependency='step_1' if skill=='vector_attributes_to_csv' else 'step_2'
                branch['properties']['depends_on']={'type':'array','items':{'type':'string','const':dependency},'minItems':1,'maxItems':1}
                branch['required']=list(dict.fromkeys([*branch['required'],'depends_on']))
    # A full proposal cannot simultaneously request a separate workflow action
    # or recipe/discovery exchange. These are already rejected by the service;
    # express the same distinction to the grammar instead of spending repair on
    # incompatible optional fields filled by small models.
    definitions = result.pop('$defs')
    proposal = deepcopy(result)
    proposal['properties']['plan'] = {'$ref': '#/$defs/WorkflowPlan'}
    proposal['required'] = list(dict.fromkeys([*proposal['required'], 'plan']))
    for name in ('workflow_action', 'recipe_uses', 'recipe_discovery', 'capability_request', 'result_view'):
        proposal['properties'].pop(name,None)
    exchange = deepcopy(result)
    exchange['properties']['plan'] = {'type': 'null'}
    return {'type': 'object', 'anyOf': [proposal, exchange], '$defs': definitions}
