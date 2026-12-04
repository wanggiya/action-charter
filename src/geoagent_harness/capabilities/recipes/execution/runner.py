"""Approval-gated deterministic recipe execution."""

from __future__ import annotations
from pathlib import Path

from typing import Any, Callable

from geoagent_harness.core.policy.write_policy import WritePolicyError

from geoagent_harness.platform.settings import MCPSettings
from geoagent_harness.contracts.recipes import RecipeApprovalRecord
from geoagent_harness.capabilities.recipes.execution.dispatcher import RecipeDispatchError, dispatch_recipe_step
from geoagent_harness.core.policy.recipe_execution import RecipeExecutionPolicyError, build_recipe_execution_envelope
from geoagent_harness.contracts.recipes import ConvertRasterRecipeArguments, ConvertVectorRecipeArguments, LoadVectorToPostGISRecipeArguments, RecipeRunResult, RecipeStepRunResult, WorkflowRecipe
from geoagent_harness.contracts.redaction import redact_value
from geoagent_harness.contracts.skill_registry import SkillAccess, SkillRegistry
from geoagent_harness.data.spatial.skills.convert_vector.validation import ConvertVectorValidationError, validate_vector_conversion, validate_vector_reprojection
from geoagent_harness.data.spatial.skills.convert_raster.schemas import ConvertRasterArguments
from geoagent_harness.data.spatial.skills.convert_raster.validation import ConvertRasterValidationError, validate_raster_conversion
from geoagent_harness.core.verification.postgis import PostGISVerificationError, validate_postgis_layer


_EXPECTED_VERIFIERS = {
    "reproject_vector": "geoagent_harness.data.spatial.skills.convert_vector.validation:validate_vector_reprojection",
    "convert_vector": (
        "geoagent_harness.skills.convert_vector."
        "validation:validate_vector_conversion"
    ),
    "convert_raster": (
        "geoagent_harness.skills.convert_raster."
        "validation:validate_raster_conversion"
    ),
    "load_vector_to_postgis": (
        "geoagent_harness.verifier.postgis:validate_postgis_layer"
    ),
}


from geoagent_harness.contracts.tabular import WRITE_IDS as TABULAR_WRITE_IDS, is_table_write, is_extension
from geoagent_harness.data.tabular.service import validate_output as validate_tabular_output
from geoagent_harness.contracts.paths import TabularError
from geoagent_harness.contracts.postgres import WRITE_IDS as PG_WRITES
from geoagent_harness.data.databases.postgres.service import validate_output as validate_postgres_output, PostgresError
_EXPECTED_VERIFIERS.update({id:'geoagent_harness.postgres.service:validate_output' for id in PG_WRITES})
_EXPECTED_VERIFIERS.update({id: 'geoagent_harness.tabular.service:validate_output' for id in TABULAR_WRITE_IDS})

class RecipeRunError(RuntimeError):
    """Raised when an approved recipe cannot run safely."""


def _structured_validation(
    value: Any,
) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        payload = value.model_dump(
            mode="json"
        )
    elif isinstance(value, dict):
        payload = value
    else:
        raise RecipeRunError(
            "verifier returned an unsupported result"
        )

    redacted = redact_value(payload)

    if not isinstance(redacted, dict):
        raise RecipeRunError(
            "validation result must be an object"
        )

    return redacted


def _validate_conversion_step(
    *,
    arguments: dict[str, Any],
    settings: MCPSettings,
):
    try:
        typed = (
            ConvertVectorRecipeArguments.model_validate(
                arguments
            )
        )
    except Exception as exc:
        raise RecipeRunError(
            "conversion arguments failed "
            "validation before verification"
        ) from exc

    return validate_vector_conversion(
        path=Path(typed.path),
        target_path=Path(
            typed.target_path
        ),
        input_root=settings.input_root,
        output_root=settings.output_root,
        source_layer=typed.source_layer,
        target_layer=typed.target_layer,
        source_epsg=typed.source_epsg,
    )

def _validate_raster_conversion_step(
    *,
    arguments: dict[str, Any],
    settings: MCPSettings,
):
    """Validate one exact converted raster step."""

    try:
        typed = (
            ConvertRasterRecipeArguments
            .model_validate(arguments)
        )

        wrapped = ConvertRasterArguments(
            path=Path(typed.path),
            target_path=Path(
                typed.target_path
            ),
            target_crs=typed.target_crs,
            resampling=typed.resampling,
        )
    except Exception as exc:
        raise RecipeRunError(
            "raster conversion arguments failed "
            "validation before verification"
        ) from exc

    return validate_raster_conversion(
        wrapped,
        settings=settings,
    )


