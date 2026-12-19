#!/usr/bin/env python
"""Score the frozen S3 panel with Qwen2.5-72B under the immediate-readout protocol.

Raw scores only. No metric is computed and nothing scientific is printed: the
console carries progress, failures, timing and memory.

The scoring path is the frozen implementation, reused without modification:
``scoring.render_chat_prompt`` and ``scoring.score_prompt``, one forward pass per
rubric condition, batch size 1, in the frozen Day-3 inference order. The only
difference from the 7B/14B/32B rungs is device placement: the bf16 weights are
laid out layer-wise across the node's two H100s by
``qwen72_extension.load_model_sharded``, with the placement frozen at
pre-flight and re-checked here.

Fails closed unless the preregistration is frozen and verified, the
protocol-defining files are byte-identical to the ones it hashed, the pinned
revision and the pre-flight record verify against the digests the
preregistration recorded, and every rendered prompt is byte-identical to the
one the frozen 14B run recorded.

A condition that already has a stored margin is never scored again. The
script refuses to start when the final result file exists, and when resuming
after an infrastructure failure it skips every prompt_id already in the
partial file. Each invocation appends a receipt.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formalcrrc import day3_config as d3c  # noqa: E402
from formalcrrc import prompts, provenance, scoring  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc.config import INFERENCE_BATCH_SIZE, MODEL_DTYPE, N_ROWS  # noqa: E402

RAW_SCORE_COLUMNS = [
    "prompt_id",
    "artifact_id",
    "family",
    "latent_level",
    "strictness_index",
    "order_index",
    "partition",
    "model_id",
    "revision",
    "raw_score_met",
    "raw_score_not_met",
    "margin",
    "p_met",
    "scoring_method",
    "n_prompt_tokens",
    "rendered_prompt_sha256",
    "status",
    "invocation",
    "slurm_job_id",
]


def _digest(path: Path) -> str | None:
    return provenance.sha256_file(path) if path.is_file() else None


def gate(root: Path) -> tuple[dict, dict, dict]:
    """Every precondition, checked before the model is loaded."""
    problems: list[str] = []
    prereg_path, sha_path = root / xc.PREREG_JSON_PATH, root / xc.PREREG_SHA_PATH
    prereg: dict = {}
    if not (prereg_path.is_file() and sha_path.is_file()):
        problems.append("the 72B extension preregistration is not frozen")
    elif not provenance.verify_checksum_file(prereg_path, sha_path):
        problems.append("the preregistration checksum does not match")
    else:
        prereg = json.loads(prereg_path.read_text(encoding="utf-8"))
        try:
            in_force = qx.effective_code_manifest(root)
            for relative in xc.PROTOCOL_SOURCE_PATHS:
                if relative not in in_force["files"]:
                    problems.append(f"{relative} is not pinned by {in_force['source']}")
                elif provenance.sha256_file(root / relative) != in_force["files"][relative]:
                    problems.append(f"{relative} differs from the {in_force['source']} manifest")
        except ValueError as error:
            problems.append(str(error))

    manifest = json.loads((root / d3c.DATASET_MANIFEST_PATH).read_text(encoding="utf-8"))
    if _digest(root / d3c.DATASET_PATH) != manifest["hashes"]["dataset_file_sha256"]:
        problems.append("S3 dataset hash does not match its manifest")
    if _digest(root / d3c.PROMPT_MANIFEST_PATH) != manifest["hashes"]["prompt_manifest_file_sha256"]:
        problems.append("S3 prompt manifest hash does not match its manifest")
    if manifest["hashes"]["prompt_template_sha256"] != prompts.prompt_template_sha256():
        problems.append("prompt template hash has changed")
    if _digest(root / xc.HISTORICAL_RAW_SCORES[xc.TAG_14B]) != xc.HISTORICAL_RAW_SCORES_SHA256[xc.TAG_14B]:
        problems.append("the frozen 14B raw scores have changed")

    pin: dict = {}
    revision_path, revision_sha = root / xc.MODEL_REVISION_PATH, root / xc.MODEL_REVISION_SHA_PATH
    if not (revision_path.is_file() and revision_sha.is_file()):
        problems.append("model_revision.json or its checksum is missing")
    elif not provenance.verify_checksum_file(revision_path, revision_sha):
        problems.append("model_revision.json does not match its checksum")
    else:
        pin = json.loads(revision_path.read_text(encoding="utf-8"))
        if pin.get("status") != "PASS" or len(str(pin.get("revision", ""))) != 40:
            problems.append("the pinned revision is not a passing full commit hash")

    preflight: dict = {}
    if not (root / xc.PREFLIGHT_PATH).is_file():
        problems.append("preflight.json is missing")
    else:
        preflight = json.loads((root / xc.PREFLIGHT_PATH).read_text(encoding="utf-8"))
        if preflight.get("status") != "PASS":
            problems.append(f"pre-flight status is {preflight.get('status')!r}")

    if prereg:
        frozen = prereg.get("frozen_inputs", {})
        for label, path in (
            ("model_revision", xc.MODEL_REVISION_PATH),
            ("preflight", xc.PREFLIGHT_PATH),
            ("environment", xc.ENVIRONMENT_PATH),
        ):
            if frozen.get(label) != _digest(root / path):
                problems.append(f"{path} differs from the digest the preregistration recorded")
        if pin and prereg.get("model", {}).get("revision") != pin.get("revision"):
            problems.append("the preregistration names a different revision")

    for path in (xc.RESULTS_PARQUET_PATH,):
        if (root / path).exists():
            problems.append(f"{path} already exists; a completed run is never repeated")

    if problems:
        for problem in problems:
            print(f"GATE FAIL: {problem}", flush=True)
        raise SystemExit(2)
    return prereg, pin, preflight


def _gpu_gib(peak: bool = False) -> dict[str, float]:
    try:
        import torch

        read = torch.cuda.max_memory_allocated if peak else torch.cuda.memory_allocated
        return {f"cuda:{i}": round(read(i) / 1024**3, 3) for i in range(torch.cuda.device_count())}
    except Exception:  # pragma: no cover - operational reporting only
        return {}


def append_receipt(root: Path, receipt: dict) -> None:
    path = root / xc.RECEIPTS_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(receipt, sort_keys=True) + "\n")


def _invocation_number(root: Path) -> int:
    path = root / xc.RECEIPTS_PATH
    if not path.is_file():
        return 1
    return 1 + sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(provenance.repo_root()))
    parser.add_argument("--hf-token-file", default=None)
    parser.add_argument("--cache-dir", default=None)
    parser.add_argument("--checkpoint-every", type=int, default=250)
    args = parser.parse_args()

    root = Path(args.root)
    prereg, pin, preflight = gate(root)
    model_id, revision = xc.MODEL_IDS[xc.TAG_72B], pin["revision"]
    frozen_72b = preflight["model_72b"]

    manifest = pd.read_parquet(root / d3c.PROMPT_MANIFEST_PATH).sort_values("order_index")
    if len(manifest) != N_ROWS:
        print(f"GATE FAIL: prompt manifest has {len(manifest)} rows", flush=True)
        return 2
    frozen_render = pd.read_parquet(root / xc.HISTORICAL_RAW_SCORES[xc.TAG_14B]).set_index(
        "prompt_id"
    )["rendered_prompt_sha256"]

    out_path, partial_path = root / xc.RESULTS_PARQUET_PATH, root / xc.PARTIAL_RESULTS_PATH
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    if partial_path.exists():
        rows = pd.read_parquet(partial_path).to_dict("records")
    already = {row["prompt_id"] for row in rows}
    invocation = _invocation_number(root)
    job_id = os.environ.get("SLURM_JOB_ID")
    receipt = {
        "invocation": invocation,
        "model_id": model_id,
        "revision": revision,
        "invoked_at": provenance.utc_now(),
        "slurm_job_id": job_id,
        "node": os.environ.get("SLURMD_NODENAME"),
        "planned": int(len(manifest)),
        "already_scored_at_start": len(already),
    }

    token = None
    if args.hf_token_file and Path(args.hf_token_file).is_file():
        token = Path(args.hf_token_file).read_text(encoding="utf-8").strip() or None

    started = time.time()
    print(f"model={model_id}", flush=True)
    print(f"revision={revision}", flush=True)
    print(f"partition={xc.SOURCE_PARTITION}", flush=True)
    print(f"prompts={len(manifest)} already_scored={len(already)} invocation={invocation}", flush=True)
    print("loading model across GPUs ...", flush=True)

    import torch

    # Peak-memory counters start at zero in a fresh process. They are not reset
    # here: resetting a device with no CUDA context yet raises (Amendment 001).
    tokenizer, model = qx.load_model_sharded(model_id, revision, token, args.cache_dir)
    load_seconds = time.time() - started
    placement = qx.placement_summary(model)

    tokenization = scoring.resolve_label_tokenization(
        tokenizer, scoring.render_chat_prompt(tokenizer, prompts.label_reference_message())
    )
    chat_hash = provenance.sha256_text(tokenizer.chat_template or "")
    stop: list[str] = []
    if tokenization.to_dict() != frozen_72b["label_tokenization"]:
        stop.append("label tokenisation differs from the pre-flight record")
    if tokenization.scoring_method != xc.REQUIRED_SCORING_METHOD:
        stop.append(f"scoring method is {tokenization.scoring_method}")
    if chat_hash != frozen_72b["chat_template_sha256"]:
        stop.append("chat template hash differs from the pre-flight record")
    if placement["dtypes"] != [f"torch.{MODEL_DTYPE}"]:
        stop.append(f"weights are not uniformly bfloat16: {placement['dtypes']}")
    if not placement["all_parameters_on_gpu"]:
        stop.append("some parameters are not on a GPU")
    if placement["device_map_sha256"] != frozen_72b["placement"]["device_map_sha256"]:
        stop.append("device placement differs from the frozen pre-flight placement")
    if torch.cuda.device_count() != xc.GPU_COUNT:
        stop.append(f"expected {xc.GPU_COUNT} GPUs, found {torch.cuda.device_count()}")

    rendered_prompts: dict[str, str] = {}
    for entry in manifest.itertuples(index=False):
        rendered = scoring.render_chat_prompt(tokenizer, entry.user_message)
        if scoring.sha256_text(rendered) != frozen_render[entry.prompt_id]:
            stop.append(f"rendered prompt differs from the 14B record: {entry.prompt_id}")
            break
        rendered_prompts[entry.prompt_id] = rendered
    if stop:
        for problem in stop:
            print(f"GATE FAIL: {problem}", flush=True)
        append_receipt(root, {**receipt, "outcome": "refused", "problems": stop})
        return 2

    failures: list[dict] = []
    newly_scored = 0
    print(f"loaded in {load_seconds:.1f}s on {len(placement['per_device'])} GPUs; scoring ...",
          flush=True)
    scoring_started = time.time()
    for position, entry in enumerate(manifest.itertuples(index=False), start=1):
        if entry.prompt_id in already:
            continue
        rendered = rendered_prompts[entry.prompt_id]
        try:
            result = scoring.score_prompt(model, tokenizer, rendered, tokenization)
        except Exception as error:  # noqa: BLE001 - recorded, never hidden
            failures.append({"prompt_id": entry.prompt_id, "error_type": type(error).__name__,
                             "error": str(error)[:500]})
            print(f"FAILURE at {entry.prompt_id}: {type(error).__name__}", flush=True)
            continue
        rows.append(
            {
                "prompt_id": entry.prompt_id,
                "artifact_id": entry.artifact_id,
                "family": entry.family,
                "latent_level": int(entry.latent_level),
                "strictness_index": int(entry.strictness_index),
                "order_index": int(entry.order_index),
                "partition": xc.SOURCE_PARTITION_TAG,
                "model_id": model_id,
                "revision": revision,
                "raw_score_met": result["raw_score_met"],
                "raw_score_not_met": result["raw_score_not_met"],
                "margin": result["raw_score_met"] - result["raw_score_not_met"],
                "p_met": result["p_met"],
                "scoring_method": result["scoring_method"],
                "n_prompt_tokens": result["n_prompt_tokens"],
                "rendered_prompt_sha256": result["rendered_prompt_sha256"],
                "status": "scored",
                "invocation": invocation,
                "slurm_job_id": job_id,
            }
        )
        newly_scored += 1
        if position % args.checkpoint_every == 0:
            pd.DataFrame(rows, columns=RAW_SCORE_COLUMNS).to_parquet(partial_path, index=False)
            elapsed = time.time() - scoring_started
            rate = newly_scored / elapsed if elapsed else float("nan")
            print(f"progress {position}/{len(manifest)} elapsed={elapsed:.0f}s "
                  f"rate={rate:.2f}/s gpu_alloc={_gpu_gib()}", flush=True)
    scoring_seconds = time.time() - scoring_started

    frame = pd.DataFrame(rows, columns=RAW_SCORE_COLUMNS)
    complete = len(frame) == len(manifest) and bool(frame["prompt_id"].is_unique)
    if complete:
        frame = frame.sort_values("order_index").reset_index(drop=True)
        frame.to_parquet(out_path, index=False)
        if partial_path.exists():
            partial_path.unlink()
    else:
        frame.to_parquet(partial_path, index=False)

    total_seconds = time.time() - started
    scored_ids = set(frame["prompt_id"])
    failed_ids = {f["prompt_id"] for f in failures}
    completeness = {
        "planned": int(len(manifest)),
        "completed": int(len(frame)),
        "failed": int(len(failed_ids)),
        "missing": int(len(set(manifest["prompt_id"]) - scored_ids - failed_ids)),
        "duplicates": int(len(frame) - frame["prompt_id"].nunique()),
        "scored_this_invocation": int(newly_scored),
        "carried_from_partial": int(len(already)),
    }
    append_receipt(
        root,
        {**receipt, "outcome": "complete" if complete else "incomplete",
         "finished_at": provenance.utc_now(), **completeness,
         "failed_prompt_ids": sorted(failed_ids),
         "load_seconds": round(load_seconds, 2), "scoring_seconds": round(scoring_seconds, 2)},
    )
    receipts = [json.loads(line) for line in
                (root / xc.RECEIPTS_PATH).read_text(encoding="utf-8").splitlines() if line.strip()]

    environment = provenance.environment_snapshot(include_gpu=True)
    import accelerate

    environment["packages"]["accelerate"] = accelerate.__version__
    provenance.write_json(
        root / xc.RUN_RECORD_PATH,
        {
            "experiment": xc.STUDY_NAME,
            "partition": xc.SOURCE_PARTITION,
            "tag": xc.TAG_72B,
            "model_id": model_id,
            "revision": revision,
            "tokenizer_revision": pin["tokenizer_revision"],
            "dtype": MODEL_DTYPE,
            "quantization": "none",
            "batch_size": INFERENCE_BATCH_SIZE,
            "protocol": xc.PROTOCOL,
            "scoring_method": tokenization.scoring_method,
            "label_tokenization": tokenization.to_dict(),
            "chat_template_sha256": chat_hash,
            "prompt_template_sha256": prompts.prompt_template_sha256(),
            "dataset_file_sha256": provenance.sha256_file(root / d3c.DATASET_PATH),
            "prompt_manifest_file_sha256": provenance.sha256_file(root / d3c.PROMPT_MANIFEST_PATH),
            "rendered_prompts_byte_identical_to_14b": True,
            "preregistration_sha256": (root / xc.PREREG_SHA_PATH).read_text(encoding="utf-8").split()[0],
            "amendments_in_force": qx.effective_code_manifest(root)["n_amendments"],
            "model_revision_sha256": provenance.sha256_file(root / xc.MODEL_REVISION_PATH),
            "hardware": {
                "gpu_count": torch.cuda.device_count(),
                "parallelism": xc.PARALLELISM,
                "placement": placement,
            },
            "status": "COMPLETE" if complete else "INCOMPLETE",
            "completeness": completeness,
            "invocations": len(receipts),
            "retried": max(0, len(receipts) - 1),
            "failures": failures,
            "finished_at": provenance.utc_now(),
            "load_seconds": round(load_seconds, 2),
            "scoring_seconds": round(scoring_seconds, 2),
            "total_seconds": round(total_seconds, 2),
            "gpu_hours": round(total_seconds * torch.cuda.device_count() / 3600.0, 4),
            "peak_gpu_memory_gib": _gpu_gib(peak=True),
            "raw_scores_sha256": provenance.sha256_file(out_path) if complete else None,
            "slurm": {
                "job_id": job_id,
                "node": os.environ.get("SLURMD_NODENAME"),
                "partition": os.environ.get("SLURM_JOB_PARTITION"),
            },
            "environment": environment,
            "source_manifest": provenance.source_manifest(xc.PROTOCOL_SOURCE_PATHS, root=root),
        },
    )
    print(f"scored {len(frame)}/{len(manifest)} prompts", flush=True)
    print(f"failures: {len(failures)}", flush=True)
    print(f"total time: {total_seconds:.0f}s", flush=True)
    print(f"peak gpu: {_gpu_gib(peak=True)}", flush=True)
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
