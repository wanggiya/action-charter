import {useEffect, useState} from 'react';
import {readPlannerProgress, submissionStage} from '../lib/planner-progress';

const stageLabels = {
  submitting: 'Submitting request…',
  processing: 'Processing request',
  waiting_for_model: 'Waiting for a model response',
  python_method_selection: 'Choosing how to perform the calculation',
  python_code_draft: 'Drafting custom code for review',
  python_code_correction: 'Correcting the draft before review',
  waiting_for_correction: 'Waiting for a corrected plan',
  run_recorded: 'Run recorded',
  model_timeout: 'Model request timed out',
  planning_failed: 'Planning failed',
  request_finished: 'Request finished',
} as const;
const terminalStages = new Set(['run_recorded', 'model_timeout', 'planning_failed', 'request_finished']);

export function PlannerSubmissionProgress({conversationId, submissionId}: {
  conversationId: string; submissionId: string;
}) {
  const [stage, setStage] = useState<string|null>(null);
  useEffect(() => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function refresh() {
      try {
        const records = await readPlannerProgress(conversationId, controller.signal);
        if (!controller.signal.aborted) setStage(submissionStage(records, submissionId));
      } catch {
        // The original submission remains responsible for reporting its outcome.
      }
      if (!controller.signal.aborted) timer = setTimeout(refresh, 2500);
    }
    const stream = new EventSource(`/api/v1/planner/progress/${conversationId}/${submissionId}`);
    stream.onmessage = event => {
      try {
        const {stage: code} = JSON.parse(event.data);
        if (typeof code !== 'string' || !Object.hasOwn(stageLabels, code)) return;
        setStage(stageLabels[code as keyof typeof stageLabels]);
        if (terminalStages.has(code)) stream.close();
      } catch {
        // Ignore malformed display-only events.
      }
    };
    stream.onerror = () => {
      stream.close();
      if (!controller.signal.aborted) void refresh();
    };
    return () => { stream.close(); controller.abort(); clearTimeout(timer); };
  }, [conversationId, submissionId]);

  return <p className="intent-notice" role="status">{stage ?? 'Submitting request…'}</p>;
}
