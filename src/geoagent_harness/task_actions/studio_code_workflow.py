"""Local-owner Studio access to an immutable, saved multi-step Python proposal."""
from hashlib import sha256
import json
from pathlib import Path

from geoagent_harness.contracts.graph import plan_topological_order
from geoagent_harness.core.policy.approvals.service import plan_sha256
from geoagent_harness.core.policy.code_step import CodeStepPolicyError, code_branch_conditions, code_step_from_plan
from geoagent_harness.platform.storage.files import FileJsonRecords
from geoagent_harness.platform.workspace import runtime_store_path
from geoagent_harness.task_actions.code_dispatch import bind_code_run
from geoagent_harness.task_actions.code_step_review import code_step_review, load_saved_code_plan
from geoagent_harness.task_actions.code_workflow_resume import (
    assess_code_workflow, continue_code_workflow, review_code_workflow_artifact_inputs,
)
from geoagent_harness.workspaces.run_workspace import RunWorkspaceStore, _exclusive


def studio_code_workflow(root: Path, *, plan_filename: str, worker_image: str, action: str,
                         run_id=None, step_id=None, confirmed_review_sha256=None, approver=None, reason=None):
    if action not in {'read', 'reserve', 'review', 'authorize', 'execute'}:
        raise CodeStepPolicyError('Unknown workflow action')
    confirmation = (confirmed_review_sha256, approver, reason)
    if action == 'authorize':
        if not all(confirmation):
            raise CodeStepPolicyError('Exact review digest, approver and reason are required')
    elif any(value is not None for value in confirmation):
        raise CodeStepPolicyError('Approval fields require an explicit authorize action')
    plan = load_saved_code_plan(root, plan_filename)
    order = plan_topological_order(plan)
    if len(order) < 2:
        raise CodeStepPolicyError('Choose a saved multi-step Python proposal')
    branches = code_branch_conditions(plan)
    proposals = {key: code_step_from_plan(plan, key) for key in order}
    if any(proposal.image != worker_image for proposal in proposals.values()):
        raise CodeStepPolicyError('The reviewed workflow requires a different worker image')
    digest = plan_sha256(plan)
    key = f'{sha256(plan_filename.encode()).hexdigest()}.json'
    index = FileJsonRecords(runtime_store_path(root, 'workflow-state', 'code-workflows'),
                            max_bytes=4096, immutable=True)
    store = RunWorkspaceStore(root)

    def stored_run():
        try:
            record = index.read(key)
        except FileNotFoundError:
            return None
        if record.get('plan_sha256') != digest:
            raise CodeStepPolicyError('The saved workflow changed')
        return store.load(record.get('run_id'))

    manifest = stored_run()
    if action == 'reserve' and manifest is None:
        with _exclusive(index.ensure()):
            manifest = stored_run()
            if manifest is None:
                paths = list(dict.fromkeys(item.path for value in proposals.values() for item in value.inputs))
                manifest = store.create(paths)
                index.create(key, json.dumps({'plan_sha256': digest, 'run_id': manifest.run_id}))

    result = {'kind': 'code_workflow', 'plan_sha256': digest, 'run_id': manifest.run_id if manifest else None,
              'steps': [{'step_id': step.step_id, 'purpose': step.purpose, 'depends_on': step.depends_on,
                         'run_if': branches[step.step_id].model_dump(mode='json') if step.step_id in branches else None}
                        for step in plan.steps],
              'approval_performed': False, 'execution_performed': False}
    if manifest is None and action == 'read':
        return result
    if manifest is None or (action not in {'read', 'reserve'} and run_id != manifest.run_id):
        raise CodeStepPolicyError('Select the exact reserved workflow run')

    records = FileJsonRecords(store.directory / manifest.run_id / 'workflow-approvals', max_bytes=4096, immutable=True)

    def read_approvals():
        approvals = {}
        for key in order:
            try:
                value = records.read(f'{key}.json')
            except FileNotFoundError:
                continue
            approvals[key] = value['approval_id']
        return approvals

    scope = dict(project_root=root, run_id=manifest.run_id, allowed_image=worker_image)
    if action in {'read', 'reserve'}:
        return {**result, 'assessment': assess_code_workflow(plan, approvals=read_approvals(), **scope)}
    if action == 'execute':
        receipt = continue_code_workflow(plan, approvals=read_approvals(), expected_step_id=step_id, **scope)
        return {**result, 'step_id': step_id, 'execution_performed': True, 'published': len(receipt.outputs)}

    with _exclusive(records.ensure()):
        approvals = read_approvals()
        pending = assess_code_workflow(plan, approvals=approvals, **scope)
        if pending['disposition'] != 'awaiting_approval' or pending['next_step_id'] != step_id:
            raise CodeStepPolicyError('Choose the next step awaiting approval')
        proposal = proposals[step_id]
        dynamic = any(item.sha256 is None for item in proposal.artifact_inputs)
        confirmation = dict(approver=approver, reason=reason)
        if dynamic:
            review = review_code_workflow_artifact_inputs(
                plan, approvals=approvals, step_id=step_id, **scope,
                confirmed_artifact_review_sha256=confirmed_review_sha256, **confirmation,
            )
            review_digest = review['artifact_review_sha256']
        else:
            review_digest = sha256(json.dumps({
                'run_id': manifest.run_id, 'step_id': step_id, 'plan_sha256': digest,
                'review_sha256': proposal.review_sha256(),
            }, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
            if action == 'authorize' and confirmed_review_sha256 != review_digest:
                raise CodeStepPolicyError('Exact workflow step review is required')
            review = code_step_review(
                root, plan_filename, step_id, worker_image=worker_image,
                confirmed_plan_sha256=digest if action == 'authorize' else None,
                confirmed_review_sha256=proposal.review_sha256() if action == 'authorize' else None,
                **confirmation,
            )
            if review['approval_performed']:
                bind_code_run(plan, step_id, approval_id=review['approval_id'], **scope)
        if review['approval_performed']:
            records.create(f'{step_id}.json', json.dumps({'approval_id': review['approval_id']}))
        return {**result, 'step_id': step_id, 'proposal': proposal.model_dump(mode='json'),
                'artifact_inputs': review.get('artifact_inputs', [item.model_dump(mode='json') for item in proposal.artifact_inputs]), 'confirmation_sha256': review_digest,
                'approval_performed': review['approval_performed']}
