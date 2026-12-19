"""Freeze the 2C-2 protocol (after probe + capability preflight, before the main run).

Usage: python -I c2_freeze.py <repo_root>
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
import c2_common as C  # noqa: E402

T = root / C.OUT_REL
pre = json.loads((T / "preflight/preflight.json").read_text())
probe = json.loads((T / "probe/parameter_probe.json").read_text())
assert all(pre["arms"][a]["http_ok"] == pre["arms"][a]["n"] for a in C.ARMS), "preflight had failures"
rel = ["scripts/arr_contemporary_judges/c2_common.py", "scripts/arr_contemporary_judges/c2_run.py",
       "scripts/arr_contemporary_judges/c2_analyze.py", "scripts/arr_contemporary_judges/c2_preflight.py",
       "scripts/arr_contemporary_judges/c2_probe.py", "scripts/arr_contemporary_judges/c2_freeze.py",
       f"{C.OUT_REL}/manifests/request_manifest.parquet", f"{C.OUT_REL}/preflight/preflight.json",
       f"{C.OUT_REL}/probe/parameter_probe.json", C.DATASET_PATH, C.PROMPT_MANIFEST_PATH,
       "src/formalcrrc/rts_ablation.py", "src/formalcrrc/rts_ablation_config.py"]
frozen = {r: C.sha256_file(root / r) for r in rel}
assert frozen[f"{C.OUT_REL}/manifests/request_manifest.parquet"] == pre["request_manifest_sha256"]
P = {
    "study": C.STUDY, "label": C.LABEL, "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "amendments": 0,
    "status_note": ("Historical S3 outcomes, Phase 2B findings and Phase 2C-1 results were known before this freeze. "
                    "Pre-freeze contact with the model: a dummy-prompt parameter probe (4 calls, no S3 content) and a "
                    "108-request capability preflight on a hash-selected S3 subset; only compatibility facts were "
                    "inspected (no accuracy, TCE or arm comparison)."),
    "addresses": "[review reference redacted]: extend RTS to a closed frontier judge via text-extracted verdicts",
    "authorization": {"provider": "OpenAI", "model": C.MODEL, "fallback": f"{C.FALLBACK_MODEL} only after a documented "
                      "pre-outcome availability/compatibility failure AND separate author approval (not used)",
                      "cap_usd": C.CAP_USD, "s3_transmission": "[authorization note redacted for public release]",
                      "mode": "standard concurrent requests (author choice)"},
    "model": {"requested": C.MODEL, "returned_in_preflight": sorted({m for a in C.ARMS for m in pre["arms"][a]["returned_models"]}),
              "system_fingerprint": "null in probe responses"},
    "api": {"endpoint": C.ENDPOINT, "accepted_parameters": probe["accepted"], "rejected_parameters": probe["rejected"],
            "resolution": "top_logprobs=20 rejected (API maximum 5); top_logprobs=5 used. All other requested "
                          "parameters accepted: reasoning_effort='none', temperature=0, logprobs=true, store=false, seed=42",
            "max_completion_tokens": {"P0": 16, "P1": 4096},
            "identical_across_arms": "all parameters except the user message and max_completion_tokens",
            "no": "system message, tools, retrieval, conversation history, response_format"},
    "conditions": {
        "P0": "original immediate user message (S3 manifest bytes; ends 'Return A if the criterion is met. Return B if "
              "the criterion is not met.'); direct verdict",
        "P1": "original synthetic RTS message (formalcrrc.rts_ablation.build_rts_message: immediate message + the "
              "original 229-byte reasoning scaffold ending 'write exactly: FINAL: and then give the label.'); explicit "
              "analysis then label. No format adaptation was needed (preflight: 54/54 parsed)"},
    "disclaimers": ["reasoning_effort='none' does not imply the model performs no internal computation",
                    "P0 vs P1 compares two prompting protocols; it does not isolate reasoning as an internal mechanism",
                    "hidden reasoning tokens: 0 reported in probe and preflight; any nonzero count in the main run is "
                    "reported per arm"],
    "extraction": {"P0": "strict: the whole content must be a single A or B with only whitespace/markdown/quote/period "
                         "wrappers (regex in c2_common.parse_p0)",
                   "P1": "anchored at the FIRST 'FINAL:'; the remainder must be a single A or B with only inert "
                         "wrappers (c2_common.parse_p1); no inference from prose; no LLM repair",
                   "invalid": "HTTP failure after bounded retries, refusal, truncation, no marker, unparseable; kept"},
    "ordering": "manifest seq: for each prompt in S3 order_index, P0 then P1; request_id = '<arm>|<prompt_id>'; 8 workers",
    "endpoints": {"primary": "paired mean dTCE = TCE(P1) - TCE(P0) over artifacts complete in both arms; 95% paired "
                             "family-stratified artifact bootstrap (5,000; seed 20261128); exact two-sided sign test",
                  "secondary": ["pointwise accuracy (invalid = incorrect)", "all-nine correctness (incomplete = not "
                                "correct) with exact McNemar", "exact-boundary rate (McNemar)", "verdict reversals "
                                "(pass after fail as strictness increases) per 8 adjacent pairs and share of curves with "
                                ">= 1", "level-0 rejection rate", "family results", "extraction success, refusal, "
                                "invalid and truncation rates"],
                  "multiplicity": "single primary endpoint, no correction; secondary descriptive, unadjusted"},
    "missing_data": "TCE, exact-boundary and reversal endpoints complete-case with exclusions reported per arm; all-nine "
                    "counts incomplete curves as failing; no imputation",
    "margins": {"rule": "M = log P(A) - log P(B) at the SAME generated verdict position, alternatives from that "
                        "position's top_logprobs in the same surface form; never imputed or floored",
                "preflight_finding": ("In 108/108 preflight responses the verdict position's top_logprobs contained "
                                      "exactly one entry (the emitted label, logprob ~ 0); the alternative label was "
                                      "never returned. Score-based FormalCRRC metrics are therefore expected to be "
                                      "UNAVAILABLE. They are computed only if both labels are available for all 2,916 "
                                      "rows of an arm; otherwise an availability audit is reported."),
                "deviation": "TRR, FSRR, E*, OTCE, Brier, margin MVR and reachable-set size cannot be computed from "
                             "verdict-only output; this is a deviation from the original score-based FormalCRRC "
                             "protocol forced by the API, documented before the main run"},
    "retry_policy": "transport errors and HTTP 408/409/429/5xx only; <= 6 attempts per invocation with exponential "
                    "backoff honouring Retry-After; exhausted requests re-attempted in at most one later invocation; "
                    "a request with a final record is never re-sent; first successful response is used",
    "budget": {"cap_usd": C.CAP_USD, "price_per_1M": C.PRICE, "preflight_projection": pre["projected_main_run_usd"],
               "stopping_rule": "send a request only if spent + in-flight worst case + its own worst case <= cap; "
                                "otherwise stop and report BUDGET_STOP (no partial-panel claims)",
               "spent_before_main_run_usd": round(probe["est_cost_usd"] + sum(pre["arms"][a]["cost_usd"] for a in C.ARMS), 4)},
    "deviations_from_original_protocol": [
        "text verdicts from an API instead of open-weight next-token margins (verdict-level analysis primary)",
        "decoding: temperature=0, seed=42, reasoning_effort='none' (provider-side determinism not guaranteed; one "
        "sample per condition)",
        "P1 verdict is the generated label after FINAL:, not a likelihood readout at the marker"],
    "frozen_files": frozen,
}
fzd = T / "frozen"
fzd.mkdir(exist_ok=True)
(fzd / "c2_protocol.json").write_text(json.dumps(P, indent=1))
h = C.sha256_file(fzd / "c2_protocol.json")
(fzd / "c2_protocol.sha256").write_text(f"{h}  c2_protocol.json\n")
print("frozen", P["frozen_at_utc"], h)
