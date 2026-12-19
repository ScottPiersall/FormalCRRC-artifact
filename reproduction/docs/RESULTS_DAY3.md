# FormalCRRC Day-3 results

## Translation limits of threshold-response curves

### Oracle shape-preserving localization bounds

Generated 2026-09-07T19:31:38+00:00 from the frozen Day-3 analysis artifacts. Every number is read directly from the machine artifacts under `artifacts/day3/`.

## 1. Executive summary

```text
PRIOR_EXPERIMENT_IMMUTABILITY = PASS
DAY3_DATASET                  = PASS
ORACLE_IMPLEMENTATION         = PASS
ORACLE_NESTING                = PASS
MODEL PANEL                   = COMPLETE (4/4)
DAY-3 ANALYSIS                = COMPLETE
```

| Judge | raw TCE | OTCE | nontrivial TRR | OTCE = 0 | OTCE > 1 |
|---|---|---|---|---|---|
| Qwen2.5-14B | 3.373 | 0.886 | 47.9% | 53.7% | 26.9% |
| Llama-3.1-8B | 4.904 | 1.148 | 27.1% | 35.2% | 31.2% |
| Mistral-7B | 2.938 | 1.136 | 33.3% | 40.7% | 29.9% |
| Gemma-2-9B | 3.361 | 0.457 | 60.4% | 64.8% | 8.3% |


The reachability theorem and an independent intercept enumeration agreed on all
1,296 artifact-judge curves, the oracle nesting inequality held for every judge,
and `OTCE <= TCE_raw` held on every row.

Giving location its strongest possible advantage removes most, but not all, of
the observed localisation error. Mean TCE falls from 2.94–4.90 raw to 0.46–1.15
under a per-artifact oracle translation — a reduction of 1.80 to 3.76 levels.
So a large majority of FormalCRRC threshold error *is* compatible with
heterogeneous response-curve location.

What survives is nonetheless substantial and is the measurement Day 3 was built
to take. For between 35.2% and 64.8% of artifacts, no additive translation
places the crossing exactly at the formal boundary; for between 8.3% and 31.2%,
none places it even within one strictness level. Restricted to nontrivial
boundaries, only 27.1% to 60.4% of formal boundaries are reachable at all.

The nested bounds are ordered as they must be, and the largest single step is
always the last one: moving from one shift per judge and family to one per
artifact buys 1.02–1.42 levels, roughly two to four times what family-level
freedom adds over global. Location heterogeneity clearly extends below the
predicate-family level.

The curve descriptor that tracks the translation floor is the **number of strict
prefix record lows**, not the monotonicity violation rate and not the response
span. Qwen2.5-14B has by far the widest mean margin span (14.5) and a worse
translation floor than Gemma-2-9B, whose span is 3.7 but whose curves carry
substantially more record lows.

## 2. Relationship to Days 1 and 2

Day 1 found that judges track threshold direction but localise the formal boundary poorly. Day 2 asked whether that was a *location* problem and answered partly: a fitted global intercept helped two judges, did nothing for a third and hurt a fourth, leaving a common residual of about 3.1–3.25 levels.

Day 2 could not distinguish two explanations of that residual: curves that would be correctly localised if only each received its own shift, versus curves whose ordering cannot represent the boundary at all. Day 3 settles it by giving location its strongest possible advantage — an oracle translation chosen per curve with knowledge of the formal truth. See [`DAY3_RATIONALE.md`](DAY3_RATIONALE.md).

Day 3 is a new, separately preregistered experiment. It is not a repair of Day 1 or Day 2, not another calibration experiment, and not a stronger post-hoc calibrator. Prior results are unchanged.

## 3. Prior experiment immutability

| Check | Result |
|---|---|
| Files fingerprinted | 77 |
| Day-1 files changed | none |
| Day-2 files changed | none |
| Files added | none |
| Day-1 dataset still reproduces | True (`4462bedbf5f086da…`) |

Day-3 code writes only to `artifacts/day3/` and `figures/day3/`. One Day-1 *source* hash is stale — `src/formalcrrc/dataset.py` — and the audit classified it correctly as the backward-compatible extension **Day 2** made and documented, not a Day-3 change. Day 3 added no source extension of its own, and the Day-1 dataset still reproduces its frozen content hash.

## 4. Research question

> What is the minimum threshold-crossing error achievable when each individual judge-response curve may undergo an arbitrary additive translation but its shape is held exactly fixed?

