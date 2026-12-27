# Verdict report: <test or comparison name>

**Verdict (first line):** <ADOPT / PASS WITH CAVEATS / SKIP / DO NOT ADOPT>
- <one-sentence reason>

## Measurements

| Metric | Baseline | Candidate | Ratio |
|---|---|---|---|
| Wall time (median / per run) | | | |
| Final tokens | | | |
| Cap hits / crashes / retries | | | |
| Partial outputs | | | |
| Deliverables (count / size) | | | |
| Quality score | | | |

## Reliability notes

- Runs: <n>; caps hit: <n>; transient failures + retries: <list>; partial
  deliverables kept: <list>. Do not hide these behind "attempts=1".
- Confounds / caveats: <contention, task size, build differences, single-slot
  effects, etc.>

## Quality

- Graded by: <independent judge/reviewer + method> or **UNMEASURED**.
- Deliverable existence != quality; self-reported reasoning != grading.
- Spend: <usd 0.0 / judge never invoked / approved budget reference>.

## Decision rule check

<Apply the pre-registered rule literally; state the rule and whether it was met.>

## Evidence paths

- <run dir / log / summary / metrics / trajectories / outputs / ledger>

## Next action

<adopt as default / keep optional on-request only / skip; what would justify
re-testing>
