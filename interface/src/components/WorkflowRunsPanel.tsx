import { OperationResult } from './OperationResult';
import { CriticOutcome } from "./CriticOutcome";
import { useEffect, useRef, useState } from "react";
import { X, Square, RefreshCw } from "lucide-react";
import { z } from "zod";
import { plannerResultSchema, type InterfacePlannerResult } from "../lib/interface-api";
import { runs, runSchema, runActive, watchWorkflowRun, recordedDuration, type WorkflowRun } from "../lib/workflow-tools";

export function WorkflowRunsPanel({open,onClose,current,onCurrent,onRecovery,onInspectStep,canInspect,polling=true}:{open:boolean;onClose:()=>void;current:WorkflowRun|null;onCurrent:(run:WorkflowRun)=>void;onRecovery:(plan:InterfacePlannerResult)=>Promise<void>;polling?:boolean;canInspect:(run:WorkflowRun)=>boolean;onInspectStep:(run:WorkflowRun,step:string)=>void}){
  const [records,setRecords]=useState<WorkflowRun[]>([]),[selected,setSelected]=useState<WorkflowRun|null>(null),[notice,setNotice]=useState("");
  const [busy,setBusy]=useState(false);
  const selectionRequest=useRef(0);
  useEffect(()=>()=>{selectionRequest.current++;},[open]);
  const refresh=async()=>{const items=z.object({records:z.array(runSchema).max(200)}).parse(await runs({action:"list"})).records;setRecords(items);const active=items.find(runActive);if(active)onCurrent(runSchema.parse(await runs({action:"read",run_id:active.run_id})));};
  useEffect(()=>{void refresh().catch(()=>setNotice("Durable runs unavailable. Restart the updated API."));},[open]); // Opening history never starts work.
  const observedId = open && polling && runActive(current) ? current?.run_id : undefined;
  useEffect(()=>{
    if (!observedId) return;
    return watchWorkflowRun(observedId, next => {
      onCurrent(next);
      setSelected(previous=>previous?.run_id===next.run_id?next:previous);
      return runActive(next);
    }, () => setNotice('Run status unavailable. Reopen history to reconnect; execution is not retried.'));
  }, [observedId, onCurrent]);
  const visible=selected?.run_id===current?.run_id?current:selected??current;
  const executionDuration=recordedDuration(visible?.started_at,visible?.finished_at);
  const cancel=async()=>{if(!visible)return;setBusy(true);try{const next=runSchema.parse(await runs({action:"cancel",run_id:visible.run_id}));setSelected(next);onCurrent(next);setNotice("Cancellation requested. The active operation and its verification finish before later steps stop.");}catch(e){setNotice(e instanceof Error?e.message:"Cancellation failed");}finally{setBusy(false);}};
  const recover=async()=>{if(!visible)return;setBusy(true);try{const result=plannerResultSchema.parse(await runs({action:"recover",run_id:visible.run_id}));await onRecovery(result);setNotice("New recovery workflow prepared with fresh targets. Review it, authorize writes and click Execute. Completed writes were not reused or repeated.");}catch(e){setNotice(e instanceof Error?e.message:"Recovery blocked");}finally{setBusy(false);}};
  if(!open)return null;
  return <aside className="record-workspace workspace-right-panel workflow-runs-panel" aria-labelledby="workflow-runs-title"><header className="template-workspace-head"><h2 id="workflow-runs-title">Workflow runs</h2><button aria-label="Close workflow runs" onClick={onClose}><X size={18}/></button></header><button className="context-intent-toggle" onClick={()=>void refresh().catch(()=>setNotice("Run history unavailable"))}><RefreshCw size={14}/> Refresh</button>
    <label>Workflow run<select aria-label="Workflow run" value={visible?.run_id??""} onChange={e=>{const id=e.target.value;const request=++selectionRequest.current;if(!id){setSelected(null);return;}void runs({action:"read",run_id:id}).then(value=>{if(request===selectionRequest.current)setSelected(runSchema.parse(value));}).catch(()=>{if(request===selectionRequest.current)setNotice("Run details unavailable");});}}><option value="">Current run</option>{records.map(r=><option key={r.run_id} value={r.run_id}>{new Date(r.started_at).toLocaleString()} · {r.status} · {r.plan_sha256.slice(0,8)}</option>)}</select></label>
    {!visible&&<p>No durable workflow runs yet. Use Execute on a reviewed workflow.</p>}{visible&&<><h3>{visible.status.replaceAll("_"," ")}</h3><small>Plan {visible.plan_sha256.slice(0,12)} · {new Date(visible.started_at).toLocaleString()}{executionDuration && ` · Run window ${executionDuration}`}</small>{runActive(visible)&&<button className="context-intent-toggle authorize-button" disabled={busy||visible.cancel_requested} onClick={()=>void cancel()}><Square size={14}/>{visible.cancel_requested?"Cancellation requested":"Cancel after current operation"}</button>}{visible.finding&&<p role="status">{visible.finding}</p>}
      {visible.partial_outputs.length>0&&<details><summary>Files present after stop · inspect before retry</summary>{visible.partial_outputs.map(output=><p key={output.path}><code>{output.path}</code> · {output.bytes} bytes · {output.sha256?.slice(0,12)??"hash omitted: size bound"}</p>)}<small>Presence does not prove this attempt created or validated the file. Database targets require separate inspection.</small></details>}<ol className="run-step-list">{visible.steps.map(step=>{const duration=recordedDuration(step.started_at,step.finished_at);return <li key={step.step_id}><details><summary>{step.step_id} · {step.skill_id.replaceAll("_"," ")} · {step.status}{duration && ` · ${duration}`}</summary><OperationResult stepId={step.step_id} run={visible}/><button type="button" className="context-intent-toggle" disabled={!canInspect(visible)} onClick={()=>onInspectStep(visible,step.step_id)}>View in information panel</button>{!canInspect(visible)&&<p>This run does not match the current chat and graph, or draft edits are pending. Its recorded results are shown here only.</p>}</details></li>;})}</ol>
      {!["completed","queued","running","cancelling"].includes(visible.status)&&<><p>{visible.recovery_guidance}</p><button className="context-intent-toggle" disabled={busy||runActive(current)} onClick={()=>void recover()}>Prepare recovery with fresh targets</button></>}</>}
    {visible&&<><CriticOutcome run={visible}/>{visible.critic_review?.status&&visible.critic_review.status!=="not_requested"&&<button type="button" className="context-intent-toggle" disabled={!canInspect(visible)} onClick={()=>onInspectStep(visible,"planned_critic")}>View Critic review in graph</button>}</>}
    {visible?.successful_recipe?.status==='saved'&&<p role="status">Successful workflow saved automatically in Reusable recipes. Historical success grants no new authority.</p>}
    {visible?.successful_recipe?.status==='unavailable'&&<section className="detail-section"><p>{visible.successful_recipe.finding}</p><button className="context-intent-toggle" disabled={busy} onClick={()=>{setBusy(true);void runs({action:'retain',run_id:visible.run_id}).then(value=>{const updated=runSchema.parse(value);setSelected(updated);if(updated.run_id===current?.run_id)onCurrent(updated);}).catch(()=>setNotice('Indexing remains unavailable; no operation was retried.')).finally(()=>setBusy(false));}}>Retry indexing only</button></section>}

    {notice&&<p role="status">{notice}</p>}
  </aside>;
}
