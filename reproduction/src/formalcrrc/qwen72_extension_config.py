"""Preregistered constants for the Qwen2.5-72B same-family scale extension.

Kept in its own module so this study adds no constant to any prior configuration
and touches no file a previous preregistration pinned by hash. Everything here
is serialised verbatim into ``artifacts/qwen72_scale_extension/preregistration.json``
and may not change after the freeze except through a numbered, checksummed
amendment.

The design is a **prospectively frozen post-submission same-family scale
extension**. It adds one rung, ``Qwen/Qwen2.5-72B-Instruct``, to the frozen
7B -> 14B -> 32B ladder of the Qwen2.5 scale ablation, on the identical frozen
S3 panel under the identical immediate-readout protocol. The 7B, 14B and 32B
outcomes existed and had been inspected before this extension was designed; they
are fixed historical comparators read from their frozen machine artifacts and
are never rerun. The primary comparison is 72B versus 32B.

What this can support is a same-family scale *comparison*. The checkpoints may
differ in training dynamics as well as in parameter count, so parameter count is
never named as the causal mechanism.
"""

from __future__ import annotations

from typing import Final

from formalcrrc.config import BOOTSTRAP_REPLICATES, BOOTSTRAP_SEED  # noqa: F401
from formalcrrc.config import (  # noqa: F401
    MODEL_DTYPE,
    MVR_TOLERANCE,
    MVR_TOLERANCE_STRICT,
)
from formalcrrc import qwen_scale_config as qc

# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------

STUDY_NAME: Final[str] = "FormalCRRC Qwen2.5-72B Same-Family Scale Extension"
STUDY_TYPE: Final[str] = "prospectively frozen post-submission same-family scale extension"

FREEZE_STATEMENT: Final[str] = (
    "Frozen before any Qwen2.5-72B FormalCRRC S3 inference."
)

HISTORICAL_STATEMENT: Final[str] = (
    "The Qwen2.5-7B, 14B, and 32B outcomes existed before this extension was "
    "designed and are treated as fixed historical comparators."
)

POST_SUBMISSION_STATEMENT: Final[str] = (
    "This experiment was designed and run after submission of the FormalCRRC "
    "ACL manuscript. It is a prospectively frozen post-submission extension and "
    "is not part of the submitted study. The submitted manuscript is not edited."
)

NOT_A_RERUN: Final[str] = (
    "This is not a rerun or revision of the Day-1, Day-2 or Day-3 studies or of "
    "the Qwen2.5 scale ablation, and no historical rung is rescored."
)

PRIMARY_QUESTION: Final[str] = (
    "Under the identical FormalCRRC immediate-readout protocol and on the "
    "identical frozen S3 panel, does increasing Qwen2.5 scale from 32B to 72B "
    "improve true-boundary recoverability?"
)

WORDING: Final[str] = (
    "The study is described as a 'same-family scale extension', never as a "
    "causal parameter-count experiment."
)

# --------------------------------------------------------------------------
# The ladder
# --------------------------------------------------------------------------

TAG_7B: Final[str] = qc.TAG_7B
TAG_14B: Final[str] = qc.TAG_14B
TAG_32B: Final[str] = qc.TAG_32B
TAG_72B: Final[str] = "72b"

LADDER: Final[tuple[str, ...]] = (TAG_7B, TAG_14B, TAG_32B, TAG_72B)
HISTORICAL_TAGS: Final[tuple[str, ...]] = (TAG_7B, TAG_14B, TAG_32B)
NEW_TAG: Final[str] = TAG_72B
COMPARATOR_TAG: Final[str] = TAG_32B

MODEL_IDS: Final[dict[str, str]] = {**qc.MODEL_IDS, TAG_72B: "Qwen/Qwen2.5-72B-Instruct"}
MODEL_SHORT_NAMES: Final[dict[str, str]] = {
    **qc.MODEL_SHORT_NAMES,
    TAG_72B: "Qwen2.5-72B",
}

