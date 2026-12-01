# `runs/`

Campaign outputs are large and live on Drive under `MyDrive/semiexpo/ai_runs/`. Only small outputs that the reports cite are tracked here.

| Path | Content |
|---|---|
| `r7_d022_n100/summary.md` | **Release numbers** from the D022 n=100 re-run: configuration, cell ladder with paired CIs, 1-min re-score, facility billed MD (1/3/5/10 cells, General and ToU), FIN-B, sha256 bindings and the multi-cell ToU note |
| `r7_fpy/recipe_check.csv` | Recipe invariance per instance and method, from `scripts/test_condition_integrity.py` |
| `r7_fpy/bus_check.csv` | DC bus twin result per instance for B2 and P0: approved, v_min, v_max, peak current, violation kinds |

To re-run the scripts, copy the full D022 folder from Drive `ai_runs/d022_rerun/` into `runs/r7_d022_n100/`. It contains `results.csv`, `schedules.parquet`, `rescore_1min.csv`, `fac_*` and `fin_fac_*`.
