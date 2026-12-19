# Day-1 provenance audit

**Issued:** during the FormalCRRC Day-2 pre-inference audit
**Machine-readable form:** `artifacts/day2/day1_audit_findings.json`, key
`issue_b_source_provenance`

---

## The question

> Did any post-preregistration source modification change the definition or
> computation of Day-1 scientific outcomes?

## The answer

**No.**

```text
DAY1_PROVENANCE = CLEAN
```

Every file that computes a Day-1 number is byte-identical at the preregistration
freeze and at the final integrity check, and every inference run independently
pins the code it executed to the frozen hashes.

---

## 1. Why the two recorded tree hashes differ

The Day-1 record contains two source-tree digests that do not match:

| Record | Tree SHA-256 | Files covered |
|---|---|---|
| `preregistration.json` → `source_manifest_at_freeze` | `bcb5ca6a1c23fd83…` | 12 |
| `integrity_manifest.json` → `source_manifest` | `0d5c8b6cc0067ad7…` | 13 |

The difference is **entirely a difference of file list, not of file content.**

The freeze manifest covers the 12 paths in `config.ANALYSIS_CODE_PATHS`. The
final integrity manifest deliberately covers those 12 **plus**
`scripts/figures_day1.py`. Comparing the 12 shared entries pairwise:

| File | freeze == final |
|---|---|
| `src/formalcrrc/config.py` | yes |
| `src/formalcrrc/predicates.py` | yes |
| `src/formalcrrc/dataset.py` | yes |
| `src/formalcrrc/prompts.py` | yes |
| `src/formalcrrc/scoring.py` | yes |
| `src/formalcrrc/metrics.py` | yes |
| `src/formalcrrc/bootstrap.py` | yes |
| `src/formalcrrc/provenance.py` | yes |
| `scripts/generate_day1_dataset.py` | yes |
| `scripts/run_day1_inference.py` | yes |
| `scripts/analyze_day1.py` | yes |
| `scripts/verify_day1_integrity.py` | yes |

**Files changed between freeze and final: none.**

## 2. Independent confirmation from the run records

Each of the four inference jobs wrote its own source manifest over the four
files it actually used (`config.py`, `prompts.py`, `scoring.py`,
`run_day1_inference.py`). All four match the freeze manifest exactly:

| Run record | files pinned | all match freeze |
|---|---|---|
| `llama3_1_8b_instruct_run.json` | 4 | yes |
| `mistral_7b_instruct_v0_3_run.json` | 4 | yes |
| `gemma_2_9b_it_run.json` | 4 | yes |
| `qwen2_5_14b_instruct_run.json` | 4 | yes |

This is the stronger statement: not merely that the files were unchanged when
the analysis ran, but that the bytes present *during each GPU job* were the
frozen bytes.

## 3. The dirty working tree at freeze

`preregistration.json` records `git_at_freeze = {commit: acdaf8347ddd…,
clean: false}`. The freeze therefore happened against a working tree that had
uncommitted changes. Those changes were committed about one minute later as
`e37cb78`.

This is a **recording artefact, not a provenance gap.** The preregistration
pins the analysis code by *content hash*, not by commit id, and those hashes
match the code that ran. The commit id is supplementary context. The relevant
timeline:

| Time (UTC) | Event |
|---|---|
| 16:59:27 | `acdaf83` — pipeline, dataset, protocol docs committed |
| ~17:05–17:20 | label-token defect found and corrected; audit re-run |
| **17:20:38** | **preregistration frozen** (`8b76c80d…`), source hashes recorded |
| 17:21:42 | `e37cb78` — commits the freeze plus the already-applied corrections |
| 17:26–17:35 | four inference jobs (SLURM 797600–797603) |
| 17:38:49 | `410dcc7` — results and generated artifacts |

## 4. Classification of every post-`acdaf83` change

Two commits follow `acdaf83`. Each changed file is classified below, with
whether it can affect a Day-1 scientific outcome.

### `e37cb78` (17:21:42) — captures the pre-freeze working tree