#: Frozen raw margins for every historical rung, with the digests their own
#: run records carry. The extension recomputes every historical metric from
#: these files and refuses to proceed unless the frozen scale study's
#: machine outputs are reproduced exactly.
HISTORICAL_RAW_SCORES: Final[dict[str, str]] = {
    TAG_7B: qc.results_path(TAG_7B),
    TAG_14B: qc.REFERENCE_RAW_SCORES_PATH,
    TAG_32B: qc.results_path(TAG_32B),
}
HISTORICAL_RAW_SCORES_SHA256: Final[dict[str, str]] = {
    TAG_7B: "23b637816fb7ea8bcc7c3eab35d4c8a4b67997f7ebcd88f3b3517498edf166b5",
    TAG_14B: qc.REFERENCE_RAW_SCORES_SHA256,
    TAG_32B: "51587c7a1ad8050bffb9edb248d56234be1c44b909b1896aa63c9a812ca09613",
}
HISTORICAL_REVISIONS: Final[dict[str, str]] = {
    TAG_7B: "a09a35458c702b33eeacc393d103063234e8bc28",
    TAG_14B: qc.REFERENCE_REVISION,
    TAG_32B: "5ede1c97bbab6ce5cda5812749b4c0bdf79b18dd",
}

#: The frozen scale-ablation outputs the recomputation must reproduce.
SCALE_SUMMARY_PATH: Final[str] = qc.SUMMARY_PATH
SCALE_ARTIFACT_METRICS_PATH: Final[str] = qc.ARTIFACT_METRICS_PATH

#: The values the author asked to be reproduced before anything else, for 32B.
#: Rounded as stated; each is compared at the stated precision, and the exact
#: count where one exists.
EXPECTED_32B_ROUNDED: Final[dict[str, tuple[float, int]]] = {
    "accuracy": (0.845, 3),
    "tce": (1.417, 3),
    "trr": (0.781, 3),
    "fsrr": (0.753, 3),
    "oracle_errors": (0.354, 3),
    "mvr_05": (0.008, 3),
    "mvr_0": (0.285, 3),
}
EXPECTED_32B_UNREACHABLE: Final[tuple[int, int]] = (63, 288)

# --------------------------------------------------------------------------
# Protocol -- identical to the scale ablation
# --------------------------------------------------------------------------

PROTOCOL: Final[str] = qc.PROTOCOL
HELD_FIXED: Final[tuple[str, ...]] = qc.HELD_FIXED
LABEL_RESOLUTION: Final[str] = qc.LABEL_RESOLUTION
REQUIRED_SCORING_METHOD: Final[str] = qc.REQUIRED_SCORING_METHOD
CANONICAL_MARGIN: Final[str] = qc.CANONICAL_MARGIN
PROBABILITY: Final[str] = qc.PROBABILITY
RAW_VERDICT: Final[str] = "Pass iff M_x(s) >= 0, equivalently P_met >= 0.5."
REFERENCE_STACK: Final[dict[str, str]] = qc.REFERENCE_STACK
REFERENCE_CHAT_TEMPLATE_SHA256: Final[str] = qc.REFERENCE_CHAT_TEMPLATE_SHA256
FORBIDDEN_QUANTIZATION: Final[tuple[str, ...]] = qc.FORBIDDEN_QUANTIZATION
DEVELOPMENT_PROMPTS: Final[tuple[str, ...]] = qc.DEVELOPMENT_PROMPTS
SMOKE_PROMPT: Final[str] = qc.SMOKE_PROMPT

CONTINUITY_REQUIREMENTS: Final[tuple[str, ...]] = (
    "the checkpoint is Qwen/Qwen2.5-72B-Instruct at a full 40-character commit, "
    "with no quantization_config and no quantized weight file",
    "'A' and 'B' each continue the rendered prompt with exactly one token, so "
    "the scoring method resolves to single_token_next_logit as for 7B/14B/32B",
    "those tokens decode to exactly 'A' / 'B' and are the same ids as 7B/14B/32B",
    "the label tokenization is identical on the reference prompt, both "
    "development prompts and every one of the 2,916 rendered S3 prompts",
    "all 2,916 rendered S3 prompts hash to the rendered_prompt_sha256 the frozen "
    "14B run recorded for the same prompt_id (byte-identical rendering, which "
    "the 7B and 32B rungs also satisfied)",
    "the chat template is byte-identical to the 14B chat template",
    "the stack versions equal the frozen 14B run's (torch, transformers, tokenizers)",
    "the frozen 14B checkpoint reproduces its recorded smoke-prompt scores on "
    "this stack",
    "every weight is bfloat16 and resident on a GPU (no CPU or disk offload)",
    "repeated loads and repeated scorings of the development prompts give "
    "identical scores",
)