## 5. Novelty boundaries

The mathematics is elementary and no novelty is claimed for it. The contribution under test is the **diagnostic decomposition**: a setting where the correct boundary is known by construction, so *could location alone have explained this?* becomes exactly answerable. See [`NOVELTY_BOUNDARIES_DAY3.md`](NOVELTY_BOUNDARIES_DAY3.md).

## 6. Formal translation model

$M(s) = S_A - S_B$, $P(s) = \sigma(M(s))$, and the admissible class is one constant per curve, $M'(s) = M(s) + \alpha$. Since $M'(s+1) - M'(s) = M(s+1) - M(s)$, translation cannot reorder margins, remove a reversal, change the span or alter Spearman ordering. It changes only where the fixed curve crosses zero, which is exactly where $P$ crosses 0.5.

![Reachability concept](../figures/day3/figure1_reachability_concept.png)

## 7. Reachability theorem

A crossing at level $j \in \{1,\dots,8\}$ is reachable by some additive translation **iff** $j$ is a strict prefix record low:

$$M(j) < \min_{t<j} M(t).$$

Placing the first negative level at $j$ requires $\alpha \ge -\min_{t<j} M(t)$ and $\alpha < -M(j)$; that interval is non-empty exactly under the condition above. Crossings 0 and 9 are always reachable, so the complete set is

$$\mathcal{R}_x = \{0, 9\} \cup \{j : M_x(j) < \min_{t<j} M_x(t)\}.$$

**Cross-check.** The theorem and an independent intercept enumeration were compared on all 1296 artifact-judge curves: **0 disagreements** (PASS). The pre-inference readiness gate additionally compared them on 3,004 synthetic curves, including canonical, heavily-tied and one-ULP-separated cases, with zero disagreements.

## 8. Dataset construction

| | |
|---|---|
| Partition | DAY3_TEST |
| Seed | 45 |
| Artifacts | 324 |
| Thresholds per artifact | 9 |
| Rubric-response pairs | 2916 per judge |
| Content SHA-256 | `9700960d6f3aa130fa259500aeadbdfa9f511bcc943dd5fdf3401330ee8009d6` |

Same three predicate families, same nine strictness levels, same latent balance, same candidate formatting, same rubric templates, same truth functions and the same prompt as Days 1 and 2. No new family, no semantic rubric, no adversarial variant.

## 9. Dataset integrity

| Check | Day 1 | Day-2 CAL | Day-2 TEST |
|---|---|---|---|
| artifact_id overlap | 0 | 0 | 0 |
| rendered prompt overlap | 0 | 0 | 0 |
| family-C (target, reported) pair overlap | 0 | 0 | 0 |
| family-C candidate coincidences | 32 | 35 | 38 |

Artifact identifiers, rendered prompts and family-C (target, reported) pairs are **exactly disjoint** from all three prior evaluated sets. The residual family-C candidate coincidences are expected — a family-C candidate is fixed by its reported value alone, a bounded integer — and are recorded, not filtered.

## 10. Model provenance

| Judge | Revision | Continuity | Smoke scores identical |
|---|---|---|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | True | True |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a16976918f6564b8830bc894c89659` | True | True |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41dac9275d15a8fff4eca08d52bab71` | True | True |
| `google/gemma-2-9b-it` | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | True | True |

Exactly the Day-1/Day-2 panel at exactly the Day-1 revisions, read from the immutable Day-1 provenance. The non-study smoke prompt reproduced **bit-identical** raw scores to Day 1 for every judge — the third consecutive experiment in which it has done so.

## 11. Prompt and scoring continuity

Prompt template SHA-256 `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14`, verified byte-identical to Days 1 and 2 before inference. Same answer labels, same label-token resolution rule, same scoring method per model, same bf16 dtype, same batch size of 1, no sampling.

## 12. Inference completeness

| Judge | Status | Rows | Failures | Job | Seconds |
|---|---|---|---|---|---|
| Qwen2.5-14B | COMPLETE | 2916 | 0 | 797710 | 161.42 |
| Llama-3.1-8B | COMPLETE | 2916 | 0 | 797707 | 121.7 |
| Mistral-7B | COMPLETE | 2916 | 0 | 797708 | 100.82 |
| Gemma-2-9B | COMPLETE | 2916 | 0 | 797709 | 166.92 |

## 13. Raw Day-3 replication

