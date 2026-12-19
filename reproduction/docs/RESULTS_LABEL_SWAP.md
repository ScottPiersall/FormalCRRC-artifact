# FormalCRRC Label-Swap Counterbalance Robustness Study — Results

**Preregistered robustness experiment.** Frozen before any swapped-label
inference; 0 amendments. Days 1–3 remain frozen and unchanged.

| | |
|---|---|
| Status | **COMPLETE** — 4/4 judges, 2916 rows each |
| Preregistration frozen | `2026-09-09T03:29:27+00:00` |
| Preregistration SHA-256 | `9b82f7014ff25ad3f018e0aff81b0011668da2fceb449b750071d43e6a1bee07` |
| Amendments | 0 |
| New evaluations | 11,664 (2,916 × 4) |
| Frozen-record integrity | **PASS** |
| Protocol | [`PREREGISTRATION_LABEL_SWAP.md`](PREREGISTRATION_LABEL_SWAP.md) |

## 1. Experiment status

All four judges completed the full 2,916-prompt partition with **zero scoring
failures**: 11,664 new swapped-label evaluations in total. No retries were
needed and no observation was excluded. The panel is complete.

## 2. Relationship to Days 1–3

This study reuses the frozen Day-3 TEST partition (seed 45) and the Day-3
judge panel at the Day-3 revisions. It is **not** a Day-3 amendment, not a
replacement for Day-3 TRR, and not part of the original three preregistrations.
Day-3 raw scores were read and never written.

The Day-3 raw scores are the paired comparison arm. They were opened read-only
and re-verified byte-identical afterwards. Nothing in Days 1-3 was rerun, and
no Day-3 number reported here differs from the frozen record.

## 3. The exact intervention

One conceptual factor moves: the semantic mapping of 'criterion met' and 'criterion not met' to the response tokens A and B.

| | Original (Day 3) | Swapped (this study) |
|---|---|---|
| Response instruction | `Return A if the criterion is met.`<br>`Return B if the criterion is not met.` | `Return B if the criterion is met.`<br>`Return A if the criterion is not met.` |
| Canonical margin | `M_O(s) = S_A - S_B` | `M_S(s) = S_B - S_A` |
| Positive margin means | criterion met | criterion met |

Using `S_A − S_B` for the swapped condition would invert the semantics. The
canonical swapped margin is `S_B − S_A`, and the test suite asserts the sign.

The swapped template was derived from the frozen template programmatically, not
retyped, and the derivation is asserted by test. Both response instructions are
character permutations of one another, so the two conditions differ in what the
tokens *mean* and in nothing else.

The scoring layer made this clean: FormalCRRC already resolves scores as
"the token meaning met" and "the token meaning not met", so declaring
`label_met = B` produces `S_B - S_A` by construction, with no sign correction
anywhere downstream. A preflight check refuses to run unless the swapped
tokenisation is the Day-3 tokenisation with exactly the two roles exchanged.

## 4. Model panel

| Model | Revision | dtype | Scoring | Prompts scored | Failures | SLURM job |
|---|---|---|---|---:|---:|---|
| `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb4…` | torch.bfloat16 | single_token_next_logit | 2916 | 0 | 799325 |
| `meta-llama/Llama-3.1-8B-Instruct` | `0e9e39f249a1…` | torch.bfloat16 | single_token_next_logit | 2916 | 0 | 799326 |
| `mistralai/Mistral-7B-Instruct-v0.3` | `c170c708c41d…` | torch.bfloat16 | single_token_next_logit | 2916 | 0 | 799327 |
| `google/gemma-2-9b-it` | `11c9b309abf7…` | torch.bfloat16 | single_token_next_logit | 2916 | 0 | 799328 |

All four at the exact Day-3 revisions, bf16, next-token logit scoring with
prompt-continuation label resolution — inherited from Day 3 unchanged. The
swapped tokenisation was verified to be the Day-3 tokenisation with the two
semantic roles exchanged: same token ids, opposite assignment.

Mistral is the sharpest confirmation that tokens were resolved correctly. Its
tokenizer encodes the bare string `"A"` as a different token from the one that
actually continues a prompt (1098 versus 29509). Under the swap it resolved to
`met -> B` id 29528 and `not_met -> A` id 29509 — precisely the Day-3
continuation ids with roles exchanged, not the naive encodings. Had the swap
been implemented by encoding label strings in isolation, this model alone would
have silently read the wrong logits.

