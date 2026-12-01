"""Electrical screening of a (workload, method) schedule: E1 hard limits + dynamic bus twin. Shared by P04 and P06.

Uses the existing backend (electrical.ledger, simulation.bus_twin) on re-rendered TRUE traces (SIM_DATA_PROFILE).
The archived campaign scores only AFE shortfall steps (+ deadlines); bus-throughput and step rows are an additional
screen computed here (DERIVED). The twin has ASSUMED parameters. Neither is protection qualification.
"""
from functools import lru_cache
import numpy as np
from core import replay


def _residuals(tr, prm):
    d = tr['p_in'] / prm.eta_sup_dc
    r = tr['p_rec'] * prm.eta_rl_dc
    u = np.minimum(d, r)
    return (d - u).sum(0), (r - u).sum(0)


@lru_cache(maxsize=64)
def screen(cid, instance_id, method):
    """dict(accepted, checks=[{limit_name, limit_value, observed_value, unit, passed, reason}], twin={...}) or None."""
    tr = replay.traces(cid, instance_id, method)
    return None if tr is None else _screen(tr)


def screen_plan(instance_id, assign, starts):
    """Screen an arbitrary plan (e.g. a live solve) of a DS06 workload; starts on the 15-min grid."""
    from regenate.data.bench_v2 import render_traces
    inst = replay.instance(instance_id)
    p_in, p_rec, p_aux = render_traces(inst, assign, starts, inst['dt_h'], truth=True)
    return _screen(dict(p_in=p_in, p_rec=p_rec, p_aux=p_aux, dt_h=inst['dt_h']))


def _screen(tr):
    from regenate.electrical.ledger import ledger
    from regenate.simulation.bus_twin import check_plan
    prm = replay.elec_params()
    tot = ledger(tr['p_in'], tr['p_rec'], tr['p_aux'], tr['dt_h'], 'DC', prm)
    sink_res, src_res = _residuals(tr, prm)
    step = float(np.abs(np.diff(sink_res - src_res)).max(initial=0.0))
    checks = [
        # limit is on the DC side of the AFE; compare DC-side demand (served + unmet), not the AC import peak
        dict(limit_name='AFE import, DC side (E1)', limit_value=prm.P_afe_max, unit='kW',
             observed_value=float((tot['afe_imp_dc'] + tot['afe_short']).max(initial=0.0)), passed=tot['afe_violation_steps'] == 0,
             reason=f"{tot['afe_violation_steps']} slot(s) with AFE shortfall, {tot['afe_short_kwh']:.3f} kWh unmet"),
        dict(limit_name='Shared bus throughput (E1)', limit_value=prm.P_bus_max, unit='kW',
             observed_value=float(max(sink_res.max(initial=0), src_res.max(initial=0))),
             passed=bool(max(sink_res.max(initial=0), src_res.max(initial=0)) <= prm.P_bus_max + 1e-9), reason='max residual DC sink/source'),
        # The MILP enforces the step limit on PLANNING (recipe) profiles; realised traces can exceed it and the campaign
        # does not score it. Shown as advisory, never used to accept or reject.
        dict(limit_name='Net residual step (E1, planning-only)', limit_value=prm.dP_step_max, unit='kW/slot', observed_value=step,
             passed=step <= prm.dP_step_max + 1e-9, advisory=True,
             reason='enforced on recipe profiles in the MILP; observed on realised traces, not a scored limit'),
    ]
    twin = check_plan(tr['p_rec'] * prm.eta_rl_dc, tr['p_in'] / prm.eta_sup_dc, tr['dt_h'] * 3600)
    collapsed = twin['v_min'] < 0.5 * 380
    checks.append(dict(limit_name='Dynamic bus twin 380–420 V, 80 A (ASSUMED params)', limit_value=None, unit='V/A',
                       observed_value=('bus collapse in twin (V→0)' if collapsed else
                                       f"V {twin['v_min']:.1f}–{twin['v_max']:.1f}, I_peak {twin['i_peak']:.1f} A"),
                       passed=bool(twin['approved']),
                       reason='; '.join(f'{k} at {t:.0f}s ({v:.1f})' for t, k, v in twin['violations'][:3]) or 'no excursion'))
    return dict(accepted=all(c['passed'] for c in checks if not c.get('advisory')), checks=checks, twin=twin)
