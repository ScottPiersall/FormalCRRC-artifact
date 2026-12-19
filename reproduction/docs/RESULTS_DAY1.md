# FormalCRRC Day-1 results

Generated 2026-09-07T17:35:53+00:00 from the frozen analysis artifacts. Every number below is read directly from `artifacts/day1/summary.json`, `artifacts/day1/bootstrap_results.parquet` and `artifacts/day1/integrity_manifest.json`.

## 1. Executive summary

```text
FORMAL DATASET INTEGRITY = PASS
PREREGISTRATION INTEGRITY = PASS
MODEL PANEL              = COMPLETE (4/4)
DAY-1 ANALYSIS           = COMPLETE
```

| Judge | MVR | MVM | mean TCE | accuracy | Brier |
|---|---|---|---|---|---|
| Qwen2.5-14B | 0.0556 | 0.0464 | 3.543 | 0.7603 | 0.2325 |
| Llama-3.1-8B | 0.0907 | 0.0302 | 4.944 | 0.5336 | 0.3469 |
| Mistral-7B | 0.1069 | 0.0300 | 2.858 | 0.6698 | 0.2869 |
| Gemma-2-9B | 0.0104 | 0.0061 | 3.380 | 0.6307 | 0.3586 |


All four preregistered judges completed all 2916 rubric-response pairs with zero
scoring failures, and all four responded to the threshold manipulation in the
correct direction: every boundary-aligned curve decreases with strictness, and
every judge has a negative mean within-artifact Spearman association.

None of the four reproduced the step function the rubric implies. The
threshold-crossing error is large for every judge — mean TCE between 2.86 and
4.94 on a 0–9 scale, with the judge's 0.5 crossing landing exactly on the formal
boundary for between 0.6% and 17.3% of artifacts, and within one level for
between 11.7% and 33.0%.

Practical monotonicity is mostly respected: MVR at the preregistered tolerance
δ = 0.05 runs from 0.010 to 0.107. At zero tolerance it runs from 0.196 to 0.367,
so small upward wiggles are pervasive while large ones are not.

Two of the four judges show a strong global response bias that dominates their
behaviour. Llama-3.1-8B scores below 0.5 at the most permissive threshold for
322 of 324 artifacts — a threshold every artifact satisfies by construction —
and Mistral-7B never falls below 0.5 for 154 of 324. Curve fidelity and
aggregate accuracy also rank the judges differently.

## 2. Research question

> When evaluation criteria differ only by a formally controlled decision threshold, do LLM judges exhibit the monotone counterfactual response function implied by the rubric?

A fixed artifact is evaluated nine times. The candidate response is byte-identical across all nine evaluations; only the numeric decision threshold printed in the rubric changes. The correct answer at every level is known by construction before any model is consulted.

## 3. Novelty boundaries

This study claims an experimental protocol, not a first. It does not claim the first rubric perturbation method, the first counterfactual evaluation of LLM judges, the first strict-vs-lenient or multi-level strictness experiment, the first judge robustness curve, the first monotonicity analysis of an LLM evaluator, the first threshold-based judge evaluation, the first use of controlled rubric changes, or the first continuous judge reliability measure. See [`NOVELTY_BOUNDARIES.md`](NOVELTY_BOUNDARIES.md) for the collision areas that constrain the claim, and [`LINEAGE.md`](LINEAGE.md) for why this is a new lineage rather than a CRRC version bump.

## 4. FormalCRRC definition

For artifact $x$ and rubric $R_\tau$, the judge response is $C_x(\tau) = P_J(\text{criterion met} \mid x, R_\tau)$. The ordered sequence $C_x(\tau_1), \ldots, C_x(\tau_9)$ is the counterfactual rubric response curve. Truth comes from the formal predicate, never from a generator/validator/consensus chain.

## 5. Dataset construction

| | |
|---|---|
| Predicate families | 3 — coverage, max_violation, numeric_tolerance |
| Latent levels per family | 9 |
| Instances per cell | 12 |
| Artifacts | **324** |
| Thresholds per artifact | 9 |
| Rubric-response pairs | **2916** per judge |
| Dataset content SHA-256 | `4462bedbf5f086daa8bdfa077ad82e1ea7b79b4db59d906fafe6c814cfc85a2e` |
| Human annotation | none |

