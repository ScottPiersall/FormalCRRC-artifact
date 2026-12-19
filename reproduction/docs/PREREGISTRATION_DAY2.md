# FormalCRRC Day-2 preregistration

## Separating global judge bias from threshold-response shape

**Frozen:** 2026-09-07T18:26:46+00:00
**SHA-256:** `cf742630bf5365ed12ce4770a5218e7f5b34e0d6bff2cb44d75d2d556bd3fba0`
**Machine-readable copy:** [`artifacts/day2/preregistration.json`](../artifacts/day2/preregistration.json)
**Checksum:** [`artifacts/day2/preregistration.sha256`](../artifacts/day2/preregistration.sha256)
**Amendments:** 0

Frozen **before any Day-2 study inference**. Generated from the same object as
the JSON copy, so the two cannot disagree.

> Once frozen, this document is never silently edited. A genuine implementation
> defect is corrected by a numbered amendment that explains the defect, explains
> why the correction is outcome-independent, preserves the original unchanged,
> and carries its own checksum. **Weak or unexpected scientific outcomes never
> justify an amendment.**

---

## 1. Relationship to Day 1

Day 1 motivates Day 2. Day 2 is a new, separately preregistered experiment on new data, not a modification, rerun or repair of Day 1.

Day-1 results are **unchanged and final**. Day 2 is not a repair of
Day 1 and does not reinterpret any Day-1 outcome.

| | |
|---|---|
| Day-1 preregistration SHA-256 | `8b76c80d85f01e855f9c13100b84e06471919a21813875e1af58c7f0c8123f91` |
| Day-1 baseline fingerprint | `c21b0ce94afdd3c817a38d4f021ca81189750eb3b00b5cc704b920139202d614` over 30 files |
| Day-1 dataset content SHA-256 | `4462bedbf5f086daa8bdfa077ad82e1ea7b79b4db59d906fafe6c814cfc85a2e` |
| Day-1 errata required | True |
| Preregistered Day-1 analysis files changed post-freeze | none |
| All Day-1 inference runs pinned to the freeze | True |
| Day-1 figure-hash defect present | True |

Supporting audits: `docs/DAY1_ERRATA.md`, `docs/DAY1_PROVENANCE_AUDIT.md`, `docs/DAY1_INTEGRITY_ADDENDUM.md`.

**Day-1 source extensions.** Day 2 extends shared modules in a
backward-compatible way; Day-1 outputs are unaffected and the Day-1 dataset
still reproduces content hash `4462bedbf5f086daa8bdfa077ad82e1ea7b79b4db59d906fafe6c814cfc85a2e`, which the
test suite asserts permanently.

- `src/formalcrrc/dataset.py` — added optional seed, partition, forbidden_pairs and enforce_unique_targets parameters, all defaulting to the Day-1 behaviour; no Day-1 code path altered

## 2. Research questions

**Primary.** Does correcting a judge's global decision-margin bias using an independent formal calibration set improve threshold localization on a fresh held-out FormalCRRC test set without modifying the underlying threshold-response shape?

**Secondary.** After global bias is removed, how much threshold-localization error remains?

**Additional.** Is a single global bias parameter sufficient, or does bias depend systematically on predicate family?

## 3. Hypotheses

| | Label | Statement | Quantity | Status |
|---|---|---|---|---|
| **H1** | Global bias correction | An independently fitted global intercept will improve held-out threshold localization for at least some judges. | `delta_TCE_G = TCE_raw - TCE_global, positive means improvement` | primary |
| **H2** | Residual error | Even after global intercept correction, nontrivial threshold-localization error may remain. | `TCE_global reported directly` | primary |
| **H3** | Shape invariance | Because global calibration adds a constant in margin space, every margin-based shape metric is mathematically unchanged. | `MMVR, MMVM, SPAN and margin Spearman before and after shifting` | primary |
| **H4** | Predicate-family bias | Family-specific intercept correction may outperform the single global correction. | `delta_TCE_F = TCE_global - TCE_family` | secondary |

## 4. Novelty boundaries

**Claimed contribution.** FormalCRRC uses formally controlled threshold-response curves to decompose evaluator failure into curve-location bias and residual curve-shape/boundary error under a held-out, shape-preserving calibration protocol.

The object of interest is **the decomposition, not the invention of calibration**.
None claimed. Intercept-only logistic calibration is standard and is used here precisely because it is the weakest correction that can move location without touching shape.

**Explicitly not claimed:**

