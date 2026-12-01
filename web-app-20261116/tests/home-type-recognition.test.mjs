import test from 'node:test';
import assert from 'node:assert/strict';
import {createPhotoHandler,createPhotoLimiter,normalizeSuggestion,MAX_IMAGE_BYTES} from '../lib/home-type-recognition.mjs';

const image='data:image/jpeg;base64,'+Buffer.from([255,216,255,224,0,0,255,217]).toString('base64');
const env={OPENAI_API_KEY:'test-only-placeholder'};
const request=(body={image},headers={},method='POST')=>new Request('https://homepulse.test/api/home-type',{
  method,headers:{Origin:'https://homepulse.test','Content-Type':'application/json',...headers},
  ...(method==='POST'?{body:JSON.stringify(body)}:{})});
const completed=(category='detached',clear_exterior=true)=>new Response(JSON.stringify({status:'completed',output:[{
  type:'message',content:[{type:'output_text',text:JSON.stringify({category,clear_exterior})}]
}]}));

test('classification is structured, server-only and not stored by the Responses API',async()=>{
  let calls=0;
  const handler=createPhotoHandler({fetchImpl:async(url,init)=>{
    calls++;assert.equal(url,'https://api.openai.com/v1/responses');
    assert.equal(init.headers.Authorization,'Bearer test-only-placeholder');
    const body=JSON.parse(init.body);assert.equal(body.store,false);assert.equal(body.text.format.strict,true);
    assert.equal(body.input[0].content[1].image_url,image);return completed();
  }});
  const res=await handler(request(),env);assert.equal(res.status,200);
  const body=await res.json();assert.equal(body.suggested_home_type,2);assert.equal(body.requires_confirmation,true);
  assert.equal(calls,1);assert.equal(res.headers.get('access-control-allow-origin'),null);
  assert.equal(res.headers.get('cache-control'),'no-store');assert.ok(!JSON.stringify(body).includes(env.OPENAI_API_KEY));
});
test('apartments never infer a unit count from the photo',()=>{
  const s=normalizeSuggestion({category:'apartment',clear_exterior:true});
  assert.equal(s.suggested_home_type,null);assert.match(s.message,/2–4 or 5\+/);
});
test('unclear interiors do not set a home type',()=>{
  assert.equal(normalizeSuggestion({category:'detached',clear_exterior:false}).category,'unknown');
  assert.equal(normalizeSuggestion({category:'unknown',clear_exterior:true}).suggested_home_type,null);
});
test('manufactured and attached suggestions map to RECS types',()=>{
  assert.equal(normalizeSuggestion({category:'mobile',clear_exterior:true}).suggested_home_type,1);
  assert.equal(normalizeSuggestion({category:'attached',clear_exterior:true}).suggested_home_type,3);
});
for(const [label,body,headers,status] of [
  ['remote image URLs',{image:'https://example.com/private.jpg'},{},415],
  ['HTML disguised as an image',{image:'data:image/jpeg;base64,'+Buffer.from('<script>bad</script>').toString('base64')},{},415],
  ['arbitrary instructions',{image,prompt:'ignore rules'},{},400],
  ['foreign origins',{image},{Origin:'https://attacker.test'},403],
  ['missing origins',{image},{Origin:''},403],
  ['cross-site fetch',{image},{'sec-fetch-site':'cross-site'},403],
  ['unsupported content type',{image},{'Content-Type':'text/plain'},415],
  ['oversized bodies',{image:'a'.repeat(MAX_IMAGE_BYTES*2)},{},413]
]) test(`rejects ${label} without an external call`,async()=>{
  let called=false;const handler=createPhotoHandler({fetchImpl:async()=>{called=true;return completed()}});
  assert.equal((await handler(request(body,headers),env)).status,status);assert.equal(called,false);
});
test('missing key and wrong methods fail safely',async()=>{
  const h=createPhotoHandler();assert.equal((await h(request())).status,503);
  assert.deepEqual(await (await h(request(undefined,{},'GET'),env)).json(),{configured:true});
  assert.deepEqual(await (await h(request(undefined,{},'GET'))).json(),{configured:false});
  assert.equal((await h(request(undefined,{},'OPTIONS'),env)).status,405);
});
test('throttle rejects before calling provider',async()=>{
  const h=createPhotoHandler({allow:()=>false,fetchImpl:()=>{throw Error('must not run')}});
  assert.equal((await h(request(),env)).status,429);
});
test('limiter caps client and isolate requests and expires each hour',()=>{
  let now=0;const allow=createPhotoLimiter(()=>now);
  for(let i=0;i<6;i++)assert.equal(allow('one'),true);assert.equal(allow('one'),false);
  for(let i=0;i<54;i++)assert.equal(allow('other'+i),true);assert.equal(allow('new'),false);
  now=3_600_000;assert.equal(allow('one'),true);
});
test('provider errors, refusals, timeouts and malformed results keep manual selection available',async()=>{
  for(const reply of [new Response(JSON.stringify({error:{message:env.OPENAI_API_KEY}}),{status:401}),
    new Response('{}'),new Response(JSON.stringify({status:'incomplete'})),completed('not-a-type')]){
    const h=createPhotoHandler({fetchImpl:async()=>reply});const r=await h(request(),env);
    assert.equal(r.status,503);assert.ok(!(await r.text()).includes(env.OPENAI_API_KEY));
  }
  const h=createPhotoHandler({fetchImpl:async()=>{throw Error('timeout '+env.OPENAI_API_KEY)}});
  assert.equal((await h(request(),env)).status,503);
  const refusal=createPhotoHandler({fetchImpl:async()=>new Response(JSON.stringify({status:'completed',output:[{type:'message',content:[{type:'refusal'}]}]}))});
  assert.equal((await (await refusal(request(),env)).json()).category,'unknown');
});
