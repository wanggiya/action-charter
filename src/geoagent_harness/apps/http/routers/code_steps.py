"""Explicit local-owner actions for the saved Python step pilot."""
from http import HTTPStatus
import os
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from geoagent_harness.apps.http.context import RESPONSE_SENT
from geoagent_harness.contracts.code_step import Digest
from geoagent_harness.contracts.run_workspace import RunId, StepId
from geoagent_harness.core.policy.approvals import ApprovalError
from geoagent_harness.platform.storage.contracts import RepositoryError
from geoagent_harness.task_actions.studio_code_step import assess_reserved_code_run, execute_reserved_code_run, renew_reserved_code_run, review_or_reserve_code_run


class ReviewCodeRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    plan_filename: Annotated[str, Field(min_length=1, max_length=256)]
    step_id: StepId
    confirmed_plan_sha256: Digest | None = None
    confirmed_review_sha256: Digest | None = None
    approver: Annotated[str, Field(min_length=1, max_length=120)] | None = None
    reason: Annotated[str, Field(min_length=1, max_length=512)] | None = None


class ExecuteCodeRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    plan_filename: Annotated[str, Field(min_length=1, max_length=256)]
    step_id: StepId
    run_id: RunId
    approval_id: Annotated[str, Field(pattern=r'^approval-[0-9]{8}t[0-9]{6}z-[a-f0-9]{8}$')]
    confirmed_plan_sha256: Digest
    confirmed_review_sha256: Digest


class RenewCodeRequest(ExecuteCodeRequest):
    approver: Annotated[str, Field(min_length=1, max_length=120)]
    reason: Annotated[str, Field(min_length=1, max_length=512)]


def post_code_step(handler, context, payload):
    if handler.headers.get('Sec-Fetch-Site') == 'cross-site':
        handler._send(HTTPStatus.FORBIDDEN, {'error': 'Request origin is not allowed'})
        return RESPONSE_SENT
    worker_image = os.environ.get('ACTIONCHARTER_CODE_WORKER_IMAGE')
    if not worker_image:
        handler._send(HTTPStatus.CONFLICT, {'error': 'The launcher has no admitted Python worker image'})
        return RESPONSE_SENT
    action = {
        '/api/v1/code-steps/review': review_or_reserve_code_run,
        '/api/v1/code-steps/execute': execute_reserved_code_run,
        '/api/v1/code-steps/resume-check': assess_reserved_code_run,
        '/api/v1/code-steps/renew': renew_reserved_code_run,
    }[handler.path]
    try:
        request_type = {
            review_or_reserve_code_run: ReviewCodeRequest,
            renew_reserved_code_run: RenewCodeRequest,
        }.get(action, ExecuteCodeRequest)
        request = request_type.model_validate(payload)
    except ValueError:
        handler._send(HTTPStatus.BAD_REQUEST, {'error': 'Invalid code step request'})
        return RESPONSE_SENT
    try:
        return action(context.project_root, worker_image=worker_image, **request.model_dump())
    except (ApprovalError, OSError, RepositoryError, ValueError):
        # Do not return paths, code emitted by the worker, or invalid request values.
        handler._send(HTTPStatus.CONFLICT, {'error': 'Code step blocked. Check its review or recorded run evidence.'})
        return RESPONSE_SENT



class CodeWorkflowRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['read', 'reserve', 'review', 'authorize', 'execute']
    plan_filename: Annotated[str, Field(min_length=1, max_length=256)]
    run_id: RunId | None = None
    step_id: StepId | None = None
    confirmed_review_sha256: Digest | None = None
    approver: Annotated[str, Field(min_length=1, max_length=120)] | None = None
    reason: Annotated[str, Field(min_length=1, max_length=512)] | None = None


def post_code_workflow(handler, context, payload):
    from geoagent_harness.task_actions.studio_code_workflow import studio_code_workflow

    if handler.headers.get('Sec-Fetch-Site') == 'cross-site':
        handler._send(HTTPStatus.FORBIDDEN, {'error': 'Request origin is not allowed'})
        return RESPONSE_SENT
    worker_image = os.environ.get('ACTIONCHARTER_CODE_WORKER_IMAGE')
    if not worker_image:
        handler._send(HTTPStatus.CONFLICT, {'error': 'The launcher has no admitted Python worker image'})
        return RESPONSE_SENT
    try:
        request = CodeWorkflowRequest.model_validate(payload)
        confirmation = (request.confirmed_review_sha256, request.approver, request.reason)
        if (request.action == 'authorize' and not all(confirmation)
                or request.action != 'authorize' and any(value is not None for value in confirmation)):
            raise ValueError('Approval must be explicit')
    except ValueError:
        handler._send(HTTPStatus.BAD_REQUEST, {'error': 'Invalid code workflow request'})
        return RESPONSE_SENT
    try:
        return studio_code_workflow(context.project_root, worker_image=worker_image, **request.model_dump())
    except (ApprovalError, KeyError, OSError, RepositoryError, ValueError):
        handler._send(HTTPStatus.CONFLICT, {'error': 'Code workflow blocked. Inspect the saved run and review evidence.'})
        return RESPONSE_SENT
