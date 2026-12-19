"""Write and hash the prospective preregistration for the ARR RTS component ablation.

Run AFTER the preflight passes and BEFORE the main GPU run. The preflight scored only C0 and C3 subsets twice
each, for repeat-scoring tolerance; no condition was compared with history or with another condition.

Usage: python -I freeze.py <staging_dir_with_out/preflight.json> <repo_root>
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arr_common as C  # noqa: E402


def main():
    stage, root = Path(sys.argv[1]), Path(sys.argv[2])
    pre = json.loads((stage / "out/preflight.json").read_text())
    if pre["status"] != "PASS":
        raise SystemExit(f"preflight status {pre['status']}: not freezing")
    tol = pre["repeat_scoring_tolerance"]
    tau = max(1e-3, 10 * max(v["max_abs_diff"] for v in tol.values()))
    frozen_files = {rel: C.sha256_file(stage / rel) for rel in [
        "code/arr_common.py", "code/cluster_run.py", "code/cluster_preflight.py", "out/scoring_inputs.parquet",
        "inputs/test_dataset.parquet", "inputs/prompt_manifest.parquet", "inputs/h0_qwen2_5_14b_instruct.parquet",
        "inputs/hrts_raw_rows.parquet", "inputs/c4_donor_assignment.parquet", "inputs/c5_seed_manifest.parquet"]}
    frozen_files["code/analyze.py"] = C.sha256_file(root / "scripts/arr_rts_component_ablation/analyze.py")
    frozen_files["code/freeze.py"] = C.sha256_file(Path(__file__))
    P = {
        "study": C.STUDY,
        "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": ("Prospectively frozen POST-SUBMISSION ablation. NOT blinded: historical S3 immediate (H0) and "
                   "RTS outcomes are known to the authors. Pre-freeze inference was limited to the preflight "
                   "(identity checks; repeat scoring of 128-row C0 and C3 subsets for numerical tolerance)."),
        "addresses": ["[review reference redacted]: composite RTS protocol", "[review reference redacted]: stochasticity / single sampled trace"],
        "amendments": 0,
        "model": {"id": C.MODEL_ID, "revision": C.REVISION, "tokenizer_revision": C.TOKENIZER_REVISION,
                  "chat_template_sha256": C.CHAT_TEMPLATE_SHA256, "dtype": "bfloat16", "quantization": None},
        "engine": {"name": "vLLM", "version": pre.get("versions", {}).get("vllm"), "settings": C.ENGINE,
                   "versions": pre.get("versions"),
                   "scorer": "prompt log-probabilities (prompt_logprobs=0), M = log p(cand_A|ctx) - log p(cand_B|ctx); "
                             "identical engine and call to the historical RTS Stage D"},
        "panel": {"partition": "S3 (Day-3 TEST)", "rows": C.N_ROWS, "artifacts": C.N_ARTIFACTS,
                  "primary_population": f"{C.N_NONTRIVIAL} nontrivial artifacts (true boundary j in 1..8)",
                  "truth": "Y(s)=1[z>=s]; z=m (coverage), z=8-v (max_violation), z=8-e (numeric_tolerance); verified "
                           "against formal_truth for all rows in preflight"},
        "conditions": {
            "H0": "historical immediate margins (HF single forward pass, bare A/B logits); no new inference",
            "HRTS": "historical RTS margins (vLLM; saved traces); no new inference",
            "C0": "original immediate prompt; bare 'A'/'B' (ids 32/33); common engine and scorer. Logit and "
                  "log-prob differences coincide for single tokens, so C0 preserves immediate scoring semantics",
            "C1": "original immediate prompt; ' A'/' B' (ids 362/425); common engine and scorer. Because C0 already "
                  "uses the common scorer, C1-C0 isolates the label-token form only; the scorer/engine change "
                  "relative to history is captured by C0 vs H0 (reproduction check)",
            "C2": "RTS user message (original 229-byte scaffold) + forced assistant prefix 'FINAL:' (no analysis); "
                  "' A'/' B'. Scaffold and scoring position jointly. Off-distribution for the model",
            "C3": "RTS user message + saved historical text through the first marker, re-tokenised from text "
                  "(the historical Stage-D construction); ' A'/' B'",
            "C4": "as C3 but the analysis is the donor's saved text through the marker (frozen donor map)",
            "C4N": "as C3 but the analysis is length-matched neutral prose (token count of the recipient's reasoning "
                   "text) followed by '\\n\\nFINAL:'",
            "C5": "two new traces per row (replicates 1, 2) with original sampling (T=0.6, top-p 0.95, top-k 20, "
                  "min-p 0, 8192-token cap, stop at first 'FINAL:'), frozen seeds; scored as C3. Replicate 0 = C3",
            "D1": "diagnostic: regenerate the historical trace with its ORIGINAL seed for the first 128 rows in frozen "
                  "order; token identity and margin difference vs history. Engine reproducibility only"},
        "deviation_from_brief": {
            "C3_token_ids": ("The brief asks C3 to use the saved generated token ids. The historical Stage D did not: "
                             "it cut the generated TEXT at the first 'FINAL:' and re-tokenised, because a stop-string "
                             "token can run past the marker. Preflight found saved ids == re-tokenised ids in "
                             f"{pre['counts']['trace_ids_equal_retok']}/{C.N_ROWS} rows, overshoot past the marker in "
                             f"{pre['counts']['trace_ids_overshoot_marker']}, other {pre['counts']['trace_ids_other']}. "
                             "Feeding raw ids would move the scoring position past the marker, changing the "
                             "scientific meaning; C3 therefore uses the historical construction (exact saved text, "
                             "not regenerated or normalised)."),
            "C1_nesting": "Scorer and label form are separable: C0 (common scorer, bare labels) and C1 (common "
                          "scorer, spaced labels) differ only in label form; engine/scorer vs history = C0 vs H0."},
        "primary": {
            "endpoint": "TRR over the 288 nontrivial artifacts",
            "contrasts": ["C1 - C0 (label-token form)", "C2 - C1 (scaffold + scoring position)",
                          "C3 - C2 (incremental saved-analysis context)"],
            "test": "exact two-sided McNemar (binomial on discordant artifacts), Holm across the three contrasts",
            "interval": f"paired artifact-clustered, family-stratified percentile bootstrap, {C.NBOOT} replicates, "
                        f"seed {C.BOOT_SEED}",
            "materiality": "a contrast is called material if Holm p < .05 AND |dTRR| >= 5 percentage points; "
                           "otherwise 'no detectable difference' (never 'equivalent')"},
        "secondary": ["FSRR", "E* (oracle minimum errors)", "TCE", "pointwise accuracy", "Brier (logistic of margin)",
                      "MVR (delta=.05)", "exact-boundary rate (TCE=0)", "TR failures: strict inversion vs tie",
                      "level-0 failure rate", "per-family results (descriptive)"],
        "reproduction_checks": {
            "C0_vs_H0": "max/median |dM|, verdict agreement, TRR/FSRR/accuracy; quantifies engine+implementation "
                        "differences; no gate",
            "C3_vs_HRTS": "max/median |dM|, verdict agreement, TRR. 'Reproduced' if verdict agreement >= 99.5% and "
                          "the TR count is within +/-3 of the historical count; otherwise a material discrepancy is "
                          "investigated and every contrast involving C3 is reported with that qualification",
            "repeat_tolerance_tau": tau, "repeat_tolerance_preflight": tol},
        "C4_C4N": "descriptive, outside the primary family: curve metrics; paired C4-C3 and C4N-C3 with McNemar and "
                  "bootstrap CIs (unadjusted, labelled descriptive); row-level accuracy split by donor truth "
                  "concordance with artifact-clustered CIs",
        "C5": "descriptive. Per replicate (0=C3, 1, 2): TRR, FSRR, TCE, accuracy. Across replicates: row verdict "
              "agreement (all three equal), per-row margin SD, artifact-level TR pattern (3/3, 0/3, mixed), range of "
              "TRR across replicates (seed sensitivity). An ensemble (mean margin over replicates) is a separate "
              "protocol, reported descriptively. Replicates are never counted as independent artifacts",
        "missing_data": {
            "C0_C4N": "all 2,916 finite margins required; any failure is reported and the artifact is excluded from "
                      "that condition only, with denominators shown",
            "C5": "a row without a complete marker has no margin; PRIMARY C5 handling counts an incomplete curve as "
                  "TR=0 and FS=0 (288 denominator kept); SENSITIVITY: complete-case. All raw outputs preserved"},
        "interpretation_rules": "as specified in the Phase 2B brief section 5; no additive attribution percentages; no "
                                "claims about internal reasoning mechanisms",
        "frozen_files": frozen_files,
        "preflight_sha256": C.sha256_file(stage / "out/preflight.json"),
    }
    fz = stage / "frozen"
    fz.mkdir(exist_ok=True)
    pj = fz / "preregistration.json"
    pj.write_text(json.dumps(P, indent=1))
    h = C.sha256_file(pj)
    (fz / "preregistration.sha256").write_text(f"{h}  preregistration.json\n")
    print("frozen", P["frozen_at_utc"], h, "tau", tau)


if __name__ == "__main__":
    main()
