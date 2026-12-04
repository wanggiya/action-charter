import {useEffect,useRef,useState} from 'react';
import {z} from 'zod';
import Feature from 'ol/Feature';
import Map from 'ol/Map';
import View from 'ol/View';
import Projection from 'ol/proj/Projection';
import {defaults as defaultControls,ScaleLine} from 'ol/control';
import {defaults as defaultInteractions} from 'ol/interaction/defaults';
import LineString from 'ol/geom/LineString';
import Point from 'ol/geom/Point';
import TileLayer from 'ol/layer/Tile';
import VectorLayer from 'ol/layer/Vector';
import OSM from 'ol/source/OSM';
import VectorSource from 'ol/source/Vector';
import {Circle,Fill,Stroke,Style,Text} from 'ol/style';
import proj4 from 'proj4';
import 'ol/ol.css';
import {exposureGeometrySchema,exposureRowsSchema} from '../lib/exposure-map';

type Geometry=z.infer<typeof exposureGeometrySchema>;

export default function InteractiveExposureMap({geometry,rows,onUnavailable,survey=false}:{
 geometry:Geometry; rows:unknown; onUnavailable:()=>void; survey?:boolean;
}){
 const target=useRef<HTMLDivElement>(null);
 const tileLayer=useRef<TileLayer<OSM>|null>(null);
 const streetLayer=useRef<VectorLayer<VectorSource>|null>(null);
 const reset=useRef<()=>void>(()=>{});
 const [basemap,setBasemap]=useState(false),[streets,setStreets]=useState(true);
 const [district,setDistrict]=useState<string|null>(null),[tileError,setTileError]=useState(false);
 useEffect(()=>{
  const reference=geometry.georeference;
  const element=target.current;
  if(!element)return;
  let map:Map|undefined;
  let resize:ResizeObserver|undefined;
  let fitted=false;
  try{
   const converter=reference?proj4(reference.crs_wkt,'EPSG:3857'):null;
   const localScale=geometry.scale_metres/geometry.scale_pixels;
   const coord=(x:number,y:number)=>{
    const point=reference&&converter?converter.forward([reference.west+(x-30)/reference.pixels_per_metre,
     reference.north-(y-35)/reference.pixels_per_metre]):[x*localScale,-y*localScale];
    if(!point.every(Number.isFinite))throw new Error('Invalid map projection');
    return point;
   };
   const layer=(paths:number[][],color:string,width:number)=>new VectorLayer({
    source:new VectorSource({features:paths.map(path=>{
     const points=[];
     for(let i=0;i<path.length;i+=2)points.push(coord(path[i],path[i+1]));
     return new Feature(new LineString(points));
    })}),style:new Style({stroke:new Stroke({color,width})}),
   });
   const boundaries=layer(geometry.boundaries,'#355167',1.5);
   const input=layer(geometry.streets,'#8195a7',1);
   const exposure=layer(geometry.exposed,'#b83c22',2.5);
   const labels=new VectorLayer({
    source:new VectorSource({features:geometry.labels.map(([label,x,y])=>
     new Feature({geometry:new Point(coord(x,y)),district:label}))}),
    style:feature=>new Style({
     image:new Circle({radius:10,fill:new Fill({color:'#fff'}),stroke:new Stroke({color:'#355167',width:1})}),
     text:new Text({text:feature.get('district'),font:'bold 12px sans-serif',fill:new Fill({color:'#152d3f'})}),
    }),
   });
   const tiles=new TileLayer<OSM>({visible:false});
   tileLayer.current=tiles;
   streetLayer.current=input;
   const projection=reference?'EPSG:3857':new Projection({
    code:'ACTIONCHARTER:DISPLAY',units:'m',
    extent:[0,-geometry.height*localScale,geometry.width*localScale,0],
   });
   const view=new View({projection,center:[0,0],zoom:1,maxZoom:18});
   map=new Map({target:element,layers:[tiles,input,boundaries,exposure,labels],view,
    controls:defaultControls().extend([new ScaleLine()]), interactions:defaultInteractions({onFocusOnly:false})});
   element.querySelector('.ol-zoom-in')?.setAttribute('aria-label','Zoom in');
   element.querySelector('.ol-zoom-out')?.setAttribute('aria-label','Zoom out');
   const extent=boundaries.getSource()?.getExtent();
   if(!extent||!extent.every(Number.isFinite))throw new Error('Missing study extent');
   reset.current=()=>{
    map?.updateSize();
    const size=map?.getSize();
    if(!size?.[0]||!size[1])return;
    fitted=true;
    const inset=Math.min(26,Math.floor(Math.min(...size)/10));
    view.fit(extent,{size,padding:[inset+32,inset,inset,inset],maxZoom:15});
   };
   resize=new ResizeObserver(()=>{
    if(!element.clientWidth||!element.clientHeight)return;
    if(fitted)map?.updateSize();
    else reset.current();
   });
   resize.observe(element);

   reset.current();
   map.on('singleclick',event=>{
    const value=map?.forEachFeatureAtPixel(event.pixel,feature=>feature.get('district'),{layerFilter:item=>item===labels});
    setDistrict(typeof value==='string'?value:null);
   });
  }catch{
   map?.setTarget(undefined);
   onUnavailable();
  }
  return ()=>{
   resize?.disconnect();
   map?.setTarget(undefined);
   tileLayer.current=null;
   streetLayer.current=null;
  };
 },[geometry,onUnavailable]);
 useEffect(()=>{
  const layer=tileLayer.current;
  if(!layer||!geometry.georeference)return;
  if(basemap&&!layer.getSource()){
   const source=new OSM({maxZoom:19});
   source.on('tileloaderror',()=>setTileError(true));
   layer.setSource(source);
  }
  layer.setVisible(basemap);
 },[basemap,geometry.georeference]);
 useEffect(()=>{streetLayer.current?.setVisible(streets);},[streets]);
 const districtRows=exposureRowsSchema.safeParse(rows);
 const selected=districtRows.success?districtRows.data.find(row=>row.region===district):undefined;
 const share=selected?.masked_percent;
 const rank=districtRows.success&&share!=null?1+districtRows.data.filter(row=>row.masked_percent!=null&&row.masked_percent>share).length:null;
 return <>
  <div className="exposure-map-frame">
   <div ref={target} className="exposure-map-interactive" tabIndex={0} aria-label={survey?'Interactive survey map':'Interactive exposure map'}/>
   <div className="exposure-map-toolbar" role="group" aria-label="Map controls">
    <label title={geometry.georeference?'Show OpenStreetMap tiles':'Online basemap requires a new georeferenced run'}>
     <input type="checkbox" aria-label="OpenStreetMap basemap" disabled={!geometry.georeference} checked={basemap} onChange={e=>{setBasemap(e.target.checked);setTileError(false);}}/> Basemap
    </label>
    <label><input type="checkbox" checked={streets} onChange={e=>setStreets(e.target.checked)}/> Source data</label>
    <button type="button" aria-label="Fit to study area" title="Fit to study area" onClick={()=>reset.current()}>Fit</button>
   </div>
  </div>
  <div className="exposure-map-key"><span>{survey?'Drawing extent':'Region boundaries'}</span><span>Source data</span>{!survey&&<span>Exposed lines</span>}</div>
  {!geometry.georeference&&!survey&&<p className="exposure-map-note">Execute a new run to enable the geographic basemap.</p>}
  {basemap&&tileError&&<p className="exposure-map-note" role="status">Some basemap tiles are unavailable. Recorded layers are still visible.</p>}
  {!survey&&<details className="exposure-region-lookup">
   <summary>Region details · choose a label on the map or below</summary>
   <div className="exposure-region-options">
    {geometry.labels.map(([label])=><button type="button" key={label} aria-pressed={district===label} onClick={()=>setDistrict(label)}>{label}</button>)}
   </div>
  </details>}
  {selected&&<p className="exposure-map-selection" role="status"><strong>Region {selected.region}</strong> · {(selected.metres/1000).toFixed(3)} km assigned · {(selected.masked_metres/1000).toFixed(3)} km exposed · {selected.masked_percent===null?'Share undefined':`${selected.masked_percent.toFixed(3)}% exposed`}{rank!==null&&` · Share rank ${rank}`}</p>}
 </>;
}
