export async function loadSnapshot(fetcher, validate) {
  for (const [path, fallback] of [['assets/homepulse-data.json',false],['assets/homepulse-fallback.json',true]]) {
    try { const response=await fetcher(path); if(!response.ok)throw new Error('Snapshot unavailable');
      return {data:validate(await response.json()),fallback};
    } catch(error) { if(fallback)throw error; }
  }
}
// Supporting evaluation must never take down an otherwise valid planning snapshot.
// Fail closed on evidence: unavailable numbers are not replaced with zeros.
export function annualEvidenceForType(evidence, kind) {
  if (!Array.isArray(evidence?.household_groups)) return null;
  const rows=evidence.household_groups.filter(x=>x?.group==='home_type'&&x.value===String(kind));
  const models=rows.filter(x=>x.method==='Seasonal household estimate');
  const baselines=rows.filter(x=>x.method==='Regional median');
  if(models.length!==1||baselines.length!==1)return null;
  const [row]=models,[baseline]=baselines;
  if (![row,baseline].every(x=>Number.isInteger(x.n)&&x.n>0&&Number.isFinite(x.mae_kwh)&&x.mae_kwh>=0)||row.n!==baseline.n)return null;
  return {row,baseline};
}
export async function loadAnnualEvidence(fetcher) {
  try {
    const response=await fetcher('assets/household-evaluation.json');
    if(!response.ok)return null;
    const evidence=await response.json();
    return [1,2,3,4,5].every(kind=>annualEvidenceForType(evidence,kind))?evidence:null;
  } catch { return null; }
}
export function renderHouseholdCheck(container, evidence, kind) {
  const pair=annualEvidenceForType(evidence,kind);
  container.replaceChildren();
  const title=document.createElement('strong'); title.textContent='How far can a home estimate miss?';
  if(!pair){
    const notice=document.createElement('p');
    notice.textContent='Annual error evidence is temporarily unavailable. The planning estimate still uses the checked data snapshot; do not interpret it as a validated monthly prediction. Please reload to retry the evidence.';
    container.append(title,notice);return;
  }
  const {row,baseline}=pair;
  const detail=document.createElement('p');
  detail.textContent=`In the historical annual check, ${row.n.toLocaleString()} U.S. homes of this type had an average absolute error of ${Math.round(row.mae_kwh).toLocaleString()} kWh/year. A simple regional-median estimate had ${Math.round(baseline.mae_kwh).toLocaleString()} kWh/year error.`;
  const limit=document.createElement('p');
  limit.textContent='This is a national, annual diagnostic for this home type—not a tested monthly error range for your home. Individual errors vary. Monthly household accuracy remains unestablished.';
  container.append(title,detail,limit);
}