Day-3 is fresh data from the same formal generator, so raw behaviour can be compared with the prior records descriptively. There is no replication gate and the data was not tuned to reproduce anything.

| Judge | Day-1 TCE | Day-2 TEST TCE | Day-3 TCE | max deviation |
|---|---|---|---|---|
| Qwen2.5-14B | 3.543 | 3.556 | 3.373 | 0.183 |
| Llama-3.1-8B | 4.944 | 4.920 | 4.904 | 0.040 |
| Mistral-7B | 2.858 | 2.867 | 2.938 | 0.080 |
| Gemma-2-9B | 3.380 | 3.373 | 3.361 | 0.019 |


Raw Day-3 localisation lands close to both prior records on data sharing no
artifact identifier, rendered prompt or family-C target pair with either. Three
judges are within 0.08 levels of both prior values; Qwen2.5-14B is 0.18 below.
The Day-1 finding replicates a second time on fresh data from the same
generator, and nothing was tuned to make it do so.

## 14. Reachable crossing sets

$RC_x = |\mathcal{R}_x|$, between 2 (only the extremes) and 10 (a strictly decreasing curve).

| Judge | mean RC | median | PRR | RC ≥ 8 | RC ≤ 3 |
|---|---|---|---|---|---|
| Qwen2.5-14B | 4.963 [4.781, 5.148] | 5.0 | 0.3704 | 59/324 | 102/324 |
| Llama-3.1-8B | 3.954 [3.809, 4.099] | 4.0 | 0.2442 | 5/324 | 125/324 |
| Mistral-7B | 4.667 [4.519, 4.812] | 4.0 | 0.3333 | 58/324 | 112/324 |
| Gemma-2-9B | 6.599 [6.410, 6.781] | 7.0 | 0.5748 | 100/324 | 23/324 |

**Reachable-count distribution (artifact counts)**

| Judge | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-14B | 67 | 35 | 57 | 40 | 37 | 29 | 27 | 20 | 12 |
| Llama-3.1-8B | 55 | 70 | 94 | 62 | 31 | 7 | 5 | 0 | 0 |
| Mistral-7B | 91 | 21 | 60 | 49 | 23 | 22 | 33 | 24 | 1 |
| Gemma-2-9B | 12 | 11 | 10 | 44 | 69 | 78 | 51 | 37 | 12 |

## 15. Translation reachability rate

| Judge | overall TRR | nontrivial TRR | 95% CI | n nontrivial |
|---|---|---|---|---|
| Qwen2.5-14B | 53.7% | 47.9% | [0.4311, 0.5286] | 288 |
| Llama-3.1-8B | 35.2% | 27.1% | [0.2222, 0.3217] | 288 |
| Mistral-7B | 40.7% | 33.3% | [0.2867, 0.3784] | 288 |
| Gemma-2-9B | 64.8% | 60.4% | [0.5509, 0.6574] | 288 |

The nontrivial rate restricts to $j^* \in \{1,\dots,8\}$, because $j^* = 9$ is reachable for every curve by construction and would otherwise inflate the headline. Both were preregistered.

![Reachability](../figures/day3/figure3_reachability.png)

![Crossing geometry](../figures/day3/figure4_crossing_geometry.png)


This is the sharpest single result in Day 3. Between 39.6% and 72.9% of
nontrivial formal boundaries are simply **not reachable by any additive
translation** of the raw curve. The judge's margin ordering does not contain a
strict new minimum at the position the rubric requires, so no constant, fitted
or oracular, can put the crossing there.

Reachability by boundary position is markedly uneven and differs by judge.
Qwen2.5-14B is best at the extremes (61% at j* = 1, 67% at j* = 8) and worst in
the middle (36–44%), which is what one expects: reaching a middle crossing
demands a record low at exactly that index, while j* = 1 needs only
M(1) < M(0). Mistral-7B reaches j* = 6 for **no** artifact at all, and
Gemma-2-9B's profile is jagged rather than ordered (97% at j* = 6, 14% at
j* = 2).

One confound is worth stating: because j* is determined by the latent level
(j* = m+1 for coverage, 9 − v and 9 − e for the other two families), each
boundary column also fixes the latent level, so position and difficulty are not
separable here. The unevenness is reported descriptively and not interpreted as
a pure position effect.

## 16. Oracle translation TCE

$OTCE_x = \min_{j \in \mathcal{R}_x} |j - j^*_x|$ — the best localisation any additive translation could achieve for that curve.

