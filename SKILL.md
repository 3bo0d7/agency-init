---
name: agency-init
description: "Scaffold an autonomous multi-phase project (research, marketing, product, ops) with the evidence-validated agent kit - orchestrator plus researcher / reviewer / executor subagents, a kit memory router, validated protocols (recovery, skill culling, analysis-discipline steps, skill context + router, experiment & evidence rules, long-run ops), scorecard v1, task-contract template, pre-registration + verdict templates, secret audit tool, and capability registry - on top of the safe start-project basic scaffold. Also applies the kit to an existing project with --update and can install/build the cascading skill router (--install-router). Use when starting a new multi-phase project, when the user says 'set up the agency', 'agency-init', 'scaffold the agency', 'apply the kit', or wants the proven orchestrator/subagent setup applied to a fresh or existing folder."
user-invocable: true
---

# Agency init

Builds the **proven agency setup** (extracted from a 16-module build where
independent-review scores went 86.9 -> 95.25 -> 95.05 with zero critical errors
in every accepted run) on top of the **tested `start-project` basic scaffold**.
It never rebuilds what the safe initializer already does - it reuses it and
adds the evidence-validated kit.

## When to use

- Starting a **new multi-phase autonomous project** (research, marketing,
  product, content, ops) that wants the evidence-grade kit.
- **Upgrading an existing scaffolded project**: `--update` adds only the
  missing kit files and AGENTS.md sections, never overwriting anything.
- The user asks to set up the agency / invokes `/agency-init` / wants the
  proven orchestrator + subagent setup applied to a folder.
- **Do NOT** use for quick one-file tasks or throwaway scripts - use
  `/start-project` (basic/files/gsd) for a minimal project.
- **Do NOT** run inside a parent repo, a collection of projects, or an existing
  repo you did not mean to target - the underlying initializer refuses those.

## Steps

1. **Confirm target + goal.** Verify the current directory is an individual
   project folder (the initializer refuses nested/parent repos, home/system
   folders, and conflicting planning records). Confirm the project goal with
   the user before scaffolding.
2. **Preview, then run the scaffold + overlay** from the project root:

   ```
   py "<this-skill-dir>/scripts/init_agency.py" --dry-run   # show what would change
   py "<this-skill-dir>/scripts/init_agency.py"             # basic scaffold + overlay
   py "<this-skill-dir>/scripts/init_agency.py" --update    # overlay only, existing project
   ```

   It (a) calls the bundled `scripts/init_project.py basic` (or the global
   helper `~/.config/opencode/helpers/init_project.py` if the bundled copy is
   missing) for the safe scaffold and its tested safety checks, then (b) applies
   the overlay. **Idempotent** - it preserves every existing file and each
   AGENTS.md section is appended at most once. If the basic scaffold fails, it
   aborts before writing anything.

   Optional, **approval-gated global change**: `--install-router --home <home>`
   copies the skills-registry template to `~/.config/opencode/skills-registry/`
   (only if it does not already exist) and runs `scripts/skill_router.py
   --home <home> --apply` to build the cascading skill router (backup included;
   rollback = restore the backup zip it prints). Preview with `--scan` first.
3. **Fill the planning records** (agent work, not the script): from the
   confirmed goal, populate `PROJECT.md` (goal, exclusions, milestones +
   dependencies + measurable acceptance checks, decisions + selected skills)
   and `HANDOFF.md` (current state, checks/evidence/blockers, next action).
   **Preserve existing content.**
4. **Procedural tail** (same discipline as `/start-project`): infer
   requirements and exclusions; ask only essential questions; map dependencies
   and acceptance tests; select relevant installed skills; use `find-skills`
   for gaps; list all proposals together for approval; verify files on disk;
   **report what is ready and WAIT before implementation or commits.**

## What the overlay adds (on top of `basic`)

- `.opencode/agents/{researcher,reviewer,executor}.md` - role + permission
  defs (from the validated kit). The orchestrator is the main session
  (AGENTS.md + `kit/protocols.md`), not a launchable agent file.
