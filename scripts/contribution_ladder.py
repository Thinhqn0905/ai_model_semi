from pathlib import Path
import numpy as np
import pandas as pd
from regenate.evaluation.stats import paired_ci

SOURCE = Path('dashboard_v3/data/runs/run4_v2_e1_peak100/results.csv')
OUT = Path('runs/r7_claims/ladder.csv')
SENS = Path('runs/r7_d022/summary.csv')
RUNGS = [('B1', 'B1p-OPT'), ('B1', 'B2'), ('B2', 'P0'),
         ('B1p-OPT', 'P0'), ('P0', 'ORACLE'), ('B1', 'P0')]
METRICS = ('net_kwh', 'peak_import_kw', 'TT_h')


def main():
    df = pd.read_csv(SOURCE)
    if df.duplicated(['instance_id', 'method']).any():
        raise ValueError('Duplicate instance/method pairs')
    rows = []
    for a, b in RUNGS:
        pair = df[df.method.isin([a, b])].set_index(['instance_id', 'method'])
        left, right = pair.xs(a, level='method'), pair.xs(b, level='method')
        if len(left) != 100 or set(left.index) != set(right.index):
            raise ValueError(f'Incomplete paired instances for {a}->{b}')
        right = right.loc[left.index]
        for metric in METRICS:
            x, y = left[metric].to_numpy(), right[metric].to_numpy()
            if not (np.isfinite(x).all() and np.isfinite(y).all()):
                raise ValueError(f'Nonfinite {metric} for {a}->{b}')
            r = paired_ci(x, y)
            rows.append(dict(comparison=f'{a}->{b}', baseline=a, comparator=b,
                             metric=metric, unit={'net_kwh':'kWh', 'peak_import_kw':'kW', 'TT_h':'h'}[metric],
                             n=r['n'], mean=r['mean'], ci95_low=r['lo'], ci95_high=r['hi'],
                             boundary='SIM_DATA_PROFILE', source=str(SOURCE),
                             sensitivity_15min_conserving=np.nan, sensitivity_1min=np.nan,
                             sensitivity_n=np.nan, sensitivity_source='NOT_VERIFIED'))
    out = pd.DataFrame(rows)
    if SENS.exists():
        sensitivity = pd.read_csv(SENS)
        for scenario in ('15min_conserving', '1min'):
            for metric, kind in [('net_kwh', 'paired_net_kwh'), ('peak_import_kw', 'paired_peak_kw')]:
                subset = sensitivity[(sensitivity.setting == scenario) & (sensitivity.kind == kind)
                                     & (sensitivity.campaign == 'run4_v2_e1_peak_b')]
                for _, item in subset.iterrows():
                    comparison = item['label'].replace(' ', '')
                    mask = out.comparison.eq(comparison) & out.metric.eq(metric)
                    for suffix, source in [('', 'mean'), ('_ci95_low', 'lo'), ('_ci95_high', 'hi'), ('_n', 'n')]:
                        out.loc[mask, f'sensitivity_{scenario}{suffix}'] = item[source]
                    out.loc[mask, 'sensitivity_source'] = str(SENS)
    else:
        values = {'B1->P0': (2.872, 2.441), 'B2->P0': (0.166, -0.173),
                  'B1p-OPT->P0': (0.932, 1.287)}
        for comparison, (conserving, minute) in values.items():
            mask = out.comparison.eq(comparison) & out.metric.eq('net_kwh')
            out.loc[mask, ['sensitivity_15min_conserving', 'sensitivity_1min', 'sensitivity_n']] = [conserving, minute, 50]
            out.loc[mask, 'sensitivity_source'] = 'DERIVED SIM_DATA_PROFILE: reports/run4/lead_verification_2026-11-30.md'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    for comparison, expected in [('B1->P0', 3.077), ('B2->P0', 0.160)]:
        actual = out.loc[out.comparison.eq(comparison) & out.metric.eq('net_kwh'), 'mean'].iloc[0]
        if abs(actual - expected) > 0.001:
            raise ValueError(f'{comparison}: {actual} != {expected}')
    print(f'Wrote {OUT}; n=100 paired; boundary SIM_DATA_PROFILE; archived means verified')


if __name__ == '__main__':
    main()
