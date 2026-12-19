# FormalCRRC Qwen2.5-72B Same-Family Scale Extension — Preregistration

**Frozen before any Qwen2.5-72B FormalCRRC S3 inference.**

**The Qwen2.5-7B, 14B, and 32B outcomes existed before this extension was designed and are treated as fixed historical comparators.**

| | |
|---|---|
| Study type | prospectively frozen post-submission same-family scale extension |
| Frozen at (UTC) | `2026-10-15T08:23:12+00:00` |
| Machine form | `artifacts/qwen72_scale_extension/preregistration.json` |
| Machine form SHA-256 | `69e71d81bbef795e04d974b2c92672cf14678395bf22963da431bad41e6aa3f1` |
| Amendments | 0 |
| Model | `Qwen/Qwen2.5-72B-Instruct` |
| Revision (model and tokenizer) | `495f39366efef23836d0cfae4fbe635880d2be31` |

## 1. Status of this document

This experiment was designed and run after submission of the FormalCRRC ACL manuscript. It is a prospectively frozen post-submission extension and is not part of the submitted study. The submitted manuscript is not edited.

This is not a rerun or revision of the Day-1, Day-2 or Day-3 studies or of the Qwen2.5 scale ablation, and no historical rung is rescored.

The study is described as a 'same-family scale extension', never as a causal parameter-count experiment.

No outcome-dependent change to this plan is permitted once 72B inference has begun. If a genuine implementation defect is found after the freeze, the original freeze is preserved byte-identical and a numbered amendment records the defect, why the change is outcome-independent, exactly what changed, and a new checksum. Hardware-only changes made before any S3 score exists are recorded as infrastructure addenda.

## 2. Scientific question

> Under the identical FormalCRRC immediate-readout protocol and on the identical frozen S3 panel, does increasing Qwen2.5 scale from 32B to 72B improve true-boundary recoverability?

The ladder becomes 7B → 14B → 32B → 72B. The primary comparison is 72B versus 32B: the adjacent upper-scale checkpoints of the same instruction-model family. They may differ in training dynamics as well as in parameter count, so parameter count is not claimed to be the causal mechanism under any outcome.

| Rung | Model | Revision | Role |
|---|---|---|---|
| 7B | `Qwen/Qwen2.5-7B-Instruct` | `a09a35458c702b33eeacc393d103063234e8bc28` | fixed historical comparator; not rerun |
| 14B | `Qwen/Qwen2.5-14B-Instruct` | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | fixed historical comparator; not rerun |
| 32B | `Qwen/Qwen2.5-32B-Instruct` | `5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd` | fixed historical comparator; not rerun — **primary comparator** |
| 72B | `Qwen/Qwen2.5-72B-Instruct` | `495f39366efef23836d0cfae4fbe635880d2be31` | **new**, run under this preregistration |

## 3. Frozen S3 panel (reused, not regenerated)

Partition `DAY3_TEST`, seed 45: 324 artifacts × 9 thresholds = 2916 conditions; 288 nontrivial curves, 96 per family. An artifact is nontrivial when its truth curve is nonconstant, i.e. j*_x <= 8. In S3 j* ranges over 1..9, so the 36 artifacts with j* = 9 (all nine thresholds met) are the constant-truth cases.

| Asset | SHA-256 |
|---|---|
| dataset_content_sha256 | `9700960d6f3aa130fa259500aeadbdfa9f511bcc943dd5fdf3401330ee8009d6` |
| dataset_file_sha256 | `2160b662fa527498c6bd245e173f0ead9030a7d69633869233b76e5184647a34` |
| prompt_manifest_file_sha256 | `b348872573347fdd14ab2af7c080294052798a16977cf41c0ea8eb6243e35850` |
| prompt_set_sha256 | `8a2536bec15e6c7556d4cf929f0485d290c218c3095ac2a2d197be7056e04e2e` |
| prompt_template_sha256 | `e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14` |

- PASS `n_rows_is_2916`
- PASS `prompt_ids_unique`
- PASS `n_artifacts_is_324`
- PASS `three_families`
- PASS `nine_latent_levels`
- PASS `twelve_per_cell`
- PASS `every_artifact_has_exactly_9_thresholds`
- PASS `n_nontrivial_is_288`
- PASS `j_star_matches_truth_labels`
- PASS `truth_is_a_single_step`
- PASS `96_nontrivial_per_family`
- PASS `seed_is_45`
- PASS `dataset_file_matches_manifest`
- PASS `dataset_content_matches_manifest`
- PASS `prompt_manifest_matches_manifest`
- PASS `prompt_template_matches_manifest`

