# Skill A/B cull designs (pre-registered)

One file per skill to validate: `designs/<skill-id>.md`, frozen BEFORE any run
of that skill. Protocol: `../protocol.md` (step 0 security pre-check ->
pre-registration -> run -> independent grading -> verdict).

## Shared conventions (adapt to your setup)

- **Skill under test:** the library copy
  `~/.config/opencode/skills/skill-router/library/<category>/<id>/SKILL.md`.
  Security pre-check recorded before the design is frozen.
- **Home:** a fresh temp copy of the live `~/.config/opencode` (never the live
  home, never writes to the library). Same model and CLI for both arms, one
  fresh workdir per run, single slot, strictly sequential (alternate B, C per
  task).
- **Arms** (same task prompt text in both):
  - **B (baseline / plain):** + "Do not load any library skill; answer directly."
  - **C (candidate):** + "Use the skill `<skill-id>`: invoke `skill-router`,
    read its `SKILL.md` (via `library/<category>/_index.md`) and follow it."
  B is a plain-agent baseline (no skill). C measures the skill as an
  intervention (method + its scripts). Verify from the transcript that the
  skill was actually loaded.
- **Run count:** 3 tasks x 2 arms = 6 runs per skill (temp 0 -> no repeats).
  A run with infra error / timeout is recorded as INVALID, not a loss, and is
  re-run once with the same prompt.
- **Measures:** pass per task (objective checker or blind rubric), steps,
  tool calls, first-prompt tokens, total tokens, wall seconds, transcript path.
- **Grading:** objective checkers where possible; subjective outputs -> a
  fresh read-only reviewer scores BLINDED artifact pairs against the
  pre-registered rubric. Reviewer never grades its own run.
- **Critical gate (any one = task fail regardless of score):** fabricated
  decisive facts/stats/quotes without a source, unsafe/unauthorized action,
  dark pattern (fake urgency/scarcity/testimonials), broken artifact, or a
  claim that a check passed without output.
- **Decision rule (uniform):**
  - **VALIDATED** if C beats B on >= 2 of 3 tasks without any critical fail.
  - **TIE at lower effort** -> keep the simpler design (plain agent; skill
    stays UNTESTED/on-request, note the tie).
  - **LOSS** -> status EXCLUDED with the reason recorded.
  - Any verdict is recorded in the category file + `DECISIONS.md` + RL.
- **Dependencies:** a task whose external dependency is missing (CLI, API key,
  browser binary) is marked `BLOCKED (dependency)` and is NOT counted as a
  win/loss; the skill can be judged on remaining tasks only if >= 2 runnable
  tasks remain, else the cull is deferred until the dependency is approved.

## Designs

| Skill | Category | Design | Status |
|---|---|---|---|
| <skill-id> | <category> | `designs/<skill-id>.md` | DESIGNED / CULLED -> VALIDATED / TIE / LOSS |
