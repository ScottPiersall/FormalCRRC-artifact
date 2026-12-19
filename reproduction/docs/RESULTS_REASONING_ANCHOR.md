# FormalCRRC Reasoning-Capable External Anchor — Results

**Preregistered post-study external-anchor experiment.** Frozen before any FormalCRRC evaluation with this model; 0 amendments. Days 1-3 and the label-swap study remain frozen and unchanged.

| | |
|---|---|
| Status | **COMPLETE** — 2916/2916 rows scored |
| Preregistration frozen | `2026-09-09T18:54:49+00:00` |
| Preregistration SHA-256 | `b32c547bf8ba994937e144bed8fec0673af7553c0c7c3aca6838239f3ba6582b` |
| Amendments | 0 |
| Anchor model | `Qwen/Qwen3-30B-A3B-Thinking-2507` |
| Model revision | `144afc2f379b542fdd4e85a1fcd5e1f79112d95d` |
| Tokenizer revision | `144afc2f379b542fdd4e85a1fcd5e1f79112d95d` |
| Precision | bfloat16, quantization `none` |
| Protocol | reason-then-score (Stage R + Stage D) |
| Frozen-record integrity | **PASS** |

This model is a **reasoning-capable open-weight external anchor**. It is not a frontier proprietary judge and is not described as one anywhere in this document.

## 1. Status

All 2916 planned rows were attempted. 2916 reasoning traces reached the native end-of-thinking delimiter and 2916 rows carry a valid primary margin. 0 rows exhausted the 8192-token budget (0.00%).

Truncation is below the preregistered 1% threshold, so no completeness warning applies.

## 2. Why reason-then-score was required

The original Day-3 panel was scored at the immediate response boundary: the A-vs-B margin was read from the next-token logits at the first generated position. That procedure cannot be transferred to this model. `Qwen3-30B-A3B-Thinking-2507` is a thinking-only model whose native chat template *opens* a reasoning block in the generation prompt, so the first generated token begins its reasoning rather than its judgment. Scoring A and B there would have measured the start of a thought, not the end of one, and would have produced a number that looked like a Day-3 margin while meaning something entirely different.

## 3. The exact scoring procedure

**Stage R — reasoning generation.** The frozen Day-3 user message is passed
through the model's native chat template and generation continues until the
native `</think>` delimiter (token id `151668`, a single token) or the
8192-token budget is exhausted. A trace that never
produced the delimiter is marked truncated; the delimiter is never fabricated.

**Stage D — decision scoring.** The standardised decision context is the
original formatted prompt, the exact generated reasoning including its
delimiter, then the frozen post-thinking separator. Candidates `A` and `B` are
tokenised as *continuations of that context* — never in isolation — and scored
by full sequence log-likelihood, so a multi-token candidate is handled
correctly. The canonical margin is

```
M = L_A - L_B
```

with `M > 0` meaning the criterion is judged met and `M = 0` counting as met,
exactly as in Day 3. No free-form final answer is generated for the primary
margin.

The post-thinking separator was not chosen; it was read out of the model's own chat template, whose assistant branch renders a completed turn with exactly two newlines between the end-of-thinking delimiter and the answer. It was fixed before any FormalCRRC row was scored and was never revisited in light of an outcome.

## 4. Generation configuration

| Parameter | Value |
|---|---|
| temperature | 0.6 |
| top_p | 0.95 |
| top_k | 20 |
| min_p | 0.0 |
| reasoning samples per row | 1 |
| reasoning token budget | 8192 |
| experiment base seed | 42 |

Per-row seeds are derived deterministically: `seed_r = int.from_bytes(sha256(f'{base_seed}|{artifact_id}|{strictness_index}'.encode('utf-8')).digest()[:8], 'big') % 2147483647. SHA-256 is used because Python's built-in hash() is process-randomised and would not reproduce across runs. The reduction modulus is 2**31 - 1, the largest signed 32-bit prime, which keeps the seed inside the range every sampler accepts.`

## 5. Dataset verification

