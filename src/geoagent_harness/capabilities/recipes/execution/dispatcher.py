"""Hard-coded dispatcher for approved recipe skills."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import ValidationError

from geoagent_harness.platform.settings import MCPSettings
from geoagent_harness.contracts.recipes import ConvertRasterRecipeArguments, ConvertVectorRecipeArguments, ReprojectVectorRecipeArguments, GenerateReportRecipeArguments, InspectVectorRecipeArguments, LoadVectorToPostGISRecipeArguments, RecipeExecutionEnvelope, RecipeStepExecutionResult, InspectRasterRecipeArguments, ValidatePostGISLayerRecipeArguments
from geoagent_harness.contracts.redaction import redact_value
from geoagent_harness.contracts.skill_registry import SkillRegistry, SkillAccess, SkillStatus
from geoagent_harness.data.spatial.skills.convert_vector.service import ConvertVectorError, convert_vector, reproject_vector_to_geopackage
from geoagent_harness.data.spatial.skills.convert_raster.schemas import ConvertRasterArguments
from geoagent_harness.data.spatial.skills.convert_raster.service import ConvertRasterError, convert_raster
from geoagent_harness.data.spatial.skills.inspect_vector.service import InspectVectorError, inspect_vector
from geoagent_harness.data.spatial.skills.load_vector_to_postgis.service import LoadVectorError, load_vector_to_postgis
from geoagent_harness.core.verification.postgis import PostGISVerificationError, validate_postgis_layer

from geoagent_harness.data.spatial.adapters.raster_inspection import RasterInspectionError
from geoagent_harness.data.spatial.skills.inspect_raster.policy import InspectRasterPolicyError
from geoagent_harness.data.spatial.skills.inspect_raster.schemas import InspectRasterArguments
from geoagent_harness.data.spatial.skills.inspect_raster.service import inspect_raster


_EXPECTED_ENTRYPOINTS = {
    "turf_analysis": "geoagent_harness.data.spatial.skills.turf_analysis:turf_analysis",
    "measure_vector_geometry": "geoagent_harness.data.spatial.skills.measure_vector_geometry:measure_vector_geometry",
    "measure_polygon_coverage": "geoagent_harness.data.spatial.skills.measure_polygon_coverage:measure_polygon_coverage",
    "measure_lines_by_region": "geoagent_harness.data.spatial.skills.measure_lines_by_region:measure_lines_by_region",
    "count_points_by_region": "geoagent_harness.data.spatial.skills.count_points_by_region:count_points_by_region",
    "inspect_vector": (
        "geoagent_harness.skills.inspect_vector."
        "service:inspect_vector"
    ),
    "reproject_vector": "geoagent_harness.data.spatial.skills.convert_vector.service:reproject_vector_to_geopackage",
    "convert_vector": (
        "geoagent_harness.skills.convert_vector."
        "service:convert_vector"
    ),
    "inspect_raster": (
        "geoagent_harness.skills.inspect_raster."
        "service:inspect_raster"
    ),
    "convert_raster": (
        "geoagent_harness.skills.convert_raster."
        "service:convert_raster"
    ),
    "load_vector_to_postgis": (
        "geoagent_harness.skills.load_vector_to_postgis."
        "service:load_vector_to_postgis"
    ),
    "validate_postgis_layer": (
        "geoagent_harness.verifier.postgis:validate_postgis_layer"
    ),
    "generate_report": (
        "geoagent_harness.reporting:write_report"
    ),
}


from geoagent_harness.contracts.tabular import ARGUMENTS as TABULAR_ARGUMENTS, WRITE_IDS as TABULAR_WRITE_IDS, is_extension
from geoagent_harness.data.tabular.service import run_operation as run_tabular, inspect_csv
from geoagent_harness.contracts.paths import TabularError
_EXPECTED_ENTRYPOINTS.update({id: 'geoagent_harness.tabular.service:' + ('inspect_csv' if id == 'inspect_csv' else 'run_operation') for id in TABULAR_ARGUMENTS})

from geoagent_harness.contracts.postgres import ARGUMENTS as PG_ARGUMENTS, READ_IDS as PG_READS
from geoagent_harness.data.databases.postgres.service import inspect as inspect_postgres, run_operation as run_postgres, PostgresError
_EXPECTED_ENTRYPOINTS.update({id:'geoagent_harness.postgres.service:'+('inspect' if id in PG_READS else 'run_operation') for id in PG_ARGUMENTS})

class RecipeDispatchError(RuntimeError):
    """Raised when a recipe step cannot be safely dispatched."""


def _step_from_envelope(
    envelope: RecipeExecutionEnvelope,
    step_id: str,
):
    matches = [
        step
        for step in envelope.steps
        if step.step_id == step_id
    ]

    if len(matches) != 1:
        raise RecipeDispatchError(
            f"execution envelope does not contain "
            f"exactly one step {step_id!r}"
        )

    return matches[0]


def _validate_registered_skill(
    *,
    skill_id: str,
    registry: SkillRegistry,
):
    try:
        skill = registry.get_skill(
            skill_id
        )
    except KeyError as exc:
        raise RecipeDispatchError(
            f"skill {skill_id!r} is not registered"
        ) from exc

    if skill.status != SkillStatus.IMPLEMENTED:
        raise RecipeDispatchError(
            f"skill {skill_id!r} is not implemented"
        )

    from geoagent_harness.contracts.operation_packages import ADAPTER_ENTRYPOINT
    expected_entrypoint = ADAPTER_ENTRYPOINT if is_extension(skill_id) else _EXPECTED_ENTRYPOINTS.get(skill_id)

    if expected_entrypoint is None:
        raise RecipeDispatchError(
            f"skill {skill_id!r} is not in the "
            "hard-coded dispatcher allowlist"
        )

    if skill.entrypoint != expected_entrypoint:
        raise RecipeDispatchError(
            f"skill {skill_id!r} registry entrypoint "
            "does not match the hard-coded dispatcher"
        )

    return skill


def _structured_result(
    value: Any,
) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        payload = value.model_dump(
            mode="json"
        )
    elif isinstance(value, dict):
        payload = value
    else:
        raise RecipeDispatchError(
            "skill returned an unsupported result type"
        )

    redacted = redact_value(payload)

    if not isinstance(redacted, dict):
        raise RecipeDispatchError(
            "skill result must be an object"
        )

    return redacted


def _dispatch_recipe_step(
    *,
    envelope: RecipeExecutionEnvelope,
    step_id: str,
    registry: SkillRegistry,
    settings: MCPSettings,
    completed_results: dict | None = None,
) -> RecipeStepExecutionResult:
    """Dispatch one exact allowlisted envelope step."""

    if envelope.execution_performed is not False:
        raise RecipeDispatchError(
            "execution envelope already claims execution"
        )

    step = _step_from_envelope(
        envelope,
        step_id,
    )

    if step.step_id not in (
        envelope.topological_step_ids
    ):
        raise RecipeDispatchError(
            "step is outside the validated "
            "topological scope"
        )

    skill = _validate_registered_skill(
        skill_id=step.skill_id,
        registry=registry,
    )

    if (
        skill.approval_required
        and step.step_id not in envelope.approved_step_ids
    ):
        raise RecipeDispatchError(
            "write step is outside the approved scope"
        )

    try:
        if step.skill_id in PG_ARGUMENTS:
            if step.skill_id not in PG_READS:
                from geoagent_harness.data.databases.postgres.service import claim_authority
                claim_authority(settings,envelope.approval_id,step_id)
            value=(inspect_postgres(step.skill_id,step.arguments,settings,completed_results) if step.skill_id=='validate_postgres_import' else inspect_postgres(step.skill_id,step.arguments,settings)) if step.skill_id in PG_READS else run_postgres(step.skill_id,step.arguments,settings,completed_results)
            if step.skill_id=='validate_postgres_import' and not value['passed']:
                raise PostgresError('Import mapping validation failed: '+str(value['column_findings'])[:1500])
            status='completed' if step.skill_id in PG_READS else 'completed_pending_validation'
            validation_performed=False
        elif is_extension(step.skill_id):
            from geoagent_harness.capabilities.registry.packages import execute_projection
            value = execute_projection(step.skill_id, step.arguments, settings, completed_results)
            status = 'completed_pending_validation'
            validation_performed = False
        elif step.skill_id in TABULAR_ARGUMENTS:
            typed = TABULAR_ARGUMENTS[step.skill_id].model_validate(step.arguments)
            if step.skill_id == 'inspect_csv':
                value = inspect_csv(**typed.model_dump(), settings=settings)
                status = 'completed'
            else:
                value = run_tabular(step.skill_id, step.arguments, settings, completed_results)
                status = 'completed_pending_validation'
            validation_performed = False

        elif step.skill_id == "turf_analysis":
            from geoagent_harness.data.spatial.skills.turf_analysis import turf_analysis
            upstream = {key: item.execution.result for key, item in (completed_results or {}).items()
                        if item.skill_id == 'turf_analysis' and item.status == 'completed'}
            try:
                value = turf_analysis(step.arguments, settings.project_root, step_results=upstream)
            except ValueError as error:
                raise RecipeDispatchError(f'{step_id}: {error}') from error
            status = "completed"
            validation_performed = False

        elif step.skill_id == "measure_vector_geometry":
            from geoagent_harness.data.spatial.skills.measure_vector_geometry import measure_vector_geometry
            value = measure_vector_geometry(step.arguments, settings.project_root)
            status = "completed"
            validation_performed = False

        elif step.skill_id == "measure_polygon_coverage":
            from geoagent_harness.data.spatial.skills.measure_polygon_coverage import measure_polygon_coverage
            value = measure_polygon_coverage(step.arguments, settings.project_root)
            status = "completed"
            validation_performed = False

        elif step.skill_id == "measure_lines_by_region":
            from geoagent_harness.data.spatial.skills.measure_lines_by_region import measure_lines_by_region
            value = measure_lines_by_region(step.arguments, settings.project_root)
            status = "completed"
            validation_performed = False

        elif step.skill_id == "count_points_by_region":
            from geoagent_harness.data.spatial.skills.count_points_by_region import count_points_by_region
            value = count_points_by_region(step.arguments, settings.project_root)
            status = "completed"
            validation_performed = False

        elif step.skill_id == "inspect_vector":
            arguments = (
                InspectVectorRecipeArguments.model_validate(
                    step.arguments
                )
            )

            value = inspect_vector(
                path=Path(arguments.path) if Path(arguments.path).is_absolute() else settings.project_root / arguments.path,
                input_root=settings.input_root,
            )

            status = "completed"
            validation_performed = False

        elif step.skill_id == "reproject_vector":
            arguments = ReprojectVectorRecipeArguments.model_validate(step.arguments)
            value = reproject_vector_to_geopackage(
                path=Path(arguments.path), target_path=Path(arguments.target_path),
                target_epsg=arguments.target_epsg, settings=settings,
                source_layer=arguments.source_layer, target_layer=arguments.target_layer,
            )
            status = "completed_pending_validation"
            validation_performed = False

        elif step.skill_id == "convert_vector":
            arguments = (
                ConvertVectorRecipeArguments.model_validate(
                    step.arguments
                )
            )

            value = convert_vector(
                path=Path(arguments.path),
                target_path=Path(
                    arguments.target_path
                ),
                settings=settings,
                source_epsg=arguments.source_epsg,
                source_layer=(
                    arguments.source_layer
                ),
                target_layer=(
                    arguments.target_layer
                ),
            )

            status = (
                "completed_pending_validation"
            )
            validation_performed = False

        elif step.skill_id == "inspect_raster":
            arguments = (
                InspectRasterRecipeArguments
                .model_validate(
                    step.arguments
                )
            )

            value = inspect_raster(
                InspectRasterArguments(
                    path=Path(arguments.path) if Path(arguments.path).is_absolute() else settings.project_root / arguments.path,
                    input_root=(
                        settings.input_root
                    ),
                )
            )

            status = "completed"
            validation_performed = False

        elif step.skill_id == "convert_raster":
            arguments = (
                ConvertRasterRecipeArguments
                .model_validate(
                    step.arguments
                )
            )

            value = convert_raster(
                ConvertRasterArguments(
                    path=Path(
                        arguments.path
                    ),
                    target_path=Path(
                        arguments.target_path
                    ),
                    target_crs=(
                        arguments.target_crs
                    ),
                    resampling=(
                        arguments.resampling
                    ),
                ),
                settings=settings,
            )

            status = (
                "completed_pending_validation"
            )
            validation_performed = False

        elif step.skill_id == "load_vector_to_postgis":
            arguments = LoadVectorToPostGISRecipeArguments.model_validate(
                step.arguments
            )
            value = load_vector_to_postgis(
                path=Path(arguments.path),
                target_schema=arguments.target_schema,
                target_table=arguments.target_table,
                settings=settings,
                source_layer=arguments.source_layer,
            )
            status = "completed_pending_validation"
            validation_performed = False

        elif step.skill_id == "validate_postgis_layer":
            arguments = ValidatePostGISLayerRecipeArguments.model_validate(
                step.arguments
            )
            value = validate_postgis_layer(
                target_schema=arguments.target_schema,
                target_table=arguments.target_table,
                settings=settings,
                expected_row_count=arguments.expected_row_count,
                expected_srid=arguments.expected_srid,
                expected_geometry_type=arguments.expected_geometry_type,
            )
            status = "completed"
            validation_performed = True

        elif step.skill_id == "generate_report":
            arguments = GenerateReportRecipeArguments.model_validate(
                step.arguments
            )
            value = {
                "status": "report_pending_evidence_persistence",
                "task_id": arguments.task_id,
                "target_schema": arguments.target_schema,
                "target_table": arguments.target_table,
                "validation_output_id": arguments.validation_output_id,
                "report_written": False,
                "note": (
                    "The authoritative report is written only after the "
                    "complete validated run result is assembled."
                ),
            }
            status = "completed"
            validation_performed = False

        else:
            # This remains unreachable unless code changes
            # without updating the hard-coded policy.
            raise RecipeDispatchError(
                "skill has no hard-coded dispatcher"
            )

    except ValidationError as exc:
        raise RecipeDispatchError(
            f"arguments for skill "
            f"{step.skill_id!r} are invalid"
        ) from exc
    except (
        PostgresError,
        TabularError,
        ConvertRasterError,
        ConvertVectorError,
        InspectRasterPolicyError,
        InspectVectorError,
        LoadVectorError,
        PostGISVerificationError,
        RasterInspectionError,
    ) as exc:
        raise RecipeDispatchError(
            f"skill {step.skill_id!r} "
            "execution failed"
        ) from exc

    return RecipeStepExecutionResult(
        step_id=step.step_id,
        skill_id=step.skill_id,
        status=status,
        output_ids=step.output_ids,
        result=_structured_result(value),
        execution_performed=True,
        validation_performed=(
            validation_performed
        ),
    )


def dispatch_recipe_step(*, envelope, step_id, registry, settings, completed_results=None):
    from contextlib import nullcontext
    from geoagent_harness.core.policy.write_policy import operation
    step = _step_from_envelope(envelope, step_id)
    skill = _validate_registered_skill(skill_id=step.skill_id, registry=registry)
    from geoagent_harness.contracts.inspection_formats import validate_inspector_source
    try:
        validate_inspector_source(step.skill_id, step.arguments)
    except ValueError as error:
        raise RecipeDispatchError(str(error)) from error
    with (nullcontext(settings) if skill.access == SkillAccess.READ_ONLY else operation(settings)) as active:
        return _dispatch_recipe_step(envelope=envelope, step_id=step_id, registry=registry,
            settings=active, completed_results=completed_results)
