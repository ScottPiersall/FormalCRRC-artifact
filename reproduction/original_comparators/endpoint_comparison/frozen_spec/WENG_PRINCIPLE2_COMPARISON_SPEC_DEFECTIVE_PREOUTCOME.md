# FormalCRRC post-study frozen-data comparison: Weng et al. Principle 2

**Status:** FROZEN BEFORE COMPUTING ANY WENG-STYLE COMPARISON OUTCOME  
**Freeze time (UTC):** 2026-09-30T03:08:36Z  
**New model inference:** none  
**Source experiment:** FormalCRRC Analysis 3 frozen TEST partition (historical repository path , seed 45)  
**Judges:** Qwen2.5-14B-Instruct, Llama-3.1-8B-Instruct, Mistral-7B-Instruct-v0.3, Gemma-2-9B-it  
**Unit of analysis:** artifact (324 per judge; nine thresholds per artifact)  

## 1. Purpose and scope

This is a post-study comparative analysis, not a new preregistered experiment. It instantiates only the **rubric-threshold invariance / strict-to-lenient component (Principle 2)** of Weng, Feng, and Xie (2026), *Beyond Accuracy: Policy Invariance as a Reliability Test for LLM Safety Judges*, on existing frozen FormalCRRC curves. It does **not** compute or claim to reproduce Weng et al.'s full Policy Invariance Score (PIS), because FormalCRRC does not contain their certified-equivalent rewrite and ambiguity-annotation components.

Weng Principle 2 evaluates whether verdict changes under a meaningful strict-to-lenient policy shift are directional, with the expected safety-domain transition Unsafe -> Safe, and reports the overall flip rate broken down by direction. We map this structure to FormalCRRC's semantics without changing the underlying scores.

## 2. Fixed endpoint mapping

FormalCRRC strictness increases with  from 0 to 8. The comparison uses the two endpoints only:

- **Strict condition:** 
- **Lenient condition:** 
- **Met:** margin >= 0
- **Not met:** margin < 0
- **Expected strict-to-lenient direction:** Not met -> Met
- **Unexpected direction:** Met -> Not met
- **No flip:** same binary verdict at both endpoints

No alternative endpoint pair will be tested as a primary comparison after outcomes are computed.

## 3. Truth-aware FormalCRRC endpoint classes

By construction, the Analysis-3 partition has true first-fail boundary  in {1,...,9}.

- **Transition-required artifacts:** . Their formal endpoint pattern is strict=Not met, lenient=Met.
- **No-transition artifacts:** . Their formal endpoint pattern is strict=Met, lenient=Met.

This exact truth information is an advantage of FormalCRRC and is reported separately from the Weng-style judge-behavior quantities.

## 4. Primary Weng-style quantities

For each judge, over all 324 artifacts:

1. **Endpoint flip rate**: fraction whose strict and lenient binary verdicts differ.
2. **Expected-direction flip count/rate**: strict=Not met and lenient=Met.
3. **Unexpected-direction flip count/rate**: strict=Met and lenient=Not met.
4. **Directional ratio R_dir**: expected-direction flips / all endpoint flips. If a judge has zero flips, R_dir is reported undefined rather than assigned a value.

These are described as a FormalCRRC instantiation of Weng et al.'s Principle-2 structure, not as their full PIS.

## 5. Primary truth-aware quantities

For each judge:

1. **Transition sensitivity**: among the 288 transition-required artifacts, fraction showing the expected strict-to-lenient endpoint transition.
2. **Missed-transition rate**: among the same 288, fraction with no endpoint flip.
3. **Reverse-transition rate**: among the same 288, fraction showing the unexpected endpoint transition.
4. **Spurious-flip rate**: among the 36 no-transition artifacts, fraction showing any endpoint flip.

## 6. Primary incremental-value comparison with FormalCRRC reachability

The central comparison is artifact-level and restricted to the 288 nontrivial boundaries ():

- **Endpoint-positive but unreachable:** fraction of artifacts with the expected strict-to-lenient endpoint transition for which FormalCRRC translation reachability .
- **Unreachable despite endpoint-positive:** same numerator divided by the number of endpoint-positive artifacts.
- **Endpoint-positive among unreachable:** same numerator divided by all  artifacts.

These quantities test whether a coarse two-policy directional check can look correct while the exact formal boundary is absent from the margin ordering. They are the primary evidence for incremental measurement information. They will not be described as proving that one framework is universally superior.

## 7. Secondary comparisons

The following are secondary/descriptive:

- Mean and median TCE within endpoint-positive versus non-endpoint-positive nontrivial artifacts.
- Predicate-family stratification of the primary quantities.
- **Threshold-distance analysis:** for every ordered pair (s_strict, s_lenient) with s_strict > s_lenient, compute flip rate and directional ratio, then aggregate by distance Delta=s_strict-s_lenient in {1,...,8}. Each artifact contributes all pairs available at a distance. Because pairs within an artifact are dependent, uncertainty is clustered at the artifact level. This analysis is descriptive and does not redefine the primary s=8 versus s=0 comparison.

## 8. Uncertainty

Use 5,000 nonparametric bootstrap replicates at the artifact level, stratified by predicate family, resampling whole artifacts with all nine thresholds together. Report percentile 95% confidence intervals for proportions, conditional proportions, and mean TCE differences. Undefined conditional quantities in a bootstrap replicate (e.g., zero flips) are omitted for that estimand and the number of valid replicates is reported.

No multiplicity-adjusted null-hypothesis testing is planned. The analysis emphasizes paired descriptive effect sizes and confidence intervals.

## 9. Integrity and exclusions

- No model inference, prompt change, recalibration, margin tolerance, curve smoothing, artifact filtering, or outcome-dependent subsampling.
- Use the stored Analysis-3 margin convention and exact strict inequality already used by FormalCRRC: margin < 0 means Not met; margin >= 0 means Met.
- All 324 artifacts and all four original immediate-readout judges are included.
- Existing model scores are read only.
- Historical  path names are provenance identifiers and are not scientific chronology labels in manuscript prose.

## 10. Source artifact hashes



## 11. Interpretation boundary

The comparison may support statements such as: a coarse strict-to-lenient directional test and exact boundary localization/reachability measure different evaluator properties, and some artifacts can show the expected endpoint response while their exact formal boundary remains unreachable. It must not be presented as a reproduction of Weng et al.'s complete PIS, as a direct performance ranking against Weng et al.'s reported models, or as evidence that FormalCRRC is universally superior across domains.
