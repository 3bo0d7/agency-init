# Validated Skills Registry

A categorized catalog of agent skills you consult **before** using anything
you haven't validated. The rule is lookup-first: never silently lean on an
unfamiliar skill for high-stakes work.

> Template shipped with `agency-init`. Fresh installs start with empty category
> tables - fill rows as you install/validate skills. The live working copy of
> this registry is `~/.config/opencode/skills-registry/`.

## The lookup-first rule

1. Find the skill's field in the table below -> open that category file.
2. Read the skill's **Status**:
   - **VALIDATED** - passed the full A/B cull; safe to use, evidence linked.
   - **CANDIDATE** - mock-test designed, not yet run; use with caution, or
     run the A/B first if the stakes are high.
   - **UNTESTED** - catalogued only; treat as unknown until validated.
   - **DORMANT** - available but not needed for current work.
   - **EXCLUDED** - deliberately not used (duplication / on-request only);
     see the note. Do not reach for it by default.
   - **OUTDATED** - superseded or stale; do NOT use; see the note + replacement.
3. If a skill is not in the registry at all -> it is a **candidate**. Run the
   A/B cull (`validation/protocol.md`) before relying on it.
4. Record every validation result back here (status + evidence + date).

## Fields

| Field | File | Use for |
|---|---|---|
| Research & evidence | `categories/research.md` | finding/verifying facts, market & customer research |
| Software & engineering | `categories/software.md` | coding, testing, debugging, reviews |
| UX & design | `categories/ux-design.md` | frontend, visual design, UX review |
| Marketing & business | `categories/marketing.md` | copy, pricing, offers, GTM, SEO, ads |
| Social & content | `categories/social-content.md` | social posts, reels, carousels, scheduling |
| Documents | `categories/documents.md` | docx / pdf / pptx / xlsx |
| Workflow & meta | `categories/workflow-meta.md` | planning, reporting, skill lifecycle, orchestration |
| Niche & platform | `categories/niche.md` | platform-specific skills, browser automation, etc. |

## Status vocabulary

`VALIDATED` / `CANDIDATE` / `UNTESTED` / `DORMANT` / `EXCLUDED` / `OUTDATED`

## How a skill gets validated

See `validation/protocol.md` (step-0 security pre-check, full A/B cull,
visual-validation method). Per-skill records use `_entry-template.md`. Update
the registry at every promotion/rejection; never silently.

Unverified leads are NOT installed skills and cannot be used for high-stakes
work until they pass identity/provenance check + security pre-check + full
A/B cull. Keep leads in `validation/to-be-tested.md` (create it when needed).

## Where skills live - cascading router

- Live on disk: `~/.config/opencode/skills/skill-router/library/<category>/<skill-id>/SKILL.md`
  (plus their supporting files). ONLY `skill-router` is advertised to the
  model; it reads `<base dir>/library/<category>/_index.md`, then the chosen
  `SKILL.md`. Measured on a 104-skill install: first-prompt input dropped
  from 16,904 to ~6,500 tokens (~61.5%), because the metadata tax fell from
  ~10.4k tokens to ~0.45k.
- Human-facing lookup + validation status stays HERE in
  `skills-registry/categories/*.md`; the router's `_index.md` files mirror the
  category split and statuses.
- Install / refresh with the `skill_router.py` helper shipped in the
  `agency-init` skill (`scripts/skill_router.py`):
  - first time: `python skill_router.py --home <home> --scan`, then `--apply`
    (back up the skills dir first; rollback = restore the backup);
  - after adding/updating skills: place under `library/<cat>/<id>/`, update
    the registry row, then `python skill_router.py --home <home> --reindex --apply`;
  - dry-run is the default; `--apply` is required to write anything.
- Adding a skill: never pre-create the id dir before a move; never rely on
  frontmatter flags for library skills (they are plain files; a direct `skill`
  call with a library id fails); EXCLUDED is a convention shown in the index.
- Category tables use this row format (the router helper reads it):
  `| <skill-id> | <purpose> | <STATUS> | <notes> |`