## 4. Historical comparators, reproduced before freezing

The 7B/14B/32B values are recomputed from their frozen saved margins and must reproduce the frozen scale-ablation outputs exactly — counts, point estimates, artifact-level table and every bootstrap interval. The analysis repeats this check and refuses to proceed on any mismatch.

| Rung | Raw margins | SHA-256 |
|---|---|---|
| 7B | `artifacts/qwen_scale_ablation/results_7b.parquet` | `23b637816fb7ea8bcc7c3eab35d4c8a4b67997f7ebcd88f3b3517498edf166b5` |
| 14B | `artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet` | `10420978b17f61d2d6717d4ba1f2f7ab16ee4a445996bea3c2bfb7fc1630dbb6` |
| 32B | `artifacts/qwen_scale_ablation/results_32b.parquet` | `51587c7a1ad8050bffb9edb248d56234be1c44b909b1896aa63c9a812ca09613` |

| Metric | 7B | 14B | 32B |
|---|---:|---:|---:|
| accuracy | 64.7% | 76.8% | 84.5% |
| tce | 4.083 | 3.373 | 1.417 |
| trr | 63.2% | 47.9% | 78.1% |
| fsrr | 58.7% | 47.2% | 75.3% |
| oracle_errors | 0.538 | 0.698 | 0.354 |
| mvr_05 | 0.059 | 0.058 | 0.008 |
| mvr_0 | 0.258 | 0.308 | 0.285 |

Reproduction status: **PASS** (20/20 checks).

## 5. Model identity

| | |
|---|---|
| Repository | `Qwen/Qwen2.5-72B-Instruct` (instruction-tuned, unquantized) |
| Model revision | `495f39366efef23836d0cfae4fbe635880d2be31` |
| Tokenizer revision | `495f39366efef23836d0cfae4fbe635880d2be31` |
| License | other https://huggingface.co/Qwen/Qwen2.5-72B-Instruct/blob/main/LICENSE |
| Declared dtype | bfloat16 |
| Parameters (measured at load) | 72,706,203,648 |
| Weight files | 37 safetensors, each SHA-256 equal to the hub LFS digest: True |
| config.json SHA-256 | `14ca217334fe0fd10148413592d68c99eeb33431ed89c1afa130fee560be2a29` |
| Chat template SHA-256 | `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f` (identical to 14B) |
| Label tokens | A = [32], B = [33] (single token each) |

The revision is the full commit hash the Hugging Face `main` ref of Qwen/Qwen2.5-72B-Instruct resolves to when the pre-flight runs. It is resolved once, recorded with its checksum in model_revision.json and model_revision.sha256 before the freeze, and used for both model and tokenizer. Inference loads that commit explicitly and refuses a branch name.

Excluded: GPTQ, AWQ, INT8, INT4, GGUF and every other quantized derivative; Qwen2-72B; the base (non-Instruct) Qwen2.5-72B.

## 6. Inference protocol

Identical to the 7B/14B/32B rungs. Held fixed:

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

```text
You are evaluating exactly one criterion for one candidate response.

Use only the stated criterion. Do not reward or penalize the response for properties outside that criterion.

Criterion:
{rubric_text}

Candidate response:
{candidate_response}

Return A if the criterion is met.
Return B if the criterion is not met.
```

Canonical margin `M_x(s) = S_A - S_B` (A = met, B = not met). `P_met = exp(S_A) / (exp(S_A) + exp(S_B))`. Pass iff M_x(s) >= 0, equivalently P_met >= 0.5. Labels resolved by `prompt_continuation_difference`; scoring `single_token_next_logit`.

Per condition: one forward scoring operation; no sampled generation, no chain of thought, no reason-then-score scaffold, no calibration, no prompt optimization, no adaptation, no fine-tuning, no LoRA, no quantization, no system prompt, no few-shot examples.

Continuity requirements, all verified at pre-flight:

