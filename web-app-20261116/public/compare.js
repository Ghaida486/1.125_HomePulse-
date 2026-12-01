import {mountHomePhoto, renderHomeReference} from './home-photo.js';
import {estimate} from './model.js';
import {renderHouseholdCheck} from './household-check.js';
const $=id=>document.getElementById(id);
const number=x=>Math.round(x).toLocaleString('en-US');

export function compareProfiles(data, month, a, b) {
  const calculate=p=>{try{return {result:estimate(data,p.state,month,p.kind,p.area)}}catch(e){return {error:e.message}}};
  const first=calculate(a),second=calculate(b);
  return {a:first,b:second,difference_kwh:first.result&&second.result?second.result.estimate_kwh-first.result.estimate_kwh:null};
}
export function supportComparison(result) {
  if(!result.a.result||!result.b.result)return null;
  const a=result.a.result,b=result.b.result;
  return {same_geography:a.level===b.level&&a.geography===b.geography,home_a_geography:a.geography,home_b_geography:b.geography};
}
export function comparisonReport(data, month, result) {
  if(!result.a.result||!result.b.result)throw new Error('Both profiles need supported estimates.');
  return {project:'HomePulse',purpose:'Monthly planning comparison; not measured consumption or guaranteed savings',
    month,snapshot_date:data.snapshot_date,source_db_sha256:data.source_db_sha256,
    method:data.metadata.forecast_method,latest_observation:data.metadata.latest_eia_observation,
    home_a:result.a.result,home_b:result.b.result,difference_b_minus_a_kwh:result.difference_kwh,
    survey_comparability:supportComparison(result),
    limitations:['Annual survey factors are assumed to apply month to month.',
      'Monthly household prediction errors, intervals and uncertainty in the difference have not been validated.',
      ...(!supportComparison(result).same_geography?['Profiles use different survey geographies; the difference is not an isolated effect of home size or type.']:[]),
      'Homes within the same type and size band share a factor; exact size is not continuously modelled.']};
}

