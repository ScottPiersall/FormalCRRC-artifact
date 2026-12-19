"""Shared constants and helpers for Phase 2C track 2C-1 (matched open-weight immediate readout).

Model selection was fixed before any download or inference:
artifacts/arr_contemporary_judges/track_2c1_open_weight/selection/model_selection.json
(SHA-256 a99092d4c1b353fd1e0093fdfa8733397027a5ce62078cafcb213a370438ef93).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

STUDY = "FormalCRRC ARR 9437 Phase 2C track 2C-1: matched open-weight immediate readout"
OUT_REL = "artifacts/arr_contemporary_judges/track_2c1_open_weight"
SELECTION_SHA256 = "a99092d4c1b353fd1e0093fdfa8733397027a5ce62078cafcb213a370438ef93"

MODEL_ID = "ibm-granite/granite-4.2-30b"
REVISION = "9e668ce1c538387ef24d3644e9b0606647762636"
TAG = "granite_4_2_30b"
# Native chat template, documented non-thinking mode (model card: "Flexible Thinking Modes"; template variable
# enable_thinking, default True). With enable_thinking=False the generation prompt ends
# "<|im_start|>assistant\n<think></think>". The template always emits an (empty) system block.
TEMPLATE_KWARGS = {"enable_thinking": False}
DTYPE = "bfloat16"

# Original FormalCRRC immediate-readout semantics (src/formalcrrc/scoring.py): bare labels, continuation ids,
# single forward pass, raw next-token logits at the last prompt position, margin = z_A - z_B.
LABEL_MET, LABEL_NOT_MET = "A", "B"
N_ROWS, N_ARTIFACTS, N_NONTRIVIAL, N_PER_FAMILY = 2916, 324, 288, 96
PREFLIGHT_SUBSET = 128          # first 128 rows in frozen order_index order
WATCHDOG_SECONDS = 900          # abort if no row completes for 15 minutes
CHECKPOINT_EVERY = 100

DATASET_PATH = "artifacts/day3/test_dataset.parquet"
PROMPT_MANIFEST_PATH = "artifacts/day3/prompt_manifest.parquet"

# Descriptive comparators on the identical S3 panel (frozen historical raw scores).
COMPARATORS = {
    "qwen2_5_14b": "artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet",
    "llama3_1_8b": "artifacts/day3/raw_scores/llama3_1_8b_instruct.parquet",
    "mistral_7b": "artifacts/day3/raw_scores/mistral_7b_instruct_v0_3.parquet",
    "gemma2_9b": "artifacts/day3/raw_scores/gemma_2_9b_it.parquet",
    "qwen2_5_7b": "artifacts/qwen_scale_ablation/results_7b.parquet",
    "qwen2_5_32b": "artifacts/qwen_scale_ablation/results_32b.parquet",
    "qwen2_5_72b": "artifacts/qwen72_scale_extension/results_72b.parquet",
}


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_text(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def compliance_z(family: str, latent: int) -> int:
    """Compliance score: z = m for coverage; z = 8 - latent for max_violation and numeric_tolerance."""
    if family == "coverage":
        return int(latent)
    if family in ("max_violation", "numeric_tolerance"):
        return 8 - int(latent)
    raise ValueError(family)


def render(tok, user_message: str) -> str:
    return tok.apply_chat_template([{"role": "user", "content": user_message}], tokenize=False,
                                   add_generation_prompt=True, **TEMPLATE_KWARGS)


def continuation_ids(tok, rendered: str, label: str) -> list[int]:
    """encode(prompt+label) minus encode(prompt), as in formalcrrc.scoring.label_continuation_ids."""
    p = [int(x) for x in tok.encode(rendered, add_special_tokens=False)]
    f = [int(x) for x in tok.encode(rendered + label, add_special_tokens=False)]
    if f[:len(p)] != p:
        raise ValueError("label changed the prompt tokenisation")
    return f[len(p):]


def load_model(snapshot):
    """bf16, no quantization, single GPU. Loaded to host memory then moved (no accelerate/device_map dependency)."""
    import torch
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(snapshot, dtype=torch.bfloat16)
    model.to("cuda:0")
    model.eval()
    return model


def score_one(model, tok, rendered: str, id_a: int, id_b: int) -> dict:
    """One deterministic forward pass, no generation, no batching/padding (as formalcrrc.scoring.score_single_token).

    Returns raw logits for both labels (the margin), and log-softmax values from the same logits so the
    logit-difference / log-prob-difference identity can be checked on every row.
    """
    import torch
    enc = tok(rendered, return_tensors="pt", add_special_tokens=False)
    ids = enc["input_ids"].to(model.device)
    with torch.no_grad():
        z = model(input_ids=ids).logits[0, -1, :].float()
    lp = torch.log_softmax(z, dim=-1)
    za, zb = float(z[id_a].item()), float(z[id_b].item())
    la, lb = float(lp[id_a].item()), float(lp[id_b].item())
    top = int(torch.argmax(z).item())
    return dict(raw_score_met=za, raw_score_not_met=zb, logprob_a=la, logprob_b=lb, margin=za - zb,
                n_prompt_tokens=int(ids.shape[1]), argmax_token_id=top)


def snapshot_dir(hf_home: str | Path) -> Path:
    return Path(hf_home) / "hub" / "models--ibm-granite--granite-4.2-30b" / "snapshots" / REVISION
