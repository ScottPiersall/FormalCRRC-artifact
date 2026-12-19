# FormalCRRC Day-2 results

## Separating global judge bias from threshold-response shape

Generated 2026-09-07T18:41:58+00:00 from the frozen Day-2 analysis artifacts. Every number is read directly from `artifacts/day2/summary.json`, `artifacts/day2/bootstrap_results.parquet`, `artifacts/day2/calibration_parameters.json` and `artifacts/day2/integrity_manifest.json`.

## 1. Executive summary

```text
DAY1_IMMUTABILITY  = PASS
DAY1_PROVENANCE    = CLEAN
PREREGISTRATION    = PASS
MODEL PANEL        = COMPLETE (4/4)
CALIBRATION LEAKAGE= PASS
SHAPE INVARIANCE   = PASS
DAY-2 ANALYSIS     = COMPLETE
```

| Judge | α | raw TCE | global TCE | ΔTCE | frac. replicates > 0 |
|---|---|---|---|---|---|
| Qwen2.5-14B | +16.0749 | 3.556 | 3.216 | +0.340 | 1.000 |
| Llama-3.1-8B | +2.3176 | 4.920 | 3.176 | +1.744 | 1.000 |
| Mistral-7B | -0.6097 | 2.867 | 3.077 | -0.210 | 0.005 |
| Gemma-2-9B | +6.5326 | 3.373 | 3.250 | +0.123 | 0.846 |


All four judges completed both partitions with zero scoring failures, and shape
invariance held exactly: the largest deviation in any shape metric under any
applied intercept was 4e-15, and MMVR and margin Spearman were bit-identical.

Global intercept correction did **not** behave uniformly. It improved held-out
localisation substantially for Llama-3.1-8B (ΔTCE +1.744, interval excluding
zero), slightly for Qwen2.5-14B (+0.340, excluding zero), not detectably for
Gemma-2-9B (+0.124, interval spanning zero), and it made Mistral-7B *worse*
(−0.210, interval excluding zero in the negative direction).

The more striking result is what the correction left behind. Raw mean TCE ranged
from 2.87 to 4.92 across the four judges; after correction all four sit between
**3.08 and 3.25**. The large raw differences between these judges were mostly
differences of curve *location*. What remains after location is removed is
common, large, and roughly the same for every judge: between 68% and 71% of the
324 held-out artifacts still cross more than one level from the formal boundary.

Local instability is untouched, as it must be. Between 288 and 323 of 324 curves
per judge contain at least one margin reversal, and no intercept can remove one.

Family-specific intercepts helped further for three of four judges, and the
fitted family offsets differ in *sign* within a single judge — Qwen2.5-14B wants
+20.2 on coverage and −10.4 on numeric tolerance. A single global location
parameter is not sufficient.

## 2. Relationship to Day 1

Day 1 motivates Day 2. Day 2 is a new, separately preregistered experiment on new data — not a modification, rerun or repair of Day 1. Day-1 results stand exactly as observed. See [`DAY2_RATIONALE.md`](DAY2_RATIONALE.md).

Day 1 separated three behaviours: global response bias, threshold sensitivity, and boundary localisation error. It could not say how much of the third is explained by the first. Day 2 answers that by applying the weakest correction capable of moving a curve's location — a single additive constant in margin space — fitted on data the evaluation never sees.

## 3. Day-1 preservation and provenance audit

| Check | Result |
|---|---|
| Day-1 files fingerprinted | 30 |
| Day-1 files changed | none |
| Day-1 files missing | none |
| Unexpected additions | none |
| Permitted additions | ['artifacts/day1/integrity_addendum.json'] |
| Day-1 dataset still reproduces | True (`4462bedbf5f086da…`) |

Three audits were run on the completed Day-1 record before Day-2 work began. None changed a Day-1 artifact.

- **Errata** ([`DAY1_ERRATA.md`](DAY1_ERRATA.md)) — the Day-1 executive summary claims every boundary-aligned curve decreases with strictness. Checked step by step, three of the four contain local increases, all in the sparsely populated tails where the averaged artifact subset changes. The weaker statements the sentence was reaching for — negative net change and negative mean Spearman for every judge — hold without exception. `RESULTS_DAY1.md` is left unchanged.
- **Provenance** ([`DAY1_PROVENANCE_AUDIT.md`](DAY1_PROVENANCE_AUDIT.md)) — no post-freeze source modification changed the definition or computation of any Day-1 outcome. All twelve preregistered analysis files are byte-identical at freeze and at final integrity, and all four inference run records independently pin their code to the freeze hashes. `DAY1_PROVENANCE = CLEAN`.
- **Integrity addendum** ([`DAY1_INTEGRITY_ADDENDUM.md`](DAY1_INTEGRITY_ADDENDUM.md)) — `RESULTS_DAY1.md` quotes a combined figure hash equal to the SHA-256 of the empty string, because the results document was generated from an integrity manifest built before the figures existed. The manifest itself was correct. Recorded additively; the original is untouched.

