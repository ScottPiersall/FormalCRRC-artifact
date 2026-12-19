# Post-study analytic baseline audit

> **These reference baselines were derived and added after completion of the
> three preregistered FormalCRRC studies. They do not modify any frozen
> experimental outcome and require no additional model inference.**

They are **post-study analytic reference baselines**: structural strategies that
exploit the known shape of the design, not preregistered endpoints, not learned
or calibrated models, and not competitive judge systems. They are not part of any
preregistration, and nothing below revises a Day-1, Day-2 or Day-3 result.

| | |
|---|---|
| Status | additive audit, post-study |
| Preregistered | **no** |
| Model inference performed | **none** |
| Randomness / bootstrap used | **none** — every value is a closed form |
| Frozen outcomes modified | **none** |
| Machine record | [`artifacts/poststudy_baselines/`](../artifacts/poststudy_baselines/) |
| Produced by | [`scripts/compute_reference_baselines.py`](../scripts/compute_reference_baselines.py) |
| Verified by | [`tests/test_poststudy_baselines.py`](../tests/test_poststudy_baselines.py) (267 tests) |

## 1. The question this answers

> How large is the observed TCE relative to trivial strategies that use no
> artifact-specific information?

FormalCRRC's true first-fail boundary is **exactly uniform** over
$j^* \in \{1,\dots,9\}$ — 36 artifacts at each value in every partition. A
distribution that is known exactly gives artifact-blind strategies exact
closed-form expectations, so their TCE and accuracy can be *derived* rather than
estimated. Nothing here is sampled, and nothing here carries an uncertainty
interval: an analytic constant does not have one.

## 2. The four reference strategies

All values are exact rationals, computed with `fractions.Fraction`.

| Reference strategy | $\hat j$ | TCE (exact) | TCE | Accuracy (exact) | Accuracy | Artifact input |
|---|---:|---:|---:|---:|---:|:--:|
| Fixed center / no input | 5 | $20/9$ | 2.222222 | $61/81$ | **75.3086%** | NO |
| Uniform random crossing | $U\{1..9\}$ | $80/27$ | 2.962963 expected | $163/243$ | **67.0782%** expected | NO |
| Always met / majority class | 9 | $4$ | 4.000000 | $5/9$ | **55.5556%** | NO |
| Always not met | 0 | $5$ | 5.000000 | $4/9$ | **44.4444%** | NO |

**A. Fixed center.** Always answer $\hat j = 5$:

$$E[TCE] = \frac{1}{9}\sum_{j=1}^{9}|5-j| = \frac{20}{9} = 2.222222\ldots$$

This is *design-aware*: it uses the known uniform boundary distribution, but it
never examines the artifact. It is verified to be the **unique** minimum-TCE
constant crossing over $\hat j \in \{0,\dots,9\}$ — the full profile is

| $\hat j$ | 0 | 1 | 2 | 3 | 4 | **5** | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| TCE | $5$ | $4$ | $29/9$ | $8/3$ | $7/3$ | $\mathbf{20/9}$ | $7/3$ | $8/3$ | $29/9$ | $4$ |

**B. Uniform random crossing.** Draw $\hat j \sim U\{1,\dots,9\}$ independently of
the artifact. Its expectation is exact, so it is **never** estimated by Monte
Carlo:

$$E[TCE] = \frac{1}{81}\sum_{j=1}^{9}\sum_{k=1}^{9}|j-k| = \frac{80}{27} = 2.962963\ldots$$

**C. Always met** ($\hat j = 9$) and **D. Always not met** ($\hat j = 0$). Because
the balanced grid holds more `met` rows than `not met` rows ($5/9$ against $4/9$),
**C is also the majority-class accuracy baseline**.

## 3. The step identity, and its scope

For a **step predictor** with crossing $\hat j$ against step labels with boundary
$j^*$, the two disagree on exactly the thresholds in
$[\min(\hat j, j^*),\, \max(\hat j, j^*))$. Hence

$$\text{row errors} = |\hat j - j^*|, \qquad accuracy = 1 - \frac{TCE}{9}.$$

Verified exhaustively for all 100 pairs $\hat j \in \{0..9\}$, $j^* \in \{1..9\}$,
and confirmed on all 2,916 rows of each frozen partition.

**This identity holds only for step predictors, and a judge is not one.** Nothing
constrains a judge's thresholded decisions to form a single step; empirically none
of them do. Every scored judge view in this repository has a non-zero gap between
its measured accuracy and the $1 - TCE/9$ that a step predictor with the same TCE
would show. That gap is the whole reason a judge can post high pointwise accuracy
while localizing the boundary poorly — the two numbers are simply not tied
together for non-step predictors.

## 4. Verification against the frozen partitions

Every partition was checked read-only. Formal labels and boundaries were
**independently recomputed** from `family`, `latent_level` and `strictness_index`
through the preregistered predicate definitions, and compared against the stored
values; nothing was written back.

