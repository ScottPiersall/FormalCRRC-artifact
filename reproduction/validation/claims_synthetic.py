"""Independent numeric claim checks for the synthetic and model-extension parts of FormalCRRC camera-ready manuscript
(Draft 3 display values, with the three corrected cells of the final master: Table 8 Granite TCE 2.373,
Table 31 Gemma dTRR CI lower bound -12.8, Table 32 Gemma numeric-tolerance dTCE -0.019).

checks(W, CE, OUT, chk)
  W   = working copy of the release `reproduction/` tree
  CE  = working copy of `code_evaluation/` (unused here)
  OUT = regenerated outputs of reproduce_all.py
  chk(source, claim, actual, expected, tol=0.0)

Point values are recomputed from raw margins with an implementation written for this audit (not the project
library). Bootstrap intervals are not re-drawn; they are read from outputs that the reproduction run
regenerated, and such claims are marked "[regenerated CI]". Claims read from a frozen JSON/CSV are marked
"[frozen summary]". Tolerance is half the displayed rounding unit.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit
from scipy.stats import binomtest

L = 9
JUDGES = [("Qwen2.5", "qwen2_5_14b_instruct"), ("Llama", "llama3_1_8b_instruct"),
          ("Mistral", "mistral_7b_instruct_v0_3"), ("Gemma", "gemma_2_9b_it")]
FAMS = ["coverage", "max_violation", "numeric_tolerance"]


# ---------------------------------------------------------------- curve construction and metrics
def build(raw: pd.DataFrame, ds: pd.DataFrame | None = None, mcol: str = "margin"):
    """Return dict: ids, fam, M (n x 9), Y (n x 9), j (n,)."""
    if mcol not in raw.columns:  # S1 raw scores store the two label scores, not the margin
        raw = raw.assign(**{mcol: raw.raw_score_met.astype(float) - raw.raw_score_not_met.astype(float)})
    r = raw[["prompt_id", mcol]].rename(columns={mcol: "m"}).copy()
    if ds is not None:
        r = r.merge(ds[["prompt_id", "artifact_id", "family", "strictness_index", "formal_truth"]], on="prompt_id",
                    how="inner", validate="one_to_one")
    else:
        r = r.merge(raw[["prompt_id", "artifact_id", "family", "strictness_index", "formal_truth"]], on="prompt_id")
    r["strictness_index"] = r.strictness_index.astype(int)
    r["formal_truth"] = r.formal_truth.astype(int)
    M = r.pivot(index="artifact_id", columns="strictness_index", values="m").sort_index()
    Y = r.pivot(index="artifact_id", columns="strictness_index", values="formal_truth").loc[M.index]
    fam = r.drop_duplicates("artifact_id").set_index("artifact_id").family.loc[M.index]
    Mv, Yv = M.to_numpy(float), Y.to_numpy(int)
    assert Mv.shape[1] == L and not np.isnan(Mv).any(), "incomplete curves"
    j = np.array([int(np.argmin(y)) if (y == 0).any() else L for y in Yv])
    # truth must be a single Pass->Fail step
    for y, jj in zip(Yv, j):
        assert (y == (np.arange(L) < jj)).all()
    return dict(ids=np.array(M.index), fam=fam.to_numpy(), M=Mv, Y=Yv, j=j)


def jhat(M, cols=range(L)):
    out = []
    for m in M:
        f = [s for s in cols if m[s] < 0]
        out.append(f[0] if f else L)
    return np.array(out)


def per_curve(c):
    """Per-artifact metrics on the full 9-level grid."""
    M, Y, j = c["M"], c["Y"], c["j"]
    yhat = (M >= 0).astype(int)
    p = expit(M)
    jh = jhat(M)
    n = len(j)
    tr = np.full(n, np.nan); fs = np.full(n, np.nan); es = np.full(n, np.nan)
    kind = np.array([""] * n, dtype=object); gap = np.full(n, np.nan)
    trgap = np.full(n, np.nan); l0only = np.zeros(n, bool)
    for i in range(n):
        jj = j[i]
        if 1 <= jj <= L - 1:
            m = M[i]
            prior = m[:jj].min()
            tr[i] = float(m[jj] < prior)
            if tr[i] == 0:
                kind[i] = "inversion" if (m[:jj] < m[jj]).any() else "tie"
                l0only[i] = (m[0] <= m[jj]) and (jj == 1 or m[jj] < m[1:jj].min())
            else:
                trgap[i] = prior - m[jj]
            gap[i] = m[:jj].min() - m[jj:].max()
            fs[i] = float(gap[i] > 0)
            best = L
            for cut in list(np.unique(m)) + [np.inf]:
                best = min(best, int(((m >= cut).astype(int) != Y[i]).sum()))
            es[i] = best
    return dict(acc=(yhat == Y).mean(1), brier=((p - Y) ** 2).mean(1), tce=np.abs(jh - j), jh=jh, tr=tr, fs=fs,
                es=es, kind=kind, gap=gap, trgap=trgap, l0only=l0only, nt=(j >= 1) & (j <= L - 1),
                l0fail=(M[:, 0] < 0), p=p)


def mvr(c, delta):
    p = expit(c["M"])
    return float(((p[:, 1:] > p[:, :-1] + delta).mean(1)).mean())


def summ(c, pc=None):
    pc = pc or per_curve(c)
    nt = pc["nt"]
    return dict(acc=pc["acc"].mean(), brier=pc["brier"].mean(), tce=pc["tce"].mean(), trr=np.nanmean(pc["tr"][nt]),
                fsrr=np.nanmean(pc["fs"][nt]), es=np.nanmean(pc["es"][nt]), tr_n=int(np.nansum(pc["tr"][nt])),
                fs_n=int(np.nansum(pc["fs"][nt])), unrec=int((pc["tr"][nt] == 0).sum()),
                inv=int((pc["kind"] == "inversion").sum()), tie=int((pc["kind"] == "tie").sum()),
                l0=pc["l0fail"].mean(), exact=int((pc["tce"] == 0).sum()))


def restricted(c):
    """Levels 1-8: TRR over j>=2 artifacts and raw TCE with first failure searched in 1..8."""
    M, j = c["M"], c["j"]
    jh = jhat(M, range(1, L))
    tce = np.abs(jh - j).mean()
    el = (j >= 2) & (j <= L - 1)
    tr = np.array([float(M[i, j[i]] < M[i, 1:j[i]].min()) for i in np.where(el)[0]])
    return tce, tr.mean(), int(el.sum()), el, tr


def coarse(c):
    """L=5 grid s in {0,2,4,6,8}."""
    keep = [0, 2, 4, 6, 8]
    M = c["M"][:, keep]
    z = c["j"] - 1                         # compliance z = j*-1 (j*=9 -> z=8)
    jc = np.where(c["j"] == L, 5, z // 2 + 1)
    Y = (np.arange(5)[None, :] < jc[:, None]).astype(int)
    tr, fs = [], []
    for i in range(len(jc)):
        if 1 <= jc[i] <= 4:
            m = M[i]
            tr.append(float(m[jc[i]] < m[:jc[i]].min()))
            fs.append(float(m[:jc[i]].min() > m[jc[i]:].max()))
    return np.array(tr), np.array(fs), Y, jc


def eplus(c):
    D = c["M"] >= 0
    return (~D[:, L - 1]) & D[:, 0], D[:, L - 1] != D[:, 0]


def reach_count(m):
    r = {0, L}
    for jj in range(1, L):
        if m[jj] < m[:jj].min():
            r.add(jj)
    return r


def oracle_tce(c, groups):
    """Truth-optimized single cutoff per group minimizing total TCE (cut: fail iff M < cut)."""
    M, j = c["M"], c["j"]
    tot = 0.0
    for g in np.unique(groups):
        idx = groups == g
        Mg, jg = M[idx], j[idx]
        best = np.inf
        for cut in list(np.unique(Mg)) + [np.inf]:
            jh = np.array([next((s for s in range(L) if m[s] < cut), L) for m in Mg])
            best = min(best, np.abs(jh - jg).sum())
        tot += best
    return tot / len(j)


def otce(c):
    return np.array([min(abs(r - jj) for r in reach_count(m)) for m, jj in zip(c["M"], c["j"])])


def fit_alpha(m, y):
    """Log-loss root, slope 1: sum(sigmoid(m+a) - y) = 0. All-pass -> +inf (always pass); all-fail -> -inf."""
    if (y == 1).all():
        return np.inf
    if (y == 0).all():
        return -np.inf
    f = lambda a: float(expit(m + a).sum() - y.sum())
    return brentq(f, -400, 400, xtol=1e-12)


def mcnemar_p(g, l):
    return binomtest(g, g + l, 0.5).pvalue if g + l else 1.0


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for k, i in enumerate(o):
        run = max(run, min(1.0, (m - k) * ps[i])); adj[i] = run
    return adj


# ---------------------------------------------------------------- the checks
def checks(W, CE, OUT, chk):
    W, OUT = Path(W), Path(OUT)
    A = W / "artifacts"
    rd = lambda p: pd.read_parquet(A / p)
    rj = lambda p: json.loads((A / p).read_text(encoding="utf-8"))
    pct = lambda x: 100 * float(x)

    def block(name, fn):
        try:
            fn()
        except Exception as e:  # never hide a failing block
            chk(name, f"{name} block completed", f"{type(e).__name__}: {e}", "no error")

    ds3 = rd("day3/test_dataset.parquet")
    S3 = {k: build(rd(f"day3/raw_scores/{f}.parquet"), ds3) for k, f in JUDGES}
    S3pc = {k: per_curve(v) for k, v in S3.items()}
    rts_raw = rd("reason_then_score_ablation/raw_rows.parquet")
    RTS = build(rts_raw, ds3); RTSpc = per_curve(RTS)
    q3_raw = rd("reasoning_anchor/raw_rows.parquet")
    Q3 = build(q3_raw, ds3); Q3pc = per_curve(Q3)
    SC = {"7B": build(rd("qwen_scale_ablation/results_7b.parquet"), ds3), "14B": S3["Qwen2.5"],
          "32B": build(rd("qwen_scale_ablation/results_32b.parquet"), ds3),
          "72B": build(rd("qwen72_scale_extension/results_72b.parquet"), ds3)}
    SCpc = {k: per_curve(v) for k, v in SC.items()}
    GR_raw = rd("arr_contemporary_judges/track_2c1_open_weight/raw/c1_raw_scores.parquet")
    GR = build(GR_raw, ds3); GRpc = per_curve(GR)
    # all builds must share artifact order
    for c in [RTS, Q3, GR] + list(SC.values()):
        assert (c["ids"] == S3["Qwen2.5"]["ids"]).all()

    # ---- posthoc manuscript scripts, regenerated here from the release artifacts (stdlib only)
    PH = {}
    for nm in ("tolerance_analysis", "grid_robustness", "mvr_sensitivity", "s2_tr_split"):
        try:
            r = subprocess.run([sys.executable, "-I", str(W / "scripts/posthoc" / f"{nm}.py"), str(A)], capture_output=True,
                               text=True, timeout=1800)
            PH[nm] = json.loads(r.stdout)
            frozen = rj({"tolerance_analysis": "posthoc_manuscript/tolerance_results.json", "grid_robustness": "posthoc_manuscript/grid_results.json",
                         "mvr_sensitivity": "posthoc_manuscript/mvr_results.json", "s2_tr_split": "posthoc_manuscript/s2_tr_results.json"}[nm])
            chk("posthoc scripts", f"C.3/D.3 regenerated {nm} output equals released posthoc_manuscript file", PH[nm] == frozen, True)
        except Exception as e:
            chk("posthoc scripts", f"posthoc {nm} ran", f"{type(e).__name__}: {e}", "no error")

    # ================================================================ C.5 design checks, Table 21, 22
    def t21():
        for nm, p in (("S1", "day1/formal_dataset.parquet"), ("S2 CAL", "day2/calibration_dataset.parquet"),
                      ("S2 TEST", "day2/test_dataset.parquet"), ("S3", "day3/test_dataset.parquet")):
            d = rd(p)
            chk("C.5", f"C.5 {nm} rows 2916", len(d), 2916)
            chk("C.5", f"C.5 {nm} artifacts 324", d.artifact_id.nunique(), 324)
            per = d.drop_duplicates("artifact_id").true_first_fail_index.astype(int).value_counts()
            chk("C.5", f"C.5 {nm} 36 artifacts per j*", sorted(per.tolist()), [36] * 9)
            chk("C.5", f"C.5 {nm} formal met rate 5/9", float(d.formal_truth.astype(int).mean()), 5 / 9, 1e-12)
        ev = {}
        ev["S1"] = sum(len(rd(f"day1/raw_scores/{f}.parquet")) for _, f in JUDGES)
        ev["S2"] = sum(len(rd(f"day2/raw_scores/{p}/{f}.parquet")) for _, f in JUDGES for p in ("calibration", "test"))
        ev["S3"] = sum(len(rd(f"day3/raw_scores/{f}.parquet")) for _, f in JUDGES)
        ev["LS"] = sum(len(rd(f"labelswap/raw_scores/{f}.parquet")) for _, f in JUDGES)
        ev["Q3"], ev["RTS"] = len(q3_raw), len(rts_raw)
        for k, v in dict(S1=11664, S2=23328, S3=11664, LS=11664, Q3=2916, RTS=2916).items():
            chk("T21", f"T21 {k} evaluations {v}", ev[k], v)
        chk("T21", "T21 total 64,152 evaluations", sum(ev.values()), 64152)
        ls_ok = sum(int((rd(f"labelswap/raw_scores/{f}.parquet").inference_status == "OK").sum()) for _, f in JUDGES)
        chk("T22", "T22 LS completed 11,664", ls_ok, 11664)
        chk("T22", "T22 Q3 completed 2,916 (status ok, think end reached, none truncated)",
            int(((q3_raw.status == "ok") & q3_raw.think_end_reached.astype(bool) & ~q3_raw.reasoning_truncated.astype(bool)).sum()), 2916)
        chk("T22", "T22 RTS completed 2,916 (status ok, marker reached, none truncated)",
            int(((rts_raw.status == "ok") & rts_raw.marker_reached.astype(bool) & ~rts_raw.reasoning_truncated.astype(bool)).sum()), 2916)
        pdiff = rj("labelswap/prompt_diff.json")
        o, sw = pdiff["original_response_instruction"].encode(), pdiff["swapped_response_instruction"].encode()
        chk("T22", "T22 LS instructions differ in exactly two byte positions, both A/B characters (recomputed from recorded strings)",
            [len(o) == len(sw), sum(a != b for a, b in zip(o, sw)), sorted({chr(a) + chr(b) for a, b in zip(o, sw) if a != b})], [True, 2, ["AB", "BA"]])
        chk("T22", "T22 LS all 2,916 per-row prompt bodies otherwise identical [frozen summary]",
            [pdiff["row_equivalence"]["n_bodies_identical"], pdiff["row_equivalence"]["n_mismatches"]], [2916, 0])
        # theorem vs frozen reachability
        mt = rd("day3/metrics_by_artifact.parquet")
        agree = 0
        for k, f in JUDGES:
            mm = mt[mt.model_id == rd(f"day3/raw_scores/{f}.parquet").model_id.iloc[0]].set_index("artifact_id").loc[S3[k]["ids"]]
            mine = np.array([jj in reach_count(m) for m, jj in zip(S3[k]["M"], S3[k]["j"])])
            agree += int((mine == mm.translation_reachable.astype(bool).to_numpy()).sum())
        chk("C.5", "C.4/C.5 theorem reachability agrees with frozen enumeration on all 1,296 S3 curves", agree, 1296)
    block("T21/T22/C.5", t21)

    # ================================================================ Table 8, 34, 42, E.2, G.2, 5.3
    def t8():
        V = {"7B": (64.7, 4.083, 63.2, 58.7), "14B": (76.8, 3.373, 47.9, 47.2), "32B": (84.5, 1.417, 78.1, 75.3),
             "72B": (84.7, 1.438, 95.5, 95.1)}
        for k, (a, t, r, f) in V.items():
            s = summ(SC[k], SCpc[k])
            chk("T8", f"T8 Qwen2.5-{k} Acc {a}", pct(s["acc"]), a, .05); chk("T8", f"T8 Qwen2.5-{k} TCE {t}", s["tce"], t, .0005)
            chk("T8", f"T8 Qwen2.5-{k} TRR {r}", pct(s["trr"]), r, .05); chk("T8", f"T8 Qwen2.5-{k} FSRR {f}", pct(s["fsrr"]), f, .05)
        s = summ(GR, GRpc)
        for nm, a, e, tol in (("Acc", pct(s["acc"]), 75.9, .05), ("TCE", s["tce"], 2.373, .0005), ("TRR", pct(s["trr"]), 58.3, .05),
                              ("FSRR", pct(s["fsrr"]), 57.6, .05)):
            chk("T8", f"T8 Granite-4.2-30B {nm} {e}", a, e, tol)
    block("T8", t8)

    def t34():
        V = {"7B": dict(acc=64.7, tce=4.083, trr=63.2, fsrr=58.7, es=.538, m05=.059, m0=.258),
             "14B": dict(acc=76.8, tce=3.373, trr=47.9, fsrr=47.2, es=.698, m05=.058, m0=.308),
             "32B": dict(acc=84.5, tce=1.417, trr=78.1, fsrr=75.3, es=.354, m05=.008, m0=.285)}
        csv = pd.read_csv(A / "qwen_scale_ablation/combined_scale_results.csv").set_index("metric")
        CI = {"7B": dict(acc=(62.4, 67.0), tce=(3.812, 4.361), trr=(57.8, 68.4), fsrr=(53.3, 64.2), es=(.456, .624), m05=(.051, .068), m0=(.241, .276)),
              "14B": dict(acc=(74.8, 78.7), tce=(3.123, 3.627), trr=(43.1, 52.9), fsrr=(42.4, 52.2), es=(.619, .778), m05=(.051, .067), m0=(.290, .326)),
              "32B": dict(acc=(82.8, 86.2), tce=(1.259, 1.574), trr=(73.5, 82.5), fsrr=(70.6, 79.8), es=(.284, .427), m05=(.004, .012), m0=(.268, .303))}
        key = dict(acc="accuracy", tce="tce", trr="trr", fsrr="fsrr", es="oracle_errors", m05="mvr_05", m0="mvr_0")
        for k in V:
            s = summ(SC[k], SCpc[k]); s["m05"] = mvr(SC[k], .05); s["m0"] = mvr(SC[k], 0.0)
            for m, e in V[k].items():
                scale = 100 if m in ("acc", "trr", "fsrr") else 1
                tol = .05 if scale == 100 else .0005
                chk("T34", f"T34 {k} {m} {e}", scale * s[m], e, tol)
                lo, hi = CI[k][m]
                row = csv.loc[key[m]]
                chk("T34", f"T34 {k} {m} CI low {lo} [regenerated CI]", scale * row[f"{k.lower()}_ci_low"], lo, tol)
                chk("T34", f"T34 {k} {m} CI high {hi} [regenerated CI]", scale * row[f"{k.lower()}_ci_high"], hi, tol)
        # E.2 paired effects and McNemar
        pe = pd.read_csv(A / "qwen_scale_ablation/paired_effects.csv")
        g = lambda c, m: pe[(pe.contrast == c) & (pe.metric == m)].iloc[0]
        for c, m, pt, lo, hi, sc in (("7b_minus_14b", "accuracy", -12.07, -14.81, -9.36, 100), ("7b_minus_14b", "tce", .710, .423, 1.000, 1),
                                     ("7b_minus_14b", "trr", 15.28, 9.61, 20.98, 100), ("7b_minus_14b", "fsrr", 11.46, 5.94, 17.01, 100),
                                     ("7b_minus_14b", "oracle_errors", -.160, -.248, -.073, 1), ("32b_minus_14b", "accuracy", 7.75, 6.28, 9.26, 100),
                                     ("32b_minus_14b", "tce", -1.957, -2.188, -1.734, 1), ("32b_minus_14b", "trr", 30.21, 24.57, 35.71, 100),
                                     ("32b_minus_14b", "fsrr", 28.13, 22.69, 33.57, 100), ("32b_minus_14b", "oracle_errors", -.344, -.425, -.262, 1)):
            r = g(c, m); tol = .005 if sc == 100 else .0005
            a = sc * (SCpc[c[:3].upper().rstrip("_")]["acc"].mean() - SCpc["14B"]["acc"].mean()) if m == "accuracy" else None
            chk("E.2", f"E.2 {c} {m} {pt} [regenerated]", sc * r.delta, pt, tol)
            chk("E.2", f"E.2 {c} {m} CI [{lo},{hi}] [regenerated CI]", [round(sc * r.ci_low, 3 if sc == 1 else 2), round(sc * r.ci_high, 3 if sc == 1 else 2)], [lo, hi])
        # point recomputation of the paired deltas
        d7 = summ(SC["7B"], SCpc["7B"]); d14 = summ(SC["14B"], SCpc["14B"]); d32 = summ(SC["32B"], SCpc["32B"])
        chk("E.2", "E.2 7B-14B TRR +15.28 recomputed", 100 * (d7["trr"] - d14["trr"]), 15.28, .005)
        chk("E.2", "E.2 32B-14B TRR +30.21 recomputed", 100 * (d32["trr"] - d14["trr"]), 30.21, .005)
        chk("E.2", "E.2 32B TRR leaves 63/288 (21.9%) unreachable", [d32["unrec"], round(100 * d32["unrec"] / 288, 1)], [63, 21.9])
        ps, labels = [], []
        for a, b, mk in (("7B", "14B", "tr"), ("7B", "14B", "fs"), ("32B", "14B", "tr"), ("32B", "14B", "fs")):
            nt = SCpc[a]["nt"]
            x, y = SCpc[a][mk][nt], SCpc[b][mk][nt]
            gn, ls = int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 1)).sum())
            ps.append(mcnemar_p(gn, ls)); labels.append((a, mk, gn, ls))
        hp = holm(np.array(ps))
        for (a, mk, gn, ls), h, (eg, el, eh) in zip(labels, hp, ((67, 23, 7.59e-6), (56, 23, 2.64e-4), (96, 9, 6.52e-19), (89, 8, 6.00e-18))):
            chk("E.2", f"E.2 {a} vs 14B {mk.upper()} gains/losses {eg}/{el}", [gn, ls], [eg, el])
            chk("E.2", f"E.2 {a} vs 14B {mk.upper()} Holm p {eh:.2e}", h, eh, 0.005 * 10 ** np.floor(np.log10(eh)))
        # family heterogeneity
        for f, vals in (("coverage", (44.8, 34.4, 89.6)), ("max_violation", (66.7, 25.0, 57.3)), ("numeric_tolerance", (78.1, 84.4, 87.5))):
            for k, e in zip(("7B", "14B", "32B"), vals):
                idx = (SC[k]["fam"] == f) & SCpc[k]["nt"]
                chk("E.2", f"E.2 {k} {f} TRR {e}", pct(SCpc[k]["tr"][idx].mean()), e, .05)
        for k, a, t in (("7B", 46.9, 5.000), ("14B", 64.6, 3.713), ("32B", 67.0, 3.037)):
            idx = SC[k]["fam"] == "max_violation"
            chk("E.2", f"E.2 {k} max-violation accuracy {a}", pct(SCpc[k]["acc"][idx].mean()), a, .05)
            chk("E.2", f"E.2 {k} max-violation TCE {t}", SCpc[k]["tce"][idx].mean(), t, .0005)
    block("T34/E.2", t34)

    def g2():
        p = pd.read_csv(A / "qwen72_scale_extension/paired_72b_vs_32b.csv")
        p = p[p.contrast.isna()].set_index("metric")
        s72, s32 = summ(SC["72B"], SCpc["72B"]), summ(SC["32B"], SCpc["32B"])
        chk("5.3", "5.3 72B-32B TRR +17.4 recomputed", 100 * (s72["trr"] - s32["trr"]), 17.4, .05)
        chk("5.3", "5.3 72B-32B TRR CI [13.1,22.0] [regenerated CI]", [round(100 * p.loc["trr", "ci_low"], 1), round(100 * p.loc["trr", "ci_high"], 1)], [13.1, 22.0])
        chk("5.3", "5.3 72B-32B accuracy +0.2 recomputed", 100 * (s72["acc"] - s32["acc"]), 0.2, .05)
        chk("5.3", "5.3 accuracy CI [-1.1,1.5] [regenerated CI]", [round(100 * p.loc["accuracy", "ci_low"], 1), round(100 * p.loc["accuracy", "ci_high"], 1)], [-1.1, 1.5])
        chk("5.3", "5.3 72B-32B TCE +.022 recomputed", s72["tce"] - s32["tce"], .022, .0005)
        chk("5.3", "5.3 TCE CI [-.114,.154] [regenerated CI]", [round(p.loc["tce", "ci_low"], 3), round(p.loc["tce", "ci_high"], 3)], [-.114, .154])
        chk("5.3", "5.3/G.2 thirteen 72B boundaries unrecoverable (11 inversions, 2 ties)", [s72["unrec"], s72["inv"], s72["tie"]], [13, 11, 2])
        chk("G.2", "G.2 72B-32B FSRR +19.8 recomputed", 100 * (s72["fsrr"] - s32["fsrr"]), 19.8, .05)
        chk("G.2", "G.2 FSRR CI [15.4,24.4] [regenerated CI]", [round(100 * p.loc["fsrr", "ci_low"], 1), round(100 * p.loc["fsrr", "ci_high"], 1)], [15.4, 24.4])
        chk("G.2", "G.2 72B-32B E* -.306 recomputed", s72["es"] - s32["es"], -.306, .0005)
        chk("G.2", "G.2 E* CI [-.379,-.237] [regenerated CI]", [round(p.loc["oracle_errors", "ci_low"], 3), round(p.loc["oracle_errors", "ci_high"], 3)], [-.379, -.237])
        nt = SCpc["72B"]["nt"]
        out = []
        for mk in ("tr", "fs"):
            x, y = SCpc["72B"][mk][nt], SCpc["32B"][mk][nt]
            out.append((int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 1)).sum())))
        hp = holm(np.array([mcnemar_p(*o) for o in out]))
        chk("G.2", "G.2 TRR McNemar 54 gains / 4 losses", list(out[0]), [54, 4]); chk("G.2", "G.2 TRR Holm p 3.17e-12", hp[0], 3.17e-12, .005e-12)
        chk("G.2", "G.2 FSRR McNemar 62 gains / 5 losses", list(out[1]), [62, 5]); chk("G.2", "G.2 FSRR Holm p 2.84e-13", hp[1], 2.84e-13, .005e-13)
        ex = pd.read_csv(A / "qwen72_scale_extension/extended_scale_results.csv").set_index("metric")
        chk("G.2", "G.2 72B TRR CI [93.0,97.6] [regenerated CI]", [round(100 * ex.loc["trr", "72b_ci_low"], 1), round(100 * ex.loc["trr", "72b_ci_high"], 1)], [93.0, 97.6])
        chk("G.2", "G.2 72B E* .049 recomputed", s72["es"], .049, .0005)
        chk("G.2", "G.2 72B E* CI [.025,.075] [regenerated CI]", [round(ex.loc["oracle_errors", "72b_ci_low"], 3), round(ex.loc["oracle_errors", "72b_ci_high"], 3)], [.025, .075])
        for k, (a, b) in zip(("7B", "14B", "32B", "72B"), ((42, 106), (93, 150), (14, 63), (3, 13))):
            pc = SCpc[k]
            chk("G.2", f"G.2/T24 {k} level zero sole offender {a}/{b}", [int(pc["l0only"].sum()), int((pc["tr"][pc["nt"]] == 0).sum())], [a, b])
        # 5.3 / Table 42
        T42 = {"7B": (44.8, 66.7, 78.1, 74.6), "14B": (34.4, 25.0, 84.4, 77.4), "32B": (89.6, 57.3, 87.5, 80.6), "72B": (91.7, 96.9, 97.9, 96.0)}
        for k, vals in T42.items():
            for f, e in zip(FAMS, vals[:3]):
                idx = (SC[k]["fam"] == f) & SCpc[k]["nt"]
                chk("T42", f"T42 {k} {f} TRR {e}", pct(SCpc[k]["tr"][idx].mean()), e, .05)
            _, trr18, n18, el, tr = restricted(SC[k])
            chk("T42", f"T42 {k} levels 1-8 TRR {vals[3]} (n=252)", [round(pct(trr18), 1), n18], [vals[3], 252])
        for k, e in (("14B", 59.5), ("7B", 65.5)):
            _, _, _, el, tr = restricted(SC[k])
            fm = SC[k]["fam"][el] == "max_violation"
            chk("G.2", f"G.2 {k} max-violation TRR on levels 1-8 {e}", pct(tr[fm].mean()), e, .05)
        cap = json.loads((OUT / "capacity/recomputed_scale_summary.json").read_text())
        pr = cap["paired"]["14b_minus_7b"]
        chk("5.3", "5.3 14B loses 15.3 TRR vs 7B recomputed", 100 * (summ(SC["7B"])["trr"] - summ(SC["14B"])["trr"]), 15.3, .05)
        chk("5.3", "5.3 7B-14B TRR CI [9.6,21.0] [regenerated CI]", [round(100 * x, 1) for x in pe_ci("7b_minus_14b", "trr", A)], [9.6, 21.0])
        chk("5.3", "5.3 14B-7B levels 1-8 CI [-3.8,9.2] [regenerated CI]", [round(100 * x, 1) for x in pr["ci95"]["trr_levels1to8_j_ge2"]], [-3.8, 9.2])
        mx = {k: (int(((SC[k]["fam"] == "max_violation") & SCpc[k]["nt"] & (SCpc[k]["tr"] == 0)).sum())) for k in ("7B", "14B")}
        chk("5.3", "5.3 7B->14B dip primarily in maximum violations (most of the 14B-only losses)",
            fam_losses(SCpc, SC)["max_violation"] == max(fam_losses(SCpc, SC).values()), True)
    block("G.2/T42/5.3", g2)

    # ================================================================ Granite G.3
    def g3():
        s = summ(GR, GRpc)
        res = json.loads((A / "arr_contemporary_judges/track_2c1_open_weight/results/results.json").read_text())
        chk("G.3", "G.3 2,916 finite Granite margins", int(np.isfinite(GR_raw.margin.astype(float)).sum()), 2916)
        chk("G.3", "G.3 968 rows top token neither A nor B", int((~GR_raw.argmax_token_id.astype(int).isin([32, 33])).sum()), 968)
        chk("5.3", "5.3 33.2% of unrestricted top tokens neither label", pct((~GR_raw.argmax_token_id.astype(int).isin([32, 33])).mean()), 33.2, .05)
        chk("G.3", "G.3 TRR 168/288", s["tr_n"], 168); chk("G.3", "G.3 FSRR 166/288", s["fs_n"], 166)
        chk("G.3", "G.3 E* .622", s["es"], .622, .0005); chk("G.3", "G.3 Brier .197", s["brier"], .197, .0005)
        chk("G.3", "G.3 MVR(.05) .066", mvr(GR, .05), .066, .0005); chk("G.3", "G.3 exact boundary 73/324", s["exact"], 73)
        chk("5.3", "5.3 Granite 100 strict inversions, 20 ties", [s["inv"], s["tie"]], [100, 20])
        for f, e in zip(FAMS, (56.25, 28.125, 90.625)):
            idx = (GR["fam"] == f) & GRpc["nt"]
            chk("G.3", f"G.3 Granite {f} TRR {e}", pct(GRpc["tr"][idx].mean()), e, .0005)
        iv = res["new_judge"]["intervals"]["trr"]
        chk("5.3", "5.3 Granite TRR CI [53.4,63.2] [regenerated CI]", [round(100 * iv["ci_low"], 1), round(100 * iv["ci_high"], 1)], [53.4, 63.2])
        q = res["comparators"]["qwen2_5_14b"]["paired_new_minus_this"]
        chk("5.3", "5.3 Granite-Qwen14B TRR +10.4 recomputed", 100 * (s["trr"] - summ(S3["Qwen2.5"])["trr"]), 10.4, .05)
        chk("5.3", "5.3 Granite-Qwen14B TRR CI [5.3,15.4] [regenerated CI]", [round(100 * q["trr"]["ci_low"], 1), round(100 * q["trr"]["ci_high"], 1)], [5.3, 15.4])
        chk("G.3", "G.3 Granite-Qwen14B accuracy -.9 recomputed", 100 * (s["acc"] - summ(S3["Qwen2.5"])["acc"]), -.9, .05)
        chk("G.3", "G.3 accuracy CI [-3.1,1.3] [regenerated CI]", [round(100 * q["accuracy"]["ci_low"], 1), round(100 * q["accuracy"]["ci_high"], 1)], [-3.1, 1.3])
        chk("G.3", "G.3 Granite-Qwen14B TCE -1.00 recomputed", s["tce"] - summ(S3["Qwen2.5"])["tce"], -1.00, .005)
        chk("G.3", "G.3 TCE CI [-1.27,-.74] [regenerated CI]", [round(q["tce"]["ci_low"], 2), round(q["tce"]["ci_high"], 2)], [-1.27, -.74])
    block("G.3", g3)

    # ================================================================ GPT-5.5 G.4 / 5.3
    def g4():
        v = pd.read_csv(A / "arr_contemporary_judges/track_2c2_proprietary/results/row_level_verdicts.csv")
        chk("G.4", "G.4 5,832/5,832 parse", int(v.valid.astype(bool).sum()), 5832)
        cur = {}
        for arm in ("P0", "P1"):
            x = v[v.arm == arm].copy()
            chk("5.3", f"5.3 {arm} correct verdicts", int(x.correct.sum()), {"P0": 2904, "P1": 2916}[arm])
            M = x.pivot(index="artifact_id", columns="strictness_index", values="yhat").sort_index().to_numpy(int)
            j = x.drop_duplicates("artifact_id").set_index("artifact_id").sort_index().true_first_fail_index.to_numpy(int)
            jh = np.array([next((s for s in range(L) if m[s] == 0), L) for m in M])
            cur[arm] = (np.abs(jh - j), M, j)
        chk("5.3", "5.3 direct TCE .037", cur["P0"][0].mean(), .037, .0005); chk("5.3", "5.3 RTS TCE 0", cur["P1"][0].mean(), 0.0)
        d = cur["P1"][0] - cur["P0"][0]
        chk("5.3", "5.3 12 improvements, no losses", [int((d < 0).sum()), int((d > 0).sum())], [12, 0])
        chk("5.3", "5.3 exact sign p .00049", binomtest(12, 12, .5).pvalue, .00049, .000005)
        chk("G.4", "G.4 exact sign p .000488", binomtest(12, 12, .5).pvalue, .000488, .0000005)
        chk("G.4", "G.4 exact boundaries 312/324 -> 324/324", [int((cur["P0"][0] == 0).sum()), int((cur["P1"][0] == 0).sum())], [312, 324])
        chk("G.4", "G.4 the 12 direct errors each displace a boundary by one level", sorted(set(cur["P0"][0][cur["P0"][0] > 0].tolist())), [1])
        rev = sum(int((m[1:] > m[:-1]).sum()) for arm in ("P0", "P1") for m in cur[arm][1])
        chk("G.4", "G.4 zero verdict reversals in both arms", rev, 0)
        chk("5.3", "5.3 both label probabilities in 40 direct and 0 RTS conditions",
            [int(((v.arm == "P0") & (v.margin_status == "ok")).sum()), int(((v.arm == "P1") & (v.margin_status == "ok")).sum())], [40, 0])
        r = json.loads((A / "arr_contemporary_judges/track_2c2_proprietary/results/results.json").read_text())
        chk("5.3", "5.3 TCE difference CI [-.059,-.019] [regenerated CI]", [round(r["primary"]["ci_low"], 3), round(r["primary"]["ci_high"], 3)], [-.059, -.019])
        ps = r["paired_secondary"]["accuracy"]
        chk("G.4", "G.4 accuracy increase .412 pts recomputed", 100 * (v[v.arm == "P1"].correct.mean() - v[v.arm == "P0"].correct.mean()), .412, .0005)
        chk("G.4", "G.4 accuracy increase CI [.206,.652] [regenerated CI]", [round(100 * ps["ci_low"], 3), round(100 * ps["ci_high"], 3)], [.206, .652])
    block("G.4", g4)

    # ================================================================ Table 7, G.1, 5.2
    def t7():
        def cc(name):
            if name.startswith("C5"):
                rr = rd(f"arr_rts_component_ablation/raw/c5_rep{name[-1]}.parquet")
            else:
                rr = rd(f"arr_rts_component_ablation/raw/margins_{name}.parquet")
            c = build(rr, ds3); return c, summ(c)
        V = dict(C0=(46.9, 45.8), C1=(48.3, 47.6), C2=(47.2, 44.8), C3=(90.6, 86.5), C4=(24.7, 8.3), C4N=(44.4, 33.0), C5a=(90.6, 85.1), C5b=(89.2, 84.0))
        C = {}
        for k, (t, f) in V.items():
            src = {"C5a": "C5r1", "C5b": "C5r2"}.get(k, k)
            c, s = cc(src); C[k] = (c, s)
            chk("T7", f"T7 {k} TRR {t}", pct(s["trr"]), t, .05); chk("T7", f"T7 {k} FSRR {f}", pct(s["fsrr"]), f, .05)
        res = json.loads((A / "arr_rts_component_ablation/results/results.json").read_text())
        for ctr, (a, b), (pt, lo, hi, hp) in (("C1-C0", ("C1", "C0"), (1.4, .3, 2.8, .25)), ("C2-C1", ("C2", "C1"), (-1.0, -4.2, 2.1, .66)),
                                               ("C3-C2", ("C3", "C2"), (43.4, 37.8, 49.0, 7.08e-33))):
            chk("G.1", f"G.1/5.2 {ctr} TRR {pt} recomputed", 100 * (C[a][1]["trr"] - C[b][1]["trr"]), pt, .05)
            pr = res["primary"][ctr]
            chk("G.1", f"G.1/5.2 {ctr} CI [{lo},{hi}] [regenerated CI]", [round(100 * pr["d_trr_ci"][0], 1), round(100 * pr["d_trr_ci"][1], 1)], [lo, hi])
            x, y = per_curve(C[a][0]), per_curve(C[b][0])
            nt = x["nt"]; gn = int(((x["tr"][nt] == 1) & (y["tr"][nt] == 0)).sum()); ls = int(((x["tr"][nt] == 0) & (y["tr"][nt] == 1)).sum())
            C[ctr] = (gn, ls, mcnemar_p(gn, ls))
        hp = holm(np.array([C[k][2] for k in ("C1-C0", "C2-C1", "C3-C2")]))
        chk("G.1", "G.1/5.2 C1-C0 Holm p .25", hp[0], .25, .005); chk("G.1", "G.1/5.2 C2-C1 Holm p .66", hp[1], .66, .005)
        chk("G.1", "G.1/5.2 C3-C2 Holm p 7.08e-33", hp[2], 7.08e-33, .005e-33)
        chk("G.1", "5.2 C3-C2 129 gains, 4 losses", list(C["C3-C2"][:2]), [129, 4])
        chk("G.1", "G.1 C2->C3 TCE 3.33 -> 1.52", [round(C["C2"][1]["tce"], 2), round(C["C3"][1]["tce"], 2)], [3.33, 1.52])
        chk("G.1", "G.1 C2->C3 E* .639 -> .142", [round(C["C2"][1]["es"], 3), round(C["C3"][1]["es"], 3)], [.639, .142])
        for k, pt, lo, hi in (("C5a", 0.0, -3.8, 3.8), ("C5b", -1.4, -5.6, 2.8)):
            chk("G.1", f"G.1 {k}-C3 TRR {pt} recomputed", 100 * (C[k][1]["trr"] - C["C3"][1]["trr"]), pt, .05)
            r = res["c5"]["rep_vs_C3"]["1" if k == "C5a" else "2"]
            chk("G.1", f"G.1 {k}-C3 CI [{lo},{hi}] [regenerated CI]", [round(100 * r["d_trr_ci"][0], 1), round(100 * r["d_trr_ci"][1], 1)], [lo, hi])
        trs = np.vstack([per_curve(C[k][0])["tr"] for k in ("C3", "C5a", "C5b")])
        nt = per_curve(C["C3"][0])["nt"]; n = trs[:, nt].sum(0)
        chk("5.2", "5.2 230 recoverable in all three, 54 in some, 4 in none", [int((n == 3).sum()), int(((n == 1) | (n == 2)).sum()), int((n == 0).sum())], [230, 54, 4])
        ver = np.stack([(C[k][0]["M"] >= 0) for k in ("C3", "C5a", "C5b")])
        chk("G.1", "G.1 97.9% of individual verdicts agree across three realizations", pct((ver.all(0) | (~ver).all(0)).mean()), 97.9, .05)
        d1 = rd("arr_rts_component_ablation/raw/d1_original_seed_regeneration.parquet")
        chk("G.1", "G.1 same-seed check 128 rows", len(d1), 128)
        chk("G.1", "G.1 66/128 token-identical [frozen summary]", res["d1"]["token_identical"], 66)
        chk("G.1", "G.1 128/128 identical verdicts [frozen summary]", round(res["d1"]["verdict_agreement"] * 128), 128)
        chk("G.1", "G.1 all 5,832 fresh traces complete", int(sum((rd(f"arr_rts_component_ablation/raw/c5_rep{r}.parquet").marker_reached.astype(bool)).sum() for r in (1, 2))), 5832)
        chk("G.1", "G.1 all 2,916 original traces contain analysis (median 148 tokens)",
            [int((rts_raw.generated_token_count.astype(int) > 0).sum()), float(rts_raw.generated_token_count.astype(int).median())], [2916, 148.0])
        hr = (RTS["M"] >= 0); c3v = (C["C3"][0]["M"] >= 0)
        chk("G.1", "G.1 C3 matches all 2,916 baseline RTS verdicts", int((hr == c3v).sum()), 2916)
        chk("G.1", "G.1 C3 differs on three recoverability indicators", int(np.nansum(np.abs(per_curve(C["C3"][0])["tr"] - RTSpc["tr"]))), 3)
    block("T7/G.1/5.2", t7)

    # ================================================================ Table 35, 36, 37, E.3, 5.2 baseline
    def t35():
        si, sr = summ(S3["Qwen2.5"]), summ(RTS, RTSpc)
        b = rd("reason_then_score_ablation/bootstrap_results.parquet")
        g = lambda sc, m: b[(b.scope == sc) & (b.metric == m)].iloc[0]
        chk("T35", "T35/5.2 TRR 47.9 -> 89.6", [round(pct(si["trr"]), 1), round(pct(sr["trr"]), 1)], [47.9, 89.6])
        chk("T35", "T35/5.2 paired TRR +41.7 recomputed", 100 * (sr["trr"] - si["trr"]), 41.7, .05)
        r = g("paired", "delta_trr")
        chk("T35", "T35/5.2 TRR CI [36.0,47.2] [regenerated CI]", [round(100 * r.ci_low, 1), round(100 * r.ci_high, 1)], [36.0, 47.2])
        chk("T35", "T35 FSRR 47.22 -> 84.72", [round(pct(si["fsrr"]), 2), round(pct(sr["fsrr"]), 2)], [47.22, 84.72])
        chk("T35", "T35 FSRR change +37.50", 100 * (sr["fsrr"] - si["fsrr"]), 37.50, .005)
        chk("T35", "T35 unrecoverable 150/288 -> 30/288", [si["unrec"], sr["unrec"]], [150, 30])
        chk("T35", "T35 147 inversion / 3 tie -> 30 / 0", [si["inv"], si["tie"], sr["inv"], sr["tie"]], [147, 3, 30, 0])
        chk("T35", "T35 TCE 3.373 -> 1.522", [round(si["tce"], 3), round(sr["tce"], 3)], [3.373, 1.522])
        chk("T35", "T35 TCE change -1.852 recomputed", sr["tce"] - si["tce"], -1.852, .0005)
        r = g("paired", "delta_tce")
        chk("T35", "T35 TCE CI [-2.065,-1.648] [regenerated CI]", [round(r.ci_low, 3), round(r.ci_high, 3)], [-2.065, -1.648])
        chk("T35", "T35 accuracy/Brier 76.8/.227 -> 96.5/.035", [round(pct(si["acc"]), 1), round(si["brier"], 3), round(pct(sr["acc"]), 1), round(sr["brier"], 3)],
            [76.8, .227, 96.5, .035])
        # E.3
        pi, pr = S3pc["Qwen2.5"], RTSpc
        chk("E.3", "E.3 accuracy 2239/2916 vs 2814/2916", [int(round(pi["acc"].sum() * 9)), int(round(pr["acc"].sum() * 9))], [2239, 2814])
        chk("E.3", "E.3 direct all-nine 60/324 vs 229/324", [int((pi["acc"] == 1).sum()), int((pr["acc"] == 1).sum())], [60, 229])
        nt = pi["nt"]
        chk("E.3", "E.3 nonconstant accuracy 1934/2592 vs 2501/2592", [int(round(pi["acc"][nt].sum() * 9)), int(round(pr["acc"][nt].sum() * 9))], [1934, 2501])
        chk("E.3", "E.3 nonconstant all-nine 36/288 vs 204/288", [int((pi["acc"][nt] == 1).sum()), int((pr["acc"][nt] == 1).sum())], [36, 204])
        chk("E.3", "E.3 TR 138 vs 258; FS 136 vs 244", [si["tr_n"], sr["tr_n"], si["fs_n"], sr["fs_n"]], [138, 258, 136, 244])
        trnf = nt & (pr["tr"] == 1) & (pr["fs"] == 0)
        chk("E.3", "E.3/D.4 14 RTS curves TR but not FS, all coverage", [int(trnf.sum()), set(RTS["fam"][trnf]) == {"coverage"}], [14, True])
        fsf = lambda pc: [int((pc["gap"][pc["nt"]] < 0).sum()), int((pc["gap"][pc["nt"]] == 0).sum())]
        chk("E.3", "E.3 FS failures: immediate 149 inversions + 3 ties; RTS 44 + 0", fsf(pi) + fsf(pr), [149, 3, 44, 0])
        chk("E.3", "E.3 FSR <= TR on all 576 nonconstant cases", int(sum(((pc["fs"][nt] <= pc["tr"][nt])).sum() for pc in (pi, pr))), 576)
        # Table 36 / 37
        for f, (a, bb) in zip(FAMS, ((34.38, 58.33), (25.00, 95.83), (82.29, 100.00))):
            idx = (S3["Qwen2.5"]["fam"] == f) & nt
            chk("T36", f"T36 {f} FSRR {a} -> {bb}", [round(pct(pi["fs"][idx].mean()), 2), round(pct(pr["fs"][idx].mean()), 2)], [a, bb])
            ech = {"coverage": 23.96, "max_violation": 70.83, "numeric_tolerance": 17.71}[f]
            chk("T36", f"T36 {f} change +{ech}", pct(pr["fs"][idx].mean() - pi["fs"][idx].mean()), ech, .005)
        cp = 0.025 ** (1 / 96)
        chk("T36", "T36 exact binomial lower bound 96/96 = 96.23%", pct(cp), 96.23, .005)
        T37 = {"coverage": (22, 11, 34, 29), "max_violation": (24, 0, 68, 4), "numeric_tolerance": (79, 0, 17, 0)}
        tot = np.zeros(4, int)
        for f, e in T37.items():
            idx = (S3["Qwen2.5"]["fam"] == f) & nt
            a_, b_ = pi["fs"][idx], pr["fs"][idx]
            got = [int(((a_ == 1) & (b_ == 1)).sum()), int(((a_ == 1) & (b_ == 0)).sum()), int(((a_ == 0) & (b_ == 1)).sum()), int(((a_ == 0) & (b_ == 0)).sum())]
            tot += got
            chk("T37", f"T37 {f} both/lost/gained/neither {e}", got, list(e))
        chk("T37", "T37 total 125/11/119/33", tot.tolist(), [125, 11, 119, 33])
        # D.4 example curve
        k = list(RTS["ids"]).index("D3T-A-L1-I04")
        exp = [-22.062500, 22.375000, -23.062501, -21.812500, -23.250000, -21.374999, -21.874999, -21.125000, -21.499999]
        chk("D.4", "D.4 D3T-A-L1-I04 RTS margins (6 dp)", [round(x, 6) for x in RTS["M"][k]], exp)
        chk("D.4", "D.4 D3T-A-L1-I04 is the lexicographically first TR-not-FS RTS curve", sorted(RTS["ids"][trnf])[0], "D3T-A-L1-I04")
    block("T35/T36/T37/E.3/D.4", t35)

    # ================================================================ Table 33, Figures 5 & 6, Q3 numbers
    def t33():
        for f, (t, r, u, a) in zip(FAMS, ((.056, 100.0, 0.0, 98.8), (.352, 100.0, 0.0, 91.4), (.796, 100.0, 0.0, 84.6))):
            idx = Q3["fam"] == f; nt = idx & Q3pc["nt"]
            chk("T33", f"T33 Q3 {f} TCE {t}", Q3pc["tce"][idx].mean(), t, .0005)
            chk("T33", f"T33 Q3 {f} TRR {r}", pct(Q3pc["tr"][nt].mean()), r, .05)
            chk("T33", f"T33 Q3 {f} accuracy {a}", pct(Q3pc["acc"][idx].mean()), a, .05)
        I = S3pc["Qwen2.5"]
        for f, (t0, t1, r0, r1, u0, u1, a0, a1) in zip(FAMS, ((4.889, 4.509, 34.4, 72.9, 65.6, 27.1, 82.9, 90.1),
                                                              (3.713, .056, 25.0, 95.8, 75.0, 4.2, 64.6, 99.4),
                                                              (1.519, 0.000, 84.4, 100.0, 15.6, 0.0, 82.8, 100.0))):
            idx = S3["Qwen2.5"]["fam"] == f; nt = idx & I["nt"]
            chk("T33", f"T33 Qwen {f} TCE {t0}->{t1}", [round(I["tce"][idx].mean(), 3), round(RTSpc["tce"][idx].mean(), 3)], [t0, t1])
            chk("T33", f"T33 Qwen {f} TRR {r0}->{r1}", [round(pct(I["tr"][nt].mean()), 1), round(pct(RTSpc["tr"][nt].mean()), 1)], [r0, r1])
            chk("T33/F5", f"T33/Fig5 Qwen {f} unrecoverable {u0}->{u1}", [round(100 - pct(I["tr"][nt].mean()), 1), round(100 - pct(RTSpc["tr"][nt].mean()), 1)], [u0, u1])
            chk("T33", f"T33 Qwen {f} accuracy {a0}->{a1}", [round(pct(I["acc"][idx].mean()), 1), round(pct(RTSpc["acc"][idx].mean()), 1)], [a0, a1])
        chk("F5", "Fig5 all families unrecoverable 52.1 -> 10.4; Qwen3 0/288",
            [round(100 - pct(summ(S3["Qwen2.5"])["trr"]), 1), round(100 - pct(summ(RTS)["trr"]), 1), summ(Q3)["unrec"]], [52.1, 10.4, 0])
        chk("T33", "T33 Q3 mean TCE 0.401", Q3pc["tce"].mean(), .401, .0005)
        b = rd("reasoning_anchor/bootstrap_results.parquet")
        row = b[b.apply(lambda r: "tce" in " ".join(map(str, r.values)).lower(), axis=1)].iloc[0]
        lo = [c for c in b.columns if "low" in c][0]; hi = [c for c in b.columns if "high" in c][0]
        chk("T33", "T33 Q3 TCE CI [0.318,0.491] [regenerated CI]", [round(float(row[lo]), 3), round(float(row[hi]), 3)], [.318, .491])
        chk("T33", "T33 Q3 MVR 0.095", mvr(Q3, .05), .095, .0005)
        tk = q3_raw.reasoning_token_count.astype(int)
        chk("T33", "T33 Q3 reasoning tokens mean 452", tk.mean(), 452, .5)
        chk("T33", "T33 Q3 reasoning tokens median 515", tk.median(), 515, .5)
        chk("T33", "T33 Q3 reasoning tokens p05-p95 98-843", [round(float(np.percentile(tk, 5))), round(float(np.percentile(tk, 95)))], [98, 843])
        for f, e in zip(FAMS, (606.7, 629.4, 119.8)):
            chk("T33", f"T33 Q3 {f} mean tokens {e}", tk[q3_raw.family == f].mean(), e, .05)
        rk = rts_raw.generated_token_count.astype(int)
        for f, e in zip(FAMS, (202, 181, 80)):
            chk("T33", f"T33 Qwen RTS {f} mean tokens {e}", rk[rts_raw.family == f].mean(), e, .5)
        # Figure 6 heatmap
        lsw = {k: build(rd(f"labelswap/raw_scores/{f}.parquet"), ds3) for k, f in JUDGES}
        F6 = [("Qwen2.5", "imm", (34, 25, 84, 48)), ("Qwen2.5", "swap", (28, 21, 81, 43)), ("Qwen2.5", "rts", (73, 96, 100, 90)),
              ("Llama", "imm", (29, 31, 21, 27)), ("Llama", "swap", (45, 35, 38, 39)), ("Mistral", "imm", (3, 67, 30, 33)),
              ("Mistral", "swap", (2, 67, 27, 32)), ("Gemma", "imm", (44, 60, 77, 60)), ("Gemma", "swap", (28, 52, 76, 52)), ("Qwen3", "q3", (100, 100, 100, 100))]
        for k, cond, vals in F6:
            c = {"imm": S3.get(k), "swap": lsw.get(k), "rts": RTS, "q3": Q3}[cond]
            pc = per_curve(c)
            got = [round(pct(pc["tr"][(c["fam"] == f) & pc["nt"]].mean())) for f in FAMS] + [round(pct(pc["tr"][pc["nt"]].mean()))]
            chk("F6", f"Fig6 {k} {cond} TRR by family {vals}", got, list(vals))
    block("T33/F5/F6", t33)

    # ================================================================ Table 31, 32, Table 10 label swap
    def t31():
        b = rd("labelswap/bootstrap_results.parquet")
        V = {"Qwen2.5": (47.9, 43.4, -4.5, (-6.9, -2.4), .105, (.037, .185), .977),
             "Llama": (27.1, 39.2, 12.2, (5.9, 18.4), -.043, (-.173, .086), .880),
             "Mistral": (33.3, 31.9, -1.4, (-4.2, 1.4), .645, (.389, .895), .809),
             "Gemma": (60.4, 52.1, -8.3, (-12.8, -3.8), -.099, (-.213, .009), .954)}
        T32 = {"Qwen2.5": [(4.889, 0.000, 28.1, .990), (3.870, .157, 20.8, .969), (1.676, .157, 81.2, .973)],
               "Llama": [(5.000, .287, 44.8, .770), (4.583, -.417, 35.4, .899), (5.000, .000, 37.5, .970)],
               "Mistral": [(2.574, -.417, 2.1, .928), (4.972, 2.000, 66.7, .738), (3.204, .352, 27.1, .760)],
               "Gemma": [(2.815, .213, 28.1, .975), (4.444, -.491, 52.1, .940), (2.528, -.019, 76.0, .948)]}
        ties = {"Qwen2.5": (58, 53), "Llama": (264, 227), "Mistral": (37, 40), "Gemma": (150, 154)}
        unrec = []
        for k, f in JUDGES:
            o, s = S3[k], build(rd(f"labelswap/raw_scores/{f}.parquet"), ds3)
            po, ps = per_curve(o), per_curve(s)
            to, ts = summ(o, po), summ(s, ps)
            e = V[k]
            chk("T31", f"T31 {k} TRR orig {e[0]} / swapped {e[1]}", [round(pct(to["trr"]), 1), round(pct(ts["trr"]), 1)], [e[0], e[1]])
            chk("T31", f"T31 {k} dTRR {e[2]} recomputed", 100 * (ts["trr"] - to["trr"]), e[2], .05)
            chk("T31", f"T31 {k} dTCE {e[4]} recomputed", ts["tce"] - to["tce"], e[4], .0005)
            ag = ((o["M"] >= 0) == (s["M"] >= 0)).mean()
            chk("T31", f"T31 {k} agreement {e[6]}", ag, e[6], .0005)
            mid = rd(f"labelswap/raw_scores/{f}.parquet").model_id.iloc[0]
            bb = b[(b.model_id == mid) & (b.scope == "all")].set_index("statistic")
            chk("T31", f"T31 {k} dTRR CI {e[3]} [regenerated CI]", [round(100 * bb.loc["delta_trr", "ci_low"], 1), round(100 * bb.loc["delta_trr", "ci_high"], 1)], list(e[3]))
            chk("T31", f"T31 {k} dTCE CI {e[5]} [regenerated CI]", [round(bb.loc["delta_tce", "ci_low"], 3), round(bb.loc["delta_tce", "ci_high"], 3)], list(e[5]))
            unrec.append(100 - pct(ts["trr"]))
            for f2, (st, dt, sr, a2) in zip(FAMS, T32[k]):
                idx = o["fam"] == f2; nt = idx & po["nt"]
                chk("T32", f"T32 {k} {f2} swapped TCE {st}", ps["tce"][idx].mean(), st, .0005)
                chk("T32", f"T32 {k} {f2} dTCE {dt}", ps["tce"][idx].mean() - po["tce"][idx].mean(), dt, .0005)
                chk("T32", f"T32 {k} {f2} swapped TRR {sr}", pct(ps["tr"][nt].mean()), sr, .05)
                chk("T32", f"T32 {k} {f2} agreement {a2}", ((o["M"][idx] >= 0) == (s["M"][idx] >= 0)).mean(), a2, .0005)
            eq = lambda c: int((np.diff(c["M"], axis=1) == 0).any(1).sum())
            chk("T32", f"T32 {k} curves with an adjacent exact equality orig/swapped {ties[k]}", [eq(o), eq(s)], list(ties[k]))
        chk("T10", "T10 label swap 47.9-68.1% unrecoverable", [round(min(unrec), 1), round(max(unrec), 1)], [47.9, 68.1])
    block("T31/T32/T10", t31)

    # ================================================================ Table 20, C.3, Table 10 grid
    def t20():
        rows = [("Qwen2.5-14B, immediate", S3["Qwen2.5"], (47.9, 54.5, 6.6, (3.8, 9.7), 47.2, 54.2, 150, 131, 11.5, 8.3)),
                ("Llama-3.1-8B, immediate", S3["Llama"], (27.1, 41.0, 13.9, (9.7, 18.4), 17.4, 35.1, 210, 170, None, None)),
                ("Mistral-7B, immediate", S3["Mistral"], (33.3, 46.2, 12.8, (8.0, 17.7), 19.4, 28.1, 192, 155, 44.2, 23.3)),
                ("Gemma-2-9B, immediate", S3["Gemma"], (60.4, 81.6, 21.2, (16.0, 26.7), 55.6, 78.5, 114, 53, 38.2, 20.6)),
                ("Qwen2.5-14B, RTS", RTS, (89.6, 91.3, 1.7, (0.0, 3.5), 84.7, 87.2, 30, 25, 1.9, 1.0)),
                ("Qwen3-30B-A3B, native", Q3, (100.0, 100.0, 0.0, (0.0, 0.0), 100.0, 100.0, 0, 0, 0.0, 0.0))]
        gr = PH.get("grid_robustness", {})
        ns = []
        for nm, c, e in rows:
            pc = per_curve(c); s9 = summ(c, pc)
            tr5, fs5, _, jc = coarse(c)
            ep, _ = eplus(c)
            ntm = pc["nt"]; epn = ep & ntm
            chk("T20", f"T20 {nm} TRR L9 {e[0]} / L5 {e[1]}", [round(pct(s9["trr"]), 1), round(pct(tr5.mean()), 1)], [e[0], e[1]])
            chk("T20", f"T20 {nm} dTRR {e[2]} recomputed", pct(tr5.mean() - s9["trr"]), e[2], .05)
            ci = gr.get(nm, {}).get("d_trr_ci")
            chk("T20", f"T20 {nm} dTRR CI {e[3]} [regenerated CI]", [round(100 * x, 1) for x in ci] if ci else None, list(e[3]))
            chk("T20", f"T20 {nm} FSRR L9 {e[4]} / L5 {e[5]}", [round(pct(s9["fsrr"]), 1), round(pct(fs5.mean()), 1)], [e[4], e[5]])
            chk("T20", f"T20 {nm} unrecoverable L9 {e[6]} / L5 {e[7]}", [s9["unrec"], int((tr5 == 0).sum())], [e[6], e[7]])
            n_e = int(epn.sum()); ns.append(n_e)
            if e[8] is not None:
                p9 = pct((pc["tr"][epn] == 0).mean())
                tr5_full = np.full(len(jc), np.nan); tr5_full[(jc >= 1) & (jc <= 4)] = tr5
                p5 = pct((tr5_full[epn] == 0).mean())
                chk("T20", f"T20 {nm} Pr(TR=0|E+) L9 {e[8]} / L5 {e[9]}", [round(p9, 1), round(p5, 1)], [e[8], e[9]])
            chk("C.3", f"C.3 {nm} same 288 nontrivial artifacts at both resolutions", int(((jc >= 1) & (jc <= 4)).sum()), 288)
        chk("T20", "T20 E+ counts n = 96, 0, 43, 68, 210, 272", ns, [96, 0, 43, 68, 210, 272])
        u5 = [100 * int((coarse(S3[k])[0] == 0).sum()) / 288 for k, _ in JUDGES]
        chk("T10", "T10/C.3 five-level grid 18-59% unrecoverable (18.4-59.0)", [round(min(u5), 1), round(max(u5), 1)], [18.4, 59.0])
        chk("C.3", "C.3 Gemma unrecoverable share 39.6% -> 18.4%", [round(100 - pct(summ(S3['Gemma'])['trr']), 1), round(min(u5), 1)], [39.6, 18.4])
        p5 = []
        for k in ("Qwen2.5", "Mistral", "Gemma"):
            c = S3[k]; tr5, _, _, jc = coarse(c); ep, _ = eplus(c); full = np.full(len(jc), np.nan); full[(jc >= 1) & (jc <= 4)] = tr5
            p5.append(pct((full[ep & per_curve(c)["nt"]] == 0).mean()))
        chk("C.3", "C.3 8.3-23.3% of E+ artifacts unrecoverable at L=5", [round(min(p5), 1), round(max(p5), 1)], [8.3, 23.3])
        chk("C.3", "C.3 TRR ranking unchanged at L=5 (Gemma, Qwen2.5, Mistral, Llama)",
            [k for _, k in sorted(((-coarse(S3[k])[0].mean(), k) for k, _ in JUDGES))], ["Gemma", "Qwen2.5", "Mistral", "Llama"])
    block("T20/C.3", t20)

    # ================================================================ Tables 24, 26, 30, 29, D.3, Section 5.1 S3 numbers
    def t24():
        V = {"Qwen2.5": (63.0, 3.37, 1.55, 47.9, 77.4, (93, 150)), "Llama": (98.1, 4.90, 3.27, 27.1, 39.3, (57, 210)),
             "Mistral": (29.6, 2.94, 2.61, 33.3, 48.0, (61, 192)), "Gemma": (49.7, 3.36, 2.86, 60.4, 72.2, (44, 114)),
             "RTS": (27.5, 1.52, 0.04, 89.6, 97.2, (23, 30)), "Q3": (0.0, 0.40, 0.40, 100.0, 100.0, (0, 0))}
        allc = dict(S3); allc["RTS"] = RTS; allc["Q3"] = Q3
        r18 = []
        for k, e in V.items():
            c = allc[k]; pc = per_curve(c); s = summ(c, pc); t18, trr18, n18, _, _ = restricted(c)
            chk("T24", f"T24 {k} Fail s=0 {e[0]}", pct(s["l0"]), e[0], .05)
            chk("T24", f"T24 {k} TCE all {e[1]} / 1-8 {e[2]}", [round(s["tce"], 2), round(t18, 2)], [e[1], e[2]])
            chk("T24", f"T24 {k} TRR all {e[3]} / 1-8 {e[4]}", [round(pct(s["trr"]), 1), round(pct(trr18), 1)], [e[3], e[4]])
            chk("T24", f"T24 {k} TR=0 by s=0 {e[5][0]}/{e[5][1]}", [int(pc["l0only"].sum()), s["unrec"]], list(e[5]))
            if k in dict(JUDGES):
                r18.append(100 - pct(trr18))
        chk("T24", "T24 fixed-center TCE on levels 1-8 = 20/9", np.abs(5 - S3["Qwen2.5"]["j"]).mean(), 20 / 9, 1e-12)
        un = [100 - pct(summ(S3[k])["trr"]) for k, _ in JUDGES]
        chk("5.1", "5.1/Abstract S3 40-73% of nontrivial boundaries unrecoverable", [round(min(un)), round(max(un))], [40, 73])
        chk("5.1", "5.1 restricted grid 23-61% unrecoverable", [round(min(r18)), round(max(r18))], [23, 61])
        # Table 26
        T26 = {"Qwen2.5": (3.373, 2.370, 1.907, .886, 47.9, 53.7, 26.9), "Llama": (4.904, 2.963, 2.664, 1.148, 27.1, 35.2, 31.2),
               "Mistral": (2.938, 2.534, 2.241, 1.136, 33.3, 40.7, 29.9), "Gemma": (3.361, 2.515, 1.880, .457, 60.4, 64.8, 8.3)}
        for k, e in T26.items():
            c = S3[k]; ot = otce(c)
            got = [round(summ(c)["tce"], 3), round(oracle_tce(c, np.zeros(len(c["j"]))), 3), round(oracle_tce(c, c["fam"]), 3), round(ot.mean(), 3),
                   round(pct(summ(c)["trr"]), 1), round(pct((ot == 0).mean()), 1), round(pct((ot > 1).mean()), 1)]
            chk("T26", f"T26/Fig4 {k} Raw/OracleG/OracleF/OTCE/TRR/P0/P>1 {e}", got, list(e))
        # Table 30
        T30 = {"Qwen2.5": (.308, .066, .058, .055), "Llama": (.351, .256, .095, .059), "Mistral": (.381, .164, .105, .080),
               "Gemma": (.195, .017, .012, .009), "RTS": (.449, .034, .034, .034), "Q3": (.418, .122, .095, .078)}
        for k, e in T30.items():
            got = [round(mvr(allc[k], d), 3) for d in (0, .01, .05, .10)]
            chk("T30", f"T30 {k} MVR at 0/.01/.05/.10 {e}", got, list(e))
        chk("D.3", "D.3 RTS adjacent steps rising by > 0.01 is 3.4%", pct(mvr(RTS, .01)), 3.4, .05)
        # Table 29 / D.3
        tol = PH.get("tolerance_analysis", {})
        T29 = {"Qwen2.5-14B, immediate": ("Qwen2.5", 47.9, 22.4, 35.4, 16.4, 47.2, 33.3), "Llama-3.1-8B, immediate": ("Llama", 27.1, 19.6, 21.2, 16.8, 17.4, 15.3),
               "Mistral-7B, immediate": ("Mistral", 33.3, 22.4, 27.8, 19.1, 19.4, 15.6), "Gemma-2-9B, immediate": ("Gemma", 60.4, 21.5, 50.7, 19.4, 55.6, 44.8),
               "Qwen2.5-14B, RTS": ("RTS", 89.6, 22.9, 73.3, 3.4, 84.7, 72.2), "Qwen3-30B-A3B, native": ("Q3", 100.0, 22.9, 100.0, 17.8, 100.0, 100.0)}
        for nm, (k, trr, nul, tre, nule, fs, fse) in T29.items():
            s = summ(allc[k]); t = tol.get(nm, {})
            chk("T29", f"T29 {k} strict TRR {trr} / FSRR {fs} recomputed", [round(pct(s["trr"]), 1), round(pct(s["fsrr"]), 1)], [trr, fs])
            for lab, key, e in (("null", "nullTRR_0", nul), ("TRReps", "TRR_0.05", tre), ("null-eps", "nullTRR_0.05", nule), ("FSRR-eps", "FSRR_0.05", fse)):
                chk("T29", f"T29 {k} {lab} {e} [regenerated]", 100 * t.get(key, np.nan), e, .05)
        for k, nm, e in (("Llama", "Llama-3.1-8B, immediate", (7.5, 2.1, 12.7)), ("Mistral", "Mistral-7B, immediate", (11.0, 6.8, 15.1))):
            chk("D.3", f"D.3 {k} TRR above permutation null {e} [regenerated]", [round(100 * x, 1) for x in tol[nm]["TRR_minus_null_0"]], list(e))
        chk("T10", "T10/D.3 Llama tolerance-adjusted gain 4.4 CI [-.3,9.1] [regenerated]",
            [round(100 * x, 1) for x in tol["Llama-3.1-8B, immediate"]["TRR_minus_null_0.05"]], [4.4, -.3, 9.1])
        ims = [100 * tol[n]["TRR_0.05"] for n in list(T29)[:4]]
        chk("D.3", "D.3 5% gap lowers immediate TRR to 21.2-50.7%", [round(min(ims), 1), round(max(ims), 1)], [21.2, 50.7])
        chk("D.3", "D.3 49-79% unrecoverable under the 5% criterion", [round(100 - max(ims)), round(100 - min(ims))], [49, 79])
        lt1 = []
        for k in ("Llama", "Mistral", "Gemma"):
            pc = S3pc[k]; g = pc["trgap"][(pc["tr"] == 1)]
            lt1.append(pct((g < 1).mean()))
        chk("D.3", "D.3 67-81% of strictly recoverable boundaries rest on margin differences below one logit (Llama, Mistral, Gemma)",
            [round(min(lt1)), round(max(lt1))], [67, 81])
        q = S3pc["Qwen2.5"]
        chk("D.3", "D.3 Qwen2.5 numeric-tolerance TRR 84.4, max-violation 25.0",
            [round(pct(q["tr"][(S3["Qwen2.5"]["fam"] == f) & q["nt"]].mean()), 1) for f in ("numeric_tolerance", "max_violation")], [84.4, 25.0])
        m = S3pc["Mistral"]
        chk("D.3", "D.3 Mistral coverage TRR 3.1", pct(m["tr"][(S3["Mistral"]["fam"] == "coverage") & m["nt"]].mean()), 3.1, .05)
        rc10 = sum(int(len(reach_count(mm)) == 10) for k in S3 for mm in S3[k]["M"])
        chk("D.3", "D.3 RC = 10 on 25/1,296 S3 curves", rc10, 25)
        rcq = [len(reach_count(mm)) for mm in Q3["M"]]
        chk("D.3", "D.3 Q3 RC=10 on 0/324, mean RC 4.873", [sum(r == 10 for r in rcq), round(float(np.mean(rcq)), 3)], [0, 4.873])
    block("T24/T26/T29/T30/D.3/5.1", t24)

    def t24rv():
        rv = json.loads((OUT / "posthoc_reviewer/reviewer_results.json").read_text())["A_level0_S3"]
        for nm, k, e in (("Qwen2.5-14B, immediate", "Qwen2.5", (93, 150)), ("Llama-3.1-8B, immediate", "Llama", (57, 210)),
                         ("Mistral-7B, immediate", "Mistral", (61, 192)), ("Gemma-2-9B, immediate", "Gemma", (44, 114))):
            r = rv[nm]
            chk("T24", f"T24 {k} regenerated reviewer_analyses TR=0 by s=0 {e} [regenerated]", [r["tr0_caused_only_by_s0"], r["tr0_total"]], list(e))
            t18, trr18, _, _, _ = restricted(S3[k])
            chk("T24", f"T24 {k} independent levels 1-8 TCE equals reviewer_analyses", t18, r["levels_1_8"]["tce"], 1e-9)
            chk("T24", f"T24 {k} independent levels 1-8 TRR equals reviewer_analyses", trr18, r["levels_1_8"]["trr"], 1e-9)
    block("T24 reviewer cross-check", t24rv)

    def d1ci():
        s2 = PH["s2_tr_split"]
        for nm, e in (("Qwen2.5-14B", (26.5, 41.7)), ("Llama-3.1-8B", (22.1, 43.3)), ("Mistral-7B", (8.0, 21.9)), ("Gemma-2-9B", (11.4, 21.1))):
            ci = s2[nm]["diff_family_ci"]
            chk("D.1", f"D.1 {nm} TR=1 minus TR=0 exact-placement difference CI {e} [regenerated CI]", 100 * ci[0], e[0], .05)
            chk("D.1", f"D.1 {nm} difference CI high {e[1]} [regenerated CI]", 100 * ci[1], e[1], .05)
    block("D.1 CIs", d1ci)

    block("Figures", lambda: figures(W, S3, RTS, Q3, chk, rd))

    # ================================================================ Tables 6, 27, 28, D.2
    def t6():
        V = {"Qwen2.5": (81.4, 33.3, 11.5, 72.4, 60.9, 36.4), "Llama": (0.0, 0.0, None, 72.9, None, 9.9),
             "Mistral": (72.9, 14.9, 44.2, 70.6, 26.4, 18.2), "Gemma": (94.4, 23.6, 38.2, 40.0, 1.8, 22.2)}
        T28 = {"Qwen2.5": (85, 11, 53, 139, -3.18), "Llama": (0, 0, 78, 210, None), "Mistral": (24, 19, 72, 173, .20), "Gemma": (42, 26, 132, 88, -1.22)}
        ep_csv = pd.read_csv(OUT / "endpoint/primary_comparison.csv")
        jm = {"Qwen2.5": "Qwen2.5-14B", "Llama": "Llama-3.1-8B", "Mistral": "Mistral-7B", "Gemma": "Gemma-2-9B"}
        CI27 = {"Qwen2.5": ((32.4, 40.7), (75.2, 87.5), (29.7, 37.3), (43.1, 52.9), (5.5, 18.0)),
                "Llama": ((6.8, 13.3), (0.0, 0.0), (0.0, 0.0), (21.8, 32.2), None),
                "Mistral": ((14.2, 22.2), (62.3, 83.3), (11.3, 18.6), (28.7, 38.0), (29.6, 60.0)),
                "Gemma": ((18.2, 26.5), (88.9, 98.7), (19.4, 28.2), (54.9, 65.9), (27.9, 49.2))}
        DCI = {"Qwen2.5": (-3.57, -2.79), "Mistral": (-.42, .84), "Gemma": (-1.71, -.70)}
        for k, e in V.items():
            c = S3[k]; pc = per_curve(c); ep, flip = eplus(c); nt = pc["nt"]
            rdir = 100 * ep.sum() / flip.sum() if flip.sum() else None
            tsens = pct(ep[nt].mean())
            w = pct((pc["tr"][ep & nt] == 0).mean()) if (ep & nt).any() else None
            wo = pct((pc["tr"][~ep & nt] == 0).mean())
            chk("T6", f"T6/T27 {k} Rdir {e[0]}", None if rdir is None else round(rdir, 1), e[0])
            chk("T6", f"T6/T27 {k} E+ (transition sensitivity) {e[1]}", round(tsens, 1), e[1])
            chk("T6", f"T6/T27 {k} Pr(TR=0|E+) {e[2]}", None if w is None else round(w, 1), e[2])
            chk("T6", f"T6 {k} Pr(TR=0|no E+) {e[3]}", round(wo, 1), e[3])
            chk("T6", f"T6 {k} gap {e[4]}", None if w is None else round(round(wo, 1) - round(w, 1), 1), e[4])
            chk("T27", f"T27 {k} endpoint flip rate {e[5]}", round(pct(flip.mean()), 1), e[5])
            r = ep_csv[ep_csv.judge == jm[k]].iloc[0]
            cols = ("endpoint_flip_rate", "R_dir", "transition_sensitivity", "nontrivial_TRR", "unreachable_given_endpoint_positive")
            for col, ci in zip(cols, CI27[k]):
                if ci is None:
                    continue
                chk("T27", f"T27 {k} {col} CI {ci} [regenerated CI]", [round(100 * r[col + "_ci_low"], 1), round(100 * r[col + "_ci_high"], 1)], list(ci))
            t = T28[k]
            got = [int((ep & nt & (pc["tr"] == 1)).sum()), int((ep & nt & (pc["tr"] == 0)).sum()), int((~ep & nt & (pc["tr"] == 1)).sum()), int((~ep & nt & (pc["tr"] == 0)).sum())]
            chk("T28", f"T28 {k} cross-tab {t[:4]}", got, list(t[:4]))
            if t[4] is not None:
                dm = pc["tce"][ep & nt].mean() - pc["tce"][~ep & nt].mean()
                chk("T28", f"T28 {k} dTCE {t[4]}", dm, t[4], .005)
                chk("T28", f"T28 {k} dTCE CI {DCI[k]} [regenerated CI]",
                    [round(r["delta_mean_TCE_ep_positive_minus_other_ci_low"], 2), round(r["delta_mean_TCE_ep_positive_minus_other_ci_high"], 2)], list(DCI[k]))
        # D.2 flip rate by separation
        for k, a1, a8 in (("Qwen2.5", 12.1, 36.4), ("Mistral", 7.3, 18.2), ("Gemma", 3.8, 22.2)):
            D = S3[k]["M"] >= 0
            fr = lambda d: pct(np.mean([(D[:, s + d] != D[:, s]).mean() for s in range(L - d)]))
            chk("D.2", f"D.2 {k} flip rate {a1} at separation 1 -> {a8} at 8", [round(fr(1), 1), round(fr(8), 1)], [a1, a8])
        D = S3["Llama"]["M"] >= 0
        ep, flip = eplus(S3["Llama"])
        chk("D.2", "D.2 Llama ends with only unexpected endpoint flips", [int(ep.sum()), int(flip.sum()) > 0], [0, True])
    block("T6/T27/T28/D.2", t6)

    # ================================================================ S2 / S1: Tables 5, 23, 25, D.1, Section 5.1
    def s2():
        dt, dc = rd("day2/test_dataset.parquet"), rd("day2/calibration_dataset.parquet")
        T = {k: build(rd(f"day2/raw_scores/test/{f}.parquet"), dt) for k, f in JUDGES}
        Cc = {k: build(rd(f"day2/raw_scores/calibration/{f}.parquet"), dc) for k, f in JUDGES}
        frozen = rj("day2/calibration_parameters.json")
        V5 = {"Qwen2.5": (75.7, .238, 62.3, 3.56, 2.95, 1.07, 49.7), "Mistral": (66.8, .288, 34.3, 2.87, 2.28, 1.65, 33.7),
              "Gemma": (62.8, .363, 51.5, 3.37, 1.97, 1.54, 66.7), "Llama": (54.0, .346, 98.8, 4.92, 2.83, 2.07, 26.7)}
        V25 = {"Qwen2.5": (3.56, 3.22, 2.95, 1.15, .87), "Llama": (4.92, 3.18, 2.83, 1.76, 1.42), "Mistral": (2.87, 3.08, 2.28, 1.81, 1.04), "Gemma": (3.37, 3.25, 1.97, 2.00, 1.19)}
        V23 = {"Qwen2.5": (3.556, 3.216, 2.954), "Llama": (4.920, 3.176, 2.830), "Mistral": (2.867, 3.077, 2.284), "Gemma": (3.373, 3.250, 1.966)}
        D1 = {"Qwen2.5": (145, 49, 143), "Llama": (211, 25, 77), "Mistral": (191, 14, 97), "Gemma": (96, 31, 192)}
        L0 = {"Qwen2.5": (202, 267), "Llama": (320, 322), "Gemma": (167, 293), "Mistral": (111, 283)}
        MVR2 = {"Qwen2.5": .055, "Mistral": .101, "Gemma": .009, "Llama": .092}
        pool = dict(tr1=[0, 0], tr0=[0, 0], l0=[0, 0], inter=[0, 0]); inter_rate = {}; famtce = {}
        for k, _ in JUDGES:
            t, c = T[k], Cc[k]; pt = per_curve(t); s = summ(t, pt)
            fams = c["fam"]
            def shift(groups_cal, groups_test, levels=range(L), keyfn=None):
                """Fit one intercept per group on CAL rows (given levels), apply to TEST margins."""
                Mt = t["M"].copy()
                al = {}
                for g in np.unique(groups_cal):
                    idx = groups_cal == g
                    sel = [lv for lv in levels]
                    al[g] = fit_alpha(c["M"][idx][:, sel].ravel(), c["Y"][idx][:, sel].ravel())
                for g, a in al.items():
                    Mt[groups_test == g] += a
                return Mt, al
            jt = t["j"]
            def tce_of(Mt, cols=range(L)):
                return np.abs(jhat(Mt, cols) - jt)
            Mg, ag = shift(np.zeros(len(c["j"])), np.zeros(len(jt)))
            Mf, af = shift(fams, t["fam"])
            # frozen parameter agreement (global intercept, family intercepts)
            mid = rd(f"day2/raw_scores/test/{dict(JUDGES)[k]}.parquet").model_id.iloc[0]
            fp = frozen["parameters"][mid]
            chk("T5", f"T5 {k} independently refitted global intercept equals frozen S2 parameter", ag[0.0], float(fp["global"]["alpha"] if isinstance(fp["global"], dict) else fp["global"]), 1e-6)
            for f in FAMS:
                chk("T5", f"T5 {k} independently refitted {f} intercept equals frozen S2 parameter", af[f], float(fp["family"][f]["alpha"]), 1e-6)
            # level and level x family: intercept per strictness level
            Ml = t["M"].copy(); Mlf = t["M"].copy()
            for s_ in range(L):
                a = fit_alpha(c["M"][:, s_], c["Y"][:, s_]); Ml[:, s_] = Ml[:, s_] + a
                for f in FAMS:
                    ic, it = fams == f, t["fam"] == f
                    a = fit_alpha(c["M"][ic, s_], c["Y"][ic, s_]); Mlf[it, s_] = Mlf[it, s_] + a
            # corrected on levels 1-8: refit per family on CAL levels 1..8, evaluate first failure in 1..8
            M18 = t["M"].copy()
            for f in FAMS:
                ic, it = fams == f, t["fam"] == f
                a = fit_alpha(c["M"][ic][:, 1:].ravel(), c["Y"][ic][:, 1:].ravel()); M18[it] += a
            e = V5[k]
            chk("T5", f"T5 {k} Acc {e[0]}", pct(s["acc"]), e[0], .05); chk("T5", f"T5 {k} Brier {e[1]}", s["brier"], e[1], .0005)
            chk("T5", f"T5 {k} Fail s=0 {e[2]}", pct(s["l0"]), e[2], .05); chk("T5", f"T5 {k} Raw TCE {e[3]}", s["tce"], e[3], .005)
            famtce[k] = tce_of(Mf).mean()
            chk("T5", f"T5 {k} Corr. TCE {e[4]}", tce_of(Mf).mean(), e[4], .005)
            chk("T5", f"T5 {k} Corr.1-8 TCE {e[5]}", tce_of(M18, range(1, L)).mean(), e[5], .005)
            chk("T5", f"T5 {k} TRR {e[6]}", pct(s["trr"]), e[6], .05)
            g25 = [round(s["tce"], 2), round(tce_of(Mg).mean(), 2), round(tce_of(Mf).mean(), 2), round(tce_of(Ml).mean(), 2), round(tce_of(Mlf).mean(), 2)]
            chk("T25", f"T25 {k} none/global/family/level/levelxfam {V25[k]}", g25, list(V25[k]))
            chk("T23", f"T23 {k} S2 raw/global/family TCE {V23[k]}", [round(s["tce"], 3), round(tce_of(Mg).mean(), 3), round(tce_of(Mf).mean(), 3)], list(V23[k]))
            chk("D.1", f"D.1.1 {k} S2 MVR(.05) {MVR2[k]}", mvr(t, .05), MVR2[k], .0005)
            # D.1 held-out correction by TR
            nt = pt["nt"]; trv = pt["tr"]; tf = tce_of(Mf)
            d1 = D1[k]
            chk("D.1", f"D.1 {k} TR=0 count {d1[0]}, family shift places 0 of them exactly", [int((trv[nt] == 0).sum()), int(((trv == 0) & nt & (tf == 0)).sum())], [d1[0], 0])
            chk("D.1", f"D.1 {k} family shift places {d1[1]}/{d1[2]} TR=1 boundaries exactly", [int(((trv == 1) & nt & (tf == 0)).sum()), int((trv[nt] == 1).sum())], [d1[1], d1[2]])
            mis = s["tce"] > 0
            chk("D.1", f"D.1.1 {k} misplaced boundaries failing first at s=0 {L0[k]}", [int(((pt["tce"] > 0) & pt["l0fail"]).sum()), int((pt["tce"] > 0).sum())], list(L0[k]))
            tlf = tce_of(Mlf)
            pool["tr1"][0] += int(((trv == 1) & nt & (tlf == 0)).sum()); pool["tr1"][1] += int((trv[nt] == 1).sum())
            pool["tr0"][0] += int(((trv == 0) & nt & (tlf == 0)).sum()); pool["tr0"][1] += int((trv[nt] == 0).sum())
            l0o = pt["l0only"]; inter = (trv == 0) & nt & ~l0o
            pool["l0"][0] += int((l0o & (tlf == 0)).sum()); pool["l0"][1] += int(l0o.sum())
            pool["inter"][0] += int((inter & (tlf == 0)).sum()); pool["inter"][1] += int(inter.sum())
            inter_rate[k] = pct((tlf[inter] == 0).mean())
        chk("D.1", "D.1.1 level x family places 178/509 TR=1 and 186/643 TR=0 boundaries", [pool["tr1"], pool["tr0"]], [[178, 509], [186, 643]])
        chk("D.1", "D.1.1 TR=0: 103/263 level-0-only and 83/380 interior placed", [pool["l0"], pool["inter"]], [[103, 263], [83, 380]])
        chk("D.1", "D.1.1 interior placement rate by judge 11.1/19.0/28.0/25.4",
            [round(inter_rate[k], 1) for k in ("Qwen2.5", "Llama", "Mistral", "Gemma")], [11.1, 19.0, 28.0, 25.4])
        chk("5.1", "5.1 shared family cutoff places 23% of recoverable boundaries", round(100 * sum(D1[k][1] for k in D1) / sum(D1[k][2] for k in D1)), 23)
        chk("5.1", "5.1 per-level family calibration places 29% of unrecoverable", round(100 * pool["tr0"][0] / pool["tr0"][1]), 29)
        chk("5.1", "5.1 76% of Qwen2.5 boundary errors first fail at level zero", round(100 * 202 / 267), 76)
        chk("5.1", "5.1 Qwen2.5 accuracy advantage over fixed center 0.4 points", pct(summ(T["Qwen2.5"])["acc"]) - 100 * 61 / 81, 0.4, .05)
        l0s = [pct(summ(T[k])["l0"]) for k, _ in JUDGES]
        chk("5.1", "5.1 all four judges reject level zero on 34-99% of curves", [round(min(l0s)), round(max(l0s))], [34, 99])
        red = [summ(T[k])["tce"] - famtce[k] for k, _ in JUDGES]
        chk("5.1", "5.1 family calibration reduces TCE by 0.58-2.09 levels", [round(min(red), 2), round(max(red), 2)], [0.58, 2.09])
        chk("D.1", "D.1.1 global-shift order Mistral 3.08, Llama 3.18, Qwen2.5 3.22, Gemma 3.25", [round(V25[k][1], 2) for k in ("Mistral", "Llama", "Qwen2.5", "Gemma")], [3.08, 3.18, 3.22, 3.25])
        # Table 23 S1
        d1 = rd("day1/formal_dataset.parquet")
        V23a = {"Qwen2.5": (.056, 3.543, 76.03, .232), "Llama": (.091, 4.944, 53.36, .347), "Mistral": (.107, 2.858, 66.98, .287), "Gemma": (.010, 3.380, 63.07, .359)}
        for k, f in JUDGES:
            c = build(rd(f"day1/raw_scores/{f}.parquet"), d1); s = summ(c)
            e = V23a[k]
            chk("T23", f"T23 S1 {k} MVR/TCE/Acc/Brier {e}", [round(mvr(c, .05), 3), round(s["tce"], 3), round(pct(s["acc"]), 2), round(s["brier"], 3)], list(e))
        j = build(rd("day1/raw_scores/qwen2_5_14b_instruct.parquet"), d1)["j"]
        Yt = (np.arange(L)[None, :] < j[:, None])
        refs = {"fixed center": 5, "always met": L, "always not met": 0}
        for nm, c_ in refs.items():
            jh = np.full(len(j), c_); acc = ((np.arange(L)[None, :] < jh[:, None]) == Yt).mean()
            e = {"fixed center": (2.222, 75.31), "always met": (4.000, 55.56), "always not met": (5.000, 44.44)}[nm]
            chk("T23", f"T23 {nm} TCE/accuracy {e}", [round(np.abs(jh - j).mean(), 3), round(100 * acc, 2)], list(e))
        rtce = np.mean([np.abs(cc - j).mean() for cc in range(1, L + 1)])
        racc = np.mean([((np.arange(L)[None, :] < cc) == Yt).mean() for cc in range(1, L + 1)])
        chk("T23", "T23 uniform random crossing expected TCE 2.963 (80/27), accuracy 67.08 (163/243)", [round(rtce, 3), round(100 * racc, 2)], [2.963, 67.08])
        chk("4", "Section 4 fixed-center reference TCE 20/9 and 75.31% accuracy", [np.abs(5 - j).mean(), round(100 * (((np.arange(L)[None, :] < 5) == Yt).mean()), 2)], [20 / 9, 75.31])
        rv = json.loads((OUT / "posthoc_reviewer/reviewer_results.json").read_text())
        nm = {"Qwen2.5": "Qwen2.5-14B", "Llama": "Llama-3.1-8B", "Mistral": "Mistral-7B", "Gemma": "Gemma-2-9B"}
        for k in nm:
            B = rv["B_S2_heldout_calibration"][nm[k]]
            got = [round(B[x]["tce"], 2) for x in ("none", "global", "family", "level", "level_x_family")]
            chk("T25", f"T25 {k} regenerated reviewer_analyses TCE {V25[k]} [regenerated]", got, list(V25[k]))
            chk("T5", f"T5 {k} Corr.1-8 {V5[k][5]} [regenerated reviewer_analyses]", B["levels_1_8"]["tce_family_refit"], V5[k][5], .005)
            chk("T5", f"T5 {k} reviewer_analyses confirms frozen global/family intercepts [regenerated]", [B["check"]["global_alpha_matches"], B["check"]["family_alpha_matches"]], [True, True])
        sp = json.loads((OUT / "posthoc_reviewer/reviewer_split.json").read_text())["pooled"]
        chk("D.1", "D.1.1 regenerated reviewer_split pooled 178/509, 103/263, 83/380 [regenerated]",
            [sp["fixed_TR1"], sp["n_TR1"], sp["fixed_TR0_only_s0"], sp["n_TR0_only_s0"], sp["fixed_TR0_interior"], sp["n_TR0_interior"]], [178, 509, 103, 263, 83, 380])
        Cb = rv["C_S2_bootstrap"]
        IV = {"Qwen2.5": ((75.7, 73.7, 77.8), (2.95, 2.70, 3.20), (49.7, 44.8, 54.6)), "Mistral": ((66.8, 64.3, 69.3), (2.28, 2.09, 2.48), (33.7, 29.1, 38.3)),
              "Gemma": ((62.8, 60.2, 65.4), (1.97, 1.79, 2.15), (66.7, 61.3, 71.9)), "Llama": ((54.0, 51.4, 56.6), (2.83, 2.59, 3.08), (26.7, 21.8, 32.0))}
        for k, (a, t, r) in IV.items():
            c = Cb[nm[k]]
            for lab, key, e, sc, tol in (("accuracy", "acc", a, 100, .05), ("recalibrated TCE", "tce_fam", t, 1, .005), ("TRR", "trr", r, 100, .05)):
                chk("D.1", f"D.1.1 {k} {lab} {e[0]} CI [{e[1]},{e[2]}] [regenerated CI]", [sc * c[key]["est"], sc * c[key]["ci"][0], sc * c[key]["ci"][1]][0], e[0], tol)
                chk("D.1", f"D.1.1 {k} {lab} CI low {e[1]} [regenerated CI]", sc * c[key]["ci"][0], e[1], tol)
                chk("D.1", f"D.1.1 {k} {lab} CI high {e[2]} [regenerated CI]", sc * c[key]["ci"][1], e[2], tol)
        for lab, key, e, sc, tol in (("Qwen2.5 accuracy minus fixed center", "qwen_acc_minus_center", (0.4, -1.6, 2.5), 100, .05),
                                     ("Qwen2.5 minus Llama recalibrated TCE", "qwen_minus_llama_tce_fam", (.12, -.20, .44), 1, .005),
                                     ("Gemma recalibrated TCE minus reference", "gemma_tce_fam_minus_center", (-.26, -.43, -.08), 1, .005),
                                     ("Qwen2.5 minus Gemma Brier", "qwen_minus_gemma_brier", (-.124, -.154, -.095), 1, .0005)):
            chk("D.1", f"D.1.1/5.1 {lab} {e[0]} [regenerated]", sc * Cb[key]["est"], e[0], tol)
            chk("D.1", f"D.1.1/5.1 {lab} CI low {e[1]} [regenerated CI]", sc * Cb[key]["ci"][0], e[1], tol)
            chk("D.1", f"D.1.1/5.1 {lab} CI high {e[2]} [regenerated CI]", sc * Cb[key]["ci"][1], e[2], tol)
        # S2 two-stage bootstrap intervals (D.1.1)
        b = rd("day2/bootstrap_results.parquet")
        chk("D.1", "D.1.1 two-stage bootstrap file present with 5,000 replicates [regenerated]",
            int(b[[c for c in b.columns if "repl" in c][0]].max()) if any("repl" in c for c in b.columns) else None, 5000)
    block("T5/T23/T25/D.1/5.1", s2)

    # ================================================================ Section 5.1 discrimination, AUROC
    def disc():
        d = json.loads((OUT / "disc.json").read_text())
        r = {k: v for k, v in d.items() if isinstance(v, dict)}
        sh = [100 * v["share_TR0_with_acc_ge_7of9"] for v in r.values()]
        au = [v[k] for v in r.values() for k in ("AUROC_low_accuracy_predicts_TR0", "AUROC_high_brier_predicts_TR0")]
        chk("5.1", "5.1 33-59% of unrecoverable artifacts have >= 7/9 correct [regenerated]", [round(min(sh)), round(max(sh))], [33, 59])
        chk("5.1", "5.1 AUROC .45-.67 [regenerated]", [round(min(au), 2), round(max(au), 2)], [.45, .67])
        # independent recomputation of the share
        for k in ("Gemma", "Qwen2.5"):
            pc = S3pc[k]; idx = pc["nt"] & (pc["tr"] == 0)
            chk("5.1", f"5.1 {k} share of TR=0 with >= 7/9 correct recomputed", pct((pc["acc"][idx] >= 7 / 9 - 1e-12).mean()),
                100 * r[{"Gemma": "google/gemma-2-9b-it", "Qwen2.5": "Qwen/Qwen2.5-14B-Instruct"}[k]]["share_TR0_with_acc_ge_7of9"], 1e-9)
    block("5.1 discrimination", disc)


def pe_ci(contrast, metric, A):
    pe = pd.read_csv(A / "qwen_scale_ablation/paired_effects.csv")
    r = pe[(pe.contrast == contrast) & (pe.metric == metric)].iloc[0]
    return (r.ci_low, r.ci_high)


def fam_losses(SCpc, SC):
    a, b = SCpc["7B"], SCpc["14B"]
    out = {}
    for f in FAMS:
        idx = (SC["7B"]["fam"] == f) & a["nt"]
        out[f] = int(((a["tr"][idx] == 1) & (b["tr"][idx] == 0)).sum())
    return out


# ---------------------------------------------------------------- figures (values hard-coded in make_figures.py)
FIGSRC = []  # the release copy is found at <work>/figures/make_figures.py


def _fig_literals(path):
    import ast
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    out = {}

    def lit(node):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "array":
            return lit(node.args[0])
        if isinstance(node, ast.Dict):
            return {lit(k): lit(v) for k, v in zip(node.keys, node.values)}
        if isinstance(node, (ast.List, ast.Tuple)):
            return [lit(e) for e in node.elts]
        return ast.literal_eval(node)
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
        for st in ast.walk(fn):
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                try:
                    out[(fn.name, st.targets[0].id)] = lit(st.value)
                except Exception:
                    pass
    return out, Path(path).read_text(encoding="utf-8")


def figures(W, S3, RTS, Q3, chk, rd):
    import re
    src = next((p for p in [Path(W) / "figures/make_figures.py", Path(W).parent / "figures/make_figures.py"] + [Path(x) for x in FIGSRC] if Path(p).is_file()), None)
    if src is None:
        chk("FIG", "FIG make_figures.py available", None, "present"); return
    lit, text = _fig_literals(src)
    # FIG2: theorem illustration (script fig_theorem)
    curves = lit[("fig_theorem", "curves")]; js = lit[("fig_theorem", "jstar")]
    for title, M in curves.items():
        M = np.array(M, float); prior = M[:js]
        status = "reachable" if M[js] < prior.min() else ("inversion" if (prior < M[js]).any() else "tie")
        want = "reachable" if "reachable:" in title and "unreachable" not in title else ("inversion" if "earlier level lies below" in title else "tie")
        chk("FIG2", f"FIG2 panel {title.splitlines()[0]} curve is {want} at j*={js}", status, want)
    # recomputed references
    d1 = rd("day1/formal_dataset.parquet")
    S1 = {k: build(rd(f"day1/raw_scores/{f}.parquet"), d1) for k, f in JUDGES}
    nmap = {"Qwen2.5-14B": "Qwen2.5", "Llama-3.1-8B": "Llama", "Mistral-7B": "Mistral", "Gemma-2-9B": "Gemma"}
    dt, dc = rd("day2/test_dataset.parquet"), rd("day2/calibration_dataset.parquet")
    for full, k in nmap.items():
        x, y = lit[("fig_acc_vs_tce", "raw")][full]
        s = summ(S1[k])
        chk("FIG3", f"FIG3 {full} S1 circle TCE {x}", s["tce"], x, .0005); chk("FIG3", f"FIG3 {full} S1 circle accuracy {y}", pct_(s["acc"]), y, .005)
        f_ = dict(JUDGES)[k]
        t, c = build(rd(f"day2/raw_scores/test/{f_}.parquet"), dt), build(rd(f"day2/raw_scores/calibration/{f_}.parquet"), dc)
        Mf = t["M"].copy()
        for fam in FAMS:
            Mf[t["fam"] == fam] += fit_alpha(c["M"][c["fam"] == fam].ravel(), c["Y"][c["fam"] == fam].ravel())
        x, y = lit[("fig_acc_vs_tce", "fam")][full]
        chk("FIG3", f"FIG3 {full} S2 family-corrected square TCE {x}", np.abs(jhat(Mf) - t["j"]).mean(), x, .0005)
        chk("FIG3", f"FIG3 {full} S2 family-corrected square accuracy {y}", 100 * ((Mf >= 0).astype(int) == t["Y"]).mean(), y, .005)
    refs = lit[("fig_acc_vs_tce", "refs")]
    j = S1["Qwen2.5"]["j"]; Yt = (np.arange(L)[None, :] < j[:, None])
    for nm, c_ in (("fixed centre ($\\hat j=5$)", 5), ("always met", L), ("always not met", 0)):
        key = next(kk for kk in refs if kk.startswith(nm.split(" (")[0]))
        jh = np.full(len(j), c_)
        chk("FIG3", f"FIG3 reference {key} TCE/accuracy {refs[key]}", [round(np.abs(jh - j).mean(), 3), round(100 * ((np.arange(L)[None, :] < jh[:, None]) == Yt).mean(), 2)], list(refs[key]))
    rtce = np.mean([np.abs(cc - j).mean() for cc in range(1, L + 1)]); racc = 100 * np.mean([((np.arange(L)[None, :] < cc) == Yt).mean() for cc in range(1, L + 1)])
    chk("FIG3", f"FIG3 reference random crossing {refs['random crossing']}", [round(rtce, 3), round(racc, 2)], list(refs["random crossing"]))
    pts = [tuple(map(float, m)) for m in re.findall(r"ax\.scatter\(([0-9.]+),\s*([0-9.]+),", text)]
    q, r_ = summ(S3["Qwen2.5"]), summ(RTS); q3 = per_curve(Q3)
    q3acc = np.mean([q3["acc"][Q3["fam"] == f].mean() for f in FAMS])
    want = {(3.373, 76.78): (q["tce"], pct_(q["acc"])), (1.522, 96.50): (r_["tce"], pct_(r_["acc"])), (0.401, 91.56): (q3["tce"].mean(), 100 * q3acc)}
    for (x, y) in pts:
        if (x, y) in want:
            ax_, ay = want[(x, y)]
            chk("FIG3", f"FIG3 point ({x}, {y}) TCE", ax_, x, .0005); chk("FIG3", f"FIG3 point ({x}, {y}) accuracy", ay, y, .005)
        else:
            chk("FIG3", f"FIG3 point ({x}, {y}) has a recomputed source", None, "known point")
    chk("FIG3", "FIG3 Qwen3 accuracy 91.56 is the mean of the three family accuracies (pooled is equal: equal family sizes)", round(100 * q3["acc"].mean(), 2), 91.56)
    # FIG4: oracle hierarchy
    H = lit[("fig_hierarchy", "H")]
    for full, k in nmap.items():
        c = S3[k]
        got = [summ(c)["tce"], oracle_tce(c, np.zeros(len(c["j"]))), oracle_tce(c, c["fam"]), otce(c).mean()]
        for lab, a, e in zip(("raw", "oracle-G", "oracle-F", "oracle-A"), got, H[full]):
            chk("FIG4", f"FIG4 {full} {lab} {e}", a, e, .0005)
    m = re.search(r"ax\.scatter\(\[0\], \[([0-9.]+)\]", text)
    chk("FIG4", f"FIG4 RTS triangle {m.group(1)}", summ(RTS)["tce"], float(m.group(1)), .0005)
    for v in [x for x in re.findall(r"axhline\(([0-9.]+),", text) if x in ("2.222", "2.963")]:
        chk("FIG4", f"FIG4 reference line {v}", {"2.222": 20 / 9, "2.963": 80 / 27}.get(v), float(v), .0005)
    # FIG5: ablation by family
    imm, rts = lit[("fig_ablation", "imm")], lit[("fig_ablation", "rts")]
    for i, f in enumerate(FAMS + ["all"]):
        for lab, c, vals in (("immediate", S3["Qwen2.5"], imm), ("RTS", RTS, rts)):
            pc = per_curve(c); idx = pc["nt"] & ((c["fam"] == f) if f != "all" else True)
            chk("FIG5", f"FIG5 {lab} {f} unreachable {vals[i]}", 100 * (pc["tr"][idx] == 0).mean(), vals[i], .005)
    chk("FIG5", "FIG5 Qwen3 anchor 0/288 unreachable", int((per_curve(Q3)["tr"][per_curve(Q3)["nt"]] == 0).sum()), 0)
    # FIG6: heatmap
    rows = lit[("fig_reachability", "rows")]
    lsw = {k: build(rd(f"labelswap/raw_scores/{f}.parquet"), rd("day3/test_dataset.parquet")) for k, f in JUDGES}
    for row in rows:
        label, vals = row[0], row[1:]
        k = next((v for kk, v in nmap.items() if label.startswith(kk)), None)
        c = Q3 if label.startswith("Qwen3") else RTS if "reason-then-score" in label else lsw[k] if "swapped" in label else S3[k]
        pc = per_curve(c)
        for f, e in zip(FAMS + ["all"], vals):
            idx = pc["nt"] & ((c["fam"] == f) if f != "all" else True)
            chk("FIG6", f"FIG6 {label} {f} TRR {e}", 100 * pc["tr"][idx].mean(), e, .05)


def pct_(x):
    return 100 * float(x)
