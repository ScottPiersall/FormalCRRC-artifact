"""Run and validate the historical CPU analyses with recorded dependencies."""
from pathlib import Path
import argparse,json,subprocess,sys
import numpy as np
import pandas as pd
from verify import verify

ROOT=Path(__file__).resolve().parent

def run(*args):subprocess.run([sys.executable,'-X','utf8',*map(str,args)],check=True,cwd=ROOT)

def compare_csv(actual,expected):
    a=pd.read_csv(actual,float_precision='round_trip');b=pd.read_csv(expected,float_precision='round_trip')
    pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=False,rtol=1e-11,atol=1e-12)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'outputs/analysis');a=p.parse_args();out=a.out.resolve()
    verify()
    if np.__version__!='2.2.6' or pd.__version__!='2.2.3':raise RuntimeError('Use requirements-analysis.txt in Python 3.12.')
    if out.exists():raise FileExistsError('Choose a fresh output directory.')
    out.mkdir(parents=True)
    run(ROOT/'studies/legacy/analysis/analyze.py','--out',out/'legacy')
    for name in ['condition_summary.csv','code_subsets.csv','paired_contrasts.csv']:
        compare_csv(out/'legacy'/name,ROOT/'studies/legacy/expected'/name)
    actual=json.loads((out/'legacy/validation.json').read_text());expected=json.loads((ROOT/'studies/legacy/expected/validation.json').read_text())
    assert actual==expected,(actual,expected)
    run(ROOT/'reproduce_controls.py','--out',out/'controls')
    run(ROOT/'studies/calibration/analyze.py','--output',out/'calibration')
    for p in sorted((ROOT/'studies/calibration/expected').glob('*.csv')):compare_csv(out/'calibration'/p.name,p)
    report={'status':'PASS','legacy_rows':actual['total_export_rows'],'legacy_complete_curves':actual['complete_curves_checked'],'calibration_tables_compared':6,'new_inference':False}
    (out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':main()