| Judge | raw TCE | OTCE | 95% CI | ΔTCE_A | median OTCE | max |
|---|---|---|---|---|---|---|
| Qwen2.5-14B | 3.373 | 0.886 | [0.778, 0.997] | 2.488 | 0.0 | 4 |
| Llama-3.1-8B | 4.904 | 1.148 | [1.025, 1.272] | 3.756 | 1.0 | 4 |
| Mistral-7B | 2.938 | 1.136 | [1.022, 1.250] | 1.802 | 1.0 | 4 |
| Gemma-2-9B | 3.361 | 0.457 | [0.383, 0.528] | 2.904 | 0.0 | 3 |

The guarantee $OTCE_x \le TCE^{raw}_x$ was asserted on all 1296 artifact-judge rows: 0 violations.

![Raw versus OTCE](../figures/day3/figure2_raw_vs_otce.png)


The oracle reduction is large: ΔTCE_A runs from 1.80 (Mistral-7B) to 3.76
(Llama-3.1-8B). Read together with Day 2, the picture is that a single global
intercept captured a small fraction of what location can explain, while
per-artifact location captures most of it.

The residual is not small in absolute terms. Mean OTCE of 1.15 for Llama-3.1-8B
and Mistral-7B means that even under the most favourable possible translation,
the average curve's crossing still sits more than a full strictness level from
where the rubric puts it. Gemma-2-9B is the least translation-limited judge at
0.457, and its interval [0.383, 0.528] excludes the others'.

## 17. Residual shape-limited error

| Judge | SLR₁ = P(OTCE > 0) | 95% CI | SLR₂ = P(OTCE > 1) | 95% CI |
|---|---|---|---|---|
| Qwen2.5-14B | 46.3% | [0.4136, 0.5093] | 26.9% | [0.2253, 0.3117] |
| Llama-3.1-8B | 64.8% | [0.5957, 0.7006] | 31.2% | [0.2623, 0.3611] |
| Mistral-7B | 59.3% | [0.5463, 0.6389] | 29.9% | [0.2562, 0.3426] |
| Gemma-2-9B | 35.2% | [0.3025, 0.4012] | 8.3% | [0.0556, 0.1142] |

$OTCE > 0$ means no additive translation places that curve's crossing exactly at the formal boundary. $OTCE > 1$ means none places it even within one strictness level. These are **translation-limited residuals** — shape-limited under additive translation — and the result applies only to the FormalCRRC translation class.


Under FormalCRRC's additive-translation model, these curves possess a nonzero
shape-imposed localization floor, and it is not marginal. SLR₁ — the fraction of
artifacts for which exact localisation is impossible under any translation —
ranges from 35.2% to 64.8%. SLR₂, the fraction where even one-level accuracy is
unreachable, ranges from 8.3% to 31.2%.

Following the preregistered rule, no stronger transformation was tried. A slope,
a temperature, an isotonic map or any monotone warp would reduce these numbers
and would also change the question, because each of them alters shape as well as
location. This residual is the measurement, not a shortfall to be engineered
away.

## 18. Oracle global bound

| Judge | α_G | mean TCE | 95% CI |
|---|---|---|---|
| Qwen2.5-14B | +26.5000 | 2.370 | [2.136, 2.583] |
| Llama-3.1-8B | +2.5625 | 2.963 | [2.701, 3.179] |
| Mistral-7B | +1.7500 | 2.534 | [2.312, 2.722] |
| Gemma-2-9B | +8.9375 | 2.515 | [2.265, 2.725] |

One truth-optimised intercept per judge, found by exact enumeration of the breakpoints where the mean TCE changes. Not a deployment result.

## 19. Oracle family bound

| Judge | A · coverage | B · max violation | C · numeric tolerance | weighted mean TCE |
|---|---|---|---|---|
| Qwen2.5-14B | α=+28.000, TCE=2.093 | α=+23.875, TCE=2.111 | α=-0.000, TCE=1.519 | 1.907 |
| Llama-3.1-8B | α=+1.375, TCE=2.250 | α=+2.500, TCE=3.009 | α=+3.000, TCE=2.731 | 2.664 |
| Mistral-7B | α=-6.344, TCE=2.500 | α=+1.812, TCE=1.556 | α=+0.688, TCE=2.667 | 2.241 |
| Gemma-2-9B | α=-7.625, TCE=1.778 | α=+9.000, TCE=1.435 | α=+8.312, TCE=2.426 | 1.880 |

