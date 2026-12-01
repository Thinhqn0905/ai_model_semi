"""P07: golden billed-demand and FIN-B values, calculator guards, WP-EC validator, page renders without exceptions."""
import numpy as np
import pandas as pd
import pytest
from core import finance_interface as fi, svc_econ as se


def test_golden_md_10_cells():
    g = se.md_reduction('general', 10)
    assert g['mean'] == pytest.approx(8.463, abs=0.01) and g['lo'] == pytest.approx(6.890, abs=0.05) and g['hi'] == pytest.approx(10.143, abs=0.05)
    assert se.md_reduction('tou', 10)['mean'] == pytest.approx(3.328, abs=0.01)
    assert se.md_reduction('general', 1)['mean'] == pytest.approx(1.170, abs=0.01)


def test_md_is_not_linear_in_cells():
    assert abs(se.md_reduction('general', 10)['mean'] - 10 * se.md_reduction('general', 1)['mean']) > 1


def test_golden_finb_10_cells_and_reproduction():
    cl = se.clustered('general', '0.21', 'MV', 10)
    sc = se.scenario(cl.annual_gross_local, 0.21)
    assert sc['net_usd'] == pytest.approx(1983, abs=1) and cl.annual_net_usd == pytest.approx(sc['net_usd'], abs=0.01)
    assert sc['payback_y'] == pytest.approx(4220 / 1983, abs=0.01)
    assert sc['npv_usd'] == pytest.approx(cl.npv, abs=0.01) and sc['capex_ceiling_3y'] == pytest.approx(cl.ceiling_3y, abs=0.01)
    assert cl.annual_demand_local / cl.annual_gross_local > 0.95          # benefit is almost all billed demand


def test_calculator_guards():
    sc = se.scenario(1000.0, 0.21, opex=1000.0)
    assert not sc['finite_payback'] and np.isnan(sc['payback_y'])          # net <= 0 -> no finite payback
    for bad in (dict(fx=0), dict(fx=-1), dict(fx=0.21, realization=-0.1), dict(fx=0.21, extra_capex=-1),
                dict(fx=0.21, opex=float('nan')), dict(fx=0.21, rate=2)):
        with pytest.raises(ValueError):
            se.scenario(1000.0, **bad)
    assert se.annuity(0) == 10


def _cost(**kw):
    row = dict(cost_id='C1', FIN_case='FIN-B', item='installation', one_time_or_recurring='one_time',
               scope_fixed_or_per_cell_or_per_station='per_cell', quantity_rule='n_cells', unit='USD', low='500', base='1000',
               high='2000', currency='USD', evidence_status='ESTIMATE', source='quote', already_in_base_capex='false', notes='')
    row.update(kw)
    return row


def test_wpec_valid_and_double_count_rule():
    df = pd.DataFrame([_cost(), _cost(cost_id='C2', item='server', already_in_base_capex='true'),
                       _cost(cost_id='C3', item='annual_support', one_time_or_recurring='recurring', unit='USD/yr',
                             scope_fixed_or_per_cell_or_per_station='fixed', low='100', base='300', high='600'),
                       _cost(cost_id='C4', item='requalification', evidence_status='MISSING', low='', base='', high='')])
    rows, errors = fi.validate(df)
    assert not errors
    x = fi.extra_costs(rows, cells=5)
    assert x['extra_capex'] == 5000 and x['extra_opex'] == 300
    assert x['excluded_in_base'] == ['server'] and x['missing'] == ['requalification']


@pytest.mark.parametrize('bad', [dict(currency='MYR'), dict(unit='USD/yr'), dict(low='3000'), dict(base='-1', low='-2'),
                                 dict(item='server meters'), dict(already_in_base_capex='maybe'),
                                 dict(evidence_status='MISSING'), dict(scope_fixed_or_per_cell_or_per_station='per_rack')])
def test_wpec_rejects(bad):
    _, errors = fi.validate(pd.DataFrame([_cost(**bad)]))
    assert errors


def test_wpec_template_header_parses():
    from core import paths
    rows, errors = fi.validate(fi.read(paths.WP_EC / '02_cost_model.csv'))
    assert not errors and rows.empty


def test_page_renders():
    from streamlit.testing.v1 import AppTest
    from pathlib import Path
    app = str(Path(fi.__file__).resolve().parents[1])
    at = AppTest.from_string(f'import sys; sys.path.insert(0, {app!r})\nfrom core import paths\nfrom views import p07_economics\n'
                             'p07_economics.render()', default_timeout=180).run()
    assert not at.exception, at.exception
    text = ' '.join(str(m.value) for m in at.markdown) + ' '.join(str(c.value) for c in at.caption)
    assert 'OPTIMISTIC' in text and 'Reproduces saved campaign result' in text
    at.number_input(key='p07_opex').set_value(5000.0).run()                # 10 cells: 3,482 - 5,000 < 0
    assert not at.exception
    assert 'no finite payback' in ' '.join(str(m.value) for m in at.markdown)
