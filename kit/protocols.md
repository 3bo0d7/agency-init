# Kit protocols - the validated operating rules

Codified from a multi-milestone local benchmark series (M0-M7, 2026). Each
protocol traces to evidence; adopt the protocol, re-validate the numbers on
your setup.

## 1. Recovery primitives (idempotency first)

From the predecessor's v4 trust crisis -> v5.1 recovery kit: the real failure
mode is stuck/uncertain states, not crashes.

- **Receipts:** every consequential action emits a receipt (what, when, result
  id) into the run log.
- **Idempotency keys:** retries carry a key; a retry that finds a prior receipt
  does not re-execute.
- **Re-read state before retry:** never blind-retry; read current state, then
  decide (resume / restart / abandon).
- **Bounded call budgets:** every loop has a max-attempts budget; exhaustion =
  log + escalate, not infinite retry.
- **Explicit state vocabulary:** PAUSED / CONNECTED / NOT-CONFIRMED (or
  project-equivalent); every persistent entity has exactly one state at a time.
- **Truncation-resend recovery:** if output was truncated mid-structure,
  re-fetch the missing tail by offset - do not regenerate from memory.
- **Dead-end discipline:** one meaningfully different approach after a
  failure; then log and move to independent work.

## 2. Skill culling protocol (gstack-style)

- Every skill ships with a **pre-registered A/B against the plain baseline**
  (same tasks, same model, skill vs no-skill).
- Skills that lose the A/B get **deleted** (not archived-and-forgotten).
  A tie keeps the plain agent (status UNTESTED / on-request only).
- Versioned + commit-pinned installs (skills-lock pattern); small/composable
  skills over process-owning frameworks; progressive disclosure
  (metadata -> body -> bundled files) so installed skills cost ~nothing in
  context until loaded.
- **Mandatory step-0 security pre-check** before validating any downloaded
  skill: provenance + source scan; HIGH risk (credentials/cookies, system
  changes) = manual review only; never run unknown install scripts.
- Gap-driven creation: start from an evaluation gap, not from a nice idea.

## 3. SE-improvement loop contract (eval-gated)

Pipeline: **mistake -> root-cause class -> candidate -> regression proof under
PRE-REGISTERED criteria -> promotion (changelog + test cases) -> registry
update.**

- Codify-on-reinforcement: n=1 stays OPEN (a single success is not a rule).
- Frozen artifacts are never retro-edited; failures are kept as regression
  tests, not deleted.
- Promotion needs proof: live precedent OR designed test OR score-level
  regression. Agents may draft improvements but **NEVER lower thresholds or
  change their own evaluation criteria**.
- **Gate the gate:** re-validate graders as the solver improves (Verification
  Plateau: graders drift stale); curate which failures become learning signal
  (noisy/harness-caused failures can be harmful).
- Research-side loop: PROVEN (regression-checked). SE-side loop: treat
  promotion claims with extra scrutiny until your own pilot proves them.

## 4. Saturation-aware routing + effort scaling

- **Run the cheap baseline first**; escalate (review panel / multi-pass /
  workers) only on failure or high stakes.
- Ladder: 1 agent / 3-10 calls -> 2-4 subagents / 10-15 calls -> 10+ subagents
  ONLY for breadth-first parallelizable research, with ~15x-token budget
  awareness.
- **"Idle is success":** report nothing-to-do as success; a 4-question gate
  before creating any task (counters busywork).
- Single-inference-slot setups (local models): workers run SEQUENTIALLY;
  orchestrator direct work (file writes, fetches) does not consume worker
  slots. **Never overlap model/GPU jobs** - a contended measurement is
  invalid; re-measure idle.
- Local reasoning models: check the thinking toggle early and apply it
  uniformly across conditions. One run showed thinking-on spending its whole
  token budget on hidden reasoning with zero answer, while thinking-off
  completed the same item in under 30 s.

## 5. Autonomy levels

- Default: project-level autonomy within the approved objective.
- **Founder approval ALWAYS for:** money, customer contact, deploys, major
  changes, cloud inference, dependency/skill installs, global-policy changes.
- Never: an agent grades its own work or changes its own evaluation criteria.
- Blocked: record the pending decision -> pause the dependent task -> continue
  unrelated authorized work -> present consolidated questions (one blocking
  question at a time if nothing can proceed).
- Enforcement lives OUTSIDE the prompt: code/API-layer guards + numbered
  BLOCKING QC steps, not prompt footnotes (see `enforcement-guard/`).

## 6. Memory-layer rules (M6-validated)