- Memory core: `DECISIONS.md` (append-only), `evidence/research-log.md`.
- `docs/capability-registry.md` - incl. promotion history.
- `docs/task-contract.md` - the kit's full fill-in task-contract **template**.
- `docs/pre-registration.md` + `docs/verdict-report-template.md` - test
  pre-registration + verdict report templates (speed/token multipliers,
  reliability incl. retries + partials, quality or "unmeasured", adopt/skip).
- `tools/secret_audit.py` - stdlib credential-pattern scanner for run trees
  (exit 0 clean / 1 hits; `--allow SUBSTRING` for synthetic placeholders).
- `working/experiments/scorecard.md` - the kit's validated **scorecard v1**
  (live scorecard).
- **Kit rules (copied from this skill's `kit/` dir):**
  - `kit/index.md` + `kit/shelf/_example-principle.md`,
    `kit/known-absences.md`, `kit/key-figures.md`, `kit/BUILD-LOG.md` -
    the memory kit (router -> shelf / known-absences / key-figures);
  - `kit/protocols.md` - s1 recovery primitives, s2 skill culling, s3
    eval-gated improvement, s4 saturation routing + single-slot / thinking-
    toggle rules, s5 autonomy levels, s6 memory-layer rules, s7 M7 analysis-
    discipline steps, s8 skill context + router policy, s9 experiment &
    evidence protocol, s10 long-running runs + local services notes;
  - `kit/enforcement-guard/README.md` - template (install = separate approval).
- `AGENTS.md` sections (each appended once): instruction layering, autonomy
  boundaries, continuous logging, worker rules, memory + protocols (with
  context hygiene), skill context (lookup-first + router + hybrid subagent
  rule), experiment and evidence rules, long-running jobs and environment
  hygiene.
- `.gitignore` fix: version `working/{experiments,lessons,eval}` (basic
  ignores ALL of `working/`, which would silently exclude durable records).

### Included in this skill package (not copied into every project)

- `scripts/skill_router.py` - build / refresh the cascading skill router
  (`--home <home> [--scan | --apply | --reindex --apply]`; dry-run default;
  pre-apply zip backup; never pre-creates an id dir; works on any machine).
- `kit/skills-registry/` - generic skills-registry template (lookup-first
  index, status vocabulary, `_entry-template.md`, 8 category files, validation
  protocol with mandatory step-0 security pre-check + A/B cull + visual
  validation, designs README).

## Skill router (why + when)

Advertising every installed skill costs a fixed metadata tax on every first
prompt: measured on a 104-skill install it was **~10.4k tokens** (first-prompt
input 16,904 tokens). With one advertised `skill-router` (per-category
`_index.md` -> `library/<cat>/<id>/SKILL.md`) the same prompt drops to ~6,500
tokens (~61.5% cut), at the cost of 1-2 read hops only when a skill is used.
Library skills are plain files: a direct `skill` call on a library id fails;
EXCLUDED entries are on-request only. The registry (`skills-registry/`) stays
the human-facing status source; `--reindex --apply` refreshes both index layers
from its rows. Install it when you have more than a handful of skills or want
lookup-first discipline.

## Key principles baked into the scaffold

- **The quality floor comes from process, not model intelligence.**
- **No agent grades its own work** - a fresh independent reviewer scores each
  artifact; load-bearing sources are re-verified (T-08).
- **Eval-gated self-improvement** - no change is permanent until
  regression-tested; pre-register criteria and apply the decision rule
  literally (a tie or unproven benefit keeps the simpler/plain baseline).
- **Cheap baseline first; keep always-on text minimal; load skills only when
  needed.**
- **Single inference slot; never overlap model/GPU jobs.**
- **Continuous logging** - decisions/sources land on disk before the turn ends;
  HANDOFF stays readable (<450 words at milestones).
- **Max 2 workers, sequential**; workers write only their own run dir; the
  orchestrator writes all shared files.
- **M7-validated discipline** - missing-data enumeration + trap/contradiction
  check for analysis deliverables (thin checklist, not a restructure).
- **Isolate and stay reversible** - fresh run dirs, saved diffs, tested
  rollback, secret audit before sharing.