| File | Category | Affects an outcome? |
|---|---|---|
| `src/formalcrrc/scoring.py` | inference implementation | Pinned identical at freeze **and** in all four run records. The change (label-token continuation resolution) was applied *before* the freeze and is the code that ran. |
| `src/formalcrrc/config.py` | inference implementation | Pinned identical at freeze. Added `SCORING_LABEL_RESOLUTION`; no metric constant altered. |
| `src/formalcrrc/prompts.py` | inference implementation | Pinned identical at freeze. Added `label_reference_message()`. Prompt template hash unchanged — see §5. |
| `scripts/run_day1_inference.py` | inference implementation | Pinned identical at freeze and in all run records. |
| `scripts/audit_environment.py` | infrastructure | Pre-inference availability gate. Its output, `model_provenance.json`, was regenerated *before* the freeze and is pinned by the preregistration. |
| `scripts/verify_label_tokens.py` | infrastructure | New pre-inference tokenizer check. Computes no outcome. |
| `slurm/verify_labels.sbatch` | infrastructure | New job file. Computes no outcome. |
| `scripts/freeze_day1_preregistration.py` | output artifact generation | Produces the preregistration itself; ran once, before inference. |
| `scripts/verify_day1_ready.py` | infrastructure | Fail-closed readiness gate. **Modified after the freeze** — see §6. |
| `scripts/write_results_day1.py` | output artifact generation | Reads finished artifacts; computes no metric. |
| `tests/test_scoring.py` | infrastructure | Test coverage for the corrected label resolution. |

### `410dcc7` (17:38:49) — results

| File | Category | Affects an outcome? |
|---|---|---|
| `scripts/write_results_day1.py` | documentation only | Added the interpretive `NARRATIVE` text and one limitations bullet, after the analysis had run. Prose only. |
| `artifacts/day1/**`, `figures/day1/**`, `docs/RESULTS_DAY1.md` | output artifact generation | Generated outputs, not source. |

### Files that compute Day-1 metrics

`predicates.py`, `dataset.py`, `metrics.py`, `bootstrap.py`, `provenance.py`,
`generate_day1_dataset.py`, `analyze_day1.py` and `verify_day1_integrity.py`
were **last modified in `acdaf83`** and appear in neither post-freeze diff. The
formal truth functions, the metric definitions, the bootstrap and the analysis
driver were untouched from before the freeze through to the end of Day 1.

`scripts/figures_day1.py` — the one file present in the final manifest but not
the freeze manifest — was also introduced in `acdaf83` and never modified
afterwards. Its absence from the freeze manifest reflects the composition of
`ANALYSIS_CODE_PATHS`, not a later edit.

## 5. Prompt template continuity

The preregistered prompt template hash and the current one agree:

```text
preregistered: e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14
current      : e5f3c5ba3dfd1ccaca0655307d8ad254598a17184c7ae40dfde63c1f660cae14
```

Adding `label_reference_message()` to `prompts.py` did not touch
`PROMPT_TEMPLATE`. Day 2 reuses this template byte-identically.

## 6. The one post-freeze source modification

`scripts/verify_day1_ready.py` was edited after the freeze: a `check_label_tokens`
gate was defined and wired into `main()`, and a display-string bug in its output
was fixed.

This file is a **pre-inference readiness gate**. It is not in
`ANALYSIS_CODE_PATHS`, it computes no metric, and it produces no artifact
consumed by the analysis. The change made the gate *stricter* — it added a
blocking check that the scored label token matches the token each model must
actually emit — and the gate passed with the full four-model panel before any
inference job was submitted.

A stricter pre-inference gate cannot change the definition or computation of an
outcome. It can only refuse to let inference start.

## 7. Conclusion

```text
DAY1_PROVENANCE = CLEAN
DAY2_INFERENCE  = NOT BLOCKED by provenance
```

No post-preregistration source modification changed the definition or
computation of any Day-1 scientific outcome. The evidence is content hashes, not
narrative: the twelve preregistered analysis files are byte-identical at freeze
and at final integrity, and all four GPU jobs independently pinned their code to
the same hashes.

Two record-keeping weaknesses are noted for future runs, neither of which
affects Day-1 results:

1. The preregistration records a commit id whose working tree was dirty. Pinning
   by content hash saved this; recording only a commit id would not have.
2. The freeze manifest and the final integrity manifest cover different file
   lists, which makes their tree digests look like a change when none occurred.
   Day 2 uses a single, identical file list for both.
