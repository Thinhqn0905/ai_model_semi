"""P01/P08: KPIs follow the selection, golden values reproduce, unavailable combos are N/A, exports are path-clean, pages run."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from core import export, state, svc_overview as ov

APP = Path(__file__).resolve().parents[1]


def sel(**kw):
    return dict(state.DEFAULTS, **kw)


def by_key(s):
    return {k['key']: k for k in ov.kpis(s)}


def test_golden_and_selection_changes_kpis():
    b1, b2 = by_key(sel(comparator='B1')), by_key(sel(comparator='B2'))
    assert b1['net_kwh']['value'] == pytest.approx(2.883, abs=1e-3)
    assert b1['peak_import_kw']['value'] == pytest.approx(4.144, abs=5e-3)
    assert b2['net_kwh']['value'] == pytest.approx(0.212, abs=1e-3)
    assert b2['md']['value'] == pytest.approx(8.463, abs=0.01)                 # G-BILL-1, 10 cells General
    assert (b2['md']['lo'], b2['md']['hi']) == pytest.approx((6.890, 10.143), abs=0.01)
    assert by_key(sel(rule='tou'))['md']['value'] == pytest.approx(3.328, abs=0.01)   # G-BILL-2
    assert b2['finb']['value'] == pytest.approx(1983, abs=1)                    # G-FIN-1
    assert by_key(sel(cells=1))['md']['value'] != b2['md']['value']
    assert by_key(sel(fx='0.24'))['finb']['value'] > b2['finb']['value']


def test_unavailable_combination_is_na_not_zero():
    md = by_key(sel(comparator='B1'))['md']
    assert isinstance(md['value'], str) and md['value'].startswith('N/A')


def test_violations_reported_as_instances_and_steps():
    v = by_key(sel(comparator='B2'))['violations']
    assert v['value'] == 0 and '7 step(s) in 5 instance(s)' in v['scope']


def test_eta_kpis_match_archived_metrics():
    k = by_key(sel())
    assert k['eta_T1']['value'] == pytest.approx(116.5, abs=0.05) and k['eta_T2']['value'] == pytest.approx(62.0, abs=0.05)


def test_export_has_inputs_evidence_and_no_machine_paths():
    s = sel()
    md, csv = export.build(s, ov.kpis(s), ov.LIMITATIONS)
    assert 'OFFLINE SIMULATION' in md and 'comparator: B2' in md and 'SIM_DATA_PROFILE' in csv and 'generated_utc' in csv
    assert export._clean('C:\\Users\\x\\a.csv') == '<path>/Users\\x\\a.csv' and ':\\' not in md and '/content/' not in md


def test_decomposition_and_parity():
    d = ov.decomposition().set_index('step')
    assert d.loc['B2 → P0', 'kwh'] == pytest.approx(0.212, abs=1e-3)
    eq = ov.equal_tt_b2_p0()
    assert eq['n_equal'] == 90 and eq['p']['mean'] > 0


def test_safety_closure_counts():
    sc = ov.safety_closure()
    assert (sc['violation_free'], sc['n']) == (99, 100)


def test_p01_runs_and_reacts_to_sidebar():
    at = AppTest.from_file(str(APP / 'app.py'), default_timeout=120).run()
    assert not at.exception
    assert any('Control Center' in t.value for t in at.title)
    first = ''.join(m.value for m in at.markdown)
    at.session_state['comparator'] = 'B1'
    at.run()
    assert not at.exception and ''.join(m.value for m in at.markdown) != first


def test_p08_runs():
    script = f"""
import sys; sys.path.insert(0, {str(APP)!r})
from core import paths, state, ui
from views import p08_research
ui.setup(); p08_research.render()
"""
    at = AppTest.from_string(script, default_timeout=120).run()
    assert not at.exception