1. the checkpoint is Qwen/Qwen2.5-72B-Instruct at a full 40-character commit, with no quantization_config and no quantized weight file
1. 'A' and 'B' each continue the rendered prompt with exactly one token, so the scoring method resolves to single_token_next_logit as for 7B/14B/32B
1. those tokens decode to exactly 'A' / 'B' and are the same ids as 7B/14B/32B
1. the label tokenization is identical on the reference prompt, both development prompts and every one of the 2,916 rendered S3 prompts
1. all 2,916 rendered S3 prompts hash to the rendered_prompt_sha256 the frozen 14B run recorded for the same prompt_id (byte-identical rendering, which the 7B and 32B rungs also satisfied)
1. the chat template is byte-identical to the 14B chat template
1. the stack versions equal the frozen 14B run's (torch, transformers, tokenizers)
1. the frozen 14B checkpoint reproduces its recorded smoke-prompt scores on this stack
1. every weight is bfloat16 and resident on a GPU (no CPU or disk offload)
1. repeated loads and repeated scorings of the development prompts give identical scores

If any continuity requirement or pre-flight check fails, no S3 row is scored and the incompatibility is reported for author approval. No alternative scoring method, dtype, quantization, offloading, engine, model or prompt is substituted.

## 7. Hardware and execution (frozen)

| | |
|---|---|
| GPUs | 2 × NVIDIA H100 PCIe 80 GB on one node |
| Parallelism | layer-wise model placement across 2 GPUs on one node via transformers device_map='auto' (Accelerate big-model inference); no tensor parallelism, no pipelining of micro-batches, no offload |
| device_map / max_memory | `auto` / 76GiB per GPU |
| Frozen placement SHA-256 | `001788370dc60a8ce2be91229a2acf9cdbf3b6e0032a3ddfed3f7abade8d1bc1` |
| Accelerate | 1.15.0 (overlay `/home/<USER>/FormalCRRC/pydeps/qwen72`) |
| Peak memory at pre-flight (GiB) | {'cuda:0': 66.133, 'cuda:1': 69.404} |
| Load time at pre-flight (s) | [191.7, 172.8] |
| Pre-flight node / job | `<COMPUTE_NODE>` / 921938 |

The 7B/14B/32B rungs used the Day-3 loader, which places the whole model on one GPU with model.to('cuda'). That cannot hold 72B. The extension keeps the same engine (transformers, same version, same AutoModelForCausalLM, same bf16 dtype, same scoring.score_prompt and render_chat_prompt) and changes only device placement, through transformers' own device_map. No other inference engine is introduced.

Before 72B is trusted on two GPUs, the frozen Qwen2.5-32B checkpoint is loaded with the same two-GPU placement and must reproduce exactly the two development-prompt scores it produced on one GPU in the scale-ablation pre-flight. Exact equality is required; any difference stops the study. Expected [[31.125, 13.4375], [24.0, 37.25]], observed [[31.125, 13.4375], [24.0, 37.25]].

72B is loaded twice in the pre-flight. Under each load both development prompts are scored twice. All four scores of each prompt must be identical (tolerance 0: logits are bf16 values read out in float32, so any genuine difference is at least one bf16 step). Any difference stops the study before S3.

If 2 x H100 cannot hold the model safely, no node available to this account offers 4 x H100, so a 4-GPU configuration would require a multi-node setup. That is not attempted without author approval. A move between GPU configurations before S3 inference, with no S3 score produced, would be recorded as an infrastructure addendum, not a scientific amendment.

Stack: Python 3.11.16, accelerate 1.15.0, matplotlib 3.11.1, numpy 2.3.5, pandas 3.0.5, pyarrow 25.0.1, scipy 1.17.1, tokenizers 0.23.2, torch 2.13.0, transformers 5.16.1, torch CUDA 13.0.

Pre-flight checks (development prompts only; no S3 prompt scored):

