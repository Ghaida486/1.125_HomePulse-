"""Recalculate reported billing errors and check the public evidence summary.

Standard library only; no raw addresses, credentials, model training or network.
Use --write to rebuild the small anonymous aggregate summary after checks pass.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RALEIGH = ROOT / 'reports/raleigh-billing-evaluation-20261129'
RETEST = ROOT / 'reports/heating-monthly-20261129'
OUTPUT = ROOT / 'web-app-20261116/public/assets/monthly-evaluation.json'


def read_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def metrics(rows, column='predicted_kwh'):
    actual = [float(r['actual_kwh']) for r in rows]
    errors = [float(r[column]) - y for r, y in zip(rows, actual)]
    if not actual or not all(math.isfinite(x) for x in actual + errors):
        raise ValueError('Missing/nonfinite observations')
    mean = math.fsum(actual) / len(actual)
    sse = math.fsum(e * e for e in errors)
    sst = math.fsum((y - mean) ** 2 for y in actual)
    return dict(mae_kwh=math.fsum(abs(e) for e in errors)/len(errors),
                rmse_kwh=math.sqrt(sse/len(errors)),
                bias_kwh=math.fsum(errors)/len(errors), r2=1-sse/sst)


def require_close(actual, expected):
    for key, value in actual.items():
        if not math.isclose(value, float(expected[key]), rel_tol=1e-10, abs_tol=1e-7):
            raise ValueError(f'Metric mismatch: {key}')


def summary():
    rows = read_rows(RALEIGH / 'bill-comparisons.csv')
    reference = {r['bill_id']: r for r in rows}
    if len(reference) != len(rows) or len(rows) != 135 or len({r['household_id'] for r in rows}) != 27:
        raise ValueError('Billing coverage differs from the declared cohort')
    if {r['home_type'] for r in rows} != {'3'} or {r['state'] for r in rows} != {'NC'}:
        raise ValueError('Unexpected cohort geography/type')
    saved = json.loads((RALEIGH / 'metrics.json').read_text())
    require_close(metrics(rows), saved['homepulse'])
    require_close(metrics(rows, 'baseline_kwh'), saved['state_account_baseline'])
    variants = read_rows(RETEST / 'bill-comparisons.csv')
    scores = {r['method']: r for r in read_rows(RETEST / 'metrics.csv')}
    expected_methods = {'current', 'fuel_only', 'monthly_shape_only', 'fuel_and_shape'}
    if {r['method'] for r in variants} != expected_methods:
        raise ValueError('A research variant is missing')
    for method in expected_methods:
        group = [r for r in variants if r['method'] == method]
        if len(group) != len(reference) or {r['bill_id'] for r in group} != set(reference):
            raise ValueError('Variants must retain exactly the same bills')
        for row in group:
            original = reference[row['bill_id']]
            for field in ['household_id', 'period_start', 'period_end', 'home_type', 'state']:
                if row[field] != original[field]:
                    raise ValueError('Bill matching mismatch')
            if float(row['actual_kwh']) != float(original['actual_kwh']):
                raise ValueError('Actual outcomes changed')
        require_close(metrics(group), scores[method])
    require_close(metrics(rows), scores['current'])
    require_close(metrics(rows, 'baseline_kwh'), scores['state_account_baseline'])
    result = dict(schema_version=1, scope='Raleigh historical billing-period case study',
        state='NC', home_type=3, heating_fuel='natural gas', homes=27, bills=135,
        period_start='2013-01-02', period_end='2013-05-30',
        billing_days=sorted({int(r['billing_days']) for r in rows}),
        production_method=metrics(rows), state_account_baseline=metrics(rows, 'baseline_kwh'),
        research_variant={k: float(scores['fuel_and_shape'][k]) for k in ['mae_kwh','rmse_kwh','bias_kwh','r2']},
        research_deployed=False, independent_retest=False,
        monthly_accuracy_established=False, monthly_prediction_interval=None,
        source_url=saved['source_url'],
        limitations=['27 attached homes in one city; not an apartment-building validation.',
                     'Exact billing periods of 27–34 days, not calendar months.',
                     '2020 reference profiles applied retrospectively to 2013 bills.',
                     'Heating/monthly-shape experiment reused previously inspected outcomes.',
                     'Lower error than a baseline does not establish reliable individual monthly estimates.'])
    paths = [RALEIGH/'bill-comparisons.csv', RALEIGH/'metrics.json', RETEST/'bill-comparisons.csv', RETEST/'metrics.csv']
    result['source_sha256'] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    return result


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--write',action='store_true'); args=parser.parse_args()
    result=summary()
    if args.write:
        OUTPUT.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    elif json.loads(OUTPUT.read_text()) != result:
        raise SystemExit('Public household evidence does not match the verified reports; run with --write.')
    print('Verified 135 original bills, four variants on the same 135 bills, baseline metrics and public aggregate evidence.')