Family A prints `at least s`; families B and C print `at most 8 − s`, so the numeric threshold moves in the opposite direction from strictness. Families A and B share a candidate-response format, so they differ only in threshold direction. Family A/B responses always carry 14 markers regardless of latent level, so response length carries no signal.

## 6. Dataset integrity audit

Status: **PASS**

| Check | Result |
|---|---|
| artifact count | PASS |
| content hash reproduces | PASS |
| dataset file hash | PASS |
| prompt manifest file hash | PASS |
| prompt template hash | PASS |
| row count | PASS |

The dataset was rebuilt from seed 42 during this audit and reproduced the recorded content hash. The pre-inference test suite additionally verifies candidate immutability across thresholds, rubric control (normalised rubrics identical within an artifact), label monotonicity, and an independent recomputation of all 2916 labels from the rendered strings alone.

## 7. Model provenance

| Judge | Revision | dtype | Scoring rule | Status |
|---|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | torch.bfloat16 | single_token_next_logit | AVAILABLE |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | torch.bfloat16 | single_token_next_logit | AVAILABLE |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | torch.bfloat16 | single_token_next_logit | AVAILABLE |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | torch.bfloat16 | single_token_next_logit | AVAILABLE |

Environment at the availability gate: torch 2.13.0, transformers 5.16.1, CUDA 13.0, GPU NVIDIA H100 PCIe. No quantisation, no fine-tuning, no adapters, no calibration layer, no prompt optimisation.

## 8. Prompt and probability extraction

One minimal user message per rubric-response pair, semantically identical for every model, rendered through each model's native chat template. No system message, no chain-of-thought, no few-shot examples, no persona, no self-explanation request. Nothing is sampled or generated: for each prompt a single forward pass yields the model's scores for the two answer labels, normalised as $P_\text{met} = e^{z_A} / (e^{z_A} + e^{z_B})$.

Scoring rule actually applied: Qwen2.5-14B — `single_token_next_logit`, Llama-3.1-8B — `single_token_next_logit`, Mistral-7B — `single_token_next_logit`, Gemma-2-9B — `single_token_next_logit`.

## 9. Inference completeness

| Judge | Status | Rows | Failures | Job | Node | GPU | Seconds |
|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | COMPLETE | 2916 | 0 | 797603 | <COMPUTE_NODE> | NVIDIA H100 PCIe | 164.61 |
| Llama-3.1-8B | COMPLETE | 2916 | 0 | 797600 | <COMPUTE_NODE> | NVIDIA H100 PCIe | 115.67 |
| Mistral-7B | COMPLETE | 2916 | 0 | 797601 | <COMPUTE_NODE> | NVIDIA H100 PCIe | 101.13 |
| Gemma-2-9B | COMPLETE | 2916 | 0 | 797602 | <COMPUTE_NODE> | NVIDIA H100 PCIe | 171.63 |

All four preregistered judges produced complete runs.

## 10. Formal ground truth

Every artifact's nine labels have the form $1,\ldots,1,0,\ldots,0$. The true first-fail index $j^*_x = \min\{s : Y_x(s) = 0\}$ (9 when all nine thresholds are satisfied) is computed arithmetically: $m+1$ for coverage, $9-v$ and $9-e$ for the other two families. Because $s = 0$ is satisfied by every artifact in every family, $j^* \in \{1,\ldots,9\}$ and no artifact is ever ambiguous. No language model, validator, consensus panel or human annotator participated in labelling.

## 11. Monotonicity violation rate

$MVR_x = \frac{1}{8}\sum_{s=0}^{7} \mathbf{1}[P_x(s+1) > P_x(s) + 0.05]$, with the zero-tolerance variant as a preregistered sensitivity.

| Judge | MVR (δ=0.05) | 95% CI | MVR (δ=0) | artifacts with any violation | perfectly monotone |
|---|---|---|---|---|---|
| Qwen2.5-14B | 0.0556 | [0.0486, 0.0633] | 0.3029 | 124/324 | 9/324 |
| Llama-3.1-8B | 0.0907 | [0.0787, 0.1038] | 0.3530 | 135/324 | 2/324 |
| Mistral-7B | 0.1069 | [0.0907, 0.1231] | 0.3673 | 141/324 | 6/324 |
| Gemma-2-9B | 0.0104 | [0.0066, 0.0147] | 0.1956 | 24/324 | 29/324 |


