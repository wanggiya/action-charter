"""Owner-controlled review, run reservation and execution of a saved Python step."""
import json
from pathlib import Path

from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import CodeStepPolicyError, code_step_from_plan
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.task_actions.code_dispatch import bind_code_run, execute_approved_code_step, latest_code_run_binding
from geoagent_harness.task_actions.code_step_review import code_step_review, load_saved_code_plan
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore, _exclusive


def _standalone_plan(root, plan_filename):
    plan = load_saved_code_plan(root, plan_filename)
    if len(plan.steps) != 1:
        raise CodeStepPolicyError('This pilot reviews one standalone Python step')
    return plan


def review_or_reserve_code_run(root: Path, plan_filename: str, step_id: str, *, worker_image: str,
                               confirmed_plan_sha256=None, confirmed_review_sha256=None,
                               approver=None, reason=None):
    plan = load_saved_code_plan(root, plan_filename)
    if len(plan.steps) != 1:
        if any(value is not None for value in (confirmed_plan_sha256, confirmed_review_sha256, approver, reason)):
            raise CodeStepPolicyError('Review multi-step proposals one step at a time')
        from geoagent_harness.task_actions.studio_code_workflow import studio_code_workflow

        return studio_code_workflow(root, plan_filename=plan_filename, worker_image=worker_image, action='read')
    step = code_step_from_plan(plan, step_id)
    store = RunWorkspaceStore(root)
    if all(value is None for value in (confirmed_plan_sha256, confirmed_review_sha256, approver, reason)):
        existing = latest_code_run_binding(store, plan_filename, plan_sha256(plan), step_id, step.review_sha256())
        if existing is not None:
            return {'step_id': step_id, 'plan_sha256': existing.plan_sha256,
                    'review_sha256': existing.review_sha256, 'proposal': step.model_dump(mode='json'),
                    'approval_id': existing.approval_id, 'run_id': existing.run_id,
                    'approval_performed': False, 'execution_performed': False}
    review = code_step_review(
        root, plan_filename, step_id, worker_image=worker_image,
        confirmed_plan_sha256=confirmed_plan_sha256, confirmed_review_sha256=confirmed_review_sha256,
        approver=approver, reason=reason,
    )
    if not review['approval_performed']:
        return review
    plan = _standalone_plan(root, plan_filename)
    step = code_step_from_plan(plan, step_id)
    run = store.create([item.path for item in step.inputs])
    bind_code_run(plan, step_id, project_root=root, run_id=run.run_id,
                  approval_id=review['approval_id'], allowed_image=worker_image)
    _record_review_origin(store, run.run_id, plan_filename, review['approval_id'])
    return {**review, 'run_id': run.run_id}


def _record_review_origin(store, run_id, plan_filename, approval_id):
    FileJsonRecords(store.directory / run_id / 'code-review-origins', max_bytes=4096, immutable=True).create(
        f'{approval_id}.json', json.dumps({'plan_filename': plan_filename, 'approval_id': approval_id}),
    )


def renew_reserved_code_run(root: Path, plan_filename: str, step_id: str, *, worker_image: str,
                            run_id: str, approval_id: str, confirmed_plan_sha256: str,
                            confirmed_review_sha256: str, approver: str, reason: str):
    from geoagent_harness.task_actions.code_resume import assess_code_resume

    plan = _confirmed_plan(root, plan_filename, step_id, confirmed_plan_sha256, confirmed_review_sha256)
    store = RunWorkspaceStore(root)
    store.load(run_id)
    with _exclusive(store.directory / run_id):
        latest = latest_code_run_binding(store, plan_filename, confirmed_plan_sha256,
                                         step_id, confirmed_review_sha256)
        if latest is None or latest.run_id != run_id or latest.approval_id != approval_id:
            raise CodeStepPolicyError('Only the latest reservation for this proposal can be renewed')
        assessment = assess_code_resume(plan, step_id, project_root=root, run_id=run_id,
                                        approval_id=approval_id, allowed_image=worker_image)
        if assessment['disposition'] != 'approval_expired':
            raise CodeStepPolicyError('Only an expired, unstarted reservation can be renewed')
        review = code_step_review(
            root, plan_filename, step_id, worker_image=worker_image,
            confirmed_plan_sha256=confirmed_plan_sha256, confirmed_review_sha256=confirmed_review_sha256,
            approver=approver, reason=reason,
        )
        bind_code_run(plan, step_id, project_root=root, run_id=run_id,
                      approval_id=review['approval_id'], allowed_image=worker_image)
        _record_review_origin(store, run_id, plan_filename, review['approval_id'])
        return {**review, 'run_id': run_id}


def assess_reserved_code_run(root: Path, plan_filename: str, step_id: str, *, worker_image: str,
                             run_id: str, approval_id: str, confirmed_plan_sha256: str,
                             confirmed_review_sha256: str):
    from geoagent_harness.task_actions.code_resume import assess_code_resume

    plan = _confirmed_plan(root, plan_filename, step_id, confirmed_plan_sha256, confirmed_review_sha256)
    return assess_code_resume(plan, step_id, project_root=root, run_id=run_id,
                              approval_id=approval_id, allowed_image=worker_image)


def _confirmed_plan(root, plan_filename, step_id, plan_digest, review_digest):
    plan = _standalone_plan(root, plan_filename)
    step = code_step_from_plan(plan, step_id)
    if plan_sha256(plan) != plan_digest or step.review_sha256() != review_digest:
        raise CodeStepPolicyError('Saved plan or reviewed code changed')
    return plan


def execute_reserved_code_run(root: Path, plan_filename: str, step_id: str, *, worker_image: str,
                              run_id: str, approval_id: str, confirmed_plan_sha256: str,
                              confirmed_review_sha256: str):
    plan = _confirmed_plan(root, plan_filename, step_id, confirmed_plan_sha256, confirmed_review_sha256)
    from geoagent_harness.task_actions.code_resume import assess_code_resume

    assessment = assess_code_resume(plan, step_id, project_root=root, run_id=run_id,
                                    approval_id=approval_id, allowed_image=worker_image)
    if assessment['disposition'] != 'ready_to_start':
        raise CodeStepPolicyError('Run already has execution evidence; open the recorded result')
    record = execute_approved_code_step(plan, step_id, project_root=root, run_id=run_id,
                                        approval_id=approval_id, allowed_image=worker_image)
    return {'run_id': run_id, 'step_id': step_id, 'published': len(record.outputs)}
