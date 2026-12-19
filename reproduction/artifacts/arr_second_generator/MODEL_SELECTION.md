# Phase 2D model selection (recorded before any generation)

The machine-readable record is `selection/model_selection.json` (SHA-256
`3012b37057e3da51a39d58a1e945b4fcde45fac0da490744968ff0978318ac3a`). No Phase 2D outcome existed when this choice
was made.

**Selected: `meta-llama/Llama-3.1-8B-Instruct`, revision `0e9e39f249a16976918f6564b8830bc894c89659`.** The author
approved it on 2026-11-27.

## Criteria

Every candidate had to meet all of these:
- an open-weight instruct model;
- outside the Mistral family (the original generator) and the Qwen family (the fixed judge);
- 7–14B parameters;
- documented code capability;
- a native template that supports a user-only turn;
- a licence permitting research use and publication of outputs;
- a pinned revision, bf16 on one H100, and HF Transformers 5.16.1 support.

Candidates were then ranked by closeness in size to Mistral-7B's 7.25B, then by whether the revision was already
pinned and verified in this project. Expected partial-program yield and performance were not criteria.

## Ranking

| Rank | Model | Size | Licence | Provenance |
|---|---|---|---|---|
| 1 | Llama-3.1-8B-Instruct @ 0e9e39f2 | 8.03B | Llama 3.1 Community License: research use and publication permitted, but not OSI | The same revision the paper used for its S3 judge; cached on Cluster |
| 2 (fallback) | Gemma-2-9B-it @ 11c9b309 | 9.24B | Gemma Terms of Use | The same revision as the paper; cached on Cluster |

The Apache- and MIT-licensed 7–14B models were considered but ranked lower because they have no project
provenance. Examples are IBM Granite 8B, OLMo-2 7B and Phi-4 14B.

**Fallback rule.** The fallback may be used only after a documented technical failure before any outcome, with
author approval and a new dated freeze.

## Disclosure

Llama-3.1-8B-Instruct was one of the paper's **judges** on the synthetic S3 panel. In Phase 2D it is only the
code **generator**. The judge remains Qwen2.5-14B-Instruct @ cf98f3b3.