STOP_RULE: Final[str] = (
    "If any continuity requirement or pre-flight check fails, no S3 row is "
    "scored and the incompatibility is reported for author approval. No "
    "alternative scoring method, dtype, quantization, offloading, engine, model "
    "or prompt is substituted."
)

REVISION_RULE: Final[str] = (
    "The revision is the full commit hash the Hugging Face `main` ref of "
    "Qwen/Qwen2.5-72B-Instruct resolves to when the pre-flight runs. It is "
    "resolved once, recorded with its checksum in model_revision.json and "
    "model_revision.sha256 before the freeze, and used for both model and "
    "tokenizer. Inference loads that commit explicitly and refuses a branch name."
)

# --------------------------------------------------------------------------
# Hardware -- an execution mechanism, not a scientific factor
# --------------------------------------------------------------------------

#: Unquantized bf16 Qwen2.5-72B needs ~145 GB of weights, more than one 80 GB
#: H100. Every GPU node available to this account holds exactly two H100 PCIe
#: 80 GB cards, so the only single-node configuration is 2 x H100.
GPU_COUNT: Final[int] = 2
GPU_TYPE: Final[str] = "NVIDIA H100 PCIe 80 GB"

#: Layer-wise model placement through transformers' device_map (Accelerate).
#: Each layer runs whole on one GPU with the same kernels it would use on a
#: single device; activations are copied between the two GPUs at one layer
#: boundary. This is not tensor parallelism and introduces no cross-GPU
#: reduction. The resulting placement is recorded at pre-flight, frozen, and
#: required to be identical at inference.
PARALLELISM: Final[str] = (
    "layer-wise model placement across 2 GPUs on one node via transformers "
    "device_map='auto' (Accelerate big-model inference); no tensor parallelism, "
    "no pipelining of micro-batches, no offload"
)
DEVICE_MAP: Final[str] = "auto"
MAX_MEMORY_PER_GPU: Final[str] = "76GiB"

ENGINE_CONTINUITY: Final[str] = (
    "The 7B/14B/32B rungs used the Day-3 loader, which places the whole model "
    "on one GPU with model.to('cuda'). That cannot hold 72B. The extension "
    "keeps the same engine (transformers, same version, same "
    "AutoModelForCausalLM, same bf16 dtype, same scoring.score_prompt and "
    "render_chat_prompt) and changes only device placement, through "
    "transformers' own device_map. No other inference engine is introduced."
)

#: Accelerate is not in the shared environment the earlier studies used. It is
#: installed into a separate overlay directory that only the 72B jobs put on
#: PYTHONPATH, so the frozen environment itself is unchanged.
ACCELERATE_OVERLAY: Final[str] = "/home/<USER>/FormalCRRC/pydeps/qwen72"
ACCELERATE_VERSION: Final[str] = "1.15.0"

SHARDING_EQUIVALENCE_CHECK: Final[str] = (
    "Before 72B is trusted on two GPUs, the frozen Qwen2.5-32B checkpoint is "
    "loaded with the same two-GPU placement and must reproduce exactly the two "
    "development-prompt scores it produced on one GPU in the scale-ablation "
    "pre-flight. Exact equality is required; any difference stops the study."
)

#: Single-GPU development-prompt scores recorded in the frozen scale-ablation
#: pre-flight (artifacts/qwen_scale_ablation/preflight.json); read from that
#: file at pre-flight, restated here so the freeze records them.
REFERENCE_32B_DEVELOPMENT_SCORES: Final[tuple[tuple[float, float], ...]] = (
    (31.125, 13.4375),
    (24.0, 37.25),
)

DETERMINISM_CHECK: Final[str] = (
    "72B is loaded twice in the pre-flight. Under each load both development "
    "prompts are scored twice. All four scores of each prompt must be "
    "identical (tolerance 0: logits are bf16 values read out in float32, so "
    "any genuine difference is at least one bf16 step). Any difference stops "
    "the study before S3."
)

