"""Isolated four-way household experiment. Never imported by the production app."""
from pathlib import Path
import calendar
import json
import numpy as np
import pandas as pd
import openpyxl

from homepulse.monthly import size_band, STATES
from homepulse.peer_matching import effective_sample_size, ProfileSupportError
from homepulse.billing_evaluation import billing_segments, freeze_bill_predictions

VARIANTS = {
    'current': (False, False),
    'fuel_only': (True, False),
    'monthly_shape_only': (False, True),
    'fuel_and_shape': (True, True),
}
FIELDS = {'bill_id', 'household_id', 'state', 'home_type', 'area_sqft',
          'period_start', 'period_end', 'heating_fuel'}
COMPONENTS = ['kwh', 'heating_kwh', 'cooling_kwh', 'other_kwh']


def enrich_profiles(profiles, recs):
    required = ['DOEID', 'FUELHEAT', 'KWHSPH', 'KWHCOL', 'KWH']
    if recs.DOEID.duplicated().any():
        raise ValueError('Duplicate RECS IDs.')
    p = profiles.merge(recs[required], left_on='survey_id', right_on='DOEID',
                       how='left', validate='one_to_one')
    if p[required].isna().any().any() or len(p) != len(profiles):
        raise ValueError('Incomplete RECS reference join.')
    np.testing.assert_allclose(p.kwh, p.KWH, rtol=1e-12)
    p = p.rename(columns={'FUELHEAT': 'heating_fuel', 'KWHSPH': 'heating_kwh',
                          'KWHCOL': 'cooling_kwh'})
    p['other_kwh'] = p.kwh - p.heating_kwh - p.cooling_kwh
    if not np.isfinite(p[COMPONENTS]).all().all() or (p[COMPONENTS] < 0).any().any():
        raise ValueError('Invalid annual reference end-use totals; do not clip.')
    return p


def component_means(frame):
    return {c: float(np.average(frame[c], weights=frame.weight)) for c in COMPONENTS}


class ReferenceMatcher:
    def __init__(self, profiles):
        self.profiles = profiles
        self.cache = {}

    def match(self, state, home_type, area, fuel=None):
        band = size_band(area)
        key = state, home_type, band, fuel
        if key in self.cache:
            return self.cache[key]
        region = STATES[state]['region']
        p = self.profiles
        scopes = [('State', state, p[p.state.eq(state)]),
                  ('Region', region, p[p.region.eq(region)]),
                  ('United States', 'United States', p)]
        attempts = []
        for level, geography, ref in scopes:
            peers = ref[ref.home_type.eq(home_type) & ref.size_band.eq(band)]
            if fuel is not None:
                peers = peers[peers.heating_fuel.eq(fuel)]
            n, neff = len(peers), effective_sample_size(peers.weight)
            selected = n >= 50 and neff >= 30
            attempts.append(dict(level=level, geography=geography, n=n,
                                 effective_n=neff, selected=selected))
            if selected:
                group_mean, ref_mean = component_means(peers), component_means(ref)
                result = dict(level=level, geography=geography, n=n, effective_n=neff,
                    size_band=band, region=region, factor=group_mean['kwh']/ref_mean['kwh'],
                    group_mean=group_mean, reference_mean=ref_mean, attempts=attempts)
                self.cache[key] = result
                return result
        raise ProfileSupportError(attempts)


def published_curve(path, region, year):
    """Read the physical-unit table, reject suppression, then normalize."""
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book['physical units']
    # EIA file dimensions are A1:A1 although populated rows extend beyond A1.
    sheet.reset_dimensions()
    rows = list(sheet.values)
    book.close()
    if 'billion kWh' not in str(rows[2][2]):
        raise ValueError('Unexpected EIA table units.')
    if list(rows[3][3:15]) != list(calendar.month_name)[1:]:
        raise ValueError('Unexpected EIA month ordering.')
    by_label = {str(r[0]).strip(): r for r in rows if r and r[0] is not None}
    attempts = []
    for label in (region, 'All homes'):
        raw = list(by_label[label][3:15])
        numeric = [0. if v == '*' else v for v in raw]
        if len(numeric) != 12 or any(not isinstance(x, (int, float)) or
                                   not np.isfinite(x) or x < 0 for x in numeric):
            attempts.append(dict(geography=label, status='suppressed_or_missing'))
            continue
        values = np.asarray(numeric, float)
        if values.sum() <= 0:
            raise ValueError('Empty published seasonal curve.')
        # 2020 was a leap year; transfer daily intensities, then renormalize.
        values *= np.array([calendar.monthrange(year, m)[1] /
                            calendar.monthrange(2020, m)[1] for m in range(1, 13)])
        curve = values / values.sum()
        return curve, dict(file=Path(path).name, source_geography=label,
            requested_region=region, target_year=year, source_values=raw,
            rounded_zero_months=[i+1 for i, v in enumerate(raw) if v == '*'],
            rejected=attempts, month_fractions=curve.tolist())
    raise ValueError('No complete heating/cooling curve is available.')


