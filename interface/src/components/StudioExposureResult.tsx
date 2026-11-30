import {ExposureMapView} from './ExposureMapView';
import {WorkflowHandoff} from './WorkflowHandoff';
import type {ResultRecord} from './ResultsWorkspace';
import {exposureRowsSchema} from '../lib/exposure-map';

export function StudioExposureResult({record,stepId,outcome,overview,visible}:{
 record:ResultRecord;
 stepId:string;
 outcome:Record<string,unknown>;
 overview:boolean;
 visible:boolean;
}){
 const parsed=exposureRowsSchema.safeParse(outcome.region_lengths);
 if(!parsed.success)return null;
 const rows=[...parsed.data].sort((a,b)=>b.masked_metres-a.masked_metres);
 const max=rows[0]?.masked_metres??0;
 return <div className="studio-exposure-result" hidden={!visible}>
  <div className={overview?"studio-result-columns":"studio-map-only"}>
   <ExposureMapView geometry={outcome.exposure_map} crs={outcome.crs} stepId={stepId} rows={rows}/>
   {overview&&<section className="studio-rankings" aria-label="Exposure rankings">
    <h4>Exposed line length</h4>
    <ol>{rows.map(row=><li key={row.region}>
     <strong>{row.region}</strong><span>{(row.masked_metres/1000).toFixed(3)} km</span>
     <meter aria-label={`Region ${row.region} exposed kilometres`} min={0} max={max/1000||1} value={row.masked_metres/1000}/>
     <small>{row.masked_percent===null?'Share unavailable':`${row.masked_percent.toFixed(3)}% exposed`}</small>
    </li>)}</ol>
   </section>}
  </div>
  {overview&&<WorkflowHandoff record={record} showMap={false}/>}
 </div>;
}
