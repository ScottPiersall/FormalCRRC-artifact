# Experiment index

The evidence falls into three classes. Do not read them as interchangeable.

## 1. Original experiments

| Study | Where |
|---|---|
| S1, S2, S3, label swap, Qwen3 anchor, original RTS, 7B/14B/32B scale | `reproduction/artifacts/{day1,day2,day3,labelswap,reasoning_anchor,reason_then_score_ablation,qwen_scale_ablation}` |
| Reference strategies and theory audit | `reproduction/artifacts/{poststudy_baselines,poststudy_theory}` |
| MBPP+, HumanEval+, controls, calibration | `code_evaluation/` (authenticated by its own `MANIFEST.json`; two review-era notices removed and four documents reworded for this release, listed in `docs/RELEASE_TRANSFORMATIONS.json`) |
| Original candidate programs, bindings and configurations | `code_evaluation_inputs/` |
| Paths cited in the paper's appendices | `protocols/`, `posthoc/diagnostics/` (identical copies of the files in `code_evaluation/`) |

Panel folder names (the frozen records, scripts and tests bind these exact paths, so they are not renamed):

| Paper | Folder in this repository | Contents |
|---|---|---|
| S1 | `reproduction/artifacts/day1/` | First synthetic partition (seed 42) |
| S2 | `reproduction/artifacts/day2/` | Calibration (CAL, seed 43) and held-out test (TEST, seed 44) partitions |
| S3 | `reproduction/artifacts/day3/` | Third synthetic partition (seed 45); reused by the label swap, Qwen3 anchor, RTS, scale and later extensions |

## 2. Prospectively specified extensions (protocol frozen before the inference run; baseline outcomes known)

None was blinded: earlier outcomes were known. All reuse existing panels. Amendments and failures are kept. In the frozen protocols, review-process cross-references and internal authorization notes are replaced by placeholders; every scientific field is unchanged, and the frozen hashes are mapped in `reproduction/REDACTION_HASHES.json`.

| Experiment | Directory under `reproduction/artifacts/` | Amendments and failures retained |
|---|---|---|
| Qwen2.5-72B capacity | `qwen72_scale_extension` | Amendment 001 |
| RTS component ablation | `arr_rts_component_ablation` | A1 (launcher), A2 (analysis fix), and the partial results from before A2 |
| IBM Granite-4.2-30B | `arr_contemporary_judges/track_2c1_open_weight` | None; selection record included |
| GPT-5.5 | `arr_contemporary_judges/track_2c2_proprietary` | None; unavailable margins recorded |
| Llama-3.1-8B second generator | `arr_second_generator` | A1, A2, and 20 terminal protocol failures (never imputed) |

## 3. Post hoc analyses of saved data

`reproduction/posthoc_saved_data/` holds scripts and outputs for scale, predicate-family and level-zero analyses, accuracy/Brier discrimination, code-evaluation diagnostics and saved RTS traces. They were not preregistered and are descriptive. Other post hoc analyses reported in the paper:

| Analysis | Where |
|---|---|
| Endpoint comparison with strict-versus-lenient verdicts (Tables 6, 27, 28; specified before its summaries were computed, on existing S3 scores) | `reproduction/original_comparators/endpoint_comparison/` |
| L = 5 re-scoring, permutation null and tolerance, MVR sensitivity, TR split against held-out S2 correction | `reproduction/scripts/posthoc/` (`run_all.sh`), outputs in `reproduction/artifacts/posthoc_manuscript/` |
| Level zero and calibration granularity (Tables 24-25) | `reproduction/scripts/posthoc/reviewer_analyses.py`, `reviewer_split.py`; outputs `reviewer_results.json`, `reviewer_split.json` |
| Strict-margin diagnostics for code curves (Appendix F.6) | `posthoc/diagnostics/` |
| Step-function proposition audit (Appendix C.5) | `reproduction/artifacts/poststudy_theory/`; re-run by `reproduction/validation/rerun_step_proposition.py` |
| FSRR bootstrap intervals for the synthetic RTS comparison (Tables 35–36, Appendix E.3) | `code_evaluation/studies/synthetic_rts/`; re-run by `reproduction/validation/rerun_fsrr_bootstrap.py` |

## Release validation tools (written for this release)

| Tool | Purpose |
|---|---|
| `reproduction/reproduce_all.py` | Runs every analysis and check below; writes `REPORT.json` |
| `reproduction/validation/claims_synthetic.py`, `claims_code.py` | Independent checks of the paper's numbers |
| `reproduction/validation/verify_frozen_inventories.py`, `RELEASE_EXCLUSIONS.json` | Frozen inventories, with declared exclusions |
| `reproduction/validation/check_links.py` | Relative links |
| `provenance/models.json`, `provenance/qwen2.5-72b-instruct.json` | Model revisions and the 72B provenance record |

The two Table 24-25 scripts read the S2/S3 folders; their folder names were changed from `s2`/`s3` to `day2`/`day3` for this layout, and nothing else. Their outputs are the originals and are reproduced exactly by `reproduce_all.py`.
