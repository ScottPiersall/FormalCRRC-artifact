#!/usr/bin/env python
"""Pin, download and validate Qwen2.5-72B before the freeze. No S3 row is scored.

Stage ``pin`` (CPU): resolves the full commit the Hugging Face ``main`` ref of
Qwen/Qwen2.5-72B-Instruct points to, downloads exactly that snapshot, and
records license, config, parameter metadata, tokenizer files and the SHA-256 of
every weight file -- each checked against the hub's own LFS digest. Refuses any
quantized checkpoint. Writes ``model_revision.json`` and its checksum.

Stage ``gpu`` (2 x H100 on one node): checks the stack against the frozen 14B
run, reproduces the frozen 14B smoke scores, proves two-GPU placement is
numerically identical to one-GPU placement on the frozen 32B checkpoint,
renders (but does not score) all 2,916 S3 prompts with the 72B tokenizer, and
loads 72B twice, scoring only the permanently designated development prompts
twice per load. Writes ``preflight.json`` and ``environment.json``.

No forward pass is run on any S3 prompt and no S3 outcome exists when this ends.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formalcrrc import prompts, provenance, scoring  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc import qwen_scale_config as qc  # noqa: E402
from formalcrrc.config import LABEL_MET, LABEL_NOT_MET  # noqa: E402


def _token(path: str | None) -> str | None:
    if path and Path(path).is_file():
        return Path(path).read_text(encoding="utf-8").strip() or None
    return None


def _refuse_if_inference_exists(root: Path) -> None:
    present = [
        p for p in (xc.RESULTS_PARQUET_PATH, xc.PARTIAL_RESULTS_PATH,
                    xc.RUN_RECORD_PATH, xc.RECEIPTS_PATH, xc.PREREG_JSON_PATH)
        if (root / p).exists()
    ]
    if present:
        print(f"PREFLIGHT FAIL: refusing to run after freeze or inference: {present}", flush=True)
        raise SystemExit(2)


def _sha256_stream(path: Path, chunk: int = 64 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(chunk):
            digest.update(block)
    return digest.hexdigest()


# --------------------------------------------------------------------------
# Stage pin
# --------------------------------------------------------------------------


def stage_pin(root: Path, token: str | None, cache_dir: str | None) -> int:
    from huggingface_hub import HfApi, snapshot_download

    model_id = xc.MODEL_IDS[xc.TAG_72B]
    record: dict[str, Any] = {
        "study": xc.STUDY_NAME,
        "tag": xc.TAG_72B,
        "model_id": model_id,
        "resolved_at": provenance.utc_now(),
        "revision_rule": xc.REVISION_RULE,
        "checks": {},
        "problems": [],
    }
    info = HfApi().model_info(model_id, revision="main", token=token, files_metadata=True)
    revision = info.sha
    card = info.card_data.to_dict() if info.card_data is not None else {}
    hub_lfs = {
        s.rfilename: (s.lfs.get("sha256") if isinstance(s.lfs, dict) else getattr(s.lfs, "sha256", None))
        if s.lfs else None
        for s in info.siblings
    }
    hub_size = {s.rfilename: s.size for s in info.siblings}
    record.update(
        {
            "revision": revision,
            "tokenizer_revision": revision,
            "revision_source": "Hugging Face `main` resolved at pre-flight",
            "license": card.get("license"),
            "license_link": card.get("license_link"),
            "base_model": card.get("base_model"),
            "hub_last_modified": str(getattr(info, "last_modified", None)),
            "hub_files": sorted(hub_lfs),
        }
    )
    record["checks"]["revision_is_full_commit_hash"] = (
        isinstance(revision, str) and len(revision) == 40
    )
    record["checks"]["repository_is_instruct_not_base"] = model_id.endswith("-Instruct")
    print(f"{model_id} @ {revision}", flush=True)

    t0 = time.time()
    local = Path(
        snapshot_download(
            model_id, revision=revision, token=token, cache_dir=cache_dir, max_workers=8
        )
    )
    record["snapshot_seconds"] = round(time.time() - t0, 1)
    print(f"snapshot ready in {record['snapshot_seconds']} s", flush=True)

    config = json.loads((local / "config.json").read_text(encoding="utf-8"))
    record["config"] = config
    record["config_sha256"] = provenance.sha256_file(local / "config.json")
    record["weight_dtype_declared"] = config.get("torch_dtype") or config.get("dtype")
    for name in ("tokenizer_config.json", "tokenizer.json", "generation_config.json",
                 "vocab.json", "merges.txt", "model.safetensors.index.json", "LICENSE"):
        if (local / name).is_file():
            record[f"{name.replace('.', '_')}_sha256"] = provenance.sha256_file(local / name)
    if (local / "tokenizer_config.json").is_file():
        tok_cfg = json.loads((local / "tokenizer_config.json").read_text(encoding="utf-8"))
        record["tokenizer_config"] = {k: v for k, v in tok_cfg.items() if k != "added_tokens_decoder"}
    index_path = local / "model.safetensors.index.json"
    if index_path.is_file():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        total = int(index.get("metadata", {}).get("total_size", 0))
        record["parameter_metadata"] = {
            "safetensors_total_size_bytes": total,
            "parameter_count_if_bf16": total // 2,
            "n_tensors": len(index.get("weight_map", {})),
        }

    weights = sorted(p for p in local.glob("*") if p.suffix in (".safetensors", ".bin"))
    record["weight_files"] = {}
    for path in weights:
        t1 = time.time()
        digest = _sha256_stream(path.resolve())
        record["weight_files"][path.name] = {
            "sha256": digest,
            "hub_lfs_sha256": hub_lfs.get(path.name),
            "bytes": path.resolve().stat().st_size,
            "hub_bytes": hub_size.get(path.name),
            "matches_hub": digest == hub_lfs.get(path.name),
        }
        print(f"  {path.name} {digest[:12]} {'OK' if digest == hub_lfs.get(path.name) else 'MISMATCH'} "
              f"({time.time() - t1:.0f}s)", flush=True)
    record["checks"]["weights_are_safetensors"] = bool(weights) and all(
        p.suffix == ".safetensors" for p in weights
    )
    record["checks"]["every_weight_file_matches_hub_lfs_sha256"] = bool(weights) and all(
        w["matches_hub"] for w in record["weight_files"].values()
    )
    record["checks"]["no_quantization_config"] = "quantization_config" not in config
    banned = [p.name for p in local.glob("*")
              for marker in xc.FORBIDDEN_QUANTIZATION if marker in p.name.lower()]
    record["checks"]["no_quantized_files"] = not banned
    record["checks"]["declared_dtype_is_bfloat16"] = record["weight_dtype_declared"] == "bfloat16"
    record["checks"]["architecture_is_qwen2_causal_lm"] = config.get("architectures") == [
        "Qwen2ForCausalLM"
    ]
    record["status"] = "PASS" if all(record["checks"].values()) else "FAIL"

    provenance.write_json(root / xc.MODEL_REVISION_PATH, record)
    provenance.write_checksum_file(root / xc.MODEL_REVISION_PATH, root / xc.MODEL_REVISION_SHA_PATH)
    for name, ok in record["checks"].items():
        print(f"  {'PASS' if ok else 'FAIL'}  {name}", flush=True)
    print(f"PIN STATUS: {record['status']}", flush=True)
    return 0 if record["status"] == "PASS" else 1


# --------------------------------------------------------------------------
# Stage gpu
# --------------------------------------------------------------------------


def _free() -> None:
    """Return GPU memory once the caller has dropped its model references."""
    import torch

    gc.collect()
    torch.cuda.empty_cache()


def _peaks() -> dict[str, float]:
    import torch

    return {
        f"cuda:{i}": round(torch.cuda.max_memory_allocated(i) / 1024**3, 3)
        for i in range(torch.cuda.device_count())
    }


def _reset_peaks() -> None:
    import torch

    for i in range(torch.cuda.device_count()):
        torch.cuda.reset_peak_memory_stats(i)


def _score_development(model: Any, tokenizer: Any, tokenization: Any) -> list[dict[str, Any]]:
    out = []
    for text in xc.DEVELOPMENT_PROMPTS:
        rendered = scoring.render_chat_prompt(tokenizer, text)
        result = scoring.score_prompt(model, tokenizer, rendered, tokenization)
        out.append({"prompt": text, "is_study_prompt": False, **result,
                    "margin": result["raw_score_met"] - result["raw_score_not_met"]})
    return out


def check_reference_14b(token: str | None, cache_dir: str | None) -> dict[str, Any]:
    """Frozen 14B on one GPU through the Day-3 loader: smoke scores must reproduce."""
    from run_day3_inference import load_model

    tokenizer, model = load_model(
        qc.MODEL_IDS[qc.REFERENCE_TAG], qc.REFERENCE_REVISION, token, cache_dir
    )
    tokenization = scoring.resolve_label_tokenization(
        tokenizer, scoring.render_chat_prompt(tokenizer, prompts.label_reference_message())
    )
    result = scoring.score_prompt(
        model, tokenizer, scoring.render_chat_prompt(tokenizer, qc.SMOKE_PROMPT), tokenization
    )
    record = {
        "model_id": qc.MODEL_IDS[qc.REFERENCE_TAG],
        "revision": qc.REFERENCE_REVISION,
        "placement": "single GPU (Day-3 loader)",
        "smoke_raw_score_met": result["raw_score_met"],
        "smoke_raw_score_not_met": result["raw_score_not_met"],
        "expected": [qc.REFERENCE_SMOKE_SCORE_MET, qc.REFERENCE_SMOKE_SCORE_NOT_MET],
        "chat_template_sha256": provenance.sha256_text(tokenizer.chat_template or ""),
        "label_tokenization": tokenization.to_dict(),
        "is_study_prompt": False,
    }
    record["checks"] = {
        "smoke_scores_reproduce_exactly": result["raw_score_met"] == qc.REFERENCE_SMOKE_SCORE_MET
        and result["raw_score_not_met"] == qc.REFERENCE_SMOKE_SCORE_NOT_MET,
        "chat_template_matches_frozen": record["chat_template_sha256"]
        == xc.REFERENCE_CHAT_TEMPLATE_SHA256,
    }
    record["status"] = "PASS" if all(record["checks"].values()) else "FAIL"
    del model, tokenizer
    _free()
    return record


def check_sharding_equivalence(root: Path, token: str | None, cache_dir: str | None) -> dict[str, Any]:
    """Frozen 32B across two GPUs must reproduce its one-GPU development scores."""
    frozen = json.loads((root / qc.PREFLIGHT_PATH).read_text(encoding="utf-8"))
    frozen_dev = frozen["models"][qc.TAG_32B]["development_prompts"]
    expected = [(d["raw_score_met"], d["raw_score_not_met"]) for d in frozen_dev]
    revision = frozen["models"][qc.TAG_32B]["revision"]

    _reset_peaks()
    t0 = time.time()
    tokenizer, model = qx.load_model_sharded(qc.MODEL_IDS[qc.TAG_32B], revision, token, cache_dir)
    load_seconds = round(time.time() - t0, 1)
    tokenization = scoring.resolve_label_tokenization(
        tokenizer, scoring.render_chat_prompt(tokenizer, prompts.label_reference_message())
    )
    development = _score_development(model, tokenizer, tokenization)
    observed = [(d["raw_score_met"], d["raw_score_not_met"]) for d in development]
    placement = qx.placement_summary(model)
    record = {
        "model_id": qc.MODEL_IDS[qc.TAG_32B],
        "revision": revision,
        "purpose": xc.SHARDING_EQUIVALENCE_CHECK,
        "expected_single_gpu": expected,
        "expected_source": qc.PREFLIGHT_PATH,
        "observed_two_gpu": observed,
        "load_seconds": load_seconds,
        "peak_gpu_memory_gib": _peaks(),
        "placement": placement,
        "development_prompts": development,
    }
    record["checks"] = {
        "expected_matches_config_restatement": [tuple(e) for e in expected]
        == [tuple(e) for e in xc.REFERENCE_32B_DEVELOPMENT_SCORES],
        "two_gpu_scores_identical_to_one_gpu": observed == expected,
        "placement_spans_two_gpus": len(placement["per_device"]) == xc.GPU_COUNT,
        "no_offload": placement["all_parameters_on_gpu"],
    }
    record["status"] = "PASS" if all(record["checks"].values()) else "FAIL"
    del model, tokenizer
    _free()
    return record


def check_72b(root: Path, pin: dict, token: str | None, cache_dir: str | None) -> dict[str, Any]:
    from preflight_qwen_scale import render_continuity
    from transformers import AutoTokenizer

    model_id, revision = pin["model_id"], pin["revision"]
    record: dict[str, Any] = {"model_id": model_id, "revision": revision, "checks": {}}

    tokenizer = AutoTokenizer.from_pretrained(
        model_id, revision=revision, token=token, cache_dir=cache_dir
    )
    record["chat_template_sha256"] = provenance.sha256_text(tokenizer.chat_template or "")
    continuity = render_continuity(tokenizer, root)
    record["render_continuity"] = continuity
    record["label_tokenization"] = continuity["label_tokenization"]
    reference_tok = json.loads(
        (root / qc.REFERENCE_RUN_RECORD_PATH).read_text(encoding="utf-8")
    )["label_tokenization"]
    tok = continuity["label_tokenization"]
    record["checks"].update(
        {
            "chat_template_identical_to_14b": record["chat_template_sha256"]
            == xc.REFERENCE_CHAT_TEMPLATE_SHA256,
            "labels_are_single_token": bool(tok["single_token_equivalence"]),
            "scoring_method_is_single_token_next_logit": tok["scoring_method"]
            == xc.REQUIRED_SCORING_METHOD,
            "label_tokens_decode_to_A_and_B": continuity["decoded_met_token"] == LABEL_MET
            and continuity["decoded_not_met_token"] == LABEL_NOT_MET,
            "label_token_ids_identical_to_14b": tok["met_token_ids"]
            == reference_tok["met_token_ids"]
            and tok["not_met_token_ids"] == reference_tok["not_met_token_ids"],
            "label_tokenization_stable_on_all_s3_prompts": continuity[
                "n_label_tokenization_mismatches"
            ] == 0,
            "all_s3_prompts_render_byte_identical_to_14b": continuity["n_prompts_rendered"]
            == xc.N_ROWS and continuity["n_render_mismatches"] == 0,
        }
    )
    if not all(record["checks"].values()):
        record["status"] = "FAIL"
        record["problems"] = ["tokenizer / rendering continuity failed; 72B not loaded"]
        return record

    loads: list[dict[str, Any]] = []
    for attempt in (1, 2):
        _reset_peaks()
        t0 = time.time()
        try:
            tok72, model = qx.load_model_sharded(model_id, revision, token, cache_dir)
        except Exception as error:  # noqa: BLE001 - reported, never worked around
            record["checks"][f"load_{attempt}_succeeded"] = False
            record["problems"] = [f"load {attempt} failed: {type(error).__name__}: {str(error)[:400]}"]
            record["status"] = "FAIL"
            record["loads"] = loads
            return record
        load_seconds = round(time.time() - t0, 1)
        tokenization = scoring.resolve_label_tokenization(
            tok72, scoring.render_chat_prompt(tok72, prompts.label_reference_message())
        )
        first = _score_development(model, tok72, tokenization)
        second = _score_development(model, tok72, tokenization)
        placement = qx.placement_summary(model)
        loads.append(
            {
                "attempt": attempt,
                "load_seconds": load_seconds,
                "peak_gpu_memory_gib": _peaks(),
                "placement": placement,
                "parameter_count": int(sum(p.numel() for p in model.parameters())),
                "label_tokenization": tokenization.to_dict(),
                "scores_pass_1": [(d["raw_score_met"], d["raw_score_not_met"]) for d in first],
                "scores_pass_2": [(d["raw_score_met"], d["raw_score_not_met"]) for d in second],
                "development_prompts": first,
            }
        )
        print(f"72B load {attempt}: {load_seconds}s peaks {_peaks()}", flush=True)
        del model, tok72
        _free()

    all_scores = [s for load in loads for s in (load["scores_pass_1"], load["scores_pass_2"])]
    record["loads"] = loads
    record["placement"] = loads[0]["placement"]
    record["parameter_count"] = loads[0]["parameter_count"]
    record["checks"].update(
        {
            "loaded_twice": len(loads) == 2,
            "weights_are_bfloat16": all(l["placement"]["dtypes"] == ["torch.bfloat16"] for l in loads),
            "no_offload": all(l["placement"]["all_parameters_on_gpu"] for l in loads),
            "placement_spans_two_gpus": all(
                len(l["placement"]["per_device"]) == xc.GPU_COUNT for l in loads
            ),
            "placement_identical_across_loads": loads[0]["placement"]["device_map_sha256"]
            == loads[1]["placement"]["device_map_sha256"],
            "development_scores_identical_across_passes_and_loads": all(
                s == all_scores[0] for s in all_scores
            ),
            "label_tokenization_matches_render_check": all(
                l["label_tokenization"] == record["label_tokenization"] for l in loads
            ),
            "parameter_count_matches_index_metadata": loads[0]["parameter_count"]
            == pin.get("parameter_metadata", {}).get("parameter_count_if_bf16"),
        }
    )
    record["status"] = "PASS" if all(record["checks"].values()) else "FAIL"
    return record


def stage_gpu(root: Path, token: str | None, cache_dir: str | None) -> int:
    import torch

    revision_path, revision_sha = root / xc.MODEL_REVISION_PATH, root / xc.MODEL_REVISION_SHA_PATH
    if not (revision_path.is_file() and revision_sha.is_file()
            and provenance.verify_checksum_file(revision_path, revision_sha)):
        print("PREFLIGHT FAIL: model_revision.json missing or does not match its checksum", flush=True)
        return 2
    pin = json.loads(revision_path.read_text(encoding="utf-8"))
    if pin.get("status") != "PASS":
        print("PREFLIGHT FAIL: the pin stage did not pass", flush=True)
        return 2

    environment = provenance.environment_snapshot(include_gpu=True)
    import accelerate

    environment["packages"]["accelerate"] = accelerate.__version__
    environment["accelerate_path"] = str(Path(accelerate.__file__).parent)
    environment["cuda_runtime"] = torch.version.cuda
    environment["slurm"] = {
        "job_id": os.environ.get("SLURM_JOB_ID"),
        "node": os.environ.get("SLURMD_NODENAME"),
        "partition": os.environ.get("SLURM_JOB_PARTITION"),
        "gpus": os.environ.get("CUDA_VISIBLE_DEVICES"),
    }
    packages = environment["packages"]
    devices = environment.get("gpu", {}).get("devices", [])
    stack = {
        f"{name}_matches_frozen_14b_run": packages.get(name) == version
        for name, version in xc.REFERENCE_STACK.items()
    }
    stack["two_h100_80gb_on_one_node"] = len(devices) == xc.GPU_COUNT and all(
        "H100" in d.get("name", "") and d.get("total_memory_bytes", 0) >= 79 * 1024**3
        for d in devices
    )
    stack["accelerate_version_is_pinned"] = packages.get("accelerate") == xc.ACCELERATE_VERSION
    stack["accelerate_from_overlay"] = environment["accelerate_path"].startswith(
        xc.ACCELERATE_OVERLAY
    )

    report: dict[str, Any] = {
        "study": xc.STUDY_NAME,
        "purpose": xc.PREFLIGHT_SCOPE,
        "scores_any_s3_prompt": False,
        "model_revision_sha256": provenance.sha256_file(revision_path),
        "started_at": provenance.utc_now(),
        "hardware": {
            "gpu_count": len(devices),
            "gpu_names": [d.get("name") for d in devices],
            "parallelism": xc.PARALLELISM,
            "device_map": xc.DEVICE_MAP,
            "max_memory_per_gpu": xc.MAX_MEMORY_PER_GPU,
        },
        "stack_checks": stack,
    }

    print("[1/3] frozen 14B smoke reproduction (one GPU) ...", flush=True)
    report["reference_14b"] = check_reference_14b(token, cache_dir)
    print(f"      {report['reference_14b']['status']}", flush=True)
    print("[2/3] 32B two-GPU sharding equivalence ...", flush=True)
    report["sharding_equivalence_32b"] = check_sharding_equivalence(root, token, cache_dir)
    print(f"      {report['sharding_equivalence_32b']['status']}", flush=True)

    gates_ok = (
        all(stack.values())
        and report["reference_14b"]["status"] == "PASS"
        and report["sharding_equivalence_32b"]["status"] == "PASS"
    )
    if gates_ok:
        print("[3/3] 72B tokenizer continuity, two loads, development prompts ...", flush=True)
        report["model_72b"] = check_72b(root, pin, token, cache_dir)
    else:
        report["model_72b"] = {"status": "NOT RUN", "problems": ["an earlier gate failed"]}
    print(f"      {report['model_72b']['status']}", flush=True)

    report["finished_at"] = provenance.utc_now()
    report["status"] = "PASS" if gates_ok and report["model_72b"]["status"] == "PASS" else "FAIL"
    environment["peak_gpu_memory_gib_72b"] = (
        report["model_72b"].get("loads", [{}])[0].get("peak_gpu_memory_gib")
    )
    environment["load_seconds_72b"] = [l["load_seconds"] for l in report["model_72b"].get("loads", [])]
    provenance.write_json(root / xc.PREFLIGHT_PATH, report)
    provenance.write_json(root / xc.ENVIRONMENT_PATH, environment)

    for section in ("stack_checks",):
        for name, ok in report[section].items():
            print(f"  {'PASS' if ok else 'FAIL'}  {name}", flush=True)
    for section in ("reference_14b", "sharding_equivalence_32b", "model_72b"):
        for name, ok in report[section].get("checks", {}).items():
            print(f"  {'PASS' if ok else 'FAIL'}  {section}.{name}", flush=True)
    print(f"PREFLIGHT STATUS: {report['status']}", flush=True)
    return 0 if report["status"] == "PASS" else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, choices=("pin", "gpu"))
    parser.add_argument("--root", default=str(provenance.repo_root()))
    parser.add_argument("--hf-token-file", default=os.environ.get("HF_TOKEN_FILE"))
    parser.add_argument("--cache-dir", default=None)
    args = parser.parse_args()
    root = Path(args.root)
    _refuse_if_inference_exists(root)
    token = _token(args.hf_token_file)
    if args.stage == "pin":
        return stage_pin(root, token, args.cache_dir)
    return stage_gpu(root, token, args.cache_dir)


if __name__ == "__main__":
    raise SystemExit(main())
