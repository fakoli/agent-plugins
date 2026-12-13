# Measuring a swarm

Use available State, review and CI records first. During execution record
missing milestones in an authorized private run artifact or the handoff.
Keep raw prompts, logs, credentials and personal identifiers out. A missing
signal is unknown. Measurement must never delay work or authorize a decision.

## What to record

- For each task attempt, record UTC times, PRD revision, qualified task,
  claim generation, optional group, base and head. Mark first confirmed
  eligibility, claim, submission, acceptance, landing and reconciliation.
  Track waits for dependencies, conflicts, slots, runners or owner decisions
  separately. Label a first observation if actual readiness time is unknown.
- For each stage, record role, harness, capacity, queued/start/end times,
  outcome and a stable run or case reference. Include specialist readiness,
  review rounds, CI attempts, proof executions and verified reuse. Distinguish
  changed heads, execution failures, cancellations and confirmed defects.
  Track the first stage that caught each distinct problem and any later escape.
- Where available, count input, cached input and output once per response.
  Subtract cached tokens only from inclusive input. Report coverage and
  exclude unknown usage from totals. Leave external harness costs unknown
  without matching telemetry.

## Compare the next three comparable groups

Match the baseline on risk, size and client count. Hold model, effort,
capacity, checks and review depth fixed. Record deviations. Compare the
whole dependency chain when a shared contract lands separately.

| Question | Measure |
| --- | --- |
| Did work move faster? | Distinct accepted tasks per wall-hour from first claim to final reconciliation, median PR age and time from open to final head. |
| Did ready work wait? | Eligible-to-claim time, ready-to-start delay per role, specialist finish spread, and time with runnable work and unused slots. |
| Did review cost fall? | Rounds per merge, uncached review input per accepted task, proof runs versus reuses, green CI runs per merge and failed or cancelled attempts. |
| Did quality hold? | Required gates passed on each merged head, distinct late or escaped defects, regressions caught by stage and timing misses under comparable load. |

Report sample counts and missing data. Count shared runs once and never add
overlapping durations to wall time. Treat PR stabilization as a proxy with
several causes. Investigate late defects or skipped gates before expanding
the pilot. Consider more slots only if eligible work still queues behind
busy slots. Three groups alone cannot establish a causal speedup.
