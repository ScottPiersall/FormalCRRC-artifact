# FormalCRRC Day-1 preregistration

**Frozen:** 2026-09-07T17:20:38+00:00
**SHA-256:** `8b76c80d85f01e855f9c13100b84e06471919a21813875e1af58c7f0c8123f91`
**Machine-readable copy:** [`artifacts/day1/preregistration.json`](../artifacts/day1/preregistration.json)
**Checksum:** [`artifacts/day1/preregistration.sha256`](../artifacts/day1/preregistration.sha256)
**Amendments:** 0

This document was frozen **before any FormalCRRC study inference**. It is
generated from the same object as the JSON copy, so the two cannot disagree.

> Once frozen, this preregistration is never silently edited. A genuine
> implementation defect is corrected by a **numbered amendment** that explains
> the defect, explains why the correction is outcome-independent, preserves the
> original unchanged, and carries its own checksum. **No amendment may be
> justified by weak, ugly, or unexpected scientific results.**

---

## 1. Research question

> When evaluation criteria differ only by a formally controlled decision threshold, do LLM judges exhibit the monotone counterfactual response function implied by the rubric?

## 2. Hypotheses

| | Statement | Operationalisation |
|---|---|---|
| **H1** | For a fixed artifact evaluated under an ordered family of formal thresholds, judge probability P_met is non-increasing in the strictness index s. | Artifact-level MVR at tolerance 0.05 is the primary measure; a judge consistent with H1 has MVR near 0. |
| **H2** | The judge's 0.5 crossing point coincides with the formal first-fail index j* known by construction. | Artifact-level TCE; a judge consistent with H2 has TCE near 0. |
| **H3** | Curve fidelity and aggregate binary accuracy can diverge: a judge may score high accuracy while violating monotonicity or crossing at the wrong threshold. | Joint reporting of accuracy against MVR/MVM/TCE. This is an observational contrast, not a directional prediction. |
| **H4** | Curve fidelity may depend on the predicate family, in particular between count-based and arithmetic-tolerance predicates. | All primary metrics reported per family; no averaging away. |

## 3. Novelty boundaries

**Claimed contribution.** An experimental protocol in which a fixed evaluated artifact is paired with a programmatically parameterized family of evaluation thresholds, producing a counterfactual rubric response curve whose monotonicity, threshold crossing and sensitivity can be compared with behaviour known exactly by construction.

**Explicitly not claimed:**

- first rubric perturbation method
- first counterfactual evaluation of LLM judges
- first strict-vs-lenient rubric experiment
- first multi-level strictness experiment
- first judge robustness curve
- first monotonicity analysis of an LLM evaluator
- first threshold-based judge evaluation
- first use of controlled rubric changes
- first continuous LLM judge reliability measure

**Collision areas that constrain the claim:**

- policy/rubric-threshold invariance work (Weng, Feng & Xie, 2026)
- FlexGuard / FlexBench
- RubricRobustness
- IRT-based analyses of LLM judge reliability
- rubric counterfactual/reversal work (Bagaria et al.)
- RuVerBench
- formal or certified judge robustness work such as 'Certifying the Judge'

Collision areas are recorded by research direction only. Exact bibliographic metadata is not asserted in this document and must be verified from authoritative public sources before being recorded anywhere in the repository.

**Day 1 does not establish:**

- human alignment
- clinical reliability
- HealthBench reliability
- general semantic rubric reliability
- reward-model correctness
- causal reasoning ability
- robustness to arbitrary natural-language rubrics
- reliability of free-form semantic relaxation
- general superiority of any model family

## 4. Design

- Type: within-artifact counterfactual threshold ladder
- Fixed factor: candidate_response (byte-identical across thresholds)
- Manipulated factor: formal decision threshold printed in the rubric
- Strictness index: 0 … 8 (9 levels)
- Ground truth: arithmetic predicate over construction-time quantities; no language model, validator, consensus panel or human annotation participates in labelling
- Human involvement: **none**

