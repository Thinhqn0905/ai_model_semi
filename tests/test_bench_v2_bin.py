import numpy as np
import pytest
from regenate.data.bench_v2 import _bin, load_proc, make_instance, render_traces


def test_partial_bin_conserves_energy():
    a = np.arange(1.0, 19.0)
    assert len(_bin(a, 15)) == 2
    np.testing.assert_allclose(_bin(a, 15), [a[:15].mean(), a[15:].sum() / 15])
    assert _bin(a, 15).sum() * 15 == pytest.approx(a.sum())


@pytest.mark.parametrize('dt', [0.25, 1 / 60])
def test_seed50_render_conserves_both_trace_energies(dt):
    cyc, arrs = load_proc('data/ds05_proc')
    inst = make_instance(cyc, arrs, 50, n_jobs=10, n_stations=8, split='test')
    ids = list(inst['traces'])
    assign = {j: j % 8 for j in ids}
    starts = {j: 0.0 for j in ids}
    pin, prec, _ = render_traces(inst, assign, starts, dt)
    for actual, side in ((pin, 0), (prec, 1)):
        expected = sum(inst['traces'][j][side].sum() * inst['trace_dt_h'] for j in ids)
        assert actual.sum() * dt == pytest.approx(expected, abs=1e-9)
