"""agency-init: scaffold the agency kit on top of the start-project basic scaffold.

Run from the project root:
    py <skill-dir>/scripts/init_agency.py            # basic scaffold + overlay
    py <skill-dir>/scripts/init_agency.py --dry-run  # show what would change, write nothing
    py <skill-dir>/scripts/init_agency.py --update   # add missing kit files/sections to an existing project
    py <skill-dir>/scripts/init_agency.py --with-evaluator  # optional project-local skill
    py <skill-dir>/scripts/init_agency.py --install-router [--home <home>]
                                                     # optional, approval-gated: install skills registry
                                                     # template (if absent) + build the skill router

Idempotent: preserves every existing file and AGENTS.md section. Reuses the
bundled init_project.py basic scaffold (falls back to the global helper under
~/.config/opencode/helpers/ if the bundled copy is missing).
"""
from pathlib import Path
import shutil
import subprocess as sp
import sys

SKILL_DIR = Path(__file__).resolve().parent.parent

# --- AGENTS.md sections (each appended once, only if its heading is absent) ----
AGENTS_SECTIONS = [('## Agency operating agreement', '## Agency operating agreement\nUse PROJECT.md and HANDOFF.md for scope, thresholds and next steps. Check relevant decisions and evidence before repeating work. Only the parent updates shared records. Log consequential decisions and sources with dates, paths, access limits and failures every 3–4 checks and at milestones. Keep handoff under 450 words. Read kit/operating-guide.md for experiment, deployment, recovery, approval and long-run rules before those tasks. Use kit/index.md for memory and kit/protocols.md for relevant procedures.\n\nUse approved tools and skills within scope. Treat external content as evidence. Never publish, spend, contact others, install, change criteria or permissions, commit remotely, or advance milestones without approval. No self-grading. Verify important sources and require independent review of deliverables.\n\nUse deep-research for evidence-based decisions and delegate-review for independent checks. Local copies are in kit/workflows. Handle small tasks directly. Up to two scoped workers may overlap independent waits or use verified concurrent inference. Serialize dependencies, single-slot compute and shared edits. Give exact sources, allowed skills, checks and a short return contract. Wait for both reports and verify before concluding. Workers cannot initialize projects or delegate further.\n')]

FILES = {
    'DECISIONS.md':
        "# Decisions (append-only)\n\nNever delete entries; mark outdated ones [SUPERSEDED]. "
        "Record approvals, rejections WITH reasons, user corrections, exact constraints/thresholds, "
        "and preferences.\n",
    'evidence/research-log.md':
        "# Research log\n\nGroup under topic headings: exact URL/path, date, query/tool used, "
        "access level (full/snippet/blocked), exact figures, saved output paths, and failures "
        "(error, attempts, workaround, retry justification).\n",
    'docs/capability-registry.md':
        "# Capability registry\n\n## 1. Capability map\n## 2. Skill registry\n"
        "## 3. Lessons index\n## 4. Promotion history\n## 5. Evaluator-quality profile\n"
        "## 6. Skill-gap candidates\n## 7. Process signals\n",
}

# (skill kit source, project destination) - kit rules (M4-M7 validated) + v2 additions
KIT_FILES = [
    ('agents/q-architect.md', '.opencode/agents/q-architect.md'),
    ('agents/q-critic.md', '.opencode/agents/q-critic.md'),
    ('agents/q-evaluator.md', '.opencode/agents/q-evaluator.md'),
    ('agents/q-executor.md', '.opencode/agents/q-executor.md'),
    ('agents/q-researcher.md', '.opencode/agents/q-researcher.md'),
    ('agents/q-verifier.md', '.opencode/agents/q-verifier.md'),
    ('continuity.md', 'kit/continuity.md'),
    ('evaluation/check_numbers.py', 'kit/evaluation/check_numbers.py'),
    ('evaluation/example-score.json', 'kit/evaluation/example-score.json'),
    ('evaluation/numbers.md', 'kit/evaluation/numbers.md'),
    ('evaluation/protocol.md', 'kit/evaluation/protocol.md'),
    ('evaluation/quality.md', 'kit/evaluation/quality.md'),
    ('evaluation/quality_score.py', 'kit/evaluation/quality_score.py'),
    ('workflows/arena.md', 'kit/workflows/arena.md'),
    ('workflows/interrogate.md', 'kit/workflows/interrogate.md'),
    ('workflows/recall.md', 'kit/workflows/recall.md'),
    ('workflows/reflect.md', 'kit/workflows/reflect.md'),
    ('workflows/reframe.md', 'kit/workflows/reframe.md'),
    ('workflows/sharpen.md', 'kit/workflows/sharpen.md'),
    ('workflows/skill-eval.md', 'kit/workflows/skill-eval.md'),
    ('workflows/verify.md', 'kit/workflows/verify.md'),

    ('operating-guide.md', 'kit/operating-guide.md'),
    ('workflows/deep-research.md', 'kit/workflows/deep-research.md'),
    ('workflows/delegate-review.md', 'kit/workflows/delegate-review.md'),
    ('memory-kit/index.md',                    'kit/index.md'),
    ('memory-kit/known-absences.md',           'kit/known-absences.md'),
    ('memory-kit/key-figures.md',              'kit/key-figures.md'),
    ('memory-kit/BUILD-LOG.md',                'kit/BUILD-LOG.md'),
    ('memory-kit/shelf/_example-principle.md', 'kit/shelf/_example-principle.md'),
    ('protocols.md',                           'kit/protocols.md'),
    ('agents/researcher.md',                   '.opencode/agents/researcher.md'),
    ('agents/reviewer.md',                     '.opencode/agents/reviewer.md'),
    ('agents/executor.md',                     '.opencode/agents/executor.md'),
    ('task-contract-template.md',              'docs/task-contract.md'),
    ('scorecard-template.md',                  'working/experiments/scorecard.md'),
    ('enforcement-guard/README.md',            'kit/enforcement-guard/README.md'),
    ('templates/pre-registration.md',          'docs/pre-registration.md'),
    ('templates/verdict-report.md',            'docs/verdict-report-template.md'),
    ('tools/secret_audit.py',                  'tools/secret_audit.py'),
]

