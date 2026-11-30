import {parseFieldGuidance} from '../lib/field-guidance';
import {useState} from 'react';
export function FieldGuidance({value}:{value:unknown}){
 const [column,setColumn]=useState(''),[group,setGroup]=useState('');
 const r=parseFieldGuidance(value);if(!r)return null;
 const starter=r.analysis_starters.find(s=>s.column===column)??r.analysis_starters[0];
 const grouping=r.fields.filter(f=>r.candidates.grouping.includes(f.name)&&f.distinct_count!==null&&f.distinct_count>1&&f.distinct_count<=32);
 const selectedGroup=grouping.some(f=>f.name===group)?group:'';
 const groups=[['Numerical candidates',r.candidates.measurement,'Start with distributions, range and spread. Units and the question still need review.'],['Grouping candidates',r.candidates.grouping,'Start with counts, percentages and comparisons. Preserve category codes and ordered bands.'],['Identifier candidates',r.candidates.identifier,'Check distinct/repeated entities; these are not measurements to average or regress.']] as const;
 return <section className="field-guidance" aria-label="Suggested statistical fields"><h4>What to explore next</h4><p>Suggestions from {r.matching_rows.toLocaleString()} inspected records. Roles are candidates, not confirmed domain meanings.</p>
  <dl>{groups.map(([title,names,hint])=><div key={title}><dt>{title}</dt><dd>{names.length?<><strong>{names.join(', ')}</strong><span>{hint}</span></>:<span>No candidates established in this group.</span>}</dd></div>)}</dl>
  {r.candidates.review.length>0&&<p>Review meaning or data quality first: <strong>{r.candidates.review.join(', ')}</strong>.</p>}
  {r.analysis_opportunities.length>0&&<section aria-label="Recommended analyses"><h5>Recommended analyses</h5><ol>{r.analysis_opportunities.map(o=><li key={o.id}><strong>{o.title}</strong><p>Candidate fields: {o.fields.join(', ')}. {o.reason}</p>{o.requirements.map(text=><p key={text}>{text}</p>)}</li>)}</ol></section>}
  <details className="field-analysis-starter"><summary>Prepare a descriptive analysis</summary>
   {starter?<><p>Choose a candidate measurement and, optionally, a grouping field. This prepares a request for review in chat; it does not send or execute it.</p>
    <div className="field-analysis-controls"><label>Numerical field<select aria-label="Suggested numerical field" value={starter.column} onChange={e=>setColumn(e.target.value)}>{r.analysis_starters.map(s=><option key={s.column} value={s.column}>{s.column}</option>)}</select></label>
    <label>Group by<select aria-label="Suggested statistical grouping" value={selectedGroup} onChange={e=>setGroup(e.target.value)}><option value="">Whole dataset</option>{grouping.map(f=><option key={f.name} value={f.name}>{f.name}</option>)}</select></label></div>
    <p>All {r.source_rows.toLocaleString()} recorded source rows; mean, minimum, maximum, quartiles, variance and standard deviation. Sample variance uses n − 1. No imputation or silent row removal; missing or invalid selected values stop the calculation. Groups retain their literal labels, including any missing-marker strings.</p>
    <button type="button" onClick={()=>{
     const analysis={...starter.analysis,statistics:{...starter.analysis.statistics,...(selectedGroup?{by:[selectedGroup]}:{})}};
     const args={path:r.source,analysis};
     window.dispatchEvent(new CustomEvent('actioncharter:planner-compose-message',{detail:{message:`Compute descriptive statistics for ${JSON.stringify(starter.column)}${selectedGroup?` grouped by ${JSON.stringify(selectedGroup)}`:''} from ${JSON.stringify(r.source)}. Prepare one inspect_csv step with these typed arguments: ${JSON.stringify(args)}. Replace the current inspection with this analysis; do not repeat the old inspection as a separate step. This request is based on recorded source SHA-256 ${r.source_sha256}; it does not establish current freshness. Preserve literal categories and use missing_policy=error; no row removal or value replacement. No regression, causal claims, file writes or database operations. Prepare the workflow only; do not execute.`}}));
    }}>Prepare analysis request</button></>:<p>No complete numeric measurement candidate was established within this starter's limits. Review field evidence, missingness and the analysis scope with the Planner first. Existing statistical tools remain available with an explicit specification.</p>}
  </details>
  <details><summary>Field evidence and limitations</summary><p>{r.fields.length} of {r.field_count} field explanations shown. {r.omitted_fields>0?'Other fields remain available through comprehensive profiling.':''} Counts cover the recorded {r.basis==='complete_verified_source'?'complete source':'matching rows'}, not the preview.</p><div className="result-table-scroll"><table><thead><tr><th>Field</th><th>Candidate role</th><th>Observed evidence</th><th>Suggested next step</th></tr></thead><tbody>{r.fields.map(f=><tr key={f.name}><th scope="row">{f.name}</th><td>{f.role.replaceAll('_',' ')} · {f.confidence}</td><td>{f.basis.join('; ')}<br/>Missing: {f.missing_count}; numeric-compatible: {f.numeric_count??'Not calculated'}; distinct: {f.distinct_count??'Not retained within this inspection budget'}</td><td>{f.suggestion}{f.cautions.map(c=><p key={c}>{c}</p>)}</td></tr>)}</tbody></table></div>{r.limitations.map(c=><p key={c}>{c}</p>)}</details>
 </section>;
}
