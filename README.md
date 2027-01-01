# agency-init

An [OpenCode](https://opencode.ai) skill that scaffolds an **autonomous multi-phase
project** (research, marketing, product, content, ops) with an evidence-validated
agent kit - orchestrator + researcher / reviewer / executor subagents, a kit memory
router, validated operating protocols, a live scorecard v1, task-contract and test
templates, a secret-audit tool, and a capability registry - plus a portable
**cascading skill router** builder to keep installed skills cheap in context.

## Version 2.2.1

Preview from the target project directory with Python 3.10 or newer.

    python PATH/TO/scripts/init_agency.py --dry-run
    python PATH/TO/scripts/init_agency.py

Add --update to both commands for an existing scaffold. Existing files are preserved. Compare older templates manually. The original three roles remain for compatibility. The six q-* roles are offline, read-only proposals and reviews. They inherit your model. The parent verifies results and applies approved edits. Use a sandbox for untrusted content.

## Quality workflows
For substantial uncertainty, choose one reference under kit/workflows. Reframe the goal or interrogate assumptions before a costly commitment. Sharpen ambiguous prompts, compare designs in arena, use deep-research for conflicting evidence and delegate-review for independent checks. Verify deliverables, recall prior decisions or reflect on corrections. Use skill-eval for skill audits. Load only the relevant reference. Use kit/continuity.md at milestones. Approve lasting changes separately. Prefer q-* workers for scoped reads and proposed patches. Check effective permissions before delegation.

See [continuity](kit/continuity.md), [evidence arithmetic](kit/evaluation/numbers.md) and [blinded comparison](kit/evaluation/quality.md). From the repository root try the calibration fixture.

    python kit/evaluation/quality_score.py kit/evaluation/example-score.json

## Quality checks and on-demand workflows

The project guide points to a short operating guide and ten workflow references under kit/workflows. Load them for conflicting evidence or independent reviews. The prompts do not register slash commands. Workers inherit the configured model. Check effective read and web permissions in your client before delegating. These templates use the OpenCode permissions list format. Keep sensitive material outside the test workspace.

Start with [the evaluation protocol](kit/evaluation/protocol.md). Use Python 3.10+ from this repository.

    python kit/evaluation/evaluate.py inventory
    python kit/evaluation/evaluate.py activation --events events.jsonl --repeats 3
    python -B -m unittest discover -s tests

Compare matched outputs blind, test triggering separately and keep costs visible. The optional text comparison requires a running local chat server. Inventory and scoring are offline. Evaluation never changes registry decisions.

For an existing scaffold, preview the optional project copy from the project root. Omit the option when the evaluator is already available. New projects can omit --update.

    python PATH/TO/scripts/init_agency.py --update --with-evaluator --dry-run
    python PATH/TO/scripts/init_agency.py --update --with-evaluator

Use a new session and ask to audit a skill. Keep raw reports and answer keys private. Check for local policy conflicts and older copies of the kit manually.

## What you need

- **OpenCode** installed and running.
- **Python 3.10+** on your PATH (the `py` command on Windows, `python3` on macOS/Linux).
- **git** installed.

No other dependencies. The repo is **self-contained** - it bundles a safe basic project
initializer (`scripts/init_project.py`), so you do **not** need anything else installed
first.

## Install (2 minutes)

1. **Download** this repo (green **Code** button -> **Download ZIP**, then unzip) - or
   `git clone https://github.com/3bo0d7/agency-init.git`.
2. Copy the skill folder into your OpenCode skills directory, named `agency-init`:

   - **Windows:** `C:\Users\<you>\.config\opencode\skills\agency-init\`
   - **macOS / Linux:** `~/.config/opencode/skills/agency-init/`

   So the folder contains `SKILL.md`, `scripts\`, and `kit\`. (If the `skills` folder
   does not exist, create it.)

That's it - OpenCode picks the skill up automatically.

## Use it

Open a **new, empty project folder** in OpenCode, then run:

```
Use agency-init to preview a scaffold for this project.
```

(or just tell the agent: *"set up the agency project"*). The agent will scaffold the
kit, fill in the project plan from your goal, and **wait for your approval** before
doing any implementation or commits.

### Prefer the command line?

Run the scaffold script yourself from the project root:

```
py path\to\agency-init\scripts\init_agency.py --dry-run   # preview, writes nothing
py path\to\agency-init\scripts\init_agency.py             # basic scaffold + overlay
py path\to\agency-init\scripts\init_agency.py --update    # add missing kit files/sections to an existing project
```

It is **idempotent** - safe to re-run; it preserves every existing file and appends each
AGENTS.md section at most once. `--dry-run` shows what would change and writes nothing.
`--update` refuses to run unless `PROJECT.md` or `HANDOFF.md` already exists.

### Skill router (optional, changes global skill locations)

In one historical setup, advertising every installed skill cost ~10.4k tokens on every first prompt at 104
skills (measured: 16,904 -> ~6,500 first-prompt tokens with one router, ~61.5% cut).
The router is designed to keep one advertised skill (`skill-router`) and stores the rest as plain
files under `skills/skill-router/library/<category>/<id>/SKILL.md`, reached through
per-category `_index.md` files.

```
py path\to\agency-init\scripts\skill_router.py --home %USERPROFILE% --scan    # preview table
py path\to\agency-init\scripts\skill_router.py --home %USERPROFILE% --apply   # back up + build
py path\to\agency-init\scripts\skill_router.py --home %USERPROFILE% --reindex --apply  # refresh after changes
```

- Dry-run is the default; `--apply` is required to write anything.
- `--apply` first creates a zip backup of the skills dirs under
  `~/.config/opencode/backups/` (rollback = restore it) and refuses to overwrite an
  existing library (use `--reindex --apply` instead).
- Library skills are **plain files**: a direct `skill` call with a library id fails;
  EXCLUDED entries in `_index.md` are on-request only; never pre-create an id dir
  before moving a skill in. Register categories/statuses in
  `~/.config/opencode/skills-registry/categories/*.md`
  (`kit/skills-registry/` is the template; unknown status -> UNTESTED).
- You can also run `init_agency.py --install-router` (copies the registry template
  only if absent, then builds the router).

## What it creates (new project)

```
your-project/
  AGENTS.md            project guide + agency rules (layering, boundaries, logging,
                       workers, memory, skill context, experiment/evidence, long-run ops)
  PROJECT.md           goal, milestones, acceptance checks   (you/agent fill these in)
  HANDOFF.md           current state + next action
  DECISIONS.md         append-only decision log
  .opencode/agents/    researcher.md, reviewer.md, executor.md
  kit/                 index.md, protocols.md, known-absences.md, key-figures.md,
                       BUILD-LOG.md, shelf/_example-principle.md, enforcement-guard/README.md
  docs/                capability-registry.md, task-contract.md, pre-registration.md,
                       verdict-report-template.md
  evidence/            research-log.md
  tools/               secret_audit.py
  working/
    experiments/       scorecard.md (kit v1)
  resources/  deliverables/
  .gitignore           already set to version working/{experiments,lessons,eval}
```

It also runs `git init` and commits **nothing** until you say so.

## Earlier changes in v2.0

- **Skill router** shipped in the package: `scripts/skill_router.py` (portable,
  stdlib-only, dry-run default, `--scan` / `--apply` / `--reindex`, pre-apply backup)
  and generic `kit/skills-registry/` template (lookup-first index, status vocabulary,
  validation protocol with step-0 security pre-check, A/B cull + visual validation).
- **Experiment & evidence protocol + long-run ops** in `kit/protocols.md` (s9/s10) and
  two new short AGENTS.md sections; templates `docs/pre-registration.md` and
  `docs/verdict-report-template.md`; `tools/secret_audit.py`.
- **`--dry-run`, `--update`, `--install-router`**; bundled `init_project.py` is used
  first (global helper only as fallback); per-section idempotent AGENTS.md append.
- Broader scope: any multi-phase project that wants the evidence-grade kit (quick
  one-file tasks still use `/start-project`).
- Dropped a rejected protocol block (local A/B null, not adopted) so protocols stay lean.

## Safety & rollback

- The initializer **refuses** to run inside a parent repo, a collection of projects, or
  your home/system folders - it wants one clean project folder.
- It **never overwrites** existing files or AGENTS.md sections.
- **Rollback = delete the `agency-init` folder** from your skills directory. For the
  skill router, restore the backup zip printed by `--apply` (in
  `~/.config/opencode/backups/`).
- **Numbers are setup-specific**: keep the rules, re-measure on your hardware. Kit
  files contain generic evidence tags, no project-private facts or credentials.

## License

MIT - see `LICENSE`. Use it, fork it, share it.
