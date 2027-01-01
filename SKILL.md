---
name: agency-init
description: Set up or upgrade a multi-phase agency project on explicit request (agency-init, agent init). Skip small tasks, existing unrelated repos and advice-only questions.
---

# Agency setup

Use for explicit agency initialization or updates. For discussion, ordinary tasks or vague setup requests, clarify scope without scaffolding. Confirm that the selected directory is one project and the goal is known. Respect existing project instructions. Prefer an existing planning system. Never overlay a different system.

1. From the project root run the bundled scripts/init_agency.py with --dry-run. Add --update for an existing basic project. Inspect the preview and any conflicting or previously customized files. Do not impose a new layout on unrelated content. Use the same flags without --dry-run only when setup is requested. No commits.
2. The helper layers the basic initializer, scoped role definitions, memory, protocols, scorecard, contracts, evidence templates and audit helper. Existing kit files stay unchanged during updates. Review older worker policies for conflicts and report them. Do not assume global commands are installed. New project copies in kit/workflows are references for portability. Do not load them both at startup.
3. Fill PROJECT.md and HANDOFF.md without replacing existing work. Define exclusions, dependencies, success checks and first actions. For consequential decisions use deep-research. For independent inspections use delegate-review. Load relevant approved skills only. Record decisions and sources, ask before adding dependencies, hooks or skills.
4. For explicit skill testing, read kit/evaluation/protocol.md. Include --with-evaluator only for an approved project copy when skill-eval is absent. The evaluator can also run directly from this kit. Never change skill status based on a pilot.
5. Verify the resulting files, role permissions and any skipped items. Show what is ready and wait for approval before implementation or commits. The optional --install-router --home option changes global files and requires separate approval. Never run it for ordinary initialization. Never let workers initialize or approve their own work.


## After setup
For substantial uncertainty, choose one reference under kit/workflows. Reframe the goal or interrogate assumptions before a costly commitment. Sharpen ambiguous prompts, compare designs in arena, use deep-research for conflicting evidence and delegate-review for independent checks. Verify deliverables, recall prior decisions or reflect on corrections. Use skill-eval for skill audits. Load only the relevant reference. Use kit/continuity.md at milestones. Approve lasting changes separately. Prefer q-* workers for scoped reads and proposed patches. Check effective permissions before delegation.
