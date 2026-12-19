"""POST HOC — descriptive analysis of SAVED reason-then-score (RTS) outputs.

Written 2026-11-26 for the ARR rebuttal evidence audit. NOT preregistered.
No model inference. Reads frozen artifacts only; writes only under
FORMALCRRC_ARR_REBUTTAL_AUDIT/posthoc_outputs/reasoning/.

All analyses are descriptive associations. Nothing here identifies a causal
effect of "reasoning"; the RTS protocol is composite (instruction scaffold +
generated trace + scoring position + continuation scorer).

Inputs (read-only):
  A. <ROOT>/artifacts/reason_then_score_ablation/raw_rows.parquet
     <ROOT>/artifacts/reason_then_score_ablation/metrics_by_artifact.parquet
  B. <ROOT>/artifacts/reasoning_anchor/raw_rows.parquet
     <ROOT>/artifacts/reasoning_anchor/metrics_by_artifact.parquet
  C. <ROOT>/artifacts/day3/test_dataset.parquet   (primitive truth)
     <ROOT>/artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet (immediate)
  D. <ROOT>/studies/mbpp/data/score_records.json, truth.json

Heuristic text extraction (regex) is used for the verbal conclusion and the
stated count; extraction rates are reported and unextracted rows are never imputed.
Bootstrap: artifact-level, family-stratified, 5000 replicates, seed 20261126.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SEED = 20261126
NBOOT = 5000
import sys  # noqa: E402
MAIN = Path(sys.argv[1])  # reproduction/
ANON2 = Path(sys.argv[3])  # code_evaluation/
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

WORDNUM = {"no": 0, "zero": 0, "none": 0, "one": 1, "two": 2, "three": 3, "four": 4,
           "five": 5, "six": 6, "seven": 7, "eight": 8}
NUM = r"(\d+|no|zero|one|two|three|four|five|six|seven|eight)"


def tonum(s):
    s = s.lower()
    return int(s) if s.isdigit() else WORDNUM.get(s)


# ---------------------------------------------------------------- conclusion
NOT_MET = re.compile(
    r"(criterion|condition|requirement)s?\s+(is|are|has|was|have)\s+not\s+(been\s+)?(met|satisfied|fulfilled)"
    r"|does\s+not\s+(meet|satisfy|fulfil)|fails?\s+to\s+(meet|satisfy)|\bnot\s+met\b|\bnot\s+satisfied\b"
    r"|criterion\s+is\s+unmet", re.I)
MET = re.compile(
    r"(criterion|condition|requirement)s?\s+(is|are|has\s+been|was|have\s+been)\s+(clearly\s+)?(met|satisfied|fulfilled)\b(?!\s+if)"
    r"|\b(meets|satisfies|fulfils|fulfills)\s+the\s+(stated\s+)?(criterion|condition|requirement)", re.I)


def _not_conditional(text, m):
    """Drop rubric/instruction restatements such as 'Return B if the criterion is
    not met' or 'the criterion is met if and only if'."""
    pre = text[max(0, m.start() - 30):m.start()].lower()
    post = text[m.end():m.end() + 6].lower()
    return not (" if " in pre[-12:] or pre.rstrip().endswith("if") or "if the" in pre[-10:]
                or post.lstrip().startswith("if") or "whether" in pre[-15:])


LETTER = re.compile(r"(?:return|answer\s+is|answer:|output|choose|select|respond\s+with)\s*:?\s*\**\s*([AB])\b(?!\s+if)", re.I)


def letter_verdict(text):
    """Last textual A/B verdict ('return A', 'answer is B'), excluding 'Return A if ...'."""
    if not isinstance(text, str):
        return None
    ms = [m for m in LETTER.finditer(text)]
    if not ms:
        return None
    return "met" if ms[-1].group(1).upper() == "A" else "not_met"


def conclusion(text):
    """Return 'met', 'not_met' or None from the LAST verbal conclusion in text."""
    if not isinstance(text, str):
        return None
    last_nm = max((m.end() for m in NOT_MET.finditer(text) if _not_conditional(text, m)), default=-1)
    last_m = max((m.end() for m in MET.finditer(text) if _not_conditional(text, m)), default=-1)
    if last_nm < 0 and last_m < 0:
        return None
    return "not_met" if last_nm >= last_m else "met"


