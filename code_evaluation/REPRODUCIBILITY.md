# Reproduction scope

## Tested CPU path

The release entry points consume saved score-level data and frozen settings. They recompute numerical analyses, check missingness and task denominators, and compare against saved outputs. They do not regenerate model responses or re-execute benchmark candidates. Use the two recorded dependency environments; installing the newest available packages is not the recorded environment.

The MBPP adapter uses the original `statistics_core.py` and `reporting.py`. It strips response text, token IDs, scheduling metadata, and machine identities from result receipts while preserving margins, status, and protocol diagnostics. The full original raw-request hash/token audit is not repeated by the compact reproduction.

The historical analysis adapter changes only the source import path and case-output destination. The calibration adapter replaces the original source-freeze validation with this export's manifest validation; folds, fitting rules, score data, bootstrap settings, and statistical code are retained. Synthetic and code-control adapters recompute metrics from compact exports and compare against saved values. Code-control trace parsing and token likelihood audits require omitted raw evidence.

## Fresh inference

Optional non-English historical report prose is omitted in 15 reference-source files; English notices point to the numerical outputs and this guide. The final inclusion and sanitization scope is documented in `SCOPE.md`. They do not translate or replace scientific outputs. Current release documentation and reproduction commands are in English.

Research source is included under `code/` and `inference/`; protocol snapshots include model names/revisions, templates, generation settings, and selection definitions. These historical pipeline scripts are reference implementations and are not the tested top-level CPU commands.

A fresh run additionally requires the upstream datasets/test suites, model access and pinned weights/tokenizers, compatible GPU software, the recorded candidate-execution container, and an adapted local or cluster configuration. Historical absolute paths/account names are replaced with placeholders. Original freeze manifests bind original bytes and must not be silently repurposed for new or anonymized inputs. Construct new output directories and new manifests for new experiments.

## Excluded from this package

- Git history, author identities, machine/account paths, SSH configuration, operational logs, and local caches.
- Duplicate handoff archives, draft manuscripts, private review discussions, and workstation tools.
- Model weights, raw benchmark prompts/test bodies, tokenized prompts, and full response traces containing benchmark content.
- Original raw-evidence integrity claims that cannot be rechecked from the reduced package.

Original files remain in the source workspace. Their local mapping is not distributed. This package is not a replacement for archival preservation of those originals.

## Interpretation

The independent MBPP extension has 276 fixed tasks and 33 partial-correct candidates. The two judges and paired templates/readouts do not multiply the independent task count. Keep missing observations and protocol failures visible. A nonsignificant comparison is not evidence of equivalence. Saved historical protocols and newer corrected protocols must not be pooled as interchangeable experiments.