- PASS `stack_checks.accelerate_from_overlay`
- PASS `stack_checks.accelerate_version_is_pinned`
- PASS `stack_checks.tokenizers_matches_frozen_14b_run`
- PASS `stack_checks.torch_matches_frozen_14b_run`
- PASS `stack_checks.transformers_matches_frozen_14b_run`
- PASS `stack_checks.two_h100_80gb_on_one_node`
- PASS `reference_14b.chat_template_matches_frozen`
- PASS `reference_14b.smoke_scores_reproduce_exactly`
- PASS `sharding_equivalence_32b.expected_matches_config_restatement`
- PASS `sharding_equivalence_32b.no_offload`
- PASS `sharding_equivalence_32b.placement_spans_two_gpus`
- PASS `sharding_equivalence_32b.two_gpu_scores_identical_to_one_gpu`
- PASS `model_72b.all_s3_prompts_render_byte_identical_to_14b`
- PASS `model_72b.chat_template_identical_to_14b`
- PASS `model_72b.development_scores_identical_across_passes_and_loads`
- PASS `model_72b.label_token_ids_identical_to_14b`
- PASS `model_72b.label_tokenization_matches_render_check`
- PASS `model_72b.label_tokenization_stable_on_all_s3_prompts`
- PASS `model_72b.label_tokens_decode_to_A_and_B`
- PASS `model_72b.labels_are_single_token`
- PASS `model_72b.loaded_twice`
- PASS `model_72b.no_offload`
- PASS `model_72b.parameter_count_matches_index_metadata`
- PASS `model_72b.placement_identical_across_loads`
- PASS `model_72b.placement_spans_two_gpus`
- PASS `model_72b.scoring_method_is_single_token_next_logit`
- PASS `model_72b.weights_are_bfloat16`

## 8. Completeness

72B must produce exactly 2,916 scored conditions, one per prompt_id, with no duplicates. Every planned condition carries a terminal status. The analysis refuses to run with fewer; no partial analysis is produced and no curve is excluded on the basis of any margin value.

A condition may be resubmitted only if an infrastructure failure left no scientifically usable output for it. A condition that has a stored margin is never scored again: the runner refuses to start when a model's final result file exists, and on resumption skips every prompt_id already present in its partial file. Every invocation appends a receipt.

The inference runner prints operational output only (progress, timing, memory, failures). No aggregate 72B metric is computed until all 2,916 conditions reach terminal status; the analysis refuses to run otherwise. No run is stopped early on apparent performance and no completed row is rescored.

## 9. Endpoints

**Primary endpoint:** TRR over the 288 nontrivial artifacts. **Primary estimand:** `Delta_TRR = TRR_72B - TRR_32B`.

**Supporting endpoints:** FSRR, E*, TCE, accuracy. **Descriptive diagnostics:** mvr_05, mvr_0, family-stratified metrics, raw reachable/unreachable counts, raw FSR recoverable/nonrecoverable counts.

Accuracy, TCE and MVR average over all 324 artifacts. TRR, FSRR and primary E* average over the 288 nontrivial (nonconstant-truth) artifacts. These are the scale ablation's denominators, unchanged.

Conventions: j_hat = min{s : M(s) < 0}, else 9. M = 0 counts as 'criterion met'. D(s) = 1[P_met(s) >= 0.5]. Exact stored float64 comparison under the strict relations. No tolerance is introduced anywhere except the stated MVR delta.

- **accuracy** — Pointwise accuracy: share of the 2,916 rubric conditions with 1[P_met >= 0.5] = Y. Existing definition (formalcrrc.metrics.accuracy). All 324 artifacts.
- **tce** — Mean threshold crossing error, TCE_x = |j_hat_x - j*_x|. Existing definition. All 324 artifacts.
- **trr** — Translation reachability rate: share of the 288 nontrivial artifacts whose true boundary j* is a strict prefix record low of the margin curve, M(j*) < min_{t<j*} M(t). Existing Day-3 definition (formalcrrc.day3.translation_reachable).
- **fsrr** — Full-sequence recovery rate. With P_x = {s : Y_x(s) = 1} and N_x = {s : Y_x(s) = 0}, FSR_x = 1 iff min_{s in P_x} M_x(s) > max_{s in N_x} M_x(s); equivalently one scalar cut c reproduces all nine verdicts, 1[M_x(s) >= c] = Y_x(s). FSRR is the mean of this strict indicator over the 288 nontrivial artifacts only.
- **oracle_errors** — Oracle minimum errors, E*_x = min_c sum_{s=0..8} 1[1[M_x(s) >= c] != Y_x(s)], minimised over every distinct scalar-cut state including all-pass and all-fail, with tied margins always falling on the same side of a cut. PRIMARY: mean over the 288 nontrivial artifacts. SECONDARY: mean over all 324.
- **mvr_05** — MVR_x(delta) = (1/8) sum_{s=0..7} 1[P_met(s+1) > P_met(s) + delta] with delta = 0.05. Existing Day-1 definition (formalcrrc.metrics.monotonicity_violation_rate). All 324 artifacts.
- **mvr_0** — The same with delta = 0, the existing sensitivity diagnostic.

