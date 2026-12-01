# ReGenATE

**Production-first energy coordination for regenerative test cells.**
SEMI TECH Zoomers Challenge 2026 · SEMIEXPO · Group 17 – Pod 4 · University of Science, VNU-HCM

ReGenATE is a research prototype. Its software shifts only the permitted start times of jobs in a regenerative test cell, so that one station's discharge (returned DC power) feeds another station's charge over a shared DC link. Recipes, test durations and running tests are never changed. Every plan is screened electrically and approved by an engineer. Learned models estimate finish times (ETA) for operators; they do not drive the schedule.

The reference application is a battery-cycling cell (Chroma 17020-type, 8 stations × 6 kW, 48 kW modelled). All cell results are **simulations on measured battery cycles**. Transfer to a semiconductor site has not been validated; that is the purpose of the shadow-mode protocol (see [Validation roadmap](#validation-roadmap)).

---

## Table of contents

1. [Key results](#key-results)
2. [How it works](#how-it-works)
3. [Evidence labels](#evidence-labels)
4. [Repository layout](#repository-layout)
5. [Tech stack](#tech-stack)
6. [Prerequisites](#prerequisites)
7. [Getting started](#getting-started)
8. [Running the dashboard](#running-the-dashboard)
9. [Reproducing the results](#reproducing-the-results)
10. [Testing](#testing)
11. [Data sources](#data-sources)
12. [Validation roadmap](#validation-roadmap)
13. [Known limitations](#known-limitations)
14. [Troubleshooting](#troubleshooting)
15. [Documentation index](#documentation-index)
16. [Team and license](#team-and-license)

---

## Key results

Release campaign **D022 n=100**: energy-conserving 15-minute binning, D021 release configuration (P0 plans against an 18 kW AFE margin and is scored at 20 kW), 100 paired workloads.

- **Cell results:** SIMULATED (SIM_DATA_PROFILE), paired 95% confidence intervals. Source: [`runs/r7_d022_n100/summary.md`](runs/r7_d022_n100/summary.md).
- **Facility results:** simulated cells overlaid on measured DS07 factory loads, which are not synchronised with the cells; factory-clustered 95% confidence intervals.

| What | Result | Comparison |
|---|---|---|
| Software increment, energy (15-min grid) | **0.212 kWh/workload** [0.167, 0.255] | P0 vs shared-DC FIFO (B2) |
| Software increment, energy (1-min re-score) | −0.047 kWh [−0.205, 0.089]: **not significant** | same schedules |
| Software increment, cell peak import | **3.47 kW** [2.81, 4.13]; 1.84 kW [1.20, 2.45] at 1 min | P0 vs B2 |
| Combined shared DC + scheduling | 2.883 kWh/workload [2.776, 2.989] | P0 vs regeneration-to-AC (B1) |
| Electrical violations, 15-min ledger | P0 **0/100**; B2 7 steps in 5/100 | – |
| AFE shortfall, 1-min re-score | P0 22/100; B2 49/100 | planning limits are not protection |
| Production cost of coordination | tardiness +0.050 h [0.016, 0.090]; makespan +0.33 h | P0 vs B2 |
| Test-condition integrity (FPY proxy) | recipes unchanged 100/100; DC bus twin P0 100/100, B2 95/100 | assumed twin parameters |
| Facility billed demand, 10 cells | **8.46 kW** [6.89, 10.14] MV General; 3.33 kW [1.48, 5.11] MV ToU | B2 → P0 |
| Modelled annual benefit, 10 cells | **$1,983/yr** [1,629, 2,361]; simple payback **2.1 years** | MV General, FX 0.21, CAPEX $4,220, OPEX not included |
| One cell | $271/yr, payback 15.6 years | not economic alone |
| ETA error (AI18 / Random Forest) | MAE −60% (290.7 → 116.5 min; 154.4 → 62.0 min) | MEASURED on DS05 hold-out |
| AI effect on energy or billing | **none demonstrated**; perfect-information headroom only 0.091 kWh | AI is advisory (NO-GO for control) |

**What the results mean**

- The main value of the software is **peak and billed-demand reduction**.
- The kWh saving comes mainly from the shared-DC hardware path. The scheduling-only kWh increment is not robust at 1-minute resolution.
- Hardware protection remains independent and mandatory.
- Archived Run 4 numbers (padded binning) are superseded. See [`reports/run4/d022_resolution.md`](reports/run4/d022_resolution.md) and decision D022 in [`docs/decisions.md`](docs/decisions.md).

---

## How it works

```text
 [OK]  measured input        [SIM] simulation only        [--] not built / site only

 +--------------------+     +------------------------+     +----------------------+
 | Test cell          |     | Edge / on-prem host    |     | Engineer             |
 | 8 stations, DC/DC  | --> | energy ledger (M0..M3) | --> | review + approve     |
 | shared DC link     |     | P0 rolling MILP  [SIM] |     | (audit trail)        |
 | AFE 20 kW  -> M0   |     | E1 + bus twin    [SIM] |     +----------------------+
 +--------------------+     | ETA advisory     [OK]  |               |
          ^                 +------------------------+               v
          |                                                read-only shadow  [--]
          +---- independent hardware protection (always authoritative) ----+
```

1. **Inputs.** Each job has a release time, a due date, a deadline, eligible stations and a nominal profile. The nominal profile is the previous cycle of the same recipe.
2. **P0-E1-Peak.** A rolling mixed-integer program (HiGHS) chooses one start time and one station per queued job. It replans every 15 minutes and on job events. Objectives are lexicographic: total tardiness, then net grid kWh at the cell meter M0, then peak import.
3. **E1 constraints.** AFE ≤ 20 kW (planned with an 18 kW margin), shared link ≤ 32 kW, and net residual step ≤ 10 kW per slot.
4. **Screening.** A fine-step DC bus twin checks the 380–420 V window and the 80 A link limit. If a plan fails, the system rechecks the prior accepted plan, then a screened FIFO fallback, and otherwise withholds the recommendation.
5. **Engineer approval.** Nothing is sent to equipment. The demonstrator writes a simulated audit record only.

**Baseline ladder.** All rungs use matched instances.

| Rung | Description |
|---|---|
| B0 | Dissipative load |
| B1 | Regeneration to AC |
| B1p-OPT | Optimised in-rack reuse |
| B2 | Shared DC with FIFO starts |
| P0 | Shared DC with ReGenATE scheduling |
| ORACLE | Perfect knowledge of durations |

The rungs are reported as separate contrasts and are never added together.

---

## Evidence labels

Every number in this repository carries a boundary label.

| Label | Meaning |
|---|---|
| `MEASURED` | Real data from a public dataset (DS05 battery cycles, DS07 factory loads) |
| `SIM_DATA_PROFILE` | Simulation using profiles taken from measured traces, with assumed scaling and timing |
| `SIM_ASSUMED_PROFILE` | Simulation on assumed power profiles (early benchmark, Run 1–2) |
| `DERIVED` | Computed from the above (economics, re-scoring) |
| `VENDOR_REPORTED` / `SOURCE_REPORTED` | Third-party figures, never presented as ReGenATE results |
| `TO_BE_VALIDATED` / `NOT_VERIFIED` | Requires site data, or a binding is missing |

---

## Repository layout

Each folder has its own `README.md` with details.

| Folder | Purpose |
|---|---|
| [`src/regenate/`](src/README.md) | Python package: data loaders, electrical ledger, MILP scheduler, simulation, forecasting, economics, evaluation campaigns, figures |
| [`dashboard_v3/`](dashboard_v3/README.md) | **Current demonstrator**: Streamlit app, 8 pages, D022 campaign, unit, golden and E2E tests |
| [`app/`](app/README.md) | Earlier Run 4 Streamlit dashboard (superseded by `dashboard_v3`) |
| [`scripts/`](scripts/README.md) | Stand-alone analysis scripts: D022 re-scoring, contribution ladder, production parity, ROI, FPY proxy, figure collection |
| [`tests/`](tests/README.md) | pytest suite for the `regenate` package |
| [`configs/`](configs/README.md) | YAML configs for the synthetic benchmark, economics and grounded electrical parameters |
| [`data/`](data/README.md) | Tracked metadata only: dataset registry, tariff definitions, vendor notes. Raw data is not committed |
| [`docs/`](docs/README.md) | Decisions log (D001–D022), system and cell specifications, runbook, traceability |
| [`reports/`](reports/README.md) | Final report, mentor documents, per-run reports, figures, screenshots |
| [`runs/`](runs/README.md) | Small tracked run outputs (D022 summary, FPY-proxy checks); other runs are local or on Drive |
| [`results/`](results/README.md) | Tracked AI benchmark metrics (DS05 branch C) |
| [`notebooks/`](notebooks/README.md) | Colab command sequence for DS05 download, processing and campaigns |
| `RELEASE.md` | Release freeze, environment and reproduction notes |
| `requirements.txt` | Python dependencies for the package and the legacy app |
| `pytest.ini` | pytest configuration (`pythonpath = src`, `testpaths = tests`) |

---

## Tech stack

- **Language:** Python 3.10 or 3.11 (tested 3.10.11 and 3.11.9 on Windows 11; Colab for long campaigns)
- **Optimisation:** HiGHS (`highspy`, through `scipy.optimize.milp`); OR-Tools for auxiliary checks
- **Data:** pandas, NumPy, PyArrow (Parquet)
- **Forecasting:** LightGBM (AI18), scikit-learn (Random Forest), a small causal TCN
- **Simulation:** NumPy fine-step DC bus twin, SimPy discrete-event replay
- **Dashboard:** Streamlit and Plotly; Playwright (Chromium) for end-to-end tests and screenshots
- **Packaging:** PyInstaller launcher (`dashboard_v3/scripts/launcher.py`) for a Windows desktop shortcut

There is no web deployment. The demonstrator runs offline on a local machine and is never connected to a factory, PLC, MES or ATE.

---

## Prerequisites

- Python 3.10 or 3.11, with `pip` and `venv`
- Git
- About 1 GB of free disk space for processed data and the dashboard data folder
- Optional: a Google account with Colab and Drive for the long campaigns and the DS05 pipeline
- Optional: Chromium via Playwright, for E2E tests and screenshots

---

## Getting started

### 1. Clone

```bash
git clone https://github.com/Thinhqn0905/ai_model_semi.git
cd ai_model_semi
```

### 2. Create an environment and install dependencies

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = 'src'
```

Linux, macOS or Colab:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src
```

`PYTHONPATH=src` makes the `regenate` package importable without installation. `pytest` sets it automatically through `pytest.ini`.

### 3. Get the data

Raw and processed data are **not** committed (see [`data/README.md`](data/README.md)). Two sources:

- **Public datasets.**
  - DS05 Loughborough battery sweat tests: Figshare 28732490 v2, CC BY 4.0.
  - DS07 Korean factory loads: Figshare 14822256 v9, CC BY 4.0.
  - Download them with `python scripts/download_public_data.py <article> <version> <out_dir>` (for example `28732490 2 data/raw/ds05`) or the Colab sequence in [`notebooks/colab_pipeline.md`](notebooks/colab_pipeline.md).
  - Processed DS05 goes to `data/ds05_proc/`.
- **Campaign outputs.**
  - The release campaigns live on the team Drive under `MyDrive/semiexpo/ai_runs/`. The D022 release is in `ai_runs/d022_rerun/`.
  - Copy the folder to `runs/r7_d022_n100/` to re-run the scripts in `scripts/`.

Treat downloaded files as untrusted data: never execute code from them.

### 4. Check the installation

```bash
python -m pytest -q
```

---

## Running the dashboard

The current demonstrator is `dashboard_v3/`. It needs its `data/` folder (177 MB, not committed; checksums are listed in `dashboard_v3/input_manifest.csv`).

```powershell
cd dashboard_v3
start_dashboard.bat            # first run creates .venv, installs requirements, opens http://localhost:8501
```

Or manually:

```powershell
cd dashboard_v3
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

| Page | What it shows |
|---|---|
| P01 Control Center | Scenario selector and KPI cards, each with its baseline, unit and evidence label |
| P02 Test Cell Monitoring | 8-station replay with play, step and seek |
| P03 Energy Management | Ledger, Sankey, baseline ladder, 15-min vs 1-min sensitivity |
| P04 Scheduling & Approval | Gantt chart before and after; screening; approve or reject with audit trail (s50 pass, s62 blocked) |
| P05 AI Intelligence | AI18 and Random Forest ETA (advisory) |
| P06 Electrical Safety | E1 limits, bus twin, 1-min AFE sensitivity |
| P07 Facility & Economics | DS07 billed maximum demand, multi-cell, tariffs, FIN-B calculator |
| P08 Research & Validation | Ladder, AI NO-GO, provenance, limitations |

Environment overrides:

- `REGENATE_V3_DATA` sets the data folder (default `dashboard_v3/data`).
- `REGENATE_V3_RUNTIME` sets the writable audit and export folder (default `dashboard_v3/runtime`).

---

## Reproducing the results

All commands run from the repository root with `PYTHONPATH=src`. They overwrite their output folders, so back those up first. Long campaigns were run on Colab (2 vCPU). Exact historical runtimes are not recorded.

### Release campaign (D022, n=100)

```bash
python -m regenate.evaluation.v2_campaign --proc data/ds05_proc --out runs/v2_d022_n100 \
    --seeds $(seq 0 99) --split test --n_jobs 10 --n_stations 8 --flex 0.25 --time_limit 20 --peak \
    --prm '{"P_afe_max":20,"P_link_max":32,"dP_step_max":10}' \
    --plan_prm '{"P_afe_max":18,"P_link_max":32,"dP_step_max":10}' \
    --methods B1 B2 B1p-OPT ORACLE P0 --workers 2
```

The configuration matches `runs/r7_d022_n100/summary.md`. JSON keys are `ElecParams` fields (`src/regenate/electrical/ledger.py`). The facility step (`regenate.evaluation.facility`) and the finance step (`regenate.economics.fin_facility`) read the campaign's `results.csv` and `schedules.parquet`; see [`docs/handoff_run4.md`](docs/handoff_run4.md).


### Analysis scripts (fast, local)

| Command | Output |
|---|---|
| `python scripts/verify_resolution.py runs/r7_d022/rescored.csv` | Re-scores archived schedules at 15 min padded, 15 min conserving and 1 min; also writes `summary.csv` |
| `python scripts/contribution_ladder.py` | `runs/r7_claims/ladder.csv`: separate rung contrasts (archived campaign, regression check) |
| `python scripts/production_parity.py` | `runs/r7_site/parity.csv`: tardiness, makespan and completion |
| `python scripts/roi_conditions.py` | `runs/r7_roi/roi_table.csv`: conditional ROI from the D022 FIN-B outputs |
| `python scripts/test_condition_integrity.py` | `runs/r7_fpy/`: recipe invariance and DC bus twin, about 15 min |

### Earlier benchmark (synthetic, Run 1–2)

```bash
python -m regenate.data.generator --config configs/bench_v1.yaml
python -m regenate.evaluation.oracle_campaign --out runs/oracle_v1 --n 10 --seeds 0 1 --scenarios S1 S2 S3 --flex 0 0.25 1
python -m regenate.evaluation.rolling_campaign --bench data/generated/bench_v1 --oracle runs/oracle_v1/results.csv --out runs/rolling_v1
```

See [`docs/runbook.md`](docs/runbook.md) for every documented command. Some entry points have no argument parser, so `--help` starts the workload. The runbook lists them.

---

## Testing

| Suite | Command | Scope |
|---|---|---|
| Package | `python -m pytest -q` (repo root) | Ledger, MILP, bus twin, replay, loaders, forecasting, economics, billing, campaigns, figures (40 test modules) |
| Dashboard unit, integration and golden | `cd dashboard_v3 && python -m pytest -q -m "not e2e"` | 86 tests, including golden values for the D022 campaign |
| Dashboard E2E | `cd dashboard_v3 && python -m pytest -q -m e2e tests/e2e` | 13 Playwright tests on a live Streamlit server |

Notable regression tests:

- `tests/test_bench_v2_bin.py`: energy-conserving binning (D022).
- `tests/test_ledger.py`: M0 energy balance.
- `tests/test_milp.py`: lexicographic objective and E1 constraints.
- `tests/test_bus_twin.py`: voltage window and negative controls.

---

## Data sources

| ID | Dataset | Use | License |
|---|---|---|---|
| DS01 | CMC 2026 hybrid flow-shop instances | Scheduling precedent and benchmark | MIT |
| DS02 | SHIFT2DC LVDC telemetry (Zenodo 18524234) | Bus and AFE behaviour | CC BY 4.0 |
| DS03 | Chroma 62000D / 63700, TI design datasheets | Efficiency grounding | Source terms |
| DS04 | SME machine loads | Forecasting benchmark | Local partner files, not redistributed |
| DS05 | Loughborough second-life battery sweat tests (Chroma 17020 cycler) | Measured cycles for ETA and cell replay | CC BY 4.0 |
| DS06 | ReGenATE cell replay derived from DS05 | Simulated workloads | Derived |
| DS07 | Korean manufacturing factory loads, 10 factories × 7 months | Facility billed demand | CC BY 4.0 |
| DS08 | EWELD customer interval loads | Audited, unused | CC BY 4.0 |

Tariffs are counterfactuals: Malaysia TNB RP4 (MV and HV, General and ToU), plus Vietnam and Singapore definitions in `data/tariffs/`. The full registry is in [`reports/run4/dataset_registry.md`](reports/run4/dataset_registry.md).

---

## Validation roadmap

The industrial go/no-go gate is a **read-only shadow mode** at one compatible real cell: 4–8 weeks covering at least one full billing cycle. During shadow mode, P0 logs recommendations next to actual operation and sends no commands.

**Data needed**

- Synchronised station power and meters (M0, M1)
- Permitted start windows
- Production and FPY records
- The actual tariff
- Vendor protection limits

**Go:** a measured incremental benefit against the site's own B1 or B2 baseline, production and FPY within tolerance, and protection qualified.

**Stop:** savings disappear, FPY moves, or full site costs miss the hurdle.

Protocol: [`reports/run4/shadow_mode_protocol.md`](reports/run4/shadow_mode_protocol.md). Partner data request: [`reports/run4/mentor_data_request.md`](reports/run4/mentor_data_request.md).

---

## Known limitations

- **Simulation, not site evidence.** Battery cycles stand in for semiconductor tests. DS06 scaling, timing and electrical ratings are assumed.
- **Resolution sensitivity.** The 15-minute grid hides 1-minute peaks. The scheduling kWh increment is not significant at 1 minute.
- **Facility overlay is unsynchronised.** Cells are scheduled independently, not against the facility meter, so ToU benefit does not grow with cell count.
- **Economics are gross.** OPEX, installation, integration and requalification costs are not priced. The tariffs are Malaysian, applied to Korean loads.
- **Mixed configuration change in the release re-run.** The re-run changed both binning and the AFE planning margin; their separate effects are not isolated.
- **Bus twin parameters are assumed.** The twin is not a protection system. Independent hardware protection is mandatory.
- **FPY is not computed.** Only the test-condition proxy exists; real FPY needs pilot data.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: regenate` | Set `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH='src'`), or run through `pytest` |
| Dashboard shows "data folder missing" | Copy the dashboard data into `dashboard_v3/data/` or set `REGENATE_V3_DATA` |
| `FileNotFoundError: data/ds05_proc/...` | Run the DS05 processing step in [`notebooks/colab_pipeline.md`](notebooks/colab_pipeline.md) |
| A campaign command starts running when called with `--help` | Expected for modules without a parser; see [`docs/runbook.md`](docs/runbook.md) |
| Playwright E2E fails to launch | `python -m playwright install chromium` |
| Unicode errors on the Windows console | `set PYTHONIOENCODING=utf-8` |
| MILP time limits differ from reports | Campaigns use a 20 s limit on Colab 2 vCPU; slower machines may return time-limited incumbents, which are flagged in `results.csv` |

---

## Documentation index

| Document | Content |
|---|---|
| [`reports/final/Run4_Final_Evaluation_Report.md`](reports/final/Run4_Final_Evaluation_Report.md) | Final evaluation report, including the D022 correction |
| [`reports/final/claims_ledger_mentor.md`](reports/final/claims_ledger_mentor.md) | Every headline claim, with category, boundary, source and approved wording |
| [`reports/final/presentation_mentor_v2.md`](reports/final/presentation_mentor_v2.md) | Presentation storyline |
| [`reports/final/qa_mentor_v2.md`](reports/final/qa_mentor_v2.md) | Prepared Q&A |
| [`reports/run4/d022_resolution.md`](reports/run4/d022_resolution.md) | Binning error, resolution sensitivity, propagation log |
| [`reports/run4/contribution_decomposition.md`](reports/run4/contribution_decomposition.md) | Hardware, topology, scheduling and AI shown separately |
| [`reports/run4/production_parity.md`](reports/run4/production_parity.md) | Production cost and test-condition integrity |
| [`reports/run4/roi_conditions.md`](reports/run4/roi_conditions.md) | When the ROI holds |
| [`docs/decisions.md`](docs/decisions.md) | Decision log D001–D022 |
| [`docs/system_spec.md`](docs/system_spec.md), [`docs/target_cell_spec.md`](docs/target_cell_spec.md) | System and reference cell specifications |
| [`RELEASE.md`](RELEASE.md) | Release freeze and reproduction notes |

---

## Team and license

Group 17 – Pod 4, University of Science, VNU-HCM:

| Member | Role |
|---|---|
| Thinh Pham | Lead, AI |
| Kim Nguyen | System and scheduling |
| Thong Nguyen | Prototype and demonstration |
| Chau Ngo | Application and dashboard |
| Thu Nguyen | Cost and economics |

Code is released for the SEMI TECH Zoomers Challenge 2026 evaluation. Third-party datasets keep their own licenses (table above). DS01 base code is MIT (Quanh et al., 2026). Vendor and tariff documents are referenced, not redistributed.
