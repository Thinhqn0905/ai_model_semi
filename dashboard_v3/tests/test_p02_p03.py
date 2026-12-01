"""P02/P03: ledger balance, ladder/decomposition values, both series drawn, replay controls, pages render without exceptions."""
import pytest
from streamlit.testing.v1 import AppTest
from core import replay, svc_energy as se

APP = str(__import__('pathlib').Path(__file__).resolve().parents[1])


def _page(module):
    def script(app_dir, module):
        import sys
        sys.path.insert(0, app_dir)
        import importlib
        from core import ui
        ui.setup()
        importlib.import_module(f'views.{module}').render()
    return AppTest.from_function(script, args=(APP, module), default_timeout=180)


@pytest.mark.parametrize('cid,iid,m', [(se.CID, 'v2_test_n10_s50', 'B1'), (se.CID, 'v2_test_n10_s50', 'B1p-OPT'),
                                       (se.CID, 'v2_test_n10_s50', 'P0'), ('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0')])
def test_sankey_balanced_and_no_zero_flows(cid, iid, m):
    _, tot = replay.ledger_series(cid, iid, m)
    labels, src, tgt, val, imb = se.sankey(tot)
    assert abs(imb) < 1e-6 and all(v > 0 for v in val)
    assert ('AFE shortfall — unmet demand (violation)' in labels) == (tot['afe_short_kwh'] > 0)


def test_decomposition_matches_campaign():
    d = se.paired_rows(se.DECOMPOSITION).set_index('step')['mean']
    assert d['B1 → B1p-OPT'] == pytest.approx(1.946, abs=1e-3)
    assert d['B2 → P0'] == pytest.approx(0.212, abs=1e-3)
    eq = se.equal_tt('B2', 'P0')
    assert eq['n_equal'] == 90 and eq['paired']['mean'] == pytest.approx(0.216, abs=1e-3)


def test_station_states_signs():
    st = se.station_states('v2_test_n10_s50', 'P0', 10)
    assert len(st) == 8
    for r in st:
        if r['state'] == 'charging':
            assert r['signed_kw'] > 0
        if r['state'] == 'discharging':
            assert r['signed_kw'] < 0
        if r['state'] == 'idle':
            assert r['job_id'] is None and r['signed_kw'] == 0


def test_p03_renders_both_policies():
    at = _page('p03_energy').run()
    assert not at.exception
    fig = at.get('plotly_chart')[0].proto.spec
    assert '"B2 import"' in fig and '"P0 import"' in fig      # V2 bug: only one series was shown


def test_p02_step_and_seek():
    at = _page('p02_monitoring').run()
    assert not at.exception
    k0 = at.session_state.p02_k
    assert k0 == se.first_active_slot('v2_test_n10_s50', 'P0') > 0
    at.button(key='p02_fwd').click().run()
    assert at.session_state.p02_k == k0 + 1
    at.button(key='p02_back').click().run()
    assert at.session_state.p02_k == k0
    at.button(key='p02_rw').click().run()
    assert at.session_state.p02_k == 0
    at.slider(key='p02_k').set_value(20).run()
    assert at.session_state.p02_k == 20 and not at.exception


def test_p02_play_advances_and_pause():
    at = _page('p02_monitoring').run()
    at.button(key='p02_toggle').click().run()
    assert at.session_state.p02_play
    at.button(key='p02_toggle').click().run()
    assert not at.session_state.p02_play and not at.exception


def test_ladder_no_link_is_not_zero():
    lad = se.ladder()
    assert lad.loc['B1', 'direct_reuse_kwh'] != lad.loc['B1', 'direct_reuse_kwh']      # NaN, not 0
    assert lad.loc['B2', 'violation_steps'] == 7 and lad.loc['B2', 'instances_with_violation'] == 5


def test_resolution_sensitivity_values():
    d = se.resolution_check()
    if d is None:
        pytest.skip('data/derived/resolution_check.csv not present')
    means, pairs = se.resolution_summary(d)
    r = pairs[pairs.metric == 'net_kwh'].set_index(['resolution', 'step'])['mean']
    assert r[('15min', 'B2 → P0')] == pytest.approx(0.212, abs=2e-3)
    assert r[('1min', 'B2 → P0')] == pytest.approx(-0.047, abs=2e-3)
    assert means.loc['P0', ('peak', '1min')] > means.loc['P0', ('peak', '15min')]