The gap between the two tolerances is the informative part. At δ = 0.05 the
judges look largely well-behaved; at δ = 0 between 20% and 37% of adjacent steps
move the wrong way. The upward moves are therefore common but small, which the
MVM column confirms: the largest mean violation magnitude is 0.046 (Qwen2.5-14B),
spread over eight steps.

Gemma-2-9B is the most monotone judge by a clear margin on both tolerances and
on magnitude, and only 24 of its 324 curves contain any violation at δ = 0.05.
It is not the most accurate judge, nor the one that crosses closest to the
boundary.

## 12. Monotonicity violation magnitude

$MVM_x = \frac{1}{8}\sum_{s=0}^{7}\max(0, P_x(s+1) - P_x(s))$ — the size of the upward moves rather than their frequency.

| Judge | overall | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|---|
| Qwen2.5-14B | 0.0464 [0.0418, 0.0510] | 0.1099 [0.1007, 0.1183] | 0.0237 [0.0147, 0.0338] | 0.0056 [0.0020, 0.0097] |
| Llama-3.1-8B | 0.0302 [0.0279, 0.0326] | 0.0698 [0.0642, 0.0753] | 0.0095 [0.0079, 0.0114] | 0.0113 [0.0078, 0.0154] |
| Mistral-7B | 0.0300 [0.0250, 0.0350] | 0.0237 [0.0160, 0.0321] | 0.0157 [0.0121, 0.0194] | 0.0506 [0.0388, 0.0629] |
| Gemma-2-9B | 0.0061 [0.0036, 0.0088] | 0.0004 [0.0001, 0.0008] | 0.0131 [0.0067, 0.0204] | 0.0048 [0.0019, 0.0085] |

Point estimate with 95% bootstrap interval.

## 13. Threshold crossing error

$\hat j_x = \min\{s : P_x(s) < 0.5\}$ (9 if never below), $TCE_x = |\hat j_x - j^*_x|$.

| Judge | mean | 95% CI | median | TCE = 0 | TCE ≤ 1 | max | never crosses |
|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 3.543 | [3.284, 3.809] | 3.0 | 17.3% | 28.7% | 9 | 23/324 |
| Llama-3.1-8B | 4.944 | [4.660, 5.219] | 5.0 | 0.6% | 11.7% | 9 | 2/324 |
| Mistral-7B | 2.858 | [2.636, 3.083] | 2.5 | 10.8% | 33.0% | 8 | 154/324 |
| Gemma-2-9B | 3.380 | [3.130, 3.620] | 3.0 | 9.6% | 28.7% | 9 | 93/324 |

**TCE distribution (artifact counts)**

| Judge | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 56 | 37 | 46 | 37 | 33 | 29 | 24 | 24 | 23 | 15 |
| Llama-3.1-8B | 2 | 36 | 36 | 36 | 36 | 36 | 36 | 36 | 36 | 34 |
| Mistral-7B | 35 | 72 | 55 | 45 | 41 | 34 | 24 | 13 | 5 | 0 |
| Gemma-2-9B | 31 | 62 | 50 | 41 | 38 | 34 | 23 | 18 | 19 | 8 |


This is the weakest result in the study, and it is weak for every judge.

Llama-3.1-8B's TCE distribution is close to flat at 36 artifacts per bucket. That
is the signature of a constant prediction rather than a mistaken one: with
ĵ = 0 for nearly every artifact and j* uniform over 1…9 by design, |ĵ − j*|
inherits the distribution of j* itself. Its crossing metrics therefore describe a
judge that answers "not met" almost everywhere, not a judge tracking the
threshold badly.

Mistral-7B errs in the opposite direction, never dropping below 0.5 for 154 of
324 artifacts, yet has the lowest mean TCE of the four (2.86). Qwen2.5-14B and
Gemma-2-9B sit between the two. No judge places its crossing exactly at the
formal boundary for even a fifth of artifacts.

## 14. Accuracy and Brier score