## 20. Oracle artifact bound

One arbitrary intercept per artifact. Its achieved minimum is exactly OTCE, reported in §16. This is the absolute translation floor: no additive correction of any kind, fitted or oracular, can do better.

## 21. Oracle hierarchy

| Judge | RAW | ORACLE-G | ORACLE-F | ORACLE-A | nesting |
|---|---|---|---|---|---|
| Qwen2.5-14B | 3.373 | 2.370 | 1.907 | 0.886 | PASS |
| Llama-3.1-8B | 4.904 | 2.963 | 2.664 | 1.148 | PASS |
| Mistral-7B | 2.938 | 2.534 | 2.241 | 1.136 | PASS |
| Gemma-2-9B | 3.361 | 2.515 | 1.880 | 0.457 | PASS |

Left to right, translation gains freedom: none, one shift per judge, one per judge and family, one per artifact. Since $G \subseteq F \subseteq A$, the optimised means must be non-increasing, and they are. These are **nested operational bounds on what increasingly flexible location-only explanations can accomplish** — not an additive variance decomposition, and not deployment performance.

![Oracle hierarchy](../figures/day3/figure5_oracle_hierarchy.png)


The step sizes are as informative as the endpoints. Global location buys
0.40–1.94 levels; adding family-level freedom buys a further 0.30–0.64; adding
artifact-level freedom buys 1.02–1.42 more. The last step dominates for every
judge.

That ordering says location heterogeneity is real at every scale examined and is
largest at the finest one. It also bounds Day 2's result from above: Day 2's
*fitted* global intercept necessarily did no better than the oracle global bound
reported here, and the gap between that bound and the artifact bound is the room
no judge-level or family-level correction could ever occupy.

## 22. Predicate-family analysis

**mean OTCE**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 1.222 | 1.259 | 0.176 |
| Llama-3.1-8B | 1.120 | 1.074 | 1.250 |
| Mistral-7B | 2.056 | 0.333 | 1.019 |
| Gemma-2-9B | 0.667 | 0.491 | 0.213 |

**nontrivial TRR**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 34.4% | 25.0% | 84.4% |
| Llama-3.1-8B | 29.2% | 31.2% | 20.8% |
| Mistral-7B | 3.1% | 66.7% | 30.2% |
| Gemma-2-9B | 43.8% | 60.4% | 77.1% |

**mean reachable count**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 3.593 | 4.009 | 7.287 |
| Llama-3.1-8B | 3.694 | 4.417 | 3.750 |
| Mistral-7B | 2.556 | 7.139 | 4.306 |
| Gemma-2-9B | 5.778 | 7.157 | 6.861 |

**raw TCE**

| Judge | A · coverage | B · max violation | C · numeric tolerance |
|---|---|---|---|
| Qwen2.5-14B | 4.889 | 3.713 | 1.519 |
| Llama-3.1-8B | 4.713 | 5.000 | 5.000 |
| Mistral-7B | 2.991 | 2.972 | 2.852 |
| Gemma-2-9B | 2.602 | 4.935 | 2.546 |

![Shape floor](../figures/day3/figure6_shape_floor.png)


Family dependence is severe and model-specific, and averaging it away would hide
the most striking numbers in the experiment.

Qwen2.5-14B is nearly translation-solvable on numeric tolerance — OTCE 0.176,
84.4% of nontrivial boundaries reachable, mean reachable count 7.29 of a possible
10 — while on coverage it manages OTCE 1.222 with only 34.4% reachable and a mean
reachable count of 3.59. Its mean coverage span is *negative* (−2.28), meaning
its margin on average ends higher than it starts as strictness increases.

Mistral-7B on coverage is the extreme case in the panel: mean reachable count
2.56 against a floor of 2, nontrivial TRR of **3.1%**, and OTCE 2.056. Those
curves carry essentially no usable ordering — for most of them the only crossings
any translation can produce are the two trivial extremes. The same judge reaches
66.7% on max violation with a reachable count of 7.14.

Max violation and coverage share a candidate-response format and differ only in
threshold direction, so these gaps are not attributable to the artifact's surface
form.

## 23. Shape metrics