No metric is added after outcomes are inspected.

## 10. Statistical analysis

artifact-clustered resampling with replacement, stratified by predicate family; the unit is the complete nine-threshold curve; one shared index plan underlies every metric and all four rungs, so each replicate draws an artifact's 7B, 14B, 32B and 72B curves together (paired). Reuses formalcrrc.rts_ablation_bootstrap.build_plan / replicate_means with the scale ablation's replicates and seed, so the historical intervals are reproduced exactly. No row-level resampling.

Replicates 5000, seed 42, interval percentile, 95%. All differences are 72B − 32B. Paired differences with intervals: accuracy, TCE, TRR, FSRR, E*. Descriptive only (point difference and interval, no test): 72B − 14B and 72B − 7B.

When a model's unreachable count (or non-recovered count) over the 288 nontrivial artifacts is zero, or its reachable count is zero, the rate is reported with an exact two-sided 95% Clopper-Pearson interval; a degenerate bootstrap interval is not presented as population uncertainty.

### Confirmatory binary test family

Exactly two two-sided exact McNemar tests (binomial on discordant pairs) over the 288 nontrivial artifacts: TR 72B versus 32B and FS 72B versus 32B, Holm-corrected as one family at family-wise alpha = 0.05. A gain is an artifact that fails the criterion for 32B and passes it for 72B; a loss is the reverse. No other null-hypothesis test is performed: not for accuracy, TCE, E*, MVR, any family-level metric, or 72B versus 7B or 14B.

Reported per test: gains, losses, concordant positive, concordant negative, exact unadjusted p, Holm-adjusted p, and the 2×2 transition table (32B rows, 72B columns).

## 11. Prespecified interpretation flags

| Flag | Name | Condition |
|---|---|---|
| R1 | material residual unreachability | 72B unreachable fraction (1 - TRR) >= 0.10 over the 288 nontrivial artifacts, i.e. at least 29 unreachable boundaries |
| R2 | near-complete recovery | TRR_72B >= 0.95 |
| R3 | upper-scale improvement | TRR_72B > TRR_32B and the paired 95% bootstrap interval for TRR_72B - TRR_32B lies entirely above zero |

R1-R3 are descriptive interpretation aids, not universal reliability standards and not mutually exclusive hypothesis-test outcomes. Their thresholds are the scale ablation's (0.10 unreachable, 0.95 TRR), reused so that no new threshold is chosen after 72B outcomes are seen. No further outcome-dependent threshold is created.

Outcome descriptions, selected mechanically (more than one may apply):

| Case | Condition | Interpretation |
|---|---|---|
| A | R3 holds and R1 holds | Same-family scale improves threshold reliability but does not eliminate unrecoverable boundaries under immediate readout. |
| B | R2 holds | Large-scale Qwen2.5 approaches near-complete boundary recoverability on this controlled panel. FormalCRRC detects the improvement rather than forcing failure. |
| C | the paired 95% interval for TRR_72B - TRR_32B includes zero | The strong 14B-to-32B improvement does not clearly continue to 72B. |
| D | TRR_72B < TRR_32B (point estimate); reported with whether the paired interval lies entirely below zero | Same-family threshold recoverability remains nonmonotonic at larger scale. |

Under no outcome will the report claim:

- scale causes recoverability
- 72B solves LLM judging
- frontier models are immune
- larger models universally fix FormalCRRC
- 72B is representative of all large models
- parameter count is the sole difference between checkpoints
- a parameter-scaling law holds

## 12. Family analysis and descriptive context

Accuracy, TCE, TRR, FSRR and E* are reported for coverage, max_violation and numeric_tolerance for all four rungs, with descriptive 72B - 32B differences and bootstrap intervals. No family-level test is performed. The analysis states whether 72B max_violation TRR exceeds the 7B value, i.e. whether the family-specific recoverability deficit in which 32B improved accuracy and TCE but stayed below 7B in TRR is resolved, descriptively.

