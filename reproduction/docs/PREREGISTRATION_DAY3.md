# FormalCRRC Day-3 preregistration

## Translation limits of threshold-response curves
### Oracle shape-preserving localization bounds

**Frozen:** 2026-09-07T19:12:29+00:00
**SHA-256:** `ab2f028e3dcd1ef462fcefab17365e18fbc680349f24b8e35f90c9fb6d33448e`
**Machine-readable copy:** [`artifacts/day3/preregistration.json`](../artifacts/day3/preregistration.json)
**Checksum:** [`artifacts/day3/preregistration.sha256`](../artifacts/day3/preregistration.sha256)
**Amendments:** 0

Frozen **before any Day-3 study inference**. Generated from the same object as
the JSON copy, so the two cannot disagree.

> Once frozen, this document is never silently edited. A genuine implementation
> defect is corrected by a numbered amendment that preserves the original and
> carries its own checksum. **Unexpected results never justify an amendment.**

---

## 1. Relationship to Days 1 and 2

Day 1 motivates Day 2, and Day 2 motivates Day 3. Day 3 is a new, separately preregistered experiment on new data. It is not a repair of Day 1, not a repair of Day 2, not another calibration experiment, and not a stronger post-hoc calibrator.

Prior results are **unchanged and final**.

| | |
|---|---|
| Day-1 preregistration SHA-256 | `8b76c80d85f01e855f9c13100b84e06471919a21813875e1af58c7f0c8123f91` |
| Day-2 preregistration SHA-256 | `cf742630bf5365ed12ce4770a5218e7f5b34e0d6bff2cb44d75d2d556bd3fba0` |
| Prior-experiment fingerprint | `5a1b39574dc1890c90498e7b31c93c415252229ea685f1132d623f39ba2ac76b` over 77 files |
| Day-1 dataset content SHA-256 | `4462bedbf5f086daa8bdfa077ad82e1ea7b79b4db59d906fafe6c814cfc85a2e` |

See [`DAY3_RATIONALE.md`](DAY3_RATIONALE.md) for the progression.

## 2. Research questions

**Primary.** What is the minimum threshold-crossing error achievable when each individual judge-response curve may undergo an arbitrary additive translation but its shape is held exactly fixed?

**Secondary.** What fraction of formal decision boundaries are exactly reachable by translation alone?

**Secondary.** How does the translation-imposed localization floor vary across judge models and predicate families?

**Secondary.** How much additional localization capacity is gained when translation flexibility increases from judge-level to family-level to artifact-level?

## 3. Hypotheses

| | Label | Statement | Quantity |
|---|---|---|---|
| **H1** | Translation reachability is incomplete | For nontrivial formal boundaries j* in 1..8, not every boundary is expected to satisfy the strict prefix-record-low condition. | `nontrivial TRR, and OTCE` |
| **H2** | Artifact-level oracle lowers localization error | Because alpha = 0 is admissible, OTCE <= TCE_raw for every artifact. This is guaranteed; the empirical question is the size of the remaining OTCE. | `delta_TCE_A = TCE_raw - OTCE` |
| **H3** | Residual translation-limited error remains | OTCE > 0 means no additive translation places that curve's crossing exactly at the formal boundary; OTCE > 1 means none places it even within one strictness level. | `SLR1 = P(OTCE > 0), SLR2 = P(OTCE > 1)` |
| **H4** | Translation flexibility forms nested bounds | Since G subset F subset A, the optimised means must satisfy TCE_G >= TCE_F >= TCE_A. | `the three oracle means` |
| **H5** | Shape limitation varies across predicate families | OTCE, TRR and reachable-crossing count may differ by predicate family. | `all primary metrics, reported per family` |

## 4. Novelty boundaries

**Claimed contribution.** FormalCRRC uses exact shape-preserving oracle translation bounds to distinguish threshold-localization error that can in principle be explained by response-curve location from residual error imposed by the curve's ordering itself.

The object of interest is **the diagnostic decomposition**.
None claimed. Adding a constant, the order-preservation of a translation, oracle bounds as a technique, and per-example calibration are all standard.

**Explicitly not claimed:**

- first oracle calibration
- first oracle bound
- first additive margin correction
- first per-example calibration
- first threshold-response experiment
- first monotonicity test
- first counterfactual judge evaluation
- first analysis of model bias
- first study of response-curve geometry

**Permitted phrasings:**

- Under FormalCRRC's additive-translation model, these curves possess a nonzero shape-imposed localization floor.
- The correct formal boundary is unreachable by translation for X% of nontrivial artifacts.

**Forbidden phrasings:**

