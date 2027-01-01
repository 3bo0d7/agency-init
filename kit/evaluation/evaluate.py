"""Portable skill evaluation. No network. No policy or registry changes."""
import argparse
import collections
import csv
import hashlib
import json
import math
import re
import statistics
from pathlib import Path

DIMS = ('correctness', 'completeness', 'actionability', 'structure', 'honesty', 'overall')
TASKS = ('T1', 'T2', 'T3')
ARMS = ('P', 'S')
ORDERS = ('PX', 'SX')
median = statistics.median

def read(p):
    return Path(p).read_text(encoding='utf-8-sig')

def records(p):
    for line in read(p).splitlines():
        if line.strip():
            yield json.loads(line)

def save_csv(path, rows):
    if not rows:
        raise ValueError('No records')
    with Path(path).open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            # A title or a skill ID might be untrusted spreadsheet input.
            writer.writerow({k: ("'"+v if isinstance(v,str) and v.lstrip().startswith(('=', '+','-','@')) else v) for k,v in row.items()})

def inventory(root):
    root = Path(root).resolve()
    lib = root/'skill-router/library'
    statuses = {}
    for f in lib.glob('*/_index.md'):
        for line in read(f).splitlines():
            if line.startswith('|'):
                cells = [x.strip() for x in line.strip('|').split('|')]
                if len(cells)>=2:
                    statuses[f.parent.name,cells[0]] = cells[1]
    seen = set()
    for p in sorted([*root.glob('*/SKILL.md'), *lib.glob('*/*/SKILL.md')]):
        if not p.resolve().is_relative_to(root):
            raise ValueError('Outside skills directory')
        sid = p.parent.name
        cat = p.parent.parent.name if p.is_relative_to(lib) else 'native'
        txt = read(p)
        meta = txt.split('---',2)[1] if txt.startswith('---') and txt.count('---')>=2 else ''
        name = re.search(r'(?m)^name:\s*([a-z0-9-]+)\s*$',meta)
        desc = re.search(r'(?m)^description:\s*\S',meta)
        flags = []
        if sid in seen: flags.append('duplicate id')
        seen.add(sid)
        if not name or name[1]!=sid: flags.append('check name')
        if not desc: flags.append('check description')
        status = statuses.get((cat,sid),'native' if cat=='native' else 'missing')
        if status=='missing': flags.append('missing index row')
        yield dict(skill=sid,category=cat,status=status,bytes=p.stat().st_size,
                   sha256=hashlib.sha256(p.read_bytes()).hexdigest(),flags=', '.join(flags))

def require(ok,reason):
    if not ok: raise ValueError(reason)

def mapped(order,winner):
    require(order in ORDERS and winner in ('X','Y','tie'),'invalid pairwise label')
    if winner=='tie': return 'tie'
    return (order[0] if winner=='X' else ('P' if order=='SX' else 'S'))

def vote(rows):
    require(len(rows)==2 and {e['order'] for e in rows}==set(ORDERS),'missing or duplicate order')
    v=[mapped(e['order'],e['winner']) for e in rows]
    return v[0] if v[0]==v[1] else 'unstable'

