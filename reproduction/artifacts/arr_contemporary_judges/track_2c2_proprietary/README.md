# GPT-5.5, verdict level only (prospectively specified extension, not blinded)

OpenAI `gpt-5.5-2026-04-23` (reasoning effort none, temperature 0). S3 was run with a direct prompt (P0) and an RTS prompt (P1): 5,832 responses, all with valid text verdicts.

| | Direct (P0) | RTS (P1) |
|---|---:|---:|
| Correct verdicts | 2,904 / 2,916 | 2,916 / 2,916 |
| TCE | 0.037 | 0 |

With RTS, the boundary improved for 12 artifacts and got worse for none (exact sign test p = .00049).

**Margin metrics are not reported.** Both label probabilities were returned for only 40 of 5,832 conditions, so TRR, FSRR, E* and Brier are not identified. Nothing was imputed. `audits/margin_availability_audit.json` has the details.

- **Files:** `frozen/`, `manifests/request_manifest.parquet` (requests and prompt hashes), `probe/`, `preflight/`, `raw/responses.jsonl`, `audits/`, `results/`, `code_snapshot/`, `INTEGRITY_REPORT.md`.
- **Privacy:** request and completion IDs, HTTP headers and service metadata were removed from the raw responses, preflight records and parameter probe. Hashes recorded for the original files therefore differ from the hashes of these copies. The analysis gives the same results.
- **Reproduce offline:** `python -I scripts/arr_contemporary_judges/c2_analyze.py .` from `reproduction/`. No API call is made.
- **Limits:** there is one response per condition on a reused panel, and the API does not guarantee determinism.
