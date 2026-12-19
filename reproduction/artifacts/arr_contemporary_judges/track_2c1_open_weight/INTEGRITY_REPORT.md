# Integrity report: Phase 2C track 2C-1 (open-weight immediate readout)

> Release copy. Sections and bullets about drafting, approvals, credentials and infrastructure were removed; the scientific record is unchanged.

**Labels.** Post-submission and prospectively frozen. **Not blinded and not fresh-panel validation.** S3 and
every historical outcome on it were known.

## Order of events (UTC, 2026-11-27)

| Time | Event |
|---|---|
| ≈03:30 | Model selection rule, ranking and choice recorded (`selection/model_selection.json`, SHA-256 `a99092d4…`). Nothing had been downloaded or scored. |
| 03:14–03:25 | Pinned revision downloaded. The first attempt stalled in Xet; the second, over HTTP, succeeded. |
| 03:35–03:41 | Preflight, job 1253915: compatibility, coverage and repeatability on the first 128 rows. No comparative metric was computed and no subset margins were written. Status: PASS. |
| 03:43:27 | Protocol frozen (`frozen/c1_protocol.json`, SHA-256 `91bd8adcbd3f…`, 0 amendments). Pins every code file, the inputs, the render manifest, the preflight report, the model-selection record and the analysis-code and comparator hashes. |
| 04:00–04:05 | Main run, job 1253962. `freeze verified` printed before the model loaded. 2,916/2,916 finite rows. |
| after 04:05 | Frozen `c1_analyze.py` run locally (its hash matches the freeze). |

## Checks

- **Model and inputs.** Snapshot = pinned revision. Chat template SHA-256 `f0ba43f7…`, re-checked at run time.
  Every rendered prompt matched its frozen hash. User-message bytes are the original S3 manifest bytes.
- **Panel.** Truth was verified for all 2,916 rows: compliance transform, true boundary, and 96 nontrivial
  artifacts per family.
- **Labels.** Bare A and B (ids 32 and 33) are distinct single tokens at the scoring position on all rows.
- **Determinism.** Preflight repeat scoring gave max |ΔM| = 0 with no flips. The logit-difference vs
  log-prob-difference identity held to 4.7e-7.
- **Completeness.** Checked in the run itself (not inferred from Slurm status): 2,916 unique, finite rows. The
  output hash matches `raw/c1_run.json`.
- **Independent recompute.** The Phase 2B metric code matched the original pipeline on every shared count for
  all 8 judges. The original pipeline reproduces the published historical TR counts (14B 138, 72B 275).
- **Comparator files.** All seven match the hashes in their own frozen run records.

## Deviations and amendments

- **Amendments.** None. The protocol records `amendments: 0`, and nothing was changed after the freeze.
- **Fixed before the freeze.** The mock dry run found two wrong comparator file paths, which were fixed before
  anything was frozen. They were not amendments.
- **Preflight exception (recorded in the freeze).** On 36 of 128 preflight rows the top-1 token was not A or B.
  In the main run this was 33.2% of rows, and the token was "The" or "We". The readout was unchanged.
- **Exclusions and fallbacks.** No outcome-dependent exclusion, retry or model switch. The first-ranked model
  was used.