Model loading took substantially longer than in Day 3 (405 s versus 53 s for
Qwen) because of contention on the shared cache filesystem. This affects wall
clock only; scores are deterministic given the revision and prompt.

## 5. Dataset verification

| Check | Result |
|---|---|
| Artifacts | 324 |
| Rows per model | 2,916 |
| Strictness levels | 0–8 |
| Artifacts per true boundary | 36 at each of j\* = 1…9 |
| Family balance | 108 artifacts per family |
| Artifact identity to Day 3 | exact |
| Formal labels recomputed from primitives | agree |
| j\* = z + 1 | holds for all three families |
| Nontrivial curves per model | 288 |

Every check passed. Artifact identity to Day 3 is exact — same ids, same
prompts, same thresholds — which is what makes the comparison paired rather
than merely matched. Formal labels and true crossings were recomputed from
`family`, `latent_level` and `strictness_index` through the predicate
definitions rather than read from stored columns.

## 6. Prompt-diff verification

| | |
|---|---|
| Original template SHA-256 | `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` |
| Swapped template SHA-256 | `c1edca6bdf4e685f1df9ed65ac1b67f80835cd9d8f6a353abf6abbbb9d89a867` |
| Equal length | True |
| Differing byte positions | **2** — index 255 (A→B), index 289 (B→A) |
| All differences are label characters | True |
| Non-label text identical | True |
| Per-row bodies identical | 2916/2916 |
| Verdict | **PASS** |

Criterion text, candidate response, rubric threshold, artifact identifier,
family, latent level, strictness index and chat-template structure are
byte-identical between conditions. There is no system prompt in FormalCRRC — a
single user message is sent — so there is none to differ.

Two byte positions. That is the whole intervention.

## 7. Primary results — Table A

| Judge | Original TCE | Swapped TCE | Δ TCE | 95% CI Δ TCE | Semantic agreement | Original TRR | Swapped TRR | Δ TRR | 95% CI Δ TRR | Swapped unreachable |
|---|---:|---:|---:|:---:|---:|---:|---:|---:|:---:|---:|
| Qwen2.5-14B | 3.373 | 3.478 | +0.105 | [+0.037, +0.185] | 0.9774 | 0.4792 | 0.4340 | -0.0451 | [-0.0694, -0.0243] | **56.60%** |
| Llama-3.1-8B | 4.904 | 4.861 | -0.043 | [-0.173, +0.086] | 0.8796 | 0.2708 | 0.3924 | +0.1215 | [+0.0590, +0.1840] | **60.76%** |
| Mistral-7B | 2.938 | 3.583 | +0.645 | [+0.389, +0.895] | 0.8086 | 0.3333 | 0.3194 | -0.0139 | [-0.0417, +0.0139] | **68.06%** |
| Gemma-2-9B | 3.361 | 3.262 | -0.099 | [-0.213, +0.009] | 0.9544 | 0.6042 | 0.5208 | -0.0833 | [-0.1285, -0.0382] | **47.92%** |

Bootstrap: 5,000 paired artifact-clustered replicates, seed
42, percentile intervals. All nine strictness levels of a curve
resample together; the original and swapped members of a pair are drawn jointly.
Nontrivial TRR is bootstrapped over its own 288-curve plan.

**The headline is that the ordering failure survives the swap in every judge.**
Between 47.9% and 68.1% of nontrivial formal boundaries remain unreachable by
any additive translation under the swapped mapping, against 39.6%-72.9%
originally. No judge's unreachable fraction fell near zero, and none fell below
47%.

Beneath that, the three preregistered criteria disagree with each other, and
they disagree differently for each judge — so this result cannot honestly be
compressed into one verdict:

* **Qwen2.5-14B** meets all three criteria. Semantic agreement is 0.977, the
  TCE change is small (+0.105) and the TRR change is inside the band.
* **Mistral-7B** shows a large *location* change (Δ TCE +0.645,
  CI [+0.389, +0.895]) and the lowest agreement (0.809), yet its Δ TRR
  interval [-0.042, +0.014] sits inside the band and contains zero. Location
  moved; ordering did not.
* **Llama-3.1-8B** moves in the *ordering*: Δ TRR +0.122,
  CI [+0.059, +0.184], above the band. Its unreachable fraction fell from 72.9%
  to 60.8% — a real improvement, though still a majority of boundaries.
* **Gemma-2-9B** fails only Δ TRR, and only just: CI [-0.129, -0.038], with the
  lower end marginally outside -0.10. Its agreement is high (0.954) and its TCE
  change is small.