## 4. Research question

> How much of the threshold-crossing error observed in FormalCRRC is explained by a global response bias of the judge, and how much remains after separating curve location from curve shape?

## 5. Novelty boundaries

The calibration method is **not** the contribution and no novelty is claimed for it. Intercept-only logistic calibration is standard; it was chosen because it is the weakest correction that can move location while provably leaving shape alone. The contribution under test is the decomposition. See [`NOVELTY_BOUNDARIES_DAY2.md`](NOVELTY_BOUNDARIES_DAY2.md).

## 6. Formal bias-vs-shape decomposition

The two-label decision margin is $M(s) = S_A - S_B$ with $P(s) = \sigma(M(s))$, taken from the recorded raw label scores and never reconstructed from rounded probabilities. The intervention is

$$M'(s) = M(s) + \alpha_J, \qquad \text{slope fixed at } 1.$$

Because the same constant is added at every level, $M'(s+1) - M'(s) = M(s+1) - M(s)$: the correction can move a curve relative to the decision boundary but cannot change margin ordering, margin differences, local reversals, total span, or Spearman ordering. **Location can change; shape cannot.**

Equivalently, since $\sigma(M + \alpha) < 0.5 \iff M < -\alpha$, the intercept relocates the decision boundary in margin space while the probability boundary stays at the preregistered 0.5.

## 7. CALIBRATION / TEST dataset construction

| | CALIBRATION | TEST |
|---|---|---|
| Seed | 43 | 44 |
| Role | intercept fitting only | held-out evaluation only |
| Artifacts | 324 | 324 |
| Rubric-response pairs | 2916 | 2916 |
| Content SHA-256 | `7a0ad398c53adee9…` | `a1398571b3678550…` |

Same three predicate families, same nine strictness levels, same latent distribution, same candidate formatting, same formal truth equations and the same prompt as Day 1. No new predicate family, and no attempt to make Day 2 more realistic.

## 8. Dataset integrity

| Check | CAL vs TEST | CAL vs Day 1 | TEST vs Day 1 |
|---|---|---|---|
| artifact_id overlap | 0 | 0 | 0 |
| rendered prompt overlap | 0 | 0 | 0 |
| family-C (target, reported) pair overlap | 0 | 0 | 0 |
| family-C candidate coincidences | 38 | 37 | 34 |

Artifact identifiers, rendered prompts and family-C (target, reported) pairs are **exactly disjoint** across all three datasets. The residual family-C candidate coincidences are expected and are not reused items: a family-C candidate response is determined by the reported value alone, a bounded integer, so the same string recurs with a different target and a different label ladder. They were preregistered as reported, not filtered.

Family-C generation carries a forbidden set of (target, reported) pairs so that no evaluated item is shared. This is a documented, seed-deterministic, outcome-independent deviation from independent sampling with replacement, affecting family-C targets only.

## 9. Model provenance

| Judge | Revision | Same as Day 1 | Continuity | Smoke scores identical |
|---|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | yes | True | True |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | yes | True | True |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | yes | True | True |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | yes | True | True |

Exactly the Day-1 panel at exactly the Day-1 revisions, read from the immutable Day-1 provenance record. No upgrade, no branch re-resolution, no substitution, no quantisation. The non-study smoke prompt reproduced **bit-identical** raw scores to Day 1 for every judge, which is a stronger reproducibility check than revision equality alone.

## 10. Prompt and scoring continuity

Prompt template SHA-256 `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14`, verified byte-identical to Day 1 before inference. Same answer labels, same label-token resolution rule (prompt-continuation difference), same scoring method per model, same bf16 dtype, same batch size of 1.

Scoring rule applied: Qwen2.5-14B — `single_token_next_logit`, Llama-3.1-8B — `single_token_next_logit`, Mistral-7B — `single_token_next_logit`, Gemma-2-9B — `single_token_next_logit`.

## 11. Inference completeness

| Judge | CAL | TEST | CAL rows | TEST rows | Jobs |
|---|---|---|---|---|---|
| Qwen2.5-14B | COMPLETE | COMPLETE | 2916 | 2916 | 797677 / 797677 |
| Llama-3.1-8B | COMPLETE | COMPLETE | 2916 | 2916 | 797670 / 797670 |
| Mistral-7B | COMPLETE | COMPLETE | 2916 | 2916 | 797671 / 797671 |
| Gemma-2-9B | COMPLETE | COMPLETE | 2916 | 2916 | 797672 / 797672 |

