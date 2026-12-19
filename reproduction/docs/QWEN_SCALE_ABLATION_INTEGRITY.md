# FormalCRRC Qwen2.5 Same-Family Model-Scale Ablation — Integrity

Overall status: **PASS** (checked `2026-10-11T15:45:29+00:00`).

## 1. Audit note: what was reused

Reused read-only, never regenerated or modified:

- `artifacts/day3/test_dataset.parquet`
- `artifacts/day3/test_manifest.json`
- `artifacts/day3/prompt_manifest.parquet`
- `artifacts/day3/model_provenance.json`
- `artifacts/day3/metrics_by_artifact.parquet`
- `artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet`
- `artifacts/day3/raw_scores/qwen2_5_14b_instruct_run.json`

Reused code, unchanged: `formalcrrc.scoring`, `formalcrrc.prompts`, `formalcrrc.config`, `formalcrrc.metrics`, `formalcrrc.day3`, `formalcrrc.day2_bootstrap.crossing_index`, `formalcrrc.rts_ablation_bootstrap` (paired plan), and the Day-3 model loader in `scripts/run_day3_inference.py`.

## 2. The ten required checks

| # | Check | Result |
|---:|---|---|
| 1 | Dataset IDs exactly match the S3 panel | PASS |
| 2 | Nine thresholds exist for every artifact | PASS |
| 3 | Truth labels and j* reproduce the S3 truth exactly | PASS |
| 4 | Rendered prompts byte-identical to the 14B protocol | PASS |
| 5 | A/B semantic mapping unchanged (single-token A = met, B = not met) | PASS |
| 6 | No result rows duplicated | PASS |
| 7 | No missing rows without explicit terminal status | PASS |
| 8 | Metrics recomputed independently from saved margins agree | PASS |
| 9 | Existing 14B metrics reproduce exactly | PASS |
| 10 | No existing frozen artifact modified | PASS |

## 3. Preregistration

| | |
|---|---|
| Frozen at | `2026-10-11T14:55:19+00:00` |
| Amendments | 1 |
| Checksum verifies | True |
| Pinned analysis code unchanged | True |
| Frozen copy matches document | True |
| Pinned code manifest in force | amendment 001 |
| model_revisions.json checksum verifies | True |
| Runs used the pinned revisions | True |

## 4. Pre-flight (no S3 prompt scored)

Status **PASS**, SLURM job 898731 on `<COMPUTE_NODE>`.

- PASS `single_h100_80gb`
- PASS `tokenizers_matches_frozen_14b_run`
- PASS `torch_matches_frozen_14b_run`
- PASS `transformers_matches_frozen_14b_run`
- PASS frozen 14B reproduces its recorded smoke-prompt scores (37.0, 13.75)

### Qwen2.5-32B — PASS

Revision `5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd`; parameters 32,763,876,352; peak GPU 61.09 GiB at load + development prompts.

- PASS `all_s3_prompts_render_byte_identical_to_14b`
- PASS `development_label_tokenization_stable`
- PASS `development_prompts_scored`
- PASS `label_tokenization_stable_on_all_s3_prompts`
- PASS `label_tokens_decode_to_A_and_B`
- PASS `labels_are_single_token`
- PASS `loads_in_bf16_on_one_gpu`
- PASS `no_offloading`
- PASS `no_quantization_config`
- PASS `no_quantized_files`
- PASS `revision_is_full_commit_hash`
- PASS `scoring_method_is_single_token_next_logit`
- PASS `weights_are_bfloat16`

### Qwen2.5-7B — PASS

Revision `a09a35458c702b33eeacc393d103063234e8bc28`; parameters 7,615,616,512; peak GPU 14.263 GiB at load + development prompts.

- PASS `all_s3_prompts_render_byte_identical_to_14b`
- PASS `development_label_tokenization_stable`
- PASS `development_prompts_scored`
- PASS `label_tokenization_stable_on_all_s3_prompts`
- PASS `label_tokens_decode_to_A_and_B`
- PASS `labels_are_single_token`
- PASS `loads_in_bf16_on_one_gpu`
- PASS `no_offloading`
- PASS `no_quantization_config`
- PASS `no_quantized_files`
- PASS `revision_is_full_commit_hash`
- PASS `scoring_method_is_single_token_next_logit`
- PASS `weights_are_bfloat16`

## 5. Row integrity of the new runs

### Qwen2.5-32B — PASS

