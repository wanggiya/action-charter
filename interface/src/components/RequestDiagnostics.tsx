import {useEffect,useState} from 'react';
import {z} from 'zod';
import {recordedDuration,runs,runSchema,type WorkflowRun} from '../lib/workflow-tools';
import {downloadBlob} from '../lib/report-document';
import {ReportedModelUsage,reportedModelUsageSchema} from './ReportedModelUsage';
const resources=z.object({elapsed_seconds:z.number(),process_cpu_seconds:z.number(),api_rss_sampled_peak_bytes:z.number().nullable(),system_available_min_bytes:z.number().nullable()}).passthrough();
const row=z.object({id:z.string(),kind:z.string(),status:z.string(),started_at:z.string(),error_code:z.string().nullable(),role:z.string().optional(),phase:z.string().optional(),model:z.string().optional(),timeout_seconds:z.number().optional(),output_token_limit:z.number().optional(),reasoning_effort:z.string().nullable().optional(),prompt_bytes:z.number().optional(),schema_bytes:z.number().optional(),prompt_tokens:z.number().nullable().optional(),completion_tokens:z.number().nullable().optional(),submission_id:z.string().nullish(),plan_sha256:z.string().regex(/^[a-f0-9]{64}$/).optional(),submission_status:z.string().optional(),workflow_run_id:z.string().nullable().optional(),workflow_status:z.string().optional(),outcome_review:z.object({status:z.string().optional(),error_code:z.string().optional(),timeout_seconds:z.number().nullable().optional()}).optional(),storage_available:z.boolean().optional(),resources:resources.optional(),provider_profile_id:z.string().optional(),highest_data_class:z.string().optional(),data_allowed:z.string().optional(),egress_decision:z.enum(['allowed','blocked']).optional(),network_dispatch:z.enum(['not_attempted','attempted','unknown']).optional()}).passthrough();
const schema=z.object({schema_version:z.literal('request-diagnostics-v1'),conversation_id:z.string(),records:z.array(row).max(100),reported_model_usage:reportedModelUsageSchema.optional(),limitations:z.array(z.string()),execution_performed:z.literal(false),authority_granted:z.literal(false)}).passthrough();
const recovery=(code:string|null)=>code==='model_data_class_blocked'?'The request exceeds this provider’s effective data allowance. No model request was sent. Unclassified or changed context counts as raw; use a permitted provider rather than authorization text.':code==='model_timeout'?'The response did not finish before its configured timeout. This alone does not establish context overflow or RAM exhaustion. Check phase, request size and resource observations before retrying.':code==='model_unavailable'?'The configured model endpoint could not be reached. Check that its service is running.':code==='planner_invalid_schema'||code==='model_invalid_response'?'The response did not satisfy the required structure. No malformed plan becomes executable.':code==='planner_policy_rejected'?'The proposed operations failed deterministic validation. Review the current proposal and original error; extra authorization cannot repair an invalid plan.':code==='process_interrupted'?'The recording process stopped before completion. Inspect the submission and history before a deliberate retry. No retry is performed here.':code?'Inspect the original error, current workflow and submission receipt before retrying. No RAM or context-overflow diagnosis is inferred.':null;
const mb=(value:number|null|undefined)=>value==null?'Unknown':`${(value/1048576).toFixed(1)} MiB`;
function LinkedRunTiming({runId,conversationId}:{runId:string;conversationId:string}){
 const [run,setRun]=useState<WorkflowRun|null>(null);
 const [notice,setNotice]=useState('');
 async function refresh(){
  setNotice('Reading workflow record…');
  try{
   const result=runSchema.parse(await runs({action:'read',run_id:runId}));
   if(result.run_id!==runId||result.conversation_id!==conversationId)throw new Error('Run scope mismatch');
   setRun(result);
   setNotice('');
  }catch{
   setRun(null);
   setNotice('Linked workflow record is unavailable for this chat.');
  }
 }
 const review=run?.critic_review;
 return <section className="diagnostic-run-timing" aria-label="Linked workflow timing">
  <button type="button" onClick={()=>void refresh()} disabled={notice==='Reading workflow record…'}>{run?'Refresh workflow timing':'Show workflow timing'}</button>
  {notice&&<p role="status">{notice}</p>}
  {run&&<ol>
   <li>Workflow · {run.status.replaceAll('_',' ')} · {recordedDuration(run.started_at,run.finished_at)??'Duration unavailable'}</li>
   {run.steps.map(step=><li key={step.step_id}>{step.skill_id.replaceAll('_',' ')} · {step.status.replaceAll('_',' ')} · {recordedDuration(step.started_at,step.finished_at)??'Duration unavailable'}{step.validation_outcome!=null?' · Validation recorded':''}</li>)}
   {review&&review.status!=='not_requested'&&<li>Outcome review · {review.error_code==='model_timeout'?'Timed out':review.status.replaceAll('_',' ')} · {recordedDuration(review.started_at,review.finished_at)??'Duration unavailable'}</li>}
  </ol>}
 </section>;
}
export function RequestDiagnostics({conversationId,version,reveal=0}:{conversationId:string;version:string;reveal?:number}){
 const [open,setOpen]=useState(false),[data,setData]=useState<z.infer<typeof schema>|null>(null),[error,setError]=useState(''),[refresh,setRefresh]=useState(0);
 useEffect(()=>{setData(null);setError('');setOpen(false);},[conversationId]);
 useEffect(()=>{if(reveal>0)setOpen(true);},[reveal]);
 useEffect(()=>{
  if(!open)return;let alive=true;setError('');
  void(async()=>{try{
   const response=await fetch('/api/v1/planner/diagnostics',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conversation_id:conversationId}),cache:'no-store'});
   const raw=await response.text();if(raw.length>2000000)throw new Error('Diagnostics exceed display budget');
   if(!response.ok)throw new Error('Request diagnostics unavailable; restart the updated API if necessary.');
   const value=schema.parse(JSON.parse(raw));if(value.conversation_id!==conversationId)throw new Error('Diagnostics scope mismatch');
   if(alive)setData(value);
  }catch(e){if(alive){setData(null);setError(e instanceof Error?e.message:'Diagnostics unavailable');}}})();
  return()=>{alive=false;};
 },[conversationId,open,version,refresh]);
 const linkedSubmissions = new Set(data?.records.filter(record =>
  record.kind === 'turn' && record.submission_id && record.workflow_run_id
 ).map(record => record.workflow_run_id));
 return <details className="request-diagnostics" id={`request-diagnostics-${conversationId}`} open={open} onToggle={e=>setOpen(e.currentTarget.open)}>
  <summary>Request diagnostics</summary>
  {open&&<>{data&&(data.reported_model_usage?<ReportedModelUsage usage={data.reported_model_usage}/>:<p>Reported model-token summary is unavailable from this API version. Restart the launcher to use the updated API; individual records remain below.</p>)}
   <div className="request-diagnostics-actions"><button type="button" aria-label="Refresh diagnostics" onClick={()=>setRefresh(v=>v+1)}>Refresh</button><button type="button" aria-label="Export diagnostics JSON" disabled={!data} onClick={()=>data&&downloadBlob(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),'request-diagnostics.json')}>Export JSON</button></div>
   <p>Recent submissions and model calls in this chat. Opening this panel never retries or executes work.</p>
   {error&&<p role="alert">{error}</p>}{!data&&!error&&<p role="status">Loading diagnostics…</p>}
   {data&&<>{data.records.length===0&&<p>No diagnostics were recorded for this chat. Earlier failures cannot be reconstructed.</p>}
    {data.records.map(record=>{
     const submission = record.kind === 'turn' && Boolean(record.submission_id);
     const title = record.kind === 'call'
      ? [record.role,record.phase].filter(Boolean).join(' · ').replaceAll('_',' ')
      : submission || !record.workflow_run_id ? 'Planner submission' : 'Workflow execution';
     const status = (submission ? record.submission_status : record.workflow_status) ?? record.status;
     const matchingPlans = !submission && record.kind === 'turn' && record.workflow_run_id && record.plan_sha256
      ? data.records.filter(candidate => candidate.kind === 'turn' && candidate.submission_id
          && candidate.plan_sha256 === record.plan_sha256 && candidate.started_at <= record.started_at)
      : [];
     return <details className="diagnostic-record" id={`diagnostic-${record.id}`} key={record.id}><summary><span className="diagnostic-record-heading"><span>{title}</span><span className="diagnostic-record-status" data-status={status}>{status.replaceAll('_',' ')}</span></span></summary>
     {record.storage_available===false&&<p role="status">Telemetry storage was incomplete; some usage records may be missing.</p>}{record.error_code&&<p>{recovery(record.error_code)}</p>}{record.role==='critic'&&record.phase==='outcome_review'&&record.error_code==='model_timeout'&&<p>Critic review timed out after {record.timeout_seconds} seconds. Check the linked workflow status; this review does not retry execution.</p>}
     {record.role==='executor'&&record.phase==='workflow'&&<p>Legacy phase label: older records can include post-run review under executor/workflow. Check the recorded workflow outcome.</p>}
     <dl><dt>Started</dt><dd>{record.started_at}</dd><dt>Elapsed</dt><dd>{record.resources?`${record.resources.elapsed_seconds.toFixed(2)} s`:'Not finished'}</dd>
      {record.model&&<><dt>Model</dt><dd>{record.model}</dd><dt>Reasoning</dt><dd>{record.reasoning_effort??'Provider default (not set)'}</dd><dt>Timeout / output limit</dt><dd>{record.timeout_seconds} s / {record.output_token_limit} tokens</dd><dt>Prompt / schema</dt><dd>{record.prompt_bytes?.toLocaleString()} / {record.schema_bytes?.toLocaleString()} bytes</dd><dt>Reported input / output tokens</dt><dd>{record.prompt_tokens??'Unknown'} / {record.completion_tokens??'Unknown'}</dd></>}
      {record.provider_profile_id&&<><dt>Provider</dt><dd>{record.provider_profile_id}</dd></>}
      {record.highest_data_class&&<><dt>Required data class</dt><dd>{record.highest_data_class}</dd><dt>Effective allowance</dt><dd>{record.data_allowed??'Unknown'}</dd><dt>Egress decision</dt><dd>{record.egress_decision??'Unknown'}</dd><dt>Model request dispatch</dt><dd>{record.network_dispatch==='attempted'?'Attempted':record.network_dispatch==='not_attempted'?'Not attempted':'Unknown'}</dd></>}
      <dt>API sampled peak RSS</dt><dd>{mb(record.resources?.api_rss_sampled_peak_bytes)}</dd><dt>Minimum system available RAM</dt><dd>{mb(record.resources?.system_available_min_bytes)}</dd><dt>Process CPU</dt><dd>{record.resources?`${record.resources.process_cpu_seconds.toFixed(2)} s`:'Unknown'}</dd>
      {record.kind==='turn'&&<>{record.workflow_status&&<><dt>Workflow status</dt><dd>{record.workflow_status}</dd></>}{record.outcome_review&&<><dt>Critic review</dt><dd>{record.outcome_review.status==='unavailable'&&record.outcome_review.error_code==='model_timeout'?'Unavailable — model timed out':record.outcome_review.status??'Unknown'}</dd></>}<dt>Dispatch</dt><dd>{record.workflow_run_id?`Recorded run ${record.workflow_run_id}`:record.submission_status??'No dispatch recorded here; check the submission receipt'}</dd></>}
     </dl>{matchingPlans.length>0&&<p>Planner submissions with the same plan · {matchingPlans.map(item=><button type="button" key={item.id} onClick={()=>{
      const target=document.getElementById(`diagnostic-${item.id}`);
      if(target instanceof HTMLDetailsElement){target.open=true;target.querySelector('summary')?.focus();}
     }}>{new Date(item.started_at).toLocaleString()}</button>)}</p>}{record.kind==='turn'&&record.workflow_run_id&&(submission||!linkedSubmissions.has(record.workflow_run_id))&&<LinkedRunTiming key={record.workflow_run_id} runId={record.workflow_run_id} conversationId={conversationId}/>}</details>;})}
    <details><summary>Measurement limits and privacy</summary><ul>{data.limitations.map(text=><li key={text}>{text}</li>)}</ul><p>These usage records exclude prompts, data rows, raw model responses and credentials. Export contains technical identifiers and model names.</p></details>
   </>}
  </>}
 </details>;
}
