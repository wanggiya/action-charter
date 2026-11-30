import {useEffect,useMemo,useState} from 'react';
import {z} from 'zod';
import type {ResultRecord} from './ResultsWorkspace';
import {StatisticalReport} from './StatisticalReport';
import {downloadBlob} from '../lib/report-document';
import {exposureMapImage,exposureMapSchema} from '../lib/exposure-map';
const schema=z.object({schema_version:z.literal('workflow-handoff-v1'),run_id:z.string(),plan_sha256:z.string().nullable(),
 analytical_markdown:z.string().max(300000),technical_markdown:z.string().max(300000),status:z.string(),
 exposure_map:exposureMapSchema.nullish().catch(null),execution_performed:z.literal(false),authority_granted:z.literal(false)});
export function WorkflowHandoff({record,technicalOnly=false,showMap=true}:{record:ResultRecord;technicalOnly?:boolean;showMap?:boolean}){
 const [report,setReport]=useState<z.infer<typeof schema>|null>(null),[error,setError]=useState(''),[includeTechnical,setIncludeTechnical]=useState(false),[format,setFormat]=useState('md'),[busy,setBusy]=useState(false);
 useEffect(()=>{
  let alive=true;setReport(null);setError('');
  void(async()=>{try{
   const response=await fetch('/api/v1/workflow/runs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'report',run_id:record.run_id})});
   const text=await response.text();if(text.length>1048576)throw new Error('Handoff exceeds response budget');
   const payload=JSON.parse(text);if(!response.ok)throw new Error(payload.error??'Handoff unavailable');
   const result=schema.parse(payload.handoff);
   if(result.run_id!==record.run_id||result.plan_sha256!==record.plan_sha256)throw new Error('Handoff scope mismatch');
   if(alive)setReport(result);
  }catch(e){if(alive)setError(e instanceof Error?e.message:'Handoff unavailable');}})();
  return()=>{alive=false;};
 },[record.run_id,record.plan_sha256,record.status]);
 const markdown=report?(technicalOnly?report.technical_markdown:report.analytical_markdown):'';
 const technicalBody=report?.technical_markdown.replace(/^# Workflow technical handoff\s*/, '')??'';
 const appendix=technicalBody?`## Technical details\n\n${technicalBody}`:'';
 const map=technicalOnly?null:report?.exposure_map;
 const mapImage=useMemo(()=>map?exposureMapImage(map):'',[map]);
 const caption=map?`${map.step}. Simplified display of the measured segments.${map.truncated?' Display limit reached. Some lines are omitted from the map.':''}`:'';
 const download=async()=>{setBusy(true);try{
  const technical=includeTechnical&&!technicalOnly?appendix:'';
  const mapMarkdown=mapImage?`\n## Exposure map\n\n![Recorded exposure map](${mapImage})\n\n${caption}\n`:'';
  const blob=format==='md'
   ?new Blob([markdown,mapMarkdown,technical?`\n${technical}`:''],{type:'text/markdown;charset=utf-8'})
   :await(await import('../lib/report-pdf')).reportPdf(markdown,[],mapImage?{image:mapImage,caption}:undefined,technical);
  downloadBlob(blob,technicalOnly?`workflow-technical.${format}`:`workflow-report.${format}`);
 }catch(e){setError(e instanceof Error?e.message:'Export unavailable');}finally{setBusy(false);}};
 return <section className="statistics-panel" aria-label="Workflow handoff">
  <h3>{technicalOnly?'Technical evidence':'Workflow report'}</h3>
  <p>Recorded run evidence only. Opening or downloading this report does not rerun the workflow.</p>
  {error&&<p role="alert">{error}</p>}
  {report?<><div className="statistics-export">
   <label>Format<select aria-label="Workflow report format" value={format} onChange={e=>setFormat(e.target.value)}><option value="md">Markdown (.md)</option><option value="pdf">PDF (.pdf)</option></select></label>
   <button disabled={busy} onClick={()=>void download()}>Download workflow report</button>
  </div>
  <StatisticalReport markdown={markdown}/>
  {showMap&&mapImage&&<figure><img src={mapImage} alt="Recorded exposure map" style={{maxWidth:'100%'}}/><figcaption>{caption}</figcaption></figure>}
  {!technicalOnly&&<details className="statistics-assessment">
   <summary>Technical details</summary>
   <label><input type="checkbox" checked={includeTechnical} onChange={event=>setIncludeTechnical(event.target.checked)}/> Include technical details in download</label>
   <StatisticalReport markdown={technicalBody}/>
  </details>}</>:!error&&<p role="status">Preparing recorded handoff…</p>}

 </section>;
}
