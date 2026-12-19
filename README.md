# FormalCRRC: Locating and Repairing Rubric Decision Boundaries in LLM Judges

Reproducibility artifact for the paper by Scott Piersall, Yang Gao, Shenyang Liu and Liqiang Wang.

FormalCRRC holds an evaluated artifact fixed and varies only the numeric threshold in a rubric. Because the artifact's compliance is known exactly, the correct verdict is known at every threshold. Three questions can then be answered separately: where the judge places the rubric boundary (TCE), whether some cutoff shared across thresholds can recover that boundary (TRR) or the full verdict sequence (FSRR), and how many errors remain under the best such cutoff (E*).

This repository contains code, experiment configurations, model provenance, and saved scores or verdicts for CPU-based numerical verification of the paper's results, **without a GPU, model downloads or API calls**. Enhanced benchmark test bodies and records embedding them are not redistributed; [docs/VALIDATION_SUMMARY.md](docs/VALIDATION_SUMMARY.md) lists exactly which reported numbers are recomputed from released files and which rest on withheld or historical evidence.

## Quick start (CPU only, about 15 minutes)

```bash
python -m venv .venv
. .venv/bin/activate                     # Windows: .venv\Scripts\activate
python -m pip install -r environment/requirements-analysis.txt
python reproduction/reproduce_all.py --work ../formalcrrc_check
```

The HumanEval+ analysis is a frozen script that refuses to run outside its recorded runtime (Python 3.12, `code_evaluation/requirements-analysis.txt`). To include it, create that environment and pass its interpreter:

```bash
python3.12 -m venv .venv312
.venv312/bin/python -m pip install -r code_evaluation/requirements-analysis.txt      # Windows: .venv312\Scripts\python
python reproduction/reproduce_all.py --work ../formalcrrc_check --python312 .venv312/bin/python
```

`--work` must name a folder that does not exist yet. Everything runs in copies inside it, so released files are never overwritten. The run ends with a summary line for each step and for each checked manuscript number; `../formalcrrc_check/REPORT.json` holds the details.

**Expected result** (with `--python312`): every step PASS except one that is BLOCKED by design, the raw-record re-validation of the second-generator study, whose records embed benchmark tests (without `--python312`, the HumanEval+ step is also BLOCKED). All 1,549 checked paper numbers MATCH the final paper; three table cells corrected between the pre-publication draft and the final paper are listed in [docs/VALIDATION_SUMMARY.md](docs/VALIDATION_SUMMARY.md). The run also verifies the frozen file inventories, runs the frozen test suite, regenerates Figures 2–6 and checks every relative link.

## Panel names: S1–S3 in the paper, `day1`–`day3` in the files

The paper calls its three synthetic panels S1, S2 and S3. The files use the names the panels had when the studies were run:

| Paper | Folder in this repository | Contents |
|---|---|---|
| S1 | `reproduction/artifacts/day1/` | First synthetic partition (seed 42) |
| S2 | `reproduction/artifacts/day2/` | Calibration (CAL, seed 43) and held-out test (TEST, seed 44) partitions |
| S3 | `reproduction/artifacts/day3/` | Third synthetic partition (seed 45); reused by the label swap, Qwen3 anchor, RTS, scale and later extensions |

The same names appear in script, test and record file names (for example `scripts/analyze_day3.py`, `RESULTS_DAY2.md`) and inside the saved records. They are kept unchanged because the frozen preregistrations, integrity manifests and test fixtures bind these exact paths and bytes by SHA-256; renaming them would break those checks. Release documentation uses S1–S3 throughout.

## What is where

