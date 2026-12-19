# Phase 2D integrity report

> Release copy. Sections and bullets about drafting, approvals, credentials and infrastructure were removed; the scientific record is unchanged.

**Labels.** Post-submission, prospectively frozen, not blinded, reused 276-task panel.

## 1. Freeze chain (each layer written before the step it governs)

| Order | Record | SHA-256 | Written before |
|---|---|---|---|
| 1 | Original Stage B manifest, recovered (reference only; never reused as the Phase 2D freeze) | `ae2cb62e…` (60/60 files exact) | Any Phase 2D step |
| 2 | Generator selection `selection/model_selection.json` | `3012b370…` | Any generation |
| 3 | Protocol `frozen/phase2d_protocol.json` (fixes the analysis script hash `4e51ca35…`) | `041f0176…` | Any generation |
| 4 | Generation freeze `generation/frozen/generation_freeze.json` | `0621fd89…` | Generation job 1254261 |
| 5 | Candidate freeze: `package/data/truth_inputs.json` and `package/audit/candidate_freeze.json` | `9d548597…` | Any candidate code executed |
| 6 | Truth bindings `package/data/candidate_truth_bindings.json` | `b164000b…` | Any judge inference |
| 7 | Judge package manifest `package/stage_B_manifest.json` (21 files) | `1ccc6ba0…` | Any judge inference |
| 8 | Amendment A1 (chunk walltime and launcher; non-material) | `08432ece…` | Judge inference; generation had started, no outcomes seen |
| 9 | Amendment A2 (one resume of chunk qwen_02; non-material) | see `SHA256SUMS.txt` | The resume job; only operational status seen |

**Post-run re-verification (2026-11-27, local):**
- All 21 package files match manifest `1ccc6ba0…`.
- `d_analyze.py` matches the frozen `4e51ca35…`.
- The original `statistics_core.py` (`b603f35f…`) and `pipeline.py` (`8931ccc1…`) were imported read-only by the analysis.

## 2. Regressions (before new outcomes existed)

| Check | Result |
|---|---|
| Truth harness on the original Mistral candidates | 276/276 tasks, all 8 pass bits identical to the original bindings |
| Qwen judge inventory | 13/13 files exact |
| Judge input rendering (original rows) | 4,968/4,968 prompts, token IDs and answer paths identical |
| Generator renderings vs. transformers | 276/276 verified inside the generation job |
| Phase 2B metric cross-check (`results.json`) | 545 curves compared, 0 mismatches |

## 3. Execution integrity

- **Generation.** One job; 276/276. No request was retried, regenerated or repaired. 3 outputs were truncated at the cap and kept (all z = 0).
- **Truth.**
  - Execution used the pinned image: no network, read-only root, uid 65534, two verifiers.
  - All 276 tasks were reliable on the first attempt.
  - Candidate code never ran on the host.
- **Judge.**
  - Runs used the original Stage B `worker.py`, `pipeline.py`, `ledger.py`, `scoring_core.py` and `prompt_builder.py`, unchanged. The `backend.py` change is limited to the version-check line (`audit/backend_adaptation.diff`).
  - There were 12,392 request records and 12,392 attempt records. Every record is attempt `a0`, with no duplicate condition. Nothing was retried, and no completed condition was re-run.
  - All 5 judge jobs loaded an identical model, revision, library versions and engine configuration (`slots/0*/model_loaded.json`).
  - There were no slot failure records and no parity failures.
- **Outcome-blindness of operational decisions.**
  - A1 was recorded before any outcome existed.
  - A2 was recorded after seeing only job states, file counts and per-row `status` fields. No score, verdict or endpoint had been seen. It resumed the 187 conditions that the original checkpoint listed as pending.
- **Re-validation.**
  - `d_analyze.py` re-validated every stored result against its raw request and attempt records with the original `pipeline.validate_scored_result`. Hash references were checked as part of this.
  - Result: 0 invalid.

## 4. Missing data (frozen rule: never imputed)

- 20 of 2,484 RTS conditions ended as `terminal_protocol_failure` with reason `empty_or_capped_trace`. Under the original rule, a trace that is empty or reaches the 8,192-token cap does not count as a valid RTS output.
- They fall on 7 tasks:

| Task | z | Failed RTS conditions |
|---|---|---|
| Mbpp/131 | 8 | 7 |
| Mbpp/6 | 0 | 5 |
| Mbpp/61 | 0 | 4 |
| Mbpp/166 | 8 | 1 |
| Mbpp/459 | 4 | 1 |
| Mbpp/471 | 8 | 1 |
| Mbpp/593 | 0 | 1 |

- Only **Mbpp/459** is partial. The primary analysis therefore uses 27 complete pairs of the 28 planned, and reports the original full-population identification bounds alongside.
- All immediate conditions are valid (2,484/2,484).
