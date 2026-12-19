"""Independent numeric checks of the CODE-EVALUATION claims in the FormalCRRC camera-ready manuscript (Draft 3 values;
no code-evaluation cell changed in the final master).

Scope: Table 9, Section 5.4, Appendix B (Tables 11-17), Appendix F (Tables 38-41, F.1-F.6), Appendix G.5 and Table 43.

Curve metrics (accuracy, TR, FS, E*, TCE, all-nine, separation gap) are re-implemented here from their definitions and
computed from the released per-condition records. Inferential statistics (studentized bootstrap-t, exact McNemar, Holm)
use the ORIGINAL frozen statistics_core.py functions applied to the independently computed per-task values; such claims
are labelled "[original stats code]". Values read from a package's expected/ files are labelled "[package expected]".

Usage: checks(W, CE, CI, OUT, chk) with chk(source, claim, actual, expected, tol=0.0).
Expected values are the Draft 3 display values; tol is half the displayed rounding unit.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

H2 = 0.005    # half of 0.01 (two-decimal percentages)
H1 = 0.05     # half of 0.1
H3 = 0.0005   # half of 0.001
H4 = 0.00005  # half of 0.0001


# ---------------------------------------------------------------- independent curve metrics
def truth_vec(z):
    return [k <= z for k in range(9)]


def curve(m, z):
    """m: 9 margins (None/NaN = missing); z: tests passed 0..8. Returns dict or None for incomplete."""
    if any(x is None or (isinstance(x, float) and not math.isfinite(x)) for x in m):
        return None
    t = truth_vec(z)
    v = [x >= 0 for x in m]
    correct = sum(a == b for a, b in zip(v, t))
    cuts = sorted(set(m)) + [math.inf]
    estar = min(sum((x >= c) != y for x, y in zip(m, t)) for c in cuts)
    j = z + 1                                   # true first fail; 9 = never fails
    fails = [k for k, x in enumerate(v) if not x]
    jhat = fails[0] if fails else 9
    out = dict(correct=correct, acc=correct / 9, estar=estar, all9=int(correct == 9), tce=abs(jhat - j), fs=None, tr=None, gap=None)
    if z < 8:
        gap = min(m[:z + 1]) - max(m[z + 1:])
        out.update(fs=int(gap > 0), gap=gap, tr=int(m[j] < min(m[:j])))
    return out


def known_correct(m, z):
    t = truth_vec(z)
    return sum(1 for x, y in zip(m, t) if x is not None and math.isfinite(x) and (x >= 0) == y), sum(1 for x in m if x is None or not math.isfinite(x))


def wilson(k, n, q=1.959963984540054):
    p = k / n
    d = 1 + q * q / n
    c = (p + q * q / (2 * n)) / d
    h = q * math.sqrt(p * (1 - p) / n + q * q / (4 * n * n)) / d
    return c - h, c + h


def load_stats(path):
    spec = importlib.util.spec_from_file_location("statistics_core_frozen", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


# ---------------------------------------------------------------- checks
def checks(W, CE, CI, OUT, chk):
    W, CE, CI, OUT = map(Path, (W, CE, CI, OUT))
    MB = CE / "studies/mbpp"
    st = load_stats(MB / "statistics_core.py")

    def block(name, fn):
        try:
            fn()
        except Exception as exc:  # a broken block must surface, never pass silently
            chk(name, f"{name}: block completed", f"{type(exc).__name__}: {exc}", "completed")

    # ------------------------------------------------ MBPP+ records (original Mistral generator)
    truth = json.loads((MB / "data/truth.json").read_text(encoding="utf-8"))   # insertion order = frozen task order
    recs = json.loads((MB / "data/score_records.json").read_text(encoding="utf-8"))
    R = {(r["judge"], r["task_id"], r["template"], r["kind"], r["k"]): r for r in recs}
    partial = [t for t, z in truth.items() if 1 <= z <= 7]
    PROT = ("same_engine_immediate", "corrected_RTS_v2")

    def margins(j, t, tpl, prot, ro="bare"):
        out = []
        for k in range(9):
            r = R.get((j, t, tpl, prot, k))
            out.append(r["scores"][ro + "_margin"] if r and r["status"] == "ok" else None)
        return out

    def B1():
        s = "B.1 MBPP+ design"
        zc = collections.Counter(truth.values())
        chk(s, "B.1 276 candidates", len(truth), 276)
        chk(s, "B.1 144 with z=0", zc[0], 144)
        chk(s, "B.1 33 with 1<=z<=7", len(partial), 33)
        chk(s, "B.1 99 with z=8", zc[8], 99)
        chk(s, "B.1 partial yield 11.96%", 100 * len(partial) / 276, 11.96, H2)
        lo, hi = wilson(len(partial), 276)
        chk(s, "B.1 Wilson 8.64%", 100 * lo, 8.64, H2)
        chk(s, "B.1 Wilson 16.32%", 100 * hi, 16.32, H2)
        a = CI / "mbpp_plus_original/stage_a/stage_a"
        rr = json.loads((CI / "mbpp_plus_original/stage_a/stage_a/reference_review_summary.json").read_text())
        chk(s, "B.1 executable reference pool 307", rr["tasks"], 307)
        sd = json.loads((a / "source_decisions.json").read_text())
        chk(s, "B.1 301 proposed main tasks", sd["starting_pool_approved"], 301)
        chk(s, "B.1 six development tasks", sd["development_tasks"], 6)
        chk(s, "B.1 twelve early exclusions", sd["prior_exclusions"], 12)
        chk(s, "B.1 13 further exclusions", len(sd["additional_exclusions"]), 13)
        chk(s, "B.1 276 retained", sd["main_draft_tasks"], 276)
        chk(s, "B.1 clarified tasks 69/237/310/576", sorted(c["task_id"] for c in sd["clarifications"]),
            sorted(["Mbpp/69", "Mbpp/237", "Mbpp/310", "Mbpp/576"]))
        chk(s, "B.1 MBPP+ v0.2.0 source SHA-256 begins b54e76275524", json.loads((a / "source_split_counts.json").read_text())["raw_source_sha256"][:12], "b54e76275524")
        chk(s, "B.1 EvalPlus source commit e5d0ed0bab96 recorded in the Stage A scientific config", "e5d0ed0bab96" in (a / "scientific_config.json").read_text(), True)
        dev = json.loads((a / "development_exclusions.json").read_text())["task_ids"]
        chk(s, "B.1 development IDs 410,4,763,222,568,425", dev, ["Mbpp/410", "Mbpp/4", "Mbpp/763", "Mbpp/222", "Mbpp/568", "Mbpp/425"])
        sp = json.loads((a / "source_split_counts.json").read_text())["counts"]
        chk(s, "B.1 split 173/75/25/3", [sp["test"], sp["training"], sp["validation"], sp["prompting"]], [173, 75, 25, 3])
        b = json.loads((CI / "mbpp_plus_original/stage_b/data/candidate_truth_bindings.json").read_text())["bindings"]
        chk(s, "B.1 Stage B bindings agree with released truth.json", {x["task_id"]: int(x["z"]) for x in b} == {k: int(v) for k, v in truth.items()}, True)
    block("B.1", B1)

    # ---- Table 11 / B.2 primary (independent metrics; original bootstrap/McNemar/Holm)
    def T11():
        s = "T11 / B.2 MBPP+ primary [metrics independent; CIs/p original stats code]"
        exp = {("qwen", "accuracy"): (52.86, 65.66, 12.79, (2.25, 24.24), .1012),
               ("qwen", "FSRR"): (48.48, 27.27, -21.21, (-41.99, 0.63), .2769),
               ("qwen", "oracle_errors"): (0.758, 1.545, 0.788, (0.341, 1.206), .0066),
               ("mistral", "accuracy"): (39.73, 51.85, 12.12, (5.61, 19.60), .0085),
               ("mistral", "FSRR"): (0.00, 0.00, 0.00, None, 1.000),
               ("mistral", "oracle_errors"): (2.515, 2.485, -0.030, None, None)}
        key = {"accuracy": "acc", "FSRR": "fs", "oracle_errors": "estar"}
        res, extra = [], {}
        for j in ("qwen", "mistral"):
            for met in ("accuracy", "FSRR", "oracle_errors"):
                im, rt, d, g, l = [], [], [], 0, 0
                for t in partial:
                    a, b = curve(margins(j, t, "original", PROT[0]), truth[t]), curve(margins(j, t, "original", PROT[1]), truth[t])
                    if a is None or b is None:
                        continue
                    x, y = a[key[met]], b[key[met]]
                    im.append(x); rt.append(y); d.append(y - x)
                    g += int(y - x == 1); l += int(y - x == -1)
                r = st.paired_bootstrap(d)
                if met == "FSRR":
                    r["p"] = st.mcnemar(g, l)
                res.append(r)
                extra[(j, met)] = (im, rt, d, g, l, r)
        for r, p in zip(res, st.holm([r["p"] for r in res])):
            r["Holm"] = p
        for (j, met), (im, rt, d, g, l, r) in list(extra.items()):
            e = exp[(j, met)]
            sc = 100 if met != "oracle_errors" else 1
            tol = H2 if met != "oracle_errors" else H3
            lab = f"T11 {j} {met}"
            chk(s, f"{lab} complete pairs 33", len(d), 33)
            chk(s, f"{lab} immediate {e[0]}", sc * np.mean(im), e[0], tol)
            chk(s, f"{lab} RTS {e[1]}", sc * np.mean(rt), e[1], tol)
            chk(s, f"{lab} delta {e[2]}", sc * np.mean(d), e[2], tol)
            if e[3]:
                chk(s, f"{lab} CI low {e[3][0]}", sc * r["CI95"][0], e[3][0], tol)
                chk(s, f"{lab} CI high {e[3][1]}", sc * r["CI95"][1], e[3][1], tol)
            else:
                chk(s, f"{lab} CI is NA", r.get("CI95"), None)
            if e[4] is None:
                chk(s, f"{lab} Holm p NA", r["p"], None)
            else:
                chk(s, f"{lab} Holm p {e[4]}", r["Holm"], e[4], H4 if e[4] < .1 else H3 * 10 if e[4] == 1 else H4)
            if met == "FSRR":
                extra[(j, "gl")] = (g, l, r["p"])
            if met == "oracle_errors":
                extra[(j, "tot")] = (sum(im), sum(rt), r)
        g, l, p = extra[("qwen", "gl")]
        chk(s, "B.2 Qwen FSRR 3 gains", g, 3); chk(s, "B.2 Qwen FSRR 10 losses", l, 10)
        chk(s, "B.2 Qwen FSRR exact p 0.092285 (unadjusted)", p, 0.092285, 5e-7)
        g, l, p = extra[("mistral", "gl")]
        chk(s, "B.2 Mistral FSRR no discordant pairs", g + l, 0); chk(s, "B.2 Mistral FSRR exact p = 1", p, 1.0)
        a, b, _ = extra[("qwen", "tot")]
        chk(s, "B.2 Qwen oracle error total 25 -> 51", [a, b], [25, 51])
        a, b, r = extra[("mistral", "tot")]
        chk(s, "B.2 Mistral oracle error total 83 -> 82", [a, b], [83, 82])
        chk(s, "B.2 Mistral oracle: 3,666 of 9,999 zero-SE bootstrap draws", r.get("degenerate_draws"), 3666)
        for j, e in (("qwen", (0, 4)), ("mistral", (0, 0))):
            a9 = [sum(curve(margins(j, t, "original", p), truth[t])["all9"] for t in partial) for p in PROT]
            chk(s, f"B.2 {j} direct all-nine on partial {e[0]}/33 -> {e[1]}/33", a9, list(e))
        # Section 5.4: all ten FSRR losses involve strict inversions (post hoc)
        inv = 0
        for t in partial:
            a, b = curve(margins("qwen", t, "original", PROT[0]), truth[t]), curve(margins("qwen", t, "original", PROT[1]), truth[t])
            if a["fs"] == 1 and b["fs"] == 0:
                inv += int(b["gap"] < 0)
        chk(s, "5.4 all ten Qwen FSRR losses are strict inversions (RTS gap < 0)", inv, 10)
        # Table 9 Mistral column
        chk("T9 / T43 Mistral generator", "T9 Mistral complete partial pairs 33", len(extra[("qwen", "accuracy")][2]), 33)
        for met, e, sc, tol in (("accuracy", 12.8, 100, H1), ("FSRR", -21.2, 100, H1), ("oracle_errors", .788, 1, H3)):
            chk("T9 / T43 Mistral generator", f"T9 Mistral {met} {e}", sc * np.mean(extra[("qwen", met)][2]), e, tol)
        chk("T9 / T43 Mistral generator", "T9 Mistral E* Holm p .0066", res[2]["Holm"], .0066, H4)
        for met, e, tol in (("accuracy", (52.86, 65.66), H2), ("FSRR", (48.48, 27.27), H2)):
            im, rt = extra[("qwen", met)][:2]
            chk("T43 Mistral generator", f"T43 Mistral {met} imm/RTS {e}", [round(100 * np.mean(im), 2), round(100 * np.mean(rt), 2)], list(e))
    block("T11", T11)

    # ---- Table 12 descriptive contrasts
    def T12():
        s = "T12 MBPP+ descriptive contrasts (33 partial)"
        exp = [("qwen", "original", "bare", 12.79, -21.21, .788), ("qwen", "original", "union", 12.79, -21.21, .788),
               ("qwen", "explicit", "bare", 4.71, -42.42, .970), ("qwen", "explicit", "union", 4.71, -42.42, .939),
               ("mistral", "original", "bare", 12.12, 0.0, -.030), ("mistral", "original", "union", 3.37, 0.0, -.030),
               ("mistral", "explicit", "bare", 2.02, -6.06, .182), ("mistral", "explicit", "union", 3.03, -6.06, .182)]
        for j, tpl, ro, ea, ef, eo in exp:
            da, df, do = [], [], []
            for t in partial:
                a, b = curve(margins(j, t, tpl, PROT[0], ro), truth[t]), curve(margins(j, t, tpl, PROT[1], ro), truth[t])
                if a is None or b is None:
                    continue
                da.append(b["acc"] - a["acc"]); df.append(b["fs"] - a["fs"]); do.append(b["estar"] - a["estar"])
            lab = f"T12 {j} {tpl} {ro}"
            chk(s, f"{lab} n=33", len(da), 33)
            chk(s, f"{lab} dAcc {ea}", 100 * np.mean(da), ea, H2)
            chk(s, f"{lab} dFSRR {ef}", 100 * np.mean(df), ef, H2)
            chk(s, f"{lab} dOracle {eo}", np.mean(do), eo, H3)
    block("T12", T12)

    # ---- Table 13 secondary interactions
    def T13():
        s = "T13 MBPP+ secondary interactions [metrics independent; CIs/p original stats code]"
        key = {"accuracy": "acc", "FSRR": "fs", "oracle_errors": "estar"}
        res = []
        for kind in ("template", "judge"):
            for met in ("accuracy", "FSRR", "oracle_errors"):
                vals = []
                for t in partial:
                    cell = {}
                    for j in ("qwen", "mistral"):
                        for tpl in ("original", "explicit"):
                            a, b = curve(margins(j, t, tpl, PROT[0]), truth[t]), curve(margins(j, t, tpl, PROT[1]), truth[t])
                            cell[j, tpl] = None if a is None or b is None else b[key[met]] - a[key[met]]
                    if None in cell.values():
                        continue
                    vals.append(sum(cell[j, "explicit"] - cell[j, "original"] for j in ("qwen", "mistral")) / 2 if kind == "template"
                                else sum(cell["mistral", t2] - cell["qwen", t2] for t2 in ("original", "explicit")) / 2)
                r = st.paired_bootstrap(vals)
                r.update(kind=kind, met=met, n=len(vals))
                res.append(r)
        for r, p in zip(res, st.holm([r["p"] for r in res])):
            r["Holm"] = p
        exp = {("template", "accuracy"): (-9.09, -14.85, -2.81, .0196), ("template", "FSRR"): (-13.64, -26.16, 0.64, .1485),
               ("template", "oracle_errors"): (.197, -.086, .433, .2638), ("judge", "accuracy"): (-1.68, -12.54, 6.81, .7234),
               ("judge", "FSRR"): (28.79, 12.94, 42.60, .0025), ("judge", "oracle_errors"): (-.803, -1.208, -.483, .0012)}
        for r in res:
            e = exp[(r["kind"], r["met"])]
            sc, tol = (1, H3) if r["met"] == "oracle_errors" else (100, H2)
            lab = f"T13 {r['kind']} {r['met']}"
            chk(s, f"{lab} n=33", r["n"], 33)
            chk(s, f"{lab} difference {e[0]}", sc * r["estimate"], e[0], tol)
            chk(s, f"{lab} CI low {e[1]}", sc * r["CI95"][0], e[1], tol)
            chk(s, f"{lab} CI high {e[2]}", sc * r["CI95"][1], e[2], tol)
            chk(s, f"{lab} Holm p {e[3]}", r["Holm"], e[3], H4)
    block("T13", T13)

    # ---- Table 14 all-task population and B.2 completeness
    def T14():
        s = "T14 / B.2 all-task population, bare"
        exp = {("qwen", "original", PROT[0]): (276, 70.81, 70.81, 70.81, 25.36, 25.36, 25.36),
               ("qwen", "original", PROT[1]): (272, 73.82, 73.63, 74.03, 40.81, 40.22, 40.94),
               ("qwen", "explicit", PROT[0]): (276, 72.99, 72.99, 72.99, 38.04, 38.04, 38.04),
               ("qwen", "explicit", PROT[1]): (274, 75.63, 75.68, 75.81, 48.54, 48.19, 48.91),
               ("mistral", "original", PROT[0]): (276, 42.59, 42.59, 42.59, 7.25, 7.25, 7.25),
               ("mistral", "original", PROT[1]): (276, 47.42, 47.42, 47.42, 34.42, 34.42, 34.42),
               ("mistral", "explicit", PROT[0]): (276, 49.24, 49.24, 49.24, 33.33, 33.33, 33.33),
               ("mistral", "explicit", PROT[1]): (276, 49.56, 49.56, 49.56, 31.52, 31.52, 31.52)}
        for (j, tpl, p), e in exp.items():
            comp, kc, miss, a9, a9_hi = [], 0, 0, 0, 0
            for t, z in truth.items():
                m = margins(j, t, tpl, p)
                c = curve(m, z)
                k_, mi = known_correct(m, z)
                kc += k_; miss += mi
                if c:
                    comp.append(c); a9 += c["all9"]; a9_hi += c["all9"]
                else:
                    a9_hi += int(k_ + mi == 9)  # missing verdicts could all be correct only if no observed verdict is wrong
            lab = f"T14 {j} {tpl} {'Imm' if p == PROT[0] else 'RTS'}"
            chk(s, f"{lab} n {e[0]}", len(comp), e[0])
            chk(s, f"{lab} acc {e[1]}", 100 * np.mean([c["acc"] for c in comp]), e[1], H2)
            chk(s, f"{lab} acc bound low {e[2]}", 100 * kc / (276 * 9), e[2], H2)
            chk(s, f"{lab} acc bound high {e[3]}", 100 * (kc + miss) / (276 * 9), e[3], H2)
            chk(s, f"{lab} all-nine {e[4]}", 100 * np.mean([c["all9"] for c in comp]), e[4], H2)
            chk(s, f"{lab} all-nine bound low {e[5]}", 100 * a9 / 276, e[5], H2)
            chk(s, f"{lab} all-nine bound high {e[6]}", 100 * a9_hi / 276, e[6], H2)
        cnt = collections.Counter((r["judge"], r["template"], r["kind"], r["status"]) for r in recs)
        cr = json.loads((MB / "data/count_records.json").read_text(encoding="utf-8"))
        nfail = sum(v for k, v in cnt.items() if k[3] != "ok")
        chk(s, "B.2 20,976 planned conditions", len(recs) + len(cr), 20976)
        chk(s, "B.2 20,876 successful", len(recs) - nfail + sum(1 for x in cr if x["parsed"]), 20876)
        chk(s, "B.2 13 Qwen RTS token-cap failures", nfail, 13)
        chk(s, "B.2 10 original / 3 explicit", [cnt[("qwen", "original", PROT[1], "terminal_protocol_failure")],
                                                 cnt[("qwen", "explicit", PROT[1], "terminal_protocol_failure")]], [10, 3])
        reasons = collections.Counter(r.get("reason") for r in recs if r["status"] != "ok")
        chk(s, "B.2 failure reason is the token cap", sorted(reasons), sorted(reasons) if all("cap" in str(x) for x in reasons) else "cap", )
        chk(s, "B.2 87 count parsing failures", sum(1 for x in cr if not x["parsed"]), 87)
    block("T14", T14)

    # ---- Table 15 / B.3 count-then-compare
    def T15():
        s = "T15 / B.3 count-then-compare"
        cr = json.loads((MB / "data/count_records.json").read_text(encoding="utf-8"))
        chk(s, "B.3 1,104 requests", len(cr), 1104)
        chk(s, "B.3 1,017 parse", sum(x["parsed"] for x in cr), 1017)
        fr = collections.Counter(x["failure_reason"] for x in cr if not x["parsed"])
        chk(s, "B.3 73 not exact terminal integers", fr["count_not_exact_terminal_integer"], 73)
        chk(s, "B.3 12 missing or multiple markers", fr["count_marker_missing_or_multiple"], 12)
        chk(s, "B.3 2 natural-EOS/cap failures", fr["count_not_natural_EOS_or_capped"], 2)
        exp = {("all", "qwen", "original"): ("260/276", 5.80, 62.69, 59.06, 79.74, 75.12), ("all", "qwen", "explicit"): ("261/276", 5.43, 52.87, 50.00, 75.95, 71.82),
               ("all", "mistral", "original"): ("240/276", 13.04, 16.67, 14.49, 55.79, 48.51), ("all", "mistral", "explicit"): ("256/276", 7.25, 12.50, 11.59, 55.21, 51.21),
               ("partial", "qwen", "original"): ("29/33", 12.12, 20.69, 18.18, 67.43, 59.26), ("partial", "qwen", "explicit"): ("30/33", 9.09, 10.00, 9.09, 66.67, 60.61),
               ("partial", "mistral", "original"): ("29/33", 12.12, 10.34, 9.09, 65.52, 57.58), ("partial", "mistral", "explicit"): ("33/33", 0.00, 24.24, 24.24, 73.06, 73.06)}
        for (pop, j, tpl), e in exp.items():
            rows = [x for x in cr if x["judge"] == j and x["template"] == tpl and (pop == "all" or 1 <= truth[x["task_id"]] <= 7)]
            n = len(rows); ps = [x for x in rows if x["parsed"]]
            em = [int(x["predicted_count"] == truth[x["task_id"]]) for x in ps]
            acc = [sum((x["predicted_count"] >= k) == (truth[x["task_id"]] >= k) for k in range(9)) / 9 for x in ps]
            lab = f"T15 {pop} {j} {tpl}"
            chk(s, f"{lab} parsed {e[0]}", f"{len(ps)}/{n}", e[0])
            chk(s, f"{lab} fail {e[1]}", 100 * (n - len(ps)) / n, e[1], H2)
            chk(s, f"{lab} EM {e[2]}", 100 * np.mean(em), e[2], H2)
            chk(s, f"{lab} EM yield {e[3]}", 100 * sum(em) / n, e[3], H2)
            chk(s, f"{lab} Acc {e[4]}", 100 * np.mean(acc), e[4], H2)
            chk(s, f"{lab} Acc yield {e[5]}", 100 * sum(acc) / n, e[5], H2)
            chk(s, f"{lab} EM equals direct all-nine", em, [int(all((x["predicted_count"] >= k) == (truth[x["task_id"]] >= k) for k in range(9))) for x in ps])
    block("T15", T15)

    # ---- Table 16 observed RTS behaviour; Table 17 / B.4 requests
    def T16_17():
        s = "T16 observed RTS behaviour"
        exp = {("qwen", "original"): (2484, 2474, 2474, 0), ("qwen", "explicit"): (2484, 2481, 2481, 0),
               ("mistral", "original"): (2484, 2484, 0, 2484), ("mistral", "explicit"): (2484, 2484, 0, 2484)}
        for (j, tpl), e in exp.items():
            rows = [r for r in recs if r["judge"] == j and r["template"] == tpl and r["kind"] == PROT[1]]
            ok = [r for r in rows if r["status"] == "ok"]
            got = (len(rows), len(ok), sum(r["rts"]["visible_prefix"] for r in ok), sum(r["rts"]["marker_only"] for r in ok))
            chk(s, f"T16 {j} {tpl} planned/valid/visible/marker-only {e}", list(got), list(e))
        chk(s, "B.4 all 4,968 Mistral RTS outputs marker-only", sum(r["rts"]["marker_only"] for r in recs if r["judge"] == "mistral" and r["kind"] == PROT[1] and r["status"] == "ok"), 4968)
        chk(s, "B.4 all 4,955 scoreable Qwen traces have visible prefixes", sum(r["rts"]["visible_prefix"] for r in recs if r["judge"] == "qwen" and r["kind"] == PROT[1] and r["status"] == "ok"), 4955)
        chk(s, "B.4 9,936 RTS generation requests", sum(1 for r in recs if r["kind"] == PROT[1]), 9936)
        s = "T17 / B.4 count requests (RTS token/second rows not in released records)"
        cr = json.loads((MB / "data/count_records.json").read_text(encoding="utf-8"))
        exp = {("mistral", "explicit"): (276, 75898, 201.0, 727.5, 1036.5, 0, 699.3), ("mistral", "original"): (276, 70919, 179.0, 584.8, 1059.0, 1, 658.9),
               ("qwen", "explicit"): (276, 130986, 417.0, 909.8, 1302.2, 1, 2275.0), ("qwen", "original"): (276, 126844, 429.5, 880.8, 1190.0, 0, 2200.3)}
        for (j, tpl), e in exp.items():
            rows = [x for x in cr if x["judge"] == j and x["template"] == tpl]
            tok = np.array([x["generated_tokens"] for x in rows], float)
            lab = f"T17 {j} Count {tpl}"
            chk(s, f"{lab} n {e[0]}", len(rows), e[0])
            chk(s, f"{lab} tokens {e[1]}", int(tok.sum()), e[1])
            chk(s, f"{lab} median {e[2]}", float(np.median(tok)), e[2], H1)
            chk(s, f"{lab} p95 {e[3]}", float(np.percentile(tok, 95)), e[3], H1)
            chk(s, f"{lab} p99 {e[4]}", float(np.percentile(tok, 99)), e[4], H1)
            chk(s, f"{lab} capped {e[5]} (tokens >= 8192)", int((tok >= 8192).sum()), e[5])
            chk(s, f"{lab} seconds {e[6]}", sum(x["elapsed_seconds"] for x in rows), e[6], H1)
        for (j, tpl), e in {("qwen", "original"): 10, ("qwen", "explicit"): 3, ("mistral", "original"): 0, ("mistral", "explicit"): 0}.items():
            rows = [r for r in recs if r["judge"] == j and r["template"] == tpl and r["kind"] == PROT[1]]
            chk(s, f"T17 {j} RTS {tpl} n 2484", len(rows), 2484)
            chk(s, f"T17 {j} RTS {tpl} capped {e}", sum(r["status"] != "ok" for r in rows), e)
        tq = sum(x["generated_tokens"] for x in cr if x["judge"] == "qwen")
        tm = sum(x["generated_tokens"] for x in cr if x["judge"] == "mistral")
        chk(s, "B.4 count tokens 404,647", tq + tm, 404647)
        chk(s, "B.4 count tokens Qwen 257,830", tq, 257830)
        chk(s, "B.4 count tokens Mistral 146,817", tm, 146817)
        chk(s, "B.4 count seconds Qwen 4,475.22", sum(x["elapsed_seconds"] for x in cr if x["judge"] == "qwen"), 4475.22, H2)
        chk(s, "B.4 count seconds Mistral 1,358.27", sum(x["elapsed_seconds"] for x in cr if x["judge"] == "mistral"), 1358.27, H2)
    block("T16-T17", T16_17)

    # ------------------------------------------------ second generator (Llama-3.1-8B), Table 9 / 43, G.5
    def G5():
        s = "T9 / T43 / G.5 Llama generator [metrics independent; CIs/p original stats code]"
        SG = W / "artifacts/arr_second_generator"
        st2 = load_stats(SG / "package/statistics_core.py")
        b = json.loads((SG / "package/data/candidate_truth_bindings.json").read_text())["bindings"]
        tz = {x["task_id"]: int(x["z"]) for x in b}
        D = json.loads((SG / "derived/score_records.json").read_text())["records"]
        DR = {(r["task_id"], r["kind"], r["k"]): r for r in D if r["judge"] == "qwen" and r["template"] == "original"}

        def lm(t, p):
            return [DR[(t, p, k)]["scores"]["bare_margin"] if (t, p, k) in DR and DR[(t, p, k)]["status"] == "ok" else None for k in range(9)]
        zc = collections.Counter(tz.values())
        lp = [t for t, z in tz.items() if 1 <= z <= 7]
        chk(s, "G.5 276 tasks", len(tz), 276)
        chk(s, "G.5 81 pass zero", zc[0], 81)
        chk(s, "G.5 28 pass one to seven", len(lp), 28)
        chk(s, "G.5 167 pass all eight", zc[8], 167)
        chk(s, "G.5 partial yield 10.1%", 100 * len(lp) / 276, 10.1, H1)
        lo, hi = wilson(len(lp), 276)
        chk(s, "G.5 Wilson 7.1", 100 * lo, 7.1, H1); chk(s, "G.5 Wilson 14.3", 100 * hi, 14.3, H1)
        lo, hi = wilson(len(partial), 276)
        chk(s, "G.5 original yield 12.0%", 100 * len(partial) / 276, 12.0, H1)
        chk(s, "G.5 original Wilson 8.6", 100 * lo, 8.6, H1); chk(s, "G.5 original Wilson 16.3", 100 * hi, 16.3, H1)
        chk(s, "G.5 / 5.4 14 tasks partial for both generators", len(set(lp) & set(partial)), 14)
        bo = json.loads((CI / "mbpp_plus_original/stage_b/data/candidate_truth_bindings.json").read_text())["bindings"]
        chk(s, "G.5 same 276 task IDs as the original", sorted(tz) == sorted(x["task_id"] for x in bo), True)
        hr = json.loads((SG / "harness_regression_result.json").read_text())
        chk(s, "G.5 harness reproduces 2,208 baseline test outcomes (276 tasks x 8, exact)", hr["exact_matches"] * 8 if not hr["mismatches"] else -1, 2208)
        st_ = collections.Counter((r["kind"], r["status"]) for r in D)
        chk(s, "G.5 4,968 planned judging conditions", len(D), 4968)
        chk(s, "G.5 2,484 immediate valid", st_[("same_engine_immediate", "ok")], 2484)
        chk(s, "G.5 2,464 RTS valid", st_[("corrected_RTS_v2", "ok")], 2464)
        fails = [r for r in D if r["status"] != "ok"]
        chk(s, "G.5 20 RTS terminal failures", len(fails), 20)
        ft = {r["task_id"] for r in fails}
        chk(s, "G.5 failures affect seven tasks", len(ft), 7)
        chk(s, "G.5 including one partial task", sum(1 <= tz[t] <= 7 for t in ft), 1)
        chk(s, "G.5 no valid new RTS trace is marker-only", sum(bool(r.get("rts", {}).get("marker_only")) for r in D if r["status"] == "ok" and r["kind"] == "corrected_RTS_v2"), 0)
        key = {"accuracy": "acc", "FSRR": "fs", "oracle_errors": "estar"}
        res = {}
        for met in ("accuracy", "FSRR", "oracle_errors"):
            im, rt, d, g, l, lo_b, hi_b = [], [], [], 0, 0, 0.0, 0.0
            for t in tz:
                z = tz[t]
                if not 1 <= z <= 7:
                    continue
                ma, mb = lm(t, "same_engine_immediate"), lm(t, "corrected_RTS_v2")
                a, c = curve(ma, z), curve(mb, z)
                # identification bounds (independent): missing verdicts / metrics take extreme values
                def bnd(m, cv):
                    if met == "accuracy":
                        k_, mi = known_correct(m, z)
                        return k_ / 9, (k_ + mi) / 9
                    if cv is not None:
                        return cv[key[met]], cv[key[met]]
                    return (0, min(z + 1, 8 - z)) if met == "oracle_errors" else (0, 1)
                A, B = bnd(ma, a), bnd(mb, c)
                lo_b += B[0] - A[1]; hi_b += B[1] - A[0]
                if a is None or c is None:
                    continue
                im.append(a[key[met]]); rt.append(c[key[met]]); d.append(c[key[met]] - a[key[met]])
                g += int(d[-1] == 1); l += int(d[-1] == -1)
            r = st2.paired_bootstrap(d)
            if met == "FSRR":
                r["p"] = st2.mcnemar(g, l)
            loo = [np.mean(d[:i] + d[i + 1:]) for i in range(len(d))]
            res[met] = (im, rt, d, r, lo_b / len(lp), hi_b / len(lp), loo, g, l)
        for met, p in zip(res, st2.holm([res[m][3]["p"] for m in res])):
            res[met][3]["Holm"] = p
        exp = {"accuracy": (58.44, 65.02, 6.58, -6.55, 18.79, .6058, 6.6, (7.1, 7.5)), "FSRR": (29.63, 22.22, -7.41, -35.52, 20.29, .7744, -7.4, (-7.1, -3.6)),
               "oracle_errors": (1.148, 1.889, .741, .240, 1.260, .0252, .741, (.61, .75))}
        for met, e in exp.items():
            im, rt, d, r, blo, bhi, loo, g, l = res[met]
            sc, tol, tol9 = (1, H3, H3) if met == "oracle_errors" else (100, H2, H1)
            lab = f"T43 Llama {met}"
            chk(s, f"{lab} complete pairs 27", len(d), 27)
            chk(s, f"{lab} immediate {e[0]}", sc * np.mean(im), e[0], tol)
            chk(s, f"{lab} RTS {e[1]}", sc * np.mean(rt), e[1], tol)
            chk(s, f"{lab} delta {e[2]}", sc * np.mean(d), e[2], tol)
            chk(s, f"{lab} CI low {e[3]}", sc * r["CI95"][0], e[3], tol)
            chk(s, f"{lab} CI high {e[4]}", sc * r["CI95"][1], e[4], tol)
            chk(s, f"{lab} Holm p {e[5]} (three-test family)", r["Holm"], e[5], H4)
            chk(s, f"T9 Llama {met} {e[6]}", sc * np.mean(d), e[6], tol9)
            btol = H1 if met != "oracle_errors" else 0.005
            chk(s, f"G.5 {met} identification bound low {e[7][0]}", sc * blo, e[7][0], btol)
            chk(s, f"G.5 {met} identification bound high {e[7][1]}", sc * bhi, e[7][1], btol)
            chk(s, f"G.5 {met} leave-one-out preserves sign", all(np.sign(x) == np.sign(np.mean(d)) for x in loo), True)
        chk(s, "T9 Llama complete partial pairs 27", len(res["accuracy"][2]), 27)
        chk(s, "T9 Llama E* Holm p .0252", res["oracle_errors"][3]["Holm"], .0252, H4)
        chk(s, "G.5 Llama FSRR discordant gains/losses 5/7 (supporting; not stated in Draft 3)", [res["FSRR"][7], res["FSRR"][8]], [5, 7])
        # cross-check against the regenerated frozen-analysis output
        rj = json.loads((OUT / "2d/results.json").read_text())["primary_three_test_family"]
        for i, met in enumerate(("accuracy", "FSRR", "oracle_errors")):
            chk(s, f"G.5 {met} independent estimate equals regenerated frozen analysis", np.mean(res[met][2]), rj[i]["estimate"], 1e-12)
    block("G.5", G5)

    # ------------------------------------------------ HumanEval+ five-model panel (Table 38, F.1)
    lg = pd.read_csv(CE / "studies/legacy/data/threshold_scores.csv", low_memory=False)
    code = lg[lg.study == "CODE"]

    def curves_from(df):
        out = {}
        for key, g in df.groupby(["model", "template", "artifact_id"]):
            g = g.sort_values("threshold")
            m = [float(x) if str(x) not in ("", "nan") else None for x in g.semantic_margin] if len(g) == 9 else None
            out[key] = (m, int(g.latent_z.iloc[0]))
        return out

    def T38():
        s = "T38 / F.1 five-model HumanEval+ panel (bare, two-stage scorer)"
        v = code[(code.version == "two_stage_32k_shared_prefix_scorer") & (code.split == "main") & (code.score_representation == "bare")]
        cv = curves_from(v)
        names = {"Qwen/Qwen2.5-14B-Instruct": "Qwen2.5-14B", "meta-llama/Llama-3.1-8B-Instruct": "Llama-3.1-8B",
                 "mistralai/Mistral-7B-Instruct-v0.3": "Mistral-7B-v0.3", "google/gemma-2-9b-it": "Gemma-2-9B", "Qwen/Qwen3-30B-A3B-Thinking-2507": "Qwen3-30B-A3B"}
        exp = {"Qwen2.5-14B": ((8, 8), (16, 13)), "Llama-3.1-8B": ((0, 0), (10, 6)), "Mistral-7B-v0.3": ((0, 0), (5, 3)),
               "Gemma-2-9B": ((3, 1), (7, 3)), "Qwen3-30B-A3B": ((21, 21), (22, 21))}
        for mid, nm in names.items():
            for tpl, e in zip(("original", "explicit"), exp[nm]):
                cs = [curve(m, z) for (mm, t, task), (m, z) in cv.items() if mm == mid and t == tpl and 1 <= z <= 7 and m is not None]
                cs = [c for c in cs if c]
                chk(s, f"T38 {nm} {tpl} complete partial curves 23", len(cs), 23)
                chk(s, f"T38 {nm} {tpl} TRR {e[0]}/23", sum(c["tr"] for c in cs), e[0])
                chk(s, f"T38 {nm} {tpl} FSRR {e[1]}/23", sum(c["fs"] for c in cs), e[1])
        main = code[code.split == "main"]
        tasks = main.artifact_id.unique()
        chk(s, "F.1 80 main tasks", len(tasks), 80)
        z = main.groupby("artifact_id").latent_z.first()
        chk(s, "F.1 54 nontrivial candidates (z=0..7)", int((z <= 7).sum()), 54)
        chk(s, "F.1 23 partially correct (z=1..7)", int(((z >= 1) & (z <= 7)).sum()), 23)
        q3 = code[(code.model == "Qwen/Qwen3-30B-A3B-Thinking-2507") & (code.score_representation == "bare")]
        two = q3[q3.version == "two_stage_32k_shared_prefix_scorer"]
        old = q3[q3.version == "original_8k_shared_prefix_scorer"]
        chk(s, "F.1 initial truncations: 60 main + 2 smoke prefixes",
            [int(((old.completion_status == "original_8k_reasoning_truncated") & (old.split == "main")).sum()),
             int(((old.completion_status == "original_8k_reasoning_truncated") & (old.split == "smoke")).sum())], [60, 2])
        chk(s, "F.1 1,432 initial completed contexts", int((old.completion_status == "complete").sum()), 1432)
        fail = two[two.completion_status != "complete"]
        chk(s, "F.1 continuations reach boundary 58/60 main, 1/2 smoke",
            [60 - int((fail.split == "main").sum()), 2 - int((fail.split == "smoke").sum())], [58, 1])
        chk(s, "F.1 remaining failures HumanEval/116 k=7, /142 k=3, smoke /119 k=3 (original)",
            sorted((r.artifact_id, int(r.threshold), r.template) for r in fail.itertuples()),
            sorted([("HumanEval/116", 7, "original"), ("HumanEval/142", 3, "original"), ("HumanEval/119", 3, "original")]))
        fm = code[(code.version == "two_stage_32k_shared_prefix_scorer") & (code.split == "main")]
        chk(s, "F.1 7,200 planned main contexts", len(fm[fm.score_representation == "bare"]), 7200)
        chk(s, "F.1 7,198 valid contexts", int((fm[fm.score_representation == "bare"].completion_status == "complete").sum()), 7198)
        chk(s, "F.1 14,396 logical bare/union records", int((fm.completion_status == "complete").sum()), 14396)
    block("T38", T38)

    # ------------------------------------------------ code v2 controls (F.2, HumanEval+ 9/23 -> 2/23)
    def F2():
        s = "F.2 / 5.4 same-engine code protocol v2"
        sc = jsonl(CE / "studies/code_controls/data/all_scores.jsonl")
        df = pd.DataFrame(sc)
        df["k"] = df.k.astype(int); df["z"] = df.z.astype(int); df["margin"] = pd.to_numeric(df.margin, errors="coerce")

        def cvs(exp, var, rep):
            d = df[(df.experiment == exp) & (df.variant == var) & (df.representation == rep)]
            out = {}
            for t, g in d.groupby("task_id"):
                m = [None] * 9
                for r in g.itertuples():
                    if r.status == "ok":
                        m[r.k] = r.margin
                out[t] = (m, int(g.z.iloc[0]))
            return out
        I = {v: cvs("I-v2", v, "bare") for v in ("original", "explicit")}
        A = {v: cvs("A-v2", v, "bare") for v in ("original", "explicit")}
        chk(s, "F.2 immediate control completes 1,440 main contexts", int(((df.experiment == "I-v2") & (df.representation == "bare") & (df.status == "ok")).sum()), 1440)
        chk(s, "F.2 RTS completes 1,431/1,440", int(((df.experiment == "A-v2") & (df.representation == "bare") & (df.status == "ok")).sum()), 1431)
        full = sum(curve(m, z) is not None for v in A for m, z in A[v].values())
        chk(s, "F.2 157/160 full template curves", full, 157)
        miss = {v: {t: [k for k in range(9) if m[k] is None] for t, (m, z) in A[v].items() if None in m} for v in A}
        chk(s, "F.2 original truncations HumanEval/17 k=0,1,4,7", miss["original"], {"HumanEval/17": [0, 1, 4, 7]})
        chk(s, "F.2 explicit truncations /149 k=0,1,5,8 and /84 k=7", miss["explicit"], {"HumanEval/149": [0, 1, 5, 8], "HumanEval/84": [7]})
        zz = {t: z for t, (m, z) in I["original"].items()}
        chk(s, "F.2 / F.4 79 tasks: 30 zero-pass, 23 partial, 26 all-pass (original population)",
            [sum(1 for t, z in zz.items() if t != "HumanEval/17" and c) for c in ()] or
            [sum(1 for t, z in zz.items() if t != "HumanEval/17" and z == 0), sum(1 for t, z in zz.items() if 1 <= z <= 7), sum(1 for t, z in zz.items() if z == 8)], [30, 23, 26])
        part = [t for t, z in zz.items() if 1 <= z <= 7]
        chk(s, "F.2 23 partially correct tasks complete under both templates",
            all(curve(*X[v][t]) is not None for X in (I, A) for v in ("original", "explicit") for t in part), True)

        def fsr(X, v, rep="bare"):
            Y = X[v] if rep == "bare" else None
            return sum(curve(*Y[t])["fs"] for t in part)
        fi, fa = fsr(I, "original"), fsr(A, "original")
        chk(s, "5.4 / F.2 HumanEval+ Qwen FSRR original 9/23 -> 2/23", [fi, fa], [9, 2])
        g = sum(1 for t in part if curve(*A["original"][t])["fs"] > curve(*I["original"][t])["fs"])
        l = sum(1 for t in part if curve(*A["original"][t])["fs"] < curve(*I["original"][t])["fs"])
        chk(s, "F.2 eight partial programs lose FSR, one gains", [l, g], [8, 1])
        chk(s, "F.2 paired FSRR -30.43 points", 100 * (fa - fi) / 23, -30.43, H2)
        Iu = {v: cvs("I-v2", v, "whitespace_union") for v in ("original", "explicit")}
        Au = {v: cvs("A-v2", v, "whitespace_union") for v in ("original", "explicit")}
        chk(s, "F.2 union original FSRR 9/23 vs 2/23", [sum(curve(*Iu["original"][t])["fs"] for t in part), sum(curve(*Au["original"][t])["fs"] for t in part)], [9, 2])
        chk(s, "F.2 union explicit FSRR 13/23 vs 4/23", [sum(curve(*Iu["explicit"][t])["fs"] for t in part), sum(curve(*Au["explicit"][t])["fs"] for t in part)], [13, 4])
        chk(s, "F.2 bare explicit FSRR 13/23 vs 5/23", [fsr(I, "explicit"), fsr(A, "explicit")], [13, 5])
        # same-engine immediate vs five-model panel backend (Qwen2.5, bare)
        pan = code[(code.model == "Qwen/Qwen2.5-14B-Instruct") & (code.split == "main") & (code.score_representation == "bare")
                   & (code.version == "two_stage_32k_shared_prefix_scorer")]
        for v, e in (("original", 9), ("explicit", 12)):
            p = {(r.artifact_id, int(r.threshold)): float(r.semantic_margin) >= 0 for r in pan[pan.template == v].itertuples()}
            d = sum(1 for t, (m, z) in I[v].items() for k in range(9) if (m[k] >= 0) != p[(t, k)])
            chk(s, f"F.2 same-engine immediate differs from panel backend on {e}/720 {v} bare verdicts", d, e)
        chk(s, "F.2 panel original FSRR 8/23 vs v2 control 9/23",
            [sum(curve(m, z)["fs"] for (mm, t, task), (m, z) in curves_from(pan).items() if t == "original" and 1 <= z <= 7), fi], [8, 9])
        # count-then-compare control
        cb = jsonl(CE / "studies/code_controls/data/old_B_counts.jsonl")
        chk(s, "F.2 160 attempted counts", len(cb), 160)
        chk(s, "F.2 155 parse", sum(x["status"] == "ok" for x in cb), 155)
        oo = [x for x in cb if x["variant"] == "original"]
        chk(s, "F.2 original count exact match 41/80", f"{sum(x['status'] == 'ok' and str(x['exact_match']) == 'True' for x in oo)}/{len(oo)}", "41/80")
        valid = [x for x in oo if x["status"] == "ok"]
        ex = np.mean([str(x["exact_match"]) == "True" for x in valid])
        panc = curves_from(pan[pan.template == "original"])
        imm = np.mean([curve(*panc[("Qwen/Qwen2.5-14B-Instruct", "original", x["task_id"])])["all9"] for x in valid])
        chk(s, "F.2 78 valid original tasks", len(valid), 78)
        chk(s, "F.2 direct sequence accuracy exceeds five-model immediate control by 24.36 points", 100 * (ex - imm), 24.36, H2)
        pv = [x for x in oo if x["status"] == "ok" and 1 <= int(x["z"]) <= 7]
        chk(s, "F.2 4/23 partially correct counts exact", f"{sum(str(x['exact_match']) == 'True' for x in pv)}/{sum(1 <= int(x['z']) <= 7 for x in oo)}", "4/23")
        pe = [x for x in cb if x["variant"] == "explicit" and x["status"] == "ok" and 1 <= int(x["z"]) <= 7]
        chk(s, "F.2 explicit 5/21 valid partial counts exact", f"{sum(str(x['exact_match']) == 'True' for x in pe)}/{len(pe)}", "5/21")
    block("F.2", F2)

    # ------------------------------------------------ F.3 / Table 39 replication14
    def F3():
        s = "T39 / F.3 independent 14-task HumanEval+ extension"
        R14 = CE / "studies/replication14"
        tr = {x["task_id"]: int(x["z"]) for x in jsonl(R14 / "truth.jsonl")}
        zc = collections.Counter(tr.values())
        chk(s, "F.3 14 tasks", len(tr), 14)
        chk(s, "F.3 seven pass all eight, four pass none", [zc[8], zc[0]], [7, 4])
        chk(s, "F.3 three pass seven, six and three", sorted(z for z in tr.values() if 1 <= z <= 7), [3, 6, 7])
        cv = {}
        for arm in ("I", "A"):
            rows = jsonl(R14 / f"{arm}_scores.jsonl")
            b = [r for r in rows if r["representation"] == "bare"]
            chk(s, f"F.3 {arm} completes 252/252 contexts", sum(r["status"] == "ok" for r in b), 252)
            for r in b:
                cv.setdefault((arm, r["variant"], r["task_id"]), [None] * 9)[int(r["k"])] = float(r["margin"]) if r["status"] == "ok" else None
        part = [t for t, z in tr.items() if 1 <= z <= 7]

        def agg(arm, v, tasks, k0=0):
            c = [curve(cv[(arm, v, t)], tr[t]) for t in tasks]
            corr = sum(sum((cv[(arm, v, t)][k] >= 0) == (k <= tr[t]) for k in range(k0, 9)) for t in tasks)
            return c, corr
        for v, e in (("original", ((8, 15), (1, 0), (25.93,), (-33.33,))), ("explicit", ((16, 15), (2, 0), (-3.70,), (-66.67,)))):
            (ci, ni), (ca, na) = agg("I", v, part), agg("A", v, part)
            chk(s, f"T39 {v} accuracy {e[0][0]}/27 -> {e[0][1]}/27", [ni, na], list(e[0]))
            chk(s, f"T39 {v} FSRR {e[1][0]}/3 -> {e[1][1]}/3", [sum(c["fs"] for c in ci), sum(c["fs"] for c in ca)], list(e[1]))
            chk(s, f"T39 {v} accuracy difference {e[2][0]} pp", 100 * (na - ni) / 27, e[2][0], H2)
            chk(s, f"T39 {v} FSRR difference {e[3][0]} pp", 100 * (sum(c["fs"] for c in ca) - sum(c["fs"] for c in ci)) / 3, e[3][0], H2)
        ci, _ = agg("I", "original", part); ca, _ = agg("A", "original", part)
        chk(s, "F.3 direct all-nine 0/3 both protocols", [sum(c["all9"] for c in ci), sum(c["all9"] for c in ca)], [0, 0])
        chk(s, "F.3 mean TCE 6.333 -> 4.667", [np.mean([c["tce"] for c in ci]), np.mean([c["tce"] for c in ca])], [6.333, 4.667], H3)
        chk(s, "F.3 original k>=1 accuracy 8/24 -> 14/24", [agg("I", "original", part, 1)[1], agg("A", "original", part, 1)[1]], [8, 14])
        chk(s, "F.3 explicit k>=1 accuracy 13/24 -> 12/24", [agg("I", "explicit", part, 1)[1], agg("A", "explicit", part, 1)[1]], [13, 12])

        def fs1(arm, v):
            return sum(int(min(cv[(arm, v, t)][1:tr[t] + 1]) > max(cv[(arm, v, t)][tr[t] + 1:])) for t in part)
        chk(s, "F.3 explicit k>=1 FSRR 2/3 -> 1/3", [fs1("I", "explicit"), fs1("A", "explicit")], [2, 1])
        chk(s, "F.3 all 14 tasks original accuracy 93/126 vs 101/126", [agg("I", "original", list(tr))[1], agg("A", "original", list(tr))[1]], [93, 101])
        nc = [t for t, z in tr.items() if z < 8]
        chk(s, "F.3 seven nonconstant curves", len(nc), 7)
        chk(s, "F.3 nonconstant FSRR 4/7 vs 3/7", [sum(c["fs"] for c in agg("I", "original", nc)[0]), sum(c["fs"] for c in agg("A", "original", nc)[0])], [4, 3])
        sm = pd.read_csv(R14 / "summary.csv")
        for v, met, lo, hi in (("original", "accuracy", 0.00, 55.56), ("original", "FSRR", -100.00, 0.00), ("explicit", "accuracy", -33.33, 33.33), ("explicit", "FSRR", -100.00, 0.00)):
            r = sm[(sm.population.astype(str).str.contains("partial")) & (sm.variant == v) & (sm.representation == "bare") & (sm.k_start == 0) & (sm.metric.str.lower() == met.lower())]
            if len(r) != 1:
                chk(s, f"T39 {v} {met} CI row found [package expected]", len(r), 1)
                continue
            mult = 100 if abs(r.ci_low.iloc[0]) <= 1.0001 and abs(r.ci_high.iloc[0]) <= 1.0001 else 1
            chk(s, f"T39 {v} {met} CI [{lo},{hi}] [package expected]", [round(mult * r.ci_low.iloc[0], 2), round(mult * r.ci_high.iloc[0], 2)], [lo, hi])
    block("F.3", F3)

    # ------------------------------------------------ F.4 / Tables 40-41 calibration
    def F4():
        s = "T40 / T41 / F.4 held-out calibration (recomputed from out-of-fold records)"
        C = CE / "studies/calibration"
        o = pd.read_csv(C / "expected/oof_predictions.csv")
        chk(s, "F.4 4,230 out-of-fold verdicts", len(o), 4230)
        chk(s, "F.4 4,230 = 711x2 original bare + 711x2 original union + 693x2 explicit bare",
            o.groupby(["condition", "protocol"]).size().to_dict(),
            {("explicit_bare", "immediate"): 693, ("explicit_bare", "rts"): 693, ("original_bare", "immediate"): 711,
             ("original_bare", "rts"): 711, ("original_union", "immediate"): 711, ("original_union", "rts"): 711})
        ob = o[o.condition == "original_bare"]
        folds = ob.groupby("fold_id").task_id.nunique().sort_values(ascending=False).tolist()
        chk(s, "F.4 fold sizes 16,16,16,16,15", folds, [16, 16, 16, 16, 15])
        chk(s, "F.4 30 learned cuts (fitted_cuts.csv rows)", len(pd.read_csv(C / "expected/fitted_cuts.csv")), 30)
        # independent re-derivation of predictions from margins and cuts
        okp = all(((o.margin >= o[c + "_cut"]) == o[c + "_pred"].astype(bool)).all() for c in ("raw", "learned", "oracle"))
        chk(s, "F.4 predictions equal M >= cut for raw/learned/oracle (no epsilon)", okp, True)
        chk(s, "F.4 raw cut is zero", bool((o.raw_cut == 0).all()), True)

        def stats(df):
            out = {}
            for t, g in df.groupby("task_id"):
                g = g.sort_values("k")
                z = int(g.z.iloc[0]); m = g.margin.tolist(); tv = g.truth.astype(bool).tolist()
                assert tv == truth_vec(z)
                c = curve(m, z)
                out[t] = dict(z=z, raw=int((g.raw_pred.astype(bool) == g.truth.astype(bool)).sum()),
                              learned=int((g.learned_pred.astype(bool) == g.truth.astype(bool)).sum()),
                              oracle_err=int((g.oracle_pred.astype(bool) != g.truth.astype(bool)).sum()), estar=c["estar"],
                              all9=c["all9"], tr=c["tr"], fs=c["fs"],
                              raw1=int((g[g.k >= 1].raw_pred.astype(bool) == g[g.k >= 1].truth.astype(bool)).sum()),
                              learned1=int((g[g.k >= 1].learned_pred.astype(bool) == g[g.k >= 1].truth.astype(bool)).sum()),
                              m=m)
            return out
        S = {(cond, p): stats(o[(o.condition == cond) & (o.protocol == p)]) for cond in ("original_bare", "original_union", "explicit_bare") for p in ("immediate", "rts")}
        for p in ("immediate", "rts"):
            chk(s, f"F.4 oracle cut errors equal independent E* ({p})", all(v["oracle_err"] == v["estar"] for v in S[("original_bare", p)].values()), True)
        pops = {"Partial (23)": lambda z: 1 <= z <= 7, "z = 0 (30)": lambda z: z == 0, "z = 8 (26)": lambda z: z == 8,
                "Nonconstant (53)": lambda z: z < 8, "All (79)": lambda z: True}
        exp = {("Partial (23)", "immediate"): ("115/207", "110/207", "23/207", "0/23", "10/23", "9/23"),
               ("Partial (23)", "rts"): ("143/207", "146/207", "35/207", "2/23", "4/23", "2/23"),
               ("z = 0 (30)", "immediate"): ("194/270", "192/270", "22/270", "0/30", "9/30", "8/30"),
               ("z = 0 (30)", "rts"): ("183/270", "185/270", "16/270", "11/30", "20/30", "14/30"),
               ("z = 8 (26)", "immediate"): ("207/234", "207/234", "0/234", "22/26", None, None),
               ("z = 8 (26)", "rts"): ("225/234", "226/234", "0/234", "23/26", None, None),
               ("Nonconstant (53)", "immediate"): ("309/477", "302/477", "45/477", "0/53", "19/53", "17/53"),
               ("Nonconstant (53)", "rts"): ("326/477", "331/477", "51/477", "13/53", "24/53", "16/53"),
               ("All (79)", "immediate"): ("516/711", "509/711", "45/711", "22/79", "19/53", "17/53"),
               ("All (79)", "rts"): ("551/711", "557/711", "51/711", "36/79", "24/53", "16/53")}
        for (pop, p), e in exp.items():
            v = [x for x in S[("original_bare", p)].values() if pops[pop](x["z"])]
            n = len(v); nc = [x for x in v if x["z"] < 8]
            got = (f"{sum(x['raw'] for x in v)}/{9 * n}", f"{sum(x['learned'] for x in v)}/{9 * n}", f"{sum(x['estar'] for x in v)}/{9 * n}",
                   f"{sum(x['all9'] for x in v)}/{n}", f"{sum(x['tr'] for x in nc)}/{len(nc)}" if nc else None, f"{sum(x['fs'] for x in nc)}/{len(nc)}" if nc else None)
            chk(s, f"T40 {pop} {p} raw/learned/oracle/all-nine/TRR/FSRR", list(got), list(e))
        for pop, p, e in (("All 79", "immediate", [43, 29, 6, 0, 1]), ("All 79", "rts", [42, 28, 6, 1, 2]),
                          ("Partial 23", "immediate", [9, 7, 6, 0, 1]), ("Partial 23", "rts", [2, 12, 6, 1, 2])):
            v = [x for x in S[("original_bare", p)].values() if pop.startswith("All") or 1 <= x["z"] <= 7]
            c = collections.Counter(x["estar"] for x in v)
            chk(s, f"T41 {pop} {p} programs by oracle errors 0-4", [c[i] for i in range(5)], e)
            chk(s, f"T41 {pop} {p} no task above four oracle errors", max(c), max(c) if max(c) <= 4 else 4)
        ob_i, ob_r = S[("original_bare", "immediate")], S[("original_bare", "rts")]
        P = [t for t, x in ob_i.items() if 1 <= x["z"] <= 7]
        tot = lambda Sx, key, ts=None: sum(Sx[t][key] for t in (ts or Sx))
        chk(s, "F.4 learned-oracle gap 157 immediate vs 103 RTS overall", [9 * 79 - tot(ob_i, "learned") - tot(ob_i, "estar"), 9 * 79 - tot(ob_r, "learned") - tot(ob_r, "estar")], [157, 103])
        chk(s, "F.4 learned-oracle gap 74 vs 26 partial", [9 * 23 - tot(ob_i, "learned", P) - tot(ob_i, "estar", P), 9 * 23 - tot(ob_r, "learned", P) - tot(ob_r, "estar", P)], [74, 26])
        ui, ur = S[("original_union", "immediate")], S[("original_union", "rts")]
        chk(s, "F.4 union learned 514/711 vs 557/711", [tot(ui, "learned"), tot(ur, "learned")], [514, 557])
        chk(s, "F.4 union partial learned 113/207 vs 146/207", [tot(ui, "learned", P), tot(ur, "learned", P)], [113, 146])
        chk(s, "F.4 union partial oracle errors 23 vs 35", [tot(ui, "estar", P), tot(ur, "estar", P)], [23, 35])
        ei, er = S[("explicit_bare", "immediate")], S[("explicit_bare", "rts")]
        PE = [t for t, x in ei.items() if 1 <= x["z"] <= 7]
        chk(s, "F.4 explicit population 77 tasks, all 23 partial", [len(ei), len(PE)], [77, 23])
        chk(s, "F.4 explicit learned 502/693 vs 508/693", [tot(ei, "learned"), tot(er, "learned")], [502, 508])
        chk(s, "F.4 explicit partial learned 132/207 vs 120/207", [tot(ei, "learned", PE), tot(er, "learned", PE)], [132, 120])
        chk(s, "F.4 explicit RTS calibration adds 13 errors overall, 7 partial", [tot(er, "raw") - tot(er, "learned"), tot(er, "raw", PE) - tot(er, "learned", PE)], [13, 7])
        chk(s, "F.4 explicit partial learned accuracy 5.80 points below immediate", 100 * (tot(er, "learned", PE) - tot(ei, "learned", PE)) / 207, -5.80, H2)
        chk(s, "F.4 explicit partial oracle errors 15 vs 34", [tot(ei, "estar", PE), tot(er, "estar", PE)], [15, 34])
        chk(s, "F.4 explicit FSRR 13/23 vs 5/23", [sum(ei[t]["fs"] for t in PE), sum(er[t]["fs"] for t in PE)], [13, 5])
        chk(s, "F.4 k>=1: RTS calibration adds 5 errors overall, 1 partial", [tot(ob_r, "raw1") - tot(ob_r, "learned1"), tot(ob_r, "raw1", P) - tot(ob_r, "learned1", P)], [5, 1])
        chk(s, "F.4 nine-point RTS net calibration gains 6 overall, 3 partial", [tot(ob_r, "learned") - tot(ob_r, "raw"), tot(ob_r, "learned", P) - tot(ob_r, "raw", P)], [6, 3])
        chk(s, "F.4 partial k>=1 raw 103/184 vs 124/184", [tot(ob_i, "raw1", P), tot(ob_r, "raw1", P)], [103, 124])
        chk(s, "F.4 partial k>=1 learned 98/184 vs 123/184", [tot(ob_i, "learned1", P), tot(ob_r, "learned1", P)], [98, 123])

        def fixed8(Sx, pred, ts):
            return sum(int((Sx[t]["m"][k] >= cut) != (k <= Sx[t]["z"])) for t in ts for k, cut in [(k, c) for k, c in zip(range(1, 9), [ocut[(Sx is ob_r, t)]] * 8)])
        ocut = {}
        for p, Sx in (("immediate", ob_i), ("rts", ob_r)):
            for t, g in o[(o.condition == "original_bare") & (o.protocol == p)].groupby("task_id"):
                ocut[(Sx is ob_r, t)] = float(g.oracle_cut.iloc[0])
        allt = list(ob_i)
        chk(s, "F.4 fixed nine-point oracle cuts on k>=1: 17 vs 34 errors overall", [fixed8(ob_i, None, allt), fixed8(ob_r, None, allt)], [17, 34])
        chk(s, "F.4 fixed nine-point oracle cuts on k>=1: 17 vs 31 partial", [fixed8(ob_i, None, P), fixed8(ob_r, None, P)], [17, 31])

        def opt8(Sx, ts):
            e = fs = 0
            for t in ts:
                m, z = Sx[t]["m"][1:], Sx[t]["z"]
                tv = [k <= z for k in range(1, 9)]
                e += min(sum((x >= c) != y for x, y in zip(m, tv)) for c in sorted(set(m)) + [math.inf])
                if any(tv) and not all(tv):
                    fs += int(min(x for x, y in zip(m, tv) if y) > max(x for x, y in zip(m, tv) if not y))
            return e, fs
        oi, orr = opt8(ob_i, allt), opt8(ob_r, allt)
        pi, pr = opt8(ob_i, P), opt8(ob_r, P)
        chk(s, "F.4 eight-threshold optimized errors 14 vs 29 (all-task nonconstant and partial)", [oi[0], orr[0], pi[0], pr[0]], [14, 29, 14, 29])
        chk(s, "F.4 eight-threshold FSRR 12/23 vs 4/23", [pi[1], pr[1]], [12, 4])
        for lab, num, den, e in (("immediate learned-minus-raw accuracy overall -0.98", tot(ob_i, "learned") - tot(ob_i, "raw"), 711, -0.98),
                                 ("RTS learned-minus-raw accuracy overall +0.84", tot(ob_r, "learned") - tot(ob_r, "raw"), 711, 0.84),
                                 ("immediate learned-minus-raw partial -2.42", tot(ob_i, "learned", P) - tot(ob_i, "raw", P), 207, -2.42),
                                 ("RTS learned-minus-raw partial +1.45", tot(ob_r, "learned", P) - tot(ob_r, "raw", P), 207, 1.45),
                                 ("learned RTS minus immediate overall 6.75", tot(ob_r, "learned") - tot(ob_i, "learned"), 711, 6.75),
                                 ("learned RTS minus immediate partial 17.39", tot(ob_r, "learned", P) - tot(ob_i, "learned", P), 207, 17.39)):
            chk(s, f"F.4 {lab} points (point estimate; CI not regenerated)", 100 * num / den, e, H2)
        chk(s, "F.4 oracle residual difference partial +0.522 errors/program", (tot(ob_r, "estar", P) - tot(ob_i, "estar", P)) / 23, 0.522, H3)
        chk(s, "F.4 oracle residual difference overall +0.076 errors/program", (tot(ob_r, "estar") - tot(ob_i, "estar")) / 79, 0.076, H3)
        bs = pd.read_csv(C / "expected/bootstrap_summary.csv")
        chk(s, "F.4 bootstrap summary rows present [package expected; not regenerated: reproduce_analysis BLOCKED in this run]", len(bs) > 0, True)
    block("F.4", F4)

    # ------------------------------------------------ F.6 strict-margin diagnostics
    def F6():
        s = "F.6 post-hoc strict-margin diagnostics (gaps recomputed from margins_json)"
        cd = pd.read_csv(CE / "posthoc/diagnostics/curve_diagnostics.csv")
        chk(s, "F.6 3,798 complete curves", len(cd), 3798)
        bad = 0
        for r in cd.itertuples():
            c = curve(json.loads(r.margins_json), int(r.z))
            if r.nonconstant:
                inv = int(c["gap"] < 0); tie = int(c["gap"] == 0)
                bad += int(c["fs"] != r.fsr or c["tr"] != r.tr or inv != r.inversion or tie != r.tie_only)
            bad += int(c["estar"] != r.oracle_errors or c["correct"] != r.raw_correct or c["all9"] != r.direct_all_nine or c["tce"] != r.tce)
        chk(s, "F.6 every curve's FS/TR/inversion/tie/E*/accuracy/TCE matches its margins", bad, 0)
        v2 = cd[(cd.panel == "code_v2") & (cd.template == "original") & (cd.form == "bare")]
        for prot, pop, e in (("immediate", "partial", (9, 0, 14)), ("rts", "partial", (2, 0, 21)), ("immediate", "nc", (17, 0, 36)), ("rts", "nc", (16, 0, 37))):
            d = v2[(v2.protocol.str.lower().str.startswith(prot[:3])) & (v2.nonconstant == 1)]
            if pop == "partial":
                d = d[(d.z >= 1) & (d.z <= 7)]
            gaps = [curve(json.loads(m), int(z))["gap"] for m, z in zip(d.margins_json, d.z)]
            chk(s, f"F.6 code v2 original {prot} {pop}: strict/tie-only/inversion {e}", [sum(g > 0 for g in gaps), sum(g == 0 for g in gaps), sum(g < 0 for g in gaps)], list(e))
        # margins in the diagnostics agree with the v2 score records
        sc = pd.DataFrame(jsonl(CE / "studies/code_controls/data/all_scores.jsonl"))
        sc = sc[(sc.experiment == "I-v2") & (sc.variant == "original") & (sc.representation == "bare")]
        mm = {(r.task_id, int(r.k)): float(r.margin) for r in sc.itertuples()}
        di = v2[v2.protocol.str.lower().str.startswith("imm")]
        dif = sum(json.loads(m)[k] != mm[(t, k)] for t, m in zip(di.task_id, di.margins_json) for k in range(9))
        chk(s, "F.6 code v2 immediate margins equal raw score records", dif, 0)
    block("F.6", F6)

    # ------------------------------------------------ Table 4 code rows
    def T4():
        s = "T4 model-by-experiment overview (code rows)"
        chk(s, "T4 MBPP+ 276 programs per generator", [len(truth), len(json.loads((W / 'artifacts/arr_second_generator/package/data/candidate_truth_bindings.json').read_text())['bindings'])], [276, 276])
        main = code[code.split == "main"]
        z = main.groupby("artifact_id").latent_z.first()
        chk(s, "T4 HumanEval+ 80 main tasks, 23 partial", [len(z), int(((z >= 1) & (z <= 7)).sum())], [80, 23])
    block("T4", T4)
