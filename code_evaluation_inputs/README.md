# Inputs to the original code evaluation

These files add to `code_evaluation/`, which is kept exactly as packaged.

| Path | Contents |
|---|---|
| `mbpp_plus_original/stage_a/` | Stage A manifest and released Stage A records. Some manifest entries are withheld or redacted. |
| `mbpp_plus_original/stage_b/` | Stage B manifest, configurations, candidate-truth bindings and selected result records. The code is in `code_evaluation/inference/mbpp/`. |
| `mbpp_plus_original/candidates/` | All 276 Mistral-generated programs. Each file's SHA-256 equals `candidate_sha256` in the bindings. |
| `mbpp_plus_original/truth_harness/` | Code used to prepare and run the truth tests |
| `humaneval_plus/main_panel/` | 83 programs, plus `truth.jsonl`, whose hash is recorded in the authenticated package |
| `humaneval_plus/replication14/` | 14 programs that match hashes in `code_evaluation/studies/replication14/truth.jsonl` |

**Withheld:** task text, tests, judge prompts and execution receipts, because permission to redistribute the enhanced tests is not settled. Some internal records are also withheld (see `DATASET_PROVENANCE.md`). The manifests still list the original hashes. A withheld file will be missing, and a redacted one will not match its original hash.
