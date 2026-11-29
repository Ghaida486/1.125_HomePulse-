import assert from 'node:assert/strict';
const base=process.argv[2]||'http://127.0.0.1:8787';
let checks=0;
async function call(path,opts={}){const r=await fetch(base+path,{...opts,signal:AbortSignal.timeout(20000)});const text=await r.text();return [r,text?JSON.parse(text):null];}
const [o,options]=await call('/api/v1/options');assert.equal(o.status,200);assert.equal(Object.keys(options.states).length,51);checks++;
const input={state:'MA',month:options.months.at(-1),home_type:5,area_sqft:1000};
const [g,get]=await call('/api/v1/estimate?'+new URLSearchParams(input));assert.equal(g.status,200);assert.ok(get.estimate.monthly_kwh>0);assert.equal(get.provenance.monthly_household_accuracy_validated,false);checks++;
const [p,post]=await call('/api/v1/estimate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)});assert.equal(p.status,200);assert.equal(post.estimate.monthly_kwh,get.estimate.monthly_kwh);checks++;
const [c]=await call('/api/v1/estimate',{method:'OPTIONS',headers:{Origin:'https://example.com','Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'}});assert.equal(c.status,204);assert.equal(c.headers.get('access-control-allow-origin'),'*');assert.equal(g.headers.get('access-control-allow-origin'),'*');checks++;
const [bad,b]=await call('/api/v1/estimate?'+new URLSearchParams({...input,month:'2099-01'}));assert.equal(bad.status,422);assert.equal(b.error.code,'unsupported_month');checks++;
const [unknown]=await call('/api/v1/missing');assert.equal(unknown.status,404);checks++;
const [h,health]=await call('/api/v1/health');assert.equal(h.status,200);assert.ok(['ok','degraded'].includes(health.status));checks++;
const [s,spec]=await call('/api/openapi.json');assert.equal(s.status,200);assert.equal(spec.openapi,'3.1.0');checks++;
for(const path of ['/','/developers.html','/model.js']){const r=await fetch(base+path);assert.equal(r.status,200);const t=await r.text();assert.ok(t.length>100);checks++;}
console.log(JSON.stringify({origin:base,passed:checks,estimate_kwh:get.estimate.monthly_kwh,snapshot:get.provenance.snapshot_date,source:get.provenance.snapshot_source},null,2));
