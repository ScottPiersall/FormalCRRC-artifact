"""Offline reproduction of the FormalCRRC analyses from saved data. No model inference, GPU, network or API calls.

Usage:  python reproduce_all.py --work WORKDIR [--python312 PATH] [--skip-code-evaluation] [--skip-tests]

--python312 PATH  interpreter for the HumanEval+ analysis, whose frozen script requires Python 3.12 with
                  code_evaluation/requirements-analysis.txt (numpy 2.2.6, pandas 2.2.3, scipy 1.15.2, matplotlib 3.10.1).
                  Without it that step is reported BLOCKED; its version guard is never bypassed.

Everything runs in copies under WORKDIR (which must not exist), so released files are never overwritten. Each step is
PASS (ran, and regenerated results equal the released results), FAIL, or BLOCKED (a prerequisite is missing).
Numbers are compared at relative tolerance 1e-9, because last-digit differences between numpy builds are expected.
Report: WORKDIR/REPORT.json. Requirements: Python >= 3.11, numpy, pandas, pyarrow, scipy, matplotlib.
"""
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.dont_write_bytecode = True   # nothing is written into the released tree, including bytecode caches
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--work", required=True)
ap.add_argument("--skip-code-evaluation", action="store_true")
ap.add_argument("--skip-tests", action="store_true")
ap.add_argument("--python312", help="Python 3.12 interpreter with code_evaluation/requirements-analysis.txt installed")
args = ap.parse_args()
if args.python312:
    # Steps run with cwd inside the work copy, so a relative interpreter path must be made absolute here.
    # abspath (not resolve) keeps a virtual environment's own launcher path.
    args.python312 = os.path.abspath(args.python312)
    if not (os.path.isfile(args.python312) or os.path.isfile(args.python312 + ".exe")):
        raise SystemExit(f"--python312: interpreter not found: {args.python312}")
WORK = Path(args.work).resolve()
if WORK.exists():
    raise SystemExit(f"{WORK} already exists; choose a new directory")