HARDWARE_FALLBACK: Final[str] = (
    "If 2 x H100 cannot hold the model safely, no node available to this "
    "account offers 4 x H100, so a 4-GPU configuration would require a "
    "multi-node setup. That is not attempted without author approval. A move "
    "between GPU configurations before S3 inference, with no S3 score produced, "
    "would be recorded as an infrastructure addendum, not a scientific amendment."
)

PREFLIGHT_SCOPE: Final[str] = (
    "Stage A (CPU): resolve and pin the revision, download the snapshot, record "
    "license, config, parameter metadata and the SHA-256 of every weight file, "
    "checked against the hub's own LFS digests. Stage B (2 GPUs): reproduce the "
    "frozen 14B smoke scores; check 32B two-GPU sharding equivalence; render "
    "(but do not score) the 2,916 S3 prompts with the 72B tokenizer; load 72B "
    "twice and score only the permanently designated development prompts. No "
    "forward pass is run on any S3 prompt and no S3 outcome is inspected."
)

# --------------------------------------------------------------------------
# Design
# --------------------------------------------------------------------------

SOURCE_PARTITION: Final[str] = qc.SOURCE_PARTITION
SOURCE_PARTITION_TAG: Final[str] = qc.SOURCE_PARTITION_TAG
SOURCE_SEED: Final[int] = qc.SOURCE_SEED
N_ARTIFACTS: Final[int] = qc.N_ARTIFACTS
N_ROWS: Final[int] = qc.N_ROWS
N_NONTRIVIAL: Final[int] = qc.N_NONTRIVIAL
N_NONTRIVIAL_PER_FAMILY: Final[int] = 96
N_ADJACENT_STEPS: Final[int] = 2592
NONTRIVIAL_RULE: Final[str] = qc.NONTRIVIAL_RULE

COMPLETENESS_RULE: Final[str] = (
    "72B must produce exactly 2,916 scored conditions, one per prompt_id, with "
    "no duplicates. Every planned condition carries a terminal status. The "
    "analysis refuses to run with fewer; no partial analysis is produced and no "
    "curve is excluded on the basis of any margin value."
)
RETRY_RULE: Final[str] = qc.RETRY_RULE
NO_PEEKING_RULE: Final[str] = (
    "The inference runner prints operational output only (progress, timing, "
    "memory, failures). No aggregate 72B metric is computed until all 2,916 "
    "conditions reach terminal status; the analysis refuses to run otherwise. "
    "No run is stopped early on apparent performance and no completed row is "
    "rescored."
)

# --------------------------------------------------------------------------
# Endpoints -- identical definitions and populations to the scale ablation
# --------------------------------------------------------------------------

PRIMARY_ENDPOINT: Final[str] = "trr"
PRIMARY_ESTIMAND: Final[str] = "Delta_TRR = TRR_72B - TRR_32B"
SUPPORTING_ENDPOINTS: Final[tuple[str, ...]] = ("fsrr", "oracle_errors", "tce", "accuracy")
DESCRIPTIVE_DIAGNOSTICS: Final[tuple[str, ...]] = (
    "mvr_05",
    "mvr_0",
    "family-stratified metrics",
    "raw reachable/unreachable counts",
    "raw FSR recoverable/nonrecoverable counts",
)

METRIC_DEFINITIONS: Final[dict[str, str]] = qc.METRIC_DEFINITIONS
METRIC_POPULATION: Final[dict[str, str]] = qc.METRIC_POPULATION
METRIC_COLUMN: Final[dict[str, str]] = qc.METRIC_COLUMN
HIGHER_IS_BETTER: Final[tuple[str, ...]] = qc.HIGHER_IS_BETTER
CROSSING_CONVENTION: Final[str] = qc.CROSSING_CONVENTION
DECISION_CONVENTION: Final[str] = qc.DECISION_CONVENTION
TIE_POLICY: Final[str] = qc.TIE_POLICY

#: Rows of the 7B/14B/32B/72B table, in order.
TABLE_METRICS: Final[tuple[str, ...]] = qc.PRIMARY_METRICS
#: Metrics with paired 72B - 32B differences and intervals.
PAIRED_METRICS: Final[tuple[str, ...]] = ("accuracy", "tce", "trr", "fsrr", "oracle_errors")
FAMILY_METRICS: Final[tuple[str, ...]] = ("accuracy", "tce", "trr", "fsrr", "oracle_errors")