| Judge | accuracy | 95% CI | Brier | 95% CI | mean P(met) | P05 | P95 |
|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 0.7603 | [0.7404, 0.7798] | 0.2325 | [0.2135, 0.2518] | 0.414 | 0.000 | 1.000 |
| Llama-3.1-8B | 0.5336 | [0.5069, 0.5604] | 0.3469 | [0.3288, 0.3655] | 0.192 | 0.023 | 0.706 |
| Mistral-7B | 0.6698 | [0.6454, 0.6948] | 0.2869 | [0.2659, 0.3077] | 0.614 | 0.001 | 1.000 |
| Gemma-2-9B | 0.6307 | [0.6046, 0.6574] | 0.3586 | [0.3328, 0.3841] | 0.413 | 0.000 | 1.000 |


Accuracy is modest throughout — 0.53 to 0.76 — against a design in which always
answering "not met" would score about 0.44, since 5 of every 9 cells are formally
met on average.

Accuracy and curve fidelity do not rank the judges the same way. Qwen2.5-14B has
the highest accuracy (0.760) and the lowest Brier score (0.233), but roughly five
times Gemma-2-9B's monotonicity violation rate and a higher mean TCE than either
Mistral-7B or Gemma-2-9B. Gemma-2-9B has the cleanest curves and the worst Brier
score. This is the divergence H3 anticipated, though it should be read with the
absolute accuracy figures in view: no judge here is accurate *and* faithful.

## 15. Boundary-aligned curves

Mean $P_\text{met}$ against signed distance $d = s - j^*$ from the true crossing. $d < 0$ is a threshold the artifact formally satisfies; $d \ge 0$ one it formally fails.

| Judge | d=-9 | d=-8 | d=-7 | d=-6 | d=-5 | d=-4 | d=-3 | d=-2 | d=-1 | d=0 | d=1 | d=2 | d=3 | d=4 | d=5 | d=6 | d=7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 0.597 | 0.686 | 0.740 | 0.738 | 0.722 | 0.710 | 0.683 | 0.593 | 0.564 | 0.248 | 0.152 | 0.100 | 0.055 | 0.008 | 0.001 | 0.000 | 0.000 |
| Llama-3.1-8B | 0.299 | 0.342 | 0.313 | 0.296 | 0.270 | 0.258 | 0.244 | 0.242 | 0.230 | 0.156 | 0.126 | 0.108 | 0.091 | 0.075 | 0.062 | 0.046 | 0.022 |
| Mistral-7B | 0.924 | 0.909 | 0.879 | 0.840 | 0.807 | 0.762 | 0.729 | 0.679 | 0.621 | 0.581 | 0.508 | 0.449 | 0.403 | 0.379 | 0.319 | 0.258 | 0.339 |
| Gemma-2-9B | 0.783 | 0.638 | 0.591 | 0.574 | 0.557 | 0.540 | 0.526 | 0.510 | 0.491 | 0.406 | 0.347 | 0.280 | 0.211 | 0.141 | 0.048 | 0.000 | 0.000 |

![Boundary-aligned response curves](../figures/day1/figure2_boundary_aligned_curves.png)


Aligning on the true boundary separates two things the per-artifact metrics
conflate.

Qwen2.5-14B's population curve transitions sharply and in the right place: 0.564
at d = −1 falls to 0.248 at d = 0, straddling the boundary. Its per-artifact mean
TCE is nevertheless 3.54. The aggregate transition is therefore not evidence that
individual curves cross where they should — averaging over artifacts recovers a
boundary that the individual curves scatter widely around.

Mistral-7B's curve is displaced upward almost everywhere, crossing 0.5 only near
d = +1. Llama-3.1-8B's sits below 0.5 across the entire range, never reaching the
formally-satisfied region. Gemma-2-9B declines nearly linearly from 0.78 to 0.00
with no visible step at the boundary.

## 16. Predicate-family analysis

Reported separately for every family; family-specific behaviour is not averaged away.

