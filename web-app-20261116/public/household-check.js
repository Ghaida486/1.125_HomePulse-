export async function loadSnapshot(fetcher, validate) {
  for (const [path, fallback] of [['assets/homepulse-data.json',false],['assets/homepulse-fallback.json',true]]) {
    try { const response=await fetcher(path); if(!response.ok)throw new Error('Snapshot unavailable');
      return {data:validate(await response.json()),fallback};
    } catch(error) { if(fallback)throw error; }
  }
}
export function renderHouseholdCheck(container, evidence, kind) {
  const row=evidence.household_groups.find(x=>x.group==='home_type'&&x.value===String(kind)&&x.method==='Seasonal household estimate');
  const baseline=evidence.household_groups.find(x=>x.group==='home_type'&&x.value===String(kind)&&x.method==='Regional median');
  container.replaceChildren();
  if(!row)return;
  const title=document.createElement('strong'); title.textContent='How far can a home estimate miss?';
  const detail=document.createElement('p');
  detail.textContent=`In the historical annual check, ${row.n.toLocaleString()} U.S. homes of this type had an average absolute error of ${Math.round(row.mae_kwh).toLocaleString()} kWh/year. A simple regional-median estimate had ${Math.round(baseline.mae_kwh).toLocaleString()} kWh/year error.`;
  const limit=document.createElement('p');
  limit.textContent='This is a national, annual diagnostic for this home type—not a tested monthly error range for your home. Individual errors vary. Monthly household accuracy remains unestablished.';
  container.append(title,detail,limit);
}
