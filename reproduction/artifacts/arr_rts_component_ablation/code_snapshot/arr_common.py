"""Shared definitions for the ARR RTS component ablation (post-submission, prospectively frozen).

Conditions (all on the frozen S3 / Day-3 TEST partition: 324 artifacts x 9 thresholds = 2,916 rows):
  H0  historical immediate margins (artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet); no inference.
  C0  original immediate prompt, bare labels 'A'/'B' (ids 32/33), common engine and scorer.
  C1  original immediate prompt, space-prefixed labels ' A'/' B' (ids 362/425), common engine and scorer.
  C2  RTS prompt (original 229-byte scaffold) + forced assistant prefix 'FINAL:' (no analysis), ' A'/' B'.
  C3  RTS prompt + the saved historical text through the marker (original Stage-D construction), ' A'/' B'.
  C4  RTS prompt + a donor trace from another artifact (same family and threshold), ' A'/' B'.
  C4N RTS prompt + length-matched neutral text + '\\n\\nFINAL:', ' A'/' B'.
  C5  two new sampled traces per row (original sampling settings, new seeds), scored as C3.

Common scorer: vLLM prompt log-probabilities (the engine and call used by the historical RTS Stage D),
margin M = log p(cand_A | ctx) - log p(cand_B | ctx). For single-token labels this equals the
logit difference z_A - z_B used by the historical immediate readout (the softmax normaliser cancels),
so C0 preserves the immediate scoring semantics while running on the common engine.

Read-only with respect to every historical artifact.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

STUDY = "ARR RTS component ablation (post-submission, prospectively frozen)"
OUT_REL = "artifacts/arr_rts_component_ablation"
L = 9
N_ROWS = 2916
N_ARTIFACTS = 324
N_NONTRIVIAL = 288

MODEL_ID = "Qwen/Qwen2.5-14B-Instruct"
REVISION = "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8"
TOKENIZER_REVISION = "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8"
CHAT_TEMPLATE_SHA256 = "cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f"

H0_PATH = "artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet"
HRTS_PATH = "artifacts/reason_then_score_ablation/raw_rows.parquet"
DATASET_PATH = "artifacts/day3/test_dataset.parquet"
PROMPT_MANIFEST_PATH = "artifacts/day3/prompt_manifest.parquet"

MARKER = "FINAL:"
BARE = ("A", "B")
SPACED = (" A", " B")
EXPECTED_IDS = {"bare": ([32], [33]), "spaced": ([362], [425])}

# C5 sampling: identical to the historical Stage R (src/formalcrrc/rts_ablation_config.py:155-161)
TEMPERATURE, TOP_P, TOP_K, MIN_P, TOKEN_BUDGET = 0.6, 0.95, 20, 0.0, 8192
C5_REPLICATES = (1, 2)            # replicate 0 is the historical trace (C3)
C5_SEED_TAG = "ARR2026-C5"
SEED_MODULUS = 2147483647

# Engine settings: identical to the historical RTS job (scripts/run_rts_ablation_inference.py)
ENGINE = dict(dtype="bfloat16", quantization=None, gpu_memory_utilization=0.90,
              max_model_len=10240, seed=42, enforce_eager=False)

DONOR_SEED_TAG = "ARR2026-C4-donor"
BOOT_SEED = 20261127
NBOOT = 5000

# Neutral filler for C4N: task-irrelevant prose with no labels, numbers, lists or criterion vocabulary.
NEUTRAL_PASSAGE = (
    "The morning was quiet along the river path. Light moved slowly across the water, and the trees on "
    "the far bank leaned toward the current. A few birds called from the reeds, then fell silent again. "
    "Further on, the path turned away from the river and climbed gently through a field of tall grass, "
    "where the wind made long soft waves that travelled from one edge of the field to the other. "
    "Clouds drifted overhead without hurry, changing shape as they went. Near the top of the rise stood "
    "an old stone wall, partly covered with moss, and beyond it the land opened into wide pasture. "
    "Somewhere in the distance a gate creaked and was still. The air smelled of rain that had not yet "
    "arrived. Walking on, one could hear only footsteps, the wind, and now and then the low hum of insects "
    "moving between the flowers that grew beside the stones. "
)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_text(t: str) -> str:
    return sha256_bytes(t.encode("utf-8"))


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def c5_seed(artifact_id: str, strictness_index: int, replicate: int) -> int:
    payload = f"{C5_SEED_TAG}|{artifact_id}|{int(strictness_index)}|rep{int(replicate)}"
    return int.from_bytes(hashlib.sha256(payload.encode()).digest()[:8], "big") % SEED_MODULUS


def compliance_z(family: str, latent_level: int) -> int:
    """Manuscript Sec. 3.1: z = m (coverage); z = L-1-v (max violations); z = L-1-e (numeric tolerance)."""
    return int(latent_level) if family == "coverage" else (L - 1) - int(latent_level)
