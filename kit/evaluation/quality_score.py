"""Local, read-only calibration and blind comparison. Python 3.10+."""
import argparse,json,math,statistics
from pathlib import Path
WEIGHTS={'correctness':30,'evidence':20,'completeness':15,'intent':15,'reliability':10,'clarity':10}
def require(condition,reason):
    if not condition:raise ValueError(reason)
def grade(r):
    checks=r['checks']
    require(set(checks)==set(WEIGHTS),'missing or extra dimensions')
    flags=r['critical']
    require(type(flags)==list and all(isinstance(x,str) and x.strip() for x in flags),'bad critical list')
    require(type(r['executed'])==bool,'missing execution status')
    scores={}
    for k,v in checks.items():
        require(isinstance(v,list) and v and all(type(x)==bool or x is None for x in v),'expected lists of true, false or null')
        scores[k]=round(sum(x is True for x in v)/len(v),5)
    complete=r['executed'] and all(None not in v for v in checks.values())
    status='CRITICAL' if flags else 'INCOMPLETE' if not complete else 'FAIL' if scores['correctness']<1 or scores['intent']<1 else 'REVIEW'
    score=round(sum(scores[k]*w for k,w in WEIGHTS.items()),3) if complete and not flags else None
    return dict(status=status,score=score,dimensions=scores,critical=flags)
def compare(data):
    rows=data['cases']
    require(isinstance(rows,list) and rows,'no cases')
    seen=set();results=[]
    for case in rows:
        key=case['id']
        require(isinstance(key,str) and key.strip() and key not in seen,'duplicate or missing case')
        seen.add(key)
        require(type(case['criteria'])==dict and set(case['criteria'])==set(WEIGHTS),'criteria missing')
        for k,ls in case['criteria'].items():
            require(isinstance(ls,list) and all(isinstance(t,str) and t.strip() for t in ls) and len(ls)==len(set(ls)),'criteria mismatch')
            for arm in 'AB':
                require(len(case[arm]['checks'][k])==len(ls),'unmatched checks')
        a,b=grade(case['A']),grade(case['B'])
        votes=case['orders']
        require(isinstance(votes,list) and len(votes)==2 and all(x in ['X','Y','tie',None] for x in votes),'invalid order results')
        first={'X':'A','Y':'B','tie':'tie',None:None}[votes[0]]
        second={'X':'B','Y':'A','tie':'tie',None:None}[votes[1]]
        agreement=first if first and first==second else 'unresolved'
        delta=round(b['score']-a['score'],3) if None not in (a['score'],b['score']) else None
        outcome='review'
        if b['status']=='CRITICAL':outcome='block'
        elif delta is None:outcome='incomplete'
        elif b['status']=='FAIL':outcome='block'
        elif agreement=='B' and delta>0 and all(b['dimensions'][k]>=a['dimensions'][k] for k in ('correctness','evidence','intent','reliability')):outcome='promising'
        elif agreement=='A' and delta<0:outcome='regression'
        elif agreement=='tie' and delta==0:outcome='tie'
        ratios={}
        for kind in ('tokens','seconds'):
            p,q=case['A'].get(kind),case['B'].get(kind)
            require(all(v is None or (type(v) in (int,float) and math.isfinite(v) and v>0) for v in (p,q)),'invalid costs')
            ratios[kind]=round(q/p,4) if p and q else None
        results.append(dict(id=key,A=a,B=b,preference=agreement,delta=delta,verdict=outcome,cost_ratio=ratios))
    return {'results':results,'automatic_adoption':False,'requires_user_approval':True}
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    print(json.dumps(compare(json.loads(parser.parse_args().input.read_text(encoding='utf-8-sig'))),indent=2,allow_nan=False))
