"""Disclosure rule for an already computed, disjoint partition of row counts."""
from collections.abc import Mapping


def release_group_counts(counts: Mapping[tuple[str, ...], int], *, minimum: int = 11) -> dict:
    """Release one partition as a unit to prevent subtraction within the result.

    Callers must enforce the same disclosure policy on other releases over the
    source. This function accepts counts of rows belonging to exactly one group
    each, so it does not qualify overlapping groups or distinct-person counts.
    """
    if type(minimum) is not int or minimum < 2:
        raise ValueError('Minimum cell size must be an integer of at least two')
    if any(type(count) is not int or count < 0 for count in counts.values()):
        raise ValueError('Group counts must be nonnegative integers')

    if any(0 < count < minimum for count in counts.values()):
        return {'minimum_cell_size': minimum, 'status': 'withheld',
                'groups': [], 'denominator': None}

    denominator = sum(counts.values())
    return {
        'minimum_cell_size': minimum,
        'status': 'released',
        'groups': [
            {'key': list(key), 'row_count': count,
             'proportion': count / denominator if denominator else None}
            for key, count in sorted(counts.items())
        ],
        'denominator': denominator,
    }


def build_group_release(partition: dict, *, minimum: int = 11) -> dict:
    """Build the public result from one explicitly selected count partition."""
    if not isinstance(partition, dict) or set(partition) != {'group_by', 'cells'}:
        raise ValueError('Supply one partition with group_by and cells')
    fields, cells = partition['group_by'], partition['cells']
    if (not isinstance(fields, list) or not 1 <= len(fields) <= 3
            or any(not isinstance(name, str) or not 1 <= len(name) <= 200 for name in fields)
            or len(set(fields)) != len(fields)):
        raise ValueError('Choose one to three different grouping fields')
    if not isinstance(cells, list) or len(cells) > 2000:
        raise ValueError('Supply at most 2,000 group cells')
    counts = {}
    for cell in cells:
        if not isinstance(cell, dict) or set(cell) != {'key', 'row_count'}:
            raise ValueError('Each cell must contain only a key and row_count')
        key = cell['key']
        if (not isinstance(key, list) or len(key) != len(fields)
                or any(not isinstance(value, str) or len(value) > 200 for value in key)):
            raise ValueError('Group key does not match the partition')
        identity = tuple(key)
        if identity in counts:
            raise ValueError('Group keys must be unique')
        counts[identity] = cell['row_count']
    return {'schema_version': 'protected-group-counts-v1', 'group_by': fields,
            **release_group_counts(counts, minimum=minimum)}

def group_release_markdown(result: dict) -> str:
    """Render only the already approved public value."""
    from geoagent_harness.data.tabular.readiness import _table

    title = '# Protected group counts'
    threshold = f"Minimum cell size: {result['minimum_cell_size']}"
    if result['status'] == 'withheld':
        return f'{title}\n\n{threshold}\n\nWithheld under the small-cell rule.'
    rows = [
        [*group['key'], group['row_count'],
         f"{group['proportion']:.2%}" if group['proportion'] is not None else 'Unavailable']
        for group in result['groups']
    ]
    table = _table([*result['group_by'], 'Rows', 'Share'], rows)
    return f"{title}\n\n{threshold}\n\nTotal rows: {result['denominator']}\n\n{table}"
