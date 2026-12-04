import {useEffect,useState,useRef} from 'react';
import {historyEntrySchema,historyRecordSchema,chatHistory,historyConversation,type HistoryRecord} from '../lib/chat-history';
import {z} from 'zod';
import type {PlannerConversation} from '../lib/planner-conversation';
export function ChatWorkflowHistory({id,revision,disabled,currentTitle,currentDigest,viewedEntry,onOpen,onContinued,onCurrent}:{id:string;revision:number;disabled:boolean;currentTitle?:string;currentDigest?:string;viewedEntry?:string;onOpen:(v:HistoryRecord)=>void;onContinued:(v:PlannerConversation)=>void;onCurrent:()=>void}){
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
 const currentEntries = currentDigest ? topics.get(currentDigest) : undefined;
 const historicTopics = [...topics].filter(([key]) => key !== currentDigest);
 const renderEntry = (entry: typeof entries[number]) => (
  <article key={entry.id} aria-current={entry.id === viewedEntry ? 'true' : undefined}>
   <strong>{entry.summary}</strong>
   <small>{entry.kind} · {entry.revision === null ? 'Execution attempt' : `Revision ${entry.revision}`}
    {entry.recorded_at && ` · ${new Date(entry.recorded_at).toLocaleString()}`}</small>
   <div>
    <button type="button" disabled={busy || disabled} onClick={() => void act(entry.id, 'read')}>
     {entry.id === viewedEntry ? 'Viewing snapshot' : `Open recorded ${entry.kind}`}
    </button>
    {entry.kind !== 'run' && <button type="button" disabled={busy || disabled} onClick={() => void act(entry.id, 'continue')}>
     Continue from this version
    </button>}
   </div>
  </article>
 );
 return <section className="chat-workflow-history" aria-label="Chat workflow history">
  <button type="button" aria-expanded={open} disabled={disabled || busy} onClick={() => {
   setOpen(!open);
   if (!open) void load();
  }}>Workflow history</button>
  {open && <div className="chat-history-panel" aria-busy={busy}>
   <div className="chat-history-bar">
    <strong>{viewedEntry ? 'Viewing a saved snapshot' : 'Viewing the current workflow'}</strong>
    <button type="button" disabled={busy || disabled} onClick={() => void load()}>Refresh history</button>
   </div>
   {error && <p role="alert">{error}</p>}
   <div className="chat-history-items">
    <details className="chat-history-topic" open>
     <summary>Current workflow</summary>
     <p>{currentTitle ?? 'No current workflow proposal'}</p>
     {viewedEntry && <button type="button" disabled={busy || disabled} onClick={onCurrent}>Return to current workflow</button>}
     {currentEntries?.map(renderEntry)}
    </details>
    <details className="chat-history-topic" open>
     <summary>Historic workflows ({historicTopics.length})</summary>
     {historicTopics.map(([key, group]) => <details className="chat-history-group" key={key} open={group.some(entry => entry.id === viewedEntry) || undefined}>
      <summary>{group.find(entry => entry.kind === 'workflow' || entry.kind === 'plan')?.summary
       ?? group.find(entry => entry.kind !== 'run')?.summary ?? group[0].summary} ({group.length})</summary>
      {group.map(renderEntry)}
     </details>)}
     {!historicTopics.length && !busy && <p>No historic workflows recorded in this chat.</p>}
    </details>
   </div>
  </div>}
 </section>;
}