- PASS `all_scores_finite`
- PASS `artifact_ids_match_s3_panel`
- PASS `decision_agrees_with_margin_sign`
- PASS `exactly_2916_rows`
- PASS `inference_order_identical_to_14b`
- PASS `margin_is_met_minus_not_met`
- PASS `nine_thresholds_per_artifact`
- PASS `no_duplicate_rows`
- PASS `prompt_ids_match_s3_panel`
- PASS `prompt_token_counts_identical_to_14b`
- PASS `rendered_prompts_byte_identical_to_14b`
- PASS `single_revision`
- PASS `single_scoring_method`

### Qwen2.5-7B — PASS

- PASS `all_scores_finite`
- PASS `artifact_ids_match_s3_panel`
- PASS `decision_agrees_with_margin_sign`
- PASS `exactly_2916_rows`
- PASS `inference_order_identical_to_14b`
- PASS `margin_is_met_minus_not_met`
- PASS `nine_thresholds_per_artifact`
- PASS `no_duplicate_rows`
- PASS `prompt_ids_match_s3_panel`
- PASS `prompt_token_counts_identical_to_14b`
- PASS `rendered_prompts_byte_identical_to_14b`
- PASS `single_revision`
- PASS `single_scoring_method`

## 6. Independent recomputation

Recomputed from saved margins without the primary metric modules: reachability by brute-force intercept enumeration, oracle errors over a redundant superset of cuts, decisions from the margin sign.

### Qwen2.5-14B — PASS (`artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet`)

- PASS `artifact_ids`
- PASS `brier`
- PASS `fsr_iff_zero_oracle_errors`
- PASS `full_sequence_recovered`
- PASS `j_hat`
- PASS `mvr_05_violations`
- PASS `mvr_0_violations`
- PASS `n_correct`
- PASS `nontrivial`
- PASS `oracle_min_errors`
- PASS `otce`
- PASS `reachable_count`
- PASS `tce`
- PASS `translation_reachable`
- PASS `true_first_fail_index`
- PASS `truth_and_j_star_match_s3`

### Qwen2.5-32B — PASS (`artifacts/qwen_scale_ablation/results_32b.parquet`)

- PASS `artifact_ids`
- PASS `brier`
- PASS `fsr_iff_zero_oracle_errors`
- PASS `full_sequence_recovered`
- PASS `j_hat`
- PASS `mvr_05_violations`
- PASS `mvr_0_violations`
- PASS `n_correct`
- PASS `nontrivial`
- PASS `oracle_min_errors`
- PASS `otce`
- PASS `reachable_count`
- PASS `tce`
- PASS `translation_reachable`
- PASS `true_first_fail_index`
- PASS `truth_and_j_star_match_s3`

### Qwen2.5-7B — PASS (`artifacts/qwen_scale_ablation/results_7b.parquet`)

- PASS `artifact_ids`
- PASS `brier`
- PASS `fsr_iff_zero_oracle_errors`
- PASS `full_sequence_recovered`
- PASS `j_hat`
- PASS `mvr_05_violations`
- PASS `mvr_0_violations`
- PASS `n_correct`
- PASS `nontrivial`
- PASS `oracle_min_errors`
- PASS `otce`
- PASS `reachable_count`
- PASS `tce`
- PASS `translation_reachable`
- PASS `true_first_fail_index`
- PASS `truth_and_j_star_match_s3`

## 7. 14B reference reproduction

| Metric | Recomputed | Expected |
|---|---:|---:|
| accuracy | 2239/2916 | 2239/2916 |
| fsrr | 136/288 | 136/288 |
| mvr_0 | 798/2592 | 798/2592 |
| mvr_05 | 151/2592 | 151/2592 |
| oracle_errors | 201/288 | 201/288 |
| oracle_errors_all | 201/324 | 201/324 |
| tce | 1093/324 | 1093/324 |
| trr | 138/288 | 138/288 |

- PASS `accuracy_count_matches`
- PASS `frozen_day3_artifact_ids_match`
- PASS `frozen_day3_j_hat_raw_matches`
- PASS `frozen_day3_otce_matches`
- PASS `frozen_day3_reachable_count_matches`
- PASS `frozen_day3_tce_raw_matches`
- PASS `frozen_day3_translation_reachable_matches`
- PASS `fsr_iff_zero_oracle_errors_on_nontrivial`
- PASS `fsrr_count_matches`
- PASS `fsrr_is_136_over_288`
- PASS `full_sequence_recovery_implies_reachability`
- PASS `mvr_05_count_matches`
- PASS `mvr_0_count_matches`
- PASS `n_artifacts_is_324`
- PASS `n_nontrivial_is_288`
- PASS `oracle_errors_all_count_matches`
- PASS `oracle_errors_count_matches`
- PASS `tce_count_matches`
- PASS `trr_count_matches`

