import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createApiHandler} from '../lib/public-api.mjs';
import {estimate} from '../public/model.js';
const source=fs.readFileSync(new URL('../public/assets/homepulse-data.json',import.meta.url),'utf8');
const data=JSON.parse(source),spec=JSON.parse(fs.readFileSync(new URL('../public/openapi.json',import.meta.url)));
const handle=createApiHandler(source,source,spec);
const input={state:'MA',month:data.metadata.estimate_months.at(-1),home_type:5,area_sqft:900};
const get=(x=input,path='/api/v1/estimate')=>new Request('https://example.test'+path+'?'+new URLSearchParams(x));
const post=(x=input)=>new Request('https://example.test/api/v1/estimate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)});
async function failure(req,code,status=422,h=handle){const response=await h(req);assert.equal(response.status,status);const body=await response.json();assert.equal(body.error.code,code);assert.equal(body.estimate,undefined);}

test('GET and POST exactly match the website calculation and disclose provenance',async()=>{
  const expected=estimate(data,input.state,input.month,input.home_type,input.area_sqft);
  for(const request of [get(),post()]){const res=await handle(request);assert.equal(res.status,200);assert.equal(res.headers.get('Access-Control-Allow-Origin'),'*');const out=await res.json();
    assert.equal(out.estimate.monthly_kwh,expected.estimate_kwh);assert.equal(out.estimate.prediction_interval,null);
    assert.equal(out.provenance.monthly_household_accuracy_validated,false);assert.equal(out.provenance.forecast_method,'same_month_three_year_mean');
    assert.equal(out.support.sample_n,expected.sample_n);assert.deepEqual(out.input,input);assert.deepEqual(out.calculation,expected.calculation);assert(out.request_id);}
});
test('all supported state/type/band requests preserve website parity',async()=>{
  let count=0;const areas=[900,1200,1800,2200,3000,4000];
  for(const state of Object.keys(data.states))for(const home_type of [1,2,3,4,5])for(const area_sqft of areas){
    const x={...input,state,home_type,area_sqft},response=await handle(post(x));
    let expected;try{expected=estimate(data,state,x.month,home_type,area_sqft);}catch{assert.equal(response.status,422);continue;}
    assert.equal(response.status,200);assert.equal((await response.json()).estimate.monthly_kwh,expected.estimate_kwh);count++;
  }assert(count>1000);
});
test('options and health expose supported months and data freshness',async()=>{
  const options=await (await handle(get({},'/api/v1/options'))).json();assert.equal(Object.keys(options.states).length,51);assert.deepEqual(options.months,data.metadata.estimate_months);
  assert.equal((await (await handle(get({},'/api/v1/health'))).json()).status,'ok');
});
test('OpenAPI is returned and requires all four inputs',async()=>{const r=await handle(get({},'/api/openapi.json'));assert.equal(r.status,200);assert.deepEqual((await r.json()).components.schemas.EstimateInput.required,['state','month','home_type','area_sqft']);});
for(const [name,change,code]of [['state',{state:'ZZ'},'invalid_state'],['month',{month:'2099-01'},'unsupported_month'],['area',{area_sqft:1},'invalid_area'],['number as string',{area_sqft:'900'},'invalid_area'],['type',{home_type:6},'invalid_home_type'],['boolean',{home_type:true},'invalid_home_type'],['unknown field',{bill:200},'invalid_input']])
  test(`reject ${name}`,()=>failure(post({...input,...change}),code));
test('missing fields, null and arrays rejected',async()=>{for(const x of [{},null,[]])await failure(post(x),'invalid_input');});
test('duplicate GET inputs rejected',()=>failure(new Request(get().url+'&state=TX'),'invalid_input'));
test('unsupported survey groups return evidence without estimate',async()=>{const [key]=Object.entries(data.profiles).find(([,p])=>p.unavailable);const [state,kind,band]=key.split('|');const area=[900,1200,1800,2200,3000,4000][data.size_bands.indexOf(band)];const r=await handle(post({...input,state,home_type:Number(kind),area_sqft:area}));assert.equal(r.status,422);const b=await r.json();assert.equal(b.error.code,'insufficient_survey_support');assert(b.error.details.matching_attempts.length);assert(!b.estimate);});
test('malformed JSON rejected safely',()=>failure(new Request('https://example.test/api/v1/estimate',{method:'POST',headers:{'Content-Type':'application/json'},body:'{bad'}),'invalid_json',400));
test('wrong content type rejected',()=>failure(new Request('https://example.test/api/v1/estimate',{method:'POST',body:'hello'}),'unsupported_media_type',415));
test('oversize streamed body without length rejected',()=>failure(new Request('https://example.test/api/v1/estimate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({x:'x'.repeat(5000)})}),'request_too_large',413));
test('CORS preflight and method allow list',async()=>{const pre=await handle(new Request('https://example.test/api/v1/estimate',{method:'OPTIONS',headers:{Origin:'https://other-app.example'}}));assert.equal(pre.status,204);assert.equal(pre.headers.get('Access-Control-Allow-Origin'),'*');await failure(new Request('https://example.test/api/v1/options',{method:'POST'}),'method_not_allowed',405);});
test('unknown API routes produce JSON 404',()=>failure(get({},'/api/nope'),'not_found',404));
test('invalid active snapshot uses a labelled valid fallback',async()=>{const h=createApiHandler('{malformed',source,spec);const res=await h(post());assert.equal(res.status,200);assert.equal((await res.json()).provenance.snapshot_source,'fallback');assert.equal((await(await h(get({},'/api/v1/health'))).json()).status,'degraded');});
test('both invalid snapshots return 503 without an estimate',()=>failure(post(),'snapshot_unavailable',503,createApiHandler('{}','{}',spec)));
test('requests do not mutate shared data',async()=>{await handle(post());assert.equal(JSON.stringify(data),JSON.stringify(JSON.parse(source)));});
