# Integrity report: Phase 2C-2 (GPT-5.5, direct vs RTS)

> Release copy. Sections and bullets about drafting, approvals, credentials and infrastructure were removed; the scientific record is unchanged.

**Labels.** POST-SUBMISSION, PROSPECTIVELY FROZEN, NOT BLINDED, NOT FRESH-PANEL VALIDATION.

## Order of events (UTC)

| Time | Event |
|---|---|
| ≈04:24 | Parameter probe, 4 calls with a neutral dummy prompt and **no S3 content** ($0.00044). `top_logprobs=20` was rejected (maximum 5); every other requested parameter was accepted. |
| ≈04:27 | Request manifest built: 5,832 immutable request IDs, exact bodies and hashes. P0 user bytes equal the S3 manifest bytes. |
| ≈04:27 | Capability preflight on a hash-selected subset (2 artifacts per family × 9 thresholds × 2 arms = 108 requests, $0.261). Only compatibility facts were inspected: parsing 108/108; margins unavailable 108/108. No accuracy, TCE or arm comparison was computed. |
| 04:37:03 | Protocol frozen (`frozen/c2_protocol.json`, `2577ed33…`, 0 amendments). The freeze records the margin-unavailability finding and the resulting deviation. |
| 04:37–04:51 | Main run. "freeze verified" was printed before the first request. 5,832/5,832 HTTP 200, 0 retries, 0 model mismatches, no budget stop, $13.73. |
| after 04:51 | All 13 frozen files re-verified by hash, then the frozen `c2_analyze.py` was run. |

## Checks

- **Completeness** was verified from the records, independently of the exit status: 5,832 unique request IDs, each
  with exactly one record (`raw/responses.jsonl`, SHA-256 `f10fe563…`).
- **No re-sends.** No request was re-sent, so no completed request was re-run for any reason.
- **Model.** Every response reported `gpt-5.5-2026-04-23`. The fallback was not used.
- **Verdict extraction.** The frozen strict parsers were applied with no repair, and all 5,832 verdicts were
  valid. Invalid outputs would have been retained and counted as incorrect; there were none.
- **Margins.** None were imputed or floored. The score-based analysis is reported as UNAVAILABLE under the frozen
  rule. The post hoc location of the 40 available P0 margins is labelled post hoc, and they are not used as a panel
  estimate.

## Deviations and amendments

- **Amendments.** None.
- **Deviations from the original FormalCRRC protocol**, documented before the main run:
  - verdicts come as text from an API, not from open-weight next-token margins;
  - score-based metrics are unavailable because the API withholds the competing label's log-probability;
  - the P1 verdict is the label generated after `FINAL:`, not a likelihood readout at the marker;
  - decoding is the provider's `temperature=0`, `seed=42`, with one sample per condition. Provider-side
    determinism is not guaranteed, and `system_fingerprint` was null.
- **Probe record-keeping note.** `probe/parameter_probe.json` logged the parameter dict by reference, so the early
  calls' `params` fields show the final values. The per-attempt HTTP status and API error messages are the
  authoritative record. This does not affect any frozen setting.
