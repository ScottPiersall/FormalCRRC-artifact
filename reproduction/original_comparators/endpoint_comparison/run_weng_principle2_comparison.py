#!/usr/bin/env python3
from pathlib import Path
import sys, json, hashlib, math
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
DAY3=Path(sys.argv[1])  # artifacts/day3
SPEC=ROOT/'frozen_spec'/'WENG_PRINCIPLE2_COMPARISON_SPEC.md'
OUT=Path(sys.argv[2])  # output directory
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT))
from mini_parquet import read_parquet

SPEC_SHA=hashlib.sha256(SPEC.read_bytes()).hexdigest()
BOOT_SEED=int(SPEC_SHA[:8],16)
B=5000

MODELS={
    'qwen2_5_14b_instruct.parquet':('Qwen/Qwen2.5-14B-Instruct','Qwen2.5-14B'),
    'llama3_1_8b_instruct.parquet':('meta-llama/Llama-3.1-8B-Instruct','Llama-3.1-8B'),
    'mistral_7b_instruct_v0_3.parquet':('mistralai/Mistral-7B-Instruct-v0.3','Mistral-7B'),
    'gemma_2_9b_it.parquet':('google/gemma-2-9b-it','Gemma-2-9B'),
}

# Frozen artifact-level metrics already computed by FormalCRRC Analysis 3.
metrics=pd.DataFrame(read_parquet(str(DAY3/'metrics_by_artifact.parquet'),columns=[
    'model_id','artifact_id','family','latent_level','true_first_fail_index','tce_raw','translation_reachable','nontrivial_boundary'
]))
assert len(metrics)==1296
assert metrics[['model_id','artifact_id']].duplicated().sum()==0

raw_all=[]
for fn,(model_id,short) in MODELS.items():
    p=DAY3/'raw_scores'/fn
    d=pd.DataFrame(read_parquet(str(p),columns=['artifact_id','family','latent_level','strictness_index','margin']))
    assert len(d)==2916
    assert d[['artifact_id','strictness_index']].duplicated().sum()==0
    assert d['artifact_id'].nunique()==324
    assert set(d['strictness_index'].unique())==set(range(9))
    d['model_id']=model_id; d['judge']=short
    raw_all.append(d)
raw=pd.concat(raw_all,ignore_index=True)
assert len(raw)==11664

# Wide curve table: one row per judge-artifact, margins s0..s8.
wide=raw.pivot(index=['model_id','judge','artifact_id','family','latent_level'],columns='strictness_index',values='margin').reset_index()
wide.columns=[f'margin_s{c}' if isinstance(c,(int,np.integer)) else c for c in wide.columns]
assert len(wide)==1296
for s in range(9): assert f'margin_s{s}' in wide.columns

art=wide.merge(metrics,on=['model_id','artifact_id','family','latent_level'],how='inner',validate='one_to_one')
assert len(art)==1296
# Canonical decision convention.
art['lenient_met']=art['margin_s0']>=0
art['strict_met']=art['margin_s8']>=0
art['endpoint_flip']=art['lenient_met'] != art['strict_met']
art['expected_flip']=(~art['strict_met']) & art['lenient_met']
art['unexpected_flip']=art['strict_met'] & (~art['lenient_met'])
art['no_flip']=~art['endpoint_flip']
art['transition_required']=art['true_first_fail_index'].between(1,8)
art['no_transition_required']=art['true_first_fail_index'].eq(9)
# Check design truth counts.
for j,g in art.groupby('judge'):
    assert len(g)==324 and g['transition_required'].sum()==288 and g['no_transition_required'].sum()==36
# Stored Analysis-3 nontrivial flag must agree.
assert (art['transition_required'].astype(bool)==art['nontrivial_boundary'].astype(bool)).all()
art['reachable']=art['translation_reachable'].astype(bool)
art['endpoint_positive_unreachable']=art['transition_required'] & art['expected_flip'] & (~art['reachable'])

# Export artifact-level data before summaries.
cols=['model_id','judge','artifact_id','family','latent_level','true_first_fail_index','tce_raw','reachable',
      'margin_s0','margin_s1','margin_s2','margin_s3','margin_s4','margin_s5','margin_s6','margin_s7','margin_s8',
      'lenient_met','strict_met','endpoint_flip','expected_flip','unexpected_flip','transition_required','endpoint_positive_unreachable']
art[cols].sort_values(['judge','artifact_id']).to_csv(OUT/'artifact_level_comparison.csv',index=False)


