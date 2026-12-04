import {FieldGuidance} from './FieldGuidance';
import {DataCard} from './DataCard';
import {ReadinessReport} from './ReadinessReport';
import {useState,useEffect} from 'react';
import {DatasetColumnDetails} from './DatasetColumnDetails';
import {datasetSchema} from '../lib/dataset-result';
import {DatasetViewExplorer} from './DatasetViewExplorer';
import {X} from 'lucide-react';
import type {AnalyticalRecord} from '../lib/analytical-graph';
import {ChartPlot} from './ChartPlot';
const show=(v:unknown)=>typeof v==='number'?v.toLocaleString(undefined,{maximumFractionDigits:6}):v==null?'Not applicable / unavailable':String(v);
const tabs=['Overview','Columns','Table','Chart','Groups','Report','Checks'] as const;
export function DatasetOutcome({record,onClose,historical=false,archivedView,onHistory,onCurrent}:{onCurrent?:()=>void;onHistory?:()=>void;historical?:boolean;archivedView?:Record<string,unknown>|null;record:AnalyticalRecord;onClose:()=>void}){
 const results=record.session.observations.flatMap(o=>{const r=datasetSchema.safeParse(o.result.dataset_profile);return r.success?[r.data]:[];});
 const key=`actioncharter:dataset-page:v1:${record.conversationId}:${record.revision}`;
 const [remembered]=useState(()=>{try{return historical?null:JSON.parse(sessionStorage.getItem(key)??'null');}catch{return null;}});
 const [source,setSource]=useState(Number.isInteger(remembered?.source)&&remembered.source>=0&&remembered.source<results.length?remembered.source:0),[view,setView]=useState<typeof tabs[number]>(archivedView?.view==='groups'?'Groups':archivedView?.view==='table'?'Table':tabs.includes(remembered?.view)?remembered.view:'Overview'),[field,setField]=useState(typeof remembered?.field==='string'?remembered.field:''),[kind,setKind]=useState('bar');
 useEffect(()=>{if(!historical)try{sessionStorage.setItem(key,JSON.stringify({source,view,field}));}catch{/* Optional view preferences. */}},[key,historical,source,view,field]);
 const r=results[source]??results[0],p=r?.profiles.find(p=>p.name===field)??r?.profiles[0];
 const numericBuckets=p?.numeric?.histogram??[],buckets=numericBuckets.length?numericBuckets:(p?.categories??[]).map(c=>({label:c.description?`${c.value} · ${c.description}`:c.value,count:c.count}));
 return <aside className="record-workspace workspace-right-panel workflow-outcome-panel results-workspace" aria-label="Analytical outcome">
  <header className="results-workspace-header"><div><small>{historical?'Historical analytical snapshot · read-only':'Recorded full-file inspection'}</small><h2>Analytical outcome</h2></div><div>{historical&&onCurrent&&<button type="button" onClick={onCurrent}>Return to current workflow</button>}{onHistory&&<button type="button" aria-label="Open workflow history" onClick={onHistory}>Workflow history</button>}<button type="button" aria-label="Return to flow graph" onClick={onClose}>Flow graph</button><button aria-label="Close outcome" onClick={onClose}><X size={18}/></button></div></header>
  {r?<><div className="results-operation-picker"><label>Inspected source<select aria-label="Inspected source" value={source} onChange={e=>{setSource(Number(e.target.value));setField('');}}>{results.map((r,i)=><option key={i} value={i}>{r.source}</option>)}</select></label><small>{show(r.source_rows)} source rows · {r.columns.length} fields · {show(r.matching_rows)} matching rows</small></div>
  <nav className="results-tabs" role="tablist" aria-label="Analytical result views">{tabs.map(t=><button key={t} type="button" role="tab" aria-selected={view===t} aria-controls="dataset-view" data-result-view={t} onClick={()=>setView(t)}>{t}</button>)}</nav>
  <div className="results-body" role="tabpanel" id="dataset-view" aria-label={view}>
   {view==='Report'&&<>
    {results.length===1&&record.session.message&&<details className="result-run-timeline">
     <summary>{record.session.status==='completed'?'Planner explanation · advisory':'Planner explanation incomplete'}</summary>
     <p>{record.session.message}</p>
    </details>}
    <ReadinessReport value={r.readiness_assessment} source={r.source} sha256={r.source_sha256}/>
   </>}
   {view==='Overview'&&<><DataCard value={r.data_card}/><FieldGuidance value={r.field_guidance}/><p>{record.session.message}</p><dl><div><dt>Coverage</dt><dd>Complete parsed selected file; statistics cover all matching rows.</dd></div><div><dt>Source</dt><dd>{r.source}</dd></div><div><dt>Runtime</dt><dd>{show(r.runtime.mode)}</dd></div></dl><p>Field roles are candidates based on observed values, name hints and supplied codebooks. Candidate missing markers remain separate from declared missing values.</p><div className="dataset-summary-grid">{['numerical','count','categorical','ordered_category','identifier','text','uncertain'].map(role=><button key={role} onClick={()=>{setField(r.profiles.find(p=>p.analytical_role===role)?.name??'');setView('Columns');}}>{role.replaceAll('_',' ')}<strong>{r.profiles.filter(p=>p.analytical_role===role).length}</strong></button>)}</div><p>Table is a bounded row preview. Columns and Chart use full-file calculations, including fields outside that preview.</p></>}
   {(view==='Columns'||view==='Chart')&&p&&<><label className="dataset-view-selector">Field<select aria-label="Profile field" value={p.name} onChange={e=>setField(e.target.value)}>{r.profiles.map(p=><option key={p.name}>{p.name}</option>)}</select></label>{view==='Chart'&&<dl><div><dt>Observed type</dt><dd>{p.observed_type.replaceAll('_',' ')}</dd></div><div><dt>Analytical role</dt><dd>{p.analytical_role.replaceAll('_',' ')} · {p.classification_confidence}</dd></div></dl>}
    {view==='Columns'&&<DatasetColumnDetails dataset={r} field={p.name} onSelect={setField}/>}
    {view==='Chart'&&<><label className="dataset-view-selector">Chart<select aria-label="Profile chart" value={kind} onChange={e=>setKind(e.target.value)}>{['bar','column','pie','donut','line','area'].map(k=><option key={k}>{k}</option>)}</select></label><p>{numericBuckets.length?'Complete valid-value histogram · up to 12 equal-width bins.':'Top 12 category counts from the complete matching source; other categories may be omitted.'} {p.numeric?.histogram_status??p.categories_status}</p>{buckets.length?<ChartPlot kind={kind} values={buckets.map((b,i)=>({label:b.label,value:b.count,x:i,index:i,members:[]}))} x={p.name} y="Row count"/>:<p>No bounded distribution available for this field. Identifiers are not charted as individual values.</p>}<small>Pie/donut use displayed categories only. Bands preserve their source labels. No sample totals are extrapolated.</small></>}
   </>}
   {(view==='Table'||view==='Groups')&&<DatasetViewExplorer key={`${r.source_sha256}:${source}:${view}`} record={record} dataset={r} readOnly={historical} archivedView={archivedView} mode={view==='Table'?'table':'groups'}/>}
   {view==='Checks'&&<><dl>{Object.entries(r.checks).map(([k,v])=><div key={k}><dt>{k.replaceAll('_',' ')}</dt><dd>{v?'Passed':'Failed'}</dd></div>)}</dl><details><summary>Runtime boundary and source identity</summary><pre>{JSON.stringify({source:r.source,sha256:r.source_sha256,runtime:r.runtime,artifact:r.artifact,query:r.query},null,2)}</pre></details>{r.limitations.map(v=><p key={v}>{v}</p>)}<p>Saved evidence does not prove current file freshness. Viewing never reruns calculations or grants write authority.</p></>}
  </div></>:<p className="results-empty">No comprehensive profile was recorded in this session. Older compact evidence remains in Information. Request a new exploration to obtain all-field statistics.</p>}
 </aside>;
}