- first probability calibration of an LLM
- first logit calibration
- first intercept-only calibration
- first calibration of LLM-as-a-Judge
- first study of LLM response bias
- first use of held-out calibration data
- first use of counterfactual curves
- first threshold robustness test

**Day 2 does not establish:**

- human alignment
- clinical reliability
- natural-language rubric reliability
- HealthBench reliability
- calibration on arbitrary tasks
- general superiority of any model
- that intercept calibration should be deployed
- that calibrated probabilities are true probabilities
- that semantic rubric failures reduce to global bias

## 5. The formal object

The two-label decision margin is

```text
M(s) = S_A - S_B          P_raw(s) = sigmoid(M(s))
```

where `S_A` is the raw score for answer A (criterion met). Margins are taken
from the recorded raw label scores, never reconstructed from rounded
probabilities.

The primary intervention is a single additive constant:

```text
M_G(s) = M(s) + alpha_J        slope fixed at 1.0
```

Because the same constant is added at every level,

```text
M_G(s+1) - M_G(s) = M(s+1) - M(s)
```

so the correction can move a curve relative to the decision boundary but cannot
change margin ordering, margin differences, local reversals, total span, or
Spearman ordering. **Location can change; shape cannot.** That invariance is the
experimental control.

## 6. Calibration

| | |
|---|---|
| Primary model | `global_intercept` — M_G(s) = M(s) + alpha_J |
| Free parameters per judge | 1 |
| Secondary model | `family_intercept` — M_F(s) = M(s) + alpha_{J,F} |
| Free parameters per judge | 3 |
| Objective | argmin_alpha of the calibration-set logistic log-loss; equivalently the root of sum_i [sigma(M_i + alpha) - Y_i] = 0 |
| Solver | `newton_with_bisection_safeguard` |
| Fitted on | **CALIBRATION partition only** |
| Never fitted on | TEST partition, Day-1 data, any outcome |

Interpretation: alpha > 0: the raw judge is globally too pessimistic about 'criterion met'; alpha < 0: globally too permissive; alpha near 0: little global offset. This is a decision-margin location parameter under this formal task, not a psychological or ideological property.

**Prohibited:**

- fitting alpha using TEST
- fitting alpha using any Day-1 outcome
- choosing among multiple alpha estimators based on TEST
- fitting separate offsets after inspecting which family performs poorly
- changing the decision threshold from 0.5
- fitting a slope
- temperature scaling
- isotonic regression
- Platt scaling with a free slope
- monotone regression
- per-artifact calibration
- per-threshold calibration
- per-latent-level calibration
- learned embeddings
- neural calibration
- prompt optimization

## 7. Data

| Partition | Seed | Role | Artifacts | Rows | Content hash |
|---|---|---|---|---|---|
| CAL | 43 | intercept fitting only | 324 | 2916 | `7a0ad398c53adee9…` |
| TST | 44 | held-out evaluation only | 324 | 2916 | `a1398571b3678550…` |

Totals: 5832 prompts per judge,
23328 across the panel.

### Disjointness, verified before freezing

| Check | CAL vs TEST | CAL vs Day 1 | TEST vs Day 1 |
|---|---|---|---|
| artifact_id overlap | 0 | 0 | 0 |
| rendered prompt overlap | 0 | 0 | 0 |
| family-C (target, reported) pair overlap | 0 | 0 | 0 |
| family-C candidate coincidences | 38 | 37 | 34 |

A family-C candidate response is determined by the reported value alone, an integer in a bounded range, so byte-identical candidate responses across partitions are an expected property of the shared data-generating process. They are not reused items: the (target, reported) pairs are disjoint by construction and no rendered prompt is shared.

Family C draws an integer target from a bounded range, so independent draws can coincide. Generation carries a forbidden set of (target, reported) pairs -- Day 1's, then Day 1's plus CAL's -- and redraws on collision. This guarantees that no rendered prompt is shared between Day 1, CAL and TEST. It is a documented, seed-deterministic, outcome-independent deviation from independent sampling with replacement, affecting family-C targets only.

The partition tag appears only in artifact_id and prompt_id. Prompts contain the rubric and candidate response alone.

## 8. Judge panel

Exactly the Day-1 panel at exactly the Day-1 revisions, read from the immutable Day-1 provenance. No upgrade, no branch re-resolution, no substitution, no quantisation, no fine-tuning, no adapters.

| Model | Revision | Scoring rule | Label tokens | Status at freeze |
|---|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | single_token_next_logit | A=[32] B=[33] | AVAILABLE |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | single_token_next_logit | A=[32] B=[33] | AVAILABLE |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | single_token_next_logit | A=[29509] B=[29528] | AVAILABLE |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | single_token_next_logit | A=[235280] B=[235305] | AVAILABLE |

