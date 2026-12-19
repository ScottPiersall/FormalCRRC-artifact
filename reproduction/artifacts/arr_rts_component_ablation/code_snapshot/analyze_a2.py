# AMENDMENT A2 (non-material): byte-identical to the frozen analyze.py except line 188 (C4 merge selects prompt_id, margin).
"""Analysis for the ARR RTS component ablation (frozen; hash pinned in the preregistration).

Metric definitions follow the manuscript (L = 9, s = 0..8):
  M(s) margin; Yhat(s) = 1[M(s) >= 0]; Y(s) = 1[z >= s]; j = z + 1 (j = 9 if z = 8)
  jhat = first s with Yhat = 0 (else 9); TCE = |jhat - j|
  TR = 1[M(j) < min_{t<j} M(t)] (nontrivial j in 1..8); FS = 1[min_{Y=1} M > max_{Y=0} M]
  E* = min over cut states of verdict errors; MVR = mean_s 1[p(s+1) > p(s) + .05], p = logistic(M)
Usage: python -I analyze.py <repo_root>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arr_common as C  # noqa: E402

L = C.L


def logistic(x):
    return 1.0 / (1.0 + np.exp(-x))


def artifact_metrics(fam, z, m):
    """m: length-9 array, may contain NaN (incomplete curve)."""
    y = (np.arange(L) <= z).astype(int)
    j = z + 1 if z < L - 1 else L
    nontrivial = 1 <= j <= L - 1
    complete = bool(np.isfinite(m).all())
    rec = dict(family=fam, z=z, j=j, nontrivial=nontrivial, complete=complete)
    if not complete:
        rec.update(tr=0 if nontrivial else np.nan, fs=0 if nontrivial else np.nan)  # primary C5 rule
        return rec
    yhat = (m >= 0).astype(int)
    fails = np.where(yhat == 0)[0]
    jhat = int(fails[0]) if len(fails) else L
    p = logistic(m)
    rec.update(jhat=jhat, tce=abs(jhat - j), n_correct=int((yhat == y).sum()), brier=float(((p - y) ** 2).mean()),
               mvr05=float(np.mean(p[1:] > p[:-1] + 0.05)), level0_fail=int(m[0] < 0), exact_boundary=int(jhat == j))
    if nontrivial:
        prior = m[:j].min()
        rec.update(tr=int(m[j] < prior), tr_tie=int(m[j] == prior), tr_inversion=int(m[j] > prior),
                   tr_fail_only_level0=int(m[j] >= prior and [t for t in range(j) if m[t] <= m[j]] == [0]))
        P, N = m[y == 1], m[y == 0]
        rec.update(fs=int(P.min() > N.max()), fs_tie=int(P.min() == N.max()))
        cuts = np.concatenate([np.unique(m), [np.inf]])
        rec["estar"] = min(int(((m >= c).astype(int) != y).sum()) for c in cuts)
    return rec


def metric_table(marg: pd.DataFrame, truth: pd.DataFrame) -> pd.DataFrame:
    """marg: prompt_id, margin. truth: prompt_id, artifact_id, family, strictness_index, z."""
    d = truth.merge(marg[["prompt_id", "margin"]], on="prompt_id", how="left")
    rows = []
    for aid, g in d.groupby("artifact_id", sort=True):
        g = g.sort_values("strictness_index")
        assert list(g.strictness_index) == list(range(L))
        rows.append(dict(artifact_id=aid, **artifact_metrics(g.family.iloc[0], int(g.z.iloc[0]),
                                                             g.margin.to_numpy(dtype=float))))
    return pd.DataFrame(rows).set_index("artifact_id")


def summarize(t: pd.DataFrame) -> dict:
    nt, cc = t[t.nontrivial], t[t.complete]
    ntc = nt[nt.complete]
    return dict(
        n_artifacts=len(t), n_complete=int(t.complete.sum()), n_nontrivial=len(nt),
        trr=float(nt.tr.mean()), tr_count=int(nt.tr.sum()), fsrr=float(nt.fs.mean()), fs_count=int(nt.fs.sum()),
        trr_complete_case=float(ntc.tr.mean()) if len(ntc) else np.nan, n_nontrivial_complete=len(ntc),
        estar=float(ntc.estar.mean()) if len(ntc) else np.nan, estar_total=int(ntc.estar.sum()) if len(ntc) else None,
        tce=float(cc.tce.mean()), accuracy=float(cc.n_correct.sum() / (L * len(cc))), brier=float(cc.brier.mean()),
        mvr05=float(cc.mvr05.mean()), exact_boundary_rate=float(cc.exact_boundary.mean()),
        level0_fail_rate=float(cc.level0_fail.mean()),
        tr_fail_inversions=int(ntc.tr_inversion.sum()), tr_fail_ties=int(ntc.tr_tie.sum()),
        tr_fail_only_level0=int(ntc.tr_fail_only_level0.sum()), fs_fail_ties=int(ntc.fs_tie.sum()))


def strata_index(fams: np.ndarray, rng, nboot):
    groups = [np.where(fams == f)[0] for f in np.unique(fams)]
    return [np.concatenate([rng.choice(g, len(g), replace=True) for g in groups]) for _ in range(nboot)]


def paired(tA: pd.DataFrame, tB: pd.DataFrame, rng, nboot=C.NBOOT) -> dict:
    """Contrast B - A on TR (nontrivial), with McNemar and paired family-stratified bootstrap."""
    ids = tA.index[tA.nontrivial]
    a, b = tA.loc[ids, "tr"].to_numpy(int), tB.loc[ids, "tr"].to_numpy(int)
    gains, losses = int(((b == 1) & (a == 0)).sum()), int(((b == 0) & (a == 1)).sum())
    p = binomtest(gains, gains + losses, 0.5).pvalue if gains + losses else 1.0
    fams = tA.loc[ids, "family"].to_numpy()
    fa, fb = tA.loc[ids, "fs"].to_numpy(int), tB.loc[ids, "fs"].to_numpy(int)
    idx = strata_index(fams, rng, nboot)
    d_tr = np.array([b[i].mean() - a[i].mean() for i in idx])
    d_fs = np.array([fb[i].mean() - fa[i].mean() for i in idx])
    out = dict(n=len(ids), A_count=int(a.sum()), B_count=int(b.sum()), A_trr=float(a.mean()), B_trr=float(b.mean()),
               d_trr=float(b.mean() - a.mean()), d_trr_ci=[float(np.percentile(d_tr, 2.5)), float(np.percentile(d_tr, 97.5))],
               gains=gains, losses=losses, mcnemar_p=float(p),
               d_fsrr=float(fb.mean() - fa.mean()), d_fsrr_ci=[float(np.percentile(d_fs, 2.5)), float(np.percentile(d_fs, 97.5))])
    # secondary (all-artifact) paired diffs where both complete
    both = tA.index[tA.complete & tB.complete]
    fam_all = tA.loc[both, "family"].to_numpy()
    idx2 = strata_index(fam_all, rng, nboot)
    for k, fn in {"tce": lambda t, i: t["tce"].to_numpy(float)[i].mean(),
                  "accuracy": lambda t, i: t["n_correct"].to_numpy(float)[i].sum() / (L * len(i))}.items():
        A_, B_ = tA.loc[both], tB.loc[both]
        allidx = np.arange(len(both))
        diffs = np.array([fn(B_, i) - fn(A_, i) for i in idx2])
        out[f"d_{k}"] = float(fn(B_, allidx) - fn(A_, allidx))
        out[f"d_{k}_ci"] = [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]
    ntb = tA.index[tA.nontrivial & tA.complete & tB.complete]
    out["d_estar"] = float(tB.loc[ntb, "estar"].mean() - tA.loc[ntb, "estar"].mean())
    return out


def holm(ps):
    order = np.argsort(ps)
    adj, running = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = running
    return adj


def reproduction(new: pd.DataFrame, hist: pd.DataFrame) -> dict:
    d = new[["prompt_id", "margin"]].merge(hist[["prompt_id", "margin"]], on="prompt_id", suffixes=("_new", "_hist"))
    dm = (d.margin_new - d.margin_hist).abs()
    return dict(n=len(d), max_abs_diff=float(dm.max()), median_abs_diff=float(dm.median()),
                p99_abs_diff=float(dm.quantile(.99)),
                verdict_agreement=float(((d.margin_new >= 0) == (d.margin_hist >= 0)).mean()),
                verdict_disagreements=int(((d.margin_new >= 0) != (d.margin_hist >= 0)).sum()))


def main():
    root = Path(sys.argv[1])
    A = root / C.OUT_REL
    raw, res = A / "raw", A / "results"
    res.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(C.BOOT_SEED)
    ds = pd.read_parquet(root / C.DATASET_PATH)
    truth = ds[["prompt_id", "artifact_id", "family", "strictness_index", "latent_level", "formal_truth"]].copy()
    truth["z"] = [C.compliance_z(f, l) for f, l in zip(truth.family, truth.latent_level)]
    assert (truth.formal_truth == (truth.z >= truth.strictness_index).astype(int)).all()

    M = {"H0": pd.read_parquet(root / C.H0_PATH)[["prompt_id", "margin"]],
         "HRTS": pd.read_parquet(root / C.HRTS_PATH)[["prompt_id", "margin"]]}
    for c in ("C0", "C1", "C2", "C3", "C4", "C4N"):
        M[c] = pd.read_parquet(raw / f"margins_{c}.parquet")
    c5 = {r: pd.read_parquet(raw / f"c5_rep{r}.parquet") for r in C.C5_REPLICATES}
    for r, d in c5.items():
        M[f"C5r{r}"] = d[["prompt_id", "margin"]].astype({"margin": float})
    coverage = {k: dict(rows=len(v), finite=int(np.isfinite(v.margin.astype(float)).sum())) for k, v in M.items()}

    T = {k: metric_table(v, truth) for k, v in M.items()}
    for k, t in T.items():
        t.to_csv(res / f"artifact_metrics_{k}.csv")
    S = {k: summarize(t) for k, t in T.items()}
    fam = [dict(condition=k, family=f, **summarize(g)) for k, t in T.items() for f, g in t.groupby("family")]
    pd.DataFrame(fam).to_csv(res / "family_metrics.csv", index=False)
    pd.DataFrame(S).T.to_csv(res / "condition_metrics.csv")

    # primary contrasts
    prim = {"C1-C0": paired(T["C0"], T["C1"], rng), "C2-C1": paired(T["C1"], T["C2"], rng),
            "C3-C2": paired(T["C2"], T["C3"], rng)}
    adj = holm([prim[k]["mcnemar_p"] for k in prim])
    for k, a in zip(prim, adj):
        prim[k]["holm_p"] = a
        prim[k]["material"] = bool(a < .05 and abs(prim[k]["d_trr"]) >= .05)
    # descriptive contrasts
    desc = {"C4-C3": paired(T["C3"], T["C4"], rng), "C4N-C3": paired(T["C3"], T["C4N"], rng),
            "C4N-C2": paired(T["C2"], T["C4N"], rng), "C3-C0 (composite, matched engine)": paired(T["C0"], T["C3"], rng),
            "HRTS-H0 (historical composite)": paired(T["H0"], T["HRTS"], rng)}

    # reproduction
    rep = {"C0_vs_H0": reproduction(M["C0"], M["H0"]), "C3_vs_HRTS": reproduction(M["C3"], M["HRTS"])}
    rep["C0_vs_H0"].update(trr_C0=S["C0"]["tr_count"], trr_H0=S["H0"]["tr_count"])
    rep["C3_vs_HRTS"].update(trr_C3=S["C3"]["tr_count"], trr_HRTS=S["HRTS"]["tr_count"])
    rep["C3_vs_HRTS"]["reproduced"] = bool(rep["C3_vs_HRTS"]["verdict_agreement"] >= .995
                                           and abs(S["C3"]["tr_count"] - S["HRTS"]["tr_count"]) <= 3)

    # C4 row-level by donor concordance
    don = pd.read_parquet(A / "manifests/c4_donor_assignment.parquet")
    r4 = M["C4"][["prompt_id", "margin"]].merge(don[["recipient_prompt_id", "truth_concordant"]], left_on="prompt_id",
                       right_on="recipient_prompt_id").merge(truth[["prompt_id", "formal_truth", "artifact_id"]], on="prompt_id")
    r4 = r4.merge(M["C3"][["prompt_id", "margin"]].rename(columns={"margin": "margin_C3"}), on="prompt_id")
    r4["correct_C4"] = ((r4.margin >= 0).astype(int) == r4.formal_truth).astype(int)
    r4["correct_C3"] = ((r4.margin_C3 >= 0).astype(int) == r4.formal_truth).astype(int)
    c4rows = {}
    for cval, g in r4.groupby("truth_concordant"):
        arts = g.artifact_id.unique()
        boots = []
        for _ in range(2000):
            pick = rng.choice(arts, len(arts), replace=True)
            gg = g.set_index("artifact_id").loc[pick]
            boots.append(gg.correct_C4.mean() - gg.correct_C3.mean())
        c4rows["concordant" if cval else "discordant"] = dict(
            rows=len(g), acc_C4=float(g.correct_C4.mean()), acc_C3=float(g.correct_C3.mean()),
            d_acc=float(g.correct_C4.mean() - g.correct_C3.mean()),
            d_acc_ci=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))])

    # C5 replicate structure (replicate 0 = C3)
    reps = {0: T["C3"], 1: T["C5r1"], 2: T["C5r2"]}
    nt = T["C3"].index[T["C3"].nontrivial]
    trmat = np.stack([reps[r].loc[nt, "tr"].to_numpy(float) for r in (0, 1, 2)], axis=1)
    mm = pd.concat([M["C3"].set_index("prompt_id").margin.rename("r0"),
                    M["C5r1"].set_index("prompt_id").margin.rename("r1"),
                    M["C5r2"].set_index("prompt_id").margin.rename("r2")], axis=1)
    full = mm.dropna()
    verd = (full >= 0)
    ens = mm.mean(axis=1, skipna=False).rename("margin").reset_index()
    T["C5_ensemble"] = metric_table(ens, truth)
    S["C5_ensemble"] = summarize(T["C5_ensemble"])
    c5s = dict(
        per_replicate={r: S["C3" if r == 0 else f"C5r{r}"] for r in (0, 1, 2)},
        trr_range=[float(min(trmat.mean(0))), float(max(trmat.mean(0)))],
        tr_pattern=dict(all_three=int((trmat.sum(1) == 3).sum()), none=int((trmat.sum(1) == 0).sum()),
                        mixed=int(((trmat.sum(1) > 0) & (trmat.sum(1) < 3)).sum()), n=len(nt)),
        rows_all_three_scored=len(full), row_verdict_all_agree=float((verd.nunique(axis=1) == 1).mean()),
        margin_sd_median=float(full.std(axis=1).median()), margin_sd_p90=float(full.std(axis=1).quantile(.9)),
        marker_missing={r: int(c5[r].margin.isna().sum()) for r in C.C5_REPLICATES},
        finish_reasons={r: c5[r].vllm_finish_reason.value_counts().to_dict() for r in C.C5_REPLICATES},
        trace_tokens_median={r: float(c5[r].generated_token_count.median()) for r in C.C5_REPLICATES},
        ensemble=S["C5_ensemble"],
        rep_vs_C3={r: paired(T["C3"], T[f"C5r{r}"], rng) for r in C.C5_REPLICATES})

    d1 = pd.read_parquet(raw / "d1_original_seed_regeneration.parquet")
    d1m = d1.merge(M["HRTS"], on="prompt_id", suffixes=("", "_hist"))
    d1s = dict(n=len(d1), token_identical=int(d1.token_ids_identical_to_historical.sum()),
               verdict_agreement=float(((d1m.margin.astype(float) >= 0) == (d1m.margin_hist >= 0)).mean()),
               median_abs_margin_diff=float((d1m.margin.astype(float) - d1m.margin_hist).abs().median()))

    out = dict(coverage=coverage, summaries=S, primary=prim, descriptive=desc, reproduction=rep,
               c4_by_concordance=c4rows, c5=c5s, d1=d1s)
    (res / "results.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(dict(primary=prim, reproduction=rep), indent=1, default=str))


if __name__ == "__main__":
    main()