POPULATION_STATEMENT: Final[str] = (
    "Accuracy, TCE and MVR average over all 324 artifacts. TRR, FSRR and primary "
    "E* average over the 288 nontrivial (nonconstant-truth) artifacts. These are "
    "the scale ablation's denominators, unchanged."
)

# --------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------

BOOTSTRAP_SCHEME: Final[str] = (
    "artifact-clustered resampling with replacement, stratified by predicate "
    "family; the unit is the complete nine-threshold curve; one shared index "
    "plan underlies every metric and all four rungs, so each replicate draws an "
    "artifact's 7B, 14B, 32B and 72B curves together (paired). Reuses "
    "formalcrrc.rts_ablation_bootstrap.build_plan / replicate_means with the "
    "scale ablation's replicates and seed, so the historical intervals are "
    "reproduced exactly. No row-level resampling."
)
BOOTSTRAP_CI_DESCRIPTION: Final[str] = "percentile, 95%"

PRIMARY_CONTRAST: Final[tuple[str, str]] = (TAG_72B, TAG_32B)
#: Descriptive only: point differences and bootstrap intervals, no test.
DESCRIPTIVE_CONTRASTS: Final[tuple[tuple[str, str], ...]] = (
    (TAG_72B, TAG_14B),
    (TAG_72B, TAG_7B),
)

MCNEMAR_OUTCOMES: Final[tuple[str, ...]] = qc.MCNEMAR_OUTCOMES
MCNEMAR_FAMILY: Final[str] = (
    "Exactly two two-sided exact McNemar tests (binomial on discordant pairs) "
    "over the 288 nontrivial artifacts: TR 72B versus 32B and FS 72B versus "
    "32B, Holm-corrected as one family at family-wise alpha = 0.05. A gain is "
    "an artifact that fails the criterion for 32B and passes it for 72B; a "
    "loss is the reverse. No other null-hypothesis test is performed: not for "
    "accuracy, TCE, E*, MVR, any family-level metric, or 72B versus 7B or 14B."
)
MCNEMAR_ALPHA: Final[float] = 0.05
ZERO_COUNT_RULE: Final[str] = qc.ZERO_COUNT_RULE
CLOPPER_PEARSON_LEVEL: Final[float] = qc.CLOPPER_PEARSON_LEVEL

# --------------------------------------------------------------------------
# Prespecified interpretation flags -- the scale ablation's thresholds reused
# --------------------------------------------------------------------------

SUBSTANTIAL_UNREACHABLE_MIN: Final[float] = qc.SUBSTANTIAL_UNREACHABLE_MIN  # 0.10
NEAR_PERFECT_TRR_MIN: Final[float] = qc.NEAR_PERFECT_TRR_MIN  # 0.95

#: With 288 nontrivial artifacts, unreachable >= 0.10 means >= 29 of 288.
R1_MIN_UNREACHABLE_COUNT: Final[int] = 29

FLAGS: Final[dict[str, dict[str, str]]] = {
    "R1": {
        "name": "material residual unreachability",
        "condition": (
            "72B unreachable fraction (1 - TRR) >= 0.10 over the 288 nontrivial "
            "artifacts, i.e. at least 29 unreachable boundaries"
        ),
    },
    "R2": {
        "name": "near-complete recovery",
        "condition": "TRR_72B >= 0.95",
    },
    "R3": {
        "name": "upper-scale improvement",
        "condition": (
            "TRR_72B > TRR_32B and the paired 95% bootstrap interval for "
            "TRR_72B - TRR_32B lies entirely above zero"
        ),
    },
}

FLAG_STATUS: Final[str] = (
    "R1-R3 are descriptive interpretation aids, not universal reliability "
    "standards and not mutually exclusive hypothesis-test outcomes. Their "
    "thresholds are the scale ablation's (0.10 unreachable, 0.95 TRR), reused "
    "so that no new threshold is chosen after 72B outcomes are seen. No "
    "further outcome-dependent threshold is created."
)

