# R7_FINAL — propagate the D022 n=100 re-run into the final report and mentor documents
Account: .codex-A. Effort: medium.
Owner files: reports/final/Run4_Final_Evaluation_Report.md, reports/final/claims_ledger_mentor.md, reports/final/presentation_mentor_v2.md,
  reports/final/qa_mentor_v2.md, reports/run4/contribution_decomposition.md, reports/run4/d022_resolution.md (append a section only)
Read: AGENTS.md, scripts/codex/tasks/R7_common.txt, docs/decisions.md (D022), reports/run4/d022_resolution.md,
  runs/r7_d022_n100/summary.md (lead-produced summary of the n=100 re-run, all numbers with CIs and sources),
  reports/run4/production_parity.md, reports/run4/roi_conditions.md
Contract:
1. The n=100 re-run (Colab, `ai_runs/d022_rerun/`, corrected binning, D021 release configuration) supersedes the archived padded Run 4
   numbers for every headline it covers (cell energy/peak ladder, safety violations, facility billed MD 1/3/5/10 cells, FIN-B annual benefit
   and payback). Replace those numbers in all owner files with the values in runs/r7_d022_n100/summary.md, keeping the archived values only
   in one "superseded (padded binning)" note per file. Keep 1-min sensitivity statements from d022_resolution.md where the summary gives
   no new 1-min value.
2. Run4_Final_Evaluation_Report.md: update the executive summary, the cell results, safety closure, facility billing and economics
   sections; add a short "D022 correction" subsection; do not rewrite unrelated sections.
3. Never cite scripts/codex/tasks/*. Every changed number keeps value, unit, baseline, n, CI, boundary label and source path.
Gate: `grep -n "scripts/codex/tasks" <owner files>` returns nothing; list every replaced number (old -> new, file, line) at the end of
  d022_resolution.md under "Propagation log".

## Continuation (lead): finish what the previous run left as CONTINUE
1. Reconcile the remaining historical comparisons in Run4_Final_Evaluation_Report.md: every sentence that still uses an archived padded
   number (B2->P0 0.160 kWh / 3.66 kW, B1->P0 3.077 kWh / 4.54 kW, 10-cell MD 15.12 / 12.26 kW, FIN-B 3,482 / 3,071 USD, payback 1.2 / 1.4 y,
   1-cell MD 2.12 / 1.73 kW, 3- and 5-cell MD and FIN rows) must either use the D022 n=100 value from runs/r7_d022_n100/summary.md or sit
   inside the single "superseded" note. List leftovers you intentionally keep (e.g. historical Run 2/3 sections) with the reason.
2. Fix the propagation log in d022_resolution.md: file + section heading (not line numbers) for each replacement.
Gate: grep for the archived values listed in 1 returns only lines inside superseded notes or listed historical sections.