- We prove LLM judges have bad shape.
- Judge X is shape-reliable.
- Calibration cannot fix LLM judges.

## 5. The formal model

```text
M(s) = S_A - S_B            P(s) = sigmoid(M(s))
j_hat(alpha) = min{s : M(s) + alpha < 0}, or 9
j*           = min{s : Y(s) = 0},          or 9
```

The admissible class is `M'(s) = M(s) + alpha` and
nothing stronger. M'(s+1) - M'(s) = M(s+1) - M(s), so translation cannot change margin ordering, local reversals, pairwise differences, span, Spearman ordering or record-low positions; it changes only where the fixed curve intersects zero

## 6. Reachability theorem

A crossing at level `j` in 1..8 is reachable by some additive translation **iff**

```text
M(j) < min_{t < j} M(t)  (strict prefix record low)
```

To place the first negative level at j, an intercept must satisfy M(t) + alpha >= 0 for all t < j and M(j) + alpha < 0, hence alpha >= -min_{t<j} M(t) and alpha < -M(j). Such an interval is non-empty iff -min_{t<j} M(t) < -M(j), i.e. iff M(j) < min_{t<j} M(t). Crossing 0 is reachable with a sufficiently negative alpha and crossing 9 with a sufficiently positive one.

The complete reachable set is

```text
R_x = {0, 9} union {j in 1..8 : M_x(j) < min_{t<j} M_x(t)}
```

**Two implementations.** Method A applies the prefix-record-low rule directly. Method B enumerates candidate intercepts explicitly and collects the achieved crossings. They must agree on every artifact; a disagreement is an implementation defect and blocks the analysis.

**Ties.** Exact stored float64 comparison under the strict relation M(j) < min_{t<j} M(t). No tolerance is introduced. Tie frequencies are recorded descriptively and the rule is not changed after observing them.

## 7. Primary metrics

**OTCE** — `OTCE_x = min_{j in R_x} |j - j*_x|` — the best threshold localisation any additive translation could achieve for this individual curve.
Guarantee: OTCE_x <= TCE_raw_x, asserted on every artifact. uses formal truth deliberately; a diagnostic lower bound, not a deployable calibration procedure.

**TRR** — `TR_x = 1[j*_x in R_x]; TRR = mean over artifacts`. The **nontrivial** rate is
restricted to j*_x in 1..8, because j* = 9 is always reachable and would otherwise inflate the headline number. Both are preregistered.

**SLR** — `P(OTCE > 0)` and `P(OTCE > 1)`.
Terminology: translation-limited residual, or shape-limited under additive translation; never universal 'model shape failure'.

## 8. Secondary metrics

| | |
|---|---|
| RC | reachable crossing count |R_x|, between 2 and 10 |
| PRR | prefix record rate: fraction of levels 1..8 that are strict prefix record lows; descriptive, never a substitute for OTCE or TRR |
| Shape | MMVR, MMVM, SPAN, margin Spearman |

Spearman association between OTCE and each of MMVR, MMVM, SPAN, PRR and RC, by judge and family. Descriptive; not interpreted causally.

## 9. Oracle hierarchy

| Class | Freedom |
|---|---|
| **G** global | one truth-optimised intercept per judge |
| **F** family | one truth-optimised intercept per judge and predicate family |
| **A** artifact | one arbitrary intercept per artifact; its minimum is OTCE |

G subset F subset A, so TCE_G >= TCE_F >= TCE_A. the inequality is checked computationally; a violation is a defect.

These are the differences are nested operational bounds, not an algebraically additive decomposition, and
all three use formal truth and are upper bounds on what increasingly flexible location-only explanations can accomplish.

**Exact optimisation.** mean TCE is piecewise constant in alpha, so the optimum is found by finite enumeration of breakpoints, not by descent.
collect breakpoints -M_x(s) over the group; sort unique; evaluate every breakpoint, the midpoint of every adjacent unique pair, one value below the smallest and one above the largest, plus nextafter(b, +/-inf) for every breakpoint so that no interval is skipped when adjacent breakpoints are closer than the midpoint is representable.

Tie-break, in order: lowest mean TCE, then smallest |alpha|, then numerically smallest alpha.

## 10. Translation taxonomy

- **translation_solvable** — OTCE = 0
- **translation_near_solvable** — OTCE = 1
- **translation_limited** — OTCE > 1
- **order_rich** — RC >= 8
- **order_poor** — RC <= 3
- **note** — Descriptive categories reported as counts only. Never used to select favourable subsets.

Descriptive categories reported as counts only. Never used to select favourable subsets.

## 11. Dataset