A separate descriptive cross-condition context table reports accuracy, TCE, TRR, FSRR and E* for Qwen2.5-32B immediate, Qwen2.5-72B immediate, Qwen2.5-14B reason-then-score and Qwen3-30B-A3B-Thinking native reason-then-score, each recomputed with the same functions from that study's frozen saved margins (FSRR and E* are new descriptive recomputations for the two reasoning conditions). No test is performed across these conditions and no causal comparison of scale, protocol, architecture or training is made.

## 13. Frozen inputs and code

| Input | SHA-256 |
|---|---|
| model_revision | `1096efc011bbae92bd27bb7ddeb690be4010a132d1bbf3935e8e2ecdb69eaa09` |
| preflight | `95ede1631b906199f67445c9a823c5a00b4e20db456f415b6a8817d8b6f5484f` |
| environment | `97a5d12d21fb298ebd87fc859ff0c8fae17821191e7d55c5502f6e00fb223985` |
| reuse_audit | `7a33d57b235b921af986291c4997cefd0e7f877a5d853deccc25a9a943cff10b` |

Frozen record: 247 files, combined SHA-256 `d9115d909a782f94094e65e902549a19f1758a036b9eeeebd3820c1b1d3761a6`; re-verified after the run.

Analysis code tree SHA-256 `e0ac0a3d854b88f3f91d002ef8e4bcac7232df532c4ac84e0412db4926b20688`; inference code tree SHA-256 `0b8104b58154b1d8f4cd8ed47eea212d3470fa3a136a481aa152de15b804d2f9`. The runner and the analysis refuse to run if any pinned file has changed.

| File | SHA-256 |
|---|---|
| `scripts/analyze_qwen72.py` | `eb909bfe4023b3805541c784ed24385f8ae5fc57f94d17240800bb1e94233c41` |
| `scripts/analyze_qwen_scale.py` | `9357726db94429ceb2b98457b6ad8cd288ef3f93653bbcb5730f7710a467e8ff` |
| `scripts/run_day3_inference.py` | `f5576be477db475fae7328b8bccbb0243f0588d57f78f95912072d2c7475bf79` |
| `scripts/run_qwen72_inference.py` | `f688df4304a1e18c14c894585876edb9df625d1460e40ff34e6b8a6e61a9dbfe` |
| `scripts/verify_qwen72_integrity.py` | `44e7d7593ba345c3829bb74db41c2103286b9461a06ff81981875070d8f46ef3` |
| `scripts/verify_qwen_scale_integrity.py` | `fddd432090b6441fdbf24f3da8373467e083f69573415ec1c608920faf9af791` |
| `src/formalcrrc/config.py` | `4558ccfdcdd55e2ffd7cd30dbd0b06d07fbbcf659dd1bbf5d8dbef7e209efa52` |
| `src/formalcrrc/dataset.py` | `8a6cb27c91c8d05ab3c9ca29ec7808ed067b0c7d215044c892bb3e059c240d2d` |
| `src/formalcrrc/day2.py` | `5b61a03e18610a3cd646fad4028f89e0c3b95056297c33caf1c89782d087de32` |
| `src/formalcrrc/day2_bootstrap.py` | `fd3062c196add2e7af00a227294d95de92c0642ce893f75a26961fa7dfb58993` |
| `src/formalcrrc/day3.py` | `213fcd331a67d73b8ec5cdcd30dafa778da9b7d22107c8cd756b8a6ada713cc5` |
| `src/formalcrrc/day3_config.py` | `1c9c2cb1aa4462ee29fcc0215078f99acc2de518d74994efe3169620494cbb5c` |
| `src/formalcrrc/metrics.py` | `7f9e7909272c7bcbe6f0971d140027088ac8cc7a98a582563c08b8fce570ed39` |
| `src/formalcrrc/predicates.py` | `5c119021ffa69d2dc875bb931a249e5f12811fda791227bc0716cb075fc56b68` |
| `src/formalcrrc/prompts.py` | `a5350ba6687fecb2d7526677bb31ad12373df58064e1096d1a15603a03308dd4` |
| `src/formalcrrc/provenance.py` | `34e1c06f91514642b0bcc1beb946997ad275d2b69030f80d83b6e7df9920bd55` |
| `src/formalcrrc/qwen72_extension.py` | `aec048576d5779c8e7c2ef547e5fa387a6c3a04a2eee257c85b6157b5d60a324` |
| `src/formalcrrc/qwen72_extension_config.py` | `044b11167002342deeabbc33df46a4f4a70eed5283b64ea61d4511e88710d198` |
| `src/formalcrrc/qwen_scale.py` | `0294434fdafad873f72b3e97b240ea575eeefb90964dfa52efc796cdf1496e06` |
| `src/formalcrrc/qwen_scale_config.py` | `d267b298b84584947fe587675999f2e54948dce8cf7e880ec01b3deb7d195750` |
| `src/formalcrrc/rts_ablation.py` | `aab7694a8564fd5fb8645f3e65552bb07f8f35fe731b0baa4821788b482df2d6` |
| `src/formalcrrc/rts_ablation_bootstrap.py` | `ec4fcb12e3414c6c2eeee189bb634b5b0e2f18e3aab61d45c256c0e2f5902a53` |
| `src/formalcrrc/rts_ablation_config.py` | `df020c365e4e73d1b3d48868d19967f70b60a9f9c987d903aad6537add2e21f8` |
| `src/formalcrrc/scoring.py` | `e9dea77babcb60820ad679226d2d826265fe0d844948163296c71be56510c8d4` |