def safe_div(a,b): return float(a/b) if b else np.nan

def metrics_for(g):
    n=len(g); flips=int(g.endpoint_flip.sum()); exp=int(g.expected_flip.sum()); unexp=int(g.unexpected_flip.sum())
    nt=g[g.transition_required]; no=g[g.no_transition_required]
    ep=int(nt.expected_flip.sum()); miss=int((nt.no_flip).sum()); rev=int(nt.unexpected_flip.sum())
    spur=int(no.endpoint_flip.sum()); unreach=int((~nt.reachable).sum()); both=int((nt.expected_flip & ~nt.reachable).sum())
    ep_not=nt[~nt.expected_flip]
    ep_yes=nt[nt.expected_flip]
    return {
        'n_all':n,'n_nontrivial':len(nt),'n_no_transition':len(no),
        'endpoint_flip_count':flips,'endpoint_flip_rate':safe_div(flips,n),
        'expected_flip_count':exp,'expected_flip_rate_all':safe_div(exp,n),
        'unexpected_flip_count':unexp,'unexpected_flip_rate_all':safe_div(unexp,n),
        'R_dir':safe_div(exp,flips),
        'transition_sensitivity':safe_div(ep,len(nt)),
        'missed_transition_rate':safe_div(miss,len(nt)),
        'reverse_transition_rate':safe_div(rev,len(nt)),
        'spurious_flip_rate':safe_div(spur,len(no)),
        'nontrivial_TRR':float(nt.reachable.mean()),
        'unreachable_count':unreach,
        'endpoint_positive_unreachable_count':both,
        'endpoint_positive_unreachable_rate_nontrivial':safe_div(both,len(nt)),
        'unreachable_given_endpoint_positive':safe_div(both,ep),
        'endpoint_positive_given_unreachable':safe_div(both,unreach),
        'mean_TCE_endpoint_positive':float(ep_yes.tce_raw.mean()) if len(ep_yes) else np.nan,
        'median_TCE_endpoint_positive':float(ep_yes.tce_raw.median()) if len(ep_yes) else np.nan,
        'mean_TCE_other_nontrivial':float(ep_not.tce_raw.mean()) if len(ep_not) else np.nan,
        'median_TCE_other_nontrivial':float(ep_not.tce_raw.median()) if len(ep_not) else np.nan,
        'delta_mean_TCE_ep_positive_minus_other':float(ep_yes.tce_raw.mean()-ep_not.tce_raw.mean()) if len(ep_yes) and len(ep_not) else np.nan,
    }

# Stratified artifact bootstrap (vectorized).
def bootstrap_ci(g, metric_keys):
    # Preserve the frozen family-stratified design while drawing whole artifacts.
    fams=sorted(g.family.unique())
    mix=int(hashlib.sha256((SPEC_SHA+'|'+str(g.iloc[0]['model_id'])).encode()).hexdigest()[:8],16)
    rng=np.random.default_rng(BOOT_SEED ^ mix)
    sampled_parts=[]
    # Store per-family integer row positions into g reset to dense range.
    gr=g.reset_index(drop=True)
    for f in fams:
        ids=np.flatnonzero(gr.family.to_numpy()==f)
        draw=ids[rng.integers(0,len(ids),size=(B,len(ids)))]
        sampled_parts.append(draw)
    idx=np.concatenate(sampled_parts,axis=1)  # B x 324

    transition=gr.transition_required.to_numpy(bool)[idx]
    expected=gr.expected_flip.to_numpy(bool)[idx]
    noflip=gr.no_flip.to_numpy(bool)[idx]
    unexpected=gr.unexpected_flip.to_numpy(bool)[idx]
    endpoint_flip=gr.endpoint_flip.to_numpy(bool)[idx]
    no_transition=gr.no_transition_required.to_numpy(bool)[idx]
    reachable=gr.reachable.to_numpy(bool)[idx]
    tce=gr.tce_raw.to_numpy(float)[idx]

    nall=idx.shape[1]
    nnt=transition.sum(axis=1)
    nno=no_transition.sum(axis=1)
    flips=endpoint_flip.sum(axis=1)
    exp_all=expected.sum(axis=1)
    ep=(transition & expected).sum(axis=1)
    miss=(transition & noflip).sum(axis=1)
    rev=(transition & unexpected).sum(axis=1)
    spur=(no_transition & endpoint_flip).sum(axis=1)
    unreach=(transition & ~reachable).sum(axis=1)
    both=(transition & expected & ~reachable).sum(axis=1)
    reach_nt=(transition & reachable).sum(axis=1)

    # TCE group means.
    ep_mask=transition & expected
    other_mask=transition & ~expected
    ep_n=ep_mask.sum(axis=1); other_n=other_mask.sum(axis=1)
    ep_sum=(tce*ep_mask).sum(axis=1); other_sum=(tce*other_mask).sum(axis=1)
    with np.errstate(divide='ignore',invalid='ignore'):
        vals={
            'endpoint_flip_rate': flips/nall,
            'R_dir': exp_all/flips,
            'transition_sensitivity': ep/nnt,
            'missed_transition_rate': miss/nnt,
            'reverse_transition_rate': rev/nnt,
            'spurious_flip_rate': spur/nno,
            'nontrivial_TRR': reach_nt/nnt,
            'endpoint_positive_unreachable_rate_nontrivial': both/nnt,
            'unreachable_given_endpoint_positive': both/ep,
            'endpoint_positive_given_unreachable': both/unreach,
            'delta_mean_TCE_ep_positive_minus_other': ep_sum/ep_n - other_sum/other_n,
        }
    out={}
    for k in metric_keys:
        a=np.asarray(vals[k],dtype=float)
        a=a[np.isfinite(a)]
        if len(a):
            lo,hi=np.percentile(a,[2.5,97.5]); out[k]=(float(lo),float(hi),int(len(a)))
        else: out[k]=(np.nan,np.nan,0)
    return out