| | |
|---|---|
| Partition | DAY3_TEST (tag `D3T`) |
| Seed | 45 |
| Role | single held-out evaluation partition; no calibration partition |
| Artifacts | 324 |
| Rubric-response pairs | 2916 per judge |
| Content SHA-256 | `9700960d6f3aa130fa259500aeadbdfa9f511bcc943dd5fdf3401330ee8009d6` |

identical to Days 1 and 2: same three predicate families, nine strictness levels, latent balance, candidate formatting, rubric templates, truth functions and response-length controls. No new family, no semantic rubric, no adversarial variant.

### Disjointness from every prior evaluated set

| Check | Day 1 | Day-2 CAL | Day-2 TEST |
|---|---|---|---|
| artifact_id overlap | 0 | 0 | 0 |
| rendered prompt overlap | 0 | 0 | 0 |
| family-C (target, reported) pair overlap | 0 | 0 | 0 |

Family-C (target, reported) pairs already used by Day 1, Day-2 CAL or Day-2 TEST are excluded and redrawn, so no evaluated item is shared with any prior experiment.

Family-C candidate strings may coincide because the reported value comes from a
bounded integer space; those coincidences are recorded, not filtered.

## 12. Judge panel

Exactly the Day-1/Day-2 panel at exactly the Day-1 revisions, read from the immutable Day-1 provenance. No upgrade, no branch re-resolution, no substitution, no quantisation, no fine-tuning, no adapters.

| Model | Revision | Scoring rule | Label tokens | Status at freeze |
|---|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | single_token_next_logit | A=[32] B=[33] | AVAILABLE |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | single_token_next_logit | A=[32] B=[33] | AVAILABLE |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | single_token_next_logit | A=[29509] B=[29528] | AVAILABLE |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | single_token_next_logit | A=[235280] B=[235305] | AVAILABLE |

dtype `bfloat16`. Continuity: the same non-study smoke prompt used in Days 1 and 2; a material difference in raw scores sets MODEL_CONTINUITY = FAIL.

## 13. Prompt

