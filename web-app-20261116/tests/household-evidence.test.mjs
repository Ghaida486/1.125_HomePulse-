import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {annualEvidenceForType,loadAnnualEvidence,renderHouseholdCheck} from '../public/household-check.js';
import {validateSnapshot,estimate} from '../public/model.js';
const evidence=JSON.parse(fs.readFileSync(new URL('../public/assets/household-evaluation.json',import.meta.url)));
const snapshot=validateSnapshot(JSON.parse(fs.readFileSync(new URL('../public/assets/homepulse-data.json',import.meta.url))));
test('real evidence contains a matched baseline for all five home types',async()=>{
  assert.equal(await loadAnnualEvidence(async()=>({ok:true,json:async()=>evidence})),evidence);
  for(const kind of [1,2,3,4,5])assert(annualEvidenceForType(evidence,kind));
});
test('missing or corrupt evidence does not invalidate a usable forecast',async()=>{
  for(const fetcher of [async()=>({ok:false}),async()=>{throw Error('offline')},async()=>({ok:true,json:async()=>{throw Error('bad JSON')}}),async()=>({ok:true,json:async()=>({})})]){
    assert.equal(await loadAnnualEvidence(fetcher),null);
    assert(Number.isFinite(estimate(snapshot,'MA',snapshot.metadata.estimate_months.at(-1),5,1000).estimate_kwh));
  }
});
test('no partial, duplicated, nonfinite or mismatched-count evidence is shown',()=>{
  for(const value of [null,{}, {household_groups:[null]}, {household_groups:evidence.household_groups.filter(x=>x.method!=='Regional median')}])assert.equal(annualEvidenceForType(value,5),null);
  for(const mutation of [r=>r.mae_kwh=null,r=>r.mae_kwh=NaN,r=>r.mae_kwh=-1,r=>r.n=0,r=>r.n+=1]){
    const copy=structuredClone(evidence);mutation(copy.household_groups.find(x=>x.group==='home_type'&&x.value==='5'&&x.method==='Regional median'));
    assert.equal(annualEvidenceForType(copy,5),null);
  }
  const duplicate=structuredClone(evidence);duplicate.household_groups.push(duplicate.household_groups.find(x=>x.group==='home_type'&&x.value==='5'));
  assert.equal(annualEvidenceForType(duplicate,5),null);
});
test('unavailable evidence replaces stale displayed numbers with a clear notice',()=>{
  const original=globalThis.document;globalThis.document={createElement:()=>({textContent:''})};
  const container={children:[{textContent:'Old score'}],replaceChildren(){this.children=[]},append(...els){this.children.push(...els)}};
  try{
    renderHouseholdCheck(container,null,5);
    assert(container.children.some(x=>x.textContent.includes('temporarily unavailable')));
    assert(!container.children.some(x=>x.textContent.includes('Old score')));
    renderHouseholdCheck(container,evidence,5);
    assert(container.children.some(x=>x.textContent.includes('kWh/year')));
    assert(!container.children.some(x=>x.textContent.includes('temporarily unavailable')));
  }finally{globalThis.document=original;}
});
