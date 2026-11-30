#!/usr/bin/env node
// Actual backend and disposable spatial fixtures with an optional loopback model.
import {createServer} from 'node:http';
import {spawn,execFileSync} from 'node:child_process';
import {mkdtemp,readFile,writeFile,readdir,rm,mkdir} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {resolve,dirname,extname,isAbsolute} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const layerCase = process.argv.includes('--layer-case');
const realModel = layerCase ? process.env.ACTIONCHARTER_GIS_BROWSER_MODEL : undefined;
const captureDir = layerCase && process.env.ACTIONCHARTER_GIS_CAPTURE_DIR
  ? resolve(process.env.ACTIONCHARTER_GIS_CAPTURE_DIR)
  : null;
if (captureDir) await mkdir(captureDir, {mode:0o700});
const repo=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const root=await mkdtemp(resolve(tmpdir(),'actioncharter-reprojection-'));
const provider=process.env.ACTIONCHARTER_PLAYWRIGHT_MODULE??resolve(repo,'interface/node_modules/playwright/index.mjs');
process.env.PLAYWRIGHT_BROWSERS_PATH = resolve(repo,'interface/.playwright-browsers');
const browserLibArchitecture=process.arch==='arm64'?'aarch64-linux-gnu':'x86_64-linux-gnu';
process.env.LD_LIBRARY_PATH=[resolve(repo,'interface/.browser-system-libs/runtime/usr/lib',browserLibArchitecture),process.env.LD_LIBRARY_PATH].filter(Boolean).join(':');
const {chromium}=await import(isAbsolute(provider)?pathToFileURL(provider).href:provider);
let apiPort,child,browser; const calls=[],errors=[],cases=[];
const frontend=createServer(async(req,res)=>{
 try {
  if(req.url.startsWith('/api/')) {
   const chunks=[];for await(const chunk of req)chunks.push(chunk);
   const call = {method:req.method,path:req.url,action:req.method==='POST'?JSON.parse(Buffer.concat(chunks).toString()).action:undefined};
   calls.push(call);
   const response=await fetch(`http://127.0.0.1:${apiPort}${req.url}`,{method:req.method,headers:{'Content-Type':'application/json'},...(req.method==='POST'?{body:Buffer.concat(chunks)}:{})});
   const body = await response.text();
   if (layerCase && call.action === 'submit' && !response.ok) {
     const failure = JSON.parse(body);
     console.error(JSON.stringify({status:response.status, code:failure.code, finding:failure.finding}));
   }
   res.writeHead(response.status,{'Content-Type':'application/json'});res.end(body);return;
  }
  const pathname=new URL(req.url,'http://localhost').pathname;
  const file=pathname.startsWith('/assets/')?resolve(repo,'interface/dist','.'+pathname):resolve(repo,'interface/dist/index.html');
  const content=await readFile(file);res.setHeader('Content-Type',({'.js':'text/javascript','.css':'text/css','.html':'text/html'})[extname(file)]??'application/octet-stream');res.end(content);
 }catch(error){res.writeHead(500);res.end(String(error));}
});
await new Promise(done=>frontend.listen(0,'127.0.0.1',done));
const origin=`http://127.0.0.1:${frontend.address().port}`;
try{
 child=spawn(resolve(repo,'.venv/bin/python'),[resolve(repo,'scripts/checkpoint24_fixture_api.py'),'--root',root,layerCase?'--gis-layer-case':'--vector-reprojection-fixture',...(realModel?['--model-gateway-fixture']:[])],{cwd:repo,env:{PATH:process.env.PATH,PYTHONPATH:resolve(repo,'src'),ENABLE_WRITE_TOOLS:'true',ALLOW_OVERWRITE:'false',MODEL_NAME:realModel??'fixture',MODEL_BASE_URL:realModel?'http://127.0.0.1:11434/v1':'http://127.0.0.1:1/v1',MODEL_TIMEOUT_SECONDS:'120',MODEL_REASONING_EFFORT:'none',POSTGRES_HOST:'127.0.0.1',POSTGRES_PORT:'1',POSTGRES_PASSWORD_FILE:resolve(root,'missing-secret'),GEOSERVER_BASE_URL:'http://127.0.0.1:1',GEOSERVER_PASSWORD_FILE:resolve(root,'missing-geoserver-secret'),INTERFACE_FRONTEND_ORIGIN:origin}});
 let stderr='';child.stderr.on('data',data=>stderr+=data);
 apiPort=await new Promise((done,reject)=>{let output='';const timer=setTimeout(()=>reject(new Error(`API startup timeout: ${stderr}`)),20000);child.stdout.on('data',data=>{output+=data;if(output.includes('\n')){clearTimeout(timer);done(JSON.parse(output.split('\n')[0]).port);}});child.on('exit',code=>{clearTimeout(timer);reject(new Error(`API exited ${code}: ${stderr}`));});});
 browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1600,height:1000}});page.on('pageerror',error=>errors.push(error.message));
 page.setDefaultTimeout(15000);
 await page.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
 await page.goto(origin);
 const operations=page.getByRole('region',{name:'Workflow operations'});
 const outcome=page.locator('.workflow-outcome-panel');
 const inspector=page.locator('.inspector .operation-result');
 const operationName = layerCase ? /Convert vector/ : /Reproject vector layer/;
 async function propose(message) {
   await page.getByRole('textbox',{name:'Message Planner'}).fill(message);
   await page.locator('.planner-composer button[type=submit]').click();
   await operations.getByRole('button',{name:operationName}).waitFor({timeout:realModel?260000:20000});
   await operations.getByRole('button',{name:operationName}).click();
 }
 async function authorize() {
   await page.getByRole('button',{name:'Authorize',exact:true}).first().click();
   if (layerCase) {
     const review = page.locator('.workflow-review-panel');
     await review.getByText('survey',{exact:true}).first().waitFor();
     await review.getByText('data/output/points.gpkg',{exact:true}).first().waitFor();
     if (captureDir) await page.screenshot({path:resolve(captureDir,'01-review.png')});
   }
   await page.locator('.workflow-authorization-form textarea').fill('Synthetic GeoPackage output only.');
   await page.locator('.workflow-authorization-form button[type=submit]').click();
   await page.locator('.authorization-duration').waitFor();
 }
 if (layerCase) {
   const request = process.argv.includes('--report-request')
     ? 'Inspect `layers.gpkg`, then export only the `survey` layer to `data/output/points.gpkg` and verify the result. In the outcome, summarize the source layer and output feature counts, CRS, geometry type, extent, and counts of missing or invalid geometries. List the checks that actually ran and flag any facts you couldn’t verify.'
     : 'Convert only the survey layer in layers.gpkg to data/output/points.gpkg and validate the result.';
   await propose(request);
   assert.deepEqual(await readdir(resolve(root,'data/output')),[]);
   await authorize();
   assert.deepEqual(await readdir(resolve(root,'data/output')),[]);
   await page.locator('.workflow-review-panel .execute-button').click();
   await outcome.locator('.outcome-step').first().waitFor({timeout:30000});
   await page.waitForFunction(()=>document.querySelector('.workflow-outcome-panel')?.textContent.includes('validated success'));
   const result = JSON.parse(execFileSync(resolve(repo,'.venv/bin/python'),[
     resolve(repo,'scripts/gis_external_output_check.py'),'--task','gis-geopackage-select-001','--workspace',root,
   ],{encoding:'utf8'}));
   assert.equal(result.status,'artifact_verified');
   await outcome.getByRole('tab',{name:'Checks',exact:true}).click();
   await outcome.getByRole('heading',{name:'Validation passed',exact:true}).waitFor();
   const critic = outcome.getByRole('region',{name:'Critic outcome assessment'});
   const reviewStatus = critic.locator('.critic-review-state');
   await reviewStatus.waitFor();
   await page.waitForFunction(() => {
     const status = document.querySelector('.critic-review-state')?.textContent;
     return status && !['Waiting', 'Reviewing'].includes(status);
   }, undefined, {timeout: 90000});
   const criticStatus = await reviewStatus.textContent();
   if (!realModel) assert.equal(criticStatus, 'Reviewed');
   assert.deepEqual(errors,[]);
   if (captureDir) await page.screenshot({path:resolve(captureDir,'02-verified-output.png')});
   await outcome.getByRole('tab',{name:'Report',exact:true}).click();
   const report = outcome.getByRole('region',{name:'Workflow handoff'});
   await report.getByRole('heading',{name:/Vector layer conversion/}).waitFor();
   await report.getByRole('row').filter({hasText:/Layer.*survey/}).waitFor();
   await report.getByRole('row').filter({hasText:/extent preserved.*Passed/i}).waitFor();
   console.log(JSON.stringify({status:'PASS',actual_backend:true,model_fixture_only:!realModel,
     artifact_status:result.status,critic_status:criticStatus,spatial_report:true},null,2));
 } else {
 await propose('Reproject points.geojson to EPSG:3857 and save data/output/projected.gpkg.');
 await inspector.getByText('EPSG:3857',{exact:true}).waitFor();
 assert.deepEqual(await readdir(resolve(root,'data/output')),[]);
 await authorize();
 assert.deepEqual(await readdir(resolve(root,'data/output')),[]);
 await page.getByRole('button',{name:'Block tools',exact:true}).click();
 await page.getByRole('button',{name:'Parameters',exact:true}).click();
 await page.getByRole('spinbutton',{name:'target epsg'}).fill('3395');
 await page.getByRole('button',{name:'Validate and save edits',exact:true}).click();
 await page.getByRole('button',{name:'Validate and save edits',exact:true}).waitFor({state:'hidden'});
 await inspector.getByText('EPSG:3395',{exact:true}).waitFor();
 await page.locator('.authorization-duration').waitFor({state:'hidden'});
 assert.deepEqual(await readdir(resolve(root,'data/output')),[]);
 cases.push('Changing the reviewed EPSG clears the old authorization before any output exists');
 await authorize();
 await page.locator('.workflow-review-panel .execute-button').click();
 await outcome.locator('.outcome-step').first().waitFor({timeout:30000});
 await page.waitForFunction(()=>document.querySelector('.workflow-outcome-panel')?.textContent.includes('validated success'));
 const output=resolve(root,'data/output/projected.gpkg');
 const spatial=JSON.parse(execFileSync(resolve(repo,'.venv/bin/python'),['-c',
   'import geopandas as g, json, sys; f=g.read_file(sys.argv[1]).sort_values("id"); print(json.dumps([f.crs.to_epsg(),list(f.name),list(f.geometry.x),list(f.geometry.y)]))',
   output],{encoding:'utf8'}));
 assert.equal(spatial[0],3395);
 assert.deepEqual(spatial[1],['Alpha','Beta']);
 assert(Math.abs(spatial[2][1]-111319.490793)<0.001);
 assert(Math.abs(spatial[3][1]-110579.965222)<0.001);
 await outcome.getByRole('tab',{name:'Checks',exact:true}).click();
 await outcome.getByRole('heading',{name:'Validation passed',exact:true}).waitFor();
 await outcome.getByRole('region',{name:'Critic outcome assessment'}).getByText(/advisory/).first().waitFor();
 await page.getByRole('button',{name:'Close outcome'}).click();
 await operations.getByRole('button',{name:operationName}).click();
 await inspector.getByRole('heading',{name:'Validation passed',exact:true}).waitFor();
 await inspector.locator('.validation-check').filter({hasText:'Transformed coordinates verified'}).getByText('Passed',{exact:true}).waitFor();
 cases.push('Fresh authorization produces a verified GeoPackage and readable coordinate checks');
 await page.getByRole('button',{name:'Planner agent',exact:true}).click();
 await page.getByRole('button',{name:'New chat',exact:true}).click();
 await propose('Reproject missing-crs.gpkg to EPSG:3857 and save data/output/missing-crs-output.gpkg.');
 await authorize();
 await page.locator('.workflow-review-panel .execute-button').click();
 await page.locator('.workflow-runs-panel').getByRole('status').filter({hasText:'selected vector layer has no source CRS'}).waitFor({timeout:30000});
 assert.deepEqual(await readdir(resolve(root,'data/output')),['projected.gpkg']);
 cases.push('Missing source CRS yields a specific finding and no new output');
 assert.deepEqual(errors,[]);
 console.log(JSON.stringify({status:'PASS',cases,actual_backend:true,model_fixture_only:true,live_service_calls:0,page_errors:errors},null,2));
 }
}catch(error){console.error(error);console.error(JSON.stringify({cases,errors,calls:calls.slice(-15)},null,2));throw error;}
finally{if(browser)await browser.close();child?.kill();await new Promise(done=>frontend.close(done));await rm(root,{recursive:true,force:true});}