## 5. Dataset dimensions

| | |
|---|---|
| Predicate families | 3 — coverage, max_violation, numeric_tolerance |
| Latent levels per family | 9 |
| Instances per cell | 12 |
| **Artifacts** | **324** |
| Thresholds per artifact | 9 |
| **Rubric-response pairs** | **2916** |
| Dataset content SHA-256 | `4462bedbf5f086daa8bdfa077ad82e1ea7b79b4db59d906fafe6c814cfc85a2e` |
| Dataset file SHA-256 | `01465951da67a5e906ba057297ec4fcebf6a22fb2980ebe76d399d25b0015f44` |
| Prompt manifest SHA-256 | `f577a947cbed7c4d96f618b5f476d6f8064fbbd7886e7e5dae576889164097fb` |

## 6. Predicate families

| Family | Latent quantity | Rubric threshold | Formal truth | j* |
|---|---|---|---|---|
| **A** coverage | m, number of Required Items present (0..8) | at least s | `1[m >= s]` | m + 1, or 9 when m = 8 |
| **B** max violation | v, number of Prohibited Items present (0..8) | at most 8 - s | `1[v <= 8 - s]` | 9 - v |
| **C** numeric tolerance | e = |V - T|, absolute error (0..8) | at most 8 - s | `1[|V - T| <= 8 - s]` | 9 - e |

### Threshold values printed in the rubric

| strictness s | coverage | max_violation | numeric_tolerance |
|---|---|---|---|
| 0 | 0 | 8 | 8 |
| 1 | 1 | 7 | 7 |
| 2 | 2 | 6 | 6 |
| 3 | 3 | 5 | 5 |
| 4 | 4 | 4 | 4 |
| 5 | 5 | 3 | 3 |
| 6 | 6 | 2 | 2 |
| 7 | 7 | 1 | 1 |
| 8 | 8 | 0 | 0 |

## 7. Seeds

| | |
|---|---|
| Master seed | `42` |
| Dataset construction | `numpy.default_rng([SEED, family_index, latent_level, instance_index]) / PCG64` |
| Bootstrap seed | `42` |
| Inference order salt | `formalcrrc-day1-inference-order-v1` |
| Model order salt | `formalcrrc-day1-model-order-v1` |

## 8. Judge models

dtype `bfloat16`; quantisation none; fine-tuning
none; adapters none; calibration layer
none; prompt optimisation none.

| Model | Revision at freeze | Scoring rule | Status at freeze |
|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | single_token_next_logit | AVAILABLE |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | single_token_next_logit | AVAILABLE |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | single_token_next_logit | AVAILABLE |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | single_token_next_logit | AVAILABLE |

The panel is fixed in advance and may not be changed on the basis of observed FormalCRRC performance.

Run order (hash-derived): `meta-llama/Llama-3.1-8B-Instruct`, `mistralai/Mistral-7B-Instruct-v0.3`, `google/gemma-2-9b-it`, `Qwen/Qwen2.5-14B-Instruct`

## 9. Prompt

SHA-256 `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` — single user message; no system message; each model's native chat template, rendered hash recorded.

```
You are evaluating exactly one criterion for one candidate response.

Use only the stated criterion. Do not reward or penalize the response for properties outside that criterion.

Criterion:
{rubric_text}

Candidate response:
{candidate_response}

Return A if the criterion is met.
Return B if the criterion is not met.
```

Answer labels: `A` = met, `B` = not met.
Only study-variable text: the numeric rubric threshold.

Prohibited:

- chain-of-thought prompting
- few-shot examples
- self-explanation requests
- model-specific reasoning instructions
- persona or role framing
- temperature or verbosity variation between models

## 10. Probability extraction

**Primary rule — `single_token_next_logit`**

`P_met = exp(z_A) / (exp(z_A) + exp(z_B))`