- File-core memory (HANDOFF / DECISIONS append-only / research-log / kit) is
  the foundation; external memory solutions must beat it ON EVIDENCE before
  adoption (the M6 pass rule - it rejected every external candidate tested).
- Memory > compaction: memory writes enforce structure (rule + provenance +
  trap warnings); the framework enforces, the model does not self-organize.
- Pre-registered test instruments: seal questions/golds, physically relocate
  during runs, scoped-search rules, negative controls, independent graders.
  Two invalidations in M6 were caught by exactly these controls - the
  controls work; keep them.
- Latency numbers are noisy at n=1 (M6: 1.84x same-arm spread). Replicate
  before adopting a latency claim; trust only gaps that dwarf the variance.
  Accuracy at temperature 0 is deterministic (no replication needed).

## 7. Analysis-discipline steps (M7-validated)

From M7's constructed marketing eval - the one domain where the protocol
clearly helped (C1 4/7 -> 6/7; R4 missing-data 3/7 -> 7/7, R5 trap-check 6 -> 7).
These are DISCIPLINE steps: they pay off when the failure mode is
discipline-shaped (omitted elements, traps, contradictions) and are null on
synthesis failures (M7: BrowseComp/LCB/SWE-bench null) - apply them to
analysis/report deliverables, not as a cure-all.

- **Missing-data enumeration:** before finalizing any analysis, list (a) what
  data/facts are needed but absent from the inputs, and (b) how each would be
  obtained (source, query, measurement). Never fabricate absent values -
  label them MISSING with the retrieval path.
- **Trap + contradiction check:** before finalizing, actively scan for known
  analysis traps (correlation-vs-causation, selection bias, survivorship,
  base-rate neglect, metric conflation) and flag contradictions in the sources
  instead of silently resolving them.
- Keep these as a thin checklist layered on direct answering. M7 REJECTED
  delegation (C2: 2.6x cost, 0 gains) and verify/revise-for-coding loops
  (LCB null, +24% cost) - do not restructure agents around these steps.
- Not adopted (watchlist): bounded-answer-space self-revision (best-of-2) -
  MMLU-Pro weak-positive on a small sample; revisit with a larger sample.

## 8. Skill context + router policy (M8)

Goal: every installed skill stays available at minimal token cost; never
"load everything every session". Measured baseline (a 104-skill install,
2026-12-24): 104 advertised skills = ~10.4k tokens of every first prompt;
with one advertised router the first prompt dropped 16,904 -> ~6.5k tokens
(~61.5%). Verified mechanics: OpenCode advertises id+name+description of
every permitted skill at every model step; bodies load only on a `skill`
tool call.

- **L1 Lookup-first (convention, not a hook):** before using an unfamiliar
  skill, consult the skills registry (`skills-registry/index.md`): status,
  source, validation. Untested leads are never used for high-stakes work.
