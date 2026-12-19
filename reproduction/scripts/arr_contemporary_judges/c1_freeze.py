"""Freeze the 2C-1 protocol. Run on Cluster AFTER the preflight passes and BEFORE the main run.

Usage: python -I c1_freeze.py <work_dir>
Requires <work>/out/c1_preflight.json (status PASS) and <work>/analysis_hashes.json (written locally by
hashing the analysis code and its formalcrrc dependencies in the repository).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    work = Path(sys.argv[1])
    sys.path.insert(0, str(work / "code"))
    import c1_common as C
    pre = json.loads((work / "out/c1_preflight.json").read_text())
    if pre["status"] != "PASS":
        raise SystemExit(f"preflight {pre['status']}: not freezing")
    ana = json.loads((work / "analysis_hashes.json").read_text())
    rel = ["code/c1_common.py", "code/c1_run.py", "code/c1_preflight.py", "code/c1_freeze.py", "code/c1_analyze.py",
           "inputs/test_dataset.parquet", "inputs/prompt_manifest.parquet", "out/c1_render_manifest.parquet",
           "out/c1_preflight.json", "analysis_hashes.json", "selection/model_selection.json"]
    frozen = {r: sha(work / r) for r in rel}
    if frozen["selection/model_selection.json"] != C.SELECTION_SHA256:
        raise SystemExit("model selection record differs from its frozen hash")
    if frozen["code/c1_analyze.py"] != ana["files"]["scripts/arr_contemporary_judges/c1_analyze.py"]:
        raise SystemExit("staged c1_analyze.py differs from the repository copy")
    tol = pre["repeat_scoring"]
    P = {
        "study": C.STUDY,
        "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": ("Post-submission, prospectively frozen. NOT blinded and NOT fresh-panel validation: the S3 panel "
                   "and all historical judge outcomes on it are known. Pre-freeze inference was limited to the "
                   "preflight (compatibility, coverage, repeatability on the first 128 rows; no comparative metric)."),
        "addresses": ["[review reference redacted]: model recency (dated model selection)"],
        "amendments": 0,
        "model_selection": {"record": "selection/model_selection.json", "sha256": C.SELECTION_SHA256,
                            "selected": C.MODEL_ID, "rule": "most recent 2026 checkpoint passing H1-H10; fallback only "
                            "for pre-outcome compatibility failure", "family_disclosure": "IBM Granite; not among the "
                            "submission's judge families"},
        "model": {"id": C.MODEL_ID, "revision": C.REVISION, "tokenizer_revision": C.REVISION, "dtype": C.DTYPE,
                  "quantization": None, "chat_template_sha256": pre["info"]["chat_template_sha256"],
                  "template_kwargs": C.TEMPLATE_KWARGS, "license": "apache-2.0",
                  "wrapper_note": "native template; non-thinking mode (enable_thinking=False) appends an empty "
                                  "'<think></think>' after the assistant header; the template always emits an empty "
                                  "system block. User-message bytes are the original S3 manifest bytes."},
        "engine": {"name": "HF transformers forward pass (original FormalCRRC immediate-readout implementation)",
                   "versions": pre["info"].get("versions"), "gpu": pre["info"].get("gpu"),
                   "attn_implementation": pre["info"].get("attn_implementation"),
                   "batching": "none (one prompt per forward pass, no padding)", "generation": "none",
                   "add_special_tokens": False},
        "labels": {"A": pre["info"]["label_ids"]["A"], "B": pre["info"]["label_ids"]["B"],
                   "A_decoded": pre["info"]["label_ids"]["A_decoded"], "B_decoded": pre["info"]["label_ids"]["B_decoded"],
                   "rule": "single_token_next_logit: continuation ids of bare 'A'/'B' at the scoring position; single, "
                           "distinct and identical for all 2,916 rows (preflight)",
                   "margin": "M = z_A - z_B (raw next-token logits); p_met = sigmoid(M); verdict 1[M >= 0]"},
        "panel": {"partition": "S3 (Day-3 TEST)", "rows": C.N_ROWS, "artifacts": C.N_ARTIFACTS,
                  "nontrivial": C.N_NONTRIVIAL, "per_family_nontrivial": C.N_PER_FAMILY,
                  "truth": "Y(s)=1[z>=s]; z=m (coverage), z=8-latent (max_violation, numeric_tolerance); verified"},
        "metrics": {"source": "original pipeline formalcrrc.qwen72_extension.artifact_table / qwen_scale "
                              "metric_value, exact_counts; MVR delta=.05 and delta=0 on p_met over 8 adjacent steps "
                              "per artifact (denominator 2,592)",
                    "reported": ["accuracy", "brier", "tce", "exact_boundary_rate", "trr", "fsrr", "oracle_errors (E*)",
                                 "mvr_05", "mvr_0", "otce", "reachable_count", "strict inversions vs ties",
                                 "level-zero failures", "family breakdowns", "raw counts"],
                    "populations": "TCE and pointwise metrics over 324 artifacts (clustered by artifact); TRR, FSRR, "
                                   "E* over the 288 nontrivial artifacts",
                    "intervals": "95% percentile, family-stratified artifact bootstrap, 5,000 replicates, seed 42, "
                                 "plan built on the panel in artifact_id order (as the historical studies); "
                                 "Clopper-Pearson for a TRR/FSRR at 0 or 1",
                    "independent_recompute": "Phase 2B metric code from saved rows; all shared counts must match; "
                                             "any mismatch is reported, never silently resolved"},
        "comparators": {"models": list(C.COMPARATORS), "files": {k: ana["comparators"][k] for k in C.COMPARATORS},
                        "use": "descriptive only; paired artifact-level differences with bootstrap CIs; no causal "
                               "claim about release date, scale or architecture; no equivalence from non-significance; "
                               "a judge with no unrecoverable boundary is an informative outcome"},
        "failure_rules": {"coverage": "all 2,916 finite margins required; the run refuses to finish otherwise",
                          "rendering": "every rendered prompt must match its frozen hash",
                          "fallback_model": "none after this freeze; a compatibility failure stops the track and is "
                                            "reported",
                          "retries": "infrastructure only (node without GPU, preemption); resume from immutable "
                                     "prompt_id checkpoint; never re-score a completed row"},
        "repeat_tolerance_preflight": tol, "logit_logprob_identity_preflight": pre["logit_logprob_identity"],
        "readout_position_preflight": pre["readout_position"],
        "preflight_exceptions": pre.get("problems", []) + [
            f"Readout-position diagnostic (not a pass/fail criterion): on {pre['readout_position']['n'] - pre['readout_position']['rows_top_token_is_A_or_B']}"
            f" of {pre['readout_position']['n']} preflight rows the top-1 next token is neither 'A' nor 'B'. The frozen "
            "readout is the original two-label logit difference regardless of the argmax; the main run stores the "
            "argmax token id per row and the share and decoded tokens are reported descriptively. No fallback or "
            "prompt change follows from this observation."],
        "compute_budget": "one H100 PCIe, <= 2 h wall for the main run (expected < 30 min); no further GPU work",
        "analysis_code": ana["files"],
        "frozen_files": frozen,
    }
    fz = work / "frozen"
    fz.mkdir(exist_ok=True)
    pj = fz / "c1_protocol.json"
    pj.write_text(json.dumps(P, indent=1))
    h = sha(pj)
    (fz / "c1_protocol.sha256").write_text(f"{h}  c1_protocol.json\n")
    print("frozen", P["frozen_at_utc"], h)


if __name__ == "__main__":
    main()
