# Reproduction validation: ARR RTS component ablation

Every gate below was frozen in `frozen/preregistration.json` before any new outcome was observed. Source
of the values: `results/results.json` → `reproduction`, `d1`.

## C3 vs historical RTS (HRTS): gate PASSED

The gate requires verdict agreement of at least 99.5% **and** a TR count within ±3 of the historical count.

| Measure | Value |
|---|---|
| Rows | 2,916 |
| Verdict agreement | **100%** (0 disagreements) |
| abs(ΔM) median / p99 / max | 0.125 / 0.375 / 0.688 |
| TR count, C3 / HRTS | 261 / 258 (+3, inside ±3) |
| TRR, C3 / HRTS | 90.6% / 89.6% |
| Accuracy, C3 / HRTS | 96.5% / 96.5% |
| TCE, C3 / HRTS | 1.52 / 1.52 |

- **Why the margins differ at all.** The inputs are the same: identical token contexts (preflight: 2,916 of
  2,916 context lengths and candidate IDs match the historical Stage D), label tokens, vLLM version and
  scorer. The differences are cross-run numerics on different hardware or batching.
- **Within tolerance.** Every difference is below τ = 1.25, and the in-run repeat difference for C3 was
  exactly 0.
- **The three TR differences.** All three are coverage artifacts, and all are C3 gains. TR uses strict
  ordering of neighbouring margins, so it reacts to differences that leave every verdict unchanged.
- **Consequence.** Contrasts involving C3 need no qualification.

## C0 vs historical immediate readout (H0): descriptive, no gate

| Measure | Value |
|---|---|
| Rows | 2,916 |
| Verdict agreement | 99.52% (14 disagreements) |
| abs(ΔM) median / p99 / max | 0.25 / 2.50 / 6.50 |
| TR count, C0 / H0 | 135 / 138 |
| TRR / FSRR, C0 | 46.9% / 45.8% |
| TRR / FSRR, H0 | 47.9% / 47.2% |

This measures the change from an HF single forward pass (bare-token logits) to vLLM prompt log-probabilities
(the common scorer). The prompts and label tokens are identical: the preflight matched 2,916 of 2,916
rendered-prompt hashes and token counts.

## D1: regenerating the historical traces with their original seeds (128 rows, frozen order)

| Measure | Value |
|---|---|
| Token-identical to the saved trace | 66 / 128 (51.6%) |
| Verdict agreement with HRTS | 128 / 128 |
| Median abs(ΔM) | 0.19 |

The same vLLM version and per-request seeds do not reproduce the sampled tokens bit for bit across runs.
This is probably because of batch composition. The historical traces therefore cannot be regenerated
exactly. C3 and C4 use the saved traces, so they are unaffected. C5 uses new frozen seeds.

## Preflight identity checks (before the freeze)

| Check | Result |
|---|---|
| Chat template SHA-256 | match |
| Snapshot is the pinned revision | yes |
| Compliance transform vs `formal_truth` | 2,916 / 2,916 |
| Immediate rendered-prompt hash and token count | 2,916 / 2,916 |
| RTS message hash, rendered hash and token count | 2,916 / 2,916 |
| C3 context length vs historical Stage D | 2,916 / 2,916 |
| C3 candidate IDs vs historical | 2,916 / 2,916 |
| Label IDs in context, every condition (bare 32/33, spaced 362/425) | all match, 0 problems |
| Saved trace IDs vs re-tokenised text | 0 equal; 2,916 overshoot the marker. This is the documented reason C3 is built from text. |
| Repeat scoring, C0 (128 rows, reversed order) | max abs(Δ) 0.125, 0 flips |
| Repeat scoring, C3 (128 rows, reversed order) | max abs(Δ) 0, 0 flips |