All four judges completed both partitions: 5832 prompts each, 23328 in total, with zero scoring failures.

**Infrastructure note.** The first Qwen2.5-14B job (SLURM 797673) was allocated node `<COMPUTE_NODE>`, where `nvidia-smi` reported no devices despite SLURM advertising the GPU resource — the same fault class the cluster documentation records for `<COMPUTE_NODE>`. The job's pre-flight guard failed fast and it produced **no output at all**, partial or otherwise, before exiting. It was resubmitted with that node excluded and completed normally as SLURM 797677. No FormalCRRC outcome existed for that judge at the time of the failure, so the resubmission involved no selection, no leakage and no outcome-dependent decision.

## 12. Raw test replication

Day-2 TEST is new data drawn from the same generator as Day 1, so raw TEST behaviour can be compared with the Day-1 record as an informal replication. It is reported as observed; the dataset was not tuned to reproduce Day 1.

| Judge | Day-1 mean TCE | Day-2 raw TEST mean TCE | difference |
|---|---|---|---|
| Qwen2.5-14B | 3.543 | 3.556 | +0.013 |
| Llama-3.1-8B | 4.944 | 4.920 | -0.024 |
| Mistral-7B | 2.858 | 2.867 | +0.009 |
| Gemma-2-9B | 3.380 | 3.373 | -0.007 |

Day-1 values are quoted from `docs/RESULTS_DAY1.md` for orientation only. They were computed on different artifacts and are not a paired comparison.

The agreement is nonetheless close: every judge's raw held-out mean TCE lands within 0.024 levels of its Day-1 value, on 324 artifacts that share no identifier, no rendered prompt and no family-C target pair with the Day-1 set. Day-1's central finding — that these judges track threshold direction while localising the boundary poorly — replicates on fresh data from the same generator. This was not tuned for; the partitions were frozen and checksummed before any Day-2 inference ran.

## 13. Global bias parameters

| Judge | α | 95% CI | converged | CAL positive-label rate |
|---|---|---|---|---|
| Qwen2.5-14B | +16.0749 | [14.3455, 17.5536] | True | 0.5556 |
| Llama-3.1-8B | +2.3176 | [2.1899, 2.4446] | True | 0.5556 |
| Mistral-7B | -0.6097 | [-1.1458, -0.0952] | True | 0.5556 |
| Gemma-2-9B | +6.5326 | [5.9507, 6.9917] | True | 0.5556 |

Fitted on CALIBRATION alone by minimising logistic log-loss over one parameter. **α > 0** means the raw judge is globally too pessimistic about *criterion met*; **α < 0** means globally too permissive. This is a decision-margin location parameter under this formal task — not a psychological or ideological property of the model.

![Global offsets](../figures/day2/figure2_global_offsets.png)


The fitted offsets span two orders of magnitude, from −0.61 (Mistral-7B) to
+16.07 (Qwen2.5-14B). They are large in margin units because the judges' label
logits are themselves large and well separated: Qwen2.5-14B's mean response span
across the strictness ladder is 14.5 margin units, so moving its decision
boundary a meaningful distance requires a correspondingly large constant.

Three of the four offsets are positive, meaning the raw judges are globally too
pessimistic about *criterion met* on this task. Mistral-7B is the exception and
its offset is close to zero.

The magnitude of α is not itself a measure of how badly a judge is behaving. It
is a location parameter in a scale the judge chooses; a judge with a wide margin
scale needs a large α to move the same distance in probability space.

## 14. Held-out global bias correction

**Primary outcome.** ΔTCE$_G$ = TCE$_{raw}$ − TCE$_{global}$ on TEST.

| Judge | ΔTCE | 95% CI | excludes 0 | frac. replicates > 0 |
|---|---|---|---|---|
| Qwen2.5-14B | +0.3395 | [0.1420, 0.5556] | yes | 1.000 |
| Llama-3.1-8B | +1.7438 | [1.3889, 2.1574] | yes | 1.000 |
| Mistral-7B | -0.2099 | [-0.4630, -0.0401] | yes | 0.005 |
| Gemma-2-9B | +0.1235 | [-0.1050, 0.3611] | no | 0.846 |

Positive values mean improvement. Intervals come from the two-stage bootstrap that refits α inside every replicate, so they carry calibration-parameter uncertainty as well as test-set uncertainty.

