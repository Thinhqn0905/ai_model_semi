# `tests/`: pytest suite for `regenate`

Run from the repository root. `pytest.ini` sets `pythonpath=src` and `testpaths=tests`.

```bash
python -m pytest -q
python -m pytest -q tests/test_milp.py -k peak
```

| Area | Files |
|---|---|
| Energy ledger and binning | `test_ledger.py`; `test_bench_v2_bin.py` (D022: binned energy equals the 1-min trace energy) |
| Optimisation | `test_milp.py`, `test_rolling_campaign.py`, `test_replay.py` |
| Electrical screening | `test_bus_twin.py`, `test_screen_v2.py`, `test_grounded.py`, `test_failures.py` |
| Data loaders | `test_ds01.py` … `test_ds07.py`, `test_ds05_bench.py`, `test_generator.py`, `test_download.py` |
| Forecasting | `test_forecasting.py`, `test_eta.py`, `test_eta_tcn.py`, `test_cycle_model.py`, `test_phase.py`, `test_monitor.py`, `test_facility_load.py`, `test_ai_framework.py` |
| Economics and facility | `test_economics.py`, `test_billing.py`, `test_fin_facility.py`, `test_fin_options.py`, `test_business_case.py`, `test_facility.py` |
| Campaign plumbing, figures and app | `test_pipeline.py`, `test_collect_run4.py`, `test_assumptions.py`, `test_sensitivity.py`, `test_figures.py`, `test_run4_figs.py`, `test_dashboard_data.py`, `test_dashboard_run4.py` |

Some tests are skipped when the optional processed datasets are missing (`data/ds05_proc`, DS07). The dashboard has its own suite in `dashboard_v3/tests/`.
