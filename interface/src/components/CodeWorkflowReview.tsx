import { useEffect, useState } from "react";
import { workflowPost } from "../lib/interface-api";
import { VerifiedCodeArtifacts } from "./VerifiedCodeArtifacts";

export type CodeWorkflow = {
  kind: "code_workflow";
  run_id: string | null;
  steps: { step_id: string; purpose: string; run_if: unknown }[];
  assessment?: {
    disposition: string;
    next_step_id: string | null;
    verified_step_ids: string[];
    skipped_steps: Record<string, string>;
  };
  proposal?: { code: string; inputs: unknown; outputs: unknown; limits: unknown; image: string };
  artifact_inputs?: unknown[];
  confirmation_sha256?: string;
};

const states: Record<string, string> = {
  awaiting_approval: "Paused for step approval",
  ready_to_start: "Next step is ready",
  approval_expired: "Next step approval expired",
  manual_review_required: "Execution evidence needs manual review",
  completed: "Workflow complete",
};

export function CodeWorkflowReview({ savedPlan, initial }: { savedPlan: string; initial: CodeWorkflow }) {
  const [state, setState] = useState(initial);
  const [review, setReview] = useState<CodeWorkflow>();
  const [busy, setBusy] = useState<string>();
  const [notice, setNotice] = useState("");
  const [approver, setApprover] = useState("");
  const [reason, setReason] = useState("");
  const path = "/api/v1/code-workflows";
  const step = state.assessment?.next_step_id;
  const status = state.assessment?.disposition;

  useEffect(() => {
    if (status !== "awaiting_approval" || !step || !state.run_id) return;
    let cancelled = false;
    setBusy("review");
    void workflowPost(path, { action: "review", plan_filename: savedPlan, run_id: state.run_id, step_id: step })
      .then(result => { if (!cancelled) setReview(result as CodeWorkflow); })
      .catch(error => { if (!cancelled) setNotice(error instanceof Error ? error.message : "Review unavailable."); })
      .finally(() => { if (!cancelled) setBusy(undefined); });
    return () => { cancelled = true; };
  }, [status, step, state.run_id, savedPlan]);

  async function perform(action: "reserve" | "review" | "authorize" | "execute" | "read") {
    setBusy(action);
    setNotice("");
    const base = { plan_filename: savedPlan };
    const target = { run_id: state.run_id, step_id: step };
    try {
      const response = await workflowPost(path, {
        ...base, action,
        ...(action === "review" || action === "authorize" || action === "execute" ? target : {}),
        ...(action === "authorize" ? { confirmed_review_sha256: review?.confirmation_sha256,
          approver: approver.trim(), reason: reason.trim() } : {}),
      }) as CodeWorkflow;
      if (action === "review") {
        setReview(response);
      } else {
        setReview(undefined);
        setState(action === "authorize" || action === "execute"
          ? await workflowPost(path, { ...base, action: "read" }) as CodeWorkflow
          : response);
        if (action === "authorize") setNotice("Step approved. Choose Continue workflow to run it.");
      }
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Workflow request failed.");
      if (action === "execute") {
        try {
          setState(await workflowPost(path, { ...base, action: "read" }) as CodeWorkflow);
        } catch {
          setState(current => current.assessment ? {
            ...current, assessment: { ...current.assessment, disposition: "manual_review_required" },
          } : current);
        }
      }
    } finally {
      setBusy(undefined);
    }
  }

  return <section className="verified-code-artifacts" aria-label="Review workflow">
    <ol>
      {state.steps.map(item => <li key={item.step_id}>
        <strong>{item.step_id}</strong> · {item.purpose}
        {state.assessment?.verified_step_ids.includes(item.step_id) && <small> · Verified</small>}
        {state.assessment?.skipped_steps[item.step_id] && <small> · Condition skipped</small>}
      </li>)}
    </ol>
    {!state.run_id && <button type="button" disabled={Boolean(busy)}
      onClick={() => void perform("reserve")}>Prepare workflow run</button>}
    {state.run_id && <>
      <p role="status">{busy === "execute" ? "Running the approved step…" : states[status ?? ""] ?? "Review the saved workflow"}{step ? ` · ${step}` : ""}</p>
      {status === "awaiting_approval" && !review && <button type="button"
        disabled={Boolean(busy)} onClick={() => void perform("review")}>{busy === "review" ? "Loading review…" : "Review next step"}</button>}
      {review?.proposal && <>
        <pre><code>{review.proposal.code}</code></pre>
        <details open>
          <summary>Input evidence and output contract</summary>
          <pre><code>{JSON.stringify({
            inputs: review.proposal.inputs, artifacts: review.artifact_inputs,
            outputs: review.proposal.outputs, image: review.proposal.image,
            limits: review.proposal.limits, review_sha256: review.confirmation_sha256,
          }, null, 2)}</code></pre>
        </details>
        <label>Approver <input value={approver} disabled={Boolean(busy)}
          onChange={event => setApprover(event.target.value)}/></label>
        <label>Reason <input value={reason} disabled={Boolean(busy)}
          onChange={event => setReason(event.target.value)}/></label>
        <button type="button" disabled={Boolean(busy) || !approver.trim() || !reason.trim()}
          onClick={() => void perform("authorize")}>Authorize step</button>
      </>}
      {status === "ready_to_start" && <button type="button" disabled={Boolean(busy)}
        onClick={() => void perform("execute")}>Continue workflow</button>}
      {status === "manual_review_required" && <button type="button" disabled={Boolean(busy)}
        onClick={() => void perform("read")}>Refresh saved evidence</button>}
      <VerifiedCodeArtifacts key={state.run_id} runId={state.run_id} waiting={busy === "execute"}/>
    </>}
    {notice && <p role="status">{notice}</p>}
  </section>;
}
