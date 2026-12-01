# `src/regenate/`: the ReGenATE Python package

Import with `PYTHONPATH=src`; pytest sets this through `pytest.ini`. There is one code path for the energy ledger and the scheduler. Scripts, notebooks and the dashboard import from here and never copy ledger logic.

## Subpackages

| Package | Module | Role |
|---|---|---|
| `data/` | `bench_v2.py` | **DS06**: test-cell instances whose jobs replay measured DS05 cycles. Also has `_bin` (energy-conserving 15-min binning, D022), `render_traces` and `fifo` |
| | `generator.py`, `recipes.py` | Synthetic benchmark (bench v1, Run 1–2). Recipes take DS03 timing with assumed power |
| | `ds01.py` … `ds07.py` | Dataset loaders: CMC instances, SHIFT2DC bus, datasheets, SME loads, Loughborough cycles, Korean factory loads |
| `electrical/` | `ledger.py` | Energy ledger at the cell AC meter M0 for topologies B1 (AC), B1p (in-rack) and DC (shared link + central AFE). `ElecParams` holds efficiencies and limits (`P_afe_max`, `P_link_max`, `dP_step_max`) |
| | `grounded.py` | Datasheet-derived efficiency curves (DS03) |
| `optimization/` | `milp.py` | Exact start-time MILP (HiGHS via `scipy.optimize.milp`). One engine for B1-OPT, B1p-OPT, B3, P0, P and ORACLE. Objectives in order: tardiness, net M0 kWh, peak |
| | `rolling.py` | Rolling-horizon replanner for P0 and P. Replans every 15 min and on job events; running jobs stay frozen |
| `simulation/` | `bus_twin.py` | Fine-step (1 ms) DC bus twin with assumed parameters: 400 V nominal, 380–420 V window, 0.04 F, AFE droop, chopper, 80 A link. `check_plan` screens a plan. It is **not** protection |
| | `screen_v2.py` | Runs the twin on DS06 schedules. `residuals` gives per-station source and sink after local self-use |
| | `replay.py` | Discrete-event shadow replay of a plan |
| | `transient.py` | ODE transient checks for AFE and link trips |
| `forecasting/` | `ds05_bench.py`, `eta.py`, `cycle_model.py` | ETA models on DS05: AI18 (gated LightGBM, total duration before the test) and Random Forest (time remaining during the test) |
| | `eta_tcn.py`, `tcn.py` | Causal TCN baseline (did not beat Random Forest) |
| | `phase.py`, `phase_bench.py` | Source/sink phase segmentation and phase-aligned forecasts |
| | `facility_load.py` | DS07 facility-load forecasting (AI-BILL, NO-GO) |
| | `ai_engine.py`, `framework.py`, `models.py`, `baselines.py`, `metrics.py`, `monitor.py`, `xbench.py`, `bench_ds02.py`, `bench_ds04v2.py`, `ds04_bench.py` | Shared framework, baselines, metrics, monitoring and cross-dataset benchmarks |
| `evaluation/` | `v2_campaign.py` | **Release campaign runner**: full ladder (B1, B2, B1p-OPT, ORACLE, P0) and AI ablations on DS06. Flags: `--proc --out --seeds --peak --prm --plan_prm --methods` |
| | `facility.py` | Places cells inside a measured DS07 facility load and computes the 30-min monthly billed maximum demand for 1/3/5/10 cells |
| | `stats.py` | `paired_ci` (paired bootstrap CI) and `cluster_paired_ci` (factory-clustered CI) |
| | `oracle_campaign.py`, `rolling_campaign.py`, `sensitivity.py`, `assumptions.py`, `mock_results.py` | Earlier bench-v1 campaigns, sensitivity sweeps, assumption registry, mock data for tests |
| `economics/` | `billing.py` | Monthly single-meter billing: energy and maximum demand, General and ToU windows |
| | `fin_facility.py` | FIN-B: annual benefit and payback from facility billed-demand results |
| | `fin_options.py`, `business_case.py`, `model.py`, `thermal.py` | FIN-A/B/C options, business case, cost model, heat/cooling (no water claim) |
| `safety/` | `failures.py` | Failure-injection campaign: solver timeout, bad forecast, link loss |
| `app/` | `pipeline.py`, `facility_view.py` | Offline replay pipeline used by the legacy dashboard |
| `visualization/` | `run4_figs.py`, `generate_all_figures.py`, `plot_*.py` | Report figures built from recorded campaign artifacts. Missing evidence fails closed |

## Release campaign data flow

```text
DS05 cycles -> data.bench_v2.make_instance -> optimization.rolling (P0) / milp (one-shot, ORACLE)
                                               |
           electrical.ledger (M0 kWh, peak, violations) <- render_traces (15-min grid)
                                               |
                  results.csv + schedules.parquet   (evaluation.v2_campaign)
                                               |
  simulation.screen_v2 (bus twin)    evaluation.facility (DS07 MD) -> economics.fin_facility
```

## Conventions

- **Units:** kW, kWh and hours. Station power is non-negative, held in separate `p_in` (sink) and `p_rec` (source) arrays.
- **Determinism:** every campaign is seeded. Instance IDs follow the pattern `v2_test_n10_s<seed>`.
- **Evidence boundary:** outputs carry a `boundary` column, for example `SIM_DATA_PROFILE(DS05 MEASURED shapes; scaling+timing ASSUMED)`.
- **No silent fallback:** the `initial_plan` column records how each plan was made: `milp_e1`, `fifo_screened_ok` or `fifo_unscreened`.
