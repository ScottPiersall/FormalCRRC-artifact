"""Phase 2D frozen analysis (CPU). Frozen with the protocol BEFORE candidate generation.

Statistical functions are the ORIGINAL Stage B statistics_core.py (b603f35f...) imported unchanged:
curve_metrics, paired_bootstrap (studentized bootstrap-t, PCG64, 9,999 resamples, seed 20260914; degenerate -> NA),
mcnemar (exact conditional), holm. The original contrasts() hard-codes judges=['qwen','mistral'] (six tests); here
the identical loop body is applied to judge 'qwen' only, so the prespecified family is THREE tests
(accuracy, FSRR, oracle_errors), Holm FWER .05 over three. This family differs from the original six-test family.

Score evidence: every 'ok' result is re-validated with the ORIGINAL pipeline.validate_scored_result (margins
recomputed from the raw conditional logits referenced by the result) before use; RTS boundary checks as in analyze.py.

Primary population: naturally occurring partial programs, 1 <= z <= 7, paired by task across immediate and RTS;
primary template 'original', primary readout 'bare'. Missing judge results: complete-paired estimates plus the
original full-population identification bounds (accuracy bounds; FSRR [0,1]; oracle [0, min(z+1, 8-z)]).
No imputation of margins. No pooling of thresholds as independent observations.

Secondary (descriptive only, marginal 95% percentile task bootstrap, PCG64 seed 20260914, 9,999):
strata all / partial / z0 / z8 / nonconstant; accuracy, FSRR, oracle_errors, TCE, exact boundary, TRR (translation
reachability), strict-inversion vs tie TR failures, RTS marker-only rate; per-task paired changes; leave-one-out for
partial programs. Cross-check: Phase 2B metric code (analyze_a2.artifact_metrics) on the same margins.

Usage: python -I d_analyze.py <repo_root> <package_dir> <out_dir>
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

import numpy as np

root, pkg, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(pkg))
sys.path.insert(0, str(pkg / "runtime"))
from common import read, sha  # noqa: E402  (package common.py = original, unchanged)
from statistics_core import curve_metrics, paired_bootstrap, mcnemar, holm  # noqa: E402
from pipeline import validate_scored_result  # noqa: E402
sys.path.insert(0, str(root / "scripts/arr_rts_component_ablation"))

JUDGE, TEMPLATE, READOUT = "qwen", "original", "bare"
PROTOCOLS = ("same_engine_immediate", "corrected_RTS_v2")
work = pkg / "work"
truth = {b["task_id"]: b["z"] for b in read(pkg / "data/candidate_truth_bindings.json")["bindings"]}
order = read(pkg / "configs/experiment.json")["task_ids"]
assert list(truth) == order and len(order) == 276

# ---------------- load + re-validate results ----------------
records, status_counts, invalid = {}, collections.Counter(), []
marker = {}
for p in sorted((work / "results").glob("*.json")) if (work / "results").exists() else []:
    r = read(p)
    status_counts[(r["kind"], r["status"])] += 1
    key = (r["judge"], r["task_id"], r["template"], r["kind"], r["k"])
    if r["status"] == "ok":
        raw = {}
        for ref in r["request_refs"]:
            q = (work / ref["path"]).resolve()
            if not q.is_relative_to(work.resolve()) or sha(q) != ref["sha256"]:
                raise SystemExit("raw evidence hash mismatch: " + ref["path"])
            raw[ref["path"]] = read(q)
        try:
            validate_scored_result(r, raw)
        except RuntimeError as exc:
            invalid.append(dict(result_id=r["result_id"], reason=str(exc)))
            continue
        if "rts" in r:
            marker[key] = bool(r["rts"]["marker_only"])
    records[key] = {k: v for k, v in r.items() if k in ("result_id", "status", "scores", "rts", "reason")}
planned = 276 * 9 * 2


def margins_for(task, protocol):
    return [records.get((JUDGE, task, TEMPLATE, protocol, k), {}).get("scores", {}).get(READOUT + "_margin") for k in range(9)]


# ---------------- primary: three tests (ORIGINAL contrasts() body, judge = qwen only) ----------------
primary = []
for metric in ["accuracy", "FSRR", "oracle_errors"]:
    values = []
    gains = losses = 0
    lower = upper = 0
    n_planned = 0
    per_task = []
    for task, z in truth.items():
        if not 1 <= z <= 7:
            continue
        n_planned += 1
        pair = [curve_metrics(margins_for(task, proto), z) for proto in PROTOCOLS]
        imm, rts = [m[metric] for m in pair]

        def bound(metric_, z_, value):
            if value is not None:
                return [value, value]
            return [0, min(z_ + 1, 8 - z_)] if metric_ == "oracle_errors" else [0, 1]
        a = pair[0]["accuracy_bounds"] if metric == "accuracy" else bound(metric, z, imm)
        b = pair[1]["accuracy_bounds"] if metric == "accuracy" else bound(metric, z, rts)
        lower += b[0] - a[1]
        upper += b[1] - a[0]
        if imm is not None and rts is not None:
            d = rts - imm
            values.append(d)
            per_task.append(dict(task_id=task, z=z, immediate=imm, rts=rts, delta=d))
            if metric == "FSRR":
                gains += int(d == 1)
                losses += int(d == -1)
    res = paired_bootstrap(values)
    if metric == "FSRR":
        res.update(p=mcnemar(gains, losses) if values else None, gain=gains, loss=losses, discordant=gains + losses)
    res.update(judge=JUDGE, metric=metric, template=TEMPLATE, readout=READOUT, planned_partial_tasks=n_planned,
               complete_paired_tasks=len(values),
               full_population_identification_bounds=[lower / n_planned, upper / n_planned] if n_planned else None,
               immediate_mean=(float(np.mean([t["immediate"] for t in per_task])) if per_task else None),
               rts_mean=(float(np.mean([t["rts"] for t in per_task])) if per_task else None),
               per_task=per_task)
    # leave-one-out (descriptive)
    if len(values) >= 3:
        loo = [float(np.mean(values[:i] + values[i + 1:])) for i in range(len(values))]
        res["leave_one_out_estimate_range"] = [min(loo), max(loo)]
    primary.append(res)
for r_, p_ in zip(primary, holm([r["p"] for r in primary])):
    r_["Holm_p_three_test_family"] = p_


# ---------------- secondary descriptive ----------------
def tr_tce(m, z):
    if any(x is None or not math.isfinite(x) for x in m):
        return None
    j = z + 1 if z < 8 else 9
    yhat = [x >= 0 for x in m]
    fails = [s for s, v in enumerate(yhat) if not v]
    jhat = fails[0] if fails else 9
    out_ = dict(tce=abs(jhat - j), exact_boundary=int(jhat == j))
    if 1 <= j <= 8:
        prior = min(m[:j])
        out_.update(tr=int(m[j] < prior), tr_tie=int(m[j] == prior), tr_inversion=int(m[j] > prior))
    return out_


def pct_boot(vals):
    x = np.asarray([v for v in vals if v is not None], float)
    if len(x) == 0:
        return None
    rng = np.random.Generator(np.random.PCG64(20260914))
    s = x[rng.integers(0, len(x), size=(9999, len(x)))].mean(1)
    return dict(n=int(len(x)), mean=float(x.mean()), CI95=[float(np.quantile(s, .025)), float(np.quantile(s, .975))])


strata = {"all": lambda z: True, "partial": lambda z: 1 <= z <= 7, "z0": lambda z: z == 0, "z8": lambda z: z == 8,
          "nonconstant": lambda z: 0 < z < 8}
secondary = {}
for sname, f in strata.items():
    blk = {}
    for proto in PROTOCOLS:
        cm = [(t, z, curve_metrics(margins_for(t, proto), z), tr_tce(margins_for(t, proto), z)) for t, z in truth.items() if f(z)]
        blk[proto] = dict(
            tasks=len(cm), complete=sum(c[2]["complete"] for c in cm),
            accuracy=pct_boot([c[2]["accuracy"] for c in cm]), FSRR=pct_boot([c[2]["FSRR"] for c in cm]),
            oracle_errors=pct_boot([c[2]["oracle_errors"] for c in cm]), direct_all_nine=pct_boot([c[2]["direct_all_nine"] for c in cm]),
            TCE=pct_boot([c[3]["tce"] if c[3] else None for c in cm]),
            exact_boundary=pct_boot([c[3]["exact_boundary"] if c[3] else None for c in cm]),
            TRR=pct_boot([c[3].get("tr") if c[3] else None for c in cm]),
            tr_fail_ties=sum((c[3] or {}).get("tr_tie", 0) for c in cm),
            tr_fail_inversions=sum((c[3] or {}).get("tr_inversion", 0) for c in cm))
        if proto == "corrected_RTS_v2":
            mk = [marker.get((JUDGE, t, TEMPLATE, proto, k)) for t, z, _, _ in cm for k in range(9)]
            blk[proto]["marker_only_contexts"] = [sum(1 for v in mk if v), sum(1 for v in mk if v is not None), len(mk)]
    secondary[sname] = blk

# ---------------- Phase 2B cross-check of definitions on identical margins ----------------
try:
    import analyze_a2 as P2B  # noqa: E402
    cross = dict(compared=0, mismatches=[])
    for t, z in truth.items():
        for proto in PROTOCOLS:
            m = margins_for(t, proto)
            if any(x is None for x in m):
                continue
            a = P2B.artifact_metrics("code", z, np.asarray(m, float))
            c = curve_metrics(m, z)
            cross["compared"] += 1
            if a["n_correct"] != round(c["accuracy"] * 9) or (a.get("fs") is not None and c["FSRR"] is not None and a["fs"] != c["FSRR"]) \
                    or (a.get("estar") is not None and a["estar"] != c["oracle_errors"]):
                cross["mismatches"].append(dict(task=t, protocol=proto))
    cross["note"] = ("Phase 2B artifact_metrics uses the same >= 0 verdict rule, strict FSRR inequality and oracle cut set "
                     "(all-pass, all-fail and every observed margin); z=8 curves have no FSRR in either.")
except Exception as exc:  # cross-check must never alter the primary analysis
    cross = dict(error=f"{type(exc).__name__}: {exc}")

zc = collections.Counter(truth.values())
n_partial = sum(1 for z in truth.values() if 1 <= z <= 7)


def wilson(k, n, zq=1.959963984540054):
    if n == 0:
        return None
    p = k / n
    d = 1 + zq * zq / n
    c = (p + zq * zq / (2 * n)) / d
    h = zq * math.sqrt(p * (1 - p) / n + zq * zq / (4 * n * n)) / d
    return [c - h, c + h]


out_json = dict(
    study="FormalCRRC ARR 9437 Phase 2D: second-generator MBPP+ sensitivity study (Llama-3.1-8B-Instruct generator)",
    label="post-submission, prospectively frozen, not blinded, reused 276-task panel",
    truth=dict(z_counts={str(k): zc[k] for k in sorted(zc)}, partial=n_partial, z0=zc[0], z8=zc[8],
               partial_yield=n_partial / 276, partial_yield_wilson95=wilson(n_partial, 276)),
    coverage=dict(planned_conditions=planned, result_files=sum(status_counts.values()),
                  status_counts={f"{k[0]}|{k[1]}": v for k, v in status_counts.items()}, invalid_after_revalidation=invalid),
    primary_three_test_family=primary, secondary_descriptive=secondary, phase2b_crosscheck=cross,
    statistics_core_sha256=sha(pkg / "statistics_core.py"), pipeline_sha256=sha(pkg / "pipeline.py"))
(out / "results.json").write_text(json.dumps(out_json, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print(json.dumps(dict(truth=out_json["truth"], coverage={k: v for k, v in out_json["coverage"].items() if k != "invalid_after_revalidation"},
                      primary=[{k: r.get(k) for k in ("metric", "complete_paired_tasks", "estimate", "CI95", "p", "Holm_p_three_test_family", "status")}
                               for r in primary]), indent=1, default=str))