dtype `bfloat16`. Run order: `meta-llama/Llama-3.1-8B-Instruct`, `mistralai/Mistral-7B-Instruct-v0.3`, `google/gemma-2-9b-it`, `Qwen/Qwen2.5-14B-Instruct`.

## 9. Prompt

Reused from Day 1 **byte-identically**, SHA-256
`e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` (Day 1:
`e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14`).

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

Prohibited: chain-of-thought prompting, few-shot examples, self-explanation requests, model-specific reasoning instructions, persona or role framing, temperature or verbosity variation between models.

## 10. Inference

- Batch size 1
- prompts are sorted by sha256(partition salt|prompt_id), frozen in the partition prompt manifests before any GPU inference
- Calibration salt `formalcrrc-day2-calibration-order-v1`
- Test salt `formalcrrc-day2-test-order-v1`
- Console output: operational only: processed rows, failures, timing, GPU memory. No accuracy, TCE, fitted alpha, ranking, MVR, family result or boundary curve before all intended raw runs complete.

## 11. Primary metrics

**delta_TCE_G** — TCE_raw - TCE_global, per artifact, on TEST only, with
`min{s : P_raw(s) < 0.5}, or 9` and
`min{s : sigmoid(M(s) + alpha) < 0.5}, or 9` at the
preregistered 0.5 boundary.

Reported: mean raw TCE, mean corrected TCE, mean paired improvement, medians, exact boundary rate, within-one-level rate, full TCE distribution.

**alpha_J** and **TCE_global** are reported directly.

## 12. Shape metrics

Computed on raw decision margins:

| | |
|---|---|
| MMVR | `(1/8) sum_{s=0}^{7} 1[M(s+1) > M(s)]` |
| MMVM | `(1/8) sum_{s=0}^{7} max(0, M(s+1) - M(s))` |
| SPAN | `M(0) - M(8)` |
| Spearman | within-artifact Spearman of s against M(s) |

All four are exactly or numerically invariant under any global or family-specific intercept. Verified empirically; a material deviation is an implementation defect.

## 13. Secondary metrics

Reported for RAW, GLOBAL, FAMILY: accuracy,
Brier score, exact-boundary rate, within-one-level rate, never-cross rate,
always-below rate, each broken down by predicate family.

## 14. Bias-vs-shape taxonomy

- **mislocated_but_orderly** — MMVR = 0 and TCE_raw > 1
- **locally_unstable** — MMVR > 0
- **correctly_localized** — TCE_raw = 0
- **correctable_by_global_bias** — TCE_raw > 1 and TCE_global <= 1
- **residual_localization_failure** — TCE_global > 1

Descriptive categories, predeclared before inference. They are counted and reported, never used to select favourable subsets.

## 15. Bootstrap

| | |
|---|---|
| Replicates | 5000 |
| Seed | 42 |
| Unit | `artifact_id` |
| Cluster rule | all 9 thresholds of an artifact move together in both stages |
| Stratification | family |
| Refit inside each replicate | True |
| Interval | percentile at 95% |

two independent stages per replicate: resample calibration artifacts within family and refit the intercept on that sample; independently resample test artifacts within family and apply the refitted intercept

judge-versus-judge comparisons reuse identical CAL and TEST resamples

Multiple comparisons: None. Model-specific reporting is descriptive, and no correction may be added after results are seen.

Prohibited:

- treating threshold rows as independent observations
- resampling TEST without refitting alpha
- selecting any hyperparameter from bootstrap outcomes

## 16. Exclusion rules

- **artifact_exclusions** — None. All 324 CAL and all 324 TEST artifacts are used.
- **threshold_exclusions** — None. All 9 strictness levels are used.
- **row_exclusions** — A row is excluded only if its scoring produced a non-finite label score, which would be an implementation defect rather than a result. Any exclusion is reported with an exact count and prompt_ids, and blocks the affected model.
- **model_exclusions** — A model is excluded only if its exact Day-1 revision is inaccessible or its scoring conditions no longer match the Day-1 record, and is then recorded as BLOCKED_BY_MODEL_ACCESS. No substitution.
- **family_c_candidate_coincidence** — Family-C candidate responses are determined by the reported value, a bounded integer, so byte-identical candidate strings recur across independently seeded partitions. These are NOT filtered. The (target, reported) pairs and the rendered prompts are disjoint by construction, so no evaluated item is shared; the coincidence count is reported.
- **no_filtering_of_hard_artifacts** — True
- **no_selection_of_families** — True
- **no_data_dependent_exclusion** — True

