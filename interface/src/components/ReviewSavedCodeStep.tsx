import { useEffect, useState } from "react";
import { workflowPost } from "../lib/interface-api";
import { CodeWorkflowReview, type CodeWorkflow } from "./CodeWorkflowReview";
import { VerifiedCodeArtifacts } from "./VerifiedCodeArtifacts";

type Review = {
  plan_sha256: string;
  review_sha256: string;
  proposal: { code: string; image: string; inputs: unknown; outputs: unknown; limits: unknown };
  approval_id?: string;
  run_id?: string;
};

type ResumeStatus = "ready_to_start" | "skip_verified" | "manual_review_required" | "approval_expired" | "completed_approval_expired" | "blocked";
const resumeLabel: Record<ResumeStatus, string> = {
  ready_to_start: "Inputs and approval checked. This run is ready to start.",
  skip_verified: "This step already has a verified result. It will not run again.",
  manual_review_required: "Execution may have started. Inspect the recorded evidence before deciding how to recover.",
  approval_expired: "Approval expired before execution. Review the same inputs and code to authorize this run again.",
  completed_approval_expired: "This step already has a verified result. Its approval is expired.",
  blocked: "This run could not be verified for continuation. Inspect its evidence and current approval.",
};

function reservedRunRequest(savedPlan: string, review: Review) {
  return {
    plan_filename: savedPlan, step_id: "step_1",
    confirmed_plan_sha256: review.plan_sha256, confirmed_review_sha256: review.review_sha256,
    run_id: review.run_id, approval_id: review.approval_id,
  };
}

export function ReviewSavedCodeStep({ savedPlan, autoLoad = false }: { savedPlan: string; autoLoad?: boolean }) {
  const [review, setReview] = useState<Review>();
  const [workflow, setWorkflow] = useState<CodeWorkflow>();
  const [approver, setApprover] = useState("");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [dispatched, setDispatched] = useState(false);
  const [resume, setResume] = useState<ResumeStatus>();

  useEffect(() => {
    if (!autoLoad) return;
    let cancelled = false;
    setBusy(true);
    void workflowPost("/api/v1/code-steps/review", { plan_filename: savedPlan, step_id: "step_1" })
      .then(result => {
        if (cancelled) return;
        if ((result as CodeWorkflow).kind === "code_workflow") setWorkflow(result as CodeWorkflow);
        else setReview(result as Review);
      })
      .catch(error => { if (!cancelled) setNotice(error instanceof Error ? error.message : "Review could not be loaded."); })
      .finally(() => { if (!cancelled) setBusy(false); });
    return () => { cancelled = true; };
  }, [savedPlan, autoLoad]);

  useEffect(() => {
    if (!review?.run_id || !review.approval_id) return;
    let cancelled = false;
    setResume(undefined);
    void workflowPost("/api/v1/code-steps/resume-check", reservedRunRequest(savedPlan, review))
      .then(result => {
        const status = (result as { disposition?: string }).disposition;
        if (cancelled) return;
        setResume(status === "ready_to_start" || status === "skip_verified" || status === "manual_review_required"
          || status === "approval_expired" || status === "completed_approval_expired"
          ? status : "blocked");
      })
      .catch(() => { if (!cancelled) setResume("blocked"); });
    return () => { cancelled = true; };
  }, [savedPlan, review]);

  async function perform(action: "review" | "authorize" | "execute" | "renew") {
    setBusy(true);
    setNotice("");
    const body = { plan_filename: savedPlan, step_id: "step_1" };
    const digests = { confirmed_plan_sha256: review?.plan_sha256, confirmed_review_sha256: review?.review_sha256 };
    try {
      if (action === "execute") {
        if (!review?.run_id || !review.approval_id) return;
        setDispatched(true);
        await workflowPost("/api/v1/code-steps/execute", reservedRunRequest(savedPlan, review));
        setResume("skip_verified");
        setNotice("Verified output published.");
      } else if (action === "renew" && review?.run_id && review.approval_id) {
        const result = await workflowPost("/api/v1/code-steps/renew", {
          ...reservedRunRequest(savedPlan, review), approver: approver.trim(), reason: reason.trim(),
        });
        setReview(result as Review);
        setDispatched(false);
        setNotice("Approval renewed. The step has not executed.");
      } else {
        const result = await workflowPost("/api/v1/code-steps/review", action === "authorize"
          ? { ...body, ...digests, approver: approver.trim(), reason: reason.trim() }
          : body);
        if ((result as CodeWorkflow).kind === "code_workflow") setWorkflow(result as CodeWorkflow);
        else setReview(result as Review);
        if (action === "authorize") setNotice("Approval recorded. Choose Execute Python step to start.");
      }
    } catch (error) {
      if (action === "execute") {
        setResume("blocked");
        if (review) setReview({ ...review });
      }
      setNotice(error instanceof Error ? error.message : "Code step request failed.");
    } finally {
      setBusy(false);
    }
  }

  return <details className="execution-attempt verified-code-artifacts" open>
    <summary>Review proposed operation</summary>
    {workflow && <CodeWorkflowReview savedPlan={savedPlan} initial={workflow}/>}
    {!review && !workflow && <button type="button" disabled={busy}
      onClick={() => void perform("review")}>{busy ? "Loading review…" : "Load review"}</button>}
    {review && <>
      <pre><code>{review.proposal.code}</code></pre>
      <details>
        <summary>Inputs, outputs and limits</summary>
        <pre><code>{JSON.stringify({
          image: review.proposal.image,
          inputs: review.proposal.inputs,
          outputs: review.proposal.outputs,
          limits: review.proposal.limits,
          plan_sha256: review.plan_sha256,
          review_sha256: review.review_sha256,
        }, null, 2)}</code></pre>
      </details>
      {(!review.run_id || resume === "approval_expired") && <>
        <label>Approver <input value={approver} disabled={busy} onChange={event => setApprover(event.target.value)}/></label>
        <label>Reason <input value={reason} disabled={busy} onChange={event => setReason(event.target.value)}/></label>
        <button type="button" disabled={busy || !approver.trim() || !reason.trim()}
          onClick={() => void perform(resume === "approval_expired" ? "renew" : "authorize")}>
          {resume === "approval_expired" ? "Renew approval" : "Authorize this Python step"}
        </button>
      </>}
      {review.run_id && <>
        <p role="status">{resume ? resumeLabel[resume] : "Checking the saved run…"}</p>
        {resume === "ready_to_start" && <button type="button" disabled={busy || dispatched}
          onClick={() => void perform("execute")}>Execute Python step</button>}
        <VerifiedCodeArtifacts runId={review.run_id} waiting={busy && dispatched}/>
      </>}
    </>}
    {notice && <p role="status">{notice}</p>}
  </details>;
}
