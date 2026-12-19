"""2C-1 analysis (CPU, local). Frozen before main inference; hash recorded in the 2C-1 protocol.

PRIMARY computation uses the ORIGINAL FormalCRRC pipeline that produced the published S3 ladder and 72B numbers
(formalcrrc.qwen72_extension.artifact_table -> qwen_scale.artifact_table; metric_value / exact_counts;
family-stratified artifact bootstrap plan from formalcrrc.rts_ablation_bootstrap, 5,000 replicates, seed 42,
built on the panel in artifact_id order exactly as the historical studies did).

INDEPENDENT RECOMPUTE uses the separately written Phase 2B metric code
(scripts/arr_rts_component_ablation/analyze_a2.artifact_metrics) from the saved rows; every shared count must match.

Comparators (frozen historical raw scores on the identical panel) are DESCRIPTIVE. No causal claim about release
date, scale or architecture; no equivalence claim from a non-significant difference.

Usage: python -I c1_analyze.py <repo_root>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "src"))
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
sys.path.insert(0, str(root / "scripts/arr_rts_component_ablation"))
import c1_common as C  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen_scale as qs  # noqa: E402
from formalcrrc import qwen_scale_config as qc  # noqa: E402
from formalcrrc import rts_ablation_bootstrap as rb  # noqa: E402
from formalcrrc.config import BOOTSTRAP_REPLICATES, BOOTSTRAP_SEED, FAMILIES  # noqa: E402
import analyze_a2 as P2B  # noqa: E402

T = root / C.OUT_REL
RAW = T / "raw/c1_raw_scores.parquet"
RES = T / "results"
RES.mkdir(parents=True, exist_ok=True)
assert BOOTSTRAP_REPLICATES == 5000

ds = pd.read_parquet(root / C.DATASET_PATH)
truth = ds[["prompt_id", "artifact_id", "family", "latent_level", "strictness_index", "formal_truth",
            "true_first_fail_index"]]


def scores_for(path):
    d = pd.read_parquet(path)[["prompt_id", "margin", "p_met"]]
    m = truth.merge(d, on="prompt_id", how="left", validate="one_to_one")
    if len(m) != C.N_ROWS or m.margin.isna().any() or not np.isfinite(m.margin).all():
        raise SystemExit(f"{path}: not 2,916 finite margins")
    return m


tables, cover = {}, {}
paths = {C.TAG: RAW, **{k: root / v for k, v in C.COMPARATORS.items()}}
for tag, p in paths.items():
    sc = scores_for(p)
    cover[tag] = dict(rows=len(sc), finite=int(np.isfinite(sc.margin).sum()), sha256=C.sha256_file(p))
    tables[tag] = qx.artifact_table(sc, tag, model_id=C.MODEL_ID if tag == C.TAG else tag)
    tables[tag].to_csv(RES / f"artifact_metrics_{tag}.csv", index=False)

aligned = qs.align_tables(tables)
ref = aligned[C.TAG]
plan = rb.build_plan(ref["artifact_id"].tolist(), ref["family"].tolist(), replicates=BOOTSTRAP_REPLICATES,
                     seed=BOOTSTRAP_SEED)
METRICS = list(qc.PRIMARY_METRICS + qc.SECONDARY_METRICS)


def pop(metric):
    return ref["nontrivial"].to_numpy(bool) if qc.METRIC_POPULATION[metric] == "nontrivial" else np.ones(len(ref), bool)


def interval(tag, metric, extra=None):
    mask = pop(metric) if extra is None else pop(metric) & extra
    v = aligned[tag][qc.METRIC_COLUMN[metric]].to_numpy(float)
    return rb.summarise(rb.replicate_means(v, plan, mask=mask), float(v[mask].mean()))


def contrast(a, b, metric, extra=None):
    mask = pop(metric) if extra is None else pop(metric) & extra
    d = (aligned[a][qc.METRIC_COLUMN[metric]].to_numpy(float) - aligned[b][qc.METRIC_COLUMN[metric]].to_numpy(float))
    blk = rb.summarise(rb.replicate_means(d, plan, mask=mask), float(d[mask].mean()))
    blk["excludes_zero"] = bool(blk["ci_low"] > 0 or blk["ci_high"] < 0)
    return blk


# ---------------- primary: the new judge ----------------
new = dict(model_id=C.MODEL_ID, revision=C.REVISION, summary=qs.summarise_model(tables[C.TAG]),
           raw_counts=qx.raw_counts(tables[C.TAG]), family=qx.family_summary(tables[C.TAG]),
           intervals={m: interval(C.TAG, m) for m in METRICS},
           family_intervals={f: {m: interval(C.TAG, m, (ref.family == f).to_numpy(bool)) for m in
                                 ("accuracy", "tce", "trr", "fsrr", "oracle_errors", "brier", "exact_boundary_rate")}
                             for f in FAMILIES})
# exact (Clopper-Pearson) interval for a rate at 0 or 1, as the frozen 72B rule
for m in ("trr", "fsrr"):
    k, n = qs.exact_counts(tables[C.TAG])[m]
    if k in (0, n):
        from formalcrrc.rts_ablation import clopper_pearson
        lo, hi = clopper_pearson(k, n, 0.95)
        new["intervals"][m]["exact_interval"] = dict(method="clopper_pearson", successes=k, trials=n, ci_low=lo, ci_high=hi)

# ---------------- independent recompute (Phase 2B code) ----------------
tr = truth.copy()
tr["z"] = [C.compliance_z(f, l) for f, l in zip(tr.family, tr.latent_level)]
assert (tr.formal_truth == (tr.z >= tr.strictness_index).astype(int)).all()
assert all(int(j) == (z + 1 if z < 8 else 9) for j, z in zip(tr.true_first_fail_index, tr.z))
indep = {}
for tag, p in paths.items():
    t2 = P2B.metric_table(pd.read_parquet(p)[["prompt_id", "margin"]], tr)
    s2 = P2B.summarize(t2)
    t2.to_csv(RES / f"independent_artifact_metrics_{tag}.csv") if tag == C.TAG else None
    cnt = qs.exact_counts(tables[tag])
    chk = dict(
        trr=(s2["tr_count"], cnt["trr"][0]), fsrr=(s2["fs_count"], cnt["fsrr"][0]),
        estar_nontrivial=(s2["estar_total"], cnt["oracle_errors"][0]),
        correct=(int(t2.n_correct.sum()), cnt["accuracy"][0]), tce_total=(int(t2.tce.sum()), cnt["tce"][0]),
        mvr05_mean=(round(s2["mvr05"], 12), round(qs.metric_value(tables[tag], "mvr_05"), 12)),
        brier_mean=(round(s2["brier"], 9), round(qs.metric_value(tables[tag], "brier"), 9)),
        exact_boundary=(int(t2.exact_boundary.sum()), int(tables[tag]["exact_boundary"].sum())))
    indep[tag] = dict(match=all(a == b for a, b in chk.values()), pairs={k: list(v) for k, v in chk.items()},
                      tr_fail_inversions=s2["tr_fail_inversions"], tr_fail_ties=s2["tr_fail_ties"],
                      tr_fail_only_level0=s2["tr_fail_only_level0"], fs_fail_ties=s2["fs_fail_ties"],
                      level0_fail_rate=s2["level0_fail_rate"], level0_fail_count=int(t2.level0_fail.sum()))
new["failure_types"] = {k: indep[C.TAG][k] for k in ("tr_fail_inversions", "tr_fail_ties", "tr_fail_only_level0",
                                                       "fs_fail_ties", "level0_fail_rate", "level0_fail_count")}

# ---------------- comparators (descriptive) ----------------
comp = {}
for tag in C.COMPARATORS:
    comp[tag] = dict(summary=qs.summarise_model(tables[tag]),
                     intervals={m: interval(tag, m) for m in ("accuracy", "tce", "trr", "fsrr", "oracle_errors",
                                                              "brier", "exact_boundary_rate", "mvr_05")},
                     paired_new_minus_this={m: contrast(C.TAG, tag, m) for m in
                                            ("trr", "fsrr", "accuracy", "tce", "oracle_errors", "brier")})
# historical reproduction: frozen published counts must be recomputed exactly
expect_trr = {"qwen2_5_14b": 138, "qwen2_5_72b": 275}
repro = {t: dict(trr_count=qs.exact_counts(tables[t])["trr"][0], expected=e,
                 ok=qs.exact_counts(tables[t])["trr"][0] == e) for t, e in expect_trr.items()}

# ---------------- outputs ----------------
out = dict(study=C.STUDY, label="post-submission, prospectively frozen; not blinded; not fresh-panel validation",
           coverage=cover, new_judge=new, independent_recompute=indep, comparators=comp, historical_reproduction=repro,
           bootstrap=dict(replicates=BOOTSTRAP_REPLICATES, seed=BOOTSTRAP_SEED, unit="artifact curve",
                          stratified_by="family", ci="percentile 95%", plan_order="artifact_id"))
(RES / "results.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

rows = []
for tag in [C.TAG] + list(C.COMPARATORS):
    s = qs.summarise_model(tables[tag])
    c = s["counts"]
    rows.append(dict(model=tag, accuracy=s["metrics"]["accuracy"], brier=s["metrics"]["brier"], tce=s["metrics"]["tce"],
                     exact_boundary_rate=s["metrics"]["exact_boundary_rate"], trr=s["metrics"]["trr"],
                     tr_count=c["trr"][0], fsrr=s["metrics"]["fsrr"], fs_count=c["fsrr"][0],
                     estar_nontrivial=s["metrics"]["oracle_errors"], mvr_05=s["metrics"]["mvr_05"],
                     mvr_05_violations=c["mvr_05"][0], mvr_steps=c["mvr_05"][1]))
pd.DataFrame(rows).to_csv(RES / "aggregate_table.csv", index=False)
fam_rows = [dict(model=tag, family=f, **{k: v for k, v in blk.items() if k != "counts"})
            for tag in [C.TAG] + list(C.COMPARATORS) for f, blk in qx.family_summary(tables[tag]).items()]
pd.DataFrame(fam_rows).to_csv(RES / "family_table.csv", index=False)
print(json.dumps(dict(independent_match={k: v["match"] for k, v in indep.items()}, historical_reproduction=repro),
                 indent=1))