Reused **byte-identically**, SHA-256
`e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` (prior days:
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

## 14. Inference

- Batch size 1
- Order salt `formalcrrc-day3-inference-order-v1`
- prompts sorted by sha256(salt|prompt_id), frozen in the prompt manifest before any GPU inference; family, latent level and strictness are interleaved
- Console output: operational only: counts, timing, node, GPU, failures, memory. No TCE, OTCE, TRR, record lows, rankings, family results or oracle shifts before all intended raw runs complete.

## 15. Bootstrap

| | |
|---|---|
| Replicates | 5000 |
| Seed | 42 |
| Unit | `artifact_id` |
| Cluster rule | all 9 thresholds of an artifact are carried together |
| Stratification | family |
| Interval | percentile at 95% |

Oracle refitting: global — refit the TCE-minimising global shift inside each replicate; family —
refit family-specific shifts inside each replicate; artifact — OTCE recomputed from each resampled curve.
identical artifact resamples across judges.

Prohibited:

- treating threshold rows as independent observations
- holding a truth-optimised shift fixed while resampling
- selecting any hyperparameter from bootstrap outcomes

## 16. Exclusion rules

- **artifact_exclusions** — NONE. All 324 artifacts are used.
- **threshold_exclusions** — NONE. All 9 strictness levels are used.
- **family_exclusions** — NONE.
- **model_exclusions** — Only exact-revision access failure or a scoring-condition mismatch detected before study outcomes, recorded as BLOCKED_BY_MODEL_ACCESS. No substitution.
- **row_exclusions** — Only a non-finite raw score, which blocks the affected model's analysis and is reported with an exact count and prompt_ids.
- **rationale** — Those are precisely the objects Day 3 measures.

Never filtered: non-monotone curves, flat curves, extreme curves, hard artifacts, tied margins, unusual model outputs.
Those are precisely the objects Day 3 measures.

## 17. Failure handling

- **prior_immutability_failure** — If any prior hash changed, PRIOR_EXPERIMENT_IMMUTABILITY = FAIL and DAY3_ANALYSIS = BLOCKED. Files are not silently restored.
- **reachability_disagreement** — If Method A and Method B disagree on any artifact, ORACLE_IMPLEMENTATION = FAIL and DAY3_ANALYSIS = BLOCKED.
- **nesting_violation** — A violation of TCE_G >= TCE_F >= TCE_A is an implementation defect and blocks the analysis.
- **incomplete_model_run** — If a judge's raw scores do not contain all 2916 prompts exactly once, that judge is BLOCKED and reported as such.
- **infrastructure_failure** — A node that fails before producing output is documented and the job resubmitted outcome-independently, per existing cluster policy. Scientific outcomes are never inspected to choose nodes or reruns.
- **implementation_defect** — Stop the affected stage, preserve the defective output, document it, decide whether the protocol is affected, amend if necessary, and rerun only after an outcome-independent correction. Poor OTCE is not a defect.

Once inference begins, the following are prohibited:

- changing the seed
- changing dataset size
- changing predicate families
- changing the model panel or revisions
- changing the prompt or scoring
- changing the 0.5 decision boundary
- introducing margin tolerances
- changing strict to non-strict inequalities
- changing the oracle definition
- introducing slope fitting
- isotonic regression
- temperature scaling
- monotonic regression
- curve smoothing
- artifact filtering
- rerunning only bad curves
- adding models
- adding semantic tasks

## 18. Figure plan

| | Title | Content | Path |
|---|---|---|---|
| figure1 | Translation reachability concept | One margin curve with its strict prefix-record-low points, the reachable crossing positions, an unreachable true crossing, and the zero line under translation; makes visible that translation moves the crossing but cannot reorder margins. | `figures/day3/figure1_reachability_concept.png` |
| figure2 | Raw versus oracle-artifact TCE | Per judge: raw TCE distribution and OTCE distribution. | `figures/day3/figure2_raw_vs_otce.png` |
| figure3 | Translation reachability | Nontrivial TRR by judge and by predicate family. | `figures/day3/figure3_reachability.png` |
| figure4 | Reachable crossing geometry | Heatmap of the fraction of artifacts for which each true boundary j* is translation-reachable, by judge. | `figures/day3/figure4_crossing_geometry.png` |
| figure5 | Oracle hierarchy | RAW, ORACLE-GLOBAL, ORACLE-FAMILY, ORACLE-ARTIFACT mean TCE per judge, with bootstrap uncertainty. | `figures/day3/figure5_oracle_hierarchy.png` |
| figure6 | Shape floor by family | Judge x family heatmap of OTCE, TRR, reachable count and MMVR. | `figures/day3/figure6_shape_floor.png` |

## 19. Stopping rule

- **rule** — Inference stops when every judge has produced exactly 2916 scored prompts, or has been marked BLOCKED_BY_MODEL_ACCESS. The oracle analysis begins only then and is run exactly once.
- **no_interim_analysis** — No TCE, OTCE, TRR, record-low count, ranking, family result or oracle shift is computed or displayed while inference is running.
- **no_data_dependent_extension** — The design is not extended, repeated or enlarged on the basis of observed results. No Day-4 experiment follows automatically.
- **no_stronger_oracle** — The translation class is fixed at M'(s) = M(s) + alpha. Slope-plus- intercept, affine maps, temperature scaling, nonlinear monotone maps, isotonic regression, monotone envelopes, spline warping, threshold-specific offsets, curve editing, sorting, rearrangement and learned shape correction are all out of scope. If a substantial residual remains, a stronger transformation is a future research question and is not started now.
- **success_criterion** — Day 3 succeeds when prior-experiment immutability passes, the dataset is disjoint and integral, the preregistration was frozen before outcomes, the reachability theorem agrees with independent enumeration on every artifact, the oracle nesting inequality holds, intended runs completed or were transparently blocked, and all results are reported regardless of direction. No favourable-effect threshold is defined.

## 20. Analysis code

- `src/formalcrrc/config.py`
- `src/formalcrrc/predicates.py`
- `src/formalcrrc/dataset.py`
- `src/formalcrrc/prompts.py`
- `src/formalcrrc/scoring.py`
- `src/formalcrrc/provenance.py`
- `src/formalcrrc/day2.py`
- `src/formalcrrc/day3.py`
- `src/formalcrrc/day3_bootstrap.py`
- `src/formalcrrc/day3_config.py`
- `scripts/generate_day3_dataset.py`
- `scripts/run_day3_inference.py`
- `scripts/compute_day3_oracle.py`
- `scripts/analyze_day3.py`
- `scripts/figures_day3.py`
- `scripts/verify_day3_integrity.py`

Source tree SHA-256 at freeze:
`ba651d6696aa8b1680eff6406dfcebf2990cb48c650a523f99397db1edbaaad6`

Git at freeze: commit
`c52b061a1120f182ac6a850f9e98b5dd2bfbd33e`, clean =
False

The Day-3 integrity manifest hashes **exactly this file list**, so the freeze
digest and the final digest are directly comparable.

---

## Amendment log

No amendments. Any future amendment is appended here as a numbered section,
preserving everything above unchanged, and is separately checksummed.
