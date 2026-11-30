"""Deterministic operation dependencies; absent fields retain legacy ordering."""
from geoagent_harness.contracts.planning import WorkflowPlan


def plan_dependencies(plan: WorkflowPlan) -> dict[str, list[str]]:
    dependencies = {
        step.step_id: (list(step.depends_on) if step.depends_on is not None else
                       ([] if index == 0 else [plan.steps[index - 1].step_id]))
        for index, step in enumerate(plan.steps)
    }
    known = set(dependencies)
    for step_id, parents in dependencies.items():
        if len(parents) != len(set(parents)):
            raise ValueError('operation dependencies must be unique')
        if step_id in parents:
            raise ValueError('an operation cannot depend on itself')
        if not set(parents).issubset(known):
            raise ValueError('operation dependency references an unknown step')
    return dependencies


def plan_topological_order(plan: WorkflowPlan) -> list[str]:
    remaining = {key: set(value) for key, value in plan_dependencies(plan).items()}
    order = []
    while remaining:
        ready = [key for key, parents in remaining.items() if not parents]
        if not ready:
            raise ValueError('operation dependencies contain a cycle')
        for key in ready:
            order.append(key)
            remaining.pop(key)
        for parents in remaining.values():
            parents.difference_update(ready)
    return order


def ancestors(step_id: str, dependencies: dict[str, list[str]]) -> set[str]:
    found = set()
    pending = list(dependencies[step_id])
    while pending:
        current = pending.pop()
        if current not in found:
            found.add(current)
            pending.extend(dependencies[current])
    return found


def turf_step_references(parameters, depth=0) -> set[str]:
    """Find exact value references in a JSON argument tree."""
    if depth > 32:
        raise ValueError('Turf argument nesting exceeds 32 levels.')
    if isinstance(parameters, dict) and '$step' in parameters:
        if set(parameters) != {'$step'} or not isinstance(parameters['$step'], str):
            raise ValueError('A Turf step reference must contain only a step ID.')
        return {parameters['$step']}
    children = parameters.values() if isinstance(parameters, dict) else parameters if isinstance(parameters, list) else ()
    found = set()
    for child in children:
        found.update(turf_step_references(child, depth + 1))
    return found


def validate_turf_dependencies(step_id, arguments, dependencies, skills):
    refs = turf_step_references(arguments.get('parameters'))
    if refs and (not refs.issubset(ancestors(step_id, dependencies))
                 or any(skills.get(ref) != 'turf_analysis' for ref in refs)):
        raise ValueError(f'{step_id}: Turf references must name upstream Turf analysis steps.')