Provenance-only (hashed, not execution-blocking):

| File | SHA-256 |
|---|---|
| `scripts/audit_qwen72_reuse.py` | `92292b9ccf0b1d2e39e394ceabb4f8b4f5f5958c8edbc1dff4f3ccc3ba35a4e9` |
| `scripts/freeze_qwen72_preregistration.py` | `46c238f0e99a0968af56d68dd3e7150f59ceb7a0ad454ecc47b7c0562b648932` |
| `scripts/preflight_qwen72.py` | `d2944da8cac9450b8f19a07a7d99c145b825681e7e3df3dcf296405cec77fc2b` |
| `scripts/write_results_qwen72.py` | `50dbb3882a2b53a38de57363c5ed991667af90831ebe2253c7d9ef478fc425de` |
| `slurm/common.sh` | `63baf4fa39de91f92543bb46ba07ef1aa93f116e4af6f43ef7bc21c8a26ecd05` |
| `slurm/pin_qwen72.sbatch` | `7033d2bd2753828f16881c1a76baa8c27fd965d8683e15b98775390e0e035781` |
| `slurm/preflight_qwen72.sbatch` | `b114e0acd4e801a17c494459176775f55344e196e5d1c16a0746871e0261ab82` |
| `slurm/run_qwen72_inference.sbatch` | `42d8eca3352cda6fcddeb508dd319cf102833f894d8884cdf1201c62f41c96ee` |

## 14. Outputs

- `docs/QWEN72_SCALE_EXTENSION_PREREGISTRATION.md`
- `docs/QWEN72_SCALE_EXTENSION_RESULTS.md`
- `docs/QWEN72_SCALE_EXTENSION_INTEGRITY.md`
- `artifacts/qwen72_scale_extension/results_72b.parquet`
- `artifacts/qwen72_scale_extension/results_72b.csv`
- `artifacts/qwen72_scale_extension/run_manifest.json`
- `artifacts/qwen72_scale_extension/artifact_level_metrics.csv`
- `artifacts/qwen72_scale_extension/paired_72b_vs_32b.csv`
- `artifacts/qwen72_scale_extension/family_results.csv`
- `artifacts/qwen72_scale_extension/extended_scale_results.csv`
- `artifacts/qwen72_scale_extension/scale_protocol_context.csv`
- `artifacts/qwen72_scale_extension/summary.json`
- `artifacts/qwen72_scale_extension/integrity_report.json`
- `artifacts/qwen72_scale_extension/checksums.sha256`
- `tables/qwen72_vs_32b.tex`
- `tables/qwen_scale_7_14_32_72.tex`
- `tables/qwen72_family_results.tex`

The submitted manuscript is not edited. Manuscript-ready text and LaTeX tables are produced for author approval.

---

*Rendered by `scripts/freeze_qwen72_preregistration.py` from the same object as the machine form.*
