from pathlib import Path
import subprocess as sp, sys, os
r=Path.cwd().resolve()
home=Path.home().resolve()
mode=sys.argv[1] if len(sys.argv)>1 else 'basic'
if mode not in ('basic','gsd','files'): raise SystemExit('Use basic, gsd or files')
if r==home or r in home.parents or r.name.lower() in ('desktop','coding','projects','documents','downloads','github','models','.config','opencode','.git') or '.git' in r.parts:
    raise SystemExit('Choose an individual project folder')
if any((p/'.git').exists() for p in r.parents) or any((p/'.git').exists() for p in r.iterdir() if p.is_dir()):
    raise SystemExit('Nested or parent repository detected')
if any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE')): raise SystemExit('Unset Git overrides first')
records={'gsd':['.planning'],'files':['task_plan.md'],'basic':['PROJECT.md','HANDOFF.md']}
if any((r/x).exists() for k,v in records.items() if k!=mode for x in v): raise SystemExit('Conflicting planning system; inspect before proceeding')
dirs=['tools','resources','.opencode/skills','docs','working','evidence','deliverables']
index={'basic':'PROJECT.md and HANDOFF.md','gsd':'.planning/PROJECT.md, ROADMAP.md and STATE.md in .planning/','files':'task_plan.md, findings.md and progress.md'}
files={'AGENTS.md':'# Project guide\nRead '+index[mode]+' before resuming. Check Git status and evidence. Use tools/ for reviewed helpers, resources/ for inputs, .opencode/skills/ for local skills, docs/ for decisions, working/ for scratch, evidence/ for checks and deliverables/ for reviewed outputs. Never commit secrets or private inputs.\n',
'.gitignore':'working/\n.env\n.env.*\n*.gguf\n__pycache__/\n'}
if mode=='basic':
    files.update({'PROJECT.md':'# Goal and exclusions\n\n## Milestones, dependencies and acceptance checks\n\n## Decisions and selected skills\n','HANDOFF.md':'# Current milestone and revision\n\n## Checks, evidence and blockers\n\n## Next action\n'})
for x in dirs+list(files)+['.git']:
    if (r/x).resolve()!=r/x: raise SystemExit('Linked path: '+x)
if not (r/'.git').exists():
    if sp.run(['git','rev-parse','--git-dir'],capture_output=True).returncode==0: raise SystemExit('Already inside Git')
    sp.run(['git','init','-q'],check=True)
if Path(sp.check_output(['git','rev-parse','--show-toplevel'],text=True).strip()).resolve()!=r: raise SystemExit('Wrong Git root')
for x in dirs:
    p=r/x;p.mkdir(parents=True,exist_ok=True)
    if not any(p.iterdir()): (p/'.gitkeep').touch()
for x,s in files.items():
    try:
        with (r/x).open('x',encoding='utf-8') as f:f.write(s)
    except FileExistsError: print('Preserved',x)
print('Scaffold ready:',r,mode,'Review .gitignore before staging. Nothing committed.')
