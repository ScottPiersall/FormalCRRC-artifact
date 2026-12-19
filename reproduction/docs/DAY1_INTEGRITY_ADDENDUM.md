# Day-1 integrity addendum

**Issued:** during the FormalCRRC Day-2 pre-inference audit
**Status:** additive — nothing in the Day-1 record is corrected in place
**Machine-readable form:** `artifacts/day1/integrity_addendum.json`

`artifacts/day1/integrity_manifest.json` and `docs/RESULTS_DAY1.md` are left
exactly as written. This addendum supplies correctly computed figure hashes and
records the defect for the historical record.

---

## 1. The defect

`docs/RESULTS_DAY1.md`, section 22 (Reproducibility and integrity summary),
line 444, reports:

```text
| figures (combined) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
```

That digest is the SHA-256 of the **empty byte string**. It is what the combined
figure hash evaluates to when the file list is empty — despite all five figures
existing on disk at the time the document was published.

## 2. Root cause

The combined figure hash is computed by
`provenance.hash_directory("figures/day1", "*.png")`, which globs the directory
at call time. Day 1 ran the pipeline in this order:

| Step | Command | State of `figures/day1/` |
|---|---|---|
| 1 | `verify_day1_integrity.py` | **empty** — figures not yet rendered |
| 2 | `analyze_day1.py` | five figures written |
| 3 | `write_results_day1.py` | reads the manifest from **step 1** |
| 4 | `verify_day1_integrity.py --final` | manifest rebuilt, figures hashed correctly |

`write_results_day1.py` reads `integrity_manifest.json` from disk. At step 3 the
newest manifest on disk was the one built at step 1, before any figure existed.
The results document therefore quoted an empty-input digest, and step 4 rebuilt
the manifest correctly but did not regenerate the document.

Two contributing weaknesses:

- **A hash over an empty list was produced silently.** `hash_directory` returned
  `sha256("")` rather than refusing. Nothing signalled that it had hashed
  nothing.
- **A stale read went unnoticed.** The results generator consumed an artifact
  that a later stage would overwrite, with no check that the manifest it read
  was current.

## 3. What was and was not affected

| | |
|---|---|
| `artifacts/day1/integrity_manifest.json` | **Correct.** Records 5 figures, combined `08ebad3d7066bd81…`. The final `--final` run rebuilt it after the figures existed. |
| `docs/RESULTS_DAY1.md` line 444 | **Wrong.** Quotes the empty-input digest. |
| Every other hash in the results document | Unaffected — dataset, preregistration, raw scores, metrics, bootstrap, summary and source-tree digests were all written before the results document was generated and are correct. |
| Any Day-1 scientific outcome | **Unaffected.** No metric, probability, interval or figure depends on this value. It is a provenance label. |
| The figures themselves | Unaffected. All five are present and unmodified. |

## 4. Corrected figure hashes

Recomputed during this audit and recorded in
`artifacts/day1/integrity_addendum.json`:

| Figure | SHA-256 |
|---|---|
| `figures/day1/figure1_concept.png` | see addendum |
| `figures/day1/figure2_boundary_aligned_curves.png` | see addendum |
| `figures/day1/figure3_mvr_distributions.png` | see addendum |
| `figures/day1/figure4_tce_distributions.png` | see addendum |
| `figures/day1/figure5_model_family_heatmap.png` | see addendum |

Combined digest over the deterministically ordered `(path, sha256)` listing:
recorded in the addendum as `combined_sha256`. The per-figure digests are
recorded there in full rather than duplicated here, so there is exactly one
authoritative copy.

The combined-hash definition used is:

> SHA-256 over newline-joined `<repo-relative path>:<sha256>` entries, sorted by
> path. **An empty file list is refused.**

## 5. Fix carried into Day 2

`formalcrrc.day1_audit.combined_hash` raises `ValueError` on an empty file list
rather than returning `sha256("")`, and the Day-2 integrity manifest hashes each
figure explicitly with a non-empty assertion. The Day-2 test suite asserts that
the figure list is non-empty before a combined digest is produced.

Day 2 also generates its results document *after* its final integrity manifest,
so the stale-read ordering cannot recur.

## 6. Historical record

- The original manifest is unchanged.
- `docs/RESULTS_DAY1.md` is unchanged, including the incorrect digest.
- This addendum and `artifacts/day1/integrity_addendum.json` are the only
  additions, and neither overwrites anything.

```text
DAY1_INTEGRITY_ADDENDUM = COMPLETE
```
