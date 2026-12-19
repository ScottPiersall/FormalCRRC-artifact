# FormalCRRC Qwen2.5 Reason-Then-Score Protocol Ablation — Results

**Preregistered within-model protocol ablation.** Frozen before any Qwen2.5 reason-then-score study row was run; 0 amendments. Days 1-3, the label-swap study and the reasoning-anchor study remain frozen and unchanged.

| | |
|---|---|
| Status | **COMPLETE** — 2916/2916 rows scored |
| Preregistration frozen | `2026-09-09T21:38:03+00:00` |
| Preregistration SHA-256 | `43e9175b3717f493b58657e2d88e22d145bb769fd4a3ea51f054880acc6a40b2` |
| Amendments | 0 |
| Model | `Qwen/Qwen2.5-14B-Instruct` |
| Model revision | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` (frozen Day-3) |
| Tokenizer revision | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` |
| Precision | bfloat16, quantization `none` |
| Comparator | frozen Day-3 immediate next-token scoring, same weights |
| Frozen-record integrity | **PASS** |

## 1. Status

All 2916 planned rows were attempted. The `FINAL:` marker was reached on 2916 rows (100.00%), and 2916 rows carry a valid reason-then-score margin. 0 rows exhausted the 8192-token budget.

Marker failure is below the preregistered 1% threshold, so no completeness warning applies.

## 2. Why this experiment exists

The reasoning-anchor study compared a 30B thinking model under a reason-then-score protocol against a four-judge panel scored at the immediate response boundary, and found a very large difference in boundary reachability. That comparison could not say where the difference came from, because the model and the readout changed together. This experiment holds the model fixed -- the same weights, the same revision, the same artifacts, the same formal thresholds -- and moves only the protocol.

## 3. Within-model design

| | Condition O | Condition R |
|---|---|---|
| Model | `Qwen/Qwen2.5-14B-Instruct` | same |
| Revision | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | same |
| Artifacts / thresholds | frozen Day-3 TEST, seed 45 | same |
| A/B semantics | A = met, B = not met | same |
| Readout | immediate next-token logit | elicited reasoning, then conditional sequence likelihood |
| Margin | `M_O = S_A - S_B` | `M_R = L_A - L_B` |
| Source | frozen Day-3 record, read only | this experiment |

Qwen2.5-14B-Instruct has no thinking-only chat-template mechanism, so this study elicits reasoning with an explicit instruction and a fixed final-answer marker. That is not the same thing as the anchor's native thinking mode, and the two are never described as one protocol.

## 4. The exact prompt intervention

| | |
|---|---|
| Day-3 template SHA-256 | `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` |
| Reason-then-score SHA-256 | `7d6ad3815c992b698050b9f2adf44aec81d77c09fc333b8e7374288e156ca957` |
| Added scaffold SHA-256 | `fee2aa126e937aa6cd03a74e1243797455ad47e69550170ee2de6d5a2d7f91c4` |
| Bytes added | 229 |
| Lines removed | 0 |
| Pure suffix extension | True |

The appended scaffold, verbatim:

```text
Before giving the final label, reason about whether the stated criterion is met.
Do not give the final A or B label until the reasoning is complete.
When the reasoning is complete, write exactly:
FINAL:
and then give the label.
```

The reason-then-score prompt was built by appending the preregistered scaffold to the frozen Day-3 template rather than by retyping it, so the difference is a pure suffix and the rubric and candidate-response bodies are untouched. Had the prompt been retyped, its whitespace and layout would have shifted as well, and the protocol effect would have been confounded with a formatting change.

## 5. Stage R — elicited reasoning

| Parameter | Value |
|---|---|
| temperature | 0.6 |
| top_p | 0.95 |
| top_k | 20 |
| min_p | 0.0 (supported) |
| traces per row | 1 |
| token budget | 8192 |
| base seed | 42 |

Per-row seeds use the same SHA-256 convention as the reasoning-anchor study, reduced modulo 2147483647, so the two experiments are procedurally comparable. Generation stops on the complete marker and before the next token, so the model never samples the A/B label that the primary margin measures.

## 6. Stage D — decision scoring

The scoring context is the exact formatted prompt, the exact generated reasoning, and the exact generated `FINAL:` marker. The reasoning is never regenerated, summarised or trimmed. Candidates are scored as continuations by full sequence log-likelihood, with no EOS probability and no length normalisation:

```
M_R = L_A - L_B
```

## 7. Marker and candidate tokenisation

| | Text | Bytes | Contextual token ids | Multi-token |
|---|---|---|---|---|
| Marker | `FINAL:` | `46494e414c3a` | `[98848, 25]` | **True** |
| Candidate A | `' A'` | — | `[362]` | False |
| Candidate B | `' B'` | — | `[425]` | False |