WORK.mkdir(parents=True)
W, CE, OUT = WORK / "reproduction", WORK / "code_evaluation", WORK / "out"
shutil.copytree(HERE, W, ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(REPO / "code_evaluation", CE, ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(REPO / "figures", WORK / "figures", ignore=shutil.ignore_patterns("__pycache__"))
OUT.mkdir()
steps, claims = [], []


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def same(a, b, path="", skip=()):
    """First difference between two JSON-like values, or None."""
    if any(path.endswith(s) for s in skip):
        return None
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return f"{path}: keys differ"
        return next((d for k in a if (d := same(a[k], b[k], f"{path}/{k}", skip))), None)
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return f"{path}: length differs"
        return next((d for i, (x, y) in enumerate(zip(a, b)) if (d := same(x, y, f"{path}/{i}", skip))), None)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        ok = a == b or (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
        return None if ok else f"{path}: {a} != {b}"
    return None if a == b else f"{path}: {str(a)[:60]!r} != {str(b)[:60]!r}"


def compare(new, old, skip=()):
    new, old = Path(new), Path(old)
    if new.suffix == ".json":
        return same(load(new), load(old), "", skip)
    import pandas as pd
    rd = pd.read_parquet if new.suffix == ".parquet" else pd.read_csv
    a, b = rd(new), rd(old)
    try:
        pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-9, atol=1e-12)
    except AssertionError as e:
        return str(e).replace("\n", " ")[:200]
    return None


def step(name, cmd, cwd, pairs=(), skip=(), blocked=None, python=None):
    t, log = time.time(), OUT / (name.replace(" ", "_").replace("/", "_").replace(":", "") + ".log")
    r = subprocess.run([python or sys.executable, *map(str, cmd)], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log.write_text(r.stdout + "\n--- stderr ---\n" + r.stderr, encoding="utf-8")
    diffs = [] if r.returncode else [f"{Path(n).name}: {d}" for n, o in pairs if (d := compare(n, o, skip))]
    status = "PASS" if r.returncode == 0 and not diffs else "FAIL"
    if r.returncode and blocked and blocked in r.stdout + r.stderr:
        status = "BLOCKED"
    tail = (r.stderr.strip() or r.stdout.strip()).splitlines()[-1:] if r.returncode else []
    steps.append(dict(step=name, command="python " + " ".join(map(str, cmd)).replace(str(WORK), "WORKDIR"), status=status,
                      exit_code=r.returncode, files_compared=len(pairs), differences=diffs[:5], message=tail, seconds=round(time.time() - t, 1)))
    print(f"{status:8s}{name}" + (f"  {diffs[:2] or tail}" if status != "PASS" else ""), flush=True)


# ---------------------------------------------------------------- 0. integrity of the released workspace
table = load(HERE / "REDACTION_HASHES.json")["files"]
bad = [k for k, v in table.items() if hashlib.sha256((HERE / k).read_bytes()).hexdigest() != v["release_sha256"]]
steps.append(dict(step="redacted files match REDACTION_HASHES.json", status="FAIL" if bad else "PASS", differences=bad, files_compared=len(table)))
print(f"{steps[-1]['status']:8s}{steps[-1]['step']}", flush=True)

# ---------------------------------------------------------------- 0b. frozen inventories and the frozen test suite (before any analysis writes into the work copy)
step("relative links (public checker)", ["-I", "-B", "validation/check_links.py", REPO], W)
step("frozen inventories (public validator)", ["-I", "-B", HERE / "validation/verify_frozen_inventories.py", "--json", OUT / "frozen_inventories.json"], W)
if not args.skip_tests:
    try:
        import pytest  # noqa: F401
        deselect = load(HERE / "validation/RELEASE_EXCLUSIONS.json")["deselected_tests"]["tests"]
        step("frozen test suite (public route)", ["run_frozen.py", "--pytest", "-o", "addopts=", "-q", "-p", "no:cacheprovider", "tests",
                                                  *[a for t in deselect for a in ("--deselect", t)]], W)
        steps[-1]["deselected"] = sorted(deselect)
        last = [l for l in (OUT / "frozen_test_suite_(public_route).log").read_text(encoding="utf-8").splitlines() if " passed" in l]
        steps[-1]["summary"] = last[-1].strip() if last else ""
    except ImportError:
        steps.append(dict(step="frozen test suite (public route)", status="BLOCKED", files_compared=0, differences=[], message=["pytest not installed"]))


# ---------------------------------------------------------------- 1. original submission and 72B (frozen, gated scripts)
A = "artifacts"
META = ("_utc", "created", "timestamp", "environment", "git", "runtime", "versions")
for name, script, files in (
        ("S1", "analyze_day1", [f"{A}/day1/metrics_by_artifact.parquet", f"{A}/day1/bootstrap_results.parquet"]),
        ("S2", "analyze_day2", [f"{A}/day2/metrics_by_artifact.parquet", f"{A}/day2/bootstrap_results.parquet"]),
        ("S3", "analyze_day3", [f"{A}/day3/metrics_by_artifact.parquet", f"{A}/day3/bootstrap_results.parquet"]),
        ("label swap", "analyze_labelswap", [f"{A}/labelswap/metrics_by_artifact.parquet", f"{A}/labelswap/bootstrap_results.parquet"]),
        ("reasoning anchor", "analyze_reasoning_anchor", [f"{A}/reasoning_anchor/metrics_by_artifact.parquet", f"{A}/reasoning_anchor/bootstrap_results.parquet"]),
        ("original RTS", "analyze_rts_ablation", [f"{A}/reason_then_score_ablation/metrics_by_artifact.parquet", f"{A}/reason_then_score_ablation/bootstrap_results.parquet"]),
        ("Qwen2.5 7B-32B scale", "analyze_qwen_scale", [f"{A}/qwen_scale_ablation/{f}" for f in ("artifact_level_metrics.csv", "combined_scale_results.csv", "family_results.csv", "paired_effects.csv")]),
        ("Qwen2.5-72B extension", "analyze_qwen72", [f"{A}/qwen72_scale_extension/{f}" for f in ("artifact_level_metrics.csv", "extended_scale_results.csv", "family_results.csv", "paired_72b_vs_32b.csv")])):
    step(name, ["run_frozen.py", f"scripts/{script}.py"], W, [(W / f, HERE / f) for f in files])

EC = "original_comparators/endpoint_comparison"
(OUT / "endpoint").mkdir()
step("endpoint comparator (Tables 6, 27, 28)", ["-I", f"{EC}/run_with_pandas.py", f"{A}/day3", OUT / "endpoint"], W,
     [(OUT / f"endpoint/{f}", HERE / f"{EC}/results/{f}") for f in ("primary_comparison.csv", "artifact_level_comparison.csv", "family_comparison.csv",
                                                                  "endpoint_by_reachability_crosstab.csv", "integrity_checks.csv", "summary.json")])

# ---------------------------------------------------------------- 2. prospectively specified extensions
B2, C1, C2 = (f"{A}/arr_rts_component_ablation", f"{A}/arr_contemporary_judges/track_2c1_open_weight",
              f"{A}/arr_contemporary_judges/track_2c2_proprietary")
step("RTS component ablation", ["-I", "scripts/arr_rts_component_ablation/analyze_a2.py", "."], W,
     [(W / f"{B2}/results/results.json", HERE / f"{B2}/results/results.json")])
step("Granite-4.2-30B", ["-I", "scripts/arr_contemporary_judges/c1_analyze.py", "."], W,
     [(W / f"{C1}/results/results.json", HERE / f"{C1}/results/results.json")])
step("GPT-5.5 verdict-level (offline)", ["-I", "scripts/arr_contemporary_judges/c2_analyze.py", "."], W,
     [(W / f"{C2}/results/results.json", HERE / f"{C2}/results/results.json")])
D2 = W / f"{A}/arr_second_generator"
raw = D2 / "archives/judging_records.tar.gz"
step("second generator (Llama-3.1-8B), from derived scores", ["-I", "analyze_second_generator_from_scores.py", OUT / "2d"], W,
     [(OUT / "2d/results.json", HERE / f"{A}/arr_second_generator/results/results.json")],
     skip=("/pipeline_sha256", "/invalid_after_revalidation"))
if raw.exists():
    with tarfile.open(raw) as t:
        t.extractall(D2, filter="data")
    # pipeline.py differs from the frozen file only by an infrastructure word in a comment, so its recorded hash differs.
    step("second generator: raw-evidence re-validation", ["-I", "scripts/arr_second_generator/d_analyze.py", ".", f"{A}/arr_second_generator/package", OUT / "2d_raw"], W,
         [(OUT / "2d_raw/results.json", HERE / f"{A}/arr_second_generator/results/results.json")], skip=("/pipeline_sha256",))
else:
    steps.append(dict(step="second generator: raw-evidence re-validation", status="BLOCKED", files_compared=0, differences=[],
                      message=["raw judging records contain benchmark tests whose redistribution licence is unresolved; not in this release"]))
    print("BLOCKED second generator: raw-evidence re-validation (raw records not redistributed)", flush=True)

# ---------------------------------------------------------------- 3. post hoc analyses of saved data
P, PO = W / "posthoc_saved_data/scripts", HERE / "posthoc_saved_data/outputs"
for d in ("capacity", "code_eval", "reasoning"):
    (OUT / d).mkdir()
step("post hoc: scale, families, level zero", ["-I", P / "capacity/recompute_scale.py", W, OUT / "capacity"], W,
     [(OUT / "capacity/recomputed_scale_summary.json", PO / "capacity/recomputed_scale_summary.json")])
step("post hoc: accuracy and Brier discrimination", ["-I", P / "discrimination/posthoc_conventional_predict_tr0.py", W / A, OUT / "disc.json"], W,
     [(OUT / "disc.json", PO / "discrimination/posthoc_conventional_predict_tr0_POSTHOC.json")])
step("post hoc: code evaluation", ["-I", P / "code_eval/recompute_code_eval.py", CE, OUT / "code_eval"], W,
     [(OUT / "code_eval/recompute_code_eval_results.json", PO / "code_eval/recompute_code_eval_results.json")], skip=("/source_root",))
step("post hoc: saved RTS traces", ["-I", P / "reasoning/rts_saved_output_analysis.py", W, OUT / "reasoning", CE], W,
     [(OUT / f"reasoning/{f.name}", f) for f in sorted((PO / "reasoning").glob("*.csv"))]
     + [(OUT / "reasoning/rts_saved_output_analysis_summary.json", PO / "reasoning/rts_saved_output_analysis_summary.json")])

step("post hoc: step-function proposition (Appendix C.5)", ["run_frozen.py", "validation/rerun_step_proposition.py", OUT / "c5_step_proposition.json"], W)
step("post hoc: FSRR bootstrap intervals (Tables 35-36, Appendix E.3)", ["-I", "validation/rerun_fsrr_bootstrap.py", CE, OUT / "fsrr_bootstrap.json"], W)

# post hoc analyses reported in the paper's appendix (Tables 24-25): scripts print JSON to stdout
(OUT / "posthoc_reviewer").mkdir()
for script, saved in (("reviewer_analyses", "reviewer_results.json"), ("reviewer_split", "reviewer_split.json")):
    r = subprocess.run([sys.executable, "-s", f"{script}.py", str(W / "artifacts")], cwd=W / "scripts/posthoc",
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    (OUT / "posthoc_reviewer" / saved).write_text(r.stdout, encoding="utf-8")
    d = None if r.returncode else compare(OUT / "posthoc_reviewer" / saved, HERE / "artifacts/posthoc_manuscript" / saved)
    steps.append(dict(step=f"post hoc: {script} (Tables 24-25)", command=f"python scripts/posthoc/{script}.py artifacts",
                      status="PASS" if r.returncode == 0 and d is None else "FAIL", exit_code=r.returncode, files_compared=1,
                      differences=[d] if d else [], message=r.stderr.strip().splitlines()[-1:] if r.returncode else []))
    print(f"{steps[-1]['status']:8s}{steps[-1]['step']}", flush=True)

# ---------------------------------------------------------------- 4. original code-evaluation package
if not args.skip_code_evaluation:
    step("code evaluation: package integrity", ["-s", "verify.py"], CE)
    step("code evaluation: MBPP+ tables", ["-s", "reproduce_mbpp.py", "--out", OUT / "mbpp"], CE)
    step("code evaluation: controls", ["-s", "reproduce_controls.py", "--out", OUT / "controls"], CE)
    if args.python312:
        step("code evaluation: HumanEval+ tables (Python 3.12, pinned)", ["-s", "-X", "utf8", "reproduce_analysis.py", "--out", OUT / "analysis"],
             CE, python=args.python312)
        steps[-1]["interpreter"] = subprocess.run([args.python312, "-c", "import sys,numpy,pandas,scipy,matplotlib;print(sys.version.split()[0],"
                                                   "numpy.__version__,pandas.__version__,scipy.__version__,matplotlib.__version__)"],
                                                  capture_output=True, text=True).stdout.strip()
    else:
        steps.append(dict(step="code evaluation: HumanEval+ tables (Python 3.12, pinned)", status="BLOCKED", files_compared=0, differences=[],
                          message=["needs --python312: the frozen script requires Python 3.12 with code_evaluation/requirements-analysis.txt"]))
        print("BLOCKED code evaluation: HumanEval+ tables (pass --python312)", flush=True)

# ---------------------------------------------------------------- 4a. manuscript figures 2-6 regenerated from the plotting script
FIGS = ["fig1_theorem_illustration", "fig2_accuracy_vs_tce", "fig3_oracle_hierarchy", "fig4_reachability_heatmap", "fig5_ablation_by_family"]
step("figures 2-6 regenerated (figures/make_figures.py)", ["-I", "make_figures.py"], WORK / "figures")
made = [f"{f}.{e}" for f in FIGS for e in ("pdf", "png") if (WORK / "figures" / f"{f}.{e}").is_file()]
steps[-1].update(files_written=made, note="Images are regenerated; their plotted values are checked against recomputed data by the "
                 "claim checks (FIG rows). Script files fig1-fig5 are manuscript Figures 2-6.")
if steps[-1]["status"] == "PASS" and len(made) != 10:
    steps[-1]["status"] = "FAIL"

# ---------------------------------------------------------------- 5. reported numbers, read from REGENERATED outputs
def chk(where, text, actual, expected, tol=0.0):
    ok = actual is not None and (abs(actual - expected) <= tol + 1e-12 if isinstance(expected, (int, float)) else actual == expected)
    claims.append(dict(claim=text, source=where, expected=expected, actual=actual, status="MATCH" if ok else "MISMATCH"))


def claim_checks():
    import pandas as pd
    r = load(W / f"{B2}/results/results.json")
    s = "RTS component ablation"
    for c, v in (("H0", 47.9), ("HRTS", 89.6), ("C0", 46.9), ("C1", 48.3), ("C2", 47.2), ("C3", 90.6), ("C4", 24.7), ("C4N", 44.4), ("C5r1", 90.6), ("C5r2", 89.2)):
        chk(s, f"{c} TRR {v}%", 100 * r["summaries"][c]["trr"], v, .05)
    x = r["primary"]["C3-C2"]
    chk(s, "C3-C2 +43.4 pp", 100 * x["d_trr"], 43.4, .05); chk(s, "C3-C2 CI low 37.8", 100 * x["d_trr_ci"][0], 37.8, .06)
    chk(s, "C3-C2 CI high 49.0", 100 * x["d_trr_ci"][1], 49.0, .06)
    chk(s, "129 gains", x["gains"], 129); chk(s, "4 losses", x["losses"], 4); chk(s, "C3-C2 Holm p 7.1e-33", x["holm_p"], 7.1e-33, .05e-33)
    chk(s, "C1-C0 Holm p .25", r["primary"]["C1-C0"]["holm_p"], .25, .005); chk(s, "C2-C1 Holm p .66", r["primary"]["C2-C1"]["holm_p"], .66, .005)
    chk(s, "C1-C0 +1.4 pp", 100 * r["primary"]["C1-C0"]["d_trr"], 1.4, .05); chk(s, "C2-C1 -1.0 pp", 100 * r["primary"]["C2-C1"]["d_trr"], -1.0, .05)
    for k, pt, lo_, hi_ in (("1", 0.0, -3.8, 3.8), ("2", -1.4, -5.6, 2.8)):
        c_ = r["c5"]["rep_vs_C3"][k]
        chk(s, f"replicate {k} change {pt} pp", 100 * c_["d_trr"], pt, .05); chk(s, f"replicate {k} CI low {lo_}", 100 * c_["d_trr_ci"][0], lo_, .06)
        chk(s, f"replicate {k} CI high {hi_}", 100 * c_["d_trr_ci"][1], hi_, .06)
    chk(s, "5,832 new generations, all reaching the marker", sum(r["c5"]["marker_missing"].values()), 0)
    chk(s, "three TR classifications change", abs(r["reproduction"]["C3_vs_HRTS"]["trr_C3"] - r["reproduction"]["C3_vs_HRTS"]["trr_HRTS"]), 3)
    chk(s, "2,916 historical RTS verdicts reproduce", r["reproduction"]["C3_vs_HRTS"]["verdict_disagreements"], 0)
    chk(s, "97.9% three-way row agreement", 100 * r["c5"]["row_verdict_all_agree"], 97.9, .05)
    chk(s, "230 boundaries recoverable in all three", r["c5"]["tr_pattern"]["all_three"], 230)
    tr = [pd.read_csv(W / f"{B2}/results/artifact_metrics_{c}.csv").set_index("artifact_id")["tr"] for c in ("C3", "C5r1", "C5r2")]
    n = pd.concat(tr, axis=1).dropna().astype(float).sum(axis=1)
    chk(s, "54 in one or two traces", int(n.isin([1, 2]).sum()), 54); chk(s, "4 in none", int((n == 0).sum()), 4)
    rr = pd.read_parquet(W / f"{A}/reason_then_score_ablation/raw_rows.parquet")
    col = "generated_token_count"
    chk("original RTS raw rows", f"median analysis length 148 tokens ({col})", float(rr[col].median()) if col else None, 148, .5)

    s = "Granite-4.2-30B"; r = load(W / f"{C1}/results/results.json"); j = r["new_judge"]; m = j["summary"]["metrics"]
    chk(s, "accuracy 75.9%", 100 * m["accuracy"], 75.9, .05); chk(s, "TRR 58.3%", 100 * m["trr"], 58.3, .05); chk(s, "FSRR 57.6%", 100 * m["fsrr"], 57.6, .05)
    chk(s, "TRR 168/288", j["summary"]["counts"]["trr"], [168, 288])
    chk(s, "TRR CI low 53.4", 100 * j["intervals"]["trr"]["ci_low"], 53.4, .06); chk(s, "TRR CI high 63.2", 100 * j["intervals"]["trr"]["ci_high"], 63.2, .06)
    chk(s, "100 strict inversions", j["failure_types"]["tr_fail_inversions"], 100); chk(s, "20 bf16 ties", j["failure_types"]["tr_fail_ties"], 20)
    p = r["comparators"]["qwen2_5_14b"]["paired_new_minus_this"]["trr"]
    chk(s, "+10.4 pp vs 14B", 100 * p["point"], 10.4, .05); chk(s, "CI low 5.3", 100 * p["ci_low"], 5.3, .06); chk(s, "CI high 15.4", 100 * p["ci_high"], 15.4, .06)
    chk(s, "Qwen2.5-14B accuracy 76.8%", 100 * r["comparators"]["qwen2_5_14b"]["summary"]["metrics"]["accuracy"], 76.8, .05)
    g = pd.read_parquet(W / f"{C1}/raw/c1_raw_scores.parquet")
    chk(s, "2,916 score records", len(g), 2916)
    col = "argmax_token_id"
    chk(s, f"33.2% of top tokens are neither label ({col})", 100 * float((~g[col].isin([32, 33])).mean()) if col else None, 33.2, .05)

    s = "GPT-5.5 verdict level"; r = load(W / f"{C2}/results/results.json")
    chk(s, "direct 2,904/2,916", r["arms"]["P0"]["accuracy_count"], [2904, 2916]); chk(s, "RTS 2,916/2,916", r["arms"]["P1"]["accuracy_count"], [2916, 2916])
    chk(s, "direct TCE .037", r["arms"]["P0"]["tce"]["point"], .037, .0005); chk(s, "RTS TCE 0", r["arms"]["P1"]["tce"]["point"], 0.0)
    chk(s, "direct accuracy 99.59%", 100 * r["arms"]["P0"]["accuracy"]["point"], 99.59, .005); chk(s, "zero direct verdict reversals", r["arms"]["P0"]["reversals_total"], 0)
    q = r["primary"]
    chk(s, "reduction CI low .019", -q["ci_high"], .019, .0006); chk(s, "reduction CI high .059", -q["ci_low"], .059, .0006)
    chk(s, "12 improved", q["sign_test"]["negative"], 12); chk(s, "0 degraded", q["sign_test"]["positive"], 0); chk(s, "sign test p .00049", q["sign_test"]["p"], .00049, 5e-6)
    v = pd.read_csv(W / f"{C2}/results/row_level_verdicts.csv")
    chk(s, "5,832 valid text verdicts", int(v.valid.astype(bool).sum()), 5832); chk(s, "both label probabilities on 40/5,832", int((v.margin_status == "ok").sum()), 40)
    e = v[(v.arm == "P0") & (v.correct == 0)]
    chk(s, "all 12 errors adjacent to the boundary", int((e.strictness_index - e.true_first_fail_index).isin([-1, 0]).sum()), 12)

    s = "Second generator"; r = load(OUT / "2d/results.json"); t = r["primary_three_test_family"]
    chk(s, "28 partial programs", r["truth"]["partial"], 28); chk(s, "27 complete pairs", t[0]["complete_paired_tasks"], 27)
    chk(s, "20 terminal protocol failures", r["coverage"]["status_counts"]["corrected_RTS_v2|terminal_protocol_failure"], 20)
    for i, (n_, e_, h, tl) in enumerate((("accuracy +6.6 pp", .066, .606, .0005), ("FSRR -7.4 pp", -.074, .774, .0005), ("E* +0.741", .741, .0252, .0005))):
        chk(s, n_, t[i]["estimate"], e_, tl); chk(s, n_ + f" Holm p {h}", t[i]["Holm_p_three_test_family"], h, .0005)
    chk(s, "E* CI low .24", t[2]["CI95"][0], .24, .005); chk(s, "E* CI high 1.26", t[2]["CI95"][1], 1.26, .005)
    for x_ in t:
        lo, hi = x_["full_population_identification_bounds"]
        chk(s, f"bounds preserve direction ({x_['metric']})", lo * x_["estimate"] > 0 and hi * x_["estimate"] > 0, True)
    z = [{b["task_id"]: b["z"] for b in load(f)["bindings"]} for f in (REPO / "code_evaluation_inputs/mbpp_plus_original/stage_b/data/candidate_truth_bindings.json",
                                                                      HERE / f"{A}/arr_second_generator/package/data/candidate_truth_bindings.json")]
    part = [{k for k, y in d.items() if 1 <= y <= 7} for d in z]
    chk(s, "276 / 276 programs", [len(z[0]), len(z[1])], [276, 276]); chk(s, "33 partial Mistral programs", len(part[0]), 33)
    chk(s, "14 shared partial tasks", len(part[0] & part[1]), 14)

    s = "Qwen2.5 scale and 72B"; f = pd.read_csv(W / f"{A}/qwen72_scale_extension/paired_72b_vs_32b.csv").set_index("metric")
    f = f[f.contrast.isna()]
    for k, col, val in (("accuracy", "value_32b", 84.5), ("accuracy", "value_72b", 84.7), ("trr", "value_32b", 78.1), ("trr", "value_72b", 95.5),
                        ("trr", "delta_72b_minus_32b", 17.4), ("trr", "ci_low", 13.1), ("trr", "ci_high", 22.0),
                        ("accuracy", "ci_low", -1.1), ("accuracy", "ci_high", 1.5)):
        chk(s, f"{k} {col} {val}", 100 * float(f.loc[k, col]), val, .06)
    chk(s, "TCE 1.417 at 32B", float(f.loc["tce", "value_32b"]), 1.417, .0005); chk(s, "TCE 1.438 at 72B", float(f.loc["tce", "value_72b"]), 1.438, .0005)
    sm = load(OUT / "capacity/recomputed_scale_summary.json"); d = sm["summary"]
    for k, trr, fs, es, l0 in (("7b", 63.2, 58.7, .538, 74.6), ("14b", 47.9, 47.2, .698, 77.4), ("32b", 78.1, 75.3, .354, 80.6), ("72b", 95.5, 95.1, .049, 96.0)):
        am = pd.read_csv(OUT / f"capacity/artifact_metrics_{k}.csv"); nt = am[am.nontrivial.astype(bool)]
        chk(s, f"{k} TRR {trr}%", 100 * float(nt.tr.mean()), trr, .05); chk(s, f"{k} FSRR {fs}%", 100 * float(nt.fs.mean()), fs, .05)
        ec = "estar"
        chk(s, f"{k} E* {es}", float(nt[ec].mean()) if ec else None, es, .0006)
        chk(s, f"{k} level 1-8 TRR {l0}% (post hoc)", 100 * d[k]["trr_excl_level0_j_ge2"], l0, .05)
    chk(s, "13 unrecoverable at 72B", d["72b"]["tr_fail_inversions"] + d["72b"]["tr_fail_ties"], 13)
    chk(s, "14B: s=0 sole cause in 93", d["14b"]["tr_fail_only_due_to_level0"], 93); chk(s, "14B: 147 strict inversions", d["14b"]["tr_fail_inversions"], 147)
    pr = sm["paired"]; mc = pr["72b_minus_32b"]["mcnemar"]["tr"]
    chk(s, "72B vs 32B: 54 gains, 4 losses", [mc["gains"], mc["losses"]], [54, 4])
    chk(s, "72B Holm p 3.2e-12", load(W / f"{A}/qwen72_scale_extension/summary.json")["mcnemar"]["tests"][0]["p_holm"], 3.2e-12, .05e-12)
    ft = pr["14b_minus_7b"]["family_tr_transitions"]
    chk(s, "7B to 14B family transitions", {k: [v["gains"], v["losses"]] for k, v in ft.items()},
        {"coverage": [7, 17], "max_violation": [4, 44], "numeric_tolerance": [12, 6]})
    lv = pr["14b_minus_7b"]
    chk(s, "14B-7B on levels 1-8: +2.8 pp", 100 * lv["point"]["trr_levels1to8_j_ge2"], 2.8, .05)
    chk(s, "14B-7B CI low -3.8", 100 * lv["ci95"]["trr_levels1to8_j_ge2"][0], -3.8, .05); chk(s, "14B-7B CI high 9.2", 100 * lv["ci95"]["trr_levels1to8_j_ge2"][1], 9.2, .05)
    for k, val in (("7b", 65.5), ("14b", 59.5)):
        am = pd.read_csv(OUT / f"capacity/artifact_metrics_{k}.csv")
        chk(s, f"{k} maximum-violations TRR on levels 1-8 {val}%", 100 * float(am[am.family == "max_violation"].tr_excl_level0.dropna().astype(float).mean()), val, .05)
    chk(s, "252 eligible artifacts", int(pd.read_csv(OUT / "capacity/artifact_metrics_14b.csv").tr_excl_level0.notna().sum()), 252)

    s = "Post hoc discrimination"; r = {k: v for k, v in load(OUT / "disc.json").items() if isinstance(v, dict)}
    sh = [v["share_TR0_with_acc_ge_7of9"] for v in r.values()]
    au = [v[k] for v in r.values() for k in ("AUROC_low_accuracy_predicts_TR0", "AUROC_high_brier_predicts_TR0")]
    chk(s, "33% (minimum share)", 100 * min(sh), 33, .5); chk(s, "59% (maximum share)", 100 * max(sh), 59, .5)
    chk(s, "AUROC minimum .45", min(au), .45, .005); chk(s, "AUROC maximum .67", max(au), .67, .005)

    s = "Endpoint comparator (Table 6, Gemma-2-9B)"
    g = pd.read_csv(OUT / "endpoint/primary_comparison.csv").set_index("judge").loc["Gemma-2-9B"]
    chk(s, "94.4% directional consistency (R_dir)", 100 * float(g.R_dir), 94.4, .05)
    chk(s, "38.2% unrecoverable given the expected endpoint change", 100 * float(g.unreachable_given_endpoint_positive), 38.2, .05)

    s = "Original code evaluation"; r = load(OUT / "code_eval/recompute_code_eval_results.json"); q = r["mbpp_primary_six_recomputed"]
    for i, (n_, e_, h) in enumerate((("accuracy +12.8 pp", .128, .101), ("FSRR -21.2 pp", -.212, .277), ("E* +0.788", .788, .0066))):
        chk(s, n_, q[i]["estimate"], e_, .0005); chk(s, n_ + f" Holm p {h}", q[i]["Holm_p"], h, .0005)
    chk(s, "10 FSRR losses", q[1]["loss"], 10)
    c_ = r["mbpp_cell_summaries"]["qwen|original|bare|partial33"]
    for k, i_, t_ in (("accuracy", 52.9, 65.7), ("FSRR", 48.5, 27.3)):
        chk(s, f"{k} {i_}%", 100 * c_["same_engine_immediate"][k], i_, .05); chk(s, f"{k} {t_}%", 100 * c_["corrected_RTS_v2"][k], t_, .05)
    chk(s, "E* .758", c_["same_engine_immediate"]["oracle_errors"], .758, .0005); chk(s, "E* 1.545", c_["corrected_RTS_v2"]["oracle_errors"], 1.545, .0005)
    gaps = r["mbpp_qwen_separation_gaps_POSTHOC"]["loss_rts_gaps"]
    chk(s, "all ten FSRR losses involve strict inversions", sum(x < 0 for x in gaps), 10)
    he = r["humanevalplus_code_v2_qwen_table35_recomputed"]["original|bare|partial"]
    chk(s, "HumanEval+ FSRR 9/23 to 2/23", [he["I-v2"]["FSRR"], he["A-v2"]["FSRR"]], ["9/23", "2/23"])
    lo = r["mbpp_qwen_leave_one_out_POSTHOC"]["FSRR"]
    chk(s, "leave-one-out FSRR minimum -25.0 pp", 100 * lo["loo_min"], -25.0, .05); chk(s, "leave-one-out FSRR maximum -18.75 pp", 100 * lo["loo_max"], -18.75, .05)


try:
    claim_checks()
except Exception as exc:  # an unreadable output must be reported, never hidden
    claims.append(dict(claim="claim checker completed", source="reproduce_all.py", expected=True, actual=f"{type(exc).__name__}: {exc}", status="MISMATCH"))
# manuscript-level checks (final camera-ready tables, figures and narrative numbers)
sys.path.insert(0, str(HERE / "validation"))
def norm(x):
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, (list, tuple)):
        return [norm(v) for v in x]
    if isinstance(x, dict):
        return {str(k): norm(v) for k, v in x.items()}
    return x


def module_chk(list_tolerance):
    """Comparison rule of each manuscript checker: numbers within tol; lists exact (synthetic) or elementwise within tol (code);
    anything else, including None, by equality."""
    def check(where, text, actual, expected, tol=0.0):
        actual, expected = norm(actual), norm(expected)
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if num(expected) and num(actual):
            ok = math.isfinite(actual) and abs(actual - expected) <= tol + 1e-12
        elif list_tolerance and isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual) \
                and all(num(v) for v in expected + actual):
            ok = all(abs(x - e) <= tol + 1e-12 for x, e in zip(actual, expected))
        else:
            ok = actual == expected
        claims.append(dict(claim=text, source=where, expected=expected, actual=actual, status="MATCH" if ok else "MISMATCH"))
    return check


for mod, call in (("claims_synthetic", lambda m: m.checks(W, CE, OUT, module_chk(False))),
                  ("claims_code", lambda m: m.checks(W, CE, REPO / "code_evaluation_inputs", OUT, module_chk(True)))):
    try:
        call(__import__(mod))
    except Exception as exc:
        claims.append(dict(claim=f"{mod} completed", source=mod, expected=True, actual=f"{type(exc).__name__}: {exc}", status="MISMATCH"))
def plain(o):  # JSON needs string keys; checkers may record dicts keyed by tuples
    if isinstance(o, dict):
        return {k if isinstance(k, (str, int, float, bool)) or k is None else str(k): plain(v) for k, v in o.items()}
    return [plain(v) for v in o] if isinstance(o, (list, tuple)) else o


(WORK / "REPORT.json").write_text(json.dumps(dict(python=sys.version.split()[0], steps=plain(steps), claims=plain(claims)), indent=1, default=str), encoding="utf-8")
count = lambda xs, k: sum(x["status"] == k for x in xs)
print(f"\nsteps: {count(steps, 'PASS')} PASS, {count(steps, 'FAIL')} FAIL, {count(steps, 'BLOCKED')} BLOCKED")
print(f"checked numbers: {count(claims, 'MATCH')} MATCH, {count(claims, 'MISMATCH')} MISMATCH")
for c in claims:
    if c["status"] != "MATCH":
        print("  MISMATCH", c["source"], "|", c["claim"], "| expected", c["expected"], "| actual", c["actual"])
sys.exit(1 if count(steps, "FAIL") or count(claims, "MISMATCH") else 0)
