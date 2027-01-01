#!/usr/bin/env python3
"""Build / refresh a cascading skill router + library from installed agent skills.

Turns every installed skill (a dir with SKILL.md, or a flat *.md skill file with
frontmatter) into a library entry under:
  <home>/.config/opencode/skills/skill-router/library/<category>/<skill-id>/
and replaces the advertised skill set with ONE skill: `skill-router` (its
SKILL.md lists the categories; per-category `_index.md` files list each skill's
status + one-line purpose + path). The human-facing registry stays at
  <home>/.config/opencode/skills-registry/categories/<category>.md
and its rows supply categories + statuses (unknown status -> UNTESTED).

Measured effect on a 104-skill install: first-prompt input 16,904 -> ~6,500
tokens (~61.5%), because only one skill's metadata is advertised each step.

Modes (dry-run is the default; --apply is required to write anything):
  --scan         print proposed id -> category/status table (no writes)
  (no flags)     report what would move (no writes)
  --apply        back up skill dirs, move skills into the library, write indexes
  --reindex      refresh _index.md + router SKILL.md from the EXISTING library
                 (no moves; dry-run unless --apply is also passed)

Rules baked in: never pre-create an <id> dir before moving a skill dir (that
nests id/id/); never touch anything outside --home; refuse to overwrite an
existing library on a first apply (use --reindex instead); the router
description names the domains so natural prompts trigger it.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import time
import zipfile

CATS = ["research", "software", "ux-design", "marketing", "social-content",
        "documents", "workflow-meta", "niche"]

ROUTER_DESC = (
    "Route skill audits and specialized work for tasks "
    "about research (market/competitor research, startup validation), "
    "software/coding (debugging, tests/TDD, code review, web app testing), "
    "UX/design (visual design direction, accessibility, UI guidelines), "
    "marketing (copywriting, pricing, SEO, ads, email), social media "
    "(captions, carousels, reels, comments, DMs), documents (docx, pdf, xlsx, "
    "pptx, transcripts), or workflow (specs, tickets, handoff, planning, "
    "skills). Read the skill library index, then follow the matching SKILL.md."
)

KEYWORDS = [
    ("documents", ("docx", "pdf", "pptx", "xlsx", "spreadsheet", "presentation",
                   "word doc", "transcri", "document")),
    ("social-content", ("instagram", "ig-", "social", "reel", "caption",
                        "carousel", "tiktok", "youtube", "linkedin post")),
    ("marketing", ("mkt-", "marketing", "pricing", "seo", "copywriting",
                   "conversion", "cro", "ads", "email campaign", "gtm",
                   "offer", "a/b test")),
    ("ux-design", ("design", "ux", "ui ", "accessib", "css", "frontend",
                   "typography", "layout", "visual")),
    ("software", ("code", "coding", "debug", "tdd", "test", "refactor",
                  "git", "software", "web app", "playwright", "python",
                  "typescript", "javascript", "react")),
    ("research", ("research", "search", "scrap", "crawl", "survey",
                  "interview", "competitor", "market", "customer")),
    ("workflow-meta", ("workflow", "spec", "ticket", "handoff", "plan", "skill",
                       "meta", "report", "review process", "checklist")),
]


def guess_category(sid, desc, catmap):
    if sid in catmap:
        return catmap[sid]
    hay = (sid + " " + (desc or "")).lower()
    for cat, words in KEYWORDS:
        if any(w in hay for w in words):
            return cat
    return "niche"


def _clean_cell_name(raw):
    # strip markdown emphasis, the priority-star marker and legacy "?" markers
    return raw.strip().strip("`").replace("*", "").replace("\u2605", "").replace("?", "").strip()


def load_registry(registry_categories_dir):
    """Return (catmap, statusmap) from the registry category markdown files."""
    catmap, status = {}, {}
    if not os.path.isdir(registry_categories_dir):
        return catmap, status
    for cat in CATS:
        p = os.path.join(registry_categories_dir, cat + ".md")
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8", errors="replace"):
            if not line.startswith("|"):
                continue
            cells = [x.strip() for x in line.strip().strip("|").split("|")]
            if not cells or set(cells[0]) <= set("-: ") or cells[0].lower() == "skill":
                continue
            st = cells[2] if len(cells) > 2 else ""
            for tok in re.split(r"[/,]", cells[0]):
                name = _clean_cell_name(tok)
                if re.match(r"^[a-z0-9][a-z0-9\-]+$", name) and not name.startswith("<"):
                    catmap.setdefault(name, cat)
                    if re.match(r"^[A-Z_]+$", st):
                        status[name] = st
    return catmap, status


def scan_skills(src):
    out = []
    if not os.path.isdir(src):
        return out
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        if root == src:
            for f in files:
                if f.endswith(".md") and f != "SKILL.md":
                    out.append((os.path.splitext(f)[0], os.path.join(root, f), "file"))
        if "SKILL.md" in files:
            out.append((os.path.basename(root), os.path.join(root, "SKILL.md"), "dir"))
            dirs[:] = []
    return out


def frontmatter(txt):
    """Extract (name, description) from YAML-ish frontmatter, incl. block scalars."""
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---", txt, re.S)
    fm = m.group(1) if m else ""
    nm = re.search(r"^name:\s*(.+)$", fm, re.M)
    name = nm.group(1).strip().strip("\"'") if nm else None
    dm = re.search(r"^description:\s*(.*)$", fm, re.M)
    desc = ""
    if dm:
        first = dm.group(1).strip()
        if first in (">", ">-", ">+", "|", "|-", "|+", "") or first.startswith(">") or first.startswith("|"):
            lines = []
            for ln in fm[dm.end():].splitlines():
                if ln.strip() == "":
                    continue
                if ln[:1] in (" ", "\t"):
                    lines.append(ln.strip())
                else:
                    break
            desc = " ".join(lines)
        else:
            desc = first.strip().strip("\"'")
    desc = re.sub(r"\s+", " ", desc).strip()
    return name, desc


def trim_desc(desc, limit=180):
    """Trim a description to <= limit chars at a word boundary."""
    if len(desc) <= limit:
        return desc
    cut = desc[:limit - 3].rsplit(" ", 1)[0]
    return (cut or desc[:limit - 3]).rstrip(",;: ") + "..."


def router_body(bycat):
    cat_lines = []
    for category in sorted(bycat):
        if any(item["id"] == "skill-eval" for item in bycat[category]):
            cat_lines.append(f"For skill activation or value audits, check the {category} index for skill-eval.")
    for cat in sorted(bycat):
        cat_lines.append(f"- **{cat}** ({len(bycat[cat])} skills): read `<base dir>/library/{cat}/_index.md`")
    return (
        "# Skill Router\n\n"
        "You have a library of specialized skills that is NOT listed in your prompt.\n"
        "Before answering any specialized task, find and follow the matching skill.\n\n"
        "## How to use (3 hops)\n\n"
        "1. Pick the category below that fits the task and read its index with the\n"
        "   `read` tool. The library lives inside THIS skill's base directory (the skill\n"
        "   tool output shows `Base directory for this skill: <dir>`), under\n"
        "   `<base dir>/library/<category>/_index.md`.\n"
        + "\n".join(cat_lines) + "\n"
        "2. Read `<base dir>/library/<category>/_index.md`, choose the best-matching skill ID.\n"
        "3. Read that skill's `SKILL.md` (path listed in the index) and follow its\n"
        "   instructions. Supporting files live in the same folder; paths are relative\n"
        "   to the skill folder.\n\n"
        "Skills marked `EXCLUDED` in the index are on-request only: use one only when\n"
        "the user explicitly asks for that field or skill; otherwise pick a non-EXCLUDED\n"
        "skill or proceed without one. (Library skills are plain files, so the registry\n"
        "status is the gate - there is no autoinvoke flag to hide them.)\n\n"
        "If no skill fits, say so briefly and proceed normally. Never pretend a skill\n"
        "was loaded unless you read its SKILL.md.\n"
    )


def render_index(cat, es, status):
    es = sorted(es, key=lambda x: x["id"])
    lines = [f"# Skills: {cat} ({len(es)})", "",
             "| skill-id | status | what it does | path |", "|---|---|---|---|"]
    for e in es:
        st = status.get(e["id"], "UNTESTED")
        lines.append(f"| {e['id']} | {st} | {trim_desc(e['desc'], 180)} | library/{cat}/{e['id']}/SKILL.md |")
    return "\n".join(lines) + "\n"


def write_indexes(lib, bycat, status, apply=False):
    written = []
    for cat in sorted(bycat):
        idx = os.path.join(lib, cat, "_index.md")
        written.append((cat, idx, render_index(cat, bycat[cat], status)))
    if apply:
        for cat, idx, text in written:
            os.makedirs(os.path.dirname(idx), exist_ok=True)
            open(idx, "w", encoding="utf-8").write(text)
    return written


def backup_skills(home, skills_root, agents_root):
    bdir = os.path.join(home, ".config", "opencode", "backups")
    os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    zpath = os.path.join(bdir, f"skills-before-router-{stamp}.zip")
    n = 0
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for label, root in (("skills", skills_root), (".agents-skills", agents_root)):
            if not os.path.isdir(root):
                continue
            for r, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for f in files:
                    p = os.path.join(r, f)
                    z.write(p, os.path.join(label, os.path.relpath(p, root)))
                    n += 1
    return zpath, n


def main():
    ap = argparse.ArgumentParser(description="Build/refresh a cascading skill router + library.")
    ap.add_argument("--home", required=True, help="home root to operate on (use a temp home for tests)")
    ap.add_argument("--registry", default=None,
                    help="registry categories dir (default: <home>/.config/opencode/skills-registry/categories)")
    ap.add_argument("--apply", action="store_true", help="perform the move / write (otherwise dry-run)")
    ap.add_argument("--reindex", action="store_true",
                    help="refresh _index.md + router SKILL.md from the existing library (no moves)")
    ap.add_argument("--scan", action="store_true", help="print proposed category/status table only")
    ap.add_argument("--no-backup", action="store_true", help="skip the pre-apply zip backup")
    a = ap.parse_args()
    home = os.path.abspath(a.home)
    reg = a.registry or os.path.join(home, ".config", "opencode", "skills-registry", "categories")
    catmap, status = load_registry(reg)
    skills_root = os.path.join(home, ".config", "opencode", "skills")
    agents_root = os.path.join(home, ".agents", "skills")
    router_dir = os.path.join(skills_root, "skill-router")
    lib = os.path.join(router_dir, "library")

    if a.reindex:
        if not os.path.isdir(lib):
            raise SystemExit("no library at %s" % lib)
        bycat = {}
        for p in sorted(glob.glob(lib + "/*/*/SKILL.md")):
            sid = os.path.basename(os.path.dirname(p))
            cat = os.path.basename(os.path.dirname(os.path.dirname(p)))
            txt = open(p, encoding="utf-8", errors="replace").read()
            name, desc = frontmatter(txt)
            if not desc:
                print("WARN no description:", p, file=sys.stderr)
            bycat.setdefault(cat, []).append({"id": sid, "name": name or sid, "desc": desc})
        idxs = write_indexes(lib, bycat, status, apply=a.apply)
        body = router_body(bycat)
        gm = f"---\nname: skill-router\ndescription: {ROUTER_DESC}\n---\n\n"
        if a.apply:
            for cat, path, text in idxs:
                open(path, "w", encoding="utf-8").write(text)
            open(os.path.join(router_dir, "SKILL.md"), "w", encoding="utf-8").write(gm + body)
            json.dump({"n": sum(len(v) for v in bycat.values()),
                       "cats": {k: len(v) for k, v in sorted(bycat.items())},
                       "reindexed": True},
                      open(os.path.join(router_dir, "build_summary.json"), "w", encoding="utf-8"), indent=1)
        print(json.dumps({"home": home, "mode": "reindex-apply" if a.apply else "reindex-dry-run",
                          "n": sum(len(v) for v in bycat.values()),
                          "cats": {k: len(v) for k, v in sorted(bycat.items())},
                          "empty_descriptions": sum(1 for v in bycat.values() for e in v if not e["desc"]),
                          "statuses_known": sum(1 for v in bycat.values() for e in v if e["id"] in status)}))
        if not a.apply:
            print(json.dumps({"note": "dry-run: pass --apply to write indexes + router SKILL.md"}))
        return

    entries = []
    for src in (skills_root, agents_root):
        for sid, path, kind in scan_skills(src):
            if sid == "skill-router":
                continue
            txt = open(path, encoding="utf-8", errors="replace").read()
            name, desc = frontmatter(txt)
            if not desc:
                continue
            entries.append({"id": sid, "name": name or sid, "desc": desc,
                            "cat": guess_category(sid, desc, catmap),
                            "src": path, "kind": kind})
    summary = {"home": home, "mode": "scan" if a.scan else ("apply" if a.apply else "dry-run"),
               "n": len(entries),
               "cats": {c: sum(1 for e in entries if e["cat"] == c) for c in sorted({e["cat"] for e in entries})}}
    print(json.dumps(summary))
    if a.scan:
        for e in sorted(entries, key=lambda x: (x["cat"], x["id"])):
            print(f"{e['cat']:<14} {e['id']:<32} {status.get(e['id'], 'UNTESTED'):<10} {trim_desc(e['desc'], 90)}")
        return
    if not a.apply:
        for e in sorted(entries, key=lambda x: (x["cat"], x["id"])):
            print(f"PLAN move {e['kind']:<4} {e['src']} -> library/{e['cat']}/{e['id']}  [{status.get(e['id'], 'UNTESTED')}]")
        print("dry-run: nothing written. Pass --apply to move skills into the library.")
        return
    if os.path.exists(lib):
        print("library already exists; use --reindex --apply to refresh indexes (no moves)", file=sys.stderr)
        sys.exit(2)
    ids = [e["id"].casefold() for e in entries]
    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate skill IDs. Resolve these before moving any skills.")
    if not a.no_backup:
        zpath, n = backup_skills(home, skills_root, agents_root)
        print(f"backup: {zpath} ({n} files) - rollback = restore it over the skills dirs")
    os.makedirs(lib, exist_ok=True)
    moved = []
    for e in entries:
        parent = os.path.join(lib, e["cat"])
        os.makedirs(parent, exist_ok=True)
        d = os.path.join(parent, e["id"])
        if e["kind"] == "dir":
            # move the skill dir itself to <cat>/<id> (do NOT pre-create <id>,
            # or shutil.move nests it as <id>/<id>/ - the rollout bug)
            src_dir = os.path.dirname(e["src"])
            if os.path.exists(d):
                raise SystemExit("target already exists: %s" % d)
            shutil.move(src_dir, d)
            moved.append((src_dir, d))
        else:
            os.makedirs(d, exist_ok=True)
            shutil.move(e["src"], os.path.join(d, "SKILL.md"))
            moved.append((e["src"], os.path.join(d, "SKILL.md")))
    for src in (skills_root, agents_root):
        if not os.path.isdir(src):
            continue
        for name in os.listdir(src):
            p = os.path.join(src, name)
            if os.path.abspath(p) == os.path.abspath(router_dir):
                continue
            if os.path.isdir(p) and not os.listdir(p):
                os.rmdir(p)
    bycat = {}
    for e in entries:
        bycat.setdefault(e["cat"], []).append(e)
    write_indexes(lib, bycat, status, apply=True)
    body = router_body(bycat)
    gm = f"---\nname: skill-router\ndescription: {ROUTER_DESC}\n---\n\n"
    open(os.path.join(router_dir, "SKILL.md"), "w", encoding="utf-8").write(gm + body)
    json.dump({"n": len(moved), "cats": {k: len(v) for k, v in sorted(bycat.items())}},
              open(os.path.join(router_dir, "build_summary.json"), "w", encoding="utf-8"), indent=1)
    print("built", router_dir, "moved:", len(moved), "cats:", {k: len(v) for k, v in sorted(bycat.items())})


if __name__ == "__main__":
    main()
