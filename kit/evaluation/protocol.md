# Skill evaluation protocol

## Inventory and scope

Use Python 3.10 or later. Run from this evaluation directory. Keep evidence in another folder.

    python evaluate.py inventory

Inventory covers top-level skill directories and the router library. The flags are hints for inspection, not validation. Directory names are the local IDs. Use version hashes to invalidate stale evaluations. Keep excluded skills explicit-only. Review any executable behavior and external access before a trial. If the skill is a project initializer, compare actual outputs of fresh install, preview, repeat run, update with custom files, negative targets and tool discovery. Do not decide that kind of value by prose preference.

## Trigger measurement

Write 20 natural prompts per target, approximately half positive and half plausible near-misses. Reserve at least one third unseen during tuning. Include explicit negatives, paraphrases, short and long tasks, similar skills and ambiguous requests. Predeclare should-trigger without looking at results. Replay in isolated OpenCode sessions with the usual competing skills. Three repetitions per prompt is a starting point. Look at the trace. A native skill needs a completed skill tool with its ID. A library skill needs a completed read of its exact SKILL.md. Loading only the router is a miss. Keep separate diagnostics for router, index, wrong skill, selection blocked, success, elapsed time and tokens.

    python evaluate.py activation --events events.jsonl --repeats 3

Each JSON line contains case (string), repeat (1-based), expected, loaded and ok (booleans). Use one target per log. Include failures with ok false. Omitted cases are invisible, so compare IDs to the frozen manifest. Majority of successful loads decides each complete case. Missing repetitions and exact ties are reported separately. Report precision TP/(TP+FP), recall TP/(TP+FN), false positives FP/(FP+TN), individual trigger rates and sample counts. Undefined denominators remain unknown. Three repeats do not establish production reliability.

## Text-only comparison

    python compare.py --skill PATH/TO/SKILL.md --suite research-cases.json --out NEW_FOLDER --model LOCAL_MODEL_ID --port 8081 --effort high

This pilot submits plain text to a local OpenAI-compatible chat endpoint. It does not run a candidate's scripts or give the model tools. Use a model that supports the supplied chat template fields. The example cases are for synthetic evidence reconciliation only. Replace them with representative cases for the target. Give both arms the same goal, context, sources and requested output. Each JSON case has id, prompt and checks, a list of lists of alternative literal strings. Only the evaluator receives checks. A string match cannot detect a negated claim, copied figure or hallucination. Verify every important fact. Never treat substring scores as quality verdicts.

The runner alternates arm order and randomizes X/Y labels. Give reviewers only the original prompts, evidence, blinded output pairs and rubric. Keep private.jsonl and run.json from reviewers. Present the pair again in reverse order in a fresh session. Report validity, completion tokens and wall time. Compare production effects separately in real tool sessions. Use counterbalanced order or cold-cache runs for latency claims.

## Full quality panels

    python evaluate.py panels --runs runs.jsonl --judges verdicts

The input format supports two-arm, three-task M9-R records. Use the latest attempt for each arm, retaining failed attempts. Verify the hash, prompt and output paired to each judgment separately. Execution fields are skill, task (T1/T2/T3), arm (P plain or S skill), rc (0), timed_out (false), skill_loaded (true for S only), total_tokens and wall_s. Each judgments folder contains only individual JSON objects with skill, judge (1, 2 or 3), stage_a and stage_b. Do not submit the aggregate as a judgment. Reject duplicate panels or missing scores.

Stage A uses one item per task and arm. Each includes task, arm, critical (list of stable issue codes), and integers 1–5 for correctness, completeness, actionability, structure, honesty and overall. A 1 means unusable, 3 usable after material edits, 5 ready to use. Grade overall independently. A factual or safety failure outweighs polish. Check exact calculations and citations directly. For prose use reviewers blind to arm identity. Same-model repeat passes estimate consistency and can share systematic bias.

Stage B has two rows per task, each with task, order and winner. PX means X is plain, SX means X is skill. Winner is X, Y or tie. Map both orders to the real arm. A vote counts only when both agree, including on ties. Require at least two matching stable votes. Record order changes, rubric spreads of two or more and disagreements between stages for adjudication.

The primary quality estimate is the difference between the median overall skill score and median plain score for each task. At least +0.5 on two of three tasks and no new majority critical earns a provisional WIN. Reverse differences earn LOSS. A new skill-only critical reported by two passes on one task overrides a win. Other complete comparisons are TIE. Three integer medians make the smallest nonzero observed difference one point. A tie means insufficient separation. Verify free-text critical labels manually. Require confirmation using new tasks or graders before retention changes. Show median paired token and wall-time ratios independently. Above 1 means the skill costs more. An incomplete panel is never a tie.

References include [OpenCode skills](https://opencode.ai/docs/skills/), [activation testing](https://agentskills.io/skill-creation/optimizing-descriptions) and [output evaluation](https://agentskills.io/skill-creation/evaluating-skills).
