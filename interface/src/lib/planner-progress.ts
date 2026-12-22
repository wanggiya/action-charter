import {z} from 'zod';

const diagnosticRow = z.object({
  id: z.string(),
  kind: z.string(),
  status: z.string(),
  role: z.string().optional(),
  phase: z.string().optional(),
  parent_id: z.string().nullish(),
  submission_id: z.string().nullish(),
  workflow_run_id: z.string().nullish(),
  submission_status: z.string().optional(),
  error_code: z.string().nullish(),
  prompt_tokens: z.number().int().nonnegative().nullish(),
  completion_tokens: z.number().int().nonnegative().nullish(),
  resources: z.object({elapsed_seconds: z.number().nonnegative()}).nullish(),
});

const diagnostics = z.object({
  schema_version: z.literal('request-diagnostics-v1'),
  conversation_id: z.string(),
  records: z.array(diagnosticRow).max(100),
  execution_performed: z.literal(false),
  authority_granted: z.literal(false),
});

export async function readPlannerProgress(conversationId: string, signal: AbortSignal) {
  const response = await fetch('/api/v1/planner/diagnostics', {
    method: 'POST', cache: 'no-store', signal,
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({conversation_id: conversationId}),
  });
  if (!response.ok) throw new Error('Planner diagnostics unavailable');
  const raw = await response.text();
  if (raw.length > 2_000_000) throw new Error('Diagnostics exceed display budget');
  const payload = diagnostics.parse(JSON.parse(raw));
  if (payload.conversation_id !== conversationId) throw new Error('Diagnostics scope mismatch');
  return payload.records;
}

type Row = z.infer<typeof diagnosticRow>;

export function linkedPlannerTiming(rows: Row[], runId: string) {
  const linked = rows.filter(row => row.kind === 'turn' && row.workflow_run_id === runId && row.submission_id);
  if (linked.length !== 1) return null;
  const turn = linked[0];
  const calls = rows.filter(row => row.kind === 'call' && row.role === 'planner' &&
    (row.parent_id === turn.id || row.submission_id === turn.submission_id));
  return {elapsed: turn.resources?.elapsed_seconds, calls};
}

export function submissionStage(rows: Row[], submissionId: string) {
  const matching = rows.filter(row => row.submission_id === submissionId);
  const turn = matching.find(row => row.kind === 'turn');
  if (turn?.workflow_run_id) return 'Run recorded';
  if (turn?.status === 'failed' || turn?.submission_status === 'failed') {
    return turn.error_code === 'model_timeout' ? 'Model request timed out' : 'Planning failed';
  }
  const waiting = matching.find(row => row.kind === 'call' && row.status === 'started');
  if (waiting?.role === 'planner') {
    if (waiting.phase === 'python_method_selection') return 'Choosing how to perform the calculation';
    if (waiting.phase === 'python_code_draft') return 'Drafting custom code for review';
    if (waiting.phase === 'python_code_correction') return 'Correcting the draft before review';
  }
  if (waiting) return waiting.role === 'planner' && waiting.phase?.includes('correction') ?
    'Waiting for a corrected plan' : 'Waiting for a model response';
  return turn ? 'Processing request' : null;
}