#: Outcome descriptions fixed before inference. Selected mechanically from the
#: point estimates and the paired interval; more than one may apply.
OUTCOME_CASES: Final[dict[str, dict[str, str]]] = {
    "A": {
        "condition": "R3 holds and R1 holds",
        "interpretation": (
            "Same-family scale improves threshold reliability but does not "
            "eliminate unrecoverable boundaries under immediate readout."
        ),
    },
    "B": {
        "condition": "R2 holds",
        "interpretation": (
            "Large-scale Qwen2.5 approaches near-complete boundary "
            "recoverability on this controlled panel. FormalCRRC detects the "
            "improvement rather than forcing failure."
        ),
    },
    "C": {
        "condition": "the paired 95% interval for TRR_72B - TRR_32B includes zero",
        "interpretation": (
            "The strong 14B-to-32B improvement does not clearly continue to 72B."
        ),
    },
    "D": {
        "condition": (
            "TRR_72B < TRR_32B (point estimate); reported with whether the "
            "paired interval lies entirely below zero"
        ),
        "interpretation": (
            "Same-family threshold recoverability remains nonmonotonic at "
            "larger scale."
        ),
    },
}

CLAIMS_NOT_MADE: Final[tuple[str, ...]] = (
    "scale causes recoverability",
    "72B solves LLM judging",
    "frontier models are immune",
    "larger models universally fix FormalCRRC",
    "72B is representative of all large models",
    "parameter count is the sole difference between checkpoints",
    "a parameter-scaling law holds",
)

FAMILY_ANALYSIS: Final[str] = (
    "Accuracy, TCE, TRR, FSRR and E* are reported for coverage, max_violation "
    "and numeric_tolerance for all four rungs, with descriptive 72B - 32B "
    "differences and bootstrap intervals. No family-level test is performed. "
    "The analysis states whether 72B max_violation TRR exceeds the 7B value, "
    "i.e. whether the family-specific recoverability deficit in which 32B "
    "improved accuracy and TCE but stayed below 7B in TRR is resolved, "
    "descriptively."
)

CONTEXT_TABLE: Final[str] = (
    "A separate descriptive cross-condition context table reports accuracy, "
    "TCE, TRR, FSRR and E* for Qwen2.5-32B immediate, Qwen2.5-72B immediate, "
    "Qwen2.5-14B reason-then-score and Qwen3-30B-A3B-Thinking native "
    "reason-then-score, each recomputed with the same functions from that "
    "study's frozen saved margins (FSRR and E* are new descriptive "
    "recomputations for the two reasoning conditions). No test is performed "
    "across these conditions and no causal comparison of scale, protocol, "
    "architecture or training is made."
)
CONTEXT_SOURCES: Final[dict[str, dict[str, str]]] = {
    "rts_14b": {
        "label": "Qwen2.5-14B reason-then-score (elicited)",
        "path": "artifacts/reason_then_score_ablation/raw_rows.parquet",
        "frozen_metrics": "artifacts/reason_then_score_ablation/metrics_by_artifact.parquet",
        "protocol": "elicited reasoning, then conditional sequence log-likelihood",
    },
    "anchor_qwen3_30b": {
        "label": "Qwen3-30B-A3B-Thinking (native reasoning)",
        "path": "artifacts/reasoning_anchor/raw_rows.parquet",
        "frozen_metrics": "artifacts/reasoning_anchor/metrics_by_artifact.parquet",
        "protocol": "native thinking, then conditional sequence log-likelihood",
    },
}

AMENDMENT_RULE: Final[str] = (
    "No outcome-dependent change to this plan is permitted once 72B inference "
    "has begun. If a genuine implementation defect is found after the freeze, "
    "the original freeze is preserved byte-identical and a numbered amendment "
    "records the defect, why the change is outcome-independent, exactly what "
    "changed, and a new checksum. Hardware-only changes made before any S3 "
    "score exists are recorded as infrastructure addenda."
)

# --------------------------------------------------------------------------
# Paths -- all additive
# --------------------------------------------------------------------------

ARTIFACT_DIR: Final[str] = "artifacts/qwen72_scale_extension"