The frozen Day-3 TEST partition (seed 45) was verified before inference: 324 artifacts, 2916 rows, 9 strictness levels each, 108 artifacts per family, 36 artifacts at each true crossing 1-9, and 288 nontrivial curves. Formal truth and the true crossing were independently recomputed from primitive dataset fields for all three families; no model output was used in that validation.

## 6. Completeness and curve exclusion

| | |
|---|---:|
| Rows attempted | 2916 |
| Reasoning completed | 2916 |
| Truncated | 0 |
| Other failures | 0 |
| Complete curves | 324 |
| Excluded curves | 0 |

A curve is excluded from curve-level TCE/TRR if and only if one or more of its nine strictness levels lacks a valid primary margin (reasoning truncated, or scoring failed). No exclusion depends on the value of any margin or on model performance.

## 7. Primary results

| Metric | Value | 95% CI |
|---|---:|---:|
| Mean TCE | 0.401 | [0.318, 0.491] |
| Nontrivial TRR | 1.0000 | [1.0000, 1.0000] |
| Unreachable fraction | 0.00% | [0.00%, 0.00%] |

Computed over 324 complete curves, of which 288 have a nontrivial true boundary (`j* in 1..8`) and therefore carry ordering information.

## 8. Secondary metrics

| Metric | Value |
|---|---:|
| Accuracy | 91.56% |
| Brier score | 0.0490 |
| MVR (practical, tol 0.05) | 0.0953 |
| MVR (zero tolerance) | 0.4178 |
| MVM | 0.0329 |
| Mean reachable count RC | 4.873 |
| Prefix-record rate | 0.3592 |
| Mean reasoning tokens | 452.0 |
| Median reasoning tokens | 515.0 |
| Reasoning tokens p05-p95 | 98-843 |

## 9. Structural baseline comparison

| Reference strategy | TCE | Accuracy |
|---|---:|---:|
| Fixed centre / no input | 2.2222 | 75.3086% |
| Uniform random crossing | 2.9630 | 67.0782% |
| Always met / majority | 4.0000 | 55.5556% |
| Always not met | 5.0000 | 44.4444% |
| **Reasoning anchor** | **0.401** | **91.56%** |

These are structural references, not learned competitors. Any statement of the form "better than random" names both the metric and the reference strategy; the anchor is never called better than random generically.

## 10. Contextual comparison with the original Day-3 panel

The anchor is not a fifth member of the Day-3 panel and must not be read as one. It differs from those judges in scale, in training and -- decisively -- in inference procedure. Every comparison below is descriptive context, not a controlled contrast, and no pooled test treating the five models as exchangeable samples is performed.

| Row kind | Model / strategy | Inference mode | TCE | Unreachable |
|---|---|---|---:|---:|
| structural reference | Fixed center / no input | no model input | 2.222 | — |
| structural reference | Uniform random crossing | no model input | 2.963 | — |
| structural reference | Always met / majority class | no model input | 4.000 | — |
| original Day-3 judge | Qwen2.5-14B | immediate next-token logit | 3.373 | 52.08% |
| original Day-3 judge | Llama-3.1-8B | immediate next-token logit | 4.904 | 72.92% |
| original Day-3 judge | Mistral-7B | immediate next-token logit | 2.938 | 66.67% |
| original Day-3 judge | Gemma-2-9B | immediate next-token logit | 3.361 | 39.58% |
| reasoning anchor | Qwen3-30B-A3B-Thinking | reason-then-score (Stage R + Stage D) | 0.401 | 0.00% |

## 11. Family-stratified results

| Family | Curves | TCE | TRR | Unreachable | Accuracy | Brier | Mean tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| coverage | 108 | 0.056 | 1.0000 | 0.00% | 98.77% | 0.0084 | 606.7 |
| max_violation | 108 | 0.352 | 1.0000 | 0.00% | 91.36% | 0.0445 | 629.4 |
| numeric_tolerance | 108 | 0.796 | 1.0000 | 0.00% | 84.57% | 0.0939 | 119.8 |

## 12. Scalar-readout diagnostic (RC = 10)

`RC = 10` occurs for 0 of 324 complete curves (0.00%).

