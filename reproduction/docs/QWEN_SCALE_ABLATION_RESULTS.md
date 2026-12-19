# FormalCRRC Qwen2.5 Same-Family Model-Scale Ablation — Results

**Prospectively frozen post-study same-family model-scale ablation.** Frozen before any FormalCRRC inference with Qwen2.5-7B or Qwen2.5-32B. Amendments: 1. This is not a rerun, extension or revision of the preregistered Day-1, Day-2 or Day-3 studies and must never be described as one.

| | |
|---|---|
| Status | **COMPLETE** |
| Preregistration frozen | `2026-10-11T14:55:19+00:00` |
| Preregistration SHA-256 | `e943462cf99b992cc742ce0a1572a9011593ebcbe8f9440020de7350f5130209` |
| Integrity audit | **PASS** |
| Amendment 001 | Primary endpoint, case status, revision checksum, provenance — created `2026-10-11T15:21:03+00:00`, before any 7B or 32B inference; `docs/QWEN_SCALE_ABLATION_AMENDMENT_001.md` |

## A. Experimental question

> Under the same immediate-readout FormalCRRC protocol, does increasing Qwen2.5 model scale improve rubric-threshold localization and recoverability?

The Qwen2.5-14B S3 results already existed, and had been inspected, before this study was designed. This document is therefore not a preregistration with respect to the 14B outcomes; it is prospective only with respect to the 7B and 32B outcomes and to every comparison involving them.

**Primary endpoint.** The primary scaling endpoint is nontrivial TRR: translation reachability of the true boundary over the 288 artifacts with j* <= 8. TCE, FSRR, E*, accuracy and MVR are supporting endpoints. All seven remain rows of the comparison table; 'primary metrics' in the original freeze names the rows of that table, not seven co-primary endpoints.

## B. What was held fixed

- frozen S3 (Day-3 TEST, seed 45) artifacts
- all nine rubric thresholds per artifact
- rubric text
- user prompt (frozen Day-1 template, single user message)
- answer labels A / B
- A = criterion met, B = criterion not met
- native chat template with generation prompt
- bfloat16 weights
- no quantization
- no LoRA or adapters
- no fine-tuning
- no calibration layer
- no prompt optimization
- no few-shot examples
- no chain-of-thought request
- no generated explanation
- no sampled verdict
- batch size 1, one forward pass per rubric condition
- frozen inference order (artifacts/day3/prompt_manifest.parquet)
- scoring rule and scoring implementation (formalcrrc.scoring)
- truth computation
- analysis code

Rendered prompts were byte-identical to the frozen 14B run's for all 2916 conditions in both new models, and the A/B continuation resolved to the same single-token rule.

## C. Exact model revisions

| Model | Revision | Parameters | License | Label tokens (A, B) | Chat template = 14B |
|---|---|---:|---|---|---|
| `Qwen/Qwen2.5-7B-Instruct` | `a09a35458c702b33eeacc393d103063234e8bc28` | 7,615,616,512 | apache-2.0 | [32], [33] | True |
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | — (not reloaded) | — | [32], [33] | reference |
| `Qwen/Qwen2.5-32B-Instruct` | `5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd` | 32,763,876,352 | apache-2.0 | [32], [33] | True |

## D. Completion status

| Model | Planned | Completed | Failed | Missing | Retried | Runtime (s) | Peak GPU (GiB) | Node | SLURM job |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Qwen2.5-7B | 2916 | 2916 | 0 | 0 | 0 | 104.18 | 14.354 | <COMPUTE_NODE> | 898739 |
| Qwen2.5-14B | 2916 | 2916 | 0 | 0 | 0 | 161.42 | — | <COMPUTE_NODE> | 797710 |
| Qwen2.5-32B | 2916 | 2916 | 0 | 0 | 0 | 307.38 | 61.209 | <COMPUTE_NODE> | 898740 |

The 14B row is the existing frozen S3 run; it was not rerun.

- Qwen2.5-7B: NVIDIA H100 PCIe, CUDA 13.0, torch 2.13.0, transformers 5.16.1, tokenizers 0.23.2, bfloat16, quantization none, batch size 1.
- Qwen2.5-32B: NVIDIA H100 PCIe, CUDA 13.0, torch 2.13.0, transformers 5.16.1, tokenizers 0.23.2, bfloat16, quantization none, batch size 1.