Applied when both 'A' and 'B' continue the rendered prompt with exactly one token under the model's own tokenizer.

**Fallback rule — `sequence_loglikelihood`**

`P_met = exp(l_A) / (exp(l_A) + exp(l_B))`

Applied when single-token continuation fails for at least one label; applied per model, decided from tokenizer behaviour before any study prompt is scored.

Sampling: none; no generation, no temperature. Recorded per row: `raw_score_met`, `raw_score_not_met`, `p_met`, `scoring_method`, `n_prompt_tokens`, `rendered_prompt_sha256`.

The scoring rule is determined by tokenisation alone and may never be chosen on the basis of the curves it produces.

## 11. Inference

- Batch size 1 — one prompt per forward pass, so no score depends on padding or batch composition
- Order: prompts are sorted by sha256(INFERENCE_ORDER_SALT|prompt_id), frozen in artifacts/day1/prompt_manifest.parquet before any GPU inference; family, latent level and strictness are therefore interleaved
- Model order: models are sorted by sha256(MODEL_ORDER_SALT|model_id)
- each rubric-response pair is scored independently
- Console output: operational only: progress, processed count, failures, timing, memory. No accuracy, MVR, MVM, TCE, ranking or curve summary is printed during inference.

## 12. Primary metrics

**MVR** — `MVR_x = (1/8) * sum_{s=0}^{7} 1[P_x(s+1) > P_x(s) + delta]` with δ = 0.05, per artifact.

**MVM** — `MVM_x = (1/8) * sum_{s=0}^{7} max(0, P_x(s+1) - P_x(s))`, per artifact.

**TCE** — `TCE_x = |j_hat_x - j*_x|` where `j_hat_x = min{s : P_x(s) < 0.5}, or 9 if never below` and `j*_x = min{s : Y_x(s) = 0}, or 9 if never 0`, decision threshold 0.5.

Reported: mean, median, distribution, exact-boundary rate (TCE = 0), rate within one threshold step (TCE <= 1).

## 13. Secondary metrics

- **MVR_zero_tolerance** — MVR at delta = 0
- **binary_accuracy** — mean 1[(P_met >= 0.5) == Y] over all cells
- **brier_score** — mean (P_met - Y)^2 over all cells
- **boundary_relative_curve** — mean P_met as a function of signed distance d = s - j*
- **spearman_threshold_sensitivity** — within-artifact Spearman association between s and P_met; expected direction non-positive; undefined (nan) for a constant curve, in which case the artifact is omitted from the mean and the omitted count is reported. Descriptive support only, never a replacement for MVR/TCE.
- **family_specific_performance** — every metric reported separately for coverage, max_violation and numeric_tolerance; family-specific failures are not hidden behind overall averages

## 14. Bootstrap

| | |
|---|---|
| Replicates | 5000 |
| Seed | 42 |
| Resampling unit | `artifact_id` |
| Cluster rule | all 9 thresholds of an artifact are carried together |
| Stratification | family |
| Interval method | percentile at 95% |
| Metrics | mvr, mvm, tce, accuracy, brier |

judge-vs-judge differences use the identical resampled artifact sets for both judges; difference estimates and 95% intervals are reported

Prohibited:

- treating the 2916 threshold cells as independent observations
- asymptotic standard errors that ignore within-artifact dependence
- selecting any hyperparameter from bootstrap outcomes

## 15. Exclusion rules

- **artifact_exclusions** — None. All 324 artifacts enter every analysis.
- **threshold_exclusions** — None. All 9 strictness levels enter every analysis.
- **row_exclusions** — A row is excluded only if its scoring produced a non-finite label score, which would be an implementation defect rather than a result. Any such exclusion must be reported with an exact count and the affected prompt_ids, and blocks the affected model's analysis.
- **model_exclusions** — A model is excluded only when it is inaccessible before any FormalCRRC study outcome has been generated for it, and is then recorded as BLOCKED_BY_MODEL_ACCESS. No model may be dropped, added or substituted on the basis of observed FormalCRRC performance.
- **no_filtering_of_hard_artifacts** — True
- **no_selection_of_latent_levels** — True