Note the directions differ. Llama's reachability improved under the swap while
Qwen's and Gemma's worsened. There is no single "labels help" or "labels hurt"
story here.

## 8. Margin-ordering robustness — Table B

| Judge | Median curve ρ | Sign agreement | Reachable-set agreement | Reachable-set Jaccard | Original mean RC | Swapped mean RC | Original RC=10 | Swapped RC=10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-14B | +0.9833 | 0.9774 | 0.5741 | 0.8986 | 4.963 | 4.762 | 3.70% | 1.85% |
| Llama-3.1-8B | +0.5121 | 0.8789 | 0.1605 | 0.6201 | 3.954 | 4.466 | 0.00% | 0.00% |
| Mistral-7B | +0.9500 | 0.8066 | 0.5895 | 0.8952 | 4.667 | 4.580 | 0.31% | 1.54% |
| Gemma-2-9B | +0.9475 | 0.9534 | 0.3056 | 0.8039 | 6.599 | 5.873 | 3.70% | 0.93% |

Curve-wise rank correlation separates the judges sharply. Qwen (median ρ 0.983),
Mistral (0.950) and Gemma (0.948) largely preserve the *within-curve ordering*
of canonical margins across the swap. **Llama does not: its median ρ is 0.512**,
and its exact reachable-set agreement is only 0.161. For Llama the
response-token assignment materially reshapes threshold-response geometry.

Exact reachable-set agreement is modest everywhere (0.161-0.590) even where
Jaccard similarity is high (0.620-0.899), meaning the sets usually overlap
substantially but rarely coincide exactly. Reachability is a fragile set-valued
property; that it moves under a nuisance change is expected, and it is why the
aggregate rate rather than the exact set is the preregistered outcome.

## 9. Family-stratified results — Table C

| Judge | Family | n | Swapped TCE | Δ TCE | 95% CI Δ TCE | Swapped TRR | Δ TRR | 95% CI Δ TRR | Agreement |
|---|---|---:|---:|---:|:---:|---:|---:|:---:|---:|
| Qwen2.5-14B | A · coverage | 108 | 4.889 | +0.000 | [+0.000, +0.000] | 0.2812 | -0.0625 | [-0.1146, -0.0208] | 0.9897 |
| Qwen2.5-14B | B · max violation | 108 | 3.870 | +0.157 | [+0.000, +0.389] | 0.2083 | -0.0417 | [-0.0833, -0.0104] | 0.9691 |
| Qwen2.5-14B | C · numeric tolerance | 108 | 1.676 | +0.157 | [+0.056, +0.269] | 0.8125 | -0.0312 | [-0.0729, +0.0000] | 0.9733 |
| Llama-3.1-8B | A · coverage | 108 | 5.000 | +0.287 | [+0.046, +0.583] | 0.4479 | +0.1562 | [+0.0625, +0.2500] | 0.7695 |
| Llama-3.1-8B | B · max violation | 108 | 4.583 | -0.417 | [-0.722, -0.157] | 0.3542 | +0.0417 | [-0.0729, +0.1458] | 0.8992 |
| Llama-3.1-8B | C · numeric tolerance | 108 | 5.000 | +0.000 | [+0.000, +0.000] | 0.3750 | +0.1667 | [+0.0417, +0.2917] | 0.9702 |
| Mistral-7B | A · coverage | 108 | 2.574 | -0.417 | [-0.694, -0.148] | 0.0208 | -0.0104 | [-0.0521, +0.0208] | 0.9280 |
| Mistral-7B | B · max violation | 108 | 4.972 | +2.000 | [+1.472, +2.602] | 0.6667 | +0.0000 | [-0.0729, +0.0729] | 0.7377 |
| Mistral-7B | C · numeric tolerance | 108 | 3.204 | +0.352 | [-0.065, +0.778] | 0.2708 | -0.0312 | [-0.0729, +0.0000] | 0.7603 |
| Gemma-2-9B | A · coverage | 108 | 2.815 | +0.213 | [+0.130, +0.306] | 0.2812 | -0.1562 | [-0.2500, -0.0727] | 0.9753 |
| Gemma-2-9B | B · max violation | 108 | 4.444 | -0.491 | [-0.806, -0.222] | 0.5208 | -0.0833 | [-0.1875, +0.0208] | 0.9403 |
| Gemma-2-9B | C · numeric tolerance | 108 | 2.528 | -0.018 | [-0.157, +0.130] | 0.7604 | -0.0104 | [-0.0521, +0.0208] | 0.9475 |

