"""Run fixed household variants without touching production artifacts."""
import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from experiment import enrich_profiles, predict_variants, FIELDS, VARIANTS
from homepulse.billing_evaluation import bill_metrics

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def production_hashes():
    paths = [ROOT/'app.py', ROOT/'data/homepulse_monthly.sqlite']
    paths += sorted((ROOT/'src/homepulse').glob('*.py'))
    for folder in ['app', 'lib', 'public']:
        paths += sorted(p for p in (ROOT/'web-app-20261116'/folder).rglob('*')
                        if p.is_file() and '.DS_Store' not in str(p))
    return {str(p.relative_to(ROOT)): sha(p) for p in paths}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--recs', required=True, type=Path)
    parser.add_argument('--out', type=Path, default=ROOT/'reports/heating-monthly-20261129')
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    if (out/'metrics.csv').exists():
        raise SystemExit('Results already exist. Do not overwrite a scored experiment.')
    before = production_hashes()
    with sqlite3.connect(f'file:{ROOT}/data/homepulse_monthly.sqlite?mode=ro', uri=True) as con:
        profiles = pd.read_sql('select * from profiles', con)
        obs = pd.read_sql('select * from monthly_observations', con)
    raw = pd.read_csv(args.recs, usecols=['DOEID', 'FUELHEAT', 'KWHSPH', 'KWHCOL', 'KWH'])
    reference = enrich_profiles(profiles, raw)
    periods = ROOT/'data/external-monthly/raleigh-run-20261129/private-periods.csv'
    req = pd.read_csv(periods).drop(columns=['source_sheet', 'source_row'])
    req['heating_fuel'] = 1  # DOE field report Table 2: natural gas in both developments.
    assert set(req.columns) == FIELDS and len(req) == 135 and req.household_id.nunique() == 27
    sources = ROOT/'data/external-monthly/source-review/eia-monthly-shapes-20261129'
    source_files = [args.recs, periods, HERE/'PROTOCOL.md', HERE/'experiment.py',
                    HERE/'run_experiment.py', ROOT/'data/homepulse_monthly.sqlite']
    source_files += sorted(sources.glob('*.xlsx'))
    inputs_manifest = dict(created_utc=datetime.now(timezone.utc).isoformat(),
        development_retest=True, household_count=27, bill_count=135,
        inputs_sha256={str(p): sha(p) for p in source_files}, production_before=before)
    (out/'inputs-receipt.json').write_text(json.dumps(inputs_manifest, indent=2)+'\n')
    req.to_csv(out/'home-date-fuel-inputs.csv', index=False)
    pred, parts, curves, original = predict_variants(req, obs, reference, sources)
    pred.to_csv(out/'predictions-before-labels.csv', index=False)
    parts.to_csv(out/'monthly-contributions.csv', index=False)
    (out/'monthly-shapes.json').write_text(json.dumps(curves, indent=2)+'\n')
    support = pred.drop_duplicates(['household_id', 'method'])
    support.drop(columns=['bill_id', 'period_start', 'period_end', 'predicted_kwh']).to_csv(
        out/'survey-support.csv', index=False)
    receipt = dict(frozen_utc=datetime.now(timezone.utc).isoformat(),
        prediction_sha256=sha(out/'predictions-before-labels.csv'),
        inputs_receipt_sha256=sha(out/'inputs-receipt.json'), actuals_loaded=False,
        note='Freezing this run does not erase earlier inspection of the Raleigh outcomes.')
    (out/'prediction-freeze.json').write_text(json.dumps(receipt, indent=2)+'\n')

    # ONLY NOW attach outcomes. They were already inspected in the previous study.
    label_path = ROOT/'reports/raleigh-billing-evaluation-20261129/bill-comparisons.csv'
    actual = pd.read_csv(label_path)
    comparison = pred.merge(actual[['bill_id', 'actual_kwh', 'baseline_kwh', 'development']],
                            on='bill_id', validate='many_to_one')
    old = actual.set_index('bill_id').predicted_kwh
    ctrl = pred[pred.method.eq('current')].set_index('bill_id').predicted_kwh
    np.testing.assert_allclose(ctrl, old.loc[ctrl.index], rtol=1e-12)
    covered = comparison.pivot(index='bill_id', columns='method', values='status')
    common_ids = covered.index[covered.eq('supported').all(axis=1)]
    metrics, groups = [], []
    baseline = actual.loc[actual.bill_id.isin(common_ids)].copy()
    metrics.append(dict(method='state_account_baseline', coverage_bills=len(actual),
                        **bill_metrics(baseline, 'baseline_kwh')))
    for method in VARIANTS:
        full = comparison[comparison.method.eq(method)]
        g = full[full.bill_id.isin(common_ids)]
        metrics.append(dict(method=method, coverage_bills=int(full.status.eq('supported').sum()),
                            **bill_metrics(g, 'predicted_kwh')))
        for group in ['household_id', 'period_start', 'development', 'support_geography']:
            for value, frame in g.groupby(group):
                groups.append(dict(method=method, group=group, value=value,
                                   **bill_metrics(frame, 'predicted_kwh')))
    metric = pd.DataFrame(metrics)
    current = metric.set_index('method').loc['current']
    metric['mae_improvement_pct'] = 100*(1-metric.mae_kwh/current.mae_kwh)
    metric['promising_in_this_retest'] = ((metric.mae_kwh < current.mae_kwh) &
                                        (metric.rmse_kwh <= current.rmse_kwh))
    metric.to_csv(out/'metrics.csv', index=False)
    pd.DataFrame(groups).to_csv(out/'group-errors.csv', index=False)
    comparison['error_kwh'] = comparison.predicted_kwh-comparison.actual_kwh
    comparison['absolute_error_kwh'] = comparison.error_kwh.abs()
    comparison.to_csv(out/'bill-comparisons.csv', index=False)
    after = production_hashes()
    assert before == after, 'Production files changed during the experiment.'
    check = dict(production_unchanged=True, production_files_checked=len(before),
        same_135_bills=bool(len(common_ids) == 135), same_27_homes=True,
        original_predictions_reproduced=True, labels_sha256=sha(label_path),
        control_metrics_reproduced=bool(np.isclose(current.r2, -0.6085231586326252)),
        no_outlier_removal=True, no_training_on_raleigh_labels=True,
        is_new_independent_validation=False)
    (out/'verification.json').write_text(json.dumps(check, indent=2)+'\n')
    print(metric[['method','coverage_bills','mae_kwh','rmse_kwh','bias_kwh','r2',
                  'mae_improvement_pct']].round(4).to_string(index=False))


if __name__ == '__main__':
    main()