## 17. Failure handling

- **incomplete_model_run** — If a judge's raw scores do not contain all 2916 prompts exactly once on both partitions, that judge is BLOCKED and reported as such.
- **model_access_failure** — Recorded as BLOCKED_BY_MODEL_ACCESS. No substitution. A partial panel is never described as the four-model panel.
- **day1_immutability_failure** — If any Day-1 fingerprint changes, DAY1_IMMUTABILITY = FAIL and DAY2_ANALYSIS = BLOCKED. Files are not silently restored.
- **implementation_defect** — Stop the affected stage, preserve the defective output, document it, decide whether the protocol is affected, amend if necessary, and rerun only after an outcome-independent correction. Poor calibration performance is not a defect.

Once inference begins, the following are prohibited:

- changing seeds
- changing datasets
- changing calibration or test sizes
- changing models or revisions
- changing the prompt or answer labels
- changing the 0.5 decision boundary
- changing predicate families
- fitting slope parameters
- introducing a third calibration method
- filtering artifacts
- removing difficult families
- changing bootstrap units
- choosing a model-specific procedure
- rerunning only unfavourable examples

## 18. Figure plan

| | Title | Content | Path |
|---|---|---|---|
| figure1 | Bias-vs-shape concept | A raw margin curve, the same curve shifted by a global intercept, and the resulting change of decision-boundary location with identical shape; shows that a vertical shift cannot remove a local reversal. | `figures/day2/figure1_bias_vs_shape.png` |
| figure2 | Estimated global offsets | One alpha per judge with bootstrap uncertainty, family offsets shown as secondary markers. | `figures/day2/figure2_global_offsets.png` |
| figure3 | Raw versus globally corrected TCE | Paired artifact-level TCE for each judge. | `figures/day2/figure3_paired_tce.png` |
| figure4 | Boundary-aligned held-out curves | Per judge on TEST: raw probability curve, globally adjusted curve, and the formal boundary. | `figures/day2/figure4_boundary_aligned.png` |
| figure5 | Residual localization error | TCE distributions after global correction. | `figures/day2/figure5_residual_tce.png` |
| figure6 | Model x family decomposition | Heatmap of raw TCE, global TCE, family TCE and MMVR. | `figures/day2/figure6_model_family.png` |

## 19. Stopping rule

- **rule** — Inference stops when every judge has produced exactly 2916 scored prompts on CALIBRATION and 2916 on TEST, or has been marked BLOCKED_BY_MODEL_ACCESS. Calibration is fitted only then, and the preregistered analysis is run exactly once.
- **no_interim_analysis** — No intercept, TCE, accuracy, MVR, family result, boundary curve or ranking is computed or displayed while inference is running.
- **no_data_dependent_extension** — The design is not extended, repeated or enlarged on the basis of observed results. No Day-3 experiment follows automatically.
- **success_criterion** — Day 2 succeeds when Day-1 immutability passes, partitions are disjoint and integral, the preregistration was frozen before outcomes, intended runs completed or were transparently blocked, calibration used CALIBRATION only, shape invariance holds, and all results are reported regardless of direction. No favourable-effect threshold is defined.

## 20. Analysis code

- `src/formalcrrc/config.py`
- `src/formalcrrc/predicates.py`
- `src/formalcrrc/dataset.py`
- `src/formalcrrc/prompts.py`
- `src/formalcrrc/scoring.py`
- `src/formalcrrc/provenance.py`
- `src/formalcrrc/day1_audit.py`
- `src/formalcrrc/day2.py`
- `src/formalcrrc/day2_bootstrap.py`
- `src/formalcrrc/day2_config.py`
- `scripts/generate_day2_datasets.py`
- `scripts/run_day2_inference.py`
- `scripts/fit_day2_bias.py`
- `scripts/analyze_day2.py`
- `scripts/figures_day2.py`
- `scripts/verify_day2_integrity.py`

Source tree SHA-256 at freeze:
`7a39cd4230b43b9189d961d3159f868fcea3ff7a7e16a53795189b61ab86120f`

Git at freeze: commit
`410dcc71d77e7652a79c50c85e38f0b4ee9b94c7`, clean =
False

The Day-2 integrity manifest hashes **exactly this file list**, so the freeze
digest and the final digest are directly comparable — the list mismatch Day 1
exhibited cannot recur.

---

## Amendment log

No amendments. Any future amendment is appended here as a numbered section,
preserving everything above unchanged, and is separately checksummed.
