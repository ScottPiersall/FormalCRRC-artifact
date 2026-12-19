"""POST HOC independent recomputation of the Qwen2.5 7B/14B/32B/72B S3 capacity ladder.

Post hoc audit (2026-11-26). Read-only with respect to every
existing artifact. Metric definitions are implemented directly from the submitted
manuscript (Sec. 3.2-3.3, Eqs. 1-4, Theorem 1, Proposition 1); the repository's own
`formalcrrc.metrics` code is deliberately NOT imported, so agreement is an
independent check rather than a re-run of the same code.

Definitions (L = 9 levels, s = 0..8):
  margin M(s) = S_met - S_notmet;  verdict Yhat(s) = 1[M(s) >= 0]
  truth   Y(s) = 1[z >= s];  true boundary j = z + 1 (j = L if z = 8)
  jhat = min{s : Yhat(s) = 0} U {L};  TCE = |jhat - j|      (mean over all artifacts)
  TR   = 1[M(j) < min_{t<j} M(t)]                           (nontrivial j in 1..8)
  FS   = 1[min_{s in P} M(s) > max_{s in N} M(s)]           (nontrivial)
  E*   = min_c sum_s 1[1[M(s) >= c] != Y(s)]                (nontrivial; all cut states)
  MVR  = mean_s 1[p(s+1) > p(s) + delta], p = logistic(M)   (all artifacts)
  Brier = mean (p - Y)^2                                    (all conditions)

Usage: python -I recompute_scale.py <repo_root> <out_dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

L = 9
SEED = 20261126
NBOOT = 5000

SOURCES = {
    "7b": "artifacts/qwen_scale_ablation/results_7b.parquet",
    "14b": "artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet",
    "32b": "artifacts/qwen_scale_ablation/results_32b.parquet",
    "72b": "artifacts/qwen72_scale_extension/results_72b.parquet",
}


def logistic(x):
    return 1.0 / (1.0 + np.exp(-x))


def load(root: Path, tag: str) -> pd.DataFrame:
    d = pd.read_parquet(root / SOURCES[tag])
    if "partition" in d.columns:
        d = d[d["partition"] == "D3T"]
    d = d.sort_values(["artifact_id", "strictness_index"])
    return d


def curves(d: pd.DataFrame):
    """Return dict artifact -> (family, z, margins[9])."""
    out = {}
    for aid, g in d.groupby("artifact_id", sort=True):
        g = g.sort_values("strictness_index")
        assert list(g["strictness_index"]) == list(range(L)), aid
        # `latent_level` stores the raw construction quantity (m, v or e). Compliance
        # z follows manuscript Sec. 3.1: z = m (coverage), z = L-1-v (max violations),
        # z = L-1-e (numeric tolerance).
        raw = int(g["latent_level"].iloc[0])
        fam = g["family"].iloc[0]
        z = raw if fam == "coverage" else (L - 1) - raw
        out[aid] = (fam, z, g["margin"].to_numpy(dtype=float))
    return out


def artifact_metrics(fam, z, m):
    y = (np.arange(L) <= z).astype(int)
    yhat = (m >= 0).astype(int)
    j = z + 1 if z < L - 1 else L
    fails = np.where(yhat == 0)[0]
    jhat = int(fails[0]) if len(fails) else L
    p = logistic(m)
    nontrivial = 1 <= j <= L - 1
    rec = dict(family=fam, z=z, j=j, jhat=jhat, tce=abs(jhat - j),
               n_correct=int((yhat == y).sum()),
               brier=float(((p - y) ** 2).mean()),
               mvr05=float(np.mean(p[1:] > p[:-1] + 0.05)),
               mvr0=float(np.mean(p[1:] > p[:-1])),
               level0_fail=int(m[0] < 0),
               nontrivial=nontrivial)
    if nontrivial:
        prior_min = m[:j].min()
        rec["tr"] = int(m[j] < prior_min)
        # failure decomposition: tie vs strict inversion at the earlier minimum
        rec["tr_tie"] = int(m[j] == prior_min)
        rec["tr_inversion"] = int(m[j] > prior_min)
        # level-zero sensitivity: does TR fail ONLY because of s=0?
        if j >= 2:
            rec["tr_excl_level0"] = int(m[j] < m[1:j].min())
        else:
            rec["tr_excl_level0"] = np.nan  # no earlier level once s=0 is dropped
        # manuscript Table 19 convention: TR = 0 boundaries whose ONLY offending
        # earlier level is s = 0 (includes j = 1, where s = 0 is the only earlier level)
        offending = [t for t in range(j) if m[t] <= m[j]]
        rec["tr_fail_only_level0"] = int(rec["tr"] == 0 and offending == [0])
        P, N = m[y == 1], m[y == 0]
        rec["fs"] = int(P.min() > N.max())
        rec["fs_tie"] = int(P.min() == N.max())
        # oracle min errors over all cut states: cuts at each distinct margin plus +inf
        cuts = np.concatenate([np.unique(m), [np.inf]])
        errs = [int(((m >= c).astype(int) != y).sum()) for c in cuts]
        rec["estar"] = min(errs)
        # boundary gap: M(j) - min_{t<j} M(t) (negative = reachable)
        rec["boundary_gap"] = float(m[j] - prior_min)
    return rec


def table(curv):
    rows = [dict(artifact_id=a, **artifact_metrics(*v)) for a, v in curv.items()]
    return pd.DataFrame(rows).set_index("artifact_id")


def summarize(t: pd.DataFrame) -> dict:
    nt = t[t["nontrivial"]]
    return dict(
        n_artifacts=len(t), n_nontrivial=len(nt),
        accuracy=t["n_correct"].sum() / (L * len(t)), correct=int(t["n_correct"].sum()),
        brier=t["brier"].mean(), tce=t["tce"].mean(), tce_total=int(t["tce"].sum()),
        mvr05=t["mvr05"].mean(), mvr0=t["mvr0"].mean(),
        trr=nt["tr"].mean(), tr_reachable=int(nt["tr"].sum()),
        fsrr=nt["fs"].mean(), fs_recoverable=int(nt["fs"].sum()),
        estar=nt["estar"].mean(), estar_total=int(nt["estar"].sum()),
        tr_fail_ties=int(nt["tr_tie"].sum()), tr_fail_inversions=int(nt["tr_inversion"].sum()),
        fs_fail_ties=int(nt["fs_tie"].sum()),
        level0_fail_rate=t["level0_fail"].mean(), level0_fails=int(t["level0_fail"].sum()),
        trr_excl_level0_j_ge2=nt["tr_excl_level0"].dropna().mean(),
        tr_fail_only_due_to_level0=int(nt["tr_fail_only_level0"].sum()),
        first_fail_at_level0_rate=(t["jhat"] == 0).mean(),
        exact_boundary_rate=(t["tce"] == 0).mean(),
    )


def strat_boot_idx(fams: pd.Series, rng):
    idx = []
    for f, ix in fams.groupby(fams).groups.items():
        ix = np.asarray(list(ix))
        idx.append(rng.choice(ix, size=len(ix), replace=True))
    return np.concatenate(idx)


def boot_ci(t: pd.DataFrame, stat_fns: dict, rng) -> dict:
    """Artifact-clustered bootstrap stratified by family. t indexed by artifact."""
    ids = pd.Series(t["family"].values, index=np.arange(len(t)))
    vals = {k: [] for k in stat_fns}
    tv = t.reset_index(drop=True)
    for _ in range(NBOOT):
        b = tv.iloc[strat_boot_idx(ids, rng)]
        for k, fn in stat_fns.items():
            vals[k].append(fn(b))
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in vals.items()}


def main():
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    tabs, summ, meta = {}, {}, {}
    for tag in SOURCES:
        d = load(root, tag)
        meta[tag] = dict(source=SOURCES[tag], model_id=sorted(d["model_id"].unique().tolist()),
                         revision=sorted(d["revision"].unique().tolist()) if "revision" in d else None,
                         scoring_method=sorted(d["scoring_method"].unique().tolist()) if "scoring_method" in d else None,
                         n_rows=len(d))
        tabs[tag] = table(curves(d))
        summ[tag] = summarize(tabs[tag])
        tabs[tag].to_csv(out / f"artifact_metrics_{tag}.csv")

    # same artifact set across rungs
    ref = set(tabs["72b"].index)
    assert all(set(t.index) == ref for t in tabs.values())

    # family breakdown
    fam_rows = []
    for tag, t in tabs.items():
        for fam, g in t.groupby("family"):
            s = summarize(g)
            fam_rows.append(dict(model=tag, family=fam, **s))
    pd.DataFrame(fam_rows).to_csv(out / "family_metrics.csv", index=False)

    # TR by true boundary location j (nontrivial)
    loc_rows = []
    for tag, t in tabs.items():
        nt = t[t["nontrivial"]]
        for (fam, j), g in nt.groupby(["family", "j"]):
            loc_rows.append(dict(model=tag, family=fam, j=j, n=len(g), tr=g["tr"].mean(),
                                 fs=g["fs"].mean(), level0_fail=g["level0_fail"].mean(),
                                 median_gap=g["boundary_gap"].median()))
    pd.DataFrame(loc_rows).to_csv(out / "tr_by_family_and_boundary.csv", index=False)

    # CIs per rung
    fns = {
        "accuracy": lambda b: b["n_correct"].sum() / (L * len(b)),
        "tce": lambda b: b["tce"].mean(),
        "trr": lambda b: b.loc[b["nontrivial"], "tr"].mean(),
        "fsrr": lambda b: b.loc[b["nontrivial"], "fs"].mean(),
        "estar": lambda b: b.loc[b["nontrivial"], "estar"].mean(),
        "brier": lambda b: b["brier"].mean(),
        "level0_fail_rate": lambda b: b["level0_fail"].mean(),
        "trr_levels1to8_j_ge2": lambda b: b["tr_excl_level0"].dropna().mean(),
    }
    cis = {tag: boot_ci(t, fns, rng) for tag, t in tabs.items()}

    # paired adjacent comparisons
    pairs = [("7b", "14b"), ("14b", "32b"), ("32b", "72b"), ("7b", "72b"), ("14b", "72b")]
    paired = {}
    ids = sorted(ref)
    for a, b in pairs:
        A, B = tabs[a].loc[ids], tabs[b].loc[ids]
        J = A[["family", "nontrivial"]].copy()
        for k in ["n_correct", "tce", "tr", "fs", "estar", "brier", "level0_fail", "tr_excl_level0"]:
            J[f"{k}_a"], J[f"{k}_b"] = A[k].values, B[k].values
        diff_fns = {
            "accuracy": lambda x: (x["n_correct_b"].sum() - x["n_correct_a"].sum()) / (L * len(x)),
            "tce": lambda x: x["tce_b"].mean() - x["tce_a"].mean(),
            "trr": lambda x: x.loc[x["nontrivial"], "tr_b"].mean() - x.loc[x["nontrivial"], "tr_a"].mean(),
            "fsrr": lambda x: x.loc[x["nontrivial"], "fs_b"].mean() - x.loc[x["nontrivial"], "fs_a"].mean(),
            "estar": lambda x: x.loc[x["nontrivial"], "estar_b"].mean() - x.loc[x["nontrivial"], "estar_a"].mean(),
            "trr_levels1to8_j_ge2": lambda x: x["tr_excl_level0_b"].dropna().mean() - x["tr_excl_level0_a"].dropna().mean(),
        }
        point = {k: float(fn(J)) for k, fn in diff_fns.items()}
        ci = boot_ci(J, diff_fns, rng)
        nt = J[J["nontrivial"]]
        mc = {}
        for k in ["tr", "fs"]:
            gains = int(((nt[f"{k}_a"] == 0) & (nt[f"{k}_b"] == 1)).sum())
            losses = int(((nt[f"{k}_a"] == 1) & (nt[f"{k}_b"] == 0)).sum())
            p = binomtest(gains, gains + losses, 0.5).pvalue if gains + losses else 1.0
            mc[k] = dict(gains=gains, losses=losses,
                         both=int(((nt[f"{k}_a"] == 1) & (nt[f"{k}_b"] == 1)).sum()),
                         neither=int(((nt[f"{k}_a"] == 0) & (nt[f"{k}_b"] == 0)).sum()),
                         exact_mcnemar_p_unadjusted=float(p))
        # family-level TR transitions
        fam_tr = {}
        for fam, g in nt.groupby("family"):
            fam_tr[fam] = dict(gains=int(((g["tr_a"] == 0) & (g["tr_b"] == 1)).sum()),
                               losses=int(((g["tr_a"] == 1) & (g["tr_b"] == 0)).sum()), n=len(g))
        paired[f"{b}_minus_{a}"] = dict(point=point, ci95=ci, mcnemar=mc, family_tr_transitions=fam_tr)

    res = dict(note="POST HOC independent recomputation; see module docstring",
               seed=SEED, n_boot=NBOOT, meta=meta, summary=summ, ci95=cis, paired=paired)
    (out / "recomputed_scale_summary.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps({k: {m: round(v, 4) if isinstance(v, float) else v for m, v in s.items()}
                      for k, s in summ.items()}, indent=1))


if __name__ == "__main__":
    main()
