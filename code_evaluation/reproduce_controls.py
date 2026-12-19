"""Recompute synthetic RTS and code-control curve metrics from saved scores."""
from pathlib import Path
import argparse, collections, importlib.util, json, sys
import numpy as np
import pandas as pd
from verify import verify

ROOT=Path(__file__).resolve().parent

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'outputs/controls');a=ap.parse_args();verify()
    if a.out.exists():raise FileExistsError('Choose a fresh output directory.')
    a.out.mkdir(parents=True)
    S=ROOT/'studies/synthetic_rts';m=module('synthetic',S/'original_analysis.py')
    data=pd.read_csv(S/'paired_threshold_scores.csv',float_precision='round_trip')
    expected=pd.read_csv(S/'paired_curve_metrics.csv',float_precision='round_trip').set_index('artifact_id')
    rows=[];checked=0
    for task,g in data.groupby('artifact_id',sort=True):
        g=g.sort_values('strictness_index');truth=g.formal_truth.to_numpy(bool)
        assert list(g.strictness_index)==list(range(9))
        row={'artifact_id':task,'family':g.family.iloc[0],'nontrivial':bool(truth.any() and (~truth).any())}
        for protocol in ['immediate','rts']:
            values=[float.fromhex(v) for v in g[protocol+'_margin_hex']]
            assert values==g[protocol+'_margin'].tolist()
            result=m.curve_metrics(values,truth)
            for key in ['fsr','tr','correct_points','accuracy','tce','direct_all_nine_correct']:
                assert np.isclose(result[key],expected.loc[task,protocol+'_'+key],atol=1e-12,rtol=1e-12)
                row[protocol+'_'+key]=result[key];checked+=1
        rows.append(row)
    curves=pd.DataFrame(rows);curves.to_csv(a.out/'synthetic_curve_metrics.csv',index=False)
    cfg=json.loads((S/'config.json').read_text());boot,_=m.bootstrap(curves[curves.nontrivial],cfg,cfg['bootstrap']['primary_seed'])
    saved=pd.read_csv(S/'fsrr_summary.csv',float_precision='round_trip').set_index('family');cis={}
    for family,arrays in boot.items():
        cis[family]={}
        for kind,values in zip(['immediate','rts','delta_pp'],arrays):
            ci=np.quantile(values,[.025,.975])* (100 if kind!='delta_pp' else 1)
            assert np.allclose(ci,[saved.loc[family,kind+'_ci_low'],saved.loc[family,kind+'_ci_high']],atol=1e-10,rtol=1e-12)
            cis[family][kind]=ci.tolist()
    (a.out/'synthetic_intervals.json').write_text(json.dumps(cis,indent=2)+'\n')
    S=ROOT/'studies/code_controls';m=module('control_protocol',S/'protocol.py')
    raw=[json.loads(line) for line in (S/'data/all_scores.jsonl').read_text().splitlines()]
    for line in (S/'data/old_B_threshold_predictions.jsonl').read_text().splitlines():
        r=json.loads(line)
        raw.append(dict(r,experiment='B',representation='hard_count',margin=(1.0 if r['predicted_met'] else -1.0) if r['status']=='ok' else None))
    old=[json.loads(line) for line in (S/'data/all_curves.jsonl').read_text().splitlines()]
    groups=collections.defaultdict(list)
    for r in raw:groups[(r['experiment'],r['task_id'],r['variant'],r['representation'])].append(r)
    code_checks=0
    for row in old:
        if not row['complete'] or row.get('k_start',0)!=0:continue
        key=tuple(row[k] for k in ['experiment','task_id','variant','representation'])
        rr=sorted(groups[key],key=lambda r:r['k'])
        assert len(rr)==9 and all(r['status']=='ok' for r in rr)
        result=m.diagnostic([r['margin'] for r in rr],row['z'])
        keys=['accuracy','tce','direct_sequence_correct'] if row['experiment']=='B' else ['accuracy','tce','fsrr','trr','oracle_min_errors']
        for k in keys:
            assert result[k]==row[k] or (result[k] is not None and row[k] is not None and np.isclose(result[k],row[k],rtol=1e-12,atol=1e-12)),(key,k)
        code_checks+=1
    S=ROOT/'studies/replication14';m=module('replication_protocol',S/'protocol.py')
    points={}
    for ex in ['I','A']:
        for line in (S/(ex+'_scores.jsonl')).read_text().splitlines():
            r=json.loads(line);points[(ex,r['task_id'],r['variant'],r['representation'],r['k'])]=r['margin'] if r['status']=='ok' else None
    saved=pd.read_csv(S/'paired_task_metrics.csv',float_precision='round_trip');replication_checks=0
    for _,r in saved.iterrows():
        ks=tuple(range(int(r.k_start),9))
        for ex in ['I','A']:
            values=[points[(ex,r.task_id,r.variant,r.representation,k)] for k in ks]
            complete=all(v is not None for v in values);assert complete==r[ex+'_complete']
            if not complete:continue
            result=m.diagnostic(values,int(r.z),ks)
            for k in ['accuracy','fsrr','trr','tce','oracle_min_errors']:
                v=r[ex+'_'+k]
                if result[k] is None:assert pd.isna(v)
                elif isinstance(result[k],bool):assert result[k]==(v is True or str(v)=='True')
                else:assert np.isclose(result[k],float(v),rtol=1e-12,atol=1e-12)
            replication_checks+=1
    report={'status':'PASS','synthetic_artifacts':len(rows),'synthetic_metric_checks':checked,'synthetic_bootstrap_groups':len(boot),'complete_code_control_curves':code_checks,'replication14_complete_curves':replication_checks,'scope':'Curve metrics and synthetic bootstrap; not original trace/token or truth-execution audits. The 14-task extension includes all-threshold and strict-threshold variants.'}
    (a.out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':main()