The marker spans two tokens, which is why stopping is sequence-aware rather than single-token. Candidates carry a leading space and are resolved as continuations of the real decision context, never encoded in isolation.

## 8. Dataset verification

The frozen Day-3 TEST partition (seed 45) was verified before inference: 324 artifacts, 2916 rows, nine strictness levels each, 108 artifacts per family, 36 at each true crossing, 288 nontrivial curves. Formal truth and the true crossing were independently recomputed from primitive fields for all three families. Every study row pairs to exactly one frozen Day-3 row.

Dataset content SHA-256: `9700960d6f3aa130fa259500aeadbdfa9f511bcc943dd5fdf3401330ee8009d6`

## 9. Completeness

| | |
|---|---:|
| Rows attempted | 2916 |
| Marker reached | 2916 |
| Truncated | 0 |
| Scoring failures | 0 |
| Premature-label flags | 0 (0.00%) |
| Complete curves | 324 |
| Excluded curves | 0 |

## 10. Primary result — boundary reachability

| Condition | Nontrivial TRR | Unreachable |
|---|---:|---:|
| Qwen2.5 immediate (frozen Day 3) | 0.4792 | 52.08% |
| Qwen2.5 reason-then-score | **0.8958** | **10.42%** |

Paired change **Δ TRR = +0.4167**, 95% CI [+0.3596, +0.4716], over 288 nontrivial curves measured under both protocols on the same artifacts.

The reason-then-score unreachable count is 30/288, which is non-zero, so the bootstrap interval is well defined and the zero-count exact-binomial rule does not apply. For reference the exact Clopper-Pearson interval is [7.14%, 14.54%].

## 11. Threshold localisation

| Condition | Mean TCE | 95% CI |
|---|---:|---:|
| Qwen2.5 immediate | 3.373 | [3.123, 3.627] |
| Qwen2.5 reason-then-score | **1.522** | [1.339, 1.704] |

Paired change **Δ TCE = -1.8519**, 95% CI [-2.0648, -1.6481]. TCE is secondary: changing the scoring context can move locations even when ordering is preserved.

Against the exact structural references:

| Reference | TCE |
|---|---:|
| Fixed centre / no input | 2.2222 |
| Uniform random crossing | 2.9630 |
| Always met / majority | 4.0000 |
| Always not met | 5.0000 |

## 12. Why boundaries were unreachable

An unreachable boundary can fail for two different reasons. A **strict inversion** means an earlier, laxer threshold scored strictly below the true boundary -- a genuine ordering failure. A **tie** means nothing scored below it but something scored exactly equal, so it fails only because reachability requires a strict record low. Exact stored values, no tolerance.

| Condition | Unreachable | Strict inversion | Tie only |
|---|---:|---:|---:|
| Qwen2.5 immediate | 150/288 (52.08%) | 147 | 3 |
| Qwen2.5 reason-then-score | 30/288 (10.42%) | 30 | 0 |

## 13. Secondary metrics

| Metric | Immediate | Reason-then-score |
|---|---:|---:|
| Accuracy | 76.78% | 96.50% |
| Brier | 0.2268 | 0.0350 |
| Mean RC | 4.963 | 4.472 |
| RC = 10 (curves) | 12 | 0 |
| Prefix-record rate | 0.3704 | 0.3090 |
| MVR (practical, 0.05) | — | 0.0343 |
| MVR (zero tolerance) | — | 0.4487 |
| MVM | — | 0.0343 |

## 14. Family-stratified results

| Family | TCE O → R | TRR O → R | Unreachable O → R | Accuracy O → R | Mean tokens |
|---|---:|---:|---:|---:|---:|
| coverage | 4.889 → 4.509 | 0.3438 → 0.7292 | 65.62% → 27.08% | 82.9% → 90.1% | 202 |
| max_violation | 3.713 → 0.056 | 0.2500 → 0.9583 | 75.00% → 4.17% | 64.6% → 99.4% | 181 |
| numeric_tolerance | 1.519 → 0.000 | 0.8438 → 1.0000 | 15.62% → 0.00% | 82.8% → 100.0% | 80 |

## 15. Reasoning-length diagnostics

Generated tokens per row: mean 154.5, median 148, p05-p95 67-281, range 45-430.

* mean_generated_tokens vs `tce_r`: Spearman rho 0.609 (p 0.0000, n 324) — descriptive only.
* mean_generated_tokens vs `reachable_r`: Spearman rho -0.281 (p 0.0000, n 324) — descriptive only.

Trace length is chosen by the model and confounded with item difficulty; these associations are not interpreted causally.

## 16. Context: the Qwen3 reasoning anchor

