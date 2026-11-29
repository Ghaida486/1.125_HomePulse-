const $=id=>document.getElementById(id);
let lastUrl='';
async function showRequest(event){event?.preventDefault();$('run').disabled=true;$('result').hidden=true;$('status').textContent='Requesting estimate…';
  const input={state:$('state').value,month:$('month').value,home_type:Number($('home_type').value),area_sqft:Number($('area_sqft').value)};
  lastUrl=new URL('/api/v1/estimate',location.origin);lastUrl.search=new URLSearchParams(input).toString();lastUrl=lastUrl.href;
  $('request-url').textContent=lastUrl;$('copy').disabled=false;$('open-result').href=lastUrl;$('open-result').hidden=false;
  $('code-example').textContent=`const response = await fetch(${JSON.stringify(location.origin+'/api/v1/estimate')}, {\n  method: 'POST',\n  headers: {'Content-Type': 'application/json'},\n  body: JSON.stringify(${JSON.stringify(input,null,2)})\n});\nconst result = await response.json();\nif (!response.ok) throw new Error(result.error.message);\nconsole.log(result.estimate.monthly_kwh);`;
  try{const response=await fetch(lastUrl);const body=await response.json();$('response').textContent=JSON.stringify(body,null,2);$('status').textContent=`HTTP ${response.status} · ${response.ok?'Estimate returned':body.error?.message||'Request failed'}`;
    if(response.ok){$('estimate').textContent=`${body.estimate.rounded_monthly_kwh.toLocaleString()} kWh / month`;$('support').textContent=`${body.support.geography} · ${body.support.sample_n} comparable survey homes · ${body.provenance.snapshot_source} snapshot`;$('result').hidden=false;}
  }catch{$('status').textContent='The API could not be reached. Please try again.';$('response').textContent='No estimate returned.';}finally{$('run').disabled=false;}}
$('api-form').addEventListener('submit',showRequest);
$('copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(lastUrl);$('status').textContent='Request URL copied.';}catch{$('status').textContent='Select and copy the request URL above.';}});
try{const response=await fetch('/api/v1/options');if(!response.ok)throw Error();const options=await response.json();
  Object.entries(options.states).sort((a,b)=>a[1].name.localeCompare(b[1].name)).forEach(([id,value])=>$('state').add(new Option(value.name,id)));
  options.months.forEach(m=>$('month').add(new Option(m,m)));
  Object.entries(options.home_types).forEach(([id,value])=>$('home_type').add(new Option(value,id)));
  $('state').value='MA';$('month').value=options.months.at(-1);$('home_type').value='5';$('run').disabled=false;$('status').textContent='Ready. Send a request to see the real API response.';
}catch{$('status').textContent='Available data could not be loaded. The API may be temporarily unavailable.';}
