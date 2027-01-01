"""Verify a numeric comparison with local source bindings. No code evaluation or network."""
from pathlib import Path
from decimal import Decimal, localcontext
import json,re,sys
num=re.compile(r'(?<![\w.,])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?!\w|[.,]\d)')
def number(s):
    if type(s) not in (str,int) or not num.fullmatch(str(s)) or len(str(s))>24:raise ValueError('Expected a short decimal number')
    return Decimal(str(s).replace(',',''))
def check(data,root):
    root=Path(root).resolve()
    variables={};sources={}
    for k,d in data['inputs'].items():
        if not re.fullmatch('[a-z][a-z0-9_]{0,30}',k):raise ValueError('Invalid identifier')
        v=number(d['value'])
        if 'file' in d:
            p=(root/d['file']).resolve()
            if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size>2000000:raise ValueError('Expected local text file under project root')
            if any(i.startswith('.') or i.lower() in ['credentials','secrets','auth.json'] for i in p.relative_to(root).parts) or p.suffix.lower() not in ('.txt','.md','.csv','.tsv','.log'):raise ValueError('Use plain evidence files')
            lines=p.read_text(encoding='utf-8-sig').splitlines()
            line=d['line']
            if type(line)!=int or not 1<=line<=len(lines):raise ValueError('Invalid source line')
            raw=lines[line-1]
            if not d.get('quote') or d['quote'] not in raw or v not in [number(m.group()) for m in num.finditer(d['quote'])]:raise ValueError('Source mismatch: '+k)
            sources[k]=[d['file'],line,str(v)]
        elif not d.get('assumption','').strip():raise ValueError('Source or declared assumption required')
        else:sources[k]=['assumption',d['assumption'],str(v)]
        variables[k]=v
    if len(data['steps'])>32:raise ValueError('Too many operations')
    with localcontext() as c:
        c.prec=60
        for dest,a,op,b in data['steps']:
            if dest in variables or not re.fullmatch('[a-z][a-z0-9_]{0,30}',dest):raise ValueError('Invalid or duplicate result')
            left,right=variables[a],variables[b]
            if op=='+':v=left+right
            elif op=='-':v=left-right
            elif op=='*':v=left*right
            elif op=='/':v=left/right
            else:raise ValueError('Unsupported operation')
            if abs(v.adjusted())>100:raise ValueError('Value out of range')
            variables[dest]=v
        a,op,b=data['compare']
        left,right=variables[a],variables[b]
        passed={'<':left<right,'<=':left<=right,'==':left==right,'>=':left>=right,'>':left>right}[op]
        return dict(inputs=sources,values={k:str(v) for k,v in variables.items()},comparison=[a,op,b],difference=str(left-right),passed=passed)
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Run from project root with one JSON specification or - for stdin')
    spec=json.load(sys.stdin) if sys.argv[1]=='-' else json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    print(json.dumps(check(spec,Path.cwd()),indent=2))