| Judge | MMVR | MMVM | SPAN | mean margin ρ | PRR |
|---|---|---|---|---|---|
| Qwen2.5-14B | 0.3079 | 2.8775 | 14.484 | -0.5307 | 0.3704 |
| Llama-3.1-8B | 0.3515 | 0.1761 | 0.895 | -0.2889 | 0.2442 |
| Mistral-7B | 0.3812 | 0.7026 | -0.285 | -0.2560 | 0.3333 |
| Gemma-2-9B | 0.1952 | 0.1872 | 3.686 | -0.7698 | 0.5748 |

**Margin ties (descriptive)**

| Judge | adjacent equal margins | prefix tie levels | target blocked by equality |
|---|---|---|---|
| Qwen2.5-14B | 76 | 59 | 3 |
| Llama-3.1-8B | 467 | 345 | 37 |
| Mistral-7B | 42 | 25 | 2 |
| Gemma-2-9B | 228 | 216 | 29 |

Equality never creates a reachable crossing under the strict rule. No tolerance was introduced, and the rule was not changed after observing tie frequency.


Margin ties are frequent enough to matter for one judge and should be read
alongside its reachability numbers. Llama-3.1-8B has 467 adjacent equal margins
and 345 prefix-tie levels across its 324 curves, and for 37 artifacts (11.4%) the
target boundary is blocked *specifically* by an exact equality rather than by an
increase. Its mean margin span is 0.895, so bf16 quantisation produces many exact
repeats. Gemma-2-9B has 29 such artifacts, Qwen2.5-14B 3, Mistral-7B 2.

No tolerance was introduced. The strict inequality was preregistered, the tie
counts were preregistered as descriptive, and the rule was not revisited after
seeing them. But a reader should know that for Llama-3.1-8B a non-trivial slice
of unreachability is a boundary case of exact equality in a coarse numeric
format, not a clear violation of ordering.

## 24. Shape-metric associations

Within-judge Spearman association between OTCE and each simple curve descriptor. Descriptive; not interpreted causally.

| Judge | mmvr | mmvm | span | prefix_record_rate | reachable_count |
|---|---|---|---|---|---|
| Qwen2.5-14B | -0.113 | +0.416 | -0.441 | -0.406 | -0.406 |
| Llama-3.1-8B | -0.007 | -0.047 | +0.008 | -0.317 | -0.317 |
| Mistral-7B | +0.064 | +0.448 | -0.415 | -0.535 | -0.535 |
| Gemma-2-9B | +0.050 | +0.260 | -0.032 | -0.298 | -0.298 |


Two descriptors are affine transforms of one another — RC = 2 + 8·PRR exactly —
so their Spearman associations with OTCE are identical by construction and count
as one finding, not two.

That finding is the useful one: the number of strict prefix record lows is
consistently and negatively associated with the translation floor (ρ = −0.30 to
−0.54 across judges). MMVR, the margin monotonicity violation rate carried
forward from Day 2, is essentially unassociated with OTCE (ρ = −0.11 to +0.06).

The distinction matters. A curve can violate monotonicity often and still be
translation-solvable, provided its reversals do not sit where new minima are
needed; and a curve can be broadly well-ordered yet unable to represent most
boundaries because its descent proceeds in plateaus rather than in fresh minima.
Whether a boundary is reachable is a question about record lows, not about
smoothness. These are descriptive associations and are not interpreted causally.

## 25. Translation taxonomy

| Judge | translation-solvable | near-solvable | translation-limited | order-rich | order-poor |
|---|---|---|---|---|---|
| Qwen2.5-14B | 174 | 63 | 87 | 59 | 102 |
| Llama-3.1-8B | 114 | 109 | 101 | 5 | 125 |
| Mistral-7B | 132 | 95 | 97 | 58 | 112 |
| Gemma-2-9B | 210 | 87 | 27 | 100 | 23 |

Counts over the 324 Day-3 artifacts per judge. Thresholds (OTCE = 0 / = 1 / > 1; RC ≥ 8; RC ≤ 3) were fixed before inference and are reported as counts only.


The counts separate the two regimes cleanly. Translation-solvable artifacts
(OTCE = 0) number 114 to 210 of 324, and translation-limited ones (OTCE > 1)
number 27 to 101.

Order-poor curves — those with at most three reachable crossings out of ten —
are the majority for Llama-3.1-8B (125), Mistral-7B (112) and Qwen2.5-14B (102),
and rare for Gemma-2-9B (23). Gemma-2-9B is the only judge with more order-rich
than order-poor curves (100 versus 23), and it is also the judge with the lowest
translation floor. The two go together, as the association analysis suggests they
should.