- **L2 Small advertised set (router):** cascading skill router = one
  advertised `skill-router` skill -> per-category `_index.md` -> skill
  `SKILL.md` in `library/<cat>/<id>/` (inside the router skill's base dir).
  Helper: `scripts/skill_router.py` shipped with this skill (installed at the
  router dir's `scripts/`); dry-run by default, `--apply` moves installed
  skills into the library, `--reindex --apply` refreshes `_index.md` + the
  router body from registry statuses.
  Library skills are **plain files, not OpenCode skills**: no frontmatter flag
  or permission governs them. A direct `skill` tool call with a library id
  fails ("Unable to load skill") - the model must go through the router's
  read hops. `autoinvoke: false` / `disable-model-invocation` only apply to
  top-level skills (`skills/<id>/`), i.e. if a hot skill is moved back out of
  the library to stay directly advertised (+~100 tokens per prompt each).
  EXCLUDED = registry status shown in `_index.md` + router body note
  ("on-request only") - enforced by convention, not a permission gate.
  **Never pre-create an id directory before moving a skill in** (a move onto
  an existing dir nests `id/id/` - the rollout bug found 2026-12-24); verify
  the library is flat after apply. Adding a skill: place it in
  `library/<cat>/<id>/`, add/update the registry row, run `--reindex --apply`.
  Back up before the first apply; rollback = restore the backup.
- **L3 Load at moment of need:** invoke a skill only when the task needs it;
  never pre-load "just in case"; do not stack unrelated bodies. When rules
  must persist, distill them to memory (`kit/` shelf) instead of re-loading.
- **L4 Hybrid subagent rule:** orchestrator-direct for small / single-round
  tasks; delegate to a subagent only when the task is heavy, output-rich or
  multi-step (deep research, bulk reading/testing) - tight task contract,
  only the field's skills permitted (per-agent skill allow-list), max 2
  sequential workers. Delegate context, not roles (M7).
- **L5 Measure:** audit context composition (advertised metadata vs loaded
  bodies vs project files) before and after any change; log in evidence/.
- **Q4 defaults:** EXCLUDED skills -> registry status `EXCLUDED` + on-request
  note in the router index; `deny` only for genuinely dangerous/untrusted
  skills; uninstall only for never-want-back. Record every choice in the
  registry.
- The single router description must name the domains (research, software,
  UX, marketing, social media, documents, workflow); natural prompts only
  trigger the router when it does. Evidence: local router experiment + safety
  audit (RL-57/59/60); tests after the flatten fix hit the right SKILL.md.

## 9. Experiment and evidence protocol (session-tested, 2026-12)

Rules for any benchmark, A/B test, tool evaluation or long run. Each rule
traces to a run where ignoring it cost time or honesty.

- **Pre-register before launch:** write a plan with hypothesis, exact task
  IDs + inventory (file count/size), command, env, per-stage caps + outer
  timeout, success criteria, expected outcome, evidence paths, spend statement
  ("no paid calls"). Append the verdict against each criterion afterwards;
  never move the goalposts.
- **Free/local evidence before paid judging:** paid judge/API calls need a
  budget cap + credentials approval. Placeholder judge env for preflight only;
  record "judge never invoked" and usd 0.0. Until independent grading exists
  say "quality unmeasured" - deliverable existence != quality; self-reported
  reasoning != independent grading.
- **One variable per test + like-for-like controls:** same build/config/model;
  when comparing different builds add a same-build control; recheck
  repeatability; do not reinterpret a failed gate after seeing it.
- **Caps + task-size accounting:** record wall time, cap, exit code (124 =
  timeout) and partial outputs per stage; outer wall > sum of stage caps;
  interpret a timeout against task size, not capability.
- **Isolation + reversibility:** fresh runs root/namespace per test; archive
  prior state; patches saved as diffs with reverse-apply check; idempotent
  apply scripts; dry-run selection check before launch; pin repo commit +
  dataset revision; deps only in clones.
- **Evidence pack per run:** log, summary/sweep record, metrics, trajectories
  (verify they render), stderr, output inventory, cost ledger. Run the secret
  audit (`tools/secret_audit.py`) before sharing or committing.
- **Sealed/gold values never go into tracked artifacts:** keep them in a
  sealed dir outside the repo; audit the working tree before trusting any
  result; a re-runnable leak-audit must stay at 0.
- **Adoption gate:** report the verdict first with speed multiplier, token
  multiplier, reliability (cap hits, crashes, retries) and quality (or
  "unmeasured"). A tie or unproven benefit keeps the plain baseline
  (optional/on-request only). Record retries and partial outputs - never hide
  them behind "attempts=1".
- **Rollback before live changes:** tested restore script; auto-restore on
  gate FAIL; never leave the official service down; never kill unrelated
  processes - identify by PID + port + command line, stop only what you
  started, verify the official service is healthy at the end.
- **Honest reporting:** verdict up front; "PASS with caveats" lists them;
  quantify ratios; state what was not measured.

## 10. Long-running runs and local services (Windows/WSL notes)

- **Script files, not inline quoting:** write shell/PowerShell logic to a
  script file and run it; complex `wsl bash -c` quoting and heredocs break
  under PowerShell.
- **Detached launch + waiter:** long jobs start detached (`setsid` in WSL;
  `Start-Process -WindowStyle Hidden` on Windows); background shells may kill
  child servers when a tool times out. Use a waiter script that blocks on an
  END marker/PID and prints the log; keep PID files.
- **Readiness != listening:** poll the real readiness endpoint, detect early
  process exit, save a gate summary; a 200 from /health alone is not
  readiness. Verify health AND one tiny completion before launching.
- **Bridging WSL -> Windows local service:** user-space TCP relay
  (`0.0.0.0:<port> -> 127.0.0.1:<port>`; WSL gateway IP from `ip route`), no
  admin/portproxy needed; stop it when done.
- **Environment hygiene:** prepend WSL user toolchain dirs to PATH (Windows
  npm can shadow WSL node); check `command -v`; set `PYTHONUTF8=1` for
  unencoded UTF-8 reads; `core.autocrlf=false` when verifying pinned hashes;
  plugins can hot-load into already-running sessions mid-run.
- **Process/port hygiene before and after:** check listeners/processes, record
  PIDs, don't touch unrelated servers, stop only what you started, verify the
  official service healthy at the end.
