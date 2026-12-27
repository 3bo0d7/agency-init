# Pre-registration: <test name>

Fill this in BEFORE launching anything. Append the result table afterwards;
never rewrite the criteria.

- **Date / owner:**
- **Hypothesis:** <what we expect and why>
- **Variable under test:** <the ONE thing changed; everything else identical>
- **Baseline arm / candidate arm:** <exact configs, model/build/version>
- **Task set:** <exact task IDs + inventory: file count / size / docs>
- **Command(s) + env:** <exact command; env vars; pins: repo commit, dataset rev>
- **Caps:** <per-stage timeout + outer timeout> (outer > sum of stage caps)
- **Success criteria (pre-registered):** <measurable; binary where possible>
- **Decision rule:** <e.g. candidate adopted ONLY IF it beats baseline on the
  pre-registered metric; tie -> keep plain baseline; critical fail -> reject>
- **Expected outcome:** <what we predict, including "quality unmeasured">
- **Spend statement:** <no paid calls / budget cap + approval reference; judge
  env placeholder only>
- **Evidence paths:** <log, summary/sweep record, metrics, trajectories,
  output inventory, cost ledger>
- **Isolation:** <fresh run dir/namespace; archived prior state>
- **Rollback / restore:** <tested restore script or "n/a">

## Result (append after the run)

| Criterion | Result | Evidence |
|---|---|---|
| <criterion 1> | PASS / FAIL / NOT MEASURED | <path> |
| <criterion 2> | ... | ... |

- **Verdict:** <PASS / PASS WITH CAVEATS / FAIL> - <one-line reason>
- **Speed multiplier:** <candidate wall / baseline wall>
- **Token multiplier:** <candidate final tokens / baseline final tokens>
- **Reliability:** <cap hits, crashes, retries, partial outputs>
- **Quality:** <graded by independent judge/reviewer> or **UNMEASURED**
- **Adopt / skip:** <adopt as default / optional on-request only / skip>