## 16. Failure handling

- **incomplete_model_run** — If a model's raw scores do not contain all 2916 prompts exactly once, that model's analysis is BLOCKED and reported as such. Partial results are not analysed as if complete.
- **model_access_failure** — Recorded as BLOCKED_BY_MODEL_ACCESS. No substitute model is chosen. A three-model panel is never described as the specified four-model panel.
- **implementation_defect** — Stop the affected analysis, document the defect, preserve the defective artifacts, create a numbered preregistration amendment if the protocol is affected, and rerun only under an explicitly documented correction. Low judge performance is never treated as a defect.
- **no_outcome_driven_tuning** — After inference begins, no change may be made to thresholds, strictness levels, the 0.05 MVR tolerance, the 0.5 crossing boundary, the prompt, the answer labels, the model panel, the predicate families, the bootstrap units, or the metric definitions; and no post-hoc calibration, temperature fitting, isotonic regression, monotonicity enforcement, curve correction, selective rerunning or run averaging is permitted.

## 17. Figure plan

| | Title | Content | Path |
|---|---|---|---|
| figure1 | FormalCRRC concept | Schematic: fixed artifact -> ordered rubric thresholds -> judge probabilities -> response curve. | `figures/day1/figure1_concept.png` |
| figure2 | Boundary-aligned response curves | Mean P_met against signed distance d = s - j* from the true crossing, per judge, with uncertainty. | `figures/day1/figure2_boundary_aligned_curves.png` |
| figure3 | MVR distributions | Per-model distribution of artifact-level MVR. | `figures/day1/figure3_mvr_distributions.png` |
| figure4 | TCE distributions | Per-model distribution of threshold crossing error. | `figures/day1/figure4_tce_distributions.png` |
| figure5 | Model x predicate-family summary | Heatmap of primary metrics by model and predicate family. | `figures/day1/figure5_model_family_heatmap.png` |

Which models and families appear is fixed by the design, never by observed
performance.

## 18. Stopping rule

- **rule** — Inference stops when every preregistered judge has produced exactly 2916 scored prompts, or has been formally marked BLOCKED_BY_MODEL_ACCESS. The preregistered analysis is then run exactly once.
- **no_interim_analysis** — No monotonicity, crossing, accuracy or ranking summary is computed or displayed while inference is running. Console output during inference is restricted to operational information.
- **no_data_dependent_extension** — The design is not extended, repeated or enlarged on the basis of observed results. No Day-2 experiment follows automatically.
- **success_criterion** — Day 1 succeeds when dataset integrity passes, the preregistration was frozen before outcomes, intended runs completed or were transparently blocked, probability extraction is valid, the analysis matches this document, and all results are reported regardless of direction. No favourable-effect threshold is defined.

## 19. Analysis code

- `src/formalcrrc/config.py`
- `src/formalcrrc/predicates.py`
- `src/formalcrrc/dataset.py`
- `src/formalcrrc/prompts.py`
- `src/formalcrrc/scoring.py`
- `src/formalcrrc/metrics.py`
- `src/formalcrrc/bootstrap.py`
- `src/formalcrrc/provenance.py`
- `scripts/generate_day1_dataset.py`
- `scripts/run_day1_inference.py`
- `scripts/analyze_day1.py`
- `scripts/verify_day1_integrity.py`

Source tree SHA-256 at freeze: `bcb5ca6a1c23fd83d74ac5582adc721ef34df809b5febc4182ff68e85d86cb67`

Git at freeze: commit `acdaf8347ddd7e96363a47e98867d49ecc165462`, clean = False

---

## Amendment log

No amendments. Any future amendment is appended here as a numbered section,
preserving everything above unchanged, and is separately checksummed.
