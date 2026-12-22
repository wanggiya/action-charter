"""Bounded internal method choice and code drafting for an eligible CSV turn."""
import ast
import json
from time import monotonic
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from geoagent_harness.agents.roles.planner.decoder_schema import decoder_schema
from geoagent_harness.contracts.code_step import OutputColumn, TabularOutputContract
from geoagent_harness.platform.model_gateway import ModelClientError
from geoagent_harness.platform.model_gateway.egress import classify_request
from geoagent_harness.platform.model_gateway.schemas import ChatMessage, ModelRequest
from geoagent_harness.platform.model_gateway.telemetry import phase


class MethodChoice(BaseModel):
    model_config = ConfigDict(extra='forbid')
    method: Literal['registered', 'python']


class PythonDraft(BaseModel):
    model_config = ConfigDict(extra='forbid')
    code: str = Field(min_length=1, max_length=16_000)
    output: TabularOutputContract


class CsvShape(BaseModel):
    model_config = ConfigDict(extra='forbid')
    min_rows: int = Field(ge=0, strict=True)
    max_rows: int = Field(ge=0, strict=True)
    max_bytes: int = Field(gt=0, le=1024**2, strict=True)
    columns: tuple[OutputColumn, ...] = Field(min_length=1, max_length=64)


class CodeReply(BaseModel):
    model_config = ConfigDict(extra='forbid')
    source_lines: tuple[Annotated[str, Field(max_length=1024, pattern=r'^[^\r\n]*$')], ...] = Field(
        min_length=1, max_length=128,
    )
    output: CsvShape


def _assemble_csv_script(draft: CodeReply) -> PythonDraft:
    source = '\n'.join(draft.source_lines)
    try:
        program = ast.parse(source)
    except SyntaxError as error:
        raise ValueError(f'Fix Python syntax near source line {error.lineno or 1}.') from error
    functions = [node for node in program.body if isinstance(node, ast.FunctionDef) and node.name == 'transform']
    if (len(functions) != 1 or len(functions[0].args.args) != 1
            or functions[0].args.posonlyargs or functions[0].args.kwonlyargs
            or functions[0].args.vararg or functions[0].args.kwarg
            or functions[0].args.defaults or functions[0].decorator_list):
        raise ValueError('Define one undecorated transform(rows) function with one positional parameter.')
    if any(isinstance(node, ast.Yield) and isinstance(node.value, (ast.Dict, ast.DictComp))
           for node in ast.walk(functions[0])):
        raise ValueError('Yield a list or tuple in the declared column order, for example yield (state,).')
    output = TabularOutputContract(name='result.csv', contract='tabular', **draft.output.model_dump())
    columns = tuple(column.name for column in output.columns)
    script = f"""{source}

# ActionCharter CSV adapter. The approved script includes this wrapper.
import csv as _actioncharter_csv

with open('/inputs/0', encoding='utf-8-sig', newline='') as _source:
    with open('result.csv', 'x', encoding='utf-8', newline='') as _target:
        _writer = _actioncharter_csv.writer(_target, lineterminator='\\n')
        _writer.writerow({columns!r})
        for _index, _row in enumerate(transform(_actioncharter_csv.DictReader(_source)), 1):
            if _index > {output.max_rows}:
                raise ValueError('Output row limit exceeded')
            if not isinstance(_row, (list, tuple)) or len(_row) != {len(columns)}:
                raise ValueError('Expected one sequence with the declared columns per output row')
            _writer.writerow([str(_value).lower() if isinstance(_value, bool) else _value for _value in _row])
"""
    return PythonDraft(code=script, output=output)


def _request(model, instructions, context, timeout):
    return classify_request(ModelRequest(
        json_mode=True, response_schema=decoder_schema(model.model_json_schema()), timeout_seconds=timeout,
        messages=[ChatMessage(role='system', content=instructions),
                  ChatMessage(role='user', content=json.dumps(context, ensure_ascii=False))],
    ))


def _complete(client, request, model, budget, check_prompt, diagnostics, stage):
    started = monotonic()
    diagnostics.update(stage=stage, prompt_profile='csv-python-routing-v2',
                       prompt_bytes=check_prompt(request), supplied_schema_count=0,
                       response_schema_bytes=len(json.dumps(request.response_schema).encode()))
    try:
        with phase('planner', stage):
            result = budget.complete(client, request, check_prompt)
    except ModelClientError as error:
        error.planner_diagnostics = {**diagnostics, 'elapsed_seconds': round(monotonic()-started, 3),
                                     'effort_budget': budget.receipt(), 'model_calls': budget.model_calls}
        raise
    diagnostics.update(elapsed_seconds=round(monotonic()-started, 3), model_calls=budget.model_calls)
    if result.finish_reason == 'length' or len(result.content.encode()) > 32_768:
        raise ValueError('Python planning reply was truncated or exceeded its response limit')
    return model.model_validate_json(result.content), result


def plan_python_if_needed(client, *, message, source, operations, guidance, budget, check_prompt, diagnostics):
    context = {'request': message, 'source': source}
    routing = _request(MethodChoice,
        'Select the method that can perform the entire requested calculation. '
        'Choose python when an output row uses computed state carried from an earlier row, or a custom '
        'algorithm cannot be expressed by the available operations. A missing-value filter, type conversion, '
        'sort, or export can be a preparation step and does not implement the stateful calculation. '
        'Example: skip blank amounts, then subtract the preceding computed states for each row → python. '
        'Example: skip blank amounts and sum by region → registered. '
        'Choose registered for inspection, supported transformations, statistics, reports, '
        'clarification, or questions about saved results. Return only the method field. Propose only.',
        {**context, 'available_operations': operations}, 40)
    choice, _ = _complete(client, routing, MethodChoice, budget, check_prompt, diagnostics, 'python_method_selection')
    if choice.method == 'registered':
        return None
    request = _request(CodeReply,
        'Define a Python standard-library function transform(rows). The rows argument is an iterable '
        'of CSV dictionaries with string values. Yield one list or tuple per output row in the required '
        'column order. For one column use yield (value,). Never yield a dictionary. '
        'The adapter handles reading, headers and writing. Do not open files or print rows. '
        'Return JSON with source_lines (one Python line per string, including indentation) and output '
        '(min_rows, max_rows, max_bytes, columns). Each column declares name, type and nullable. '
        'Preserve user-specified column names and order. No data rows or tools are supplied. '
        'Nothing is authorized or executed. ' + guidance, context, 65)
    for stage in ('python_code_draft', 'python_code_correction'):
        try:
            draft, result = _complete(client, request, CodeReply, budget, check_prompt, diagnostics, stage)
        except ValueError:
            finding = 'Return the requested JSON with one source line per string and a valid CSV shape.'
        else:
            try:
                return _assemble_csv_script(draft), result
            except ValueError as error:
                finding = str(error).splitlines()[0][:240]
        if stage == 'python_code_draft':
            correction = [*request.messages, ChatMessage(role='user', content=(
                f'{finding} Return a complete replacement JSON object.'
            ))]
            request = classify_request(request.model_copy(update={'messages': correction}))
    raise ValueError(finding)
