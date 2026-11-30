"""P05 adapters. T1 = AI18 gated LightGBM, total cycle duration BEFORE start (live inference from the packaged artifact);
T2 = Random Forest remaining duration WHILE running (artifact missing -> saved prediction replay only).

Temporal cutoff: T1 features are lags / rolling stats shifted by one cycle (cycle_model.build_table) plus gap_h, which uses
the current cycle's START time and the previous cycle's end; nothing from the predicted cycle itself.
"""
import json
from functools import lru_cache
import numpy as np
import pandas as pd
from core import paths, data
from core.evidence import PRED_REPLAY

LIVE_T1 = 'LIVE_INFERENCE (packaged AI18 artifact, offline)'
CYCLE_DIR = paths.MODELS / 'run3_cycle_model'
RF_ARTIFACT = paths.MODELS / 'run4_eta' / 'eta_models.joblib'
T2_DECISION = 'first decision at minute 60, then every 15 min (method as reported in Run 4)'


def expected_t1_features():
    return json.loads((CYCLE_DIR / 'manifest.json').read_text(encoding='utf-8'))['feats']


def load_ai18(path=None):
    """(artifact dict, None) or (None, reason). Validates structure and feature order against the manifest."""
    import joblib
    try:
        art = joblib.load(path or CYCLE_DIR / 'cycle_models.joblib')
        if not isinstance(art, dict) or set(art) != {'models', 'feats'} or 'dur' not in art['models']:
            return None, 'artifact structure is not {models, feats}'
        if list(art['feats']) != expected_t1_features():
            return None, 'feature order differs from manifest.json'
        return art, None
    except Exception as exc:          # corrupted / incompatible artifact -> labelled fallback, never a silent number
        return None, f'artifact could not be loaded: {type(exc).__name__}'


@lru_cache(maxsize=1)
def _table():
    from regenate.forecasting.ds05_bench import order_cycles
    from regenate.forecasting.cycle_model import build_table
    return build_table(order_cycles(data.ds05_cycles()))


@lru_cache(maxsize=2)
def t1_predictions(model_path=None):
    """Held-out TEST cycles with AI18 predictions in minutes. Returns (DataFrame, mode, note)."""
    from regenate.forecasting.cycle_model import feature_cols, gated_log_ratio
    c = _table()
    d = c[c.split == 'test'].copy()
    gates = pd.read_csv(CYCLE_DIR / 'gates.csv')
    th = gates[gates.target == 'dur'].set_index('use_case').th
    art, reason = load_ai18(model_path)
    if art is not None and list(art['feats']) == feature_cols(c):
        d['raw_log_ratio'] = art['models']['dur'].predict(d[art['feats']])
        d['log_ratio'] = gated_log_ratio(d, art['models'], art['feats'], gates, 'dur')
        mode, note = LIVE_T1, 'Predicted now from cycle_models.joblib on DS05 held-out cycles.'
    else:
        saved = pd.read_parquet(CYCLE_DIR / 'cycle_pred_gated.parquet').set_index('cycle_file')
        d['raw_log_ratio'] = np.nan
        d['log_ratio'] = np.log(saved.loc[d.cycle_file, 'r_dur'].to_numpy())
        mode, note = PRED_REPLAY, f'Fallback: {reason or "feature builder mismatch"}; ratios read from cycle_pred_gated.parquet.'
    d['gate_th'] = d.use_case.map(th)
    d['prev_min'] = np.exp(d.dur_lag1) * 60
    d['ai18_min'] = d.prev_min * np.exp(d.log_ratio)
    d['actual_min'] = d.dur_h * 60
    d['gate_open'] = d.log_ratio != 0
    for k in ('lag2', 'lag3', 'med5'):
        d[f'dur_{k}_min'] = np.exp(d[f'dur_{k}']) * 60
    d['dur_std5_log'] = d.dur_std5
    return d.reset_index(drop=True), mode, note


def t1_mae(d):
    return dict(n=len(d), previous=float(np.mean(np.abs(d.prev_min - d.actual_min))),
                ai18=float(np.mean(np.abs(d.ai18_min - d.actual_min))))


def t2_mode():
    return (PRED_REPLAY, 'eta_models.joblib (129.6 MB) is not packaged; RF values are archived predictions_T2.parquet rows.') \
        if not RF_ARTIFACT.exists() else (PRED_REPLAY, 'Artifact present but the RF feature pipeline is not wired; replay only.')


def t2_cycles(min_points=3):
    p = data.eta_predictions('T2')
    rf = p[p.model == 'rf']
    n = rf.groupby('cycle_file').size()
    return sorted(n[n >= min_points].index)


def t2_default():
    """First cycle (alphabetical) with the median number of decision points — chosen without looking at errors."""
    p = data.eta_predictions('T2')
    n = p[p.model == 'rf'].groupby('cycle_file').size()
    return n[n == int(n.median())].index.min()


def t2_cycle(cycle_file):
    """Decision rows of one held-out cycle: elapsed_min, remaining predictions per model, true remaining (min)."""
    p = data.eta_predictions('T2')
    x = p[(p.cycle_file == cycle_file) & p.model.isin(['rf', 'previous', 'quantile_lightgbm_cqr'])]
    w = x.pivot_table(index='elapsed_min', columns='model', values='q50')
    w['cqr_q10'] = x[x.model == 'quantile_lightgbm_cqr'].set_index('elapsed_min').q10
    w['cqr_q90'] = x[x.model == 'quantile_lightgbm_cqr'].set_index('elapsed_min').q90
    w['true_remaining'] = x[x.model == 'rf'].set_index('elapsed_min').true
    w = w.reset_index().sort_values('elapsed_min')
    w['actual_end_min'] = w.elapsed_min + w.true_remaining
    return w, x.use_case.iloc[0] if len(x) else None


def metrics(task, models=None):
    m = data.eta_metrics(task)
    m = m[(m.use_case == 'ALL') & (m.subset == 'ALL')]
    return m[m.model.isin(models)] if models else m
