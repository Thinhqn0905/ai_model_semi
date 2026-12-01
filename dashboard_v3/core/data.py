"""Read-only adapters over the allowlisted result files. Schemas are validated; nothing is fabricated.

Conventions
- `violations` in campaign results.csv = number of violating STEPS (+ deadline misses), not instances.
  Use `violation_summary()` to report both steps and instances.
- Paired statistics are computed on instances present for both methods (matched by instance_id).
"""
from functools import lru_cache
import numpy as np
import pandas as pd
import yaml
from core import paths

RESULT_COLS = {'instance_id', 'method', 'TT_h', 'violations', 'import_kwh', 'export_kwh', 'net_kwh', 'peak_import_kw',
               'direct_reuse_kwh', 'recoverable_kwh', 'boundary'}
SCHEDULE_COLS = {'instance_id', 'method', 'job_id', 'station', 'start_h', 'end_h'}
FACILITY_COLS = {'facility', 'month', 'method', 'md_kw', 'md_bg_kw', 'md_increment_kw', 'n_cells', 'boundary'}


class SchemaError(ValueError):
    pass


def _check(df, cols, name):
    missing = cols - set(df.columns)
    if missing:
        raise SchemaError(f'{name}: missing columns {sorted(missing)}')
    return df


@lru_cache(maxsize=None)
def results(cid):
    d = paths.campaign_dir(cid)
    return _check(pd.read_csv(d / 'results.csv'), RESULT_COLS, f'{cid}/results.csv')


@lru_cache(maxsize=None)
def schedules(cid):
    """Empty frame (not an error) when the campaign archived no schedules."""
    p = paths.campaign_dir(cid) / 'schedules.parquet'
    if not p.exists():
        return pd.DataFrame(columns=sorted(SCHEDULE_COLS))
    return _check(pd.read_parquet(p), SCHEDULE_COLS, f'{cid}/schedules.parquet')


def paired(df, base, method, col='net_kwh', n_boot=10000, seed=0):
    """Mean of (base - method) over matched instances with a 95 % bootstrap CI (spec §7: 10 000 resamples, seed 0).
    Positive = method is lower than base. Returns None when the pair is unavailable."""
    pv = df.pivot_table(index='instance_id', columns='method', values=col, aggfunc='first')
    if base not in pv or method not in pv:
        return None
    d = (pv[base] - pv[method]).dropna().to_numpy()
    if not len(d):
        return None
    rng = np.random.default_rng(seed)
    means = d[rng.integers(0, len(d), (n_boot, len(d)))].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return dict(mean=float(d.mean()), lo=float(lo), hi=float(hi), n=int(len(d)), wins=int((d > 0).sum()))


def violation_summary(df):
    """Per method: violating steps (sum) and instances with >= 1 violation."""
    g = df.groupby('method').violations
    return pd.DataFrame({'violation_steps': g.sum().astype(int), 'instances_with_violation': g.apply(lambda s: int((s > 0).sum())),
                         'n_instances': g.size()})


def matching_ratio(df):
    """R_match = sum(direct_reuse) / sum(recoverable) per method (mentor KPI 3)."""
    g = df.groupby('method')[['direct_reuse_kwh', 'recoverable_kwh']].sum()
    return (g.direct_reuse_kwh / g.recoverable_kwh.where(g.recoverable_kwh > 0)).rename('R_match')


@lru_cache(maxsize=None)
def facility_md(rule, cells):
    key = (rule, int(cells))
    if key not in paths.FACILITY:
        return None
    return _check(pd.read_csv(paths.RUNS / paths.FACILITY[key] / 'facility_md.csv'), FACILITY_COLS, f'facility {key}')


@lru_cache(maxsize=None)
def finance(rule, fx, kind='clustered_summary'):
    """kind: clustered_summary | facility_summary | monthly | sensitivities"""
    key = (rule, str(fx))
    if key not in paths.FINANCE:
        return None
    p = paths.RUNS / paths.FINANCE[key] / f'{kind}.csv'
    return pd.read_csv(p) if p.exists() else None


@lru_cache(maxsize=None)
def tariff(tid):
    p = paths.TARIFFS / f'{tid}.yaml'
    return yaml.safe_load(p.read_text(encoding='utf-8')) if p.exists() else None


def tariff_ids():
    return sorted(p.stem for p in paths.TARIFFS.glob('*.yaml'))


@lru_cache(maxsize=None)
def eta_metrics(task):
    """task 'T1' (before start, AI18) or 'T2' (running, RF). Archived held-out metrics."""
    return pd.read_csv(paths.MODELS / 'run4_eta' / f'metrics_{task}.csv')


@lru_cache(maxsize=None)
def eta_predictions(task):
    return pd.read_parquet(paths.MODELS / 'run4_eta' / f'predictions_{task}.parquet')


@lru_cache(maxsize=None)
def sizing():
    d = paths.RUNS / 'run4_rt3'
    return pd.read_csv(d / 'sizing_summary.csv'), pd.read_csv(d / 'screen_sizing_summary.csv')


@lru_cache(maxsize=None)
def ds05_cycles():
    return pd.read_parquet(paths.DS05 / 'ds05_cycles.parquet')