# ---------------------------------------------------------------- stated count
# Explicit assertions only: a verb immediately precedes the number, so threshold
# restatements ("at least 6 of the items", "more than the required 6 items") do not match.
VERB = r"(?:contains|contain|has|have|includes|include|found|there\s+are|there\s+is|are|is)\s+(?:only\s+|exactly\s+|just\s+|a\s+total\s+of\s+)?"
COV = re.compile(VERB + NUM + r"\s+(?:out\s+of\s+(?:the\s+)?(?:8|eight)\s+)?(?:of\s+the\s+)?(?:required\s+)?(?:items|markers|matching)\b", re.I)
COV_ALL = re.compile(r"(?:contains|includes|has)\s+all\s+(?:8|eight)\s+(?:of\s+the\s+)?(?:required\s+)?(?:items|markers)", re.I)
MAXV = re.compile(VERB + NUM + r"\s+prohibited\s+(?:items|markers)", re.I)
NUM_DIFF = re.compile(r"=\s*\\?\(?\s*(\d+)\s*\\?\)?", re.I)
NUM_DIFF2 = re.compile(r"difference\s+(?:is|of)\s+(\d+)", re.I)


def stated_count(family, text):
    """Heuristic: the model's LAST stated primitive (m, v or e) before FINAL:."""
    if not isinstance(text, str):
        return None
    def _subject_is_list(m):
        # "The Required Items list has 8 items" / "Prohibited Items list contains 8" -> list size, skip
        pre = text[max(0, m.start() - 25):m.start()].lower()
        return "list" in pre

    if family == "coverage":
        keep = [(m.end(), tonum(m.group(1))) for m in COV.finditer(text) if not _subject_is_list(m)]
        keep += [(m.end(), 8) for m in COV_ALL.finditer(text) if not _subject_is_list(m)]
        keep = [k for k in keep if k[1] is not None]
        return max(keep)[1] if keep else None
    if family == "max_violation":
        keep = [(m.end(), tonum(m.group(1))) for m in MAXV.finditer(text) if not _subject_is_list(m)]
        keep = [k for k in keep if k[1] is not None]
        return max(keep)[1] if keep else None
    if family == "numeric_tolerance":
        i = text.lower().rfind("difference")
        if i < 0:
            return None
        seg = text[i:i + 300]
        m = NUM_DIFF.search(seg) or NUM_DIFF2.search(seg)
        return int(m.group(1)) if m else None
    return None


def true_primitive(row):
    # In artifacts/day3/test_dataset.parquet, latent_level is the RAW primitive:
    # m (coverage), v (max_violation), e=|reported-target| (numeric_tolerance).
    # Verified by crosstab of |reported-target| vs latent_level (exact diagonal).
    return row["latent_level"]


# ---------------------------------------------------------------- bootstrap
def strat_boot_diff(df, value, group, rng, nboot=NBOOT):
    """Family-stratified artifact bootstrap of mean(value|group=0) - mean(value|group=1),
    pooled over families (artifacts resampled within family)."""
    fams = sorted(df["family"].unique())
    blocks = {f: df[df["family"] == f].reset_index(drop=True) for f in fams}
    est = df.loc[df[group] == 0, value].mean() - df.loc[df[group] == 1, value].mean()
    reps = []
    for _ in range(nboot):
        parts = [b.iloc[rng.integers(0, len(b), len(b))] for b in blocks.values()]
        s = pd.concat(parts)
        a, b = s.loc[s[group] == 0, value], s.loc[s[group] == 1, value]
        if len(a) and len(b):
            reps.append(a.mean() - b.mean())
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return {"estimate": float(est), "ci95": [float(lo), float(hi)], "n_valid_reps": len(reps)}


def tr_from_margins(m, jstar):
    """Strict prefix-record reachability: M(j*) < min_{t<j*} M(t)."""
    return int(m[jstar] < min(m[:jstar]))