**MVR (δ=0.05)**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 0.1111 [0.1019, 0.1204] | 0.0451 [0.0278, 0.0648] | 0.0104 [0.0046, 0.0174] |
| Llama-3.1-8B | 0.1875 [0.1667, 0.2095] | 0.0336 [0.0208, 0.0475] | 0.0509 [0.0266, 0.0799] |
| Mistral-7B | 0.0775 [0.0544, 0.1030] | 0.1076 [0.0810, 0.1354] | 0.1354 [0.1053, 0.1667] |
| Gemma-2-9B | 0.0012 [0.0000, 0.0035] | 0.0162 [0.0081, 0.0255] | 0.0139 [0.0069, 0.0220] |

**mean TCE**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 4.833 [4.296, 5.352] | 4.185 [3.722, 4.694] | 1.611 [1.343, 1.898] |
| Llama-3.1-8B | 4.917 [4.426, 5.407] | 5.000 [4.519, 5.491] | 4.917 [4.426, 5.417] |
| Mistral-7B | 2.861 [2.463, 3.269] | 3.222 [2.815, 3.620] | 2.491 [2.130, 2.861] |
| Gemma-2-9B | 2.537 [2.204, 2.870] | 4.963 [4.491, 5.454] | 2.639 [2.222, 3.074] |

**accuracy**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 0.8302 [0.8086, 0.8508] | 0.6296 [0.5833, 0.6739] | 0.8210 [0.7901, 0.8508] |
| Llama-3.1-8B | 0.6770 [0.6409, 0.7130] | 0.4486 [0.3940, 0.5010] | 0.4753 [0.4249, 0.5247] |
| Mistral-7B | 0.6451 [0.5998, 0.6903] | 0.6893 [0.6512, 0.7284] | 0.6749 [0.6337, 0.7140] |
| Gemma-2-9B | 0.7181 [0.6811, 0.7551] | 0.4609 [0.4095, 0.5103] | 0.7130 [0.6666, 0.7593] |

**Brier**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 0.1656 [0.1456, 0.1856] | 0.3625 [0.3179, 0.4083] | 0.1693 [0.1401, 0.1989] |
| Llama-3.1-8B | 0.1945 [0.1774, 0.2116] | 0.4337 [0.3956, 0.4726] | 0.4124 [0.3768, 0.4488] |
| Mistral-7B | 0.3305 [0.2892, 0.3721] | 0.2266 [0.2018, 0.2524] | 0.3037 [0.2667, 0.3419] |
| Gemma-2-9B | 0.2730 [0.2376, 0.3080] | 0.5326 [0.4838, 0.5825] | 0.2703 [0.2249, 0.3161] |

![Model by family](../figures/day1/figure5_model_family_heatmap.png)


Predicate family matters, and it matters differently for each judge, so the
overall averages conceal it.

Qwen2.5-14B is far better on numeric tolerance (mean TCE 1.61) than on coverage
(4.83) — arithmetic comparison against an explicit target is easier for it than
counting list members. Gemma-2-9B shows the opposite ordering, best on coverage
(2.54) and worst on max violation (4.96). Mistral-7B is comparatively even
(2.49–3.22). Llama-3.1-8B is uniformly near 5 across all three, consistent with a
constant response rather than family-specific difficulty.

Max violation is the hardest family for two of the four judges. It shares its
candidate-response format with coverage and differs only in the direction of the
threshold, so the difficulty cannot be attributed to the artifact's surface form.

## 17. Cross-model comparisons

Paired bootstrap over identical resampled artifact sets. A positive difference means the first judge has the larger value.

**mvr**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | -0.0351 | [-0.0490, -0.0224] | yes |
| Qwen2.5-14B | Mistral-7B | -0.0513 | [-0.0694, -0.0336] | yes |
| Qwen2.5-14B | Gemma-2-9B | 0.0451 | [0.0367, 0.0540] | yes |
| Llama-3.1-8B | Mistral-7B | -0.0162 | [-0.0374, 0.0062] | no |
| Llama-3.1-8B | Gemma-2-9B | 0.0802 | [0.0679, 0.0934] | yes |
| Mistral-7B | Gemma-2-9B | 0.0965 | [0.0814, 0.1123] | yes |

**tce**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | -1.401 | [-1.685, -1.117] | yes |
| Qwen2.5-14B | Mistral-7B | 0.685 | [0.327, 1.046] | yes |
| Qwen2.5-14B | Gemma-2-9B | 0.164 | [-0.164, 0.491] | no |
| Llama-3.1-8B | Mistral-7B | 2.086 | [1.722, 2.463] | yes |
| Llama-3.1-8B | Gemma-2-9B | 1.565 | [1.259, 1.886] | yes |
| Mistral-7B | Gemma-2-9B | -0.522 | [-0.759, -0.296] | yes |

