# Llama-3.1-8B second generator (prospectively specified extension, not blinded)

Llama-3.1-8B-Instruct generated one program for each of the original 276 MBPP+ tasks. The tests, Qwen2.5-14B judge, rubric and judging protocol were unchanged.

| Qwen2.5-14B, partial programs (RTS minus immediate) | Mistral programs (original) | Llama programs |
|---|---:|---:|
| Programs generated / partial | 276 / 33 | 276 / 28 |
| Complete pairs | 33 | 27 |
| Accuracy | +12.8 pp | +6.6 pp |
| FSRR | -21.2 pp | -7.4 pp |
| E* | +0.788 | +0.741 |
| E* Holm-adjusted p | .0066 (6 tests) | .0252 (3 tests) |

**Missing data.** 20 RTS conditions ended in terminal protocol failures, one of them on a partial task. They are never imputed. Results use complete pairs and also give full-population bounds.

**How to read it.** This tests sensitivity to the generator, not how representative the results are of other models or tasks. Samples are small, and 14 partial tasks appear in both studies. The two columns are not a causal comparison of generators.

## Files

- `MODEL_SELECTION.md`, `selection/`, `frozen/`, `generation/` (freeze, preflights and model inventory; requests are not included), `amendments/` (A1, A2)
- `candidates/`: all 276 programs, with hashes checked against `package/data/candidate_truth_bindings.json`
- `package/`: the judge package manifest, configurations, bindings, candidate-freeze record (`package/audit/`) and scientific code. The cluster job-control gate (`gates.py`) is not included.
- `harness_regression_result.json`: the test harness gave identical results for all 276 original Mistral programs
- `derived/score_records.json`: **derived** scores for all 4,968 conditions, including failures, each with its source record's hash
- `results/results.json` (original output, including per-task results and bounds), `TRUTH_AND_COVERAGE_AUDIT.md`, `INTEGRITY_REPORT.md`

**Not included:** the raw judging records, judge inputs, test cases, execution receipts and generation records, because they contain benchmark text or tests (`DATASET_PROVENANCE.md`). As a result, margins cannot be re-checked against raw model responses here.

**Reproduce:** `python -I analyze_second_generator_from_scores.py OUT_DIR` from `reproduction/`. It runs the frozen statistics code and replaces only the step that loads the records.