def _validate_postgis_load_step(*, arguments: dict[str, Any], settings: MCPSettings):
    """Independently validate the exact table created by a load step."""

    try:
        typed = LoadVectorToPostGISRecipeArguments.model_validate(arguments)
    except Exception as exc:
        raise RecipeRunError(
            "PostGIS load arguments failed validation before verification"
        ) from exc

    return validate_postgis_layer(
        target_schema=typed.target_schema,
        target_table=typed.target_table,
        settings=settings,
    )

def _run_approved_recipe(
    *,
    recipe: WorkflowRecipe,
    approval: RecipeApprovalRecord,
    registry: SkillRegistry,
    settings: MCPSettings,
    progress_callback: Callable[[str, str, str], None] | None = None,
) -> RecipeRunResult:
    """Execute and validate one exact approved recipe."""

    try:
        envelope = (
            build_recipe_execution_envelope(
                recipe=recipe,
                approval=approval,
                registry=registry,
            )
        )
    except RecipeExecutionPolicyError as exc:
        raise RecipeRunError(
            "approved recipe execution envelope "
            "could not be built"
        ) from exc

    skills_by_step = {
        step.step_id: registry.get_skill(
            step.skill_id
        )
        for step in envelope.steps
    }

    write_steps = [
        step_id
        for step_id, skill in skills_by_step.items()
        if skill.access != SkillAccess.READ_ONLY
    ]

    if (
        write_steps
        and not settings.enable_write_tools
    ):
        raise RecipeRunError(
            "recipe contains write steps but "
            "write tools are disabled"
        )

    step_results: list[
        RecipeStepRunResult
    ] = []
    completed: set[str] = set()
    validated: set[str] = set()
    warnings: list[str] = []

    steps_by_id = {
        step.step_id: step
        for step in envelope.steps
    }

    for step_id in (
        envelope.topological_step_ids
    ):
        from geoagent_harness.platform.execution_control import checkpoint, progress
        checkpoint()
        step = steps_by_id[step_id]
        skill = skills_by_step[step_id]

        progress(step_id, step.skill_id, "running")

        if progress_callback is not None:
            progress_callback(step_id, step.skill_id, "running")

        missing_dependencies = [
            dependency
            for dependency in step.depends_on
            if dependency not in completed
        ]

        if missing_dependencies:
            raise RecipeRunError(
                f"step {step_id!r} has incomplete "
                "dependencies: "
                + ", ".join(
                    missing_dependencies
                )
            )

        try:
            if step_id in envelope.approved_step_ids:
                # A long earlier step must not let expired authority start a write.
                build_recipe_execution_envelope(recipe=recipe, approval=approval, registry=registry)
            execution = dispatch_recipe_step(
                envelope=envelope,
                step_id=step_id,
                registry=registry,
                settings=settings,
                **({"completed_results": {item.step_id: item for item in step_results}}
                   if is_table_write(step.skill_id) or step.skill_id in PG_WRITES
                   or step.skill_id in {'validate_postgres_import', 'turf_analysis'} else {}),
            )
        except (RecipeDispatchError, RecipeExecutionPolicyError, WritePolicyError) as exc:
            if progress_callback is not None:
                progress_callback(step_id, step.skill_id, "failed")
            raise RecipeRunError(
                f"recipe step {step_id!r} "
                "failed dispatch"
            ) from exc

        if not skill.validation_required:
            step_results.append(
                RecipeStepRunResult(
                    step_id=step_id,
                    skill_id=step.skill_id,
                    status="completed",
                    execution=execution,
                    validation_result=None,
                    execution_performed=True,
                    validation_performed=execution.validation_performed,
                )
            )
            completed.add(step_id)
            progress(step_id, step.skill_id, "completed", execution.result)
            if progress_callback is not None:
                progress_callback(step_id, step.skill_id, "completed")
            continue

        expected_verifier = "geoagent_harness.tabular.service:validate_output" if is_extension(step.skill_id) else _EXPECTED_VERIFIERS.get(step.skill_id)

        if expected_verifier is None:
            raise RecipeRunError(
                f"skill {step.skill_id!r} has no "
                "hard-coded verifier"
            )

        if skill.verifier != expected_verifier:
            raise RecipeRunError(
                f"skill {step.skill_id!r} verifier "
                "does not match the hard-coded policy"
            )

        try:
            if step.skill_id in PG_WRITES:
                validation = validate_postgres_output(execution.result, settings)
            elif is_table_write(step.skill_id):
                validation = validate_tabular_output(execution.result, settings)
            elif step.skill_id == "reproject_vector":
                from geoagent_harness.contracts.recipes import ReprojectVectorRecipeArguments
                args = ReprojectVectorRecipeArguments.model_validate(step.arguments)
                validation = validate_vector_reprojection(
                    path=Path(args.path), target_path=Path(args.target_path),
                    target_epsg=args.target_epsg, input_root=settings.input_root,
                    output_root=settings.output_root, source_layer=args.source_layer,
                    target_layer=args.target_layer,
                )
            elif step.skill_id == "convert_vector":
                validation = (
                    _validate_conversion_step(
                        arguments=step.arguments,
                        settings=settings,
                    )
                )
            elif step.skill_id == (
                "convert_raster"
            ):
                validation = (
                    _validate_raster_conversion_step(
                        arguments=step.arguments,
                        settings=settings,
                    )
                )
            elif step.skill_id == "load_vector_to_postgis":
                validation = _validate_postgis_load_step(
                    arguments=step.arguments,
                    settings=settings,
                )
            else:
                raise RecipeRunError(
                    f"skill {step.skill_id!r} has no "
                    "implemented recipe verifier"
                )
        except (
            PostgresError,
            TabularError,
            ConvertRasterValidationError,
            ConvertVectorValidationError,
            PostGISVerificationError,
        ) as exc:
            raise RecipeRunError(
                f"verification for step "
                f"{step_id!r} could not run"
            ) from exc

        validation_payload = (
            _structured_validation(
                validation
            )
        )

        validation_passed = (
            validation_payload.get("passed")
            is True
        )

        validation_warnings = (
            validation_payload.get(
                "warnings",
                [],
            )
        )

        if isinstance(
            validation_warnings,
            list,
        ):
            warnings.extend(
                str(warning)
                for warning in validation_warnings
            )

        if not validation_passed:
            step_results.append(
                RecipeStepRunResult(
                    step_id=step_id,
                    skill_id=step.skill_id,
                    status="validation_failed",
                    execution=execution,
                    validation_result=(
                        validation_payload
                    ),
                    execution_performed=True,
                    validation_performed=True,
                )
            )

            if progress_callback is not None:
                progress_callback(step_id, step.skill_id, "validation_failed")

            progress(step_id, step.skill_id, "validation_failed", execution.result, validation_payload)

            return RecipeRunResult(
                recipe_id=recipe.recipe_id,
                recipe_sha256=(
                    envelope.recipe_sha256
                ),
                approval_id=(
                    envelope.approval_id
                ),
                final_status=(
                    "validation_failed"
                ),
                step_results=step_results,
                failed_step_id=step_id,
                warnings=warnings,
                execution_performed=True,
                validation_performed=True,
            )

        validated.add(step_id)
        completed.add(step_id)

        step_results.append(
            RecipeStepRunResult(
                step_id=step_id,
                skill_id=step.skill_id,
                status="validated_success",
                execution=execution,
                validation_result=(
                    validation_payload
                ),
                execution_performed=True,
                validation_performed=True,
            )
        )
        if progress_callback is not None:
            progress_callback(step_id, step.skill_id, "validated_success")
        progress(step_id, step.skill_id, "validated_success", execution.result, validation_payload)

    expected_validations = {
        step_id
        for step_id, skill in skills_by_step.items()
        if skill.validation_required
    }

    if validated != expected_validations:
        raise RecipeRunError(
            "recipe validation scope was not "
            "completed"
        )

    return RecipeRunResult(
        recipe_id=recipe.recipe_id,
        recipe_sha256=envelope.recipe_sha256,
        approval_id=envelope.approval_id,
        final_status="validated_success",
        step_results=step_results,
        failed_step_id=None,
        warnings=warnings,
        execution_performed=True,
        validation_performed=bool(
            expected_validations
        ),
    )


def run_approved_recipe(*, recipe, approval, registry, settings, progress_callback=None):
    from geoagent_harness.core.policy.write_policy import authority, effective
    from geoagent_harness.platform.settings import authority_workspace_settings
    from contextlib import nullcontext
    settings=authority_workspace_settings(settings)
    writes=any(registry.get_skill(step.skill_id).access!=SkillAccess.READ_ONLY for step in recipe.steps)
    with (authority(settings.project_root, approval) if writes else nullcontext()):
        return _run_approved_recipe(recipe=recipe, approval=approval, registry=registry,
            settings=effective(settings), progress_callback=progress_callback)