## 8. Frozen record

| | |
|---|---|
| Protected files | 205 |
| Combined digest before | `2fef9550b04e043d725a2e2473748e0f3083de2b24a58236f9cdba2a77589bac` |
| Combined digest after | `2fef9550b04e043d725a2e2473748e0f3083de2b24a58236f9cdba2a77589bac` |
| Changed | NONE |
| Missing | NONE |
| Added | NONE |

## 9. Completeness and receipts

| Model | Planned | Completed | Failed | Missing |
|---|---:|---:|---:|---:|
| Qwen2.5-32B | 2916 | 2916 | 0 | 0 |
| Qwen2.5-7B | 2916 | 2916 | 0 | 0 |

Per-invocation receipts: `artifacts/qwen_scale_ablation/results_7b_receipts.jsonl`, `artifacts/qwen_scale_ablation/results_32b_receipts.jsonl`.

## 10. Infrastructure-only failures

Infrastructure-only failures. Each job below was a pre-flight submission that stopped at the GPU guard at the top of the batch script, before the pre-flight Python program started. None loaded a model or tokenizer, resolved a revision, rendered or scored any prompt, or wrote any file into the study directory. They produced no model or scientific output and require no scientific amendment.

| SLURM job | Stage | Node | State | What happened |
|---|---|---|---|---|
| 898710 | pre-flight | <COMPUTE_NODE> | CANCELLED by submitter | nvidia-smi reported 'No devices were found' and the follow-up GPU listing hung; cancelled after 2 min 46 s. |
| 898711 | pre-flight | <COMPUTE_NODE> | FAILED (exit 1) | GPU was listed, but the bounded CUDA smoke test could not create a context ('CUDA unknown error'); the guard exited. |
| 898712 | pre-flight | <COMPUTE_NODE> | FAILED (exit 1) | nvidia-smi reported 'No devices were found'; the guard exited with 'exposes no usable GPU'. |
| 898715 | pre-flight | <COMPUTE_NODE> | FAILED (exit 1) | nvidia-smi reported 'No devices were found'; the guard exited with 'exposes no usable GPU'. |

Logs preserved under `artifacts/qwen_scale_ablation/infrastructure_logs/`.

## 11. Provenance-only code

Hashed for the record. Not execution-blocking: none of these files computes an outcome.

- `scripts/amend_qwen_scale_preregistration.py` `463e51fd70272cc5f81b300d4c86caa8fb88dad3fb292b864c9098b23029f7f0`
- `scripts/preflight_qwen_scale.py` `ac2bf70afa9789dcbf8da665a57fbed04907d9f2b435ae62deeaf1e10e406bea`
- `scripts/write_results_qwen_scale.py` `54b9acd3d9e2bcbce909d95b363f770f61835f84536277a2faea3b427c77752f`

## 12. Checksums

`artifacts/qwen_scale_ablation/checksums.sha256` lists the SHA-256 of every final machine-readable result file:

