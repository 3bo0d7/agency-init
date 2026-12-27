# Enforcement guard — TEMPLATE (V2-native permissions mechanism)

**Status: TEMPLATE.** Install = add the permission rules below to the target
project's `.opencode/opencode.json` (project-scoped config; overrides global).
Per the kit's standing rule, installs are presented for approval first.

**Mechanism verified 2026-12-20** (local install, RL-29) against
OpenCode V2 docs (opencode.ai/docs/permissions, /agents, /config) and a live
supervised test: deny hard-blocked (`permission.rejected`, never executed),
benign commands passed untouched, ask rules prompted correctly. The earlier
PreToolUse/Python-hook sketch in this template was V1-era — V2 has a native
permissions engine; use it instead (core-enforced, no plugin runtime, no
dependencies).

## Why enforcement lives outside the prompt

Corpus finding (strongest measured number in the research base): a
destructive-command guard as a hard control achieved **98.1% catch / 0.39%
false-ask on 254k commands**. Prompt footnotes are suggestions; code guards are
law ("more enforcement, not more agents"). Non-negotiables — no-publish,
scope, PII, spend — belong in permission rules + numbered BLOCKING QC steps,
never in prompt prose alone.

V2 properties that make this work:
- Rules are ordered; **last matching rule wins**; broad rules before exceptions.
- `deny` is a hard block — saved approvals ("allow always") never override it.
- The shell scanner splits compound commands (`;`, `&&`, `|`) and checks every
  subcommand; unparseable commands **fail closed** when a deny rule applies.
- Agent rules append after global rules → role-specific refinement works.
- Config changes apply live (no restart).

## Component 1 — destructive-command deny floor (shell rules)

