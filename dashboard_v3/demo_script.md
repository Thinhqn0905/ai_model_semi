# Demo script (about 3.5 minutes) — ReGenATE Dashboard V3

**Start:** `start_dashboard.bat`, then open http://localhost:8501. The default page is Control Center, and every page shows the offline banner.

**Mode labels** (each shown on screen):
- **REPLAY:** archived campaign result.
- **INFERENCE:** packaged AI18 model run now.
- **PRED_REPLAY:** archived predictions.
- **LIVE SOLVE:** existing MILP called now.

| # | Time | Click | Expected result | Mode |
|---|---|---|---|---|
| 1 | 0:00 | **Control Center** (default) | Banner "OFFLINE SIMULATION / REPLAY". KPI cards show cell net energy saved **0.160 kWh/instance vs B2** [0.080, 0.229], R_match P0 43.2 % vs B2 32.9 %, violations "1 instance (1 step); B2 13 steps in 9 instances", billed MD reduction **15.12 kW** (10 cells, MV General), FIN-B **USD 3,482/yr gross, OPEX missing**. Each card carries an evidence label. | REPLAY |
| 2 | 0:20 | Sidebar **Comparator → B1 regen-to-AC** | Energy card changes to **3.077 kWh**. Say: "most of this is topology and in-rack reuse, not software". The MD card shows N/A because B1 was not simulated at facility level. Set the comparator back to B2. | REPLAY |
| 3 | 0:35 | **Data load / telemetry:** Test Cell Monitoring, then ▶ Play, then ▶\| step | The time chip advances and the 8 station cards change state (charging / discharging / rest) with signed kW. Module V and T are labelled MEASURED (DS05). M1 is shown as modelled, M3 and M4 as unavailable. | REPLAY (re-rendered from archived schedule) |
| 4 | 0:55 | **ETA:** AI Intelligence, tab "T1 · AI18 before start" | Prediction compared with the previous-cycle baseline. MAE **116.5 vs 290.7 min** on 2,210 held-out cycles. Tab "T2 · RF while running", then move the decision-time slider: the actual value appears only after the cycle ends. | T1 INFERENCE, T2 PRED_REPLAY |
| 5 | 1:20 | **Schedule:** Scheduling & Approval, workload **Success: s50** | Gantt before (B2) and after (P0) on the same time axis; 7 of 10 starts shifted. Objective hierarchy: tardiness, then energy, then peak. | REPLAY |
| 6 | 1:40 | **Screening:** click **Run electrical screening** | Chip "SCREENED PASS". The checks table shows AFE DC demand 14.65 kW against a 20 kW limit, pass. The step row is marked advisory. | re-computed screen on archived plan |
| 7 | 1:55 | **Review:** type a reason, then **Approve recommendation** | "APPROVED (simulated record)" and a new row in the audit trail. No command is sent. | simulated |
| 8 | 2:10 | **Failure:** workload **Failure: s62**, then Run electrical screening | "SCREENED FAIL — release blocked". AFE DC demand **21.04 kW > 20 kW**, 0.259 kWh unmet; the bus collapses in the twin. **Approve is disabled.** Enter a reason, then Reject: "REJECTED — prior plan stays active", and the audit row is written. | re-computed screen |
| 9 | 2:30 | (optional) tab **Live solve**, then ▶ Run live solve on s50 | Real progress text. After about 20 s the live rows appear next to the archived rows with diff 0. | LIVE SOLVE |
| 10 | 2:45 | **Electrical Safety** | PASS, FAIL and FALLBACK cases. The D021 closure (99/100) is shown separately from sizing (30/30). The **Resolution sensitivity** block shows P0 AFE shortfall in 1/50 instances at 15 min against 12/50 at 1 min, so independent protection is needed. | REPLAY + DERIVED |
| 11 | 3:00 | **Billing and economics:** Facility & Economics, tab "FIN-B economics", then set Support OPEX to 50000 | "Net benefit ≤ 0: no finite payback". With OPEX at 0 the payback is 1.21 y, labelled OPTIMISTIC with missing costs listed. | DERIVED |
| 12 | 3:20 | **Export:** Research & Validation, then **Export scenario report (Markdown)** | The report downloads with a timestamp, evidence categories, units, baseline and input parameters, and no absolute paths. | — |

**Key line for judges:** "The defensible value is electrical screening and billed-demand coincidence. The software-only energy increment over an existing shared DC bus is small, and it is not robust at 1-min resolution; we show that on the page rather than hide it."