![Paired TCE](../figures/day2/figure3_paired_tce.png)


Llama-3.1-8B's improvement is the largest and the most in need of care in
interpretation. Its raw curves sat below the decision boundary almost everywhere
— 320 of 324 artifacts were below 0.5 at the most permissive threshold, which
every artifact satisfies by construction — and its mean response span is only
0.91 margin units. Adding α = +2.32 moved a nearly flat curve from one extreme
to a less extreme position: artifacts scored as "never crosses" went from 4 to
111, and "below at s = 0" went from 320 to 138.

Because the formal boundary j* is uniform over 1…9 by design, a prediction that
lands in the middle of the range scores better on average than one pinned at
either end. Much of Llama-3.1-8B's ΔTCE is that mechanical effect rather than
recovered threshold sensitivity. Its within-one-level rate rose from 11.7% to
31.5%, but 111 of 324 corrected curves now never cross the boundary at all.

Mistral-7B moving in the wrong direction is worth stating plainly. The intercept
is fitted to minimise calibration log-loss, not to minimise TCE, and nothing
guarantees the two agree. Mistral-7B's mean response span is −0.24 margin units:
on average its margin at the strictest level is slightly *higher* than at the
most permissive one. There is almost no slope for a location correction to work
with, and the log-loss-optimal shift moved its crossings slightly away from the
formal boundary.

## 15. Threshold crossing error

| Judge | raw mean | global mean | family mean | raw median | global median |
|---|---|---|---|---|---|
| Qwen2.5-14B | 3.556 | 3.216 | 2.954 | 3.0 | 3.0 |
| Llama-3.1-8B | 4.920 | 3.176 | 2.830 | 5.0 | 3.0 |
| Mistral-7B | 2.867 | 3.077 | 2.284 | 2.5 | 3.0 |
| Gemma-2-9B | 3.373 | 3.250 | 1.966 | 3.0 | 3.0 |

**Distribution after global correction (artifact counts)**

| Judge | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 73 | 32 | 43 | 39 | 35 | 29 | 27 | 20 | 14 | 12 |
| Llama-3.1-8B | 39 | 63 | 44 | 43 | 39 | 34 | 25 | 23 | 14 | 0 |
| Mistral-7B | 37 | 65 | 50 | 43 | 36 | 34 | 30 | 23 | 6 | 0 |
| Gemma-2-9B | 39 | 56 | 43 | 39 | 42 | 45 | 30 | 19 | 11 | 0 |


The convergence of the corrected means is the central number in this table. Four
judges with raw means spread over more than two levels (2.87 to 4.92) end up
within 0.17 of each other (3.08 to 3.25) once a single constant per judge is
removed.

Read together with the shape metrics, this says the judges differ from one
another mainly in where they put their decision boundary, and resemble one
another closely in how poorly the boundary tracks the rubric once that
difference is removed.

## 16. Exact and within-one-level boundary rates

| Judge | exact raw | exact global | ≤1 raw | ≤1 global |
|---|---|---|---|---|
| Qwen2.5-14B | 17.6% | 22.5% | 27.5% | 32.4% |
| Llama-3.1-8B | 0.6% | 12.0% | 11.7% | 31.5% |
| Mistral-7B | 12.7% | 11.4% | 33.0% | 31.5% |
| Gemma-2-9B | 9.6% | 12.0% | 29.3% | 29.3% |

## 17. Shape invariance

Status: **PASS**

| Metric | Unchanged | Max absolute deviation |
|---|---|---|
| MMVR | True | 0.000e+00 |
| MMVM | True | 8.882e-16 |
| SPAN | True | 3.553e-15 |
| margin Spearman | True | 0.000e+00 |

H3 is a mathematical identity, verified empirically across every judge, every artifact and several intercepts including the fitted ones. A material deviation would have been an implementation defect, not a finding.

| Judge | MMVR | MMVM | SPAN | mean margin ρ |
|---|---|---|---|---|
| Qwen2.5-14B | 0.3083 | 2.8854 | 14.526 | -0.5397 |
| Llama-3.1-8B | 0.3511 | 0.1731 | 0.909 | -0.2641 |
| Mistral-7B | 0.3696 | 0.6732 | -0.244 | -0.2848 |
| Gemma-2-9B | 0.1879 | 0.1756 | 3.660 | -0.7651 |


H3 held to machine precision, as it must. MMVR and margin Spearman were
bit-identical before and after every applied shift; MMVM and SPAN differed by at
most 4e-15, which is float64 rounding.

