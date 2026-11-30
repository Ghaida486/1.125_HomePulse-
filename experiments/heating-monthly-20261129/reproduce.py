"""Replay the frozen experiment from portable, anonymous inputs.

PYTHONPATH=src python experiments/heating-monthly-20261129/reproduce.py \
  --recs /path/to/recs2020_public_v7.csv --out /tmp/homepulse-replay
No local SQLite database, private unit mapping, API key or model training needed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from experiment import enrich_profiles, predict_variants, FIELDS
from homepulse.monthly import SIZE_EDGES, SIZE_LABELS, STATES
from homepulse.refresh import read_workbook, validate_observations
from homepulse.billing_evaluation import bill_metrics

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'reports/heating-monthly-20261129'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--recs',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():
        raise SystemExit('Choose a new output directory; frozen results must not be overwritten.')
    receipt=json.loads((REPORT/'inputs-receipt.json').read_text())
    original=[v for k,v in receipt['inputs_sha256'].items() if Path(k).name=='recs2020_public_v7.csv']
    if len(original)!=1 or hashlib.sha256(args.recs.read_bytes()).hexdigest()!=original[0]:
        raise ValueError('Use the exact documented RECS 2020 v7 source.')
    shapes=ROOT/'data/sources/recs-monthly-2020'
    for entry in json.loads((shapes/'source-manifest.json').read_text()):
        if hashlib.sha256((shapes/entry['file']).read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Monthly source hash mismatch')
    raw=pd.read_csv(args.recs,usecols=['DOEID','state_postal','REGIONC','TYPEHUQ',
        'TOTSQFT_EN','NWEIGHT','KWH','SOLAR','FUELHEAT','KWHSPH','KWHCOL'])
    profiles=raw.loc[raw.SOLAR.ne(1),['DOEID','state_postal','REGIONC','TYPEHUQ',
        'TOTSQFT_EN','NWEIGHT','KWH','SOLAR']].rename(columns={'DOEID':'survey_id',
        'state_postal':'state','REGIONC':'region','TYPEHUQ':'home_type',
        'TOTSQFT_EN':'area_sqft','NWEIGHT':'weight','KWH':'kwh','SOLAR':'solar_code'})
    if len(raw)!=18496 or len(profiles)!=17851:
        raise ValueError('Unexpected source/reference cohort')
    profiles['region']=profiles.region.str.title()
    profiles['size_band']=pd.cut(profiles.area_sqft,bins=SIZE_EDGES,labels=SIZE_LABELS,right=False).astype(str)
    reference=enrich_profiles(profiles,raw)
    requests=pd.read_csv(REPORT/'home-date-fuel-inputs.csv')
    if set(requests.columns)!=FIELDS:
        raise ValueError('Prediction inputs contain unexpected fields')
    observations=validate_observations(read_workbook(ROOT/'data/sources/eia_monthly_state_sales.xlsx'),STATES)
    predictions,parts,curves,_=predict_variants(requests,observations,reference,shapes)
    args.out.mkdir(parents=True)
    predictions.to_csv(args.out/'predictions-before-labels.csv',index=False)
    # Actual values are joined only after every prediction has been calculated.
    # This is a reproducibility replay of inspected data, not new validation.
    expected=pd.read_csv(REPORT/'bill-comparisons.csv')
    joined=predictions.merge(expected[['bill_id','method','actual_kwh','predicted_kwh']],
        on=['bill_id','method'],validate='one_to_one',suffixes=('','_saved'))
    if len(joined)!=540:
        raise ValueError('Replay did not retain all four variants and 135 bills')
    np.testing.assert_allclose(joined.predicted_kwh,joined.predicted_kwh_saved,rtol=1e-10,atol=1e-7)
    scores=[]
    for method,group in joined.groupby('method'):
        scores.append(dict(method=method,**bill_metrics(group, "predicted_kwh")))
    pd.DataFrame(scores).to_csv(args.out/'metrics.csv',index=False)
    (args.out/'verification.json').write_text(json.dumps(dict(predictions_reproduced=540,
        households=27,bills=135,independent_validation=False,production_changed=False),indent=2)+'\n')
    print('Reproduced 540 frozen predictions from anonymous requests and public reference sources.')


if __name__=='__main__':
    main()