* This diagnostic is inherited from the post-study step-function proposition; not an original Day-3 endpoint.
* RC = 10 is a necessary consequence of the strict scalar latent-estimation / readout model.
* **RC = 10 does not prove the model actually uses that representation; necessity is not sufficiency.**

## 13. Reasoning-length diagnostics

* mean_reasoning_tokens vs `tce_raw`: Spearman rho -0.201 (p 0.0003, n 324) — descriptive association only; not causal.
* mean_reasoning_tokens vs `translation_reachable`: **undefined** — the outcome is constant across all 324 curves, so no rank correlation exists.

Trace length is chosen by the model and is confounded with item difficulty, so these associations are reported as descriptive and are not interpreted causally.

## 14. Prespecified interpretation

**Outcome category C.**

> The reasoning-capable anchor does not reproduce Day-3 boundary unreachability under this reason-then-score protocol.

The unreachable fraction is 0.00%, against the original Day-3 panel range 39.58%-72.92%. TCE is reported separately and is not collapsed with TRR into a single success or failure label.

## 15. Limitations

Stage R samples, so the generated trace is part of the measurement rather than a fixed property of the prompt. The study uses exactly one preregistered reasoning sample per row and does not estimate within-prompt sampling variance. Uncertainty intervals therefore reflect variation across artifacts, not variation across alternative reasoning samples.

The protocol also differs from Day 3 by construction, so a difference in any metric confounds model capability with inference procedure. The study cannot separate those two, and does not try to.

## 16. On recalibration

Additive translation is complete for first-crossing locations obtainable under any uniform strictly order-preserving scalar recalibration. Recovering a non-prefix-record boundary therefore requires changing the ordering itself, or using threshold- or artifact-dependent information. A richer monotone recalibration does not help.

## 17. Deviations and retries

No retries were required. No methodological deviation occurred.

## 18. Integrity verification

| Check | Result |
|---|---|
| combined_fingerprint_matches | PASS |
| day3_inputs_read_only | PASS |
| frozen_record_byte_identical | PASS |
| new_files_additive_only | PASS |
| preregistration_checksum_verifies | PASS |
| protected files | 147 |
| combined digest before | `4938e3dd1c67853801d018a2f0a4c778571f8a7f1596decea4c26fd74a404188` |
| combined digest after | `4938e3dd1c67853801d018a2f0a4c778571f8a7f1596decea4c26fd74a404188` |
| changed files | NONE |

## 19. Claims that must not be made

This study does not establish that:

* Qwen3 represents all frontier judges, or any proprietary API judge;
* reasoning generally causes better or worse judge reliability;
* chain-of-thought is causally responsible for any observed difference;
* the reasoning trace faithfully reveals the model's hidden computation;
* one sampled reasoning trace characterises all possible reasoning paths;
* a lower TCE implies correct score ordering;
* a higher TRR implies a scalar latent representation;
* failure of this anchor invalidates FormalCRRC;
* success of this anchor proves FormalCRRC generalises to semantic rubrics;
* the comparison with the original models is perfectly controlled;

The correct term for this model is **reasoning-capable open-weight external anchor**, not "frontier judge".

## 20. Manuscript-facing interpretation

The narrow question this experiment answers is:

> Does the central FormalCRRC localisation/reachability phenomenon remain observable in a substantially more capable reasoning-enabled judge under a preregistered reason-then-score protocol?

Recommended wording, using the exact repository-derived values:

> Under a preregistered reason-then-score protocol, the reasoning-capable open-weight external anchor `Qwen/Qwen3-30B-A3B-Thinking-2507` reaches a mean threshold crossing error of 0.401 (95% CI [0.318, 0.491]) and leaves 0.00% of nontrivial formal boundaries unreachable by any additive translation (95% CI [0.00%, 0.00%]), against 39.58%-72.92% for the original four-judge panel scored at the immediate response boundary. The reasoning-capable anchor does not reproduce Day-3 boundary unreachability under this reason-then-score protocol.

Report TCE and reachability separately rather than collapsing them into a single verdict, and state the procedural difference whenever the anchor appears beside the original panel.

---

*Generated by `scripts/write_results_reasoning_anchor.py` from `artifacts/reasoning_anchor/summary.json`. Every number above is read from a machine artifact.*
