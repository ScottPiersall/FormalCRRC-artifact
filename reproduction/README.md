# Reproduction workspace

A self-contained copy of the synthetic studies, prospectively specified extensions and post hoc analyses. It keeps the original directory names (`day1` = S1, `day2` = S2, `day3` = S3) so that the frozen scripts run **unchanged**.

## Reproduce everything (CPU only; no inference, network or API calls)

```bash
python -m pip install "numpy>=1.26" "pandas>=2.1" "pyarrow>=14" "scipy>=1.11" "matplotlib>=3.8"
python reproduction/reproduce_all.py --work ../formalcrrc_check   # run from the repository root; the folder must not exist
```

Use Python 3.11 or later. Everything runs in a separate copy, so released files are never overwritten. `REPORT.json` in the work folder gives each step's status and each reported number beside its recomputed value.

**Expected BLOCKED steps:**
- **Second generator, raw-evidence check.** The raw judging records contain benchmark tests that are not redistributed. The statistics are recomputed from the derived scores instead.
- **HumanEval+ tables**, unless you pass `--python312` with a Python 3.12 interpreter that has `code_evaluation/requirements-analysis.txt` installed. That package checks versions exactly.

`reproduce_mbpp.py` also needs the numpy version pinned in `code_evaluation/requirements-mbpp.txt`. With another version, it stops and the step is reported as FAIL.

## Run one analysis (work on a copy; these scripts write into `artifacts/`)

| Experiment | Command, run from this directory |
|---|---|
| S1, S2, S3 | `python run_frozen.py scripts/analyze_day1.py` (or `day2`, `day3`) |
| Label swap, Qwen3 anchor, RTS | `python run_frozen.py scripts/analyze_labelswap.py` (or `analyze_reasoning_anchor.py`, `analyze_rts_ablation.py`) |
| Qwen2.5 scale; 72B | `python run_frozen.py scripts/analyze_qwen_scale.py`; `python run_frozen.py scripts/analyze_qwen72.py` |
| RTS component ablation | `python -I scripts/arr_rts_component_ablation/analyze_a2.py .` |
| Granite | `python -I scripts/arr_contemporary_judges/c1_analyze.py .` |
| GPT-5.5 | `python -I scripts/arr_contemporary_judges/c2_analyze.py .` |
| Second generator | `python -I analyze_second_generator_from_scores.py OUT_DIR` |

**Tests and inventories** (needs pytest; `reproduce_all.py` runs both): see [`../docs/REPRODUCTION.md`](../docs/REPRODUCTION.md#1-verification-cpu-only-no-gpu-model-downloads-network-or-api-calls). Expect 1,340 passed and 8 deselected; the eight deselected inventory tests are replaced by `validation/verify_frozen_inventories.py`, which verifies every released file listed in the twelve frozen inventories, directly or through `REDACTION_HASHES.json`, and checks each absent file against `validation/RELEASE_EXCLUSIONS.json`.

`run_frozen.py` explains how the frozen checksums work with redacted files. The GPU and API scripts are included as a record of the methods. They are not needed here and contain placeholders. Some also refer to files that are not released.
