"""Compare reviewed text-only instructions against a plain local chat completion."""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path
import urllib.request

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class LocalOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def run(skill,suite,out,port,model,effort,limit,seed):
    if not 0<port<65536 or not 0<limit<=32768:raise ValueError('Invalid port or token limit')
    instruction=Path(skill).read_text(encoding='utf-8-sig')
    if instruction.startswith('---'):instruction=instruction.split('---',2)[-1].strip()
    cases=json.loads(Path(suite).read_text(encoding='utf-8-sig'))
    if not cases or len({c['id'] for c in cases})!=len(cases):raise ValueError('Use distinct case IDs')
    for c in cases:
        if not c['prompt'].strip() or not c['checks'] or not all(isinstance(g,list) and g and all(isinstance(v,str) and v.strip() for v in g) for g in c['checks']):
            raise ValueError('A check is a nonempty list of alternative expected strings')
    root=Path(out)
    root.mkdir(parents=True,exist_ok=False)
    (root/'blind').mkdir()
    rng=random.Random(seed)
    config=dict(skill_sha256=digest(skill),suite_sha256=digest(suite),model=model,effort=effort,seed=seed,limit=limit)
    (root/'run.json').write_text(json.dumps(config,indent=2),encoding='utf8')
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}),LocalOnly())
    data=[]
    for i,c in enumerate(cases):
        first='SP' if (i+seed)%2 else 'PS'
        order=rng.choice(('PS','SP'))
        for arm in first:
            messages=[dict(role='system',content='Use the supplied material only. No tools, file access or external actions.'+('\n'+instruction if arm=='S' else '')),dict(role='user',content=c['prompt'])]
            body=dict(model=model,messages=messages,temperature=0,seed=seed+i,max_tokens=limit,
                      reasoning_effort=effort,chat_template_kwargs={'enable_thinking':True,'reasoning_effort':effort})
            req=urllib.request.Request(f'http://127.0.0.1:{port}/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
            start=time.perf_counter()
            with client.open(req,timeout=180) as response:
                answer=json.load(response)
            row=answer['choices'][0]
            text=row['message'].get('content') or ''
            if '<think' in text or '</think>' in text:raise ValueError('Unseparated reasoning')
            label='XY'[order.index(arm)]
            valid=bool(text.strip()) and row['finish_reason']=='stop'
            hits=[any(z.casefold() in text.casefold() for z in alternatives) for alternatives in c['checks']]
            entry=dict(case=c['id'],arm=arm,blind=label,ok=valid,hits=hits if valid else None,
                       wall_s=round(time.perf_counter()-start,3),tokens=answer.get('usage',{}).get('total_tokens'),
                       finish=row['finish_reason'])
            (root/'blind'/f'{i+1}-{label}.txt').write_text(text,encoding='utf8')
            with (root/'private.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(entry)+'\n')
            data.append(entry)
    return data
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('skill','suite','out','model'):ap.add_argument('--'+name,required=True)
    ap.add_argument('--port',type=int,default=8081)
    ap.add_argument('--effort',default='high')
    ap.add_argument('--limit',type=int,default=2048)
    ap.add_argument('--seed',type=int,default=741)
    rows=run(**vars(ap.parse_args()))
    print('Completed',sum(r['ok'] for r in rows),'of',len(rows),'outputs. Review blind files before opening private.jsonl.')