## 26. Cross-model analysis

**otce**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | -0.2623 | [-0.3827, -0.1358] | yes |
| Qwen2.5-14B | Mistral-7B | -0.2506 | [-0.3858, -0.1204] | yes |
| Qwen2.5-14B | Gemma-2-9B | 0.4290 | [0.3117, 0.5463] | yes |
| Llama-3.1-8B | Mistral-7B | 0.0117 | [-0.1358, 0.1543] | no |
| Llama-3.1-8B | Gemma-2-9B | 0.6913 | [0.5586, 0.8210] | yes |
| Mistral-7B | Gemma-2-9B | 0.6796 | [0.5556, 0.8025] | yes |

**trr_nontrivial**

| A | B | difference (A − B) | 95% CI | excludes 0 |
|---|---|---|---|---|
| Qwen2.5-14B | Llama-3.1-8B | 0.2079 | [0.1438, 0.2705] | yes |
| Qwen2.5-14B | Mistral-7B | 0.1462 | [0.0813, 0.2163] | yes |
| Qwen2.5-14B | Gemma-2-9B | -0.1255 | [-0.1869, -0.0632] | yes |
| Llama-3.1-8B | Mistral-7B | -0.0617 | [-0.1298, 0.0070] | no |
| Llama-3.1-8B | Gemma-2-9B | -0.3334 | [-0.4041, -0.2633] | yes |
| Mistral-7B | Gemma-2-9B | -0.2717 | [-0.3404, -0.2044] | yes |

Paired over identical artifact resamples. These are four specific open-weight models at fixed revisions on three synthetic formal predicate families, and are not a general ranking.


The judge ordering by translation floor — Gemma-2-9B, then Qwen2.5-14B, then
Mistral-7B and Llama-3.1-8B together — is not the Day-1 ordering by raw TCE, in
which Mistral-7B was best and Llama-3.1-8B worst. Raw localisation and
translation reachability are measuring different things: the first depends on
where the curve happens to sit, the second only on the ordering it contains.

These are four specific open-weight models at fixed revisions on three synthetic
formal predicate families. Nothing here is a general ranking of judge quality.

## 27. Cluster bootstrap

5000 replicates, seed 42, resampling artifacts within predicate family and carrying all nine thresholds of an artifact together. The global and family oracles are **refitted inside every replicate** — holding a truth-optimised shift fixed while resampling would understate the uncertainty of a quantity chosen from the data. OTCE needs no refitting: it is a property of a single curve and its boundary. Percentile intervals at 95%.

## 28. Limitations

- Three synthetic formal predicate families, four fixed open-weight judges, one prompt, bf16 inference, a two-label margin readout.
- **The oracle uses formal truth and is not deployable.** It is deliberately optimistic; that optimism is exactly why a surviving residual is meaningful, and it must not be read as achievable performance.
- Translation is only one class of shape-preserving transformations. A more general monotone transformation would move probabilities differently and could reach boundaries this class cannot. Testing one is a separate research question and was not done.
- The reachability condition is a strict inequality on stored float64 margins derived from bf16 inference. Exact ties never create a reachable crossing; their frequency is reported rather than smoothed away with a tolerance.
- Day 3 says nothing directly about natural-language rubrics, human alignment, clinical reliability or HealthBench.
- A low OTCE would mean only that a curve's ordering permits the correct crossing after arbitrary per-artifact translation — not that the judge is reliable.

## 29. Research decision

```text
PRIOR_EXPERIMENT_IMMUTABILITY = PASS
DAY3_DATASET                  = PASS
ORACLE_IMPLEMENTATION         = PASS
ORACLE_NESTING                = PASS
MODEL PANEL                   = COMPLETE (4/4)
DAY-3 ANALYSIS                = COMPLETE
```


Day 3 answers its question in both directions, and the two answers belong
together.

Most of the localisation error FormalCRRC measures is compatible with
heterogeneous curve location: an oracle translation chosen per artifact removes
between 61% and 77% of the raw mean TCE. Day 2's finding that a *single* global
intercept helps little is therefore not evidence that location is irrelevant —
it is evidence that location varies below the judge level, and below the family
level too.

But location is not sufficient. Between 35% and 65% of artifacts cannot be
localised exactly by any additive translation, between 8% and 31% cannot be
localised even within one level, and 40% to 73% of nontrivial formal boundaries
are unreachable outright. For those curves the correct answer is not present in
the ordering, and no constant can put it there.

