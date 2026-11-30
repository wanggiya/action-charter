import {useEffect,useState,useRef} from 'react';
import {historyEntrySchema,historyRecordSchema,chatHistory,historyConversation,type HistoryRecord} from '../lib/chat-history';
import {z} from 'zod';
import type {PlannerConversation} from '../lib/planner-conversation';
export function ChatWorkflowHistory({id,revision,disabled,onOpen,onContinued,onCurrent}:{id:string;revision:number;disabled:boolean;onOpen:(v:HistoryRecord)=>void;onContinued:(v:PlannerConversation)=>void;onCurrent:()=>void}){
 const activeId=useRef(id);activeId.current=id;const blocked=useRef(disabled);blocked.current=disabled;
 const [open,setOpen]=useState(false),[entries,setEntries]=useState<z.infer<typeof historyEntrySchema>[]>([]),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 useEffect(()=>{setEntries([]);setOpen(false);setError('');setBusy(false);},[id]);
 const load=async()=>{setBusy(true);setError('');try{const v=await chatHistory(id);if(activeId.current===id)setEntries(z.array(historyEntrySchema).parse(v.entries));}catch(e){if(activeId.current===id)setError(e instanceof Error?e.message:'History unavailable');}finally{if(activeId.current===id)setBusy(false);}};
 useEffect(()=>{const show=()=>{if(disabled)return;setOpen(true);void load();};window.addEventListener('actioncharter:open-chat-history',show);return()=>window.removeEventListener('actioncharter:open-chat-history',show);},[id,disabled]);
 const act=async(entry:string,action:'read'|'continue')=>{setBusy(true);setError('');try{const v=await chatHistory(id,action,entry,revision);if(activeId.current!==id||blocked.current)return;if(action==='read')onOpen(historyRecordSchema.parse(v));else onContinued(historyConversation(v.conversation));}catch(e){if(activeId.current===id)setError(e instanceof Error?e.message:'Historical version unavailable');}finally{if(activeId.current===id)setBusy(false);}};
 const topics = new Map<string, typeof entries>();
 for (const entry of entries) {
  const key = entry.plan_sha256 ?? entry.id;
  const group = topics.get(key);
  if (group) group.push(entry);
  else topics.set(key, [entry]);
 }
 return <section className="chat-workflow-history" aria-label="Chat workflow history"><button type="button" aria-expanded={open} disabled={disabled||busy} onClick={()=>{setOpen(v=>!v);if(!open)void load();}}>Workflow history</button>{open&&<div><div className="verified-preview-controls"><button disabled={busy||disabled} onClick={()=>void load()}>Refresh history</button><button disabled={busy||disabled} onClick={onCurrent}>Return to current workflow</button></div><small>Recorded workflows, analyses, views and linked runs for this chat. Opening history does not change the current draft.</small>{error&&<p role="alert">{error}</p>}<div className="chat-history-items">{[...topics].map(([key,group])=><section className="chat-history-topic" key={key}><h4>{group.find(entry=>entry.kind==='workflow'||entry.kind==='plan')?.summary??group.find(entry=>entry.kind!=='run')?.summary??'Workflow ' + key.slice(0,12)}</h4>{group.map(e=><article key={e.id}><strong>{e.summary}</strong><small>{e.kind} · {e.revision===null?'Execution attempt':`revision ${e.revision}`}{e.recorded_at?' · '+new Date(e.recorded_at).toLocaleString():''}</small><div><button disabled={busy||disabled} onClick={()=>void act(e.id,'read')}>Open recorded {e.kind}</button>{e.kind!=='run'&&<button disabled={busy||disabled} onClick={()=>void act(e.id,'continue')}>Continue from this version</button>}</div></article>)}</section>)}{!entries.length&&!busy&&<p>No recoverable workflow versions yet. Earlier overwritten versions cannot be reconstructed.</p>}</div></div>}</section>;
}
