"""P05/P06: AI18 live inference reproduces archived metrics; invalid model falls back labelled; release rule is fail-safe;
pages render without exceptions (Streamlit AppTest)."""
import pytest
from streamlit.testing.v1 import AppTest
from core import svc_ai, svc_safety
from core.evidence import PRED_REPLAY


def test_ai18_live_reproduces_run4_mae():
    d, mode, _ = svc_ai.t1_predictions()
    m = svc_ai.t1_mae(d)
    assert mode == svc_ai.LIVE_T1 and m['n'] == 2210
    assert m['previous'] == pytest.approx(290.7, abs=0.05) and m['ai18'] == pytest.approx(116.5, abs=0.05)


def test_ai18_feature_order_matches_manifest():
    art, reason = svc_ai.load_ai18()
    assert reason is None and list(art['feats']) == svc_ai.expected_t1_features()
    # temporal cutoff: only lagged / rolling-prior features + gap since previous end
    assert all(f.endswith(('_lag1', '_lag2', '_lag3', '_med5', '_std5')) or f in ('uc_code', 'gap_h') for f in art['feats'])


def test_invalid_model_falls_back_to_labelled_replay(tmp_path):
    bad = tmp_path / 'broken.joblib'
    bad.write_bytes(b'not a model')
    assert svc_ai.load_ai18(bad)[0] is None
    d, mode, note = svc_ai.t1_predictions(bad)
    assert mode == PRED_REPLAY and 'Fallback' in note
    assert svc_ai.t1_mae(d)['ai18'] == pytest.approx(116.5, abs=0.05)   # saved ratios give the same archived numbers


def test_t2_is_replay_and_starts_at_minute_60():
    assert svc_ai.t2_mode()[0] == PRED_REPLAY
    w, _ = svc_ai.t2_cycle(svc_ai.t2_cycles()[0])
    assert w.elapsed_min.min() == 60 and set(w.elapsed_min.diff().dropna()) <= {15}


def test_release_rule_pass_fail_missing():
    ok = svc_safety.release(*svc_safety.safe_screen(*svc_safety.CASES['PASS — s50 P0 (default workload)']))
    bad = svc_safety.release(*svc_safety.safe_screen(*svc_safety.CASES['FAIL — s62 P0 (residual AFE shortfall)']))
    missing = svc_safety.release(*svc_safety.safe_screen('run4_v2_e1_peak_b', 'v2_test_n10_s50', 'B1'))
    assert ok[0] == 'ok' and bad[0] == 'reject' and 'AFE' in bad[2] and missing[0] == 'reject'


def test_s62_peak_is_afe_saturation():
    row = svc_safety.archived('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0')
    assert row['violations'] == 1 and svc_safety.afe_saturated(row)


def test_closure_and_sizing_kept_separate():
    cs = svc_safety.closure_summary()
    assert cs['n'] == 100 and cs['violation_free'] == 99 and cs['violating'] == ['v2_test_n10_s62']
    t = svc_safety.sizing_table()
    assert set(t.n) == {30} or t.n.max() == 30


def test_one_minute_render_reproduces_campaign_at_15min_and_exposes_more_shortfall():
    r = svc_safety.screen_1min('v2_test_n10_s50', 'P0')
    assert r['15 min (campaign)']['afe_shortfall_slots'] == 0          # matches archived 0 violations
    assert r['1 min (native DS05)']['peak_import_kw'] >= r['15 min (campaign)']['peak_import_kw']


def test_resolution_summary_matches_lead_numbers():
    t = svc_safety.resolution_summary()
    if t is None:
        pytest.skip('derived resolution_check.csv not present')
    k = t.set_index(['method', 'render resolution']).instances_with_shortfall
    assert (k['P0', '15min'], k['P0', '1min'], k['B2', '15min'], k['B2', '1min']) == (1, 12, 6, 23)


@pytest.mark.parametrize('page', ['p05_ai', 'p06_safety'])
def test_page_renders(page):
    at = AppTest.from_string(f'import sys; sys.path.insert(0, r"{svc_ai.paths.APP}")\nfrom core import paths, state\n'
                             f'state.init()\nfrom views import {page}\n{page}.render()', default_timeout=240).run()
    assert not at.exception, at.exception
