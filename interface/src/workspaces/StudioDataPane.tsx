import {useEffect,useState} from 'react';
import {z} from 'zod';
import {runs} from '../lib/workflow-tools';
import {DataCard} from '../components/DataCard';
import {ProtectedGroupRelease} from '../components/ProtectedGroupRelease';
import {dataCardSchema} from '../lib/data-card';
import {plannerInputPaths} from './model';
import {useWorkspace} from './WorkspaceContext';

const inventorySchema=z.object({records:z.array(z.object({source_paths:z.array(z.string()).optional()})).max(200)});
export function StudioDataPane({full=false}:{full?:boolean}){
 const [inventory,setInventory]=useState<string[]>([]);
 const [inventoryStatus,setInventoryStatus]=useState<'loading'|'ready'|'unavailable'>('loading');
 const [query,setQuery]=useState('');
 useEffect(()=>{
  if(!full)return;
  let active=true;
  setInventoryStatus('loading');
  void runs({action:'list'}).then(payload=>{
   const result=inventorySchema.parse(payload);
   if(active){setInventory([...new Set(result.records.flatMap(run=>run.source_paths??[]))].sort());setInventoryStatus('ready');}
  }).catch(()=>{if(active)setInventoryStatus('unavailable');});
  return()=>{active=false;};
 },[full]);
 const {plannerResult,recordedPlan}=useWorkspace();
 const paths=plannerResult?plannerInputPaths(plannerResult):[];
 const cards=(recordedPlan.run?.steps??[]).flatMap(step=>{
  const outcome=step.outcome as {data_card?:unknown}|null;
  const card=dataCardSchema.safeParse(outcome?.data_card);
  return card.success?[{step:step.step_id,card:card.data}]:[];
 });
 return <aside className="studio-data-pane" id="studio-data" aria-labelledby="studio-data-title" tabIndex={-1}>
  <h2 id="studio-data-title">Data Cards</h2>
  {cards.map(({step,card})=><DataCard key={step} value={card}/>)}
  {paths.filter(path=>!cards.some(({card})=>card.source===path)).map(path=><article key={path}>
   <strong>{path.split('/').at(-1)}</strong>
   <code>{path}</code>
   <small>Referenced by the plan · inspection facts unavailable</small>
  </article>)}
  {!paths.length&&!cards.length&&<p>No source references or inspection facts are recorded for the current plan.</p>}
  {full&&<ProtectedGroupRelease/>}
  {full&&<section className="studio-source-library" aria-label="Previously used sources">
   <h3>Previously used sources</h3>
   <label>Filter sources <input value={query} onChange={event=>setQuery(event.target.value)}/></label>
   {inventoryStatus==='loading'&&<p role="status">Loading recorded source references…</p>}
   {inventoryStatus==='unavailable'&&<p role="alert">Recorded source references could not be loaded.</p>}
   {inventoryStatus==='ready'&&!inventory.length&&<p>No sources have been recorded in execution history yet.</p>}
   {inventoryStatus==='ready'&&inventory.length>0&&<ul>{inventory.filter(path=>path.toLowerCase().includes(query.toLowerCase())).map(path=><li key={path}><code>{path}</code></li>)}</ul>}
  </section>}
 </aside>;
}
