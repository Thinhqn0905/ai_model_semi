# UI change log — Dashboard V2 → V3

## V2 bugs (requirements §6) and how V3 fixes them
| V2 bug | V3 fix | Evidence |
|---|---|---|
| **Monthly Bill:** DataFrame had no `month` column | P07 reads `facility_md.csv` / `monthly.csv` through schema-checked adapters (`core/data.py`, `core/svc_econ.py`); a missing combination shows N/A with a reason | `tests/test_p07.py` |
| **FIN Comparison** read `tmp_pytest` fixtures ($10/$20/$30) | Explicit allowlist in `core/paths.py`; only the FIN-B campaign files `fin_fac_{gen,tou}_fx{0.21,0.24}` are read; fixtures are never on the runtime path | `test_core.py::test_allowlist_rejects_unknown_campaign`; golden `G-FIN-1/2` |
| **Overview** defaulted to old `rolling_v1` | P01 binds to the Run 4 default-engine campaigns (`run4_v2_e1_peak100`, facility/finance); there is no campaign folder override | `tests/test_p01_p08.py`; E2E `test_sidebar_selection_changes_kpis` |
| **Facility Load:** "data not available" | DS07 zip packaged at `data/ds07/Data_list.zip` with a relative path; P07 "Facility demand" tab shows DS07 + cell overlay | `screenshots/p07_economics_*` |
| **Schedule/Energy:** two policies selected, only one series drawn | P03 draws comparator and P0 in every panel; P04 Gantt shows before/after on the same workload and time axis | `tests/test_p02_p03.py` (both series asserted) |
| **AI Forecasting** showed old models only | P05 shows AI18 (T1, real inference) and RF (T2, saved-prediction replay) with run4 metrics | golden `G-AI-1..3` |
| **Engineer Approval:** no screening or state | `core/approval.py` state machine: PROPOSED → SCREENED_PASS / FAIL / MISSING → APPROVED / REJECTED; reason required; approve only after PASS; audit CSV | `tests/test_p04.py`; E2E success/failure tests |
| **Pipeline Run:** 0 approvals / 39 rejections presented as a demo | Default demo is the D021 engine: s50 success, s62 failure, s53 fallback. Live solve calls `v2_campaign.run_one`. The old s0 pipeline appears only under "Legacy (pre-D021)" | E2E P04 tests; `screenshots/p04_*` |
| **Tariff/Finance** showed raw metadata dataframes | Charts with provenance expanders; tariff availability table with reasons | `screenshots/p07_*` |

## Page mapping
| V2 page | V3 page |
|---|---|
| Overview | P01 Control Center |
| — | P02 Test Cell Monitoring (new: replay, station cards, M0–M4) |
| Energy | P03 Energy Management |
| Schedule, Engineer approval, Pipeline run | P04 Scheduling & Approval |
| AI forecasting | P05 AI Intelligence |
| — | P06 Electrical Safety (new) |
| Facility load, Tariff selector, Monthly bill, FIN comparison, Finance | P07 Facility & Economics |
| Baseline ladder, raw tables | P08 Research & Validation |

## Architecture (presentation separated from data)
```
app.py                  navigation (st.navigation, 8 pages), global sidebar state, offline banner
core/paths.py           the only file locations; explicit campaign allowlist
core/data.py            schema-checked loaders, paired bootstrap CI, violation steps/instances, matching ratio
core/replay.py          rebuild DS06 workload + archived schedule -> station traces + M0 ledger (backend functions only)
core/screening.py       E1 + bus-twin screening of archived or live plans (shared by P04/P06)
core/approval.py        approval state machine + audit log
core/svc_*.py           per-page services (energy, schedule, ai, safety, econ, overview)
core/finance_interface.py  WP-EC cost_model.csv validator (docs/wp_ec_interface.md)
core/export.py          scenario report export (Markdown/CSV, no absolute paths)
views/p01..p08          presentation only
src/regenate            unchanged copy of the research backend (ledger, MILP, rolling, replay, twin, billing, forecasting)
```

## Backend changes
- **Research backend:** none. `src/regenate` is an unchanged copy.
- **App-level code:** all new code is app-level (adapters and services).

## Changed against reported wording
- **Violation counts** are shown as steps and instances, replacing "13/100".
- **s62 AFE** is compared on the DC side: 21.04 kW against 20 kW, replacing "20.62 vs 20".
- **Step limit** is labelled planning-only.
- **1-min resolution sensitivity** is added as a DERIVED section on P03 and P06.

D022: bound n=100 corrected binning and D021 margin, facility and FIN-B; 1-min sensitivity is DERIVED. ToU cells are scheduled independently. Archived Run 4 remains superseded.