| Partition | Artifacts | Rows | Boundary uniform | Labels recompute | Met rate | Baselines exact | Status |
|---|---:|---:|:--:|:--:|---:|:--:|:--:|
| Day 1 (seed 42) | 324 | 2916 | yes, 36 each | yes | $5/9$ | yes | **PASS** |
| Day-2 CAL (seed 43) | 324 | 2916 | yes, 36 each | yes | $5/9$ | yes | **PASS** |
| Day-2 TEST (seed 44) | 324 | 2916 | yes, 36 each | yes | $5/9$ | yes | **PASS** |
| Day-3 TEST (seed 45) | 324 | 2916 | yes, 36 each | yes | $5/9$ | yes | **PASS** |

Empirical TCE and accuracy matched the closed forms **exactly** (to $10^{-12}$) for
every baseline on every partition. The random-crossing baseline was evaluated as
an exact expectation over its whole support, not by drawing samples. No
discrepancy was found, so no analytic value had to be forced.

## 5. Day-1 reinterpretation

Frozen Day-1 values, re-verified against `artifacts/day1/metrics_by_artifact.parquet`:

| Judge | TCE | vs fixed center (2.222) | Accuracy | vs fixed center (75.31%) | vs majority class (55.56%) |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-14B | 3.543 | +1.321 | 76.03% | **+0.72 pp** | +20.47 pp |
| Llama-3.1-8B | 4.944 | +2.722 | 53.36% | −21.95 pp | **−2.19 pp** |
| Mistral-7B-v0.3 | 2.858 | +0.636 | 66.98% | −8.33 pp | +11.42 pp |
| Gemma-2-9B | 3.380 | +1.157 | 63.07% | −12.24 pp | +7.51 pp |

> All four raw judges localize the formal boundary **worse** than the
> artifact-independent fixed-center reference (TCE 2.222). Qwen's 76.03%
> row-level accuracy is only about **0.72 percentage points** above the 75.31%
> accuracy of a predictor that never inspects the artifact, while Qwen's TCE is
> substantially worse. Thus, in the balanced FormalCRRC threshold sweep,
> apparently strong pointwise accuracy does not by itself establish
> artifact-specific boundary-localization ability.

Two qualifications matter:

- **The fixed-center reference is not merely a majority-label classifier.** The
  majority-class baseline is only **55.56%**; fixed center reaches 75.31% because
  it exploits the known threshold-grid structure, not because `met` is the more
  common label. The 19.75-point gap between them is what design knowledge alone
  buys.
- **This is not a claim that accuracy is uninformative in general.** It is
  specific to the structured FormalCRRC threshold sweep, where the boundary
  distribution is known and balanced by construction. In that setting a single
  artifact-blind constant is a strong accuracy competitor, so accuracy above
  chance is weak evidence of boundary localization. Nothing here transfers to
  evaluation settings with a different or unknown label structure.

Separately, Llama's raw pointwise accuracy (53.36%) falls **below** even the
majority-class baseline.

## 6. Day-2 reinterpretation

Frozen Day-2 TEST values, re-verified against `artifacts/day2/metrics_by_artifact.parquet`:

| Judge | Raw TCE | Global TCE | Family TCE |
|---|---:|---:|---:|
| Qwen | 3.556 | 3.216 | 2.954 |
| Llama | 4.920 | 3.176 | 2.830 |
| Mistral | 2.867 | 3.077 | 2.284 |
| Gemma | 3.373 | 3.250 | **1.966** |

Against the references (fixed center 2.222; random crossing 2.963):

- All four **global-corrected** TCEs remain worse than the fixed-center baseline.
- All four global-corrected TCEs are also worse than the **uniform-random-crossing
  expectation** of 2.963.
- All four **family-corrected** TCEs beat the random-crossing expectation.
- Only **Gemma (1.966)** clearly beats the fixed-center no-input baseline;
  **Mistral (2.284)** is close but remains above it.

> Calibration can improve conventional classification and TCE while still failing
> to demonstrate artifact-specific boundary localization beyond a strong
> design-only reference.

The accuracy side moves further than the TCE side does. Under family calibration
Qwen reaches 80.18% and Gemma 79.08% — both above the fixed-center 75.31% — while
Mistral lands at 75.10%, essentially level with it, and Llama at 71.40%. Only
Gemma converts that into a TCE below the fixed-center reference. That divergence
is the step identity's scope condition doing visible work: accuracy and TCE are
free to move apart because the judges are not step predictors.

**A wording constraint.** These comparisons must not be reported as models being
"worse than random" without qualification. The precise statement is that their
TCE is worse than the expectation of a **uniform random crossing under the
FormalCRRC TCE metric** — a specific artifact-blind strategy on a specific
metric, not a general claim about chance performance.

## 7. Day-3 contextual comparison

**The Day-3 primary outcomes are unchanged.** The baselines are added for scale
only; they do not replace OTCE or TRR, which remain the scientifically relevant
location and order analysis.

