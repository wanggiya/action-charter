import { useEffect, useState } from "react";

type Artifact = {
  step_id: string;
  name: string;
  row_count: number;
  size_bytes: number;
  verifier: string;
  sha256: string;
  image_id: string;
  code_sha256: string;
  approval_id: string;
  plan_sha256: string;
  review_sha256: string;
  manifest_sha256: string;
};

type CodeStage = {
  step_id: string;
  status: string;
  events: { stage: string; recorded_at: string }[];
};

const stageLabels: Record<string, string> = {
  prepared: "Reviewed inputs prepared",
  starting_worker: "Starting Docker worker",
  verifying_output: "Worker removed · verifying output",
  published: "Verified output published",
  incomplete: "Latest recorded stage · no terminal receipt yet",
  launch_rejected: "Launch rejected",
  worker_failed: "Worker failed or timed out",
  invalid_output: "Output rejected by verification",
  cleanup_unconfirmed: "Worker cleanup could not be confirmed",
  publication_failed: "Publication failed",
};

export function VerifiedCodeArtifacts({ runId, waiting = false }: { runId: string; waiting?: boolean }) {
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [stages, setStages] = useState<CodeStage[]>([]);
  const [error, setError] = useState(false);
  const path = `/api/v1/run-workspaces/${encodeURIComponent(runId)}/artifacts`;

  useEffect(() => {
    if (!/^[a-f0-9]{32}$/.test(runId)) return;
    const request = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function refresh() {
      try {
        const response = await fetch(path, { signal: request.signal });
        if (!response.ok) throw new Error("Evidence unavailable");
        const body: { artifacts: Artifact[]; stages: CodeStage[] } = await response.json();
        if (request.signal.aborted) return;
        setArtifacts(body.artifacts);
        setStages(body.stages);
        setError(false);
        if (waiting || body.stages.some(step => step.status === "incomplete")) timer = setTimeout(refresh, 1500);
      } catch {
        if (!request.signal.aborted) setError(true);
      }
    }
    void refresh();
    return () => { clearTimeout(timer); request.abort(); };
  }, [path, runId, waiting]);

  if (error) return <p role="status">Verified artifact evidence is unavailable.</p>;
  if (!artifacts.length && !stages.length) return null;
  return <section className="execution-attempt verified-code-artifacts" aria-label="Verified code artifacts">
    <h3>Reviewed Python execution</h3>
    {stages.map(step => <div key={step.step_id}>
      <p role="status"><strong>{step.step_id}</strong> · {stageLabels[step.status] ?? step.status}</p>
      <ol>{step.events.map(event => <li key={event.stage}>
        {stageLabels[event.stage] ?? event.stage} · <time dateTime={event.recorded_at}>
          {new Date(event.recorded_at).toLocaleTimeString()}
        </time>
      </li>)}</ol>
    </div>)}
    {artifacts.map(artifact => <details key={`${artifact.step_id}/${artifact.name}`}>
      <summary>{artifact.name} · {artifact.row_count.toLocaleString()} rows</summary>
      <p>Reviewed Python step {artifact.step_id} · CSV structure verified · {artifact.size_bytes.toLocaleString()} bytes</p>
      <p><code>{runId}</code></p>
      <dl>
        <dt>Approval</dt><dd><code>{artifact.approval_id}</code></dd>
        <dt>Workflow SHA-256</dt><dd><code>{artifact.plan_sha256}</code></dd>
        <dt>Reviewed proposal SHA-256</dt><dd><code>{artifact.review_sha256}</code></dd>
        <dt>Input manifest SHA-256</dt><dd><code>{artifact.manifest_sha256}</code></dd>
        <dt>Artifact SHA-256</dt><dd><code>{artifact.sha256}</code></dd>
        <dt>Worker image</dt><dd><code>{artifact.image_id}</code></dd>
        <dt>Code SHA-256</dt><dd><code>{artifact.code_sha256}</code></dd>
      </dl>
      <a href={`${path}/${encodeURIComponent(artifact.step_id)}/${encodeURIComponent(artifact.name)}`} download={artifact.name}>Download CSV</a>
    </details>)}
  </section>;
}

type VerifiedRun = { run_id: string; recorded_at: string; artifact_count: number; status: string };

export function VerifiedCodeRunInventory({ selectedRecordId }: { selectedRecordId?: string }) {
  const [runs, setRuns] = useState<VerifiedRun[]>([]);
  const [selected, setSelected] = useState("");
  const [error, setError] = useState(false);

  useEffect(() => {
    const request = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    function refresh() {
      fetch("/api/v1/run-workspaces/verified", { signal: request.signal })
      .then(response => {
        if (!response.ok) throw new Error("Inventory unavailable");
        return response.json();
      })
      .then(body => { if (!request.signal.aborted) { setRuns(body.runs); setError(false); } })
      .catch(() => { if (!request.signal.aborted) setError(true); })
      .finally(() => { if (!request.signal.aborted) timer = setTimeout(refresh, 4000); });
    }
    refresh();
    return () => { clearTimeout(timer); request.abort(); };
  }, []);

  const otherRuns = runs.filter(run => run.run_id !== selectedRecordId);
  if (error) return <p role="status">Verified run inventory is unavailable.</p>;
  if (!otherRuns.length) return null;
  return <details className="execution-attempt">
    <summary>Reviewed code runs</summary>
    <label>
      Run workspace
      <select aria-label="Run workspace" value={selected} onChange={event => setSelected(event.target.value)}>
        <option value="">Choose a run</option>
        {otherRuns.map(run => <option key={run.run_id} value={run.run_id}>
          {new Date(run.recorded_at).toLocaleString()} · {run.run_id.slice(0, 8)} · {run.artifact_count ? `${run.artifact_count} CSV` : stageLabels[run.status] ?? run.status}
        </option>)}
      </select>
    </label>
    {otherRuns.some(run => run.run_id === selected) && <VerifiedCodeArtifacts key={selected} runId={selected}/>}
  </details>;
}