def household_shape(means, heat, cool, year):
    days = np.array([calendar.monthrange(year, m)[1] for m in range(1, 13)], float)
    other = days / days.sum()
    shape = (means['heating_kwh']*heat + means['cooling_kwh']*cool +
             means['other_kwh']*other) / means['kwh']
    if not np.isfinite(shape).all() or (shape <= 0).any():
        raise ValueError('Nonpositive monthly household/reference shape.')
    np.testing.assert_allclose(shape.sum(), 1., atol=1e-10)
    return shape


def predict_variants(requests, observations, profiles, shapes_dir):
    """No actuals accepted. Reference outcomes are from different RECS households."""
    if set(requests.columns) != FIELDS or requests.isna().any().any():
        raise ValueError('Only complete home/date/fuel inputs are allowed, not labels.')
    allowed = {1, 2, 3, 5, 7, 99, -2}
    if not set(requests.heating_fuel).issubset(allowed):
        raise ValueError('Unknown heating-fuel code.')
    if requests.groupby('household_id').heating_fuel.nunique().gt(1).any():
        raise ValueError('Conflicting heating fuel for one household.')
    original, contributions = freeze_bill_predictions(
        requests.drop(columns='heating_fuel'), observations, profiles)
    bases = contributions.set_index(['bill_id', 'month']).month_account_kwh.to_dict()
    matcher, curves, audit, output, details = ReferenceMatcher(profiles), {}, [], [], []
    for r in requests.to_dict('records'):
        for method, (use_fuel, use_shape) in VARIANTS.items():
            row = dict(r, method=method, status='supported', predicted_kwh=0.)
            try:
                match = matcher.match(r['state'], int(r['home_type']), r['area_sqft'],
                                      int(r['heating_fuel']) if use_fuel else None)
            except ProfileSupportError as exc:
                output.append(dict(row, status='insufficient_support', predicted_kwh=None,
                                   matching_attempts=json.dumps(exc.attempts)))
                continue
            row.update(support_level=match['level'], support_geography=match['geography'],
                       support_n=match['n'], support_effective_n=match['effective_n'],
                       factor=match['factor'], matching_attempts=json.dumps(match['attempts']))
            parts = []
            for segment in billing_segments(r['period_start'], r['period_end']):
                month = pd.Timestamp(segment['month'])
                key = r['bill_id'], segment['month']
                if key not in bases:
                    row.update(status='missing_original_state_inputs', predicted_kwh=None)
                    break
                ratio = 1.
                if use_shape:
                    ckey = match['region'], month.year
                    if ckey not in curves:
                        heat, ha = published_curve(shapes_dir /
                            'CE8.2.M.2020.TotalSpaceHeatingElectricityConsumption.xlsx', *ckey)
                        cool, ca = published_curve(shapes_dir /
                            'CE8.3.M.2020.TotalSpaceCoolingElectricityConsumption.xlsx', *ckey)
                        curves[ckey] = heat, cool
                        audit.extend([ha, ca])
                    heat, cool = curves[ckey]
                    g = household_shape(match['group_mean'], heat, cool, month.year)
                    ref = household_shape(match['reference_mean'], heat, cool, month.year)
                    ratio = float(g[month.month-1]/ref[month.month-1])
                prediction = bases[key]*match['factor']*ratio
                row['predicted_kwh'] += prediction*segment['fraction']
                parts.append(dict(bill_id=r['bill_id'], household_id=r['household_id'],
                    method=method, **segment, account_kwh=bases[key], annual_factor=match['factor'],
                    seasonal_ratio=ratio, monthly_estimate_kwh=prediction,
                    bill_contribution_kwh=prediction*segment['fraction']))
            if row['status'] == 'supported':
                details.extend(parts)
            output.append(row)
    result = pd.DataFrame(output)
    # Re-implementing the control must reproduce the production implementation.
    a = result[result.method.eq('current')].set_index('bill_id')
    b = original.set_index('bill_id').loc[a.index]
    np.testing.assert_allclose(a.predicted_kwh, b.predicted_kwh, rtol=1e-12, equal_nan=True)
    return result, pd.DataFrame(details), audit, original
