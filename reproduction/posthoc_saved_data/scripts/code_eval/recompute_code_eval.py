"""POST HOC read-only recomputation of execution-grounded code-evaluation metrics.

Label: POST HOC (ARR rebuttal audit, 2026-11). Not preregistered. No inference.
Reads only saved score/truth exports from the Sep-23 anonymous package at
<ROOT> and writes only to
FORMALCRRC_ARR_REBUTTAL_AUDIT/posthoc_outputs/code_eval/.

Run with:  python -I -B recompute_code_eval.py
(-B prevents __pycache__ being written into the source repository when the
authors' reporting module is imported for the reproduction check.)

Independent unit = task/program (all nine thresholds kept together).
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1])  # code_evaluation/
MBPP = SRC / "studies/mbpp"
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20260914
REPS = 9999


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- metrics
def curve(margins, z):
    """Independent re-implementation. margins: 9 floats (None = missing)."""
    ok = all(m is not None and math.isfinite(m) for m in margins)
    if not ok:
        return None
    truth = [k <= z for k in range(9)]
    verdict = [m >= 0 for m in margins]
    acc = sum(v == t for v, t in zip(verdict, truth)) / 9
    # oracle min errors over all tied-score cut states incl. all-pass / all-fail
    cuts = sorted(set(margins))
    preds = [[False] * 9] + [[m >= c for m in margins] for c in cuts]
    oracle = min(sum(p != t for p, t in zip(pr, truth)) for pr in preds)
    fsrr = trr = None
    if z < 8:
        fsrr = int(min(margins[: z + 1]) > max(margins[z + 1:]))
        trr = int(margins[z + 1] < min(margins[: z + 1]))
    jhat = next((k for k, m in enumerate(margins) if m < 0), 9)
    tce = abs(jhat - (z + 1))  # true first fail z+1; z=8 -> 9 sentinel
    p = [1 / (1 + math.exp(-m)) if m > -700 else 0.0 for m in margins]
    mvr = sum(p[s + 1] > p[s] + 0.05 for s in range(8)) / 8
    mvr0 = sum(p[s + 1] > p[s] for s in range(8)) / 8
    return dict(accuracy=acc, oracle_errors=oracle, FSRR=fsrr, TRR=trr, TCE=tce,
                MVR=mvr, MVR_strict=mvr0, direct_all_nine=int(acc == 1.0))


def boot_t(values, seed=SEED, reps=REPS):
    """Studentized task bootstrap as specified in experiment.json bootstrap_implementation."""
    x = np.asarray(values, float)
    n = len(x)
    mean = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(n)) if n > 1 else 0.0
    if se == 0:
        return dict(n=n, estimate=mean, p=None, CI95=None, status="degenerate_observed_variance")
    rng = np.random.Generator(np.random.PCG64(seed))
    s = x[rng.integers(0, n, size=(reps, n))]
    bse = s.std(axis=1, ddof=1) / math.sqrt(n)
    if np.any(bse == 0):
        return dict(n=n, estimate=mean, p=None, CI95=None, status="degenerate_bootstrap_variance",
                    degenerate_draws=int((bse == 0).sum()))
    t = (s.mean(axis=1) - mean) / bse
    q = np.quantile(t, [0.025, 0.975], method="linear")
    p = float((1 + np.sum(np.abs(t) >= abs(mean / se))) / (reps + 1))
    return dict(n=n, estimate=mean, SE=se, p=p, CI95=[mean - q[1] * se, mean - q[0] * se], status="ok")


def pct_boot(values, seed=SEED, reps=REPS):
    x = np.asarray(values, float)
    rng = np.random.Generator(np.random.PCG64(seed))
    b = x[rng.integers(0, len(x), size=(reps, len(x)))].mean(axis=1)
    return [float(v) for v in np.quantile(b, [0.025, 0.975], method="linear")]


def mcnemar(g, l):
    n = g + l
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(g, l) + 1)) / 2 ** n)


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: 1.0 if ps[i] is None else ps[i])
    out = [None] * m
    run = 0.0
    for r, i in enumerate(order):
        p = 1.0 if ps[i] is None else ps[i]
        run = max(run, min(1.0, (m - r) * p))
        out[i] = None if ps[i] is None else run
    return out


def wilson(k, n, z=1.959963984540054):
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


report = {"label": "POST HOC audit recomputation; not preregistered; no new inference",
          "source_root": str(SRC)}

# ================================================================ MBPP+
truth = load(MBPP / "data/truth.json")
exp = load(SRC / "inference/mbpp/configs/experiment.json")
zc = collections.Counter(truth.values())
strata = {"z0": zc[0], "partial_1to7": sum(zc[z] for z in range(1, 8)), "z8": zc[8], "total": len(truth),
          "z_histogram": {str(k): zc[k] for k in sorted(zc)}}
strata["partial_yield"] = strata["partial_1to7"] / strata["total"]
strata["partial_yield_wilson95"] = wilson(strata["partial_1to7"], strata["total"])
# keep truth.json insertion order: the frozen bootstrap resamples task indices, so
# p values / CIs depend on task order (point estimates do not).
partial_ids = [t for t, z in truth.items() if 1 <= z <= 7]
strata["partial_ids_match_experiment_primary_task_ids"] = sorted(exp["primary_task_ids"]) == sorted(partial_ids)
strata["partial_ids_order_equals_experiment_primary_order"] = list(exp["primary_task_ids"]) == partial_ids
strata["task_ids_match_experiment_task_ids"] = sorted(exp["task_ids"]) == sorted(truth)
report["mbpp_strata"] = strata

rows = load(MBPP / "data/score_records.json")
rec = {}
for r in rows:
    key = (r["judge"], r["task_id"], r["template"], r["kind"], r["k"])
    assert key not in rec
    rec[key] = r
report["mbpp_records"] = {"n_score_records": len(rows),
                          "status": dict(collections.Counter(f"{r['judge']}|{r['kind']}|{r['template']}|{r['status']}" for r in rows))}
PROTS = ["same_engine_immediate", "corrected_RTS_v2"]


def margins_for(judge, task, template, prot, readout="bare"):
    out = []
    for k in range(9):
        r = rec.get((judge, task, template, prot, k))
        if r is None or r.get("status") != "ok":
            out.append(None)
        else:
            out.append(r["scores"][readout + "_margin"])
    return out


curves = {}
for task, z in truth.items():
    for j in ["qwen", "mistral"]:
        for tpl in ["original", "explicit"]:
            for pr in PROTS:
                for ro in ["bare", "union"]:
                    curves[j, task, tpl, pr, ro] = curve(margins_for(j, task, tpl, pr, ro), z)


def cell_summary(j, tpl, ro, ids):
    out = {}
    for pr in PROTS:
        cs = [curves[j, t, tpl, pr, ro] for t in ids]
        comp = [c for c in cs if c is not None]
        d = {"planned": len(ids), "complete": len(comp)}
        for m in ["accuracy", "oracle_errors", "TCE", "MVR", "MVR_strict", "direct_all_nine"]:
            vals = [c[m] for c in comp]
            d[m] = float(np.mean(vals)) if vals else None
            if m in ("oracle_errors", "direct_all_nine"):
                d[m + "_total"] = int(sum(vals))
        for m in ["FSRR", "TRR"]:
            vals = [c[m] for c in comp if c[m] is not None]
            d[m] = float(np.mean(vals)) if vals else None
            d[m + "_count"] = f"{int(sum(vals))}/{len(vals)}"
        out[pr] = d
    return out


tbl = {}
for j in ["qwen", "mistral"]:
    for tpl in ["original", "explicit"]:
        for ro in ["bare", "union"]:
            tbl[f"{j}|{tpl}|{ro}|partial33"] = cell_summary(j, tpl, ro, partial_ids)
            tbl[f"{j}|{tpl}|{ro}|nonconstant"] = cell_summary(j, tpl, ro, [t for t, z in truth.items() if z < 8])
            tbl[f"{j}|{tpl}|{ro}|all276"] = cell_summary(j, tpl, ro, list(truth))
report["mbpp_cell_summaries"] = tbl

# primary six tests (independent implementation of the frozen rule)
prim = []
for j in ["qwen", "mistral"]:
    for m in ["accuracy", "FSRR", "oracle_errors"]:
        vals = []
        g = l = 0
        for t in partial_ids:
            a = curves[j, t, "original", PROTS[0], "bare"]
            b = curves[j, t, "original", PROTS[1], "bare"]
            if a is None or b is None:
                continue
            d = b[m] - a[m]
            vals.append(d)
            if m == "FSRR":
                g += d == 1
                l += d == -1
        res = boot_t(vals)
        if m == "FSRR":
            res.update(p=mcnemar(g, l), gain=g, loss=l)
        res.update(judge=j, metric=m)
        prim.append(res)
for r, hp in zip(prim, holm([r["p"] for r in prim])):
    r["Holm_p"] = hp
report["mbpp_primary_six_recomputed"] = prim

expected = load(MBPP / "expected/primary_six_tests.json")
cmp = []
for a, e in zip(prim, expected):
    assert (a["judge"], a["metric"]) == (e["judge"], e["metric"])
    def close(x, y):
        if x is None or y is None:
            return x is y
        if isinstance(x, list):
            return all(abs(u - v) < 1e-12 for u, v in zip(x, y))
        return abs(x - y) < 1e-12
    cmp.append({"judge": a["judge"], "metric": a["metric"],
                "estimate_match": close(a["estimate"], e["estimate"]),
                "p_match": close(a["p"], e["p"]), "CI_match": close(a.get("CI95"), e.get("CI95")),
                "Holm_match": close(a["Holm_p"], e["Holm_p"])})
report["mbpp_primary_vs_expected"] = cmp

# POST HOC: leave-one-task-out influence on Qwen original/bare primary deltas
loo = {}
for m in ["accuracy", "FSRR", "oracle_errors"]:
    d = {}
    for t in partial_ids:
        a = curves["qwen", t, "original", PROTS[0], "bare"]
        b = curves["qwen", t, "original", PROTS[1], "bare"]
        d[t] = b[m] - a[m]
    full = np.mean(list(d.values()))
    vals = [np.mean([v for u, v in d.items() if u != t]) for t in partial_ids]
    loo[m] = {"full": float(full), "loo_min": float(min(vals)), "loo_max": float(max(vals)),
              "per_task_delta": {t: float(v) for t, v in d.items()}}
g = sum(v == 1 for v in loo["FSRR"]["per_task_delta"].values())
l = sum(v == -1 for v in loo["FSRR"]["per_task_delta"].values())
# how many of the 10 losses must be removed (or flipped to no-change) for unadjusted McNemar p to exceed .05 already? (it already does: p=.092)
loo["FSRR_mcnemar_unadjusted"] = {"gain": g, "loss": l, "p": mcnemar(g, l)}
report["mbpp_qwen_leave_one_out_POSTHOC"] = loo

# POST HOC: per-z breakdown of Qwen FSRR transitions
byz = collections.defaultdict(lambda: collections.Counter())
for t in partial_ids:
    a = curves["qwen", t, "original", PROTS[0], "bare"]
    b = curves["qwen", t, "original", PROTS[1], "bare"]
    byz[truth[t]][f"{a['FSRR']}->{b['FSRR']}"] += 1
report["mbpp_qwen_FSRR_transitions_by_z_POSTHOC"] = {str(k): dict(v) for k, v in sorted(byz.items())}

# POST HOC: TRR / TCE / MVR paired descriptive (percentile bootstrap, not in frozen plan)
extra = {}
for j in ["qwen", "mistral"]:
    for m in ["TRR", "TCE", "MVR"]:
        vals = []
        for t in partial_ids:
            a = curves[j, t, "original", PROTS[0], "bare"]
            b = curves[j, t, "original", PROTS[1], "bare"]
            vals.append(b[m] - a[m])
        extra[f"{j}|{m}"] = {"delta_mean": float(np.mean(vals)), "pct_boot95_descriptive": pct_boot(vals)}
report["mbpp_extra_metrics_partial33_POSTHOC"] = extra

# Authors' code reproduction of all ten expected tables (read-only import; -B)
try:
    sys.path.insert(0, str(MBPP))
    import reporting  # noqa: E402  (authors' module, imported read-only)
    counts = {(r["judge"], r["task_id"], r["template"]): r for r in load(MBPP / "data/count_records.json")}
    traces = {tuple(r) for r in load(MBPP / "data/trace_observed.json")}
    res = reporting.aggregate(rec, truth, counts, traces)

    def deep(a, b, path="root"):
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a) != set(b):
                return f"{path}: keys differ"
            for k in a:
                e = deep(a[k], b[k], path + "." + k)
                if e:
                    return e
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                return f"{path}: len"
            for i, (x, y) in enumerate(zip(a, b)):
                e = deep(x, y, f"{path}[{i}]")
                if e:
                    return e
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            if not np.isclose(a, b, rtol=1e-12, atol=1e-12):
                return f"{path}: {a} != {b}"
        elif a != b:
            return f"{path}: {a!r} != {b!r}"
        return None
    report["authors_code_reproduction"] = {name: (deep(json.loads(json.dumps(v)), load(MBPP / "expected" / (name + ".json")), name) or "MATCH")
                                           for name, v in res.items()}
    report["authors_code_reproduction_env"] = {"python": sys.version, "numpy": np.__version__,
                                               "note": "Package specifies Python 3.14.2 + NumPy 2.4.6; audit env Python 3.11 + NumPy 2.4.6"}
except Exception as exc:  # pragma: no cover
    report["authors_code_reproduction"] = f"FAILED: {exc!r}"

# Count-then-compare quick check
cr = load(MBPP / "data/count_records.json")
report["mbpp_count_records"] = {"n": len(cr), "parsed": sum(r["parsed"] for r in cr),
                                "parse_fail": sum((not r["parsed"]) for r in cr)}

# ================================================================ HumanEval+ code v2 (Qwen2.5-14B) Table 35
sc = [json.loads(l) for l in open(SRC / "studies/code_controls/data/all_scores.jsonl", encoding="utf-8")]
hz = {}
hm = collections.defaultdict(lambda: [None] * 9)
for r in sc:
    hz[r["task_id"]] = r["z"]
    if r["status"] == "ok":
        hm[r["experiment"], r["variant"], r["representation"], r["task_id"]][r["k"]] = r["margin"]
v2 = {}
for tpl in ["original", "explicit"]:
    for ro in ["bare", "whitespace_union"]:
        ids_all = sorted(hz)
        comp = [t for t in ids_all if all(curve(hm[e, tpl, ro, t], hz[t]) is not None for e in ["I-v2", "A-v2"])]
        for pop, sel in [("partial", lambda z: 1 <= z <= 7), ("nonconstant", lambda z: z < 8), ("all", lambda z: True)]:
            ids = [t for t in comp if sel(hz[t])]
            row = {"n_tasks": len(ids)}
            for e in ["I-v2", "A-v2"]:
                cs = [curve(hm[e, tpl, ro, t], hz[t]) for t in ids]
                row[e] = {"correct": f"{round(sum(c['accuracy'] for c in cs) * 9)}/{9 * len(cs)}",
                          "oracle_errors": f"{sum(c['oracle_errors'] for c in cs)}/{9 * len(cs)}",
                          "direct_all_nine": f"{sum(c['direct_all_nine'] for c in cs)}/{len(cs)}",
                          "TRR": f"{sum(c['TRR'] for c in cs if c['TRR'] is not None)}/{sum(c['TRR'] is not None for c in cs)}",
                          "FSRR": f"{sum(c['FSRR'] for c in cs if c['FSRR'] is not None)}/{sum(c['FSRR'] is not None for c in cs)}",
                          "mean_TCE": float(np.mean([c["TCE"] for c in cs]))}
            v2[f"{tpl}|{ro}|{pop}"] = row
report["humanevalplus_code_v2_qwen_table35_recomputed"] = v2
report["humanevalplus_code_v2_z_hist"] = dict(collections.Counter(hz.values()))

# ================================================================ HumanEval+ five-model panel (Table 30)
lg = pd.read_csv(SRC / "studies/legacy/data/threshold_scores.csv", low_memory=False)
lg = lg[(lg.study == "CODE") & (lg.split == "main")]
panel = {}
for ver in sorted(lg.version.unique()):
    sub = lg[(lg.version == ver) & (lg.score_representation == "bare")]
    for (model, tpl), g in sub.groupby(["model", "template"]):
        fs = tr = n = 0
        comp = 0
        for aid, gg in g.groupby("artifact_id"):
            z = int(gg.latent_z.iloc[0])
            if not 1 <= z <= 7:
                continue
            n += 1
            gg = gg.sort_values("threshold")
            ms = [None] * 9
            for _, r in gg.iterrows():
                if r.completion_status == "complete" and pd.notna(r.semantic_margin):
                    ms[int(r.threshold)] = float(r.semantic_margin)
            c = curve(ms, z)
            if c is None:
                continue
            comp += 1
            fs += c["FSRR"]
            tr += c["TRR"]
        panel[f"{ver}|{model}|{tpl}"] = {"partial_planned": n, "complete": comp, "TRR": f"{tr}/{comp}", "FSRR": f"{fs}/{comp}"}
report["humanevalplus_five_model_panel_partial_POSTHOC_recompute"] = panel
report["humanevalplus_panel_main_z_hist"] = {str(k): int(v) for k, v in lg[["artifact_id", "latent_z"]].drop_duplicates().latent_z.value_counts().sort_index().items()}

# ================================================================ 14-task extension (Table 34)
t14 = {json.loads(l)["task_id"]: json.loads(l) for l in open(SRC / "studies/replication14/truth.jsonl", encoding="utf-8")}
r14 = {}
for arm in ["I", "A"]:
    for l_ in open(SRC / f"studies/replication14/{arm}_scores.jsonl", encoding="utf-8"):
        r = json.loads(l_)
        r14.setdefault((arm, r["variant"], r["representation"], r["task_id"]), [None] * 9)[r["k"]] = r["margin"] if r["status"] == "ok" else None
rep14 = {"z_by_task": {t: v["z"] for t, v in t14.items()}}
for tpl in ["original", "explicit"]:
    for arm in ["I", "A"]:
        ids = [t for t, v in t14.items() if 1 <= v["z"] <= 7]
        cs = [curve(r14[arm, tpl, "bare", t], t14[t]["z"]) for t in ids]
        rep14[f"{tpl}|{arm}|partial"] = {"correct": f"{round(sum(c['accuracy'] for c in cs) * 9)}/{9 * len(cs)}",
                                          "FSRR": f"{sum(c['FSRR'] for c in cs)}/{len(cs)}",
                                          "TRR": f"{sum(c['TRR'] for c in cs)}/{len(cs)}"}
        cs = [curve(r14[arm, tpl, "bare", t], t14[t]["z"]) for t in t14]
        rep14[f"{tpl}|{arm}|all14"] = {"correct": f"{round(sum(c['accuracy'] for c in cs) * 9)}/{9 * len(cs)}"}
report["humanevalplus_14task_table34_recomputed"] = rep14

# ================================================================ POST HOC: separation gaps (Qwen, MBPP partial, original/bare)
def gap(ms, z):
    return min(ms[: z + 1]) - max(ms[z + 1:])


gaps = {}
for t in partial_ids:
    z = truth[t]
    gi = gap(margins_for("qwen", t, "original", PROTS[0]), z)
    gr = gap(margins_for("qwen", t, "original", PROTS[1]), z)
    gaps[t] = {"z": z, "imm_gap": gi, "rts_gap": gr}
losses = {t: v for t, v in gaps.items() if v["imm_gap"] > 0 and v["rts_gap"] <= 0}
report["mbpp_qwen_separation_gaps_POSTHOC"] = {
    "per_task": gaps,
    "n_losses": len(losses),
    "loss_rts_gaps": sorted(v["rts_gap"] for v in losses.values()),
    "loss_imm_gaps": sorted(v["imm_gap"] for v in losses.values()),
    "rts_ties_exact_zero": sum(v["rts_gap"] == 0 for v in gaps.values()),
    "imm_ties_exact_zero": sum(v["imm_gap"] == 0 for v in gaps.values()),
}

# ================================================================ POST HOC: pooled Qwen2.5-14B FSRR transitions across disjoint code task sets
def fs_transitions(pairs):
    g = sum(1 for a, b in pairs if a == 0 and b == 1)
    l = sum(1 for a, b in pairs if a == 1 and b == 0)
    return g, l


mb = [(curves["qwen", t, "original", PROTS[0], "bare"]["FSRR"], curves["qwen", t, "original", PROTS[1], "bare"]["FSRR"]) for t in partial_ids]
hv = []
for t, z in hz.items():
    if 1 <= z <= 7:
        a = curve(hm["I-v2", "original", "bare", t], z)
        b = curve(hm["A-v2", "original", "bare", t], z)
        hv.append((a["FSRR"], b["FSRR"]))
h14 = [(curve(r14["I", "original", "bare", t], v["z"])["FSRR"], curve(r14["A", "original", "bare", t], v["z"])["FSRR"]) for t, v in t14.items() if 1 <= v["z"] <= 7]
pool = {}
for name, pr in [("mbpp_33", mb), ("humanevalplus_v2_23", hv), ("humanevalplus_14task_3", h14)]:
    g, l = fs_transitions(pr)
    pool[name] = {"n": len(pr), "gain": g, "loss": l, "exact_mcnemar_p": mcnemar(g, l)}
G = sum(v["gain"] for v in pool.values())
L = sum(v["loss"] for v in pool.values())
pool["pooled_59_programs"] = {"n": sum(v["n"] for v in pool.values()), "gain": G, "loss": L, "exact_mcnemar_p": mcnemar(G, L),
                              "caveat": "POST HOC pooling; disjoint task IDs but same generator (Mistral-7B), same judge (Qwen2.5-14B), same RTS scaffold; HumanEval sets were observed before MBPP design"}
report["qwen_FSRR_pooled_across_code_sets_POSTHOC"] = pool

# ================================================================ cross-study generator identity summary
report["generator_identity"] = {
    "mbpp": "mistralai/Mistral-7B-Instruct-v0.3 rev c170c708c41dac9275d15a8fff4eca08d52bab71 (asserted in inference/mbpp/acl_main_extension_candidate_run_v1/plan.py:33 and acl_main_extension_protocol_definition_v1/review.py:35)",
    "humaneval_pilot_panel_v2": "protocols/code_panel/pilot_protocol.json key generator='mistral'; five_model_protocol.json data: 'same generated Mistral candidates ... no new generator'",
    "humaneval_14task": "Manuscript App. V: 'One greedy candidate per task uses the original Mistral revision'; inference/table8_independent_replication_v1/src/generate.py:1",
}

(OUT / "recompute_code_eval_results.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")

# hashes of key inputs
keys = ["studies/mbpp/data/truth.json", "studies/mbpp/data/score_records.json", "studies/mbpp/data/count_records.json",
        "studies/mbpp/data/trace_observed.json", "studies/mbpp/expected/primary_six_tests.json",
        "studies/mbpp/expected/secondary_six_interactions.json", "studies/mbpp/expected/stratified_metrics.json",
        "studies/mbpp/expected/paired_descriptive.json", "studies/mbpp/expected/count_summaries.json",
        "studies/mbpp/expected/joint_direction_summary.json", "studies/mbpp/statistics_core.py", "studies/mbpp/reporting.py",
        "inference/mbpp/configs/experiment.json", "inference/mbpp/configs/judge_model_inventory.json",
        "studies/code_controls/data/all_scores.jsonl", "studies/code_controls/data/all_curves.jsonl",
        "studies/legacy/data/threshold_scores.csv", "studies/legacy/expected/code_subsets.csv",
        "studies/replication14/truth.jsonl", "studies/replication14/I_scores.jsonl", "studies/replication14/A_scores.jsonl",
        "protocols/code_panel/pilot_protocol.json", "protocols/code_panel/five_model_protocol.json",
        "protocols/code_panel/task_selection.json", "THIRD_PARTY.md"]
(OUT / "input_sha256.txt").write_text("".join(f"{sha(SRC / k)}  {SRC / k}\n" for k in keys), encoding="utf-8")
print(json.dumps({"mbpp_strata": strata, "primary_vs_expected": cmp,
                  "authors_code_reproduction": report["authors_code_reproduction"]}, indent=1, default=str))