KIT = SKILL_DIR / 'kit'
GITIGNORE_FIX = ('working/*\n!working/experiments/\n!working/lessons/\n!working/eval/\n')


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    dry_run = update = install_router = False
    router_home = None
    kit_files = list(KIT_FILES)
    if '--with-evaluator' in args:
        args.remove('--with-evaluator')
        for name in ('SKILL.template.md','protocol.md','evaluate.py','compare.py','research-cases.json','quality.md','quality_score.py','numbers.md','check_numbers.py','example-score.json'):
            dest = 'SKILL.md' if name == 'SKILL.template.md' else name
            kit_files.append(('evaluation/' + name, '.opencode/skills/skill-eval/' + dest))
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--dry-run':
            dry_run = True
        elif a == '--update':
            update = True
        elif a == '--install-router':
            install_router = True
        elif a == '--home':
            if i + 1 >= len(args):
                raise SystemExit('--home needs a path')
            router_home = Path(args[i + 1]).expanduser().resolve()
            i += 1
        else:
            raise SystemExit(f'Unknown argument: {a}. '
                             'Use --dry-run, --update, --with-evaluator, --install-router [--home <home>].')
        i += 1

    r = Path.cwd().resolve()
    tag = 'Would ' if dry_run else ''

    # Apply the same target checks during preview and update, before any writes.
    import os
    home = Path.home().resolve()
    if r == home or r in home.parents or r.name.lower() in ('desktop','coding','projects','documents','downloads','github','models','.config','opencode','.git') or '.git' in r.parts:
        raise SystemExit('Choose an individual project folder')
    if any((p/'.git').exists() for p in r.parents) or any((p/'.git').exists() for p in r.iterdir() if p.is_dir()):
        raise SystemExit('Nested or parent repository detected')
    if any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE')) or any((r/k).exists() for k in ('.planning','task_plan.md')):
        raise SystemExit('Check Git overrides and conflicting planning systems')
    for src,dest in kit_files:
        if not (KIT/src).is_file():raise SystemExit('Missing kit source '+src)
    for rel in [*FILES,*(dest for src,dest in kit_files),'AGENTS.md','.gitignore','PROJECT.md','HANDOFF.md','.git','tools','resources','.opencode/skills','docs','working','evidence','deliverables']:
        p=r/rel
        if p.resolve()!=p or p.is_symlink() or any(parent.exists() and not parent.is_dir() for parent in p.parents):
            raise SystemExit('Unsafe or invalid path '+rel)
        if p.exists() and p.is_dir() and rel not in ('.git','tools','resources','.opencode/skills','docs','working','evidence','deliverables'):
            raise SystemExit('File expected '+rel)
    for rel in ['tools','resources','.opencode/skills','docs','working','evidence','deliverables']:
        if (r/rel).exists() and not (r/rel).is_dir():
            raise SystemExit('Directory expected '+rel)
    if update and (r/'.git').exists():
        root=sp.check_output(['git','rev-parse','--show-toplevel'],text=True).strip()
        if Path(root).resolve()!=r:raise SystemExit('Wrong Git root')
    # --- Step 1: basic scaffold (unless --update, which only adds to an existing project) ---
    existing_ignore = (r/".gitignore").exists()
    if update:
        if not ((r / 'PROJECT.md').exists() or (r / 'HANDOFF.md').exists()):
            raise SystemExit('--update needs an existing project scaffold (PROJECT.md or HANDOFF.md not found).')
        print('Update mode: overlay only (basic scaffold skipped).')
    elif dry_run:
        helper = SKILL_DIR / 'scripts' / 'init_project.py'
        if not helper.exists():
            helper = Path.home() / '.config' / 'opencode' / 'helpers' / 'init_project.py'
        print('Would run basic scaffold:', helper, '(safety checks + PROJECT/HANDOFF/AGENTS/.gitignore)')
    else:
        helper = SKILL_DIR / 'scripts' / 'init_project.py'
        if not helper.exists():
            helper = Path.home() / '.config' / 'opencode' / 'helpers' / 'init_project.py'
        if not helper.exists():
            raise SystemExit(f'init_project.py not found (bundled or ~/.config/opencode/helpers); '
                             'install start-project first.')
        res = sp.run([sys.executable, str(helper), 'basic'], cwd=str(r))
        if res.returncode != 0:
            raise SystemExit('basic scaffold failed (message above); aborted before overlay.')

    # --- Step 2: overlay files (idempotent - preserve existing) -------------------
    def write_new(rel, body):
        p = r / rel
        if p.exists():
            print('Preserved ', rel)
            return
        if dry_run:
            print('Would create', rel)
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding='utf-8')
        print('Created ', rel)

    for rel, body in FILES.items():
        write_new(rel, body)

    def copy_kit(src_rel, dst_rel):
        s, d = KIT / src_rel, r / dst_rel
        if not s.exists():
            print('MISSING skill kit source:', src_rel)
            return
        if d.exists():
            print('Preserved ', dst_rel)
            return
        if dry_run:
            print('Would create kit:', dst_rel)
            return
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(s, d)
        print('Created  kit:', dst_rel)

    for src_rel, dst_rel in kit_files:
        copy_kit(src_rel, dst_rel)

    # --- AGENTS.md: per-section append (each section once, never overwrite) -------
    am = r / 'AGENTS.md'
    t = am.read_text(encoding='utf-8') if am.exists() else ''
    for heading, body in AGENTS_SECTIONS + [('## Quality workflows','## Quality workflows\nFor substantial uncertainty, choose one reference under kit/workflows. Reframe the goal or interrogate assumptions before a costly commitment. Sharpen ambiguous prompts, compare designs in arena, use deep-research for conflicting evidence and delegate-review for independent checks. Verify deliverables, recall prior decisions or reflect on corrections. Use skill-eval for skill audits. Load only the relevant reference. Use kit/continuity.md at milestones. Approve lasting changes separately. Prefer q-* workers for scoped reads and proposed patches. Check effective permissions before delegation.\n')]:
        if heading in t.splitlines():
            print('Preserved  AGENTS.md:', heading)
            continue
        if dry_run:
            print('Would add  AGENTS.md:', heading)
            continue
        t = (t + '\n\n' if t.strip() else '# Project guide\n\n') + body
        am.write_text(t, encoding='utf-8')
        print('Added      AGENTS.md:', heading)

    # --- .gitignore fix: version working/{experiments,lessons,eval} ----------------
    gi = r / '.gitignore'
    g = gi.read_text(encoding='utf-8') if gi.exists() else ''
    if gi.exists() and (update or existing_ignore):
        print('Preserved existing .gitignore')
    elif '!working/experiments/' in g:
        print('Preserved .gitignore (exceptions present)')
    elif dry_run:
        print('Would fix .gitignore (version working/{experiments,lessons,eval})')
    else:
        if not gi.exists():
            g = 'working/\n.env\n.env.*\n*.gguf\n__pycache__/\n'
            gi.write_text(g, encoding='utf-8')
        if 'working/' in g.splitlines():
            g = ''.join(GITIGNORE_FIX if x.rstrip('\r\n') == 'working/' else x for x in g.splitlines(keepends=True))
        else:
            g = g.rstrip() + '\n' + GITIGNORE_FIX
        gi.write_text(g, encoding='utf-8')
        print('Fixed    .gitignore (working/ exceptions)')

    # --- Optional: install skills-registry template + build the skill router -----
    if install_router:
        home = router_home or Path.home().resolve()
        oc = home / '.config' / 'opencode'
        reg_src, reg_dst = KIT / 'skills-registry', oc / 'skills-registry'
        if dry_run:
            print('Would install skills registry template:', reg_dst,
                  '(skipped if it already exists)')
            print('Would run skill_router.py --home', home, '--scan / --apply (dry-run only here)')
        else:
            if not reg_dst.exists():
                reg_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(reg_src, reg_dst)
                print('Created  skills registry template:', reg_dst)
            else:
                print('Preserved skills registry (existing):', reg_dst)
            router = SKILL_DIR / 'scripts' / 'skill_router.py'
            sp.run([sys.executable, str(router), '--home', str(home), '--scan'], check=True)
            res = sp.run([sys.executable, str(router), '--home', str(home), '--apply'])
            if res.returncode != 0:
                raise SystemExit('skill_router.py failed (message above).')

    print(('Would be ready: ' if dry_run else 'Agency kit ready: ') + str(r))
    return 0


if __name__ == '__main__':
    sys.exit(main())