```text
09ae611b79ea19ffc3f13c3dff467ea1bea37551af8f84ff3572ed6a703fb739  artifacts/qwen_scale_ablation/amendment_001.json
3abdc0f62c8d8ee2f905c4cb71843c60d939422b64da9ee5b6077b1fa566ad4f  artifacts/qwen_scale_ablation/amendment_001.sha256
c2feaade215d9efbaa61fb6a1207b0fdd2a6b69eeae9f4e7bf321c66bc209a8b  artifacts/qwen_scale_ablation/artifact_level_metrics.csv
83cd087a36704892a1f70ffdd2ec26b36556bafc6f189c423ee8a725391e087f  artifacts/qwen_scale_ablation/combined_scale_results.csv
c49031b87d48bbc5c3f40305b3687e4f46c7d5160f4bfb426aa40daae2150b4e  artifacts/qwen_scale_ablation/family_results.csv
1ac1b5a4d856c031e32936aa586e8dc89d2a499d89a1eb831482a18b1a100cc4  artifacts/qwen_scale_ablation/frozen_record_fingerprint.json
550027667b57f94ed905179dbe11ac4b898e3b04430760df89e7baf96721c4af  artifacts/qwen_scale_ablation/infrastructure_logs/README.json
571b17cf37c82cef4951184b5f5e30cbda66de6857a8810df1554399692b0109  artifacts/qwen_scale_ablation/infrastructure_logs/infra_sacct.txt
ac2072bb9ee7d97fb2223ed2934fb38b30277ae07dd0d3e1b5719cc949e84b5b  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898710.err
a3b4235637d44c17ea44ac5fb5df433c4a0a8a84336589c4aa8893b0577639cd  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898710.out
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898711.err
96a2d8599f4eafa79cf92bda0fa1e20447d9392530903965d05b1b6fc54e3af4  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898711.out
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898712.err
0a0da04c2063aba8fc1b068c9cf926a05a29d6220674739bc65ec8b77e069038  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898712.out
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898715.err
e77fb3403a2f351986390d45d4aeef31e97fb633fc4afca3b74ec8d9e3a28bbd  artifacts/qwen_scale_ablation/infrastructure_logs/qwen_scale_preflight_898715.out
616f19de5e01c4457231fd0e2524e4a32c40abb33b8ecbddfd739489fdaba811  artifacts/qwen_scale_ablation/integrity_report.json
3f92f1c7d83b0b5d94b85e85fb5c0c3b1434875de6799475d3252f752b6a2fe1  artifacts/qwen_scale_ablation/job_logs/jobs_sacct.txt
04ee46c03ed2b9fbb47794a8453a914cfc200e53de9d6e2cf7e8991c08636731  artifacts/qwen_scale_ablation/job_logs/qwen_scale_infer_898739.out
59cae3a6dbbc68c4f373fdb3e5301ef15206d1b6a2bbd258e3a879226a667d3d  artifacts/qwen_scale_ablation/job_logs/qwen_scale_infer_898740.out
c799a75faf30599ac5a35bf5624590b3266bd5ad7e8ee7075cf6d0cc93afd01f  artifacts/qwen_scale_ablation/job_logs/qwen_scale_preflight_898731.out
91478b5caa2145c2fc586bf8fbd9ceb85a1cd26929e7ac38d34fa1568112e8b6  artifacts/qwen_scale_ablation/model_revisions.json
cd1f329eb6aa0d64fc030af789b95ced35f64a9a9ee00a3713bf5fda79f67053  artifacts/qwen_scale_ablation/model_revisions.sha256
5901aaec26fab5ce5063b152cc5cb9db21803eb5f8f9880573a49d1788fc9b97  artifacts/qwen_scale_ablation/paired_effects.csv
549e402667650fd36eaad15e36f6c24f578290b104e9083e6f15eb852aacbb0d  artifacts/qwen_scale_ablation/preflight.json
e943462cf99b992cc742ce0a1572a9011593ebcbe8f9440020de7350f5130209  artifacts/qwen_scale_ablation/preregistration.json
7a1eef00b3dc1b7d5102a2936e1c523b8b9ef639d2f510a2cc08ab700860dc47  artifacts/qwen_scale_ablation/preregistration.sha256
0456a60733172854d1026b80db2ad92327176d4ac9760f54a73371ec97a61a25  artifacts/qwen_scale_ablation/preregistration_frozen.md
51587c7a1ad8050bffb9edb248d56234be1c44b909b1896aa63c9a812ca09613  artifacts/qwen_scale_ablation/results_32b.parquet
60e47ab7c569caf54a17cc2cc71089fcb3ccd52bc58fe1feeb5c7de6b55618dc  artifacts/qwen_scale_ablation/results_32b_receipts.jsonl
73602e5a4ae2170a92e7d3b78b04dc5991af341682f16f8a9521f1e0e9edf7c4  artifacts/qwen_scale_ablation/results_32b_run.json
23b637816fb7ea8bcc7c3eab35d4c8a4b67997f7ebcd88f3b3517498edf166b5  artifacts/qwen_scale_ablation/results_7b.parquet
c4b81667e35c4da0cb7a05df9ccafaa1e395c8d7593d55d3715da27b280e8bc5  artifacts/qwen_scale_ablation/results_7b_receipts.jsonl
54541063681a46c21efdec73a98d7722621b23d9bc31f124186e2ce67ed5fe45  artifacts/qwen_scale_ablation/results_7b_run.json
d88b55df76d0125cd793a4a4924fd6e7f69a836774e7af3fb4208f1933326ffd  artifacts/qwen_scale_ablation/run_manifest.json
ff6e3d92ead26b69969a16decc71ea7945c9792c4d20231becc2d51276bad651  artifacts/qwen_scale_ablation/summary.json
a59ba01aa65058660c11f90b8e168efffe33bb68ff46e029b0af65389d3564e8  tables/qwen_scale_ablation.tex
```

---

*Generated by `scripts/write_results_qwen_scale.py` from `artifacts/qwen_scale_ablation/integrity_report.json` and `artifacts/qwen_scale_ablation/preflight.json`.*