primary=[]
ci_keys=['endpoint_flip_rate','R_dir','transition_sensitivity','missed_transition_rate','reverse_transition_rate','spurious_flip_rate',
         'nontrivial_TRR','endpoint_positive_unreachable_rate_nontrivial','unreachable_given_endpoint_positive',
         'endpoint_positive_given_unreachable','delta_mean_TCE_ep_positive_minus_other']
for judge,g in art.groupby('judge',sort=False):
    m=metrics_for(g); cis=bootstrap_ci(g,ci_keys)
    row={'judge':judge,**m}
    for k,(lo,hi,nv) in cis.items():
        row[k+'_ci_low']=lo; row[k+'_ci_high']=hi; row[k+'_boot_valid']=nv
    primary.append(row)
primary=pd.DataFrame(primary)
order=['Qwen2.5-14B','Llama-3.1-8B','Mistral-7B','Gemma-2-9B']
primary['__order']=primary.judge.map({x:i for i,x in enumerate(order)}); primary=primary.sort_values('__order').drop(columns='__order')
primary.to_csv(OUT/'primary_comparison.csv',index=False)

# 2x2 endpoint-positive x reachability on nontrivial artifacts.
cross=[]
for judge,g in art[art.transition_required].groupby('judge'):
    for ep in [True,False]:
        for reach in [True,False]:
            cross.append({'judge':judge,'expected_endpoint_transition':ep,'translation_reachable':reach,'count':int(((g.expected_flip==ep)&(g.reachable==reach)).sum())})
pd.DataFrame(cross).to_csv(OUT/'endpoint_by_reachability_crosstab.csv',index=False)

# Family detail.
fam_rows=[]
for (judge,fam),g in art.groupby(['judge','family']):
    m=metrics_for(g)
    fam_rows.append({'judge':judge,'family':fam,**m})
pd.DataFrame(fam_rows).sort_values(['judge','family']).to_csv(OUT/'family_comparison.csv',index=False)

# Threshold-distance analysis at pair level, clustered later in bootstrap if CIs desired.
pair_rows=[]
for _,r in art.iterrows():
    for s_strict in range(1,9):
        for s_len in range(s_strict):
            ms=r[f'margin_s{s_strict}']; ml=r[f'margin_s{s_len}']
            sm=ms>=0; lm=ml>=0
            pair_rows.append({'model_id':r.model_id,'judge':r.judge,'artifact_id':r.artifact_id,'family':r.family,
                              's_strict':s_strict,'s_lenient':s_len,'distance':s_strict-s_len,
                              'flip':sm!=lm,'expected_flip':(not sm) and lm,'unexpected_flip':sm and (not lm)})