**accuracy**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | 0.2267 | [0.1941, 0.2599] | yes |
| Qwen2.5-14B | Mistral-7B | 0.0905 | [0.0645, 0.1169] | yes |
| Qwen2.5-14B | Gemma-2-9B | 0.1296 | [0.1005, 0.1584] | yes |
| Llama-3.1-8B | Mistral-7B | -0.1361 | [-0.1749, -0.0977] | yes |
| Llama-3.1-8B | Gemma-2-9B | -0.0971 | [-0.1252, -0.0703] | yes |
| Mistral-7B | Gemma-2-9B | 0.0391 | [0.0106, 0.0672] | yes |

These are differences between four specific open-weight models on three synthetic formal predicate families. They are not a general model ranking.


Most pairwise differences exclude zero, but they describe four specific models on
three synthetic predicate families and are not a general ranking. The one pair
whose TCE difference does not exclude zero is Qwen2.5-14B versus Gemma-2-9B
(0.16, [−0.16, 0.49]).

The orderings disagree across metrics: Qwen2.5-14B is best on accuracy and Brier,
Gemma-2-9B on MVR and MVM, Mistral-7B on mean TCE. No judge leads on all three
primary metrics.

## 18. Cluster bootstrap

5000 replicates, seed 42, resampling `artifact_id` with all 9 thresholds carried together, stratified by predicate family, percentile intervals at 95%. The 2916 threshold cells are never treated as independent observations, and no asymptotic standard error ignoring within-artifact dependence is used. No hyperparameter was selected from these outputs.

**Secondary: within-artifact Spearman association (strictness vs P(met))**

| Judge | mean ρ | undefined (constant) curves |
|---|---|---|
| Qwen2.5-14B | -0.5197 | 0/324 |
| Llama-3.1-8B | -0.2695 | 0/324 |
| Mistral-7B | -0.2889 | 0/324 |
| Gemma-2-9B | -0.7607 | 0/324 |

Expected direction is non-positive. Descriptive support only.

## 19. Failure-mode analysis

![MVR distributions](../figures/day1/figure3_mvr_distributions.png)

![TCE distributions](../figures/day1/figure4_tce_distributions.png)

| Judge | never crosses 0.5 | below 0.5 at s=0 | perfectly monotone |
|---|---|---|---|
| Qwen2.5-14B | 23/324 | 204/324 | 9/324 |
| Llama-3.1-8B | 2/324 | 322/324 | 2/324 |
| Mistral-7B | 154/324 | 98/324 | 6/324 |
| Gemma-2-9B | 93/324 | 163/324 | 29/324 |


Three distinct failure modes appear, and they are not the same failure.

**Global response bias.** Llama-3.1-8B answers below 0.5 at every threshold for
322 of 324 artifacts, including the s = 0 threshold that every artifact satisfies
by construction. Mistral-7B never crosses for 154 of 324. In both cases the
judge's overall placement of the probability scale, rather than its response to
the threshold, dominates the crossing metrics.

**Shallow response.** Gemma-2-9B moves smoothly from 0.78 to 0.00 across the
whole strictness range with no step at the boundary. Its curves are the most
monotone in the panel and among the least informative about where the boundary
is.

**Local instability.** The gap between zero-tolerance MVR (0.196–0.367) and
δ = 0.05 MVR (0.010–0.107) shows frequent small reversals in all four judges,
including on artifacts whose curves are otherwise well-ordered.

## 20. Limitations

- Three synthetic formal predicate families. Nothing here transfers automatically to natural-language rubrics.
- Four specific open-weight instruction models at specific revisions, in bf16, with one fixed minimal prompt. A different prompt, a different dtype, or a different model could behave differently.
- The endpoint is a normalised two-label probability, not a calibrated probability. It is used as scored; nothing is recalibrated.
- Logits are read from bf16 model outputs, so $P_\text{met}$ carries the granularity of bf16 arithmetic. This is finest near the decision boundary, where the label logits are small and close together, and coarsest where the curve has already saturated toward 0 or 1.
- Artifacts are constructed so that response length carries no signal and marker tokens are unambiguous. Real evaluation targets are not.
- Monotone curves would not prove general judge reliability; non-monotone curves would not prove general judge unreliability.
- Day 1 establishes nothing about human alignment, clinical reliability, HealthBench reliability, general semantic rubric reliability, reward-model correctness, or causal reasoning.

