# POST HOC (not preregistered, not in manuscript, not in any frozen study).
# Read-only. Question : do per-artifact conventional metrics (raw accuracy, raw Brier)
# identify which S3 boundaries are unrecoverable (TR=0)? AUROC via Mann-Whitney, no resampling.
import sys, json, glob, pathlib
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
base = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
truth = pd.read_parquet(base/'day3/test_dataset.parquet')[['prompt_id','artifact_id','formal_truth']]
met = pd.read_parquet(base/'day3/metrics_by_artifact.parquet')
def auroc(score, pos):
    score = np.asarray(score, float); pos = np.asarray(pos, bool)
    r = rankdata(score); n1 = pos.sum(); n0 = (~pos).sum()
    return float((r[pos].sum() - n1*(n1+1)/2) / (n1*n0))
res = {'note':'POST HOC; S3 (Day-3 TEST) immediate readout; nontrivial artifacts; TR from metrics_by_artifact.translation_reachable; decision met iff margin>=0'}
for f in sorted(glob.glob(str(base/'day3/raw_scores/*.parquet'))):
    d = pd.read_parquet(f).merge(truth, on=['prompt_id','artifact_id'])
    mid = d.model_id.iloc[0]
    y = d.formal_truth.astype(bool).values
    d['correct'] = ((d.margin.values >= 0) == y)
    d['brier'] = (d.p_met.values - y.astype(float))**2
    a = d.groupby('artifact_id').agg(acc=('correct','mean'), brier=('brier','mean')).reset_index()
    m = met[met.model_id==mid][['artifact_id','nontrivial_boundary','translation_reachable','tce_raw']]
    a = a.merge(m, on='artifact_id'); a = a[a.nontrivial_boundary]
    tr0 = ~a.translation_reachable.astype(bool).values
    r = {'n_nontrivial': int(len(a)), 'TR1_count': int((~tr0).sum()), 'TR0_count': int(tr0.sum()),
         'pooled_accuracy_nontrivial': float(a.acc.mean()),
         'AUROC_low_accuracy_predicts_TR0': auroc(-a.acc, tr0),
         'AUROC_high_brier_predicts_TR0': auroc(a.brier, tr0),
         'AUROC_high_TCE_predicts_TR0': auroc(a.tce_raw, tr0),
         'mean_acc_TR0': float(a.acc[tr0].mean()), 'mean_acc_TR1': float(a.acc[~tr0].mean()),
         'mean_brier_TR0': float(a.brier[tr0].mean()), 'mean_brier_TR1': float(a.brier[~tr0].mean()),
         'share_TR0_with_acc_ge_7of9': float((a.acc[tr0] >= 7/9 - 1e-12).mean())}
    res[mid] = r
out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
