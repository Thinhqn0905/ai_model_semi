"""P04: approval state machine (pass/fail/missing/timeout/reject), audit log, Gantt data, page renders without exceptions."""
import csv
import pytest
from core import approval, paths, screening
from core import svc_schedule as svc

PASS_RES = dict(accepted=True, checks=[dict(limit_name='AFE', passed=True), dict(limit_name='step', passed=False, advisory=True)])
FAIL_RES = dict(accepted=False, checks=[dict(limit_name='AFE import (E1)', passed=False)])


@pytest.fixture(autouse=True)
def tmp_runtime(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'RUNTIME', tmp_path)


def prop():
    return approval.Proposal('c', 'i', 'P0', 'REPLAY')


def test_pass_then_approve_is_released_and_logged():
    p = prop(); p.screen(PASS_RES)
    assert p.state == approval.PASS
    with pytest.raises(approval.ApprovalError):
        p.approve('  ')                                   # reason required
    p.approve('checked by engineer')
    assert p.released
    rows = list(csv.DictReader(approval.log_path().open(encoding='utf-8')))
    assert [r['to_state'] for r in rows] == [approval.PASS, approval.APPROVED] and rows[1]['reason'] == 'checked by engineer'


@pytest.mark.parametrize('res,status,expected', [(FAIL_RES, 'ok', approval.FAIL), (None, 'ok', approval.MISSING),
                                                 (PASS_RES, 'timeout', approval.MISSING), (PASS_RES, 'invalid', approval.MISSING)])
def test_no_release_without_screened_pass(res, status, expected):
    p = prop(); p.screen(res, status)
    assert p.state == expected
    with pytest.raises(approval.ApprovalError):
        p.approve('override please')                      # engineer cannot override hard limits / timeout / missing screen
    p.reject('blocked')
    assert p.state == approval.REJECTED and not p.released


def test_reject_after_pass_keeps_prior_plan_and_no_double_screen():
    p = prop(); p.screen(PASS_RES); p.reject('not now')
    assert not p.released
    with pytest.raises(approval.ApprovalError):
        p.screen(PASS_RES)
    with pytest.raises(approval.ApprovalError):
        p.approve('late')


def test_unscreened_proposal_cannot_be_approved_or_rejected():
    p = prop()
    for fn in (p.approve, p.reject):
        with pytest.raises(approval.ApprovalError):
            fn('x')


def test_candidate_campaigns_and_gantt():
    assert svc.candidate_campaign('v2_test_n10_s62') == 'run4_v2_safe_chk_final'
    assert svc.candidate_campaign('v2_test_n10_s50') == 'run4_v2_safe_p0'
    assert svc.candidate_campaign('v2_test_n10_s50', 'pre') == 'run4_v2_e1_peak_b'
    f = svc.gantt_frame('v2_test_n10_s50', 'B2', 'run4_v2_safe_p0')
    assert set(f.plan) == {'before', 'after'} and len(f) == 20 and f[f.plan == 'before'].shifted.sum() == 0
    j = svc.jobs('v2_test_n10_s50')
    assert (j.latest_start_h >= j.release_h).all() and (j.latest_start_h <= j.release_h + 1.0 + 1e-9).all()


def test_demo_cases_screen_as_expected():
    ok = approval.Proposal('run4_v2_safe_p0', 'v2_test_n10_s50', 'P0', 'REPLAY'); ok.screen(screening.screen('run4_v2_safe_p0', 'v2_test_n10_s50', 'P0'))
    bad = approval.Proposal(svc.D021_FINAL, 'v2_test_n10_s62', 'P0', 'REPLAY'); bad.screen(screening.screen(svc.D021_FINAL, 'v2_test_n10_s62', 'P0'))
    assert ok.state == approval.PASS and bad.state == approval.FAIL and 'AFE import' in bad.screening
    assert svc.result_row(svc.D021_FINAL, 'v2_test_n10_s53', 'P0').initial_plan == 'fifo_screened_ok'


def test_page_renders_without_exception():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_string('import sys; sys.path.insert(0, %r)\nfrom views import p04_scheduling\np04_scheduling.render()'
                             % str(paths.APP), default_timeout=180).run()
    assert not at.exception, at.exception
    assert any('Engineer review' in s.value for s in at.subheader)
    assert all(not b.disabled for b in at.button if b.label == 'Run electrical screening (E1 + bus twin)')
    assert [b for b in at.button if b.label == 'Approve recommendation'][0].disabled      # unscreened -> cannot approve
