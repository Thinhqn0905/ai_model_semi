"""Foundation checks: allowlist, golden KPIs from archived results, replay integrity against results.csv."""
import pytest
from core import data, paths, replay


def test_allowlist_rejects_unknown_campaign():
    with pytest.raises(KeyError):
        paths.campaign_dir('rolling_v1')


def test_golden_paired_energy_and_peak():
    r = data.results('run4_v2_e1_peak100')
    assert data.paired(r, 'B1', 'P0')['mean'] == pytest.approx(3.077, abs=1e-3)
    assert data.paired(r, 'B1', 'P0', 'peak_import_kw')['mean'] == pytest.approx(4.54, abs=5e-3)
    assert data.paired(r, 'B2', 'P0')['mean'] == pytest.approx(0.160, abs=1e-3)


def test_violations_are_steps_not_instances():
    v = data.violation_summary(data.results('run4_v2_e1_peak100'))
    assert v.loc['B2', 'violation_steps'] == 13 and v.loc['B2', 'instances_with_violation'] == 9
    assert v.loc['P0', 'instances_with_violation'] == 1


def test_matching_ratio_ordering():
    m = data.matching_ratio(data.results('run4_v2_e1_peak100'))
    assert m['B2'] < m['P0'] < m['ORACLE']


@pytest.mark.parametrize('method', ['B1', 'B2', 'P0'])
def test_replay_reproduces_archived_totals(method):
    v = replay.verify('run4_v2_e1_peak_b', 'v2_test_n10_s50', method)
    assert v is not None and v['ok'], v


def test_screen_plan_matches_archived_screen():
    from core import screening
    a, s = replay.plan_of('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0')
    live = screening.screen_plan('v2_test_n10_s62', a, s)
    arch = screening.screen('run4_v2_safe_chk_final', 'v2_test_n10_s62', 'P0')
    assert live['accepted'] is arch['accepted'] is False
    assert live['checks'][0]['observed_value'] > 20.0      # DC-side AFE demand above the 20 kW DC limit