Raw Day-3 TCE against the references:

| Judge | Raw TCE | vs fixed center (2.222) | vs random crossing (2.963) |
|---|---:|---:|---:|
| Qwen | 3.373 | above | above |
| Llama | 4.904 | above | above |
| Mistral | 2.938 | above | **slightly below** |
| Gemma | 3.361 | above | above |

All four remain above the fixed-center 2.222 reference. Mistral is slightly below
the 2.963 random-crossing expectation; the other three are above it.

For scale only, the Day-3 oracle bounds sit as follows relative to fixed center:

| Judge | Global oracle | Family oracle | Artifact oracle (OTCE) |
|---|---:|---:|---:|
| Qwen | 2.370 | 1.907 | 0.886 |
| Llama | 2.963 | 2.664 | 1.148 |
| Mistral | 2.534 | 2.241 | 1.136 |
| Gemma | 2.515 | 1.880 | 0.457 |

Even the **truth-optimised global** oracle leaves all four judges above the
artifact-blind fixed-center reference. Only at the family level do Qwen and Gemma
fall below it, and only the per-artifact oracle — which is a diagnostic lower
bound, not a deployable correction — puts all four clearly beneath it. This
sharpens rather than replaces the Day-3 reading: the residual that survives an
optimal shape-preserving translation is large compared with a strategy that reads
nothing at all.

*(Llama's global-oracle TCE is exactly $960/324 = 80/27$, numerically identical to
the random-crossing expectation. This is a coincidence of the arithmetic and
carries no interpretation.)*

## 8. Manuscript-facing interpretation

No manuscript source exists in this repository, so the manuscript-facing guidance
is recorded here rather than applied to a document. When a manuscript is written,
the reference baselines belong **in, or immediately adjacent to, every major TCE
table**:

| Reference strategy | TCE | Accuracy |
|---|---:|---:|
| Fixed center / no input | 2.222 | 75.31% |
| Uniform random crossing | 2.963 expected | 67.08% expected |
| Always met / majority class | 4.000 | 55.56% |
| Always not met | 5.000 | 44.44% |

Wording requirements carried forward:

- Describe them as **structural reference strategies**, never as competitive
  judge models, and never as preregistered endpoints.
- Report the random-crossing row as an **expectation**, and say so.
- Give no confidence interval for any of these values; they are exact constants.
- Qualify any "worse than random" phrasing as *random crossing under the
  FormalCRRC TCE metric*.
- Keep the accuracy conclusion scoped to the balanced FormalCRRC threshold sweep.

## 9. Integrity

This audit is strictly additive.

- No preregistration, raw model score, dataset, model revision, metric definition,
  crossing convention or design parameter was changed.
- No judge inference was run.
- No prior integrity manifest was modified. Prior hashes are *read* for
  verification only, from `artifacts/day3/prior_experiments_manifest.json`
  (77 Day-1/Day-2 files) and `artifacts/day3/integrity_manifest.json` (Day 3).
- New files are confined to `src/formalcrrc/baselines.py`,
  `scripts/compute_reference_baselines.py`,
  `tests/test_poststudy_baselines.py`, `artifacts/poststudy_baselines/` and this
  document. `baselines.py` is a new module: it is not pinned by any
  preregistration's analysis-code list, and it changes no existing hash.

A fingerprint was taken before any work began and re-verified afterwards:

| Set | Files | Result |
|---|---:|---|
| Frozen scientific record — `artifacts/day{1,2,3}/**`, `figures/day{1,2,3}/**`, all three preregistrations, all three results documents, the Day-1 errata / provenance / integrity addendum | 104 | **byte-identical**, combined SHA-256 `6fd0fb65…` |
| Engineering documentation — `docs/DEVLOG.md`, `README.md` | 2 | appended to, additively |

`docs/DEVLOG.md` and `README.md` are not part of the scientific record — the
devlog says so in its own header, and neither is pinned by any integrity
manifest. Each gained one new section describing this audit; no existing text was
altered. Every other file in the pre-work fingerprint is unchanged, and a
permanent test (`TestFrozenFilesUnchanged`) re-asserts the recorded Day-1/2/3
hashes on every future run.

## 10. Related documents

| | |
|---|---|
| [`RESULTS_DAY1.md`](RESULTS_DAY1.md) · [`RESULTS_DAY2.md`](RESULTS_DAY2.md) · [`RESULTS_DAY3.md`](RESULTS_DAY3.md) | The frozen scientific records — unchanged |
| [`PREREGISTRATION_DAY1.md`](PREREGISTRATION_DAY1.md) · [`PREREGISTRATION_DAY2.md`](PREREGISTRATION_DAY2.md) · [`PREREGISTRATION_DAY3.md`](PREREGISTRATION_DAY3.md) | The frozen protocols — unchanged |
| [`DEVLOG.md`](DEVLOG.md) | Engineering log |
