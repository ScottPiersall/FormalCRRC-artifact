# Phase 2D truth and coverage audit

**Labels.** POST-SUBMISSION, PROSPECTIVELY FROZEN, NOT BLINDED, REUSED 276-TASK PANEL.

## 1. Harness regression (before any new candidate was executed)

The recovered harness re-executed all 276 **original** Mistral candidates in the pinned container:
- **Pass bits:** 276 of 276 identical to the frozen Stage B bindings (`a9d3c10c…`), bit-exact for all 8 tests of every task.
- **Distribution:** 144 at z = 0, 33 partial, 99 at z = 8. This is the original realized population.
- **Status:** all 276 reliable; 0 mismatches.

Record: `harness_regression_result.json`; receipts are in `harness_regression/`.

## 2. Candidate generation (Llama-3.1-8B-Instruct @ 0e9e39f2; frozen protocol `041f0176…`)

| Item | Value |
|---|---|
| Requests | 276/276 completed in one job (1254261, 26 m 29 s). No request was retried or regenerated. |
| Output tokens | 71,441 in total; median 235.5 per candidate (the original Mistral run produced 67,620 in total) |
| Truncated at the 1,024-token cap | 3: Mbpp/633, Mbpp/69, Mbpp/771. All are preserved, and all scored z = 0. |
| Extraction | All 276 responses contained a code fence; no extracted program was empty. The original rule was applied, with no repair. |
| Candidate freeze | `package/data/truth_inputs.json` `9d548597…` and `package/audit/candidate_freeze.json`, written **before** any candidate code ran |

## 3. Truth execution

The original harness ran in the pinned `python@sha256:80f5d259…` image: no network, read-only root, uid 65534, two verifiers.

| Item | Value |
|---|---|
| Tasks with reliable truth | **276/276**, each on the first attempt. No verifier disagreement and no infrastructure failure. |
| Per-test receipts (16 per task) | ok 3,124; candidate_exception 1,284; candidate_timeout 8. All are program outcomes; none is an infrastructure failure. |
| Distribution of z (tests passed out of 8) | z = 0: **81**; z = 1: 4; z = 2: 1; z = 3: 3; z = 4: 8; z = 5: 0; z = 6: 7; z = 7: 5; z = 8: **167** |
| **Partial programs (1 ≤ z ≤ 7)** | **28 / 276 = 10.1%**, Wilson 95% CI [7.1%, 14.3%] |
| Truth binding | `package/data/candidate_truth_bindings.json` `b164000b…`, frozen before any judge inference (package manifest `1ccc6ba0…`) |

## 4. Comparison with the original generator (descriptive)

The tasks and tests are the same. The programs, and therefore the partial subsets, differ.

| | Mistral-7B-v0.3 (original) | Llama-3.1-8B (Phase 2D) |
|---|---|---|
| z = 0 | 144 | 81 |
| Partial (1–7) | 33 (12.0%; Wilson CI [8.6%, 16.3%]) | 28 (10.1%; Wilson CI [7.1%, 14.3%]) |
| z = 8 | 99 | 167 |
| Mean z | 3.32 | 5.29 |

**Overlap.** Only **14** tasks are partial under both generators. The two primary populations are largely different
programs on partly different tasks, so a difference between the studies cannot be attributed to generator identity.

**Small sample.** With 28 partial programs (< 30), the frozen protocol requires that low precision be emphasised and
that the endpoints be interpreted descriptively. This is not a failure to reproduce. No sample-size extension or
regeneration is permitted.