| Path | Contents |
|---|---|
| [`reproduction/`](reproduction/README.md) | Synthetic studies S1–S3, label swap, Qwen3 anchor, original reason-then-score (RTS) study, Qwen2.5 7B–72B scale, controlled RTS ablation, IBM Granite-4.2-30B, GPT-5.5 (verdict level), Llama-3.1-8B second generator, endpoint comparator, post hoc analyses, and `reproduce_all.py` |
| [`code_evaluation/`](code_evaluation/README.md) | MBPP+ and HumanEval+ code-evaluation package: scores, truth, protocols, analysis and its own integrity check (`python verify.py`) |
| [`code_evaluation_inputs/`](code_evaluation_inputs/README.md) | Model-generated programs, truth bindings and Stage A/B records for the MBPP+ and HumanEval+ studies |
| [`protocols/`](protocols/index.json) | Exact prompt templates, the RTS v2 scaffold and the protocol index cited in Appendix F.5 |
| `posthoc/diagnostics/` | The strict-margin diagnostics cited in Appendix F.6 |
| [`provenance/models.json`](provenance/models.json) | Every model with its exact revision and the release file that records it; [`provenance/qwen2.5-72b-instruct.json`](provenance/qwen2.5-72b-instruct.json) is the full record for the 72B extension |
| [`figures/make_figures.py`](figures/make_figures.py) | Plotting script for Figures 2–6 (see [docs/RESULTS_CROSSWALK.md](docs/RESULTS_CROSSWALK.md)) |
| [`docs/`](docs/) | Experiment index, model overview, data provenance, reproduction guide, table/figure crosswalk, validation summary, release transformations |

## Evidence classes

The paper distinguishes three kinds of evidence, and so does this repository ([docs/EXPERIMENT_INDEX.md](docs/EXPERIMENT_INDEX.md)):

1. **Original experiments**, preregistered before inference (S1–S3, label swap, Qwen3 anchor, RTS), plus the original code studies.
2. **Prospectively specified extensions**, frozen before their own inference runs but with baseline outcomes already known: Qwen2.5-72B, the controlled RTS ablation, Granite-4.2-30B, GPT-5.5 and the second generator. Their panels are reused, so they support paired comparisons, not independent-panel validation.
3. **Post hoc analyses** of saved data, labelled as such.

## Limits of what is released

- **No model weights.** Revisions are pinned in `provenance/models.json`; optional re-inference instructions are in [docs/REPRODUCTION.md](docs/REPRODUCTION.md).
- **No enhanced benchmark tests.** HumanEval+/MBPP+ test bodies, problem text and anything that embeds them (judge prompts, raw judging records, execution receipts) are not redistributed; see [docs/DATASET_PROVENANCE.md](docs/DATASET_PROVENANCE.md). The released scores and truth labels support the paper's metrics; a small set of reported counts, timings and planning figures rests on records that are not released, and [docs/VALIDATION_SUMMARY.md](docs/VALIDATION_SUMMARY.md) names each one.
- **GPT-5.5 is evaluated at the verdict level only.** Both label probabilities were returned for 40 of 5,832 conditions, so margin-based metrics are not identified and not reported.
- Infrastructure identifiers (cluster user, host and node names, machine paths), reviewer pseudonyms and internal authorization notes were replaced by placeholders in copied records; scientific fields are unchanged. Frozen checksums were not regenerated: [`reproduction/REDACTION_HASHES.json`](reproduction/REDACTION_HASHES.json) maps each frozen hash to its release hash, [`reproduction/run_frozen.py`](reproduction/run_frozen.py) explains how they are checked, and [docs/RELEASE_TRANSFORMATIONS.json](docs/RELEASE_TRANSFORMATIONS.json) lists every changed file.
- A few internal design notes and cluster job logs listed in frozen inventories are not distributed; [`reproduction/validation/RELEASE_EXCLUSIONS.json`](reproduction/validation/RELEASE_EXCLUSIONS.json) declares each one with its recorded hash.

## Licences

Original code: MIT ([LICENSE](LICENSE)). Original synthetic data and saved results: CC BY 4.0 ([DATA_LICENSE.md](DATA_LICENSE.md)). Models, benchmarks and model outputs keep their own terms ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

## Citation

If you use this artifact, please cite the paper. Software citation metadata for release `v1.0.0` of <https://github.com/ScottPiersall/FormalCRRC-artifact> is in [CITATION.cff](CITATION.cff).