PREREG_MD_PATH: Final[str] = "docs/QWEN72_SCALE_EXTENSION_PREREGISTRATION.md"
RESULTS_MD_PATH: Final[str] = "docs/QWEN72_SCALE_EXTENSION_RESULTS.md"
INTEGRITY_MD_PATH: Final[str] = "docs/QWEN72_SCALE_EXTENSION_INTEGRITY.md"
AUDIT_MD_PATH: Final[str] = "docs/QWEN72_SCALE_EXTENSION_AUDIT.md"

AUDIT_PATH: Final[str] = f"{ARTIFACT_DIR}/reuse_audit.json"
PREREG_JSON_PATH: Final[str] = f"{ARTIFACT_DIR}/preregistration.json"
PREREG_SHA_PATH: Final[str] = f"{ARTIFACT_DIR}/preregistration.sha256"
PREREG_FROZEN_COPY_PATH: Final[str] = f"{ARTIFACT_DIR}/preregistration_frozen.md"
FROZEN_FINGERPRINT_PATH: Final[str] = f"{ARTIFACT_DIR}/frozen_record_fingerprint.json"

MODEL_REVISION_PATH: Final[str] = f"{ARTIFACT_DIR}/model_revision.json"
MODEL_REVISION_SHA_PATH: Final[str] = f"{ARTIFACT_DIR}/model_revision.sha256"
PREFLIGHT_PATH: Final[str] = f"{ARTIFACT_DIR}/preflight.json"
ENVIRONMENT_PATH: Final[str] = f"{ARTIFACT_DIR}/environment.json"
INFRASTRUCTURE_LOG_DIR: Final[str] = f"{ARTIFACT_DIR}/infrastructure_logs"

RESULTS_PARQUET_PATH: Final[str] = f"{ARTIFACT_DIR}/results_72b.parquet"
PARTIAL_RESULTS_PATH: Final[str] = f"{ARTIFACT_DIR}/results_72b.partial.parquet"
RUN_RECORD_PATH: Final[str] = f"{ARTIFACT_DIR}/results_72b_run.json"
RECEIPTS_PATH: Final[str] = f"{ARTIFACT_DIR}/results_72b_receipts.jsonl"

RESULTS_CSV_PATH: Final[str] = f"{ARTIFACT_DIR}/results_72b.csv"
RUN_MANIFEST_PATH: Final[str] = f"{ARTIFACT_DIR}/run_manifest.json"
ARTIFACT_METRICS_PATH: Final[str] = f"{ARTIFACT_DIR}/artifact_level_metrics.csv"
PAIRED_PATH: Final[str] = f"{ARTIFACT_DIR}/paired_72b_vs_32b.csv"
FAMILY_RESULTS_PATH: Final[str] = f"{ARTIFACT_DIR}/family_results.csv"
EXTENDED_RESULTS_PATH: Final[str] = f"{ARTIFACT_DIR}/extended_scale_results.csv"
CONTEXT_RESULTS_PATH: Final[str] = f"{ARTIFACT_DIR}/scale_protocol_context.csv"
SUMMARY_PATH: Final[str] = f"{ARTIFACT_DIR}/summary.json"
INTEGRITY_REPORT_PATH: Final[str] = f"{ARTIFACT_DIR}/integrity_report.json"
CHECKSUMS_PATH: Final[str] = f"{ARTIFACT_DIR}/checksums.sha256"

TEX_PAIRED_PATH: Final[str] = "tables/qwen72_vs_32b.tex"
TEX_SCALE_PATH: Final[str] = "tables/qwen_scale_7_14_32_72.tex"
TEX_FAMILY_PATH: Final[str] = "tables/qwen72_family_results.tex"
TEX_PATHS: Final[tuple[str, ...]] = (TEX_PAIRED_PATH, TEX_SCALE_PATH, TEX_FAMILY_PATH)


def amendment_json_path(number: int) -> str:
    return f"{ARTIFACT_DIR}/amendment_{number:03d}.json"


def amendment_sha_path(number: int) -> str:
    return f"{ARTIFACT_DIR}/amendment_{number:03d}.sha256"


# --------------------------------------------------------------------------
# Frozen record that must remain byte-identical
# --------------------------------------------------------------------------

PROTECTED_TREES: Final[tuple[str, ...]] = qc.PROTECTED_TREES + (
    "artifacts/qwen_scale_ablation",
)

