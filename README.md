# agency-init

An [OpenCode](https://opencode.ai) skill that scaffolds an **autonomous research & marketing
agency** on any project — orchestrator + researcher / marketing-strategist / reviewer
subagents, a memory core, a scorecard, task contracts, and an eval-gated self-improvement kit.

One command builds a proven, quality-floored multi-agent setup. (Extracted from a 16-module
build where independent-review scores went 86.9 → 95.25 → 95.05 with zero critical errors.)

## What you need

- **OpenCode** installed and running.
- **Python 3** on your PATH (the `py` command on Windows, `python3` on macOS/Linux).
- **git** installed.

No other dependencies. The repo is **self-contained** — it bundles a safe basic project
initializer, so you do **not** need anything else installed first.

## Install (2 minutes)

1. **Download** this repo (green **Code** button → **Download ZIP**, then unzip) — or
   `git clone https://github.com/<you>/agency-init.git`.
2. Copy the skill folder into your OpenCode skills directory, named `agency-init`:

   - **Windows:** `C:\Users\<you>\.config\opencode\skills\agency-init\`
   - **macOS / Linux:** `~/.config/opencode/skills/agency-init/`

   So the folder contains `SKILL.md` and `scripts\`. (If the `skills` folder does not exist,
   create it.)

That's it — OpenCode picks the skill up automatically.

## Use it

Open a **new, empty project folder** in OpenCode, then run:

```
/agency-init
```

(or just tell the agent: *"set up the agency project"*). The agent will scaffold the agency
kit, fill in the project plan from your goal, and **wait for your approval** before doing any
implementation or commits.

### Prefer the command line?

You can run the scaffold script yourself from the project root:

```
py path\to\agency-init\scripts\init_agency.py
```

It is **idempotent** — safe to re-run; it preserves every existing file.

## What it creates

```
your-project/
├── AGENTS.md            ← project guide + agency rules (layering, boundaries, logging, workers)
├── PROJECT.md           ← goal, milestones, acceptance checks   (you/agent fill these in)
├── HANDOFF.md           ← current state + next action
├── DECISIONS.md         ← append-only decision log
├── .opencode/agents/    ← researcher.md, marketing-strategist.md, reviewer.md
├── docs/                ← capability-registry.md, task-contract.md
├── evidence/            ← research-log.md
├── working/
│   ├── lessons/         ← ledger.md
│   └── experiments/     ← scorecard.md
├── tools/  resources/  deliverables/
└── .gitignore           ← already set to version working/{experiments,lessons,eval}
```

It also runs `git init` and commits **nothing** until you say so.

## Safety & rollback

- The initializer **refuses** to run inside a parent repo, a collection of projects, or your
  home/system folders — it wants one clean project folder.
- It **never overwrites** existing files.
- **Rollback = delete the `agency-init` folder** from your skills directory. Nothing else to
  undo.

## License

MIT — see `LICENSE`. Use it, fork it, share it.
