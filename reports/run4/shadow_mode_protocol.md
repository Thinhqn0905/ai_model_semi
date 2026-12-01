# One-cell read-only shadow-mode protocol

Status **NOT_VERIFIED**: no site data, site permission, or acceptance thresholds have been supplied. Scope is one compatible regenerative test cell, after confirming topology, existing reuse, vendor access, and production eligibility. Shadow mode reads authorized telemetry and MES data and logs recommendations only: no commands to PLC, MES, ATE, or equipment; no recipe, speed, duration, protection or running-test changes. Site engineers retain operational control. Agree the protocol and access with operations, quality, equipment engineering, OT/security and the vendor before collection. See `reports/run4/mentor_data_request.md`.

## Synchronized inputs and owners

Use a common clock, timestamp quality flags, time zone, missing-data flags and recorded calibration; document meter boundaries and conversion losses. Resolve gaps before analysis. Requested resolutions and duration are a protocol proposal, not site observations.

| Input | Minimum resolution / contents | Likely owner |
|---|---|---|
| Station power | Signed AC/DC profiles at 1 s where available, otherwise 1 min; include transitions, auxiliaries and residual after local/vendor reuse | Test / equipment engineering, metering |
| Flexibility and actual events | Job event timestamps at 1 min or finer; release, earliest/latest start, actual start/end, due date, priority, eligible stations, recipe and shift/resource restrictions | MES / production planning |
| M0 and M1 | Synchronized cell AC import/export and DC link power/voltage/current at 1 s where available, otherwise 1 min; retain faster protection-event logs as available | Facilities / electrical engineering |
| Production and quality | Timestamped completion, throughput, tardiness, lot results, FPY definition, failures, rework, test integrity and delivery, linked by job/lot; quality follow-up | Production / quality |
| Tariff and maximum demand | Actual contract, export, adjustments, invoice and meter convention; timestamped demand at actual billed interval and eligible periods | Energy procurement / finance |
| Equipment protection | Vendor limits and operating envelopes, independent protection settings/events, converter efficiencies versus load/direction and thermal conditions, topology and permissions; event timestamps at available protection resolution | Equipment vendor / electrical engineering / OT |

Collect 4-8 weeks including at least one complete billing cycle, representative shifts and peaks, plus quality follow-up; extend if the billing cycle or production coverage requires it. Owner and vendor confirm feasible access and resolution.

## Method and acceptance

Freeze the input and analysis plan, eligible windows, pre-specified non-inferiority margins and confidence level with site owners before analysis. Log time-stamped P0 recommendations alongside actual operations, input versions, feasibility checks, engineer approval/rejection and reasons; approvals are records only and never trigger control. Compare matched actual operation with a counterfactual P0 schedule using synchronized station profiles, measured conversion losses, constraints and 1-min energy scoring. Preserve job pairing and report paired confidence intervals for incremental M0 grid energy against actual operation; account for missing data and uncertainty. Aggregate to the site's actual eligible demand intervals and tariff to estimate billed maximum-demand effect; do not infer an invoice saving from peak kW alone. Counterfactuals depend on the assumption that shifted profiles and production outcomes remain valid: shadow observations alone cannot establish actual production non-inferiority or realized savings.

Advance only if the agreed energy criterion is met with paired CI, billed MD effect is evaluated under the actual tariff, and production parity non-inferiority on tardiness, throughput and FPY is demonstrated to the agreed margins with adequate follow-up. Real FPY and test integrity for unexecuted recommendations remain unverified in shadow; resolve this evidence gap through a separately approved controlled pilot rather than asserting a shadow pass. Require zero hard-limit violations in recommendations against approved limits and sufficient-resolution screening, engineer acceptance, and independently verified equipment protection. Protection remains independent of the scheduler; forecasts and modeled screens do not replace hardware interlocks.

Stop or suspend shadow collection on loss of read-only isolation, missing or unsynchronized critical data, unsafe or infeasible recommendations, unexplained protection events, production/quality concerns, or withdrawal of site authorization. Log and investigate, correct the cause and obtain site approval before resuming. A controlled pilot is a separate change-controlled decision after the shadow evidence and safety/access gates pass, with vendor and quality approval, independent protection, defined rollback and explicit authorization; production non-inferiority and realized effects must then be validated under the approved pilot.