PROTECTED_DOCS: Final[tuple[str, ...]] = qc.PROTECTED_DOCS + (
    "docs/QWEN_SCALE_ABLATION_PREREGISTRATION.md",
    "docs/QWEN_SCALE_ABLATION_AMENDMENT_001.md",
    "docs/QWEN_SCALE_ABLATION_RESULTS.md",
    "docs/QWEN_SCALE_ABLATION_INTEGRITY.md",
    "tables/qwen_scale_ablation.tex",
)

#: Read by this study and never written.
READ_ONLY_INPUTS: Final[tuple[str, ...]] = (
    "artifacts/day3/test_dataset.parquet",
    "artifacts/day3/test_manifest.json",
    "artifacts/day3/prompt_manifest.parquet",
    "artifacts/day3/metrics_by_artifact.parquet",
    HISTORICAL_RAW_SCORES[TAG_7B],
    HISTORICAL_RAW_SCORES[TAG_14B],
    HISTORICAL_RAW_SCORES[TAG_32B],
    qc.run_record_path(TAG_7B),
    qc.REFERENCE_RUN_RECORD_PATH,
    qc.run_record_path(TAG_32B),
    qc.SUMMARY_PATH,
    qc.ARTIFACT_METRICS_PATH,
    qc.PREFLIGHT_PATH,
    CONTEXT_SOURCES["rts_14b"]["path"],
    CONTEXT_SOURCES["rts_14b"]["frozen_metrics"],
    CONTEXT_SOURCES["anchor_qwen3_30b"]["path"],
    CONTEXT_SOURCES["anchor_qwen3_30b"]["frozen_metrics"],
)

#: Files whose content defines this study's outcomes. Hashed at freeze; the
#: runner and analysis refuse to run if any differs.
ANALYSIS_CODE_PATHS: Final[tuple[str, ...]] = (
    "src/formalcrrc/config.py",
    "src/formalcrrc/predicates.py",
    "src/formalcrrc/dataset.py",
    "src/formalcrrc/prompts.py",
    "src/formalcrrc/scoring.py",
    "src/formalcrrc/metrics.py",
    "src/formalcrrc/provenance.py",
    "src/formalcrrc/day2.py",
    "src/formalcrrc/day2_bootstrap.py",
    "src/formalcrrc/day3.py",
    "src/formalcrrc/day3_config.py",
    "src/formalcrrc/rts_ablation.py",
    "src/formalcrrc/rts_ablation_bootstrap.py",
    "src/formalcrrc/rts_ablation_config.py",
    "src/formalcrrc/qwen_scale.py",
    "src/formalcrrc/qwen_scale_config.py",
    "src/formalcrrc/qwen72_extension.py",
    "src/formalcrrc/qwen72_extension_config.py",
    "scripts/run_day3_inference.py",
    "scripts/run_qwen72_inference.py",
    "scripts/analyze_qwen_scale.py",
    "scripts/analyze_qwen72.py",
    "scripts/verify_qwen_scale_integrity.py",
    "scripts/verify_qwen72_integrity.py",
)

#: Hashed for the record; not execution-blocking (no outcome is computed).
PROVENANCE_ONLY_CODE_PATHS: Final[tuple[str, ...]] = (
    "scripts/audit_qwen72_reuse.py",
    "scripts/preflight_qwen72.py",
    "scripts/freeze_qwen72_preregistration.py",
    "scripts/write_results_qwen72.py",
    "slurm/pin_qwen72.sbatch",
    "slurm/preflight_qwen72.sbatch",
    "slurm/run_qwen72_inference.sbatch",
    "slurm/common.sh",
)

#: The subset of pinned files that define what a 72B score means; the runner
#: re-verifies them immediately before loading the model.
PROTOCOL_SOURCE_PATHS: Final[tuple[str, ...]] = (
    "src/formalcrrc/config.py",
    "src/formalcrrc/prompts.py",
    "src/formalcrrc/scoring.py",
    "src/formalcrrc/qwen72_extension.py",
    "src/formalcrrc/qwen72_extension_config.py",
    "scripts/run_qwen72_inference.py",
    "scripts/run_day3_inference.py",
)
