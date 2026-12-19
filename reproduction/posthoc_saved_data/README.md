# Post hoc analyses of saved data

**Post hoc and descriptive.** These were not preregistered, and no new model inference was run. Run the commands from `reproduction/`. Each `OUT` folder must already exist.

| Analysis | Command | Released output |
|---|---|---|
| 7B-72B scale, predicate families, level zero, inversions and ties | `python -I posthoc_saved_data/scripts/capacity/recompute_scale.py . OUT` | `outputs/capacity/` |
| Accuracy and Brier as predictors of unrecoverability | `python -I posthoc_saved_data/scripts/discrimination/posthoc_conventional_predict_tr0.py artifacts OUT.json` | `outputs/discrimination/` |
| MBPP+ and HumanEval+ recomputation and diagnostics | `python -I posthoc_saved_data/scripts/code_eval/recompute_code_eval.py ../code_evaluation OUT` | `outputs/code_eval/` |
| Saved RTS and Qwen3 traces | `python -I posthoc_saved_data/scripts/reasoning/rts_saved_output_analysis.py . OUT ../code_evaluation` | `outputs/reasoning/` |
| Coarse-grid check of RTS margins | `python -I posthoc_saved_data/scripts/reasoning/rts_coarse_grid_check.py . OUT` | `outputs/reasoning/coarse_grid_check.json` |

**Note on the 72B results:** the input scores come from a prospectively specified extension; only the scale, family and level-zero breakdowns are post hoc.
