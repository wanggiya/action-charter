"""CLI parity through the same workflow services used by the interface."""
from pathlib import Path
from typing import Annotated
import json
import typer


def register(app):
    @app.command('protected-group-counts')
    def protected_group_counts(
        partition: Annotated[typer.FileText, typer.Argument(help='Operator-selected aggregate JSON file, or - for stdin')],
        minimum: Annotated[int, typer.Option('--minimum', min=2)] = 11,
        markdown: Annotated[bool, typer.Option('--markdown')] = False,
        record_source: Annotated[str | None, typer.Option('--record-source', help='Operator-attested source SHA-256')] = None,
        project_root: Annotated[Path, typer.Option('--project-root')] = Path('.'),
    ):
        from geoagent_harness.data.tabular.suppression import build_group_release, group_release_markdown

        try:
            limit = 1_000_000
            text = partition.read(limit + 1)
            if len(text.encode()) > limit:
                raise ValueError('Partition exceeds the input limit')
            value = json.loads(text)
            if record_source is None:
                result = build_group_release(value, minimum=minimum)
            else:
                from geoagent_harness.task_actions.protected_releases import record_release

                result = record_release(project_root, record_source, value, minimum=minimum)
        except (ValueError, OSError) as error:
            typer.echo(f'Error: {error}', err=True)
            raise typer.Exit(2)
        typer.echo(group_release_markdown(result) if markdown else json.dumps(result, indent=2, allow_nan=False))

    @app.command('record-protected-csv-counts')
    def record_protected_csv_counts(
        path: Annotated[str, typer.Argument(help='CSV path under data/input')],
        group_by: Annotated[list[str], typer.Option('--group-by', help='Repeat for each grouping field')],
        project_root: Annotated[Path, typer.Option('--project-root')] = Path('.'),
        minimum: Annotated[int, typer.Option('--minimum', min=2)] = 11,
    ):
        from geoagent_harness.task_actions.protected_releases import record_csv_release

        try:
            result = record_csv_release(project_root, path, group_by, minimum=minimum)
        except (ValueError, OSError, RuntimeError) as error:
            typer.echo(f'Error: {error}', err=True)
            raise typer.Exit(2)
        typer.echo(json.dumps(result, indent=2, allow_nan=False))

    @app.command('read-protected-group-counts')
    def read_protected_group_counts(
        source_sha256: Annotated[str, typer.Argument()],
        project_root: Annotated[Path, typer.Option('--project-root')] = Path('.'),
        markdown: Annotated[bool, typer.Option('--markdown')] = False,
    ):
        from geoagent_harness.data.tabular.suppression import group_release_markdown
        from geoagent_harness.task_actions.protected_releases import read_release

        try:
            result = read_release(project_root, source_sha256)
        except (ValueError, OSError) as error:
            typer.echo(f'Error: {error}', err=True)
            raise typer.Exit(2)
        typer.echo(group_release_markdown(result) if markdown else json.dumps(result, indent=2, allow_nan=False))

    @app.command('inspect-table')
    def inspect_table(path:Annotated[str,typer.Argument()],project_root:Annotated[Path,typer.Option('--project-root')]=Path('.'),options:Annotated[str,typer.Option('--options',help='Typed AnalysisOptions JSON, including source_options')]='{}',report:Annotated[bool,typer.Option('--report',help='Print the computed readiness report as Markdown instead of JSON')]=False):
        from geoagent_harness.data.tabular.analytical_service import profile_table
        try:
            result=profile_table(project_root,path,json.loads(options))
            if report:
                if not result.get('readiness_assessment'):raise ValueError(result.get('readiness_status','Readiness report unavailable'))
                typer.echo(result['readiness_assessment']['report_markdown'])
            else:typer.echo(json.dumps(result,indent=2,allow_nan=False))
        except (ValueError,OSError,RuntimeError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    @app.command('table-guidance')
    def guidance(path:Annotated[str,typer.Argument()],project_root:Annotated[Path,typer.Option('--project-root')]=Path('.'),source_options:Annotated[str,typer.Option('--source-options')]='null'):
        from geoagent_harness.data.tabular.analytical_service import recommend_fields
        try:typer.echo(json.dumps(recommend_fields(project_root,path,source_options=json.loads(source_options)),indent=2,allow_nan=False))
        except (ValueError,OSError,RuntimeError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    @app.command('inspect-csv')
    def inspect(path: Annotated[str,typer.Argument()], project_root: Annotated[Path,typer.Option('--project-root')]=Path('.'), delimiter: Annotated[str,typer.Option('--delimiter')]=',', preview_rows: Annotated[int,typer.Option('--preview-rows')]=5):
        from geoagent_harness.data.tabular.service import inspect_csv
        from geoagent_harness.platform.settings import load_settings
        from geoagent_harness.contracts.redaction import redact_value
        try:
            settings=load_settings().model_copy(update={'project_root':project_root.resolve()})
            typer.echo(json.dumps(redact_value(inspect_csv(path,settings,delimiter,preview_rows)),indent=2))
        except (ValueError,OSError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    @app.command('table-statistics')
    def statistics(path: Annotated[str,typer.Argument()], specification: Annotated[str,typer.Option('--specification',help='JSON StatisticsSpec, not Python code')], project_root: Annotated[Path,typer.Option('--project-root')]=Path('.'), missing_values: Annotated[str,typer.Option('--missing-values')]='{}',source_options:Annotated[str,typer.Option('--source-options')]='null'):
        from geoagent_harness.data.tabular.analytical_service import profile_table
        try:
            result=profile_table(project_root,path,{'statistics':json.loads(specification),'missing_values':json.loads(missing_values),'source_options':json.loads(source_options)})
            typer.echo(json.dumps(result,indent=2,allow_nan=False))
        except (ValueError,OSError,RuntimeError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    @app.command('workflow-plan')
    def plan(request_file: Annotated[Path,typer.Argument()], project_root: Annotated[Path,typer.Option('--project-root')]=Path('.'), request: Annotated[str,typer.Option('--request')]='Operator-authored typed workflow'):
        from geoagent_harness.contracts.planning import PlannerResult, WorkflowPlan
        from geoagent_harness.contracts.actions import EditRequest
        from geoagent_harness.capabilities.workflow import validate_edit
        from geoagent_harness.contracts.actions import InterfaceReviewedPlanSaveRequest
        from geoagent_harness.task_actions.artifacts import save_interface_reviewed_plan
        try:
            if request_file.stat().st_size>64000:raise ValueError('Workflow request exceeds 64 KiB')
            result=PlannerResult(model='operator-authored',original_request=request,context_references=[],plan=WorkflowPlan.model_validate_json(request_file.read_text()))
            validated=validate_edit(EditRequest(action='validate_plan_edit',planner_result=result),project_root=project_root)
            saved=save_interface_reviewed_plan(InterfaceReviewedPlanSaveRequest(action='save_reviewed_plan',planner_result=result,confirmed_plan_sha256=validated['plan_sha256'],allowed_skill_ids=validated['allowed_skill_ids']),project_root=project_root)
            typer.echo(json.dumps({'planner_result':validated,'saved':saved,'human_review_performed':False,'approval_performed':False,'execution_performed':False},indent=2))
        except (ValueError,OSError,RuntimeError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    def call(action,filename,sha,root,**extra):
        from geoagent_harness.task_actions.workflow import WorkflowRequest, prepare_workflow, authorize_workflow, execute_workflow
        try:
            result={'prepare_workflow':prepare_workflow,'authorize_workflow':authorize_workflow,'execute_workflow':execute_workflow}[action](WorkflowRequest(action=action,plan_filename=filename,confirmed_plan_sha256=sha,**extra),project_root=root)
            typer.echo(json.dumps(result,indent=2))
        except (ValueError,OSError,RuntimeError) as error:
            typer.echo(f'Error: {error}',err=True);raise typer.Exit(2)

    @app.command('workflow-review')
    def review(filename: Annotated[str,typer.Argument()], plan_sha: Annotated[str,typer.Option('--plan-sha')], project_root: Annotated[Path,typer.Option('--project-root')]=Path('.')):
        call('prepare_workflow',filename,plan_sha,project_root)

    @app.command('workflow-authorize')
    def authorize(filename: Annotated[str,typer.Argument()], plan_sha: Annotated[str,typer.Option('--plan-sha')], review_sha: Annotated[str,typer.Option('--review-sha')], approver: Annotated[str,typer.Option('--approver')], reason: Annotated[str,typer.Option('--reason')], project_root: Annotated[Path,typer.Option('--project-root')]=Path('.')):
        call('authorize_workflow',filename,plan_sha,project_root,confirmed_review_sha256=review_sha,approve_required_steps=True,approver=approver,reason=reason)

    @app.command('workflow-execute')
    def execute(filename: Annotated[str,typer.Argument()], plan_sha: Annotated[str,typer.Option('--plan-sha')], review_sha: Annotated[str,typer.Option('--review-sha')], confirm: Annotated[bool,typer.Option('--confirm-execution')]=False, plan_approval: Annotated[str | None,typer.Option('--plan-approval')]=None, recipe_approval: Annotated[str | None,typer.Option('--recipe-approval')]=None, project_root: Annotated[Path,typer.Option('--project-root')]=Path('.')):
        if not confirm:typer.echo('Error: --confirm-execution is required',err=True);raise typer.Exit(2)
        call('execute_workflow',filename,plan_sha,project_root,confirmed_review_sha256=review_sha,confirm_execution=True,plan_approval_filename=plan_approval,recipe_approval_filename=recipe_approval)