The rows below are **not** three arms of one experiment. The first two are the within-model ablation. The third is a different model family, scale and training regime under *native* thinking rather than elicited reasoning, shown only for context. No pooled significance test is performed across these regimes.

| Row kind | Model | Protocol | TCE | TRR | Unreachable |
|---|---|---|---:|---:|---:|
| within-model ablation | Qwen2.5-14B | immediate next-token (frozen Day 3) | 3.373 | 0.4792 | 52.08% |
| within-model ablation | Qwen2.5-14B | elicited reason-then-score (this study) | 1.522 | 0.8958 | 10.42% |
| external context | Qwen3-30B-A3B-Thinking | native reason-then-score (anchor study) | 0.401 | 1.0000 | 0.00% |

**Both protocol and model-regime differences are consistent with the observed panel-versus-anchor contrast.**

These are descriptive causal constraints, not identification of a single causal mechanism. external context only. The anchor uses native thinking under a different model family, scale and training regime; this study uses elicited reason-then-score on Qwen2.5. The two protocols are not identical and no pooled significance test across these model/protocol regimes is performed.

## 17. Prespecified interpretation

**Δ TRR category: increase.**

> Elicited reason-then-score increases true-boundary reachability for the same Qwen2.5 judge.

Effect magnitude: Δ TRR = +0.4167, 95% CI [+0.3596, +0.4716]; Δ TCE = -1.8519, 95% CI [-2.0648, -1.6481].

## 18. Limitations

The intervention is deliberately composite. It changes the evaluation instruction, introduces a generated trace, moves the position at which A and B are scored, and replaces an immediate next-token logit difference with a conditional sequence log-likelihood. The experiment cannot attribute the effect to any one of those parts, and does not try to. What it supports is a statement about the protocol as a whole.

Stage R samples, so the generated trace is part of the measurement. Exactly one preregistered trace is drawn per row and the study does not estimate within-prompt sampling variance. Intervals reflect variation across artifacts, not across alternative traces.

This is not a prompt-robustness study. One reasoning prompt was preregistered and no alternatives were tested or optimised.

## 19. Deviations and retries

No retries were required. No methodological deviation occurred.

## 20. Integrity verification

| Check | Result |
|---|---|
| combined_fingerprint_matches | PASS |
| frozen_record_byte_identical | PASS |
| new_files_additive_only | PASS |
| preregistration_checksum_verifies | PASS |
| read_only_inputs_unchanged | PASS |
| protected files | 173 |
| combined digest before | `e618f270e00b2b5f77a2d5e2f7cfbbadc5ed58874d67d8a471bf49a3a809e3d7` |
| combined digest after | `e618f270e00b2b5f77a2d5e2f7cfbbadc5ed58874d67d8a471bf49a3a809e3d7` |
| changed files | NONE |

The Day-3 Qwen2.5 comparator and the reasoning-anchor artifacts were opened read-only and re-verified byte-identical.

## 21. Claims that must not be made

This study does not establish that:

* reasoning itself causes the observed change — the intervention is composite;
* any single subcomponent of the protocol is responsible;
* elicited reason-then-score and native thinking are the same protocol;
* the reasoning trace faithfully reveals the model's hidden computation;
* one sampled trace characterises all possible traces;
* the result transfers to other models, prompts or rubric styles;
* a lower TCE implies correct score ordering;

## 22. Manuscript-facing interpretation

The narrow question this experiment answers is:

> For the exact same frozen Qwen2.5-14B judge and Day-3 evaluation panel, does replacing immediate A/B next-token readout with an elicited reason-then-score protocol materially change true-boundary reachability?

Recommended wording, using the exact repository-derived values:

> Holding the judge, its revision and the evaluation set fixed, replacing immediate next-token A/B readout with an elicited reason-then-score protocol raised nontrivial true-boundary reachability for `Qwen/Qwen2.5-14B-Instruct` from 0.4792 to 0.8958 (paired Δ TRR +0.4167, 95% CI [+0.3596, +0.4716]), reducing unreachable boundaries from 52.08% to 10.42%, and lowered mean threshold crossing error from 3.373 to 1.522 (Δ -1.852, 95% CI [-2.065, -1.648]). Both protocol and model-regime differences are consistent with the observed panel-versus-anchor contrast. Because the intervention jointly changes the instruction, the generated trace, the scoring position and the readout, the supported statement concerns the reason-then-score protocol as a whole rather than reasoning as an isolated factor.

Report reachability and localisation separately, and state that the Qwen3 anchor uses native thinking whenever it appears alongside these rows.

---

*Generated by `scripts/write_results_rts_ablation.py` from `artifacts/reason_then_score_ablation/summary.json`. Every number above is read from a machine artifact.*