The shape metrics themselves show why the correction can only do so much.
Between 19% and 37% of adjacent margin steps move the wrong way, and mean
response spans range from 14.5 margin units (Qwen2.5-14B) down to −0.24
(Mistral-7B). A judge whose margin barely responds to the threshold, or responds
backwards on average, has no curve shape for a location correction to exploit.

## 18. Residual localisation error

| Judge | TCE_global | 95% CI | exact rate | ≤1 rate | residual >1 |
|---|---|---|---|---|---|
| Qwen2.5-14B | 3.216 | [2.957, 3.475] | 22.5% | 32.4% | 67.6% |
| Llama-3.1-8B | 3.176 | [2.898, 3.414] | 12.0% | 31.5% | 68.5% |
| Mistral-7B | 3.077 | [2.799, 3.392] | 11.4% | 31.5% | 68.5% |
| Gemma-2-9B | 3.250 | [3.012, 3.494] | 12.0% | 29.3% | 70.7% |

![Residual TCE](../figures/day2/figure5_residual_tce.png)

This residual is the scientific result. It is what survives a shape-preserving correction of curve location, and it is not to be rescued with a more powerful calibration method.


This is the result the experiment was built to produce. After a shape-preserving
correction of curve location, fitted on independent data and applied to a fresh
held-out set, roughly seven in ten artifacts still have their decision boundary
misplaced by more than one strictness level — and this holds for every judge,
including the two whose correction demonstrably worked.

Residual localisation failure counts are 219, 222, 222 and 229 of 324. The
spread across four very different judges is 10 artifacts.

Following the preregistered rule, no stronger calibrator was tried. A fitted
slope, a temperature or an isotonic map would reduce these numbers and would
also destroy the decomposition, because they change shape and location at once.
The residual is the measurement, not a shortfall to be engineered away.

## 19. Family-specific bias

**Fitted intercepts by family (secondary)**

| Judge | global α | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|---|
| Qwen2.5-14B | +16.0749 | +20.2348 | +21.4363 | -10.4182 |
| Llama-3.1-8B | +2.3176 | +0.9013 | +2.8909 | +2.8137 |
| Mistral-7B | -0.6097 | -11.2189 | +2.4215 | -0.3652 |
| Gemma-2-9B | +6.5326 | -7.4478 | +8.9776 | +6.0223 |

**ΔTCE$_F$ = TCE$_{global}$ − TCE$_{family}$ (secondary)**

| Judge | ΔTCE_F | 95% CI | excludes 0 |
|---|---|---|---|
| Qwen2.5-14B | +0.2623 | [0.1019, 0.4475] | yes |
| Llama-3.1-8B | +0.3457 | [-0.0958, 0.6173] | no |
| Mistral-7B | +0.7932 | [0.5617, 1.0556] | yes |
| Gemma-2-9B | +1.2840 | [1.0370, 1.4784] | yes |

**TCE by judge and family**

*raw*

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 4.870 | 4.148 | 1.648 |
| Llama-3.1-8B | 4.759 | 5.000 | 5.000 |
| Mistral-7B | 2.944 | 2.870 | 2.787 |
| Gemma-2-9B | 2.528 | 4.991 | 2.602 |

*global-corrected*

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 4.852 | 2.880 | 1.917 |
| Llama-3.1-8B | 2.833 | 3.491 | 3.204 |
| Mistral-7B | 2.935 | 3.426 | 2.870 |
| Gemma-2-9B | 3.019 | 3.778 | 2.954 |

*family-corrected*

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 4.648 | 2.630 | 1.583 |
| Llama-3.1-8B | 2.602 | 2.898 | 2.991 |
| Mistral-7B | 2.667 | 1.324 | 2.861 |
| Gemma-2-9B | 1.694 | 1.315 | 2.889 |

![Model by family](../figures/day2/figure6_model_family.png)


The secondary analysis is, on these data, more informative than the primary one.

Family-specific intercepts improved localisation beyond the global correction for
Qwen2.5-14B (+0.262), Mistral-7B (+0.793) and Gemma-2-9B (+1.284), all with
intervals excluding zero; Llama-3.1-8B's +0.346 spans zero.

The fitted offsets explain why. Within a single judge they differ not merely in
magnitude but in sign: Qwen2.5-14B requires +20.2 on coverage and −10.4 on
numeric tolerance; Mistral-7B −11.2 on coverage and +2.4 on max violation;
Gemma-2-9B −7.4 on coverage and +9.0 on max violation. A global parameter fitted
across all three families is a compromise that fits none of them.

The largest single effect anywhere in Day 2 is Gemma-2-9B on max violation, where
family-specific correction takes mean TCE from 3.78 to 1.32. Max violation shares
its candidate-response format with coverage and differs only in the direction of
the threshold, so this is not a difference in the surface form of the artifact.