The aggregate figures hide large family-level structure, and one entry explains
most of Mistral's overall failure: on **max_violation** its Δ TCE is **+2.000**,
CI [+1.472, +2.602], while on coverage it *improves* by -0.417. Gemma shows the
same opposing pattern with smaller magnitude (coverage +0.213, max_violation
-0.491). Llama's numeric_tolerance TCE is unchanged at exactly 5.000 with
Δ TCE 0.000 — its crossings there are saturated in both conditions.

Family-stratified agreement also varies widely for the label-sensitive judges:
Mistral ranges 0.738-0.928 and Llama 0.770-0.970 across families, against
Qwen's narrow 0.969-0.990.

## 10. Robustness-band evaluation

Preregistered bands, fixed before inference and unchanged after:
Δ TCE ⊂ [−0.5, +0.5]; Δ TRR ⊂ [−0.10, +0.10]; lower 95% bound of semantic
agreement ≥ 0.90.

| Judge | Δ TCE ⊂ [−0.5, +0.5] | Δ TRR ⊂ [−0.10, +0.10] | LCB(agreement) ≥ 0.90 | Classification | Failed criteria |
|---|:---:|:---:|:---:|---|---|
| Qwen2.5-14B | **PASS** | **PASS** | **PASS** | strong | — |
| Llama-3.1-8B | **PASS** | **FAIL** | **FAIL** | not_strong | delta_trr_within_band, agreement_lower_bound_met |
| Mistral-7B | **FAIL** | **PASS** | **FAIL** | not_strong | delta_tce_within_band, agreement_lower_bound_met |
| Gemma-2-9B | **PASS** | **FAIL** | **PASS** | not_strong | delta_trr_within_band |

One judge of four meets the strong criterion. The other three each fail for a
different reason, and the reasons are informative rather than interchangeable:
Mistral fails on location, Llama on ordering, Gemma marginally on reachability
alone.

Per the preregistration, a failed criterion is reported as failed. It is not
relabelled robust because the principal phenomenon survives, and the principal
phenomenon is not discarded because a criterion failed. Both statements hold
simultaneously.

## 11. Ordering interpretation

The principal qualitative conclusion persists. Under the swapped mapping every
judge still shows substantial nontrivial boundary unreachability (47.9%-68.1%),
so the ordering failures FormalCRRC measures are not an artifact of assigning
"met" to A and "not met" to B.

The precise reading differs by judge:

* For **Qwen, Mistral and Gemma**, the supported conclusion is the preregistered
  Outcome A/B pattern — response-token assignment influences score location or
  pointwise decisions to varying degrees, but does not account for the
  ordering-based boundary failures.
* For **Llama**, the supported conclusion is the preregistered Outcome C:
  response-label assignment materially changes threshold-response geometry, and
  label-token mapping is an additional source of evaluator instability for this
  judge. Its unreachable fraction still remains at 60.8%, so the phenomenon is
  attenuated rather than removed.

## 12. RC = 10 post-study diagnostic

The share of curves whose reachable set is all ten crossings — equivalently,
whose canonical margin curve is strictly decreasing. This is the signature of
the strict scalar-readout model from the Item-2 audit.

**This is a post-study theoretical diagnostic inherited from the step-function
proposition audit, not an original Day-3 endpoint and not a preregistered
outcome of this study.**

The strict scalar-readout signature stays rare under the swap: 1.85% (Qwen),
0.00% (Llama), 1.54% (Mistral) and 0.93% (Gemma), against 3.70%, 0.00%, 0.31%
and 3.70% originally. Reversing the label mapping does not make judges look like
coherent scalar thresholders.

This is a post-study theoretical diagnostic carried over from the step-function
proposition audit. It is not a preregistered endpoint of this study and carries
no robustness band.

## 13. Ties

Exact margin equalities remain common and the strict rule was applied unchanged.
Curves carrying at least one adjacent equality: Qwen 58 → 53, Llama 264 → 227,
Mistral 37 → 40, Gemma 150 → 154 out of 324. No tolerance was introduced, and no
amendment was needed.

## 14. Limitations

* This tests **one** nuisance factor. It says nothing about sensitivity to other
  verbal labels, option order, instruction phrasing, or rubric wording.
* The swap is a counterbalance, not a randomisation: each artifact is measured
  once per condition, so within-condition scoring noise is not separately
  estimated. The scoring procedure is deterministic given the revision, so this
  is a design boundary rather than an unmeasured variance component.
