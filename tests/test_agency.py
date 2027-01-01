import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kit/evaluation'))
import evaluate as ev

class Evaluation(unittest.TestCase):
    def setUp(self):
        self.runs=[dict(skill='demo',task=t,arm=a,skill_loaded=a=='S',rc=0,timed_out=False,
                        total_tokens=10,wall_s=1) for t in ev.TASKS for a in ev.ARMS]
        self.panel=[dict(skill='demo',judge=n,
                         stage_a=[dict(task=t,arm=a,critical=[],**dict.fromkeys(ev.DIMS,4 if a=='S' else 3))
                                  for t in ev.TASKS for a in ev.ARMS],
                         stage_b=[dict(task=t,order=o,winner='X' if o=='SX' else 'Y')
                                  for t in ev.TASKS for o in ev.ORDERS]) for n in (1,2,3)]
    def score(self):
        return ev.score('demo',self.panel,self.runs)
    def test_critical(self):
        self.assertEqual(self.score()['verdict'],'WIN')
        for j in self.panel[:2]:
            j['stage_a'][1]['critical']=['incorrect total']
        self.assertEqual(self.score()['verdict'],'LOSS')
    def test_order(self):
        for j in self.panel[:2]:
            j['stage_b'][0]['winner']='tie'
        self.assertEqual(self.score()['unstable'],2)
        self.assertIsNone(self.score()['tasks'][0]['preference'])
    def test_wrong_arm(self):
        self.runs[1]['skill_loaded']=False
        with self.assertRaises(ValueError):self.score()
    def test_partial(self):
        self.panel[0]['stage_b'].pop()
        with self.assertRaises(ValueError):self.score()
    def test_duplicate(self):
        self.panel[0]['stage_a'][0]=self.panel[0]['stage_a'][1]
        with self.assertRaises(ValueError):self.score()
    def test_bad_rating(self):
        self.panel[0]['stage_a'][0]['honesty']=6
        with self.assertRaises(ValueError):self.score()
    def test_activation(self):
        rows=[dict(case=str(i),repeat=r,expected=i==1,loaded=r!=2,ok=i!=3) for r in range(1,4) for i in (1,2,3)]
        result=ev.activation(rows)
        self.assertEqual(result['precision'],.5)
        self.assertEqual(result['counts']['incomplete'],1)
        with self.assertRaises(ValueError):ev.activation(rows+rows)

class Scaffold(unittest.TestCase):
    def setUp(self):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.p=Path(work.name)
    def cli(self,*args,script='init_agency',success=True):
        r=subprocess.run([sys.executable,'-B',ROOT/'scripts'/(script+'.py'),*args],
                         cwd=self.p,capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode==0,success,r.stdout+r.stderr)
    def test_scaffold(self):
        self.cli('--with-evaluator','--dry-run')
        self.assertEqual(list(self.p.iterdir()),[])
        self.cli()
        e=self.p/'.opencode/skills/skill-eval'
        self.assertFalse(e.exists())
        ignore=self.p/'.gitignore'
        ignore.write_text('custom\n')
        self.cli('--update','--with-evaluator')
        self.assertTrue((e/'SKILL.md').is_file())
        self.assertTrue((self.p/'kit/workflows/deep-research.md').exists())
        for role in ['researcher','executor','reviewer']:
            text=(self.p/'.opencode/agents'/(role+'.md')).read_text(encoding='utf8')
            self.assertIn('effect: deny',text)
            self.assertNotIn('model:',text)
        (e/'protocol.md').write_text('local')
        before=(self.p/'AGENTS.md').read_bytes()
        self.cli('--update','--with-evaluator')
        self.assertEqual(before,(self.p/'AGENTS.md').read_bytes())
        self.assertEqual((e/'protocol.md').read_text(),'local')
        self.assertEqual(ignore.read_text(),'custom\n')
    def test_default_workflow_references(self):
        self.cli()
        d = self.p / 'kit/evaluation'
        self.assertTrue((d / 'protocol.md').is_file())
        self.assertFalse((self.p / '.opencode/skills/skill-eval').exists())
        (self.p / 'quote.txt').write_text('price 125')
        spec = dict(inputs={'cost':dict(value=125, file='quote.txt',line=1,quote='price 125'),
                           'limit':dict(value=125,assumption='Inclusive limit')},steps=[],compare=['cost','<=','limit'])
        import json
        args = [sys.executable,'-B',d/'check_numbers.py','-']
        result = subprocess.run(args,cwd=self.p,text=True,input=json.dumps(spec),capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue(json.loads(result.stdout)['passed'])
        spec['inputs']['cost']['value'] = 120
        self.assertNotEqual(subprocess.run(args,cwd=self.p,text=True,input=json.dumps(spec),capture_output=True).returncode,0)

    def test_quality(self):
        self.cli('--with-evaluator')
        self.assertEqual(len(list((self.p/'kit/workflows').glob('*.md'))),10)
        roles=list((self.p/'.opencode/agents').glob('q-*.md'))
        self.assertEqual(len(roles),6)
        for f in roles:
            s=f.read_text()
            self.assertNotIn('model:',s)
            self.assertIn('**/.env*',s)
            self.assertNotIn('webfetch',s)
        for d in [self.p/'kit/evaluation',self.p/'.opencode/skills/skill-eval']:
            result=subprocess.check_output([sys.executable,'-B',d/'quality_score.py',d/'example-score.json'])
            self.assertIn(b'"automatic_adoption": false',result)
            self.assertTrue((d/'check_numbers.py').is_file())
        wf=self.p/'kit/workflows/reframe.md'
        wf.write_text('custom')
        self.cli('--update')
        self.assertEqual(wf.read_text(),'custom')
        self.assertEqual((self.p/'AGENTS.md').read_text(encoding='utf8').count('## Quality workflows'),1)

    def test_negative(self):
        self.cli('--update',success=False)
        (self.p/'tools').touch()
        self.cli('--dry-run',success=False)
        self.assertFalse((self.p/'AGENTS.md').exists())
    def test_router(self):
        lib=self.p/'.config/opencode/skills/skill-router/library'
        for d in ['workflow-meta/skill-eval','workflow-meta/skill-eval/example/other']:
            f=lib/d
            f.mkdir(parents=True)
            (f/'SKILL.md').write_text('---\nname: '+f.name+'\ndescription: Run a test\n---\n')
        self.cli('--home',str(self.p),'--reindex','--apply',script='skill_router')
        self.assertEqual(json.loads((lib.parent/'build_summary.json').read_text())['n'],1)
        self.assertIn('skill-eval',(lib.parent/'SKILL.md').read_text(encoding='utf8'))
if __name__=='__main__':unittest.main()