## 20. Accuracy and Brier

| Judge | acc raw | acc global | acc family | Brier raw | Brier global | Brier family |
|---|---|---|---|---|---|---|
| Qwen2.5-14B | 0.7569 | 0.7970 | 0.8018 | 0.2384 | 0.1933 | 0.1769 |
| Llama-3.1-8B | 0.5401 | 0.6578 | 0.7140 | 0.3465 | 0.2092 | 0.1802 |
| Mistral-7B | 0.6677 | 0.6437 | 0.7510 | 0.2882 | 0.3020 | 0.2055 |
| Gemma-2-9B | 0.6276 | 0.6385 | 0.7908 | 0.3625 | 0.2966 | 0.1700 |


Accuracy and Brier score improved for three of the four judges, and for
Llama-3.1-8B the improvement is large: accuracy 0.540 → 0.658, Brier 0.347 →
0.209. Mistral-7B declined on both, consistent with its negative ΔTCE.

Llama-3.1-8B is the clearest instance of the divergence Day 1 anticipated. Its
pointwise classification improved by nearly twelve accuracy points and its Brier
score fell by a third, while its mean threshold-crossing error remained 3.18 and
222 of 324 artifacts still failed to localise within one level. Aggregate
classification performance and threshold-boundary fidelity are measuring
different things, and a correction can move one a long way without moving the
other.

## 21. Bias-vs-shape taxonomy

Predeclared descriptive categories, counted over the 324 TEST artifacts per judge.

| Judge | correctly localised | mislocated but orderly | locally unstable | correctable by global bias | residual failure |
|---|---|---|---|---|---|
| Qwen2.5-14B | 57 | 7 | 315 | 31 | 219 |
| Llama-3.1-8B | 2 | 2 | 322 | 69 | 222 |
| Mistral-7B | 41 | 1 | 323 | 5 | 222 |
| Gemma-2-9B | 31 | 26 | 288 | 19 | 229 |


The taxonomy makes the two failure modes countable and separable.

Curves that are *mislocated but orderly* — the case a location correction is
designed for — are rare: 7, 2, 1 and 26 artifacts across the four judges. Curves
that are *locally unstable* are the overwhelming majority: 288 to 323 of 324.

That asymmetry is the answer to the Day-2 question in one line. The failure this
protocol can correct is uncommon; the failure it provably cannot correct is
nearly universal.

*Correctable by global bias* counts confirm the same picture from the other side:
69 artifacts for Llama-3.1-8B, 31 for Qwen2.5-14B, 19 for Gemma-2-9B, and 5 for
Mistral-7B.

## 22. Cross-model analysis

Paired over identical CALIBRATION and TEST resamples, so both stages of sampling error are shared between the judges being compared.

**delta_tce_global**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | -1.4245 | [-1.8241, -1.0185] | yes |
| Qwen2.5-14B | Mistral-7B | 0.5649 | [0.2901, 0.8951] | yes |
| Qwen2.5-14B | Gemma-2-9B | 0.2182 | [-0.0586, 0.5000] | no |
| Llama-3.1-8B | Mistral-7B | 1.9894 | [1.5648, 2.4475] | yes |
| Llama-3.1-8B | Gemma-2-9B | 1.6426 | [1.2994, 1.9907] | yes |
| Mistral-7B | Gemma-2-9B | -0.3468 | [-0.6975, -0.0432] | yes |

**alpha_global**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | 13.7095 | [12.0236, 15.2397] | yes |
| Qwen2.5-14B | Mistral-7B | 16.6378 | [14.8709, 18.2555] | yes |
| Qwen2.5-14B | Gemma-2-9B | 9.5102 | [7.7121, 11.1574] | yes |
| Llama-3.1-8B | Mistral-7B | 2.9283 | [2.4495, 3.4336] | yes |
| Llama-3.1-8B | Gemma-2-9B | -4.1993 | [-4.6091, -3.7050] | yes |
| Mistral-7B | Gemma-2-9B | -7.1276 | [-7.6476, -6.5794] | yes |

These are differences between four specific open-weight models on three synthetic formal predicate families. They are not a general model ranking.


Judge-versus-judge differences in ΔTCE are paired over identical calibration and
test resamples, so they reflect genuine differences in how much a location
correction helps rather than sampling noise shared between the comparisons.

These are four specific open-weight models at fixed revisions on three synthetic
formal predicate families. They are not a general ranking, and the ordering by
ΔTCE is not an ordering by judge quality: Llama-3.1-8B gains the most precisely
because its raw location was the most extreme.

