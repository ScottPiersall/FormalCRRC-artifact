# Day-1 errata

**Issued:** during the FormalCRRC Day-2 pre-inference audit
**Status:** prose correction only
**Underlying numeric artifacts changed:** none

`docs/RESULTS_DAY1.md` is **not rewritten**. Day-1 results stand exactly as they
were computed and reported. This document records one prose statement that is
stronger than the numbers it describes, and gives the corrected wording.

Machine-readable form: `artifacts/day2/day1_audit_findings.json`, key
`issue_a_boundary_curve_claim`.

---

## 1. The original statement

From `docs/RESULTS_DAY1.md`, section 1 (Executive summary):

> All four preregistered judges completed all 2916 rubric-response pairs with zero
> scoring failures, and all four responded to the threshold manipulation in the
> correct direction: **every boundary-aligned curve decreases with strictness**, and
> every judge has a negative mean within-artifact Spearman association.

The emphasised clause is the one at issue. The second clause — negative mean
within-artifact Spearman for every judge — is correct and is not affected.

## 2. The numerical contradiction

Checked step by step against the recorded curves in
`artifacts/day1/summary.json` (key `boundary_aligned_curve`), three of the four
boundary-aligned curves contain at least one step that *rises*:

| Judge | steps | rising steps | where | values | rise |
|---|---|---|---|---|---|
| Qwen2.5-14B | 16 | 2 | d = −9 → −8 | 0.5972 → 0.6860 | +0.0888 |
| | | | d = −8 → −7 | 0.6860 → 0.7404 | +0.0544 |
| Llama-3.1-8B | 16 | 1 | d = −9 → −8 | 0.2993 → 0.3425 | +0.0432 |
| Mistral-7B | 16 | 1 | d = +6 → +7 | 0.2579 → 0.3391 | +0.0812 |
| Gemma-2-9B | 16 | 0 | — | — | — |

Only Gemma-2-9B's curve is literally non-increasing at every step. The claim as
written is therefore false for three of the four judges.

## 3. What *is* true

Both weaker statements the sentence was reaching for hold without exception:

| Judge | net change, first d to last d | mean within-artifact Spearman ρ |
|---|---|---|
| Qwen2.5-14B | −0.5972 | −0.5197 |
| Llama-3.1-8B | −0.2769 | −0.2695 |
| Mistral-7B | −0.5845 | −0.2889 |
| Gemma-2-9B | −0.7832 | −0.7607 |

Every curve ends far below where it starts, and every judge's within-artifact
association between strictness and P(met) is negative.

## 4. Corrected wording

> All four preregistered judges completed all 2916 rubric-response pairs with zero
> scoring failures, and all four responded to the threshold manipulation in the
> correct direction overall: every boundary-aligned curve ends well below where it
> starts (net change −0.28 to −0.78), and every judge has a negative mean
> within-artifact Spearman association (−0.27 to −0.76). The aligned curves are
> not, however, monotone step by step: three of the four contain local increases,
> all of them in the sparsely populated tails.

The distinction the original sentence collapsed is between

* an **overall negative threshold association**, which holds for every judge, and
* a **literal step-by-step monotone decrease**, which holds only for Gemma-2-9B.

## 5. Why the tails rise

All four rising steps sit at the extremes of the signed-distance axis, and the
boundary-aligned curve averages a *different subset of artifacts* at each
distance. Because d = s − j* with s ∈ 0…8 and j* ∈ 1…9, only artifacts with
j* = 9 contribute at d = −9 (n = 36), artifacts with j* ∈ {8, 9} at d = −8
(n = 72), and so on. The composition of the average changes from point to point,
so a rise between adjacent tail points is not by itself evidence of a
within-artifact reversal. The counts are recorded alongside each step in the
findings file.

This explanation is offered for completeness. It does not rescue the original
sentence, which was a claim about the curves as plotted.

## 6. Scope of this correction

- No number in `artifacts/day1/` was recomputed or altered.
- No figure was regenerated.
- `docs/RESULTS_DAY1.md` retains its original text, including the incorrect
  clause, so the historical record stays intact.
- Day-1 conclusions are unaffected: the finding that all four judges track
  threshold direction while none localises the boundary well rests on the
  Spearman statistics, the TCE distributions and the net curve change, none of
  which depended on literal step-wise monotonicity.
- This errata is itself an input to the Day-2 readiness gate
  (`DAY1_ERRATA_STATUS = DOCUMENTED`).