The strongest permitted statement is the exact one: under FormalCRRC's
additive-translation model, these curves possess a nonzero shape-imposed
localization floor, and the correct formal boundary is unreachable by
translation for 39.6% to 72.9% of nontrivial artifacts.

Reported as observed. No seed, dataset, model, revision, prompt, scoring rule,
decision boundary, inequality or oracle definition was changed after inference
began, and no stronger transformation class was substituted when the residual
proved nonzero.

**No Day-4 experiment has been started.** Any next experiment requires a separate research decision and a new preregistration.

## 30. Reproducibility and integrity summary

| Item | SHA-256 |
|---|---|
| bootstrap results | `6ba6885a73df2064161fbca7fc6cc9389e9565e26e7dd92b8fbbbae1106944c2` |
| day3 novelty boundaries | `ee5b35004646b7aafaa39432cb43fc53a200a54c8313146ccf44948d8c4542b3` |
| day3 preregistration doc | `7d61c2c859ba99ca6e4e350e2252bd531a76d8f157121772021392f343bfdd24` |
| day3 rationale | `e18c67b003c71913170b8b4deeec9f69afb8b805948430721f866d0cdcb2a624` |
| metrics by artifact | `2879a3cdd2374f7d2ef654b41a7dc38836746e71be704cbe4a0c759e4f7f034a` |
| model provenance | `92bd497304986aa25ee1fb71890dd379c13f31c22e33a7d44db7d19b158bfad3` |
| oracle artifact | `374cfb6874e64a1e24e59b7fb8034ba979f1ce837dc708f47d65259ddb0a82d9` |
| oracle family | `e67b968132137da52b8205a1ebcb88cdb86b9fecfb31f1165a6bf98fa9b06391` |
| oracle global | `403ef0645f90f63bba18ce92e7f6287131a152ea858fa6221149930c1bb62419` |
| preregistration | `ab2f028e3dcd1ef462fcefab17365e18fbc680349f24b8e35f90c9fb6d33448e` |
| preregistration checksum | `6d76d89fc449af24122171b15bb71a33cdbde79fce1d15710625ca9d3d58ef85` |
| prior experiments manifest | `c090f3ff881d7190c54305d4aa07c4b294c23d993d5ea75bb7d409af14a8f1bb` |
| prompt manifest | `b348872573347fdd14ab2af7c080294052798a16977cf41c0ea8eb6243e35850` |
| reachable crossings | `197bc132326694db39acc56eb8440c1c83146018775f57ad4853d8715443a974` |
| summary | `ae04ae340a5739dafdf8e76b232e445b3506789b9c9b24702bf61374f9550e29` |
| test dataset | `2160b662fa527498c6bd245e173f0ead9030a7d69633869233b76e5184647a34` |
| test manifest | `ec5a1408c6acba75daf9e8c84680c099262aa68f106dd2803437e54482837c0b` |
| raw scores — Qwen2.5-14B | `10420978b17f61d2d6717d4ba1f2f7ab16ee4a445996bea3c2bfb7fc1630dbb6` |
| raw scores — Llama-3.1-8B | `d55212c8a22a5b0a00c30145876d41f1431be6d8ebb08fd5b1d817dd6016dffb` |
| raw scores — Mistral-7B | `0c37b53d0f3daab70ec5e06bff6ffa03c1c87277745bbf63f3c5775de53fdd95` |
| raw scores — Gemma-2-9B | `62f5a7f571f6444b509c37b7a2a41b768b9f2d77a4b9db20c1e9438cf6adc59a` |
| figures (combined, 6 files) | `ec464b55dc5e93d5138770919f33c4b327e2f48a9ade7d96851786baafa71ad1` |
| analysis source tree | `e17bb668b28d47707c4d7c21fb9ec1bf7e352132519c5cbc25ee68fa12118908` |

Day-3 preregistration frozen 2026-09-07T19:12:29+00:00, SHA-256 `ab2f028e3dcd1ef462fcefab17365e18fbc680349f24b8e35f90c9fb6d33448e`, amendments: 0. Git commit at integrity check: `6afb4b38c72369e16b1c30050a99e577c26d2755` (clean = False).

```text
No prior scientific outcome modified.
No human labels used.
No human annotation performed.
No semantic rubric generation performed.
No model calibration proposed for deployment.
No curve shape modified.
No outcome-driven tuning performed.
No Day-4 experiment started.
```
