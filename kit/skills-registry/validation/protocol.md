# Skill validation protocol - security pre-check + full A/B cull

Codified from the skill-culling protocol (protocols s2) + scorecard v1 skill
A/B slots + the M4/M6/M7 grading discipline.

## The full A/B cull (per skill)

0. **Security pre-check** (mandatory, see next section) - recorded before the
   design is written or any run starts.
1. **Pre-register** (before any run, logged in DECISIONS + the test design):
   - **Task set:** 2-4 representative tasks for the skill's field, frozen.
   - **Baseline arm:** the same tasks with the skill NOT loaded (plain agent).
   - **Candidate arm:** the same tasks with the skill loaded.
   - **Criteria + threshold:** the pre-registered metric and the bar to win
     (e.g., "fixes meaningful errors without new criticals, OR matches quality
     at lower effort"). The skill does NOT set or change its own criteria.
   - **Expected direction:** what a win would look like, stated in advance.
2. **Run both arms** on the same model/tools/budget, alternating first-mover,
   fresh sessions. Single inference slot -> strictly sequential.
3. **Grade independently:** a fresh reviewer (never the producer) scores under
   the pre-registered criteria, blinded where the output is subjective.
   Block-counts verified against the brief.
4. **Verdict:**
   - **WIN** (beats baseline on the metric) -> status VALIDATED, evidence linked.
   - **TIE at lower effort** -> keep the SIMPLER design (usually = don't adopt
     the skill); record the tie (status UNTESTED / on-request only).
   - **LOSS** -> status EXCLUDED/REJECTED **with reason**; the skill is culled
     from active use (losers get deleted, not archived-and-forgotten).
   - **Invalid run** (contamination, infra error) -> logged with cause, kept as
     evidence, re-run. A controls-working story, not a waste.
5. **Record** the result in the category file + the capability registry
   promotion history. Update status + last-validated date.

## Mandatory security pre-check (step 0 - before any lead is tested or installed)

A lead is NOT tested, installed, or given to a worker until this is done and
its verdict is recorded (in the registry/to-be-tested list + a pre-check note).

1. **Pin provenance:** repo metadata for the canonical repo (stars, license,
   last push, archived, owner identity; search to resolve unknown owners). For
   an installed copy, compare against upstream (raw fetch/hash): provenance
   must be a canonical repo, never a name-squatter.
2. **Download to scratch, never execute:** zip for small repos; blobless
   sparse clone (text/code/skill files only) for large ones.
3. **Static scan:** inventory + HIGH/MEDIUM/LOW pattern hits with snippets +
   external hosts. Look for pipe-to-shell installs, base64/encoded boot
   commands, browser-cookie or credential-store access, exfiltration
   endpoints, auto-run hooks, install scripts.
4. **Triage HIGH hits in skill/plugin files only** (SKILL.md, plugin.json,
   package.json, hooks/, scripts/ under skill dirs): read each hit. Known
   benign classes: security docs/threat models, test fixtures, placeholder
   keys (e.g. `AKIAIOSFODNN7EXAMPLE`), "cookies" in UI checklists.
5. **Read the manifests, installers and hooks** for anything you would run.
6. **Verdict:** `CLEAR` (clean) / `LOW` (benign after read) / `MEDIUM`
   (usable only with stated restrictions: no installer, no hook, no
   credential/cookie mode, read script first) / `HIGH` (manual review, do not
   install). Only CLEAR / LOW / MEDIUM-with-restrictions may be sandbox-tested.
7. **Limits:** pattern scan + targeted manual read, snapshot at the checked
   date, nothing executed. It clears a lead for *testing*, not adoption. Re-run
   if the repo pushed since, and before installing anything.

## Outdated check (run before validating)

For each catalogued skill, check whether it is stale:
- Is there a newer version / a better skill in the same field? (repo activity,
  recent releases, blog/social signals.)
- Does it duplicate something already validated? (duplication -> EXCLUDED.)
- Has the underlying platform/tooling changed under it?
Mark stale skills **OUTDATED** with a note + the replacement, so the project
does not come back to them. Outdated != deleted: the record stays as a signal.

## Visual / design validation (the hard case)

Design & UX skills produce subjective output. Validate them with a **rubric +
blind review + artifact comparison**, not vibes:

1. **Pick a rubric** before running - e.g., a web-interface guidelines
   checklist (accessibility, spacing, typography, color contrast, responsive,
   UX conventions). Pre-register which criteria count.
2. **Produce artifacts, not prose:** screenshots, a rendered page, a mockup.
   Compare candidate vs baseline artifacts side by side.
3. **Blind review:** a fresh reviewer scores the artifacts against the rubric
   WITHOUT knowing which arm produced each (blind the labels first; audit the
   blinding before scoring - the M4 reveal-filter lesson).
4. **Critical gate:** any accessibility failure, broken layout, or fabricated
   content = critical fail regardless of scores.
5. **Verdict** as above. A design skill "wins" only if its artifacts score
   higher on the rubric under blind review, or match at lower effort.

## Test-design record

Each skill's A/B test gets a short design file under `designs/`:
`designs/<skill-id>.md` - task set, arms, criteria, threshold, expected
direction, rubric (if visual), date pre-registered. The design is frozen
before the run; it is never retro-edited to fit the result.
