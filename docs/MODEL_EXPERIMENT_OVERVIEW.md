# Model-by-experiment overview

Evidence classes: **O** = original experiment; **P** = prospectively specified extension, frozen before its inference run (not blinded, reused panels); **H** = post hoc analysis of saved data.

Synthetic panels: each has 324 artifacts x 9 thresholds = 2,916 conditions; 288 artifacts have a nontrivial boundary. S2 uses separate CAL and TEST panels. Panel folders keep their original names: `day1` = S1, `day2` = S2, `day3` = S3. `R/` = `reproduction/`, `CE/` = `code_evaluation/`.

| Class | Experiment | Model (role) | Revision | Data and sample size | Scoring | Data | Script |
|---|---|---|---|---|---|---|---|
| O | S1, S2, S3, label swap | Qwen/Qwen2.5-14B-Instruct (judge) | `cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8` | S1, S2 CAL/TEST, S3; 2,916 conditions each | Immediate A/B next-token logits, bf16 | `R/artifacts/day1..day3`, `labelswap` | `R/scripts/analyze_day1.py` to `analyze_day3.py`, `analyze_labelswap.py` |
| O | same | meta-llama/Llama-3.1-8B-Instruct (judge) | `0e9e39f249a16976918f6564b8830bc894c89659` | same | same | same | same |
| O | same | mistralai/Mistral-7B-Instruct-v0.3 (judge) | `c170c708c41dac9275d15a8fff4eca08d52bab71` | same | same | same | same |
| O | same | google/gemma-2-9b-it (judge) | `11c9b309abf73637e4b6f9a3fa1e92e615547819` | same | same | same | same |
| O | Native reasoning anchor | Qwen/Qwen3-30B-A3B-Thinking-2507 (judge; unmatched protocol) | `144afc2f379b542fdd4e85a1fcd5e1f79112d95d` | S3, 2,916 | Score after native reasoning | `R/artifacts/reasoning_anchor` | `R/scripts/analyze_reasoning_anchor.py` |
| O | Original RTS | Qwen2.5-14B (judge) | `cf98f3b3...` | S3, 2,916 | One sampled trace per condition (T = .6, top-p .95, top-k 20), then scored | `R/artifacts/reason_then_score_ablation` | `R/scripts/analyze_rts_ablation.py` |
| O | Scale ablation | Qwen/Qwen2.5-7B-Instruct | `a09a35458c702b33eeacc393d103063234e8bc28` | S3, 2,916 | Immediate logits | `R/artifacts/qwen_scale_ablation` | `R/scripts/analyze_qwen_scale.py` |
| O | Scale ablation | Qwen/Qwen2.5-32B-Instruct | `5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd` | S3, 2,916 | Immediate logits | same | same |
| O | MBPP+ (primary code study) | Mistral-7B-v0.3 (generator and judge); Qwen2.5-14B (judge) | as above | 276 tasks, one program each, 33 partial; 8 tests per task | Immediate and greedy RTS | `CE/studies/mbpp`; programs in `code_evaluation_inputs/` | `CE/reproduce_mbpp.py` |
| O | HumanEval+ (exploratory) | Five-judge panel, plus the 14-task extension; Mistral-7B-v0.3 generator | in `CE/protocols/` | 83 main-panel programs (23 partial); 14 extension tasks | Several protocols; see `CE/protocols/index.json` | `CE/studies/legacy`, `code_controls`, `replication14` | `CE/reproduce_analysis.py`, `CE/reproduce_controls.py` |
| P | 72B capacity extension | Qwen/Qwen2.5-72B-Instruct (judge) | `495f39366efef23836d0cfae4fbe635880d2be31` | S3, 2,916 | Immediate logits, same readout | `R/artifacts/qwen72_scale_extension` | `R/scripts/analyze_qwen72.py` |
| P | RTS component ablation | Qwen2.5-14B (judge) | `cf98f3b3...` | S3, 2,916 per condition (C0-C4, C4N); 5,832 new sampled traces (C5a, C5b) | One engine and one scorer for all new conditions | `R/artifacts/arr_rts_component_ablation` | `R/scripts/arr_rts_component_ablation/analyze_a2.py` |
| P | Contemporary open-weight judge | ibm-granite/granite-4.2-30b (judge) | `9e668ce1c538387ef24d3644e9b0606647762636` | S3, 2,916 | Immediate logits of the two labels | `R/artifacts/arr_contemporary_judges/track_2c1_open_weight` | `R/scripts/arr_contemporary_judges/c1_analyze.py` |
| P | Proprietary judge | OpenAI `gpt-5.5-2026-04-23` (reasoning effort none, temperature 0) | API snapshot; determinism not guaranteed | S3, 2,916 direct + 2,916 RTS | **Text verdicts only** | `R/artifacts/arr_contemporary_judges/track_2c2_proprietary` | `R/scripts/arr_contemporary_judges/c2_analyze.py` |
| P | Second generator | meta-llama/Llama-3.1-8B-Instruct (generator); Qwen2.5-14B (judge) | `0e9e39f2...`; `cf98f3b3...` | The same 276 tasks, 28 partial programs, 27 complete pairs | Original MBPP+ judging protocol | `R/artifacts/arr_second_generator` | `R/analyze_second_generator_from_scores.py` |
| H | Scale, predicate-family and level-zero analyses | Qwen2.5 7B-72B | as above | S3 saved scores | none (saved data) | `R/posthoc_saved_data/outputs/capacity` | `R/posthoc_saved_data/scripts/capacity` |
| H | Accuracy and Brier as predictors of unrecoverability | Four original judges | as above | S3 saved scores | none | `.../outputs/discrimination` | `.../scripts/discrimination` |
| H | Code-evaluation diagnostics | Original code judges | as above | Saved code scores | none | `.../outputs/code_eval` | `.../scripts/code_eval` |
| H | Saved RTS traces | Qwen2.5-14B, Qwen3 | as above | 2,916 traces each | none | `.../outputs/reasoning` | `.../scripts/reasoning` |

**GPT-5.5 is evaluated with verdict-level diagnostics only** (accuracy, TCE, exact boundary, reversals). The API returned log-probabilities for both labels on 40 of 5,832 conditions, so TRR, FSRR, E*, Brier and other margin-based metrics are not identified and are not reported. No probability was imputed.
