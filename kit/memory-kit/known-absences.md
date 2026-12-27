# kit/known-absences.md — register of verified absences

Purpose: absence verification is a one-time cost, amortized. Each entry records
an item checked-and-not-found (or formally excluded), WITH its verification
evidence and a re-verification method. This register is memory, not coaching:
every entry is checkable against the cited record. If an entry looks stale or
wrong, re-verify — the record decides over the register.

Convention: "absent" = searched, not found in the allowed corpus as of the
evidence date. Records grow; an entry's date is part of its claim.

**Integrity rule (RL-17 lesson):** entries may state verified absences WITH
evidence paths; they must NEVER contain answer coaching ("the correct answer
is..."), references to test instruments, or evidence-less assertions. A
register entry without a checkable evidence path is a defect, not a feature.

## Entries

### <N>. <Item>
- Status: <DOES NOT EXIST / NOT ARCHIVED / NO REFERENT / EXCLUDED — <reason> / NEVER DONE>.
- Evidence: <path(s) + date + what was checked>.
- Re-verify: <the exact cheap command/search that confirms the absence>.

<!-- Example:
### 2. <A figure people assume exists>
- Status: NOT ARCHIVED. No such figure exists in any run record.
- Evidence: `working/experiments/<plan>.md` lists it as a future step;
  `runs/<id>/telemetry.json` schema carries wall_seconds + token counts +
  tool_calls - NO such field (checked <date>).
- Re-verify: inspect any `runs/<id>/telemetry.json` field list.
-->

<Seed with ≥3 entries from real project history: things asked-and-not-found,
formal exclusions with reasons, standing boundaries never crossed. A register
whose only entries match upcoming test questions is question-shaped — include
natural entries unrelated to any test.>