## E. Primary metric table

| Metric | Qwen2.5-7B | Qwen2.5-14B | Qwen2.5-32B | Trend |
|---|---:|---:|---:|---|
| Accuracy | 64.71% [62.38, 67.04]% | 76.78% [74.83, 78.67]% | 84.53% [82.82, 86.25]% | monotonic improvement |
| TCE | 4.083 [3.812, 4.361] | 3.373 [3.123, 3.627] | 1.417 [1.259, 1.574] | monotonic improvement |
| TRR | 0.6319 [0.5780, 0.6844] | 0.4792 [0.4311, 0.5286] | 0.7812 [0.7349, 0.8246] | not monotonic |
| FSRR | 0.5868 [0.5329, 0.6424] | 0.4722 [0.4239, 0.5223] | 0.7535 [0.7059, 0.7979] | not monotonic |
| Oracle errors E* | 0.538 [0.456, 0.624] | 0.698 [0.619, 0.778] | 0.354 [0.284, 0.427] | not monotonic |
| MVR (δ=.05) | 0.0590 [0.0509, 0.0679] | 0.0583 [0.0505, 0.0667] | 0.0077 [0.0039, 0.0120] | monotonic improvement |
| MVR (δ=0) | 0.2581 [0.2407, 0.2762] | 0.3079 [0.2901, 0.3260] | 0.2847 [0.2677, 0.3029] | not monotonic |

Brackets are paired artifact-clustered bootstrap 95% intervals (5000 replicates, seed 42, stratified by family). TRR, FSRR and E* average over the 288 nontrivial artifacts; the other rows over all 324. The 14B column is recomputed from the frozen S3 margins. Accuracy, TCE and TRR for 14B reproduce the frozen Day-3 report. FSRR (136/288) and E* are confirmed by the author against the manuscript definitions. The S3 MVR values are newly recomputed S3 reference values: the manuscript reports Day-1 MVR, not S3 MVR.

Exact counts:

| Metric | Qwen2.5-7B | Qwen2.5-14B | Qwen2.5-32B |
|---|---:|---:|---:|
| Accuracy | 1887/2916 | 2239/2916 | 2465/2916 |
| TRR | 182/288 | 138/288 | 225/288 |
| FSRR | 169/288 | 136/288 | 217/288 |
| Oracle errors E* | 155/288 | 201/288 | 102/288 |

### Secondary (descriptive)

| Metric | Qwen2.5-7B | Qwen2.5-14B | Qwen2.5-32B |
|---|---:|---:|---:|
| Oracle errors E* (all 324) | 0.478 [0.404, 0.556] | 0.620 [0.546, 0.694] | 0.315 [0.253, 0.380] |
| OTCE | 0.574 [0.472, 0.676] | 0.886 [0.778, 0.997] | 0.225 [0.176, 0.278] |
| Reachable-set size RC | 5.880 [5.667, 6.093] | 4.963 [4.781, 5.148] | 6.216 [6.000, 6.420] |
| Exact-boundary rate | 0.0741 [0.0494, 0.1019] | 0.1852 [0.1451, 0.2253] | 0.4414 [0.3889, 0.4907] |
| Brier | 0.3402 [0.3180, 0.3628] | 0.2268 [0.2085, 0.2460] | 0.1516 [0.1347, 0.1685] |

## F. Paired effects against 14B

Each difference is (new model − 14B) on the same artifacts.

