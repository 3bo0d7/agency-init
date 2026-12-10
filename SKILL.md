---
name: agency-init
description: "Scaffold an autonomous research & marketing agency project — orchestrator plus researcher / marketing-strategist / reviewer subagents, a 4-file memory core, scorecard, task contracts, and capability registry — on top of the safe start-project basic scaffold. Use when starting a new multi-phase agency project, or when the user says 'set up the agency', 'agency-init', 'start the agency project', 'scaffold the agency', or wants the proven orchestrator/subagent setup applied to a fresh folder."
user-invocable: true
---

# Agency init

Builds the **proven agency setup** (extracted from the "redesigning infra" 16-module build:
independent-review scores 86.9 → 95.25 → 95.05, zero critical errors in every accepted run)
on top of the **tested `start-project` basic scaffold**. It never rebuilds what the safe
initializer already does — it reuses it and adds the agency kit.

## When to use

- Starting a **new multi-phase autonomous research/marketing agency** project.
- The user asks to set up / scaffold the agency, or invokes `/agency-init`.
- **Do NOT** use for a non-agency project — use `/start-project` (basic/files/gsd) there.
- **Do NOT** run inside a parent repo, a collection of projects, or an existing repo you
  did not mean to target — the underlying initializer refuses those.

## Steps

1. **Confirm target + goal.** Verify the current directory is an individual project folder
   (the initializer refuses nested/parent repos, home/system folders, and conflicting
   planning records). Confirm the project goal with the user before scaffolding.
2. **Run scaffold + overlay** from the project root:

   ```
   py "<this-skill-dir>/scripts/init_agency.py"
   ```

   It (a) calls `~/.config/opencode/helpers/init_project.py basic` for the safe scaffold
   and its tested safety checks, then (b) applies the agency overlay. **Idempotent** — it
   preserves every existing file, so it is safe to re-run. If the basic scaffold fails, it
   aborts before writing anything.
3. **Fill the planning records** (agent work, not the script): from the confirmed goal,
   populate `PROJECT.md` (goal, exclusions, milestones + dependencies + measurable
   acceptance checks, decisions + selected skills) and `HANDOFF.md` (current state, checks/
   evidence/blockers, next action). **Preserve existing content.**
4. **Procedural tail** (same discipline as `/start-project`): infer requirements and
   exclusions; ask only essential questions; map dependencies and acceptance tests; select
   relevant installed skills; use `find-skills` for gaps; list all proposals together for
   approval; verify files on disk; **report what is ready and WAIT before implementation or
   commits.**

## What the overlay adds (on top of `basic`)

- `.opencode/agents/{researcher,marketing-strategist,reviewer}.md` — role + permission defs.
- Memory core: `DECISIONS.md` (append-only), `evidence/research-log.md`,
  `working/lessons/ledger.md`.
- `docs/capability-registry.md`, `docs/task-contract.md`.
- `working/experiments/scorecard.md` — metrics/weights/critical-gate/thresholds skeleton.
- `AGENTS.md` agency sections: instruction layering, autonomy boundaries, continuous-logging
  rule, worker sandbox + orchestrator-verification (T-08) rules.
- `.gitignore` fix: version `working/{experiments,lessons,eval}` (basic ignores ALL of
  `working/`, which would silently exclude durable records).

## Key principles baked into the scaffold

- **The quality floor comes from process, not model intelligence.**
- **No agent grades its own work** — a fresh independent reviewer scores each artifact.
- **Eval-gated self-improvement** — no change is permanent until regression-tested.
- **Continuous logging** — decisions/sources land on disk before the turn ends.
- **Max 2 workers, sequential** on one inference slot; workers write only their own run dir;
  the orchestrator writes all shared files and re-verifies load-bearing sources (T-08).