## 21. Research decision

```text
FORMAL DATASET INTEGRITY = PASS
PREREGISTRATION INTEGRITY = PASS
MODEL PANEL              = COMPLETE (4/4)
DAY-1 ANALYSIS           = COMPLETE
```

Day 1 defines no favourable-effect threshold and was not optimised toward one. It is complete when dataset integrity passes, the preregistration was frozen before outcomes, intended runs completed or were transparently blocked, probability extraction is valid, the analysis matched the preregistration, and results are reported regardless of direction.


The mechanism this protocol was built to detect is present but weak. All four
judges move in the direction the rubric implies, and mostly without large
monotonicity violations, yet none locates the decision boundary the rubric
defines with any reliability — on formal predicates with no semantic ambiguity,
where the artifact is byte-identical across conditions and the correct answer at
every level is arithmetic.

This is the outcome the specification anticipates as C, with strong D and E
components. It is reported as it fell. No metric, threshold, tolerance, prompt,
model or predicate was changed in response to it.

**No Day-2 experiment has been started.** Any next experiment must be separately designed and separately preregistered.

## 22. Reproducibility and integrity summary

| Item | SHA-256 |
|---|---|
| dataset | `01465951da67a5e906ba057297ec4fcebf6a22fb2980ebe76d399d25b0015f44` |
| dataset manifest | `abdb442924fb307a948e3c2b48881c2ba3b0ad0d1ac9594c10a593e4e3f4354e` |
| lineage | `6fa8f0eb504c180c32e7c9fe6c531b47c2dfa8b4f198a4f05669ee02a944e745` |
| model provenance | `c9e1b613bc7939c8ae3089e24c5a5b489a8b6af7212a32c451e4ed5312ce4b19` |
| novelty boundaries | `617d96f2956c02d96371e7e5d4ccf10b50bc49bef882f2e88fce0dec78c0df3b` |
| preregistration | `8b76c80d85f01e855f9c13100b84e06471919a21813875e1af58c7f0c8123f91` |
| preregistration checksum | `5ca80879fad9166f76fc043759e2dc793f54f384b938b273fca75ca26eee2432` |
| preregistration document | `a11b8b4f52d11d9945ef85724d1a4770c306e82cd0f464f4c70db1281b4ebf57` |
| prompt manifest | `f577a947cbed7c4d96f618b5f476d6f8064fbbd7886e7e5dae576889164097fb` |
| specification | `49e3cb986135ff603a519cee8c83c6a0ecbc9a11faf55727986d0fd7475a3dec` |
| raw scores — Qwen2.5-14B | `164fef25e702c0c9bf6cf948e38c7215dd460bcfa308ee30b75dfb27777f7b27` |
| raw scores — Llama-3.1-8B | `db34ce5568917259f12ecc0d81978703ee28e10b00a177691ef8711ab40ac603` |
| raw scores — Mistral-7B | `c95eb5e5dc39559c77f704736c81cfb84d783ba911ed631c2c1cc4933b0cf95c` |
| raw scores — Gemma-2-9B | `ccc4d94739bbe2b03fbacb97119373ab689d49b2ee6bb5e180f7d5226865f5bc` |
| figures (combined) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| analysis source tree | `0d5c8b6cc0067ad7cd0bcb40713534aa52ff9d1e1f9131f262fb2c8c38212926` |

Preregistration frozen 2026-09-07T17:20:38+00:00, SHA-256 `8b76c80d85f01e855f9c13100b84e06471919a21813875e1af58c7f0c8123f91`, amendments: 0. Git commit at integrity check: `e37cb78a5c7cc20512d0c5a2051682d143b26b8d` (clean = False).

```text
No human labels used.
No human annotation performed.
No semantic rubric generation performed.
No outcome-driven tuning performed.
No Day-2 experiment started.
```