export function setupComparison(data,evidence,chart) {
  const month=$('compare-month');
  data.metadata.estimate_months.forEach(m=>month.add(new Option(new Date(m+'-15T12:00:00').toLocaleDateString('en-US',{month:'long',year:'numeric'}),m)));
  month.value=data.metadata.estimate_months.at(-1);
  const photos={};
  for(const id of ['a','b']){
    const card=document.createElement('article');card.className='panel comparison-home';
    card.innerHTML=`<div class="compare-card-heading"><div><p class="eyebrow">HOME ${id.toUpperCase()}</p><h2>${id==='a'?'Your first option':'Your second option'}</h2></div><div class="compare-home-art" id="${id}-art" aria-hidden="true"></div></div><label>State or district<select id="${id}-state"></select></label><div id="${id}-photo"></div><label>Home type<select id="${id}-kind"></select></label><p class="field-help">Apartment counts describe the building, not the number of bedrooms.</p><label>Your unit’s floor area (sq ft)<input id="${id}-area" type="number" min="200" max="15000" step="1" value="${id==='a'?1000:1800}"></label><p class="compare-value" id="${id}-value" aria-live="polite"></p><p id="${id}-profile" class="compare-profile-summary"></p><p id="${id}-support"></p><p class="field-help" id="${id}-match"></p><details><summary>Annual accuracy evidence</summary><div id="${id}-evidence" class="household-check"></div></details>`;
    $('compare-profiles').append(card);
    photos[id]=mountHomePhoto($(id+'-photo'),{label:'Home '+id.toUpperCase(),onConfirm:kind=>{$(id+'-kind').value=String(kind);update()},onChange:photo=>renderHomeReference($(id+'-art'),Number($(id+'-kind').value),photo,'Home '+id.toUpperCase())});
    Object.entries(data.states).sort((a,b)=>a[1].name.localeCompare(b[1].name)).forEach(([key,info])=>$(id+'-state').add(new Option(info.name,key)));
    Object.entries(data.home_types).forEach(([key,label])=>$(id+'-kind').add(new Option(label,key)));
    $(id+'-state').value='MA';$(id+'-kind').value='5';
    for(const field of ['state','kind','area'])$(id+'-'+field).addEventListener('change',update);
    $(id+'-area').addEventListener('input',update);
  }
  let current;
  function profile(id){return {state:$(id+'-state').value,kind:Number($(id+'-kind').value),area:Number($(id+'-area').value)}}
  function update(){
    current=compareProfiles(data,month.value,profile('a'),profile('b'));
    $('compare-period').textContent=`${month.selectedOptions[0].textContent} · Data snapshot: ${data.snapshot_date} · HomePulse planning comparison`; 
    for(const id of ['a','b']){
      const r=current[id].result;
      const selected=profile(id);renderHomeReference($(id+'-art'),selected.kind,photos[id].get(),'Home '+id.toUpperCase());
      $(id+'-profile').textContent=`${data.states[selected.state].name} · ${data.home_types[selected.kind]} · ${number(selected.area)} sq ft`; 
      $(id+'-area').removeAttribute('aria-invalid');
      $(id+'-value').textContent=r?`${number(r.estimate_kwh)} kWh / month`:'Estimate unavailable';
      $(id+'-support').textContent=r?`${r.geography} comparison · ${r.sample_n} survey homes · effective count ${r.effective_n.toFixed(1)}`:current[id].error;
      $(id+'-match').textContent=r?`Size band: ${r.size_band}. `+r.matching_attempts.map(x=>`${x.geography}: ${x.sample_n} homes (${x.decision==='selected'?'used':'too little support'})`).join('; '):'';
      if(r)renderHouseholdCheck($(id+'-evidence'),evidence,r.kind);else $(id+'-evidence').replaceChildren();
      if(!Number.isFinite(profile(id).area)||profile(id).area<200||profile(id).area>15000)$(id+'-area').setAttribute('aria-invalid','true');
    }
    const valid=current.difference_kwh!==null;
    $('compare-download').disabled=!valid;$('compare-print').disabled=!valid;
    $('compare-difference').textContent=valid?(Math.abs(current.difference_kwh)<.5?'The two profiles have the same planning estimate.':`Home B is estimated at ${number(Math.abs(current.difference_kwh))} kWh ${current.difference_kwh>=0?'more':'less'} than Home A for this month.`):'Choose two supported profiles to compare. No difference is calculated when either estimate is unavailable.';
    const support=supportComparison(current);
    $('compare-support-note').textContent=support&&!support.same_geography?`These profiles use different survey groups: ${support.home_a_geography} and ${support.home_b_geography}. The difference is an approximate planning comparison, not the measured effect of changing home size.`:'';
    chart('two-homes-chart',valid?[{type:'bar',x:['Home A','Home B'],y:[current.a.result.estimate_kwh,current.b.result.estimate_kwh],text:[number(current.a.result.estimate_kwh),number(current.b.result.estimate_kwh)],textposition:'outside',cliponaxis:false,marker:{color:['#82b6ff','#69e7c0']},hovertemplate:'%{x}: %{y:,.0f} kWh<extra></extra>'}]:[],{showlegend:false,margin:{t:40,b:45,l:60,r:30},yaxis:{title:'Estimated monthly kWh',gridcolor:'#29384a',rangemode:'tozero'}});
  }
  month.addEventListener('change',update);
  $('compare-download').addEventListener('click',()=>{
    const report=comparisonReport(data,month.value,current),link=document.createElement('a');
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
    link.href=url;link.download=`HomePulse-two-homes-${month.value}.json`;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  $('compare-print').addEventListener('click',()=>{if(current && current.difference_kwh!==null)window.print()});
  update();
  return {
    setHomeA(profile,selectedMonth,photo=null){
      if(!data.metadata.estimate_months.includes(selectedMonth))throw new Error('Choose an available comparison month.');
      month.value=selectedMonth;
      $('a-state').value=profile.state;$('a-kind').value=String(profile.kind);$('a-area').value=String(profile.area);
      photos.a.set(photo);
      update();
    }
  };
}