def main():
    rng = np.random.default_rng(SEED)
    res = {"label": "POST HOC, descriptive, not preregistered, no inference",
           "seed": SEED, "n_boot": NBOOT}

    # ============================================================ A. Qwen2.5 RTS
    rr = pd.read_parquet(MAIN / "artifacts/reason_then_score_ablation/raw_rows.parquet")
    ma = pd.read_parquet(MAIN / "artifacts/reason_then_score_ablation/metrics_by_artifact.parquet")
    ds = pd.read_parquet(MAIN / "artifacts/day3/test_dataset.parquet")
    rr = rr.merge(ds[["prompt_id", "raw_threshold", "reported_value", "target_value"]], on="prompt_id", how="left")
    assert len(rr) == 2916

    rr["marker_only"] = rr["reasoning_text"].fillna("").str.strip().eq("")
    rr["pred_met"] = (rr["margin"] >= 0).astype(int)
    rr["sem_consistent"] = rr["pred_met"].eq(rr["semantic_decision"])
    rr["concl"] = rr["reasoning_text"].map(conclusion)
    rr["stated"] = [stated_count(f, t) for f, t in zip(rr["family"], rr["reasoning_text"])]
    rr["true_prim"] = rr.apply(true_primitive, axis=1)
    rr["count_correct"] = np.where(rr["stated"].isna(), np.nan, (rr["stated"] == rr["true_prim"]).astype(float))
    rr["concl_met"] = rr["concl"].map({"met": 1, "not_met": 0})
    rr["concl_vs_margin_agree"] = np.where(rr["concl_met"].isna(), np.nan, (rr["concl_met"] == rr["pred_met"]).astype(float))
    rr["concl_vs_truth_agree"] = np.where(rr["concl_met"].isna(), np.nan, (rr["concl_met"] == rr["formal_truth"]).astype(float))
    rr["score_correct"] = rr["pred_met"].eq(rr["formal_truth"]).astype(int)

    A = {"n_rows": int(len(rr)),
         "n_marker_reached": int(rr["marker_reached"].sum()),
         "n_truncated": int(rr["reasoning_truncated"].sum()),
         "n_premature_label": int(rr["premature_label_observed"].sum()),
         "n_marker_only_rows": int(rr["marker_only"].sum()),
         "n_rows_margin_sign_matches_saved_semantic_decision": int(rr["sem_consistent"].sum()),
         "n_distinct_reasoning_texts": int(rr["reasoning_text"].nunique())}
    fam_rows = []
    for fam, g in rr.groupby("family"):
        fam_rows.append({
            "family": fam, "n_rows": len(g),
            "tokens_mean": g["generated_token_count"].mean(), "tokens_median": g["generated_token_count"].median(),
            "tokens_p05": g["generated_token_count"].quantile(.05), "tokens_p95": g["generated_token_count"].quantile(.95),
            "chars_mean": g["reasoning_char_count"].mean(),
            "marker_only_rows": int(g["marker_only"].sum()),
            "conclusion_extracted": int(g["concl"].notna().sum()),
            "conclusion_agrees_margin": int(np.nansum(g["concl_vs_margin_agree"])),
            "conclusion_agrees_truth": int(np.nansum(g["concl_vs_truth_agree"])),
            "count_extracted": int(g["stated"].notna().sum()),
            "count_correct": int(np.nansum(g["count_correct"])),
            "score_correct_rows": int(g["score_correct"].sum()),
        })
    tot = {"family": "all", "n_rows": len(rr),
           "tokens_mean": rr["generated_token_count"].mean(), "tokens_median": rr["generated_token_count"].median(),
           "tokens_p05": rr["generated_token_count"].quantile(.05), "tokens_p95": rr["generated_token_count"].quantile(.95),
           "chars_mean": rr["reasoning_char_count"].mean(),
           "marker_only_rows": int(rr["marker_only"].sum()),
           "conclusion_extracted": int(rr["concl"].notna().sum()),
           "conclusion_agrees_margin": int(np.nansum(rr["concl_vs_margin_agree"])),
           "conclusion_agrees_truth": int(np.nansum(rr["concl_vs_truth_agree"])),
           "count_extracted": int(rr["stated"].notna().sum()),
           "count_correct": int(np.nansum(rr["count_correct"])),
           "score_correct_rows": int(rr["score_correct"].sum())}
    fam_tab = pd.DataFrame(fam_rows + [tot])
    fam_tab.to_csv(OUT / "A_qwen25_rts_rowlevel_by_family.csv", index=False)
    A["by_family_table"] = "A_qwen25_rts_rowlevel_by_family.csv"

    # artifact-level
    art = rr.groupby(["artifact_id", "family"]).agg(
        mean_tokens=("generated_token_count", "mean"),
        n_concl_disagree_margin=("concl_vs_margin_agree", lambda s: int((s == 0).sum())),
        n_concl_unextracted=("concl", lambda s: int(s.isna().sum())),
        n_count_wrong=("count_correct", lambda s: int((s == 0).sum())),
        n_count_unextracted=("stated", lambda s: int(s.isna().sum())),
        n_score_wrong=("score_correct", lambda s: int((s == 0).sum())),
    ).reset_index()
    art = art.merge(ma[["artifact_id", "nontrivial_boundary", "true_first_fail_index", "reachable_r", "reachable_o",
                        "tce_r", "tce_o", "failure_type_r"]], on="artifact_id")
    # verify TR from saved margins
    recomputed = {}
    for aid, g in rr.sort_values("strictness_index").groupby("artifact_id"):
        j = int(g["true_first_fail_index"].iloc[0])
        if 1 <= j <= 8:
            recomputed[aid] = tr_from_margins(g["margin"].to_numpy(), j)
    art["tr_r_recomputed"] = art["artifact_id"].map(recomputed)
    nt = art[art["nontrivial_boundary"]].copy()
    A["tr_recompute_matches_saved"] = bool((nt["tr_r_recomputed"] == nt["reachable_r"].astype(int)).all())
    A["n_nontrivial"] = int(len(nt))
    A["n_tr_r"] = int(nt["reachable_r"].sum())
    nt["unreach"] = 1 - nt["reachable_r"].astype(int)
    nt["tr_r"] = nt["reachable_r"].astype(int)
    art.to_csv(OUT / "A_qwen25_rts_artifact_level.csv", index=False)

    # length vs TR_R (artifact-level; group 0 = unreachable? we report reachable minus unreachable)
    nt["grp"] = nt["tr_r"]  # 1 reachable, 0 unreachable
    lens = {}
    for fam, g in nt.groupby("family"):
        a, b = g.loc[g.tr_r == 1, "mean_tokens"], g.loc[g.tr_r == 0, "mean_tokens"]
        d = {"n_reachable": len(a), "n_unreachable": len(b),
             "mean_tokens_reachable": float(a.mean()) if len(a) else None,
             "mean_tokens_unreachable": float(b.mean()) if len(b) else None}
        if len(a) and len(b):
            u = stats.mannwhitneyu(b, a, alternative="two-sided")
            d["mannwhitney_p_two_sided"] = float(u.pvalue)
        lens[fam] = d
    # Pooled raw difference is confounded by family (numeric_tolerance has short
    # traces and zero unreachable curves) -> report it ONLY alongside a
    # family-centred version (tokens minus family mean).
    lens["POOLED_RAW_family_confounded_unreachable_minus_reachable"] = strat_boot_diff(
        nt.assign(g0=nt["tr_r"]), "mean_tokens", "g0", rng)
    nt["tokens_fc"] = nt["mean_tokens"] - nt.groupby("family")["mean_tokens"].transform("mean")
    lens["family_centred_unreachable_minus_reachable"] = strat_boot_diff(
        nt.assign(g0=nt["tr_r"]), "tokens_fc", "g0", rng)
    # Spearman within family (artifact level), for comparison with the frozen pooled rho
    lens["within_family_spearman_mean_tokens_vs_tr_r"] = {
        f: (float(stats.spearmanr(g["mean_tokens"], g["tr_r"]).statistic) if g["tr_r"].nunique() > 1 else None)
        for f, g in nt.groupby("family")}
    A["length_vs_tr_r"] = lens

    # mechanism decomposition of the 30 RTS unreachable curves (descriptive)
    dec = []
    rr_idx = rr.set_index(["artifact_id", "strictness_index"])
    for _, a in nt[nt.tr_r == 0].iterrows():
        j = int(a["true_first_fail_index"])
        g = rr_idx.loc[a["artifact_id"]].sort_index()
        m = g["margin"].to_numpy()
        blockers = [t for t in range(j) if m[t] < m[j]]
        # is any blocker a wrong (false 'not met') verdict at a lenient threshold?
        blk_wrong = [t for t in blockers if g["score_correct"].iloc[t] == 0]
        jwrong = int(g["score_correct"].iloc[j] == 0)
        cats = []
        for t in blk_wrong:
            r = g.iloc[t]
            if r["count_correct"] == 0:
                cats.append("stated_count_wrong")
            elif r["count_correct"] == 1 and r["concl_met"] == 0:
                cats.append("count_right_conclusion_wrong")
            elif r["concl_met"] == 1 and r["pred_met"] == 0:
                cats.append("conclusion_right_score_disagrees")
            else:
                cats.append("unclassified_extraction_missing")
        dec.append({"artifact_id": a["artifact_id"], "family": a["family"], "j_star": j,
                    "n_blockers": len(blockers), "n_blockers_with_wrong_verdict": len(blk_wrong),
                    "jstar_verdict_wrong": jwrong,
                    "blocker_categories": ";".join(cats) if cats else "",
                    "all_blockers_correct_verdict_ordering_only": int(len(blockers) > 0 and len(blk_wrong) == 0)})
    dec = pd.DataFrame(dec)
    dec.to_csv(OUT / "A_qwen25_rts_unreachable_decomposition.csv", index=False)
    A["unreachable_decomposition"] = {
        "n_unreachable": int(len(dec)),
        "by_family": dec["family"].value_counts().to_dict(),
        "n_with_at_least_one_wrong_verdict_blocker": int((dec["n_blockers_with_wrong_verdict"] > 0).sum()),
        "n_all_blockers_correct_verdict_ordering_only": int(dec["all_blockers_correct_verdict_ordering_only"].sum()),
        "blocker_category_counts": pd.Series(";".join(dec["blocker_categories"]).split(";")).replace("", np.nan).dropna().value_counts().to_dict(),
    }
    # count error vs TR (artifact-level)
    nt["any_count_wrong"] = (nt["n_count_wrong"] > 0).astype(int)
    ct = pd.crosstab(nt["any_count_wrong"], nt["tr_r"])
    A["any_stated_count_error_vs_tr_r_crosstab"] = {f"any_count_wrong={i}": {f"tr_r={c}": int(ct.loc[i, c]) for c in ct.columns} for i in ct.index}
    if ct.shape == (2, 2):
        A["fisher_exact_p"] = float(stats.fisher_exact(ct.to_numpy())[1])

    # ============================================================ B. Qwen3 anchor
    qr = pd.read_parquet(MAIN / "artifacts/reasoning_anchor/raw_rows.parquet")
    qm = pd.read_parquet(MAIN / "artifacts/reasoning_anchor/metrics_by_artifact.parquet")
    qr["pred_met"] = (qr["margin"] >= 0).astype(int)
    qr["concl"] = qr["decoded_reasoning"].map(conclusion)
    qr["concl_met"] = qr["concl"].map({"met": 1, "not_met": 0})
    qr["letter"] = qr["decoded_reasoning"].map(letter_verdict)
    qr["letter_met"] = qr["letter"].map({"met": 1, "not_met": 0})
    qr["empty"] = qr["decoded_reasoning"].fillna("").str.strip().eq("")
    B = {"n_rows": int(len(qr)), "n_empty_reasoning": int(qr["empty"].sum()),
         "n_think_end_reached": int(qr["think_end_reached"].sum()),
         "n_truncated": int(qr["reasoning_truncated"].sum()),
         "metrics_by_artifact_columns": list(qm.columns)}
    fb = []
    for fam, g in list(qr.groupby("family")) + [("all", qr)]:
        ex = g["concl_met"].notna()
        fb.append({"family": fam, "tokens_mean": g["reasoning_token_count"].mean(),
                   "tokens_median": g["reasoning_token_count"].median(),
                   "conclusion_extracted": int(ex.sum()),
                   "conclusion_agrees_margin": int((g.loc[ex, "concl_met"] == g.loc[ex, "pred_met"]).sum()),
                   "conclusion_agrees_truth": int((g.loc[ex, "concl_met"] == g.loc[ex, "formal_truth"]).sum()),
                   "letter_extracted": int(g["letter_met"].notna().sum()),
                   "letter_agrees_margin": int((g.loc[g["letter_met"].notna(), "letter_met"] == g.loc[g["letter_met"].notna(), "pred_met"]).sum()),
                   "letter_agrees_truth": int((g.loc[g["letter_met"].notna(), "letter_met"] == g.loc[g["letter_met"].notna(), "formal_truth"]).sum()),
                   "score_correct_rows": int((g["pred_met"] == g["formal_truth"]).sum()), "n_rows": len(g)})
    # rows where the thinking text's final letter verdict is right but the scored margin is wrong, and vice versa
    lx = qr[qr["letter_met"].notna()]
    B["letter_right_score_wrong"] = int(((lx["letter_met"] == lx["formal_truth"]) & (lx["pred_met"] != lx["formal_truth"])).sum())
    B["letter_wrong_score_right"] = int(((lx["letter_met"] != lx["formal_truth"]) & (lx["pred_met"] == lx["formal_truth"])).sum())
    B["letter_disagree_margin_abs_margin_median"] = float(lx.loc[lx["letter_met"] != lx["pred_met"], "margin"].abs().median()) if (lx["letter_met"] != lx["pred_met"]).any() else None
    B["letter_agree_margin_abs_margin_median"] = float(lx.loc[lx["letter_met"] == lx["pred_met"], "margin"].abs().median())
    # hypothetical (POST HOC) curve metrics if the text letter verdict were the readout: accuracy only
    qm2 = qr.copy()
    B["text_letter_verdict_accuracy_on_extracted"] = float((lx["letter_met"] == lx["formal_truth"]).mean())
    B["score_accuracy_on_same_rows"] = float((lx["pred_met"] == lx["formal_truth"]).mean())
    # HYPOTHETICAL text-verdict readout (binary; NOT a FormalCRRC score margin; TRR undefined)
    def text_curve_metrics(df, col, art_meta):
        out = {"n_artifacts": 0, "n_complete_text_curves": 0, "all_nine_correct": 0, "binary_tce_sum": 0,
               "score_all_nine_correct_same_artifacts": 0, "score_tce_sum_same_artifacts": 0}
        for aid, g in df.sort_values("strictness_index").groupby("artifact_id"):
            out["n_artifacts"] += 1
            v = g[col].to_numpy()
            if np.isnan(v.astype(float)).any():
                continue
            out["n_complete_text_curves"] += 1
            t = g["formal_truth"].to_numpy()
            jstar = int(g["true_first_fail_index"].iloc[0])
            out["all_nine_correct"] += int((v == t).all())
            jh = next((s for s in range(9) if v[s] == 0), 9)
            out["binary_tce_sum"] += abs(jh - jstar)
            p = g["pred_met"].to_numpy()
            out["score_all_nine_correct_same_artifacts"] += int((p == t).all())
            js = next((s for s in range(9) if p[s] == 0), 9)
            out["score_tce_sum_same_artifacts"] += abs(js - jstar)
        n = max(out["n_complete_text_curves"], 1)
        out["binary_text_mean_tce"] = out["binary_tce_sum"] / n
        out["score_mean_tce_same_artifacts"] = out["score_tce_sum_same_artifacts"] / n
        return out
    B["HYPOTHETICAL_text_letter_readout_curves"] = text_curve_metrics(qr, "letter_met", None)
    qr[["prompt_id", "family", "strictness_index", "formal_truth", "margin", "pred_met", "concl", "letter"]].to_csv(
        OUT / "B_qwen3_anchor_row_extractions.csv", index=False)
    pd.DataFrame(fb).to_csv(OUT / "B_qwen3_anchor_rowlevel_by_family.csv", index=False)
    B["by_family_table"] = "B_qwen3_anchor_rowlevel_by_family.csv"

    A["HYPOTHETICAL_text_conclusion_readout_curves"] = text_curve_metrics(rr, "concl_met", None)
    # where do RTS scored errors sit? (family x raw printed threshold)
    err = rr[rr["score_correct"] == 0]
    A["rts_score_errors_by_family_raw_threshold"] = {
        f: g["raw_threshold"].value_counts().sort_index().to_dict() for f, g in err.groupby("family")}
    A["rts_score_errors_by_family_truth"] = {
        f: g["formal_truth"].value_counts().sort_index().to_dict() for f, g in err.groupby("family")}

    # ============================================================ C. RTS vs anchor vs immediate row agreement on S3
    imm = pd.read_parquet(MAIN / "artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet")
    C = {"immediate_columns": list(imm.columns)}
    mcol = "margin" if "margin" in imm.columns else None
    if mcol is None:
        for c in imm.columns:
            if "margin" in c:
                mcol = c
                break
    if mcol:
        j = rr[["prompt_id", "pred_met", "formal_truth", "family"]].merge(
            imm[["prompt_id", mcol]], on="prompt_id")
        j["imm_met"] = (j[mcol] >= 0).astype(int)
        C["n_joined"] = int(len(j))
        C["immediate_margin_column"] = mcol
        C["rows_verdict_changed_imm_to_rts"] = int((j["imm_met"] != j["pred_met"]).sum())
        C["rows_wrong_to_right"] = int(((j["imm_met"] != j["formal_truth"]) & (j["pred_met"] == j["formal_truth"])).sum())
        C["rows_right_to_wrong"] = int(((j["imm_met"] == j["formal_truth"]) & (j["pred_met"] != j["formal_truth"])).sum())

    # ============================================================ D. MBPP marker-only & Mistral
    sr = json.load(open(ANON2 / "studies/mbpp/data/score_records.json"))
    truth = json.load(open(ANON2 / "studies/mbpp/data/truth.json"))
    df = pd.DataFrame([{**{k: r[k] for k in ["judge", "task_id", "template", "kind", "k", "status"]},
                        "bare": (r.get("scores") or {}).get("bare_margin"),
                        "union": (r.get("scores") or {}).get("union_margin"),
                        "marker_only": (r.get("rts") or {}).get("marker_only"),
                        "visible_prefix": (r.get("rts") or {}).get("visible_prefix")} for r in sr])
    df["z"] = df["task_id"].map(truth)
    df["truth"] = (df["z"] >= df["k"]).astype(int)
    D = {"counts": df.groupby(["judge", "template", "kind"]).agg(
        n=("k", "size"), ok=("status", lambda s: int((s == "ok").sum())),
        marker_only=("marker_only", lambda s: int((s == True).sum())),
        visible_prefix=("visible_prefix", lambda s: int((s == True).sum()))).reset_index().to_dict("records")}
    pair_rows = []
    for (judge, tpl), g in df.groupby(["judge", "template"]):
        a = g[g.kind == "same_engine_immediate"].set_index(["task_id", "k"])
        b = g[(g.kind == "corrected_RTS_v2") & (g.status == "ok")].set_index(["task_id", "k"])
        idx = a.index.intersection(b.index)
        a, b = a.loc[idx], b.loc[idx]
        # complete curves only for accuracy matching manuscript Table 9
        comp_tasks = [t for t in a.index.get_level_values(0).unique() if (b.loc[t].shape[0] == 9)]
        aa = a.loc[comp_tasks]
        bb = b.loc[comp_tasks]
        for pop, sel in [("all_complete", slice(None)), ("partial_1to7", None)]:
            if pop == "partial_1to7":
                keep = [t for t in comp_tasks if 1 <= truth[t] <= 7]
                A_, B_ = aa.loc[keep], bb.loc[keep]
            else:
                A_, B_ = aa, bb
            ia, ib = (A_["bare"] >= 0).astype(int), (B_["bare"] >= 0).astype(int)
            pair_rows.append({
                "judge": judge, "template": tpl, "population": pop,
                "n_tasks": int(A_.index.get_level_values(0).nunique()), "n_rows": int(len(A_)),
                "rts_marker_only_rows": int((B_["marker_only"] == True).sum()),
                "acc_immediate_pct": 100 * float((ia == A_["truth"]).mean()),
                "acc_rts_pct": 100 * float((ib == B_["truth"]).mean()),
                "verdict_changed_rows": int((ia != ib).sum()),
                "verdict_changed_pct": 100 * float((ia != ib).mean()),
                "immediate_pass_rate_pct": 100 * float(ia.mean()),
                "rts_pass_rate_pct": 100 * float(ib.mean()),
                "spearman_margin_imm_vs_rts": float(stats.spearmanr(A_["bare"], B_["bare"]).statistic),
                "mean_margin_shift_rts_minus_imm": float((B_["bare"] - A_["bare"]).mean()),
            })
    pt = pd.DataFrame(pair_rows)
    pt.to_csv(OUT / "D_mbpp_immediate_vs_rts_rowlevel.csv", index=False)
    D["paired_table"] = "D_mbpp_immediate_vs_rts_rowlevel.csv"

    res.update({"A_qwen25_rts_synthetic_S3": A, "B_qwen3_anchor": B, "C_s3_rowlevel_imm_vs_rts": C,
                "D_mbpp": D})
    with open(OUT / "rts_saved_output_analysis_summary.json", "w") as f:
        json.dump(res, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    # sample of extraction for manual audit
    samp = rr.sample(40, random_state=SEED)[["prompt_id", "family", "strictness_index", "formal_truth", "true_prim",
                                              "stated", "concl", "pred_met", "reasoning_text"]]
    samp["reasoning_tail"] = samp["reasoning_text"].str[-300:]
    samp.drop(columns="reasoning_text").to_csv(OUT / "A_extraction_audit_sample.csv", index=False)
    print(json.dumps(res, indent=1, default=str)[:12000])
    print(fam_tab.to_string())
    print(pt.to_string())


if __name__ == "__main__":
    sys.exit(main())
