# Changelog

## 2.2.1

- Ship the referenced evaluation protocol in the default project kit. Verify the arithmetic helper with matching and mismatched evidence in a fresh project.

## 2.2.0

- Add eight workflows, six scoped worker templates and milestone continuity.
- Include local numeric evidence checks and blinded quality scoring. Keep evaluation opt-in and policy changes subject to approval.

## 2.1.0

- Add an optional project evaluator with offline inventory, activation metrics, matched panels and a local blind text pilot.
- Keep detailed procedures on demand, bundle two workflow prompts and narrow worker defaults.
- Preflight scaffold updates, preserve custom ignore files and reject duplicate router IDs before moving files.
- Add regression tests for scaffolding, routing and evaluation.

## 2.0.0 - 2026-12-27

- **Skill router added**: `scripts/skill_router.py` (portable stdlib-only builder:
  `--home`, `--scan`, dry-run default, `--apply` with pre-apply zip backup,
  `--reindex --apply`; never pre-creates an id dir; refuses to overwrite an
  existing library) and generic `kit/skills-registry/` template (index,
  `_entry-template.md`, 8 category files, validation protocol with mandatory
  step-0 security pre-check + full A/B cull + visual validation, designs README).
- **Experiments & evidence**: `kit/protocols.md` s9 pre-registration, free/local
  before paid, single inference slot, one variable + controls, caps/task-size
  accounting, evidence pack + secret audit, sealed/gold values out of tracked
  artifacts, adoption gate (tie -> plain baseline), rollback + PID/port hygiene,
  honest reporting incl. retries/partials.
- **Long-running runs**: `kit/protocols.md` s10 (script files not inline quoting,
  detached launch + waiter, readiness polling, WSL->Windows user-space relay,
  PATH/UTF-8/CRLF/hot-load hygiene, process/port hygiene).
- **Templates + tool**: `kit/templates/pre-registration.md`,
  `kit/templates/verdict-report.md`, `scripts/secret_audit.py` +
  `kit/tools/secret_audit.py`.
- **Scaffold**: `scripts/init_agency.py` gains `--dry-run`, `--update`,
  `--install-router [--home]`, per-section idempotent AGENTS.md append (new
  sections: memory+context hygiene, skill context, experiment & evidence rules,
  long-running jobs), bundled `init_project.py` used first (global helper
  fallback), new kit copies. `SKILL.md` / `README.md` broadened to any
  multi-phase project.
- **Cleanup**: dropped a rejected protocol block (local A/B null, not adopted);
  scrubbed project-private names from public kit files; `kit/protocols.md`
  renumbered (s1-s7, s8 skill context + router, s9 experiment/evidence, s10 long-run ops).

## 1.1.0 - 2026-12-24

- Embedded the validated kit in the skill package: `kit/protocols.md` (recovery,
  skill culling, eval-gated improvement, saturation routing, autonomy, memory
  rules, analysis-discipline steps, skill-context policy), `kit/agents/`
  (orchestrator, researcher, executor, reviewer), `kit/memory-kit/`,
  `kit/scorecard-template.md` (scorecard v1), `kit/task-contract-template.md`,
  `kit/enforcement-guard/README.md`.
- `scripts/init_agency.py`: kit rules overlay (`copy_kit`, non-destructive),
  marketing-strategist agent removed, kit versions replace simpler pieces,
  lessons ledger merged into `kit/shelf/` + capability registry.
- Synced into the live skill library (was never pushed to GitHub before 2.0.0).

## 1.0.0 - 2026-12-10

- Initial release: OpenCode skill that scaffolds an autonomous research &
  marketing agency (basic scaffold + overlay, agents, memory core, scorecard,
  task contracts, capability registry, AGENTS.md sections, .gitignore fix).
