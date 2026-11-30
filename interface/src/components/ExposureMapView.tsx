import {lazy, Suspense, useCallback, useMemo, useState} from 'react';
import {MapPin, Minus, Plus, RotateCcw} from 'lucide-react';
import {exposureGeometrySchema, exposureMapImage} from '../lib/exposure-map';

const InteractiveExposureMap=lazy(()=>import("./InteractiveExposureMap"));

export function ExposureMapView({geometry, crs, stepId, rows}: {
 geometry: unknown;
 crs: unknown;
 stepId: string;
 rows: unknown;
}) {
 const [zoom, setZoom]=useState(1);
 const [unavailable,setUnavailable]=useState(false);
 const fallback=useCallback(()=>setUnavailable(true),[]);
 const parsed=useMemo(()=>exposureGeometrySchema.safeParse(geometry),[geometry]);
 const image=useMemo(()=>parsed.success&&unavailable?exposureMapImage({
  ...parsed.data, step:stepId, crs:typeof crs==='string'?crs:'CRS unavailable',
 }):'',[parsed,unavailable,crs,stepId]);
 if(parsed.success&&!unavailable)return <figure className="exposure-map-view" aria-label="Exposure map">
  <Suspense fallback={<p className="exposure-map-loading" role="status">Loading interactive map…</p>}><InteractiveExposureMap geometry={parsed.data} rows={rows} onUnavailable={fallback}/></Suspense>
  <figcaption>Recorded display geometry.{parsed.data.truncated?' The display limit omits some lines. Measurements use full geometry.':''}</figcaption>
 </figure>;
 if(!image || !parsed.success)return <p>Recorded exposure geometry is unavailable for this result.</p>;
 return <figure className="exposure-map-view" aria-label="Exposure map">
  <header>
   <strong><MapPin size={17} aria-hidden="true"/> Exposure footprint</strong>
   <div role="group" aria-label="Map zoom">
    <button type="button" aria-label="Zoom out" disabled={zoom<=1} onClick={()=>setZoom(zoom-0.25)}><Minus size={16}/></button>
    <button type="button" aria-label="Zoom in" disabled={zoom>=3} onClick={()=>setZoom(zoom+0.25)}><Plus size={16}/></button>
    <button type="button" aria-label="Reset map zoom" disabled={zoom===1} onClick={()=>setZoom(1)}><RotateCcw size={15}/></button>
   </div>
  </header>
  <div className="exposure-map-viewport" tabIndex={0} aria-label="Scrollable exposure map">
   <img src={image} style={{width:`${zoom*100}%`}} alt="Region boundaries with recorded exposed line segments highlighted"/>
  </div>
  <figcaption>Recorded geometry used in the calculation.{parsed.data.truncated?' The display limit omits some lines. Measurements use full geometry.':''}</figcaption>
 </figure>;
}
