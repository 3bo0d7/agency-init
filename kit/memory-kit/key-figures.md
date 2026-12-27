# kit/key-figures.md — entity/case → key figures → source

Purpose: collapse the case→figure retrieval hop. Each entry: the figure(s),
their measurement date, and the record that carries them. Records decide;
this index routes. Match the date the question asks about — figures drift
(a repo's star count measured Dec 1 vs Dec 2 can differ; the question's
as-of date decides which figure is correct).

**Attribution convention:** figure sources follow the corresponding shelf
file's canonical attribution. If this index and the shelf disagree, the shelf
+ raw record win — verify with a scoped grep before answering. *(M6 finding:
unattributed/index-vs-shelf disagreement costs agents a trust tax.)*

## Cases & experiments

### <Case/experiment name> (<run range> per <mapping file>)
- <Key figure 1>: <value + unit + context>.
- <Key figure 2>: <value + formula/derivation>.
- Source: <canonical record path(s) + date>.

## Repos & figures (with measurement dates)

| Entity | Figure | As of | Source |
|---|---|---|---|
| <repo/claim> | <value> | <date> | <RL-NN / record path> |

## Research claims (verified status)

- <Claim>: **VERIFIED / vendor self-report / UNRESOLVABLE / CLOSED-UNVERIFIED**
  (<what exactly was verified, and what was not>). Source: <RL-NN>.

## Leads (external, not project roles)

- <Lead> → <verdict + resolution detail>. Source: <RL-NN>; `HANDOFF.md`.