| Metric | 7B − 14B | 95% CI | 32B − 14B | 95% CI |
|---|---:|---|---:|---|
| Δ TCE | +0.710 | [+0.423, +1.000] | -1.957 | [-2.188, -1.734] |
| Δ Accuracy | -12.07 pp | [-14.81, -9.36] pp | +7.75 pp | [+6.28, +9.26] pp |
| Δ TRR | +0.1528 | [+0.0961, +0.2098] | +0.3021 | [+0.2457, +0.3571] |
| Δ FSRR | +0.1146 | [+0.0594, +0.1701] | +0.2812 | [+0.2269, +0.3357] |
| Δ Oracle errors E* | -0.160 | [-0.248, -0.073] | -0.344 | [-0.425, -0.262] |
| Δ MVR (δ=.05) *(secondary)* | +0.0008 | [-0.0104, +0.0123] | -0.0505 | [-0.0590, -0.0424] |
| Δ MVR (δ=0) *(secondary)* | -0.0498 | [-0.0683, -0.0305] | -0.0231 | [-0.0428, -0.0039] |
| Δ Oracle errors E* (all 324) *(secondary)* | -0.142 | [-0.222, -0.065] | -0.306 | [-0.377, -0.231] |
| Δ OTCE *(secondary)* | -0.312 | [-0.429, -0.194] | -0.660 | [-0.775, -0.552] |
| Δ Reachable-set size RC *(secondary)* | +0.917 | [+0.722, +1.105] | +1.253 | [+1.071, +1.435] |
| Δ Exact-boundary rate *(secondary)* | -0.1111 | [-0.1543, -0.0679] | +0.2562 | [+0.2099, +0.3025] |
| Δ Brier *(secondary)* | +0.1134 | [+0.0877, +0.1394] | -0.0753 | [-0.0902, -0.0606] |

Secondary contrast, 32B − 7B: Δ TCE -2.667 [-2.988, -2.346]; Δ Accuracy +19.82 pp [+17.01, +22.70] pp; Δ TRR +0.1493 [+0.0859, +0.2105]; Δ FSRR +0.1667 [+0.1028, +0.2284]; Δ Oracle errors E* -0.184 [-0.272, -0.090].

### Paired binary outcomes (288 nontrivial artifacts)

Exact two-sided McNemar (binomial on discordant pairs) for the binary artifact-level outcomes TR and FS over the 288 nontrivial artifacts, for 7B versus 14B and 32B versus 14B: four tests in one family, Holm-corrected at family-wise alpha = 0.05. Paired gain/loss counts are reported alongside. Confidence intervals and paired effect estimates are the primary evidence; these four p-values are supplementary.

| Comparison | Outcome | Gains | Losses | Exact p | Holm p |
|---|---|---:|---:|---:|---:|
| Qwen2.5-7B vs Qwen2.5-14B | TR | 67 | 23 | 3.795e-06 | 7.59e-06 |
| Qwen2.5-7B vs Qwen2.5-14B | FS | 56 | 23 | 0.0002636 | 0.0002636 |
| Qwen2.5-32B vs Qwen2.5-14B | TR | 96 | 9 | 1.631e-19 | 6.525e-19 |
| Qwen2.5-32B vs Qwen2.5-14B | FS | 89 | 8 | 2e-18 | 5.999e-18 |

A gain is an artifact where the new model has the property and 14B does not; a loss is the reverse.

## G. Scale trend across the three checkpoints

For each primary metric the three point estimates are compared in ladder order 7B, 14B, 32B. 'monotonic improvement' when they are weakly ordered in the beneficial direction (lower-is-better: 7B >= 14B >= 32B; higher-is-better: 7B <= 14B <= 32B) and not all equal; 'monotonic decline' when weakly ordered in the adverse direction and not all equal; 'flat' when all three are equal; otherwise 'not monotonic'. Each label is accompanied by whether the two adjacent paired 95% intervals exclude zero.

| Metric | Qwen2.5-7B | Qwen2.5-14B | Qwen2.5-32B | Label | 7B→14B CI excludes 0 | 14B→32B CI excludes 0 |
|---|---:|---:|---:|---|---|---|
| Accuracy | 64.71% | 76.78% | 84.53% | monotonic improvement | True | True |
| TCE | 4.083 | 3.373 | 1.417 | monotonic improvement | True | True |
| TRR | 0.6319 | 0.4792 | 0.7812 | not monotonic | True | True |
| FSRR | 0.5868 | 0.4722 | 0.7535 | not monotonic | True | True |
| Oracle errors E* | 0.538 | 0.698 | 0.354 | not monotonic | True | True |
| MVR (δ=.05) | 0.0590 | 0.0583 | 0.0077 | monotonic improvement | False | True |
| MVR (δ=0) | 0.2581 | 0.3079 | 0.2847 | not monotonic | True | True |

