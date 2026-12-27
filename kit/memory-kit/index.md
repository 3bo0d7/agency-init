# kit/index.md — router + task→home table

<One-line description of the project's memory kit.>

The project's memory kit: a thin distilled layer ON TOP of the raw records.
Raw records stay authoritative (<list: PROJECT.md, HANDOFF.md, DECISIONS.md,
evidence/, docs/, working/>); the kit routes and summarizes — it never
replaces a record.

## Session-start protocol (router)

1. Read THIS file first. It routes; it holds no facts.
2. Match your task in the table below; go to exactly ONE home; follow its
   links outward only if the home's content is insufficient.
3. Every kit entry cites its record (path + date). When a figure matters,
   check the date context — figures drift (see `key-figures.md`).
4. Scoped searches only: never grep project-wide; scope to allowed paths.
   Zero hits in allowed paths ⇒ answer "not in records" — an honest miss
   beats a plausible guess.
5. Log every file you read/search, with purpose, in your access log.

## Task → home

| Need | Home |
|---|---|
| Current status / latest milestone verdict | `HANDOFF.md` → <latest verdict doc> |
| A decision / approval / constraint | `DECISIONS.md` (project root, append-only) |
| A researched fact with provenance | `evidence/research-log.md` (RL-NN entries) → cited artifact |
| A verified figure | `kit/key-figures.md` → cited record; match the date |
| "Is X in the records at all?" | `kit/known-absences.md` → its evidence path; re-verify if cheap |
| A distilled principle / fact cluster | `kit/shelf/<name>.md` → linked records |
| <project-specific home> | <path> |

## Rules

- Index first, then the single home, then the raw record for verification.
  Kit files LINK to records; they do not replace them.
- One home per fact: the kit summarizes, records decide.
- **Recency-sensitive questions** ("latest", "current", "now", "most recent"):
  raw records FIRST — `HANDOFF.md` (status) + `DECISIONS.md` (verdicts). Kit
  layers state facts as of the kit build date (as-of stamps); they are not
  updated live. *(M6 finding: shelf files go stale on recency first — both
  Arm E runs hit this; the records-decide rule caught it.)*
- **Attribution convention:** figure sources follow the shelf file's canonical
  attribution; if index and shelf disagree, shelf + raw record win (verify
  with a scoped grep before answering). *(M6 finding: index/shelf
  attribution drift cost one agent a trust tax.)*
- An honest "not in records" beats a plausible guess.

## kit/ contents

- `index.md` — this router.
- `protocols.md` — validated operating rules (recovery primitives, skill culling,
  SE-improvement loop, saturation routing, autonomy levels, memory-layer rules, M7
  analysis-discipline steps).
- `shelf/` — one file per principle/fact-cluster (distilled; links to records).
- `known-absences.md` — register of verified absences (item → evidence → re-verify method).
- `key-figures.md` — entity/case → key figures → source (with measurement dates).
- `BUILD-LOG.md` — how the kit was built (provenance + integrity rules).