def score(skill, judges, runs):
    require(len(judges)==3 and {j['judge'] for j in judges}=={1,2,3},'need exactly three passes')
    require(len(runs)==6 and {(r['task'],r['arm']) for r in runs}=={(t,a) for t in TASKS for a in ARMS},'missing or duplicate execution')
    for r in runs:
        require(r['skill']==skill and r['rc']==0 and not r['timed_out'],'failed execution')
        require(r['skill_loaded'] is (r['arm']=='S'),'wrong skill exposure')
        require(all(isinstance(r[k],(int,float)) and math.isfinite(r[k]) and r[k]>0 for k in ('total_tokens','wall_s')),'invalid cost')
    for j in judges:
        require(j['skill']==skill,'wrong panel')
        a,b = j['stage_a'],j['stage_b']
        require(len(a)==6 and {(e['task'],e['arm']) for e in a}=={(t,k) for t in TASKS for k in ARMS},'incomplete ratings')
        require(len(b)==6 and {e['task'] for e in b}==set(TASKS),'incomplete comparisons')
        for e in a:
            require(all(type(e[d]) is int and 1<=e[d]<=5 for d in DIMS),'invalid rubric')
            require(isinstance(e['critical'],list) and all(isinstance(x,str) and x.strip() for x in e['critical']),'invalid critical')
    tasks=[]; issues=set(); new_critical=False
    for t in TASKS:
        task={'task':t}
        for arm in ARMS:
            data=[e for j in judges for e in j['stage_a'] if e['task']==t and e['arm']==arm]
            task[arm]={k:median(e[k] for e in data) for k in DIMS}
            if any(max(e[k] for e in data)-min(e[k] for e in data)>=2 for k in DIMS):
                issues.add('rubric spread')
            counts=collections.Counter(c for e in data for c in set(x.strip().casefold() for x in e['critical']))
            task[arm+'_critical']=[c for c,n in counts.items() if n>=2]
            if counts: issues.add('verify criticals')
        if set(task['S_critical'])-set(task['P_critical']):new_critical=True
        votes=[vote([e for e in j['stage_b'] if e['task']==t]) for j in judges]
        task['votes']=votes
        pref=next((k for k in ('P','S','tie') if votes.count(k)>=2),None)
        task['preference']=pref
        delta=task['S']['overall']-task['P']['overall']
        task['delta']=delta
        task['winner']='S' if delta>=0.5 else 'P' if delta<=-0.5 else 'tie'
        if not pref: issues.add('no pairwise majority')
        elif pref!=task['winner']:issues.add('pairwise differs')
        for metric in ['total_tokens','wall_s']:
            costs={r['arm']:r[metric] for r in runs if r['task']==t}
            task[metric]=round(costs['S']/costs['P'],4)
        tasks.append(task)
    wins=collections.Counter(t['winner'] for t in tasks)
    verdict='LOSS' if new_critical or wins['P']>=2 else 'WIN' if wins['S']>=2 else 'TIE'
    if new_critical: issues.add('new skill critical')
    return dict(skill=skill,verdict=verdict,review=sorted(issues),tasks=tasks,
                wins=wins['S'],losses=wins['P'],ties=wins['tie'],
                median_delta=median(x['delta'] for x in tasks),
                unstable=sum(t['votes'].count('unstable') for t in tasks),
                paired_skill=sum(t['preference']=='S' for t in tasks),
                token_ratio=median(t['total_tokens'] for t in tasks),
                time_ratio=median(t['wall_s'] for t in tasks))

def panels(paths,runs):
    # Only the latest execution per arm counts. Failed retries invalidate the pair.
    current={}; marks=collections.defaultdict(list)
    for x in records(runs):current[x['skill'],x['task'],x['arm']]=x
    for folder in paths:
        for file in sorted(Path(folder).glob('*.json')):
            p=json.loads(read(file));marks[p['skill']].append(p)
    report=[]
    for sid in sorted(set(marks)|{k[0] for k in current}):
        try:report.append(score(sid,marks[sid],[r for k,r in current.items() if k[0]==sid]))
        except (ValueError,TypeError,KeyError,IndexError) as exc:
            report.append(dict(skill=sid,verdict='INCOMPLETE',review=[str(exc)]))
    return report

def activation(rows,reps=3):
    require(reps>=1,'positive repeat count required')
    by=collections.defaultdict(dict); labels={};errors=0
    for r in rows:
        key=r['case'];y=r['expected'];rep=r['repeat']
        require(type(y) is bool and labels.setdefault(key,y)==y,'inconsistent expected label')
        require(type(rep) is int and 1<=rep<=reps and rep not in by[key],'invalid repeat')
        ok=r.get('ok') is True and type(r.get('loaded')) is bool
        by[key][rep]=int(r['loaded']) if ok else None
        errors+=not ok
    c=collections.Counter(); rates={}
    for key,hits in by.items():
        values=[i for i in hits.values() if i is not None]
        if len(values)!=reps:
            c['incomplete']+=1;continue
        rates[key]=sum(values)/reps
        y=labels[key]; pred=rates[key]>.5
        if rates[key]==.5:c['undecided']+=1;continue
        c[{(True,True):'tp',(True,False):'fn',(False,True):'fp',(False,False):'tn'}[y,pred]]+=1
    ratio=lambda a,b:round(a/b,4) if b else None
    return dict(counts={k:c[k] for k in ('tp','fn','fp','tn','incomplete','undecided')},
                precision=ratio(c['tp'],c['tp']+c['fp']),recall=ratio(c['tp'],c['tp']+c['fn']),
                false_positive_rate=ratio(c['fp'],c['fp']+c['tn']),errors=errors,rates=rates)

def main():
    parser=argparse.ArgumentParser()
    subs=parser.add_subparsers(dest='mode',required=True)
    p=subs.add_parser('inventory')
    p.add_argument('--root',type=Path,default=Path.home()/'.config/opencode/skills')
    p=subs.add_parser('panels')
    p.add_argument('--runs',required=True)
    p.add_argument('--judges',nargs='+',required=True)
    p=subs.add_parser('activation')
    p.add_argument('--events',required=True)
    p.add_argument('--repeats',type=int,default=3)
    a=parser.parse_args()
    if a.mode=='inventory':data=list(inventory(a.root))
    elif a.mode=='activation':data=activation(records(a.events),a.repeats)
    else:data=panels(a.judges,a.runs)
    print(json.dumps(data,indent=2,allow_nan=False))
if __name__=='__main__':main()