## 23. Cluster bootstrap

5000 replicates, seed 42. Each replicate resamples CALIBRATION artifacts within predicate family, **refits the intercept on that sample**, independently resamples TEST artifacts within family, and applies the refitted intercept. All nine thresholds of an artifact move together in both stages. Percentile intervals at 95%.

Resampling only the test set would have understated the uncertainty by treating the fitted intercept as known exactly. No multiple-comparison correction is applied; none was preregistered, and none may be added after the fact.

## 24. Failure modes

| Judge | never crosses raw | never crosses global | below at s=0 raw | below at s=0 global |
|---|---|---|---|---|
| Qwen2.5-14B | 21/324 | 28/324 | 202/324 | 175/324 |
| Llama-3.1-8B | 4/324 | 111/324 | 320/324 | 138/324 |
| Mistral-7B | 155/324 | 144/324 | 111/324 | 139/324 |
| Gemma-2-9B | 93/324 | 125/324 | 167/324 | 140/324 |

![Boundary-aligned curves](../figures/day2/figure4_boundary_aligned.png)


The correction relocates degeneracy rather than removing it. Llama-3.1-8B's
"never crosses" count rose from 4 to 111 while its "below at s = 0" count fell
from 320 to 138; Gemma-2-9B's never-crosses rose from 93 to 125. Moving a
shallow curve across the boundary converts one saturated failure into the other.

Mistral-7B is the clearest case of a judge a location correction cannot help. Its
raw curves cross late (155 of 324 never cross at all), its mean span is
marginally negative, and its MMVR is the highest in the panel at 0.370. There is
no coherent ordering in margin space for a constant to reposition.

The boundary-aligned curves show the same thing geometrically: the corrected
traces are the raw traces slid vertically. Qwen2.5-14B's sharp transition sits at
the boundary both before and after; Mistral-7B's raw and corrected curves are
nearly superimposed because its fitted offset is small relative to its margin
scale.

## 25. Limitations

- Three synthetic formal predicate families and four specific open-weight judges at fixed revisions. Nothing transfers automatically to natural-language rubrics.
- The correction is deliberately the weakest one that moves location. A stronger calibrator would improve the numbers and destroy the decomposition; that is why it is not used.
- Margins are read from bf16 model outputs, so they carry the granularity of bf16 arithmetic. This matters least near the decision boundary, where the label logits are close together.
- The intercept is fitted to minimise calibration log-loss, not to minimise TCE. A judge could in principle have its log-loss improved and its localisation worsened; the two are reported separately.
- Family-C candidate responses coincide across partitions by construction of the bounded integer range. The evaluated items are disjoint, but the artifacts are not independent draws in the strictest sense for that family.
- Day 2 establishes nothing about human alignment, clinical reliability, natural-language rubric reliability, whether calibrated probabilities are true probabilities, or whether intercept calibration should be deployed.

## 26. Research decision

```text
DAY1_IMMUTABILITY  = PASS
DAY1_PROVENANCE    = CLEAN
PREREGISTRATION    = PASS
MODEL PANEL        = COMPLETE (4/4)
CALIBRATION LEAKAGE= PASS
SHAPE INVARIANCE   = PASS
DAY-2 ANALYSIS     = COMPLETE
```


The Day-2 question has an answer, and it is mostly negative for the location
hypothesis.

A global response offset explains a real but minority share of FormalCRRC
threshold-localisation error. It explains a lot for one judge whose raw location
was pathological, a little for another, nothing detectable for a third, and it
actively hurts a fourth. After it is removed, the four judges converge to a
common residual of roughly 3.1 to 3.25 levels, with about seven in ten artifacts
still misplaced by more than one level.

The failure is therefore primarily **shape and localisation structure**, not
location. The evidence is threefold: the residual is large and nearly identical
across judges; the artifacts a location correction could in principle fix
("mislocated but orderly") number between 1 and 26 per judge; and the artifacts
it provably cannot fix ("locally unstable") number between 288 and 323.

The one qualification worth carrying forward is that *location* is not a single
quantity. Family-specific offsets differ in sign within a judge and help
substantially where the global offset does not, so what looks like one global
bias is at least partly a set of family-dependent ones.

Reported as observed. No metric, threshold, seed, model, prompt, partition or
calibration model was changed after inference began, and no stronger calibrator
was substituted when the intercept fell short.

**No Day-3 experiment has been started.** Any next experiment requires a separate research decision and a new preregistration.

## 27. Reproducibility and integrity summary