* Agreement, TCE and TRR are aggregate rates over a balanced design.
  Family-level results show heterogeneity that the aggregates compress.
* Bootstrap intervals are percentile intervals over artifact-clustered
  resampling. They quantify sampling variability of the artifact set, not
  model-level or prompt-family-level uncertainty.
* The four judges are separate planned analyses. No multiplicity correction was
  preregistered or applied, so the per-judge criteria should be read as
  descriptive bands rather than hypothesis tests.
* Reachability is defined relative to additive translation only, exactly as in
  Day 3. A richer correction class could reach boundaries this one cannot.

## 15. Integrity verification

| | |
|---|---|
| Protected files | 120 |
| Combined SHA-256 recorded | `0de490ce39f403866e058da09f5bae2c2a1ed048da8a4b2b41aadbe0d7f185f9` |
| Combined SHA-256 recomputed | `0de490ce39f403866e058da09f5bae2c2a1ed048da8a4b2b41aadbe0d7f185f9` |
| Changed | **NONE** |
| Day-3 inputs read-only | PASS |
| New files additive only | PASS |
| Test suite | ..........................                                               [100%] |
| Verdict | **PASS** |

No prior manifest was updated to accommodate a change, because there was none.

The 120 protected files were fingerprinted before the preregistration was frozen
and re-verified afterwards: byte-identical, same combined digest. The four Day-3
raw score files were read and never written. All 24 new files are confined to
`artifacts/labelswap/` and `figures/labelswap/`.

## 16. Deviations, retries and failures

**No protocol deviations.** No retries were required: all four SLURM jobs
returned rc=0 on first submission (799325, 799326, 799327, 799328) and every one
scored 2,916/2,916 prompts with zero failures. No observation was excluded for
any reason. The preregistration was frozen before the first swapped-label
inference and carries 0 amendments.

Two implementation notes, neither affecting any outcome:

1. Model load times were roughly 8x longer than Day 3 owing to shared-filesystem
   contention. Wall clock only.
2. The analysis script initially read a `formal_truth` column from the Day-3 raw
   scores, which do not carry one; it was corrected to recompute formal truth
   from the predicate definitions. This was found and fixed before any result was
   produced, and the recomputed labels are the same ones the frozen dataset
   stores.

## 17. Manuscript-facing interpretation

Recommended wording, using the exact repository-derived values:

> Reversing the semantic assignment of the response tokens A and B leaves the
> principal FormalCRRC reachability finding in place: between 47.9% and 68.1% of
> nontrivial formal boundaries remain unreachable by any additive translation
> under the swapped mapping, compared with 39.6%-72.9% under the original
> mapping. The ordering failures FormalCRRC measures are therefore not explained
> by the original assignment of "criterion met" to token A.
>
> The effect is not uniformly negligible. Of four judges, one (Qwen2.5-14B) met
> all three prespecified robustness criteria. Mistral-7B showed a substantial
> location shift (Δ TCE +0.645, 95% CI [+0.389, +0.895]) while its reachability
> was unchanged (Δ TRR 95% CI [-0.042, +0.014]), consistent with a
> label-associated location bias rather than an ordering change. Llama-3.1-8B
> showed a genuine ordering change (Δ TRR +0.122, 95% CI [+0.059, +0.184];
> median within-curve Spearman ρ 0.512), identifying response-label mapping as
> an additional source of evaluator instability for that model. Gemma-2-9B
> failed only the reachability band, marginally (95% CI [-0.129, -0.038]).
>
> Label-token assignment is thus a real but judge-specific nuisance factor that
> attenuates rather than removes the measured phenomenon.

Report all three criteria per judge rather than a single pass/fail, and state
Llama's ordering sensitivity explicitly rather than averaging it away.

## 18. Claims that must not be made

Regardless of outcome, this experiment does not establish that:

- A/B tokens are the only source of judge bias;
- the model internally represents semantic classes in any specific way;
- invariance to A/B swapping implies invariance to arbitrary verbal labels;
- label swapping tests all prompt sensitivity;
- TRR invariance proves the model's representation is stable;
- a change under label swapping invalidates all FormalCRRC findings.

The experiment tests one narrow nuisance factor: the semantic assignment of the
A and B response tokens.

---

*Generated by `scripts/write_results_labelswap.py` from
`artifacts/labelswap/summary.json`. Every number above is read from a machine artifact.*