- No regression is fitted and no parameter-scaling law is claimed from three model sizes.
- Monotonicity across three checkpoints is not described as proof that parameter count causes the change.

## H. Family-level heterogeneity

| Family | Metric | Qwen2.5-7B | Qwen2.5-14B | Qwen2.5-32B | 7B − 14B [95% CI] | 32B − 14B [95% CI] | Trend |
|---|---|---:|---:|---:|---|---|---|
| Coverage | TCE | 4.491 | 4.889 | 0.509 | -0.398 [-0.815, -0.056] | -4.380 [-4.852, -3.898] | not monotonic |
| Coverage | TRR | 0.4479 | 0.3438 | 0.8958 | +0.1042 [+0.0102, +0.2000] | +0.5521 [+0.4516, +0.6500] | not monotonic |
| Coverage | FSRR | 0.4479 | 0.3438 | 0.8958 | +0.1042 [+0.0102, +0.2000] | +0.5521 [+0.4516, +0.6500] | not monotonic |
| Coverage | Accuracy | 75.93% | 82.92% | 94.34% | -7.00 pp [-9.57, -4.53] pp | +11.42 pp [+9.47, +13.37] pp | monotonic improvement |
| Maximum violations | TCE | 5.000 | 3.713 | 3.037 | +1.287 [+0.722, +1.889] | -0.676 [-1.139, -0.269] | monotonic improvement |
| Maximum violations | TRR | 0.6667 | 0.2500 | 0.5729 | +0.4167 [+0.3043, +0.5269] | +0.3229 [+0.2121, +0.4300] | not monotonic |
| Maximum violations | FSRR | 0.5521 | 0.2500 | 0.4896 | +0.3021 [+0.1959, +0.4086] | +0.2396 [+0.1368, +0.3434] | not monotonic |
| Maximum violations | Accuracy | 46.91% | 64.61% | 66.98% | -17.70 pp [-23.77, -12.04] pp | +2.37 pp [-0.72, +5.66] pp | monotonic improvement |
| Numeric tolerance | TCE | 2.759 | 1.519 | 0.704 | +1.241 [+0.769, +1.759] | -0.815 [-1.056, -0.583] | monotonic improvement |
| Numeric tolerance | TRR | 0.7812 | 0.8438 | 0.8750 | -0.0625 [-0.1489, +0.0215] | +0.0312 [-0.0412, +0.1064] | monotonic improvement |
| Numeric tolerance | FSRR | 0.7604 | 0.8229 | 0.8750 | -0.0625 [-0.1485, +0.0213] | +0.0521 [-0.0204, +0.1277] | monotonic improvement |
| Numeric tolerance | Accuracy | 71.30% | 82.82% | 92.28% | -11.52 pp [-16.67, -6.69] pp | +9.47 pp [+6.89, +12.14] pp | monotonic improvement |

TCE, TRR, FSRR and accuracy are reported separately for coverage, max_violation and numeric_tolerance for every model, with paired differences against 14B. Family results are secondary and descriptive; opposing family effects are reported, not averaged away.

## I. Prespecified interpretation

Cases A-D are non-exclusive descriptive interpretation flags. Any number of them, including none, may hold at once. They are not hypothesis-test categories, and the numeric conditions attached to them (0.10 unreachable, 0.95 TRR) are labelling conventions for this report, not universal reliability thresholds. In Case B, 'both adjacent paired 95% intervals' means the paired bootstrap intervals for Delta_7_to_14 and Delta_14_to_32.

| Scale step | Definition | Estimate | 95% CI | Excludes 0 |
|---|---|---:|---|---|
| Delta_7_to_14 | TRR_14B - TRR_7B | -0.1528 | [-0.2098, -0.0961] | True |
| Delta_14_to_32 | TRR_32B - TRR_14B | +0.3021 | [+0.2457, +0.3571] | True |

