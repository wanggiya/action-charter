import {z} from 'zod';

const coordinate = z.number().int();
const paths = z.array(z.array(coordinate).min(4).max(30_000)
 .refine(path => path.length % 2 === 0)).max(7_500);

export const exposureGeometrySchema = z.object({
 width:z.literal(760), height:z.literal(500),
 boundaries:paths, streets:paths, exposed:paths,
 labels:z.array(z.tuple([z.string().max(120),coordinate,coordinate])).max(100),
 scale_metres:z.number().positive(), scale_pixels:z.number().int().min(1).max(140),
 truncated:z.boolean(),
 georeference:z.object({
  west:z.number().finite(), north:z.number().finite(),
  pixels_per_metre:z.number().finite().positive(), crs_wkt:z.string().max(8000),
 }).optional(),
});

export const exposureMapSchema = exposureGeometrySchema.extend({step:z.string().max(300),crs:z.string().max(120)});

export const exposureRowsSchema = z.array(z.object({
 region:z.string(), metres:z.number(), masked_metres:z.number(), masked_percent:z.number().nullable(),
})).max(100);

export function exposureMapImage(map:z.infer<typeof exposureMapSchema>):string {
 const canvas=document.createElement('canvas');
 canvas.width=map.width*2;
 canvas.height=map.height*2;
 const ctx=canvas.getContext('2d');
 if(!ctx) return '';
 ctx.scale(2,2);
 ctx.fillStyle='#eef4f7';
 ctx.fillRect(0,0,map.width,map.height);
 ctx.save();
 ctx.beginPath();
 ctx.rect(15,32,730,419);
 ctx.clip();
 function draw(lines:number[][], color:string, width:number) {
  if(!ctx) return;
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.beginPath();
  for(const path of lines){
   ctx.moveTo(path[0],path[1]);
   for(let i=2;i<path.length;i+=2)ctx.lineTo(path[i],path[i+1]);
  }
  ctx.stroke();
 }
 draw(map.streets,'#9baebc',0.65);
 draw(map.boundaries,'#355167',1.15);
 draw(map.exposed,'#b83c22',1.65);
 ctx.font='bold 13px sans-serif';
 ctx.textAlign='center';
 ctx.lineWidth=3;
 ctx.strokeStyle='#ffffff';
 ctx.fillStyle='#152d3f';
 for(const [label,x,y] of map.labels){
  ctx.strokeText(label,x,y);
  ctx.fillText(label,x,y);
 }
 ctx.restore();
 ctx.fillStyle='#152d3f';
 ctx.font='bold 16px sans-serif';
 ctx.fillText('Recorded line exposure',20,23);
 ctx.font='12px sans-serif';
 ctx.fillText('Region boundaries',40,468);
 ctx.fillText('Source data',192,468);
 ctx.fillText('Exposed lines',315,468);
 draw([[20,464,35,464]],'#355167',1);
 draw([[171,464,187,464]],'#9baebc',1);
 draw([[295,464,310,464]],'#b83c22',2);
 draw([[550,464,550+map.scale_pixels,464]],'#152d3f',2);
 ctx.fillText(map.scale_metres>=1000?`${map.scale_metres/1000} km`:`${map.scale_metres} m`,550,482);
 ctx.fillText(map.crs,20,488);
 return canvas.toDataURL('image/png');
}
