"""Golden checks: computes every row of golden_checks.csv from packaged inputs, asserts it, writes logs/golden_observed.csv."""
import csv
from pathlib import Path
import pandas as pd
import pytest
from core import data, replay, screening, svc_ai, svc_econ

APP = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader((APP / 'golden_checks.csv').open(encoding='utf-8')))
OBSERVED = {}


def _observe(cid):
    r = data.results
    if cid == 'G-SCH-1': return data.paired(r('d022_n100'), 'B1', 'P0')['mean']
    if cid == 'G-SCH-2': return data.paired(r('d022_n100'), 'B1', 'P0', 'peak_import_kw')['mean']
    if cid == 'G-SCH-3': return data.paired(r('d022_n100'), 'B2', 'P0')['mean']
    if cid == 'G-SCH-4':
        v = data.violation_summary(r('d022_n100')).loc['B2']; return f"{v.violation_steps}|{v.instances_with_violation}"
    if cid in ('G-PAIR-1', 'G-PAIR-2'):
        return replay.ledger_series('run4_v2_e1_peak_b', 'v2_test_n10_s50', 'B2' if cid.endswith('1') else 'P0')[1]['net_kwh']
    if cid == 'G-LED-1':
        return max(abs(d) for m in ('B1', 'B2', 'P0') for d in replay.verify('run4_v2_e1_peak_b', 'v2_test_n10_s50', m)['diffs'].values())
    if cid == 'G-BILL-1': return svc_econ.md_reduction('general', 10)['mean']
    if cid == 'G-BILL-2': return svc_econ.md_reduction('tou', 10)['mean']
    if cid == 'G-FIN-1': return float(svc_econ.clustered('general', '0.21', 'MV', 10).annual_net_usd)
    if cid == 'G-FIN-2':
        row = svc_econ.clustered('general', '0.21', 'MV', 10)
        return svc_econ.scenario(row.annual_gross_local, 0.21)['payback_y']
    if cid in ('G-AI-1', 'G-AI-2'):
        d, mode, _ = svc_ai.t1_predictions()
        assert mode == svc_ai.LIVE_T1, 'AI18 must run real inference from the packaged artifact'
        return svc_ai.t1_mae(d)['previous' if cid == 'G-AI-1' else 'ai18']
    if cid == 'G-AI-3':
        p = data.eta_predictions('T2'); p = p[p.model == 'rf']; return float((p.q50 - p['true']).abs().mean())
    if cid == 'G-SAFE-1': return int((r('run4_v2_safe_p0').violations == 0).sum())
    if cid == 'G-SAFE-2':
        s = screening.screen('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0'); return f"{s['accepted']}|{s['checks'][0]['observed_value']:.2f}"
    if cid == 'G-SAFE-3': return str(screening.screen('run4_v2_e1_peak_b', 'v2_test_n10_s50', 'P0')['accepted'])
    if cid == 'G-RES-1':
        d = pd.read_csv(APP / 'data' / 'runs' / 'd022_n100' / 'rescore_1min.csv'); d = d[d.m == 'P0']
        return int((d.short > 1e-9).sum())
    if cid == 'G-SCH-5': return data.paired(r('d022_n100'), 'B2', 'P0', 'peak_import_kw')['mean']
    if cid == 'G-SCH-6': return int((r('d022_n100').query("method == 'P0'").violations > 0).sum())
    if cid == 'G-RES-2':
        d = pd.read_csv(APP / 'data' / 'runs' / 'd022_n100' / 'rescore_1min.csv').rename(columns={'i':'instance_id', 'm':'method'})
        return data.paired(d, 'B2', 'P0', 'net')['mean']
    if cid == 'G-FIN-3': return float(svc_econ.clustered('tou', '0.21', 'MV', 10).annual_net_usd)
    raise KeyError(cid)


@pytest.mark.parametrize('row', ROWS, ids=[r['check_id'] for r in ROWS])
def test_golden(row):
    obs = _observe(row['check_id'])
    OBSERVED[row['check_id']] = obs
    exp, tol = row['expected'], float(row['tolerance'])
    try:
        ok = abs(float(obs) - float(exp)) <= tol + 1e-12
    except (TypeError, ValueError):
        ok = str(obs) == exp
    log = APP / 'logs'; log.mkdir(exist_ok=True)
    rows = [dict(r, observed=OBSERVED.get(r['check_id'], ''), status='' if r['check_id'] not in OBSERVED else
                 ('PASS' if (r['check_id'] != row['check_id'] or ok) else 'FAIL')) for r in ROWS]
    pd.DataFrame(rows).to_csv(log / 'golden_observed.csv', index=False)
    assert ok, (row['check_id'], obs, exp)