Pattern list (PowerShell-first; add bash forms for cross-platform projects).
Whole-value wildcards: `*` = any characters. Extend from observed failures
(OpenAI layered-defense heuristic: privacy/safety first → grow from real edge
cases). **Known limit (docs' own warning): pattern lists are best-effort —
they cannot recognize every dangerous command. Keep the ask layer below; it is
the catch-all, the deny list is the hard floor.**

```jsonc
{
  "permissions": [
    // --- ASK first (founder-action list; denies come after so they win) ---
    { "action": "shell", "resource": "git push *", "effect": "ask" },
    { "action": "shell", "resource": "git reset --hard*", "effect": "ask" },
    { "action": "shell", "resource": "git clean -f*", "effect": "ask" },
    { "action": "shell", "resource": "npm install *", "effect": "ask" },
    { "action": "shell", "resource": "npm i *", "effect": "ask" },
    { "action": "shell", "resource": "pip install *", "effect": "ask" },
    { "action": "shell", "resource": "pip3 install *", "effect": "ask" },
    { "action": "shell", "resource": "bun install *", "effect": "ask" },
    { "action": "shell", "resource": "cargo install *", "effect": "ask" },
    { "action": "shell", "resource": "winget install *", "effect": "ask" },
    { "action": "shell", "resource": "choco install *", "effect": "ask" },
    { "action": "shell", "resource": "npm publish*", "effect": "ask" },
    { "action": "shell", "resource": "sudo *", "effect": "ask" },
    { "action": "shell", "resource": "taskkill*", "effect": "ask" },
    { "action": "shell", "resource": "Stop-Process*", "effect": "ask" },
    { "action": "shell", "resource": "Invoke-Expression *", "effect": "ask" },
    // --- DENY after (last-match-wins → deny beats the ask above) ---
    { "action": "shell", "resource": "git push --force*", "effect": "deny" },
    { "action": "shell", "resource": "git push *--force*", "effect": "deny" },
    { "action": "shell", "resource": "git push -f *", "effect": "deny" },
    { "action": "shell", "resource": "rm -rf *", "effect": "deny" },
    { "action": "shell", "resource": "rm -fr *", "effect": "deny" },
    { "action": "shell", "resource": "Remove-Item *-Recurse*-Force*", "effect": "deny" },
    { "action": "shell", "resource": "Remove-Item *-Force*-Recurse*", "effect": "deny" },
    { "action": "shell", "resource": "DROP TABLE*", "effect": "deny" },
    { "action": "shell", "resource": "DROP DATABASE*", "effect": "deny" },
    { "action": "shell", "resource": "TRUNCATE TABLE*", "effect": "deny" },
    { "action": "shell", "resource": "chmod -R 777*", "effect": "deny" },
    { "action": "shell", "resource": "icacls *Everyone*", "effect": "deny" },
    { "action": "shell", "resource": "curl *|*sh*", "effect": "deny" },
    { "action": "shell", "resource": "wget *|*sh*", "effect": "deny" },
    { "action": "shell", "resource": "format *", "effect": "deny" },
    { "action": "shell", "resource": "diskpart*", "effect": "deny" }
  ]
}
```

Design notes:
- The ask list encodes the **founder-action list** (installs, remote pushes,
  process kills, dynamic evaluation) natively — approval boundaries become
  enforcement, not prose.
- `git push` ask + force-push deny: remote commits always ask; force pushes
  never pass.
- Installs ask (dependency installs are an approval item in this kit's
  autonomy model).
- Deny patterns target the silent-destructive class (recursive+forced delete,
  force-push, disk ops, pipe-to-shell). Plain `Remove-Item` (no -Force) is
  left to the OS's own confirmation.

## Component 2 — role permission rules (agents.<id>.permissions)

Merge with file-based agents (`.opencode/agents/*.md`): permission rules
append; global rules apply first. Worker roles need `mode: subagent` +
`description` frontmatter to be launchable at all.

```jsonc
{
  "agents": {
    "researcher": { "permissions": [
      { "action": "edit", "resource": "*", "effect": "deny" },
      { "action": "subagent", "resource": "*", "effect": "deny" } ] },
    "reviewer": { "permissions": [
      { "action": "edit", "resource": "*", "effect": "deny" },
      { "action": "subagent", "resource": "*", "effect": "deny" } ] },
    "executor": { "permissions": [
      { "action": "edit", "resource": "*", "effect": "ask" },
      { "action": "edit", "resource": "working/runs/*", "effect": "allow" },
      { "action": "subagent", "resource": "*", "effect": "deny" } ] }
  }
}
```

- researcher/reviewer: edit-denied = the codified read-only roles, enforced.
- executor: edit-ask everywhere, allow inside `working/runs/*` = the
  "workers write ONLY their own run dir" rule, enforced. Known limit: the
  allow pattern is relative; absolute-path writes fall through to ask (safe
  direction — annoying, not a hole).
- `subagent` deny on workers: workers never delegate (max-2-sequential stays
  an orchestrator decision).
- The orchestrator/main agent keeps global rules (it delegates and writes
  shared files by design); its founder-action asks come from Component 1.

## Component 3 — permission-mode defaults (policy, not rules)

- Never default skip-permissions (`dangerouslySkipPermissions` is legacy-only
  and dangerous). V2 has no such default - keep it that way.
- Autonomy levels map to rule sets: supervised = shell ask-all; milestone =
  run-dir writes allowed, shared-file writes ask; project = Component 1 only
  (approved-objective work flows; founder actions ask).
- Credentials: env vars outside worker-visible paths; workers never echo
  secrets into run dirs or logs; base policy already asks on `*.env` reads.

## Install procedure (after approval)

1. Write/merge the rules into `<project>/.opencode/opencode.json` (verify
   against current V2 docs first — this template was verified 2026-12-20).
2. Ensure worker agent files have `mode: subagent` + `description` frontmatter.
3. **Supervised live test (three checks, all required):**
   - deny: run a destructive-pattern command against a NONEXISTENT harmless
     path → expect `permission.rejected` and no execution;
   - pass-through: one benign command → expect normal execution, no prompt;
   - ask: one ask-pattern command (e.g. `git push`) → expect a prompt; decide
     "allow once" (never "always allow" for broad patterns during testing).
4. Record results in `evidence/guard-log.md` + DECISIONS + capability registry.
5. Blocks surface as tool errors in-session (native deny writes no log file);
   review permission decisions with the user periodically as a process signal.

## What this does NOT do

- It does not replace AGENTS.md policy — prose rules stay as policy; the guard
  is the backstop underneath.
- It does not restrict reads/analysis/normal work (keep false-asks near zero).
- It cannot catch everything (pattern lists are best-effort by design) — the
  ask layer + autonomy boundaries + independent review cover the rest.