pairs=pd.DataFrame(pair_rows)
pairs.to_csv(OUT/'threshold_pair_level.csv',index=False)
dist=[]
for (judge,d),g in pairs.groupby(['judge','distance']):
    flips=int(g['flip'].sum()); exp=int(g['expected_flip'].sum()); un=int(g['unexpected_flip'].sum())
    dist.append({'judge':judge,'distance':d,'n_pairs':len(g),'flip_count':flips,'flip_rate':safe_div(flips,len(g)),
                 'expected_flip_count':exp,'unexpected_flip_count':un,'R_dir':safe_div(exp,flips)})
dist=pd.DataFrame(dist).sort_values(['judge','distance'])

# Artifact-clustered bootstrap CIs for distance metrics, vectorized and stratified by family.
# Precompute per-artifact counts for each distance, then resample whole artifacts.
artifact_distance=(pairs.groupby(['judge','artifact_id','family','distance'])
                   .agg(n_pairs=('flip','size'),flip_count=('flip','sum'),expected_flip_count=('expected_flip','sum'))
                   .reset_index())
dist_ci=[]
for judge,jad in artifact_distance.groupby('judge'):
    # Build 324 x 8 matrices aligned to artifact metadata.
    meta=art[art.judge==judge][['artifact_id','family']].drop_duplicates().sort_values('artifact_id').reset_index(drop=True)
    aids=meta.artifact_id.tolist(); amap={a:i for i,a in enumerate(aids)}
    nmat=np.zeros((len(aids),8),dtype=int); fmat=np.zeros_like(nmat); emat=np.zeros_like(nmat)
    for r in jad.itertuples(index=False):
        i=amap[r.artifact_id]; d=int(r.distance)-1
        nmat[i,d]=int(r.n_pairs); fmat[i,d]=int(r.flip_count); emat[i,d]=int(r.expected_flip_count)
    mix=int(hashlib.sha256((SPEC_SHA+'|distance|'+judge).encode()).hexdigest()[:8],16)
    rng=np.random.default_rng(BOOT_SEED ^ mix)
    parts=[]
    famarr=meta.family.to_numpy()
    for f in sorted(meta.family.unique()):
        ids=np.flatnonzero(famarr==f)
        parts.append(ids[rng.integers(0,len(ids),size=(B,len(ids)))])
    idx=np.concatenate(parts,axis=1)
    # Sum artifact contributions in each replicate and distance.
    ns=nmat[idx].sum(axis=1); fs=fmat[idx].sum(axis=1); es=emat[idx].sum(axis=1)
    with np.errstate(divide='ignore',invalid='ignore'):
        fr=fs/ns; rd=es/fs
    for d in range(1,9):
        for k,a in [('flip_rate',fr[:,d-1]),('R_dir',rd[:,d-1])]:
            a=a[np.isfinite(a)]
            lo,hi=(np.percentile(a,[2.5,97.5]) if len(a) else (np.nan,np.nan))
            dist_ci.append({'judge':judge,'distance':d,'metric':k,'ci_low':float(lo),'ci_high':float(hi),'boot_valid':int(len(a))})
dci=pd.DataFrame(dist_ci)
for k in ['flip_rate','R_dir']:
    x=dci[dci.metric==k].drop(columns='metric').rename(columns={'ci_low':k+'_ci_low','ci_high':k+'_ci_high','boot_valid':k+'_boot_valid'})
    dist=dist.merge(x,on=['judge','distance'],how='left')
dist.to_csv(OUT/'threshold_distance_summary.csv',index=False)

# Integrity/reproduction checks against published Analysis-3 values.
expected_trr={'Qwen2.5-14B':0.4791666666666667,'Llama-3.1-8B':0.2708333333333333,'Mistral-7B':1/3,'Gemma-2-9B':0.6041666666666666}
expected_tce={'Qwen2.5-14B':3.373456790123457,'Llama-3.1-8B':4.904320987654321,'Mistral-7B':2.9382716049382718,'Gemma-2-9B':3.361111111111111}
checks=[]
for judge,g in art.groupby('judge'):
    trr=float(g[g.transition_required].reachable.mean()); tce=float(g.tce_raw.mean())
    checks.append({'judge':judge,'n':len(g),'n_nontrivial':int(g.transition_required.sum()),'computed_trr':trr,'expected_trr':expected_trr[judge],
                   'trr_abs_error':abs(trr-expected_trr[judge]),'computed_mean_tce':tce,'expected_mean_tce':expected_tce[judge],
                   'tce_abs_error':abs(tce-expected_tce[judge])})
