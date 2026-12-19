# Integrity report: ARR RTS component ablation

> Release copy. Sections and bullets about drafting, approvals, credentials and infrastructure were removed; the scientific record is unchanged.

## Freeze

- **Preregistration.** `frozen/preregistration.json`, SHA-256
  `94c82e19d054b2c24672f4d5eefb430072d87d04ab0ede709fc83b939ed02ebc`, frozen 2026-11-26T19:50:17Z. It was
  written after the preflight PASS and before any main-run inference.
- **Inference before the freeze** was limited to the preflight: identity checks, plus repeat scoring of
  128-row C0 and C3 subsets for numerical tolerance. No condition was compared with history or with another
  condition.
- **Freeze checks before inference.** The frozen `cluster_run.py` refuses to run unless all of the following
  hold:
  - the preregistration hash verifies;
  - every one of the 12 `frozen_files` hashes matches;
  - `amendments == 0`.

  It printed `freeze verified` in every attempt that reached Python (jobs 1251080, 1253359 and 1253463).
- **Not blinded.** Historical H0 and HRTS outcomes were known to the authors, as the preregistration states.

## Amendments (both non-material; no outcome observed before either)

| ID | When (UTC) | What | Why non-material | Record |
|---|---|---|---|---|
| A1 r1 | 2026-11-27 00:58 | New launcher `cluster_run_a1.py`: casts token IDs to Python int, exits on error, runs the frozen `cluster_run.py` unchanged | Container type only. Values, inputs, conditions, seeds and settings unchanged | `amendments/amendment_A1.json` |
| A1 r2 | 2026-11-27 01:40 | Launcher installs the cast after vLLM's own imports | r1 broke the vLLM import; no other change | same file, `revision_history` |
| A2 | 2026-11-27 02:20 | `analyze_a2.py`: one-line merge fix, C4 selects `prompt_id, margin` | No change to metrics, tests, bootstrap stream or rules. The 12 CSVs written before the crash are byte-identical to the A2 outputs | `amendments/amendment_A2.json`, `analyze_a2.diff` |

- **Outcomes seen before A2.** Only a traceback had been seen. The partial CSVs from the crashed run were
  moved aside unread.

## Coverage and exclusions

- **Coverage.** Every condition has 2,916 of 2,916 finite margins. All 5,832 C5 generations reached the
  marker. No missing-data rule was triggered.
- **Exclusions.** None, outcome-dependent or otherwise. No retrospective hypotheses were added. Every
  descriptive analysis reported was listed in the preregistration.
- **Not prespecified.** The per-family C2 note and the attribution of the 3 C3/HRTS TR differences to the
  coverage family are descriptive readings of the frozen outputs. No new test was run.

## Output integrity

- **Raw outputs.** All 9 files in `raw/` match the SHA-256 values in `raw/run.json`.
- **Scoring inputs.** `preflight/scoring_inputs.parquet` matches both the freeze and `run.json`.
- **Analysis code.** `analyze.py` and `arr_common.py` match their frozen hashes. `SHA256SUMS.txt` lists
  every file in this folder.
