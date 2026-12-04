import {useEffect, useState} from 'react';
import {linkedPlannerTiming, readPlannerProgress} from '../lib/planner-progress';
import {recordedDuration, type WorkflowRun} from '../lib/workflow-tools';

const executionLabels: Record<string, string> = {
  queued: 'Queued', running: 'Running', cancelling: 'Stopping', cancelled: 'Cancelled',
  completed: 'Completed', validated_success: 'Completed', reused_completed: 'Reused',
  failed: 'Failed', validation_failed: 'Validation failed', interrupted: 'Interrupted',
  skipped: 'Skipped', denied: 'Denied',
};

function executionLabel(status: string) {
  return Object.hasOwn(executionLabels, status) ? executionLabels[status] : 'Unknown';
}

function validationState(value: unknown) {
  if (value && typeof value === 'object' && 'passed' in value && typeof value.passed === 'boolean') {
    return value.passed ? 'Passed' : 'Failed';
  }
  return 'Not recorded';
}

function reviewLabel(run: WorkflowRun) {
  switch (run.critic_review?.status) {
    case 'complete': return 'Completed';
    case 'queued': return 'Waiting';
    case 'running': return 'Reviewing';
    case 'unavailable': return run.critic_review.error_code === 'model_timeout' ? 'Timed out' : 'Incomplete';
    case 'not_requested': return 'Not requested';
    default: return 'Not recorded';
  }
}

export function RunTimeline({run}: {run: WorkflowRun}) {
  const [open, setOpen] = useState(false);
  const [planning, setPlanning] = useState<ReturnType<typeof linkedPlannerTiming>>(null);
  const [planningNotice, setPlanningNotice] = useState('');
  const {conversation_id: conversationId, run_id: runId} = run;
  useEffect(() => {
    setPlanning(null);
    setPlanningNotice('');
    if (!open || !conversationId) return;
    const controller = new AbortController();
    setPlanningNotice('Reading diagnostics…');
    void readPlannerProgress(conversationId, controller.signal).then(rows => {
      if (controller.signal.aborted) return;
      const timing = linkedPlannerTiming(rows, runId);
      setPlanning(timing);
      setPlanningNotice(timing ? '' : 'No linked submission timing retained');
    }).catch(() => {
      if (!controller.signal.aborted) setPlanningNotice('Diagnostics unavailable');
    });
    return () => controller.abort();
  }, [open, conversationId, runId]);

  const checks = run.steps.map(step => validationState(step.validation_outcome));
  const passed = checks.filter(status => status === 'Passed').length;
  const failed = checks.filter(status => status === 'Failed').length;
  const validation = failed ? `${failed} failed · ${passed} passed` :
    passed ? `${passed} passed` : 'Not recorded';
  const executionTime = recordedDuration(run.started_at, run.finished_at);
  const reviewTime = recordedDuration(run.critic_review?.started_at, run.critic_review?.finished_at);

  return <details className="result-run-timeline" onToggle={event => setOpen(event.currentTarget.open)}>
    <summary>Run timeline</summary>
    <dl>
      <div><dt>Planner submission</dt><dd>{planning ?
        planning.elapsed == null ? 'Linked · duration unavailable' : `Linked · ${planning.elapsed.toFixed(1)} s` :
        planningNotice || 'No linked submission timing'}</dd></div>
      <div><dt>Execution</dt><dd>{executionLabel(run.status)}{executionTime && ` · ${executionTime}`}</dd></div>
      <div><dt>Recorded step validation</dt><dd>{validation}</dd></div>
      <div><dt>Advisory review</dt><dd>{reviewLabel(run)}{reviewTime && ` · ${reviewTime}`}</dd></div>
    </dl>
    {planning && planning.calls.length > 0 && <ol aria-label="Recorded Planner model calls">
      {planning.calls.map((call, index) => <li key={call.id}>
        <strong>Model call {index + 1}</strong>
        <span>{call.error_code === 'model_timeout' ? 'Timed out' : executionLabel(call.status)}</span>
        {call.resources && <span>{call.resources.elapsed_seconds.toFixed(1)} s</span>}
        <span>Reported tokens: {call.prompt_tokens ?? 'unknown'} input · {call.completion_tokens ?? 'unknown'} output</span>
      </li>)}
    </ol>}
    <ol aria-label="Recorded operations">
      {run.steps.map((step, index) => {
        const duration = recordedDuration(step.started_at, step.finished_at);
        return <li key={step.step_id}>
          <strong>Step {index + 1}</strong>
          <span>{executionLabel(step.status)}{duration && ` · ${duration}`}</span>
          <span>Validation {checks[index].toLowerCase()}</span>
        </li>;
      })}
    </ol>
  </details>;
}