| Item | SHA-256 |
|---|---|
| bootstrap results | `73ea0c7f2ea9985cef25c4f77b347d9dd88f5a491ed49f0682ef0bb10229dd66` |
| calibration dataset | `2bc94e23349481b0bb48b20723778bc14dc11e60f549ec35d80597579b599842` |
| calibration manifest | `cc7239994f96490061715e95e18e2d92ad8b2f73bc3e7e7e70c5f40056623db7` |
| calibration parameters | `7cacca0993aaaaf2e48487f9421ce0ef6127242575e16576acda5971ec6f56a8` |
| calibration prompts | `a5a5f9f288c2cb03c06daee76c19d45976e0a1a9e3d532ac0274e9b9fb6f2072` |
| day1 audit findings | `55ef3a3461a05d9a12deb7c3ab71227dedb968894fa9c28362d67e8431d7d08e` |
| day1 baseline manifest | `305a0bed6d7d6897d6d4c9c48f29a6e0dd2286086a63806fccc33a722eb3c65f` |
| day1 errata | `24ac06fb0ed3e3f48205e6f92a4f11de795fdb6b37fa616634af76f3a996a35c` |
| day1 integrity addendum doc | `8a919ad4e9d52748e8e7e3340519540be1c54f89a0e55f12bc1e99e9b2aa51c1` |
| day1 integrity addendum json | `90fd4c9e68f6cf3ce3a3d4eb281352af0914876f6a3dcd61dcf510e01d4daee0` |
| day1 provenance audit | `153c3f04ec84ff9092f210177b86ad98cd04b51d71dba84c5473ec0b08810cad` |
| day2 novelty boundaries | `a2589a711d45df5a4be215006e2c32b5b839adf2c3fec2f0ab3371600e30ef49` |
| day2 preregistration doc | `8d396e86e26cfac51ee36598409a808d8035e4283db86c3ad1fc6c260f40ee99` |
| day2 rationale | `599f44631efd227d627da893d38ec9b152b1472c135943d64d21aaf0472ecaa3` |
| metrics by artifact | `9df9f98105cf06739782125b9dc36a4c075f25b1ef5c33b7a98b3a8b7282435f` |
| model provenance | `1b92711dc6b4fb3d8dad708a6a55f14d76a6658cb02cf9fc91d1f5c12d6cf133` |
| preregistration | `cf742630bf5365ed12ce4770a5218e7f5b34e0d6bff2cb44d75d2d556bd3fba0` |
| preregistration checksum | `a7fc28eccc794d6eca0ac8cba7a74e7868992ed5a1b31aa49235d43370b83dad` |
| results document | `56c6fe84d3dd11496a0109d26ba917aadd23505f7a2717611f74eecf755cbc48` |
| summary | `635d58866816e0cf6463e6bdb329bdc340c579059080d661717bed0afd06c6a6` |
| test dataset | `d5e742ec2c90c761d985032d0eb0edd559f889d14da0a3eaebf5808edecf54c4` |
| test manifest | `160c34b20ebb9b96b59db442f2ec40a93f149048da262248c61611490a53d1b3` |
| test prompts | `e56e07e09d6d46efebb9fde9539f43410ce36e54820b12a8e2dfc0b1784aa5e3` |
| raw scores — CAL (combined) | `7b66ddf2b2ea80584980aff2eca2f52d54c9ea50b22d01d8bd5140060a4c0f8b` |
| raw scores — TST (combined) | `4e78a75551752fc2aaace697f6a10f49518108aac12f48d8b42ed4a902e5aa82` |
| figures (combined, 6 files) | `1d76d32f405391c01627df37e09932443e3843f51520830d16bd708c348c02a6` |
| analysis source tree | `3b0a6084bcd73ea3e1a89308613d9dec1daab7eb667ca056a788f204fe142138` |

Day-2 preregistration frozen 2026-09-07T18:26:46+00:00, SHA-256 `cf742630bf5365ed12ce4770a5218e7f5b34e0d6bff2cb44d75d2d556bd3fba0`, amendments: 0. Git commit at integrity check: `a25ba24f9bc7ad4a97a28d3330caa0e1d45b1d08` (clean = False).

The Day-2 integrity manifest hashes exactly the file list the preregistration pinned, so the freeze digest and the final digest are directly comparable. Each figure is hashed individually and the combined digest refuses an empty list, so the Day-1 empty-input defect cannot recur.

```text
No Day-1 scientific outcome modified.
No Day-1 outcome used to fit calibration.
No human labels used.
No human annotation performed.
No semantic rubric generation performed.
No nonlinear calibration performed.
No outcome-driven tuning performed.
No Day-3 experiment started.
```
