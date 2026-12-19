"""Recompute frozen MBPP statistics from anonymized score-level receipts."""
from pathlib import Path
import argparse, json, sys
import numpy as np
from verify import verify

ROOT=Path(__file__).resolve().parent
S=ROOT/'studies/mbpp'
sys.path.insert(0,str(S))
from reporting import aggregate

def load(p):return json.loads(p.read_text(encoding='utf-8'))

def compare(a,b,path='root'):
    if isinstance(a,dict) and isinstance(b,dict):
        if set(a)!=set(b):raise AssertionError(path+': keys differ')
        for k in a:compare(a[k],b[k],path+'.'+k)
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b):raise AssertionError(path+': lengths differ')
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,f'{path}[{i}]')
    elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
        if not np.isclose(a,b,rtol=1e-12,atol=1e-12):raise AssertionError(f'{path}: {a} != {b}')
    elif a!=b:raise AssertionError(f'{path}: {a!r} != {b!r}')

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'outputs/mbpp');args=p.parse_args()
    verify()
    if np.__version__!='2.4.6':raise RuntimeError('Use requirements-mbpp.txt (NumPy 2.4.6).')
    if args.out.exists():raise FileExistsError('Choose a fresh output directory.')
    rows=load(S/'data/score_records.json');records={}
    for r in rows:
        key=(r['judge'],r['task_id'],r['template'],r['kind'],r['k'])
        if key in records:raise ValueError('Duplicate condition')
        records[key]=r
    counts={(r['judge'],r['task_id'],r['template']):r for r in load(S/'data/count_records.json')}
    traces={tuple(r) for r in load(S/'data/trace_observed.json')}
    results=aggregate(records,load(S/'data/truth.json'),counts,traces)
    args.out.mkdir(parents=True)
    for name,rows in results.items():
        compare(rows,load(S/'expected'/(name+'.json')),name)
        (args.out/(name+'.json')).write_text(json.dumps(rows,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    result={'status':'PASS','tables_compared':len(results),'score_conditions':len(records),'independent_tasks':276,'raw_request_audit_repeated':False,'new_inference':False}
    (args.out/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

if __name__=='__main__':main()
