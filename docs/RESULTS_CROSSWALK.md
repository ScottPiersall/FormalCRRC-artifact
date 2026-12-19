# Results crosswalk

Where each table and figure of the paper comes from, and how many of its numbers `reproduction/reproduce_all.py` checks against recomputed values. Paths are relative to the repository root; scripts are relative to `reproduction/` unless shown otherwise. Folders and scripts named `day1`, `day2` and `day3` hold panels S1, S2 and S3 (see the README's panel-name table).

| Item | Content | Data | Script | Numbers checked | Mismatches |
|---|---|---|---|---:|---:|
| Table 1 | Worked example (illustrative values) | — | — | — | — |
| Table 2 | Comparison of evaluation approaches (qualitative) | — | — | — | — |
| Table 3 | Metric guide (definitions) | — | — | — | — |
| Table 4 | Model-by-experiment overview | `provenance/models.json`, per-study records | `docs/MODEL_EXPERIMENT_OVERVIEW.md` | 2 | 0 |
| Table 5 | S2 baselines, TCE before/after calibration, TRR | reproduction/artifacts/day2/ | `scripts/analyze_day2.py`; `scripts/posthoc/reviewer_analyses.py` | 52 | 0 |
| Table 6 | Endpoint test vs FormalCRRC | reproduction/artifacts/day3/raw_scores/ | `original_comparators/endpoint_comparison/` | 20 | 0 |
| Table 7 | Controlled RTS ablation | reproduction/artifacts/arr_rts_component_ablation/ | `scripts/arr_rts_component_ablation/analyze_a2.py` | 16 | 0 |
| Table 8 | Immediate readout, scale and Granite | reproduction/artifacts/{qwen_scale_ablation,day3,qwen72_scale_extension,arr_contemporary_judges/track_2c1_open_weight}/ | `analyze_qwen72.py`, `c1_analyze.py` | 20 | 1 |
| Table 9 | MBPP+ by generator | `code_evaluation/studies/mbpp/`; reproduction/artifacts/arr_second_generator/derived/ | `reproduce_mbpp.py`; `analyze_second_generator_from_scores.py` | 10 | 0 |
| Table 10 | Robustness checks | reproduction/artifacts/{labelswap,posthoc_manuscript}/ | `analyze_labelswap.py`; `scripts/posthoc/run_all.sh` | 3 | 0 |
| Tables 11-17 | MBPP+ study details | `code_evaluation/studies/mbpp/` | `code_evaluation/reproduce_mbpp.py` | 254 | 0 |
| Table 18 | Predicate families (definitions) | — | — | — | — |
| Table 19 | Grid-size design arithmetic | — | formula in Appendix C.2 | — | — |
| Table 20 | L = 5 re-scoring | reproduction/artifacts/posthoc_manuscript/grid_results.json | `scripts/posthoc/grid_robustness.py` | 36 | 0 |
| Tables 21-22 | Study sizes and completeness | per-study run records | frozen integrity scripts | 12 | 0 |
| Table 23 | S1 results and S2 corrections | reproduction/artifacts/{day1,day2}/ | `analyze_day1.py`, `analyze_day2.py` | 12 | 0 |
| Tables 24-25 | Level zero; calibration granularity | reproduction/artifacts/posthoc_manuscript/reviewer_*.json | `scripts/posthoc/reviewer_analyses.py`, `reviewer_split.py` | 45 | 0 |
| Table 26 | S3 oracle bounds | reproduction/artifacts/day3/ | `analyze_day3.py` | 4 | 0 |
| Tables 27-28 | Endpoint diagnostics | `original_comparators/endpoint_comparison/results/` | `run_with_pandas.py` | 33 | 0 |
| Tables 29-30 | Permutation null, tolerance, MVR | reproduction/artifacts/posthoc_manuscript/ | `scripts/posthoc/run_all.sh` | 36 | 0 |
| Tables 31-32 | Label swap | reproduction/artifacts/labelswap/ | `analyze_labelswap.py` | 76 | 2 |
| Table 33 | Reasoning regimes by family | reproduction/artifacts/{reasoning_anchor,reason_then_score_ablation}/ | `analyze_reasoning_anchor.py`, `analyze_rts_ablation.py` | 33 | 0 |
| Table 34 | Qwen2.5 7B/14B/32B | reproduction/artifacts/qwen_scale_ablation/ | `analyze_qwen_scale.py` | 63 | 0 |
| Tables 35-37 | RTS vs immediate; post hoc FSRR | reproduction/artifacts/reason_then_score_ablation/; `posthoc_saved_data/` | `analyze_rts_ablation.py`; `posthoc_saved_data/scripts/reasoning/` | 22 | 0 |
| Table 38 | Code acceptance, five judges | `code_evaluation/studies/legacy/` | `code_evaluation/reproduce_analysis.py` | 30 | 0 |
| Table 39 | 14-task HumanEval+ extension | `code_evaluation/studies/replication14/` | `code_evaluation/reproduce_controls.py` | 12 | 0 |
| Tables 40-41 | Held-out calibration | `code_evaluation/studies/calibration/` | `code_evaluation/reproduce_analysis.py` | 18 | 0 |
| Table 42 | Scale family and level-zero diagnostics | `posthoc_saved_data/outputs/capacity/` | `posthoc_saved_data/scripts/capacity/recompute_scale.py` | 16 | 0 |
| Table 43 | Second generator | reproduction/artifacts/arr_second_generator/ | `analyze_second_generator_from_scores.py` | 23 | 0 |
| Figure 1 | Overview (conceptual artwork) | — | not data-generated | — | — |
| Figure 2 | Reachability examples (illustrative curves) | — | `figures/make_figures.py` (`fig_theorem`) | 3 | 0 |
| Figure 3 | Accuracy vs TCE | reproduction/artifacts/{day1,day2,reason_then_score_ablation,reasoning_anchor}/ | `figures/make_figures.py` | 27 | 0 |
| Figure 4 | S3 oracle hierarchy | reproduction/artifacts/day3/ | `figures/make_figures.py` | 19 | 0 |
| Figure 5 | Within-model ablation by family | reproduction/artifacts/{day3,reason_then_score_ablation}/ | `figures/make_figures.py` | 9 | 0 |
| Figure 6 | TRR heatmap | reproduction/artifacts/{day3,labelswap,reason_then_score_ablation,reasoning_anchor}/ | `figures/make_figures.py` | 40 | 0 |

Narrative numbers in the text and appendices (Sections 5.1-5.4, Appendices B-G) add 462 further checks. In total 1408 numbers are checked; 3 do not match the printed value (see `docs/VALIDATION_SUMMARY.md`).

**Figures** are plotted by `figures/make_figures.py` from values written into the script. The checks compare every plotted value with the value recomputed from the data; they do not regenerate the image files.