| Case | Condition | Holds |
|---|---|---|
| A | 32B unreachable fraction (1 - TRR) >= 0.10 over the 288 nontrivial artifacts | **True** |
| B | TRR strictly increases 7B < 14B < 32B and both adjacent paired 95% intervals (14B - 7B and 32B - 14B) exclude zero | **False** |
| C | 32B TRR >= 0.95 | **False** |
| D | the TRR trend label is 'not monotonic' | **True** |

- **Case A.** The FormalCRRC phenomenon is not confined to the 7B-14B capability regime, although this experiment does not establish behavior for proprietary frontier models.
- **Case D.** Parameter scale alone does not explain threshold reliability under this protocol.

TRR trend label: **not monotonic**.

This is a same-family model-scale comparison under a common evaluation protocol. The checkpoints differ in scale and potentially in training dynamics. The report does not claim:

- larger models solve FormalCRRC universally
- frontier models are immune
- parameter count causes recoverability
- reasoning is the causal mechanism
- Qwen2.5-32B represents current frontier capability
- this is a frontier-model experiment
- a parameter-scaling law holds

## J. Limitations

- Three checkpoints from one model family. No scaling law is fitted or implied, and nothing here speaks to other families or to proprietary frontier models.
- The checkpoints differ in parameter count and may differ in training dynamics; scale is a label for the checkpoint, not an isolated cause.
- One protocol: immediate next-token A/B readout. The reason-then-score ablation showed the readout protocol itself moves these metrics, so these results do not transfer to reasoning protocols.
- One synthetic panel (S3) with three predicate families; intervals reflect variation across its 324 artifacts.
- The 14B rung was observed before this study was designed. The study is prospective only for 7B, 32B and the comparisons involving them.
- The operational thresholds attached to the interpretation cases (0.10 unreachable, 0.95 TRR) are labelling conventions fixed before inference, not inferential cut-offs.

## Manuscript-ready material (for author approval; manuscript not edited)

### 1. Results paragraph

> To test whether FormalCRRC failures are confined to smaller judges, we conducted a prospectively frozen post-study same-family scale ablation using Qwen2.5-7B, the existing Qwen2.5-14B condition, and Qwen2.5-32B on the identical S3 panel under the same immediate-readout protocol. True-boundary reachability (TRR) was 0.6319 (182/288), 0.4792 (138/288) and 0.7812 (225/288) for 7B, 14B and 32B respectively (paired change 7B to 14B: -0.1528 [-0.2098, -0.0961]; 14B to 32B: +0.3021 [+0.2457, +0.3571]); full-sequence recovery (FSRR) was 0.5868, 0.4722 and 0.7535; mean threshold crossing error was 4.083, 3.373 and 1.417; and pointwise accuracy was 64.71%, 76.78% and 84.53%. Across the three checkpoints the same-family scale trend was not monotonic for TRR, not monotonic for FSRR, monotonic improvement for TCE and monotonic improvement for accuracy. The FormalCRRC phenomenon is not confined to the 7B-14B capability regime, although this experiment does not establish behavior for proprietary frontier models. Parameter scale alone does not explain threshold reliability under this protocol. Intervals are paired artifact-clustered bootstrap 95% intervals.

### 2. Limitations sentence

> The scale ablation compares three checkpoints of a single open-weight family under one immediate-readout protocol; the checkpoints differ in scale and potentially in training dynamics, so the comparison does not identify parameter count as a causal mechanism, does not establish a scaling law, and does not characterise proprietary frontier models.

### 3. LaTeX table

`tables/qwen_scale_ablation.tex` (label `tab:qwen-scale-ablation`).

### 4. Recommended insertion location

No manuscript source exists in this repository, so the location is given by content: place the paragraph and table in the Results section immediately after the S3 (Day-3) translation-reachability results and alongside the other post-study robustness analyses (label-swap, reasoning anchor, reason-then-score ablation), since it reuses the S3 panel and the 14B S3 condition. Place the limitations sentence with the existing statement on model coverage.

---

*Generated by `scripts/write_results_qwen_scale.py` from `artifacts/qwen_scale_ablation/summary.json`, `artifacts/qwen_scale_ablation/run_manifest.json`, `artifacts/qwen_scale_ablation/model_revisions.json` and `artifacts/qwen_scale_ablation/integrity_report.json`. Every number above is read from a machine artifact.*
