# R7_STORY — simplified presentation storyline + Q&A aligned with the mentor (markdown only, no pptx)
Account: .codex-B. Effort: medium.
Owner files: reports/final/presentation_mentor_v2.md (new), reports/final/qa_mentor_v2.md (new)
Read: AGENTS.md, scripts/codex/tasks/R7_common.txt, reports/run4/lead_verification_2026-11-30.md, reports/final/presentation_run4.md,
  reports/final/qa_backup_run4.md, Instruction/Mentor_Feedback.md, reports/run4/demonstrator_v2.md (dashboard pages only)
Contract:
1. presentation_mentor_v2.md: 10-12 main slides + 4-6 backup, each with: title, 3 bullets max, one visual suggestion (existing figure path or
   dashboard page P01-P08), numbers with boundary label + source, speaker note <= 3 lines. Story built on the mentor's 4 points:
   Problem (regenerative equipment already recovers energy; timing mismatch leaves extra reuse) -> Solution (coordinate only permitted start
   times, test unchanged) -> Safety & production first (engineer approval, independent protection, recipes never changed) -> Next proof
   (read-only shadow mode at one compatible cell, then incremental energy, production parity, ROI before any controlled deployment).
   Mandatory slides: "What is measured / simulated / to be validated" (3 columns); "Where the value comes from" (hardware vs shared DC vs
   scheduling vs AI shown separately, never summed); "AI: honest contribution" (ETA MAE 290.7->116.5 min AI18, 154.4->62.0 min RF; no
   downstream energy gain; advisory only); "ROI is conditional" (USD 4,220 estimate, 1.2 y only for 10 cells and known CAPEX; missing costs).
   Use only numbers from the read files; mark any number touched by D022 (B1->P0, B2->P0, safety) with "(subject to D022 correction)".
2. qa_mentor_v2.md: 15-20 likely judge/mentor questions with short honest answers + source (incl. "is this proven at a factory?", "why AI if
   it gives no energy gain?", "what if FPY drops?", "payback?", "s62 violation?", "1-min vs 15-min?").
Gate: both files exist; grep finds none of the forbidden words in result statements; every slide has a boundary label for each number.

## Revision 2 (lead review of the first pass — do this now; keep the structure, fix the content)
Additional Read: reports/final/claims_ledger_mentor.md, reports/run4/d022_resolution.md, runs/r7_d022/summary.csv,
  reports/run4/roi_conditions.md, reports/run4/production_parity.md, reports/run4/shadow_mode_protocol.md, reports/run4/ai_eta.md,
  reports/run4/facility_billing.md (10-cell table only).
Defects to fix:
1. Never cite scripts/codex/tasks/* as a source. Cite the report or data file that holds the number (e.g. reports/run4/ai_eta.md for ETA MAE).
2. Do not write "sample size NOT_VERIFIED" when n is known: ETA T1 n=2,210 cycles, T2 n=24,141 samples; cell ladder n=100 (n=50 for D022
   rescoring); facility MD n=70 facility-months (10 cells).
3. Main slides must carry the approved headline numbers from claims_ledger_mentor.md "approved wording" (cell energy and peak vs B2/B1 with
   CI and the D022-corrected values from d022_resolution.md; 10-cell billed MD B2->P0 15.12 / 12.26 kW; safety 99/100 with the s62 DC
   wording; ROI sensitivity from roi_conditions.md; production parity from production_parity.md). Remove "(subject to D022 correction)"
   where d022_resolution.md now gives the corrected value; keep it only where no corrected value exists.
4. Visual per slide must fit the content (P01 overview, P03 energy/ladder, P04 scheduling+approval, P05 AI, P06 safety, P07 economics,
   P08 research; or an existing figure under reports/run4/figures/).
Gate: as before, plus `grep -n "scripts/codex/tasks" reports/final/presentation_mentor_v2.md reports/final/qa_mentor_v2.md` returns nothing.