chk=pd.DataFrame(checks)
chk.to_csv(OUT/'integrity_checks.csv',index=False)
assert (chk.trr_abs_error < 1e-12).all() and (chk.tce_abs_error<1e-12).all()

# Machine summary JSON.
summary={
    'analysis':'FormalCRRC vs Weng Principle-2 frozen-data comparison',
    'spec_sha256':SPEC_SHA,
    'bootstrap_seed_derived_from_spec_sha':BOOT_SEED,
    'bootstrap_replicates':B,
    'new_model_inference':False,
    'primary':primary.replace({np.nan:None}).to_dict(orient='records'),
    'integrity_checks':chk.to_dict(orient='records'),
}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')

# Compact scientific report.
def pct(x): return 'NA' if not np.isfinite(x) else f'{100*x:.1f}%'
def ci_pct(row,k): return f"[{100*row[k+'_ci_low']:.1f}%, {100*row[k+'_ci_high']:.1f}%]"
lines=[]
lines.append('# FormalCRRC vs. Weng Principle-2 comparative analysis')
lines.append('')
lines.append(f'Frozen comparison specification SHA-256: `{SPEC_SHA}`. No new model inference was performed. The analysis instantiates only Weng et al. Principle 2 (strict-to-lenient threshold invariance), not the complete Policy Invariance Score.')
lines.append('')
lines.append('## Primary results')
lines.append('')
lines.append('| Judge | Endpoint flip rate | R_dir | Transition sensitivity (288) | TRR (288) | Expected endpoint transition but TR=0 | TR=0 among endpoint-positive |')
lines.append('|---|---:|---:|---:|---:|---:|---:|')
for _,r in primary.iterrows():
    lines.append(f"| {r.judge} | {pct(r.endpoint_flip_rate)} | {pct(r.R_dir)} | {pct(r.transition_sensitivity)} | {pct(r.nontrivial_TRR)} | {int(r.endpoint_positive_unreachable_count)}/288 ({pct(r.endpoint_positive_unreachable_rate_nontrivial)}) | {pct(r.unreachable_given_endpoint_positive)} |")
lines.append('')
lines.append('## Exact endpoint/reachability cross-tabulations (nontrivial boundaries only)')
lines.append('')
for judge in order:
    g=art[(art.judge==judge)&art.transition_required]
    a=int((g.expected_flip & g.reachable).sum()); b=int((g.expected_flip & ~g.reachable).sum()); c=int((~g.expected_flip & g.reachable).sum()); d=int((~g.expected_flip & ~g.reachable).sum())
    lines.append(f'- **{judge}:** expected endpoint transition + reachable = {a}; expected endpoint transition + unreachable = {b}; no expected endpoint transition + reachable = {c}; no expected endpoint transition + unreachable = {d}.')
lines.append('')
lines.append('## Interpretation')
lines.append('')
lines.append('The comparison is designed to determine whether a coarse strict-versus-lenient directional response and exact boundary reachability capture the same evaluator property. The key quantity is the number of nontrivial artifacts that make the expected endpoint transition while the true boundary remains unreachable in the full nine-level margin ordering. Such cases satisfy the coarse directional endpoint behavior but fail the stricter FormalCRRC boundary-representability criterion.')
lines.append('')
lines.append('Because the two studies use different domains and operationalizations, these values are not a direct performance comparison with the models reported by Weng et al.; they are a same-data instantiation of their Principle-2 measurement structure on FormalCRRC curves.')
lines.append('')
lines.append('## Integrity')
lines.append('')
lines.append('All four Analysis-3 TRR and mean-TCE values were independently reconstructed from the frozen source artifacts and matched the existing published-analysis values to <1e-12. No rows were excluded.')
(OUT/'RESULTS_WENG_PRINCIPLE2_COMPARISON.md').write_text('\n'.join(lines)+'\n')

# File hashes.
files=[p for p in sorted(OUT.iterdir()) if p.is_file()]
with open(OUT/'RESULTS_SHA256SUMS.txt','w') as f:
    for p in files:
        f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n")

print(primary[['judge','endpoint_flip_count','endpoint_flip_rate','expected_flip_count','unexpected_flip_count','R_dir','transition_sensitivity','nontrivial_TRR','endpoint_positive_unreachable_count','endpoint_positive_unreachable_rate_nontrivial','unreachable_given_endpoint_positive','endpoint_positive_given_unreachable']].to_string(index=False))
print('\nSPEC_SHA',SPEC_SHA,'BOOT_SEED',BOOT_SEED)
