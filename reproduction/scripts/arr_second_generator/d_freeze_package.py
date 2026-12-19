"""Freeze the Phase 2D judge package (after truth binding, before any judge inference).

Writes package/stage_B_manifest.json (name kept for interface compatibility with the unchanged worker/pipeline) with
the SHA-256 of every package file, and package/authorization.json bound to that manifest and to the author's
authorization (12 GPU-h cap, <=4 concurrent jobs, inference cutoff 2026-11-29T17:00:00Z).

Usage: python -I d_freeze_package.py <repo_root>
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve()
PKG = root / "artifacts/arr_second_generator/package"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest = lambda v: hashlib.sha256(json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
required = ["common.py", "pipeline.py", "ledger.py", "worker.py", "backend.py", "gates.py", "statistics_core.py", "d_judge_launch.py",
            "runtime/scoring_core.py", "runtime/prompt_builder.py", "configs/experiment.json", "configs/templates.json",
            "configs/judge_model_inventory.json", "configs/judge_chunks.json", "data/tasks.json", "data/truth_inputs.json",
            "data/candidate_truth_bindings.json", "data/judge_inputs.json", "data/native/qwen.json", "audit/candidate_freeze.json",
            "audit/backend_adaptation.diff"]
for r in required:
    if not (PKG / r).is_file():
        raise SystemExit("missing package file: " + r)
if (PKG / "stage_B_manifest.json").exists():
    raise SystemExit("package already frozen")
c = read(PKG / "configs/experiment.json")
native = read(PKG / "data/native/qwen.json")
assert native["shared_inputs_sha256"] == sha(PKG / "data/judge_inputs.json") and native["original_rows_regression_exact_match"] == 4968
assert native["study_id_in_seed_rule"] == c["study_id"]
files = {r: sha(PKG / r) for r in required}
m = dict(created_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), Stage_B_frozen=True, scope=c["scope"],
         independent_tasks=276, partial_tasks=c["realized_partial_tasks"],
         meaning="Phase 2D judge package: Llama-3.1-8B-Instruct candidates, Qwen2.5-14B judge, original template, immediate + RTS",
         phase2d_protocol_sha256=sha(root / "artifacts/arr_second_generator/frozen/phase2d_protocol.json"),
         amendments=[sha(p) for p in sorted((root / "artifacts/arr_second_generator/amendments").glob("*.json"))], files=files)
(PKG / "stage_B_manifest.json").write_text(json.dumps(m, indent=1))
mh = sha(PKG / "stage_B_manifest.json")
auth = dict(approved=True, allow_judge_inference=True, allow_GPU_submission=True, allow_candidate_generation=False,
            allow_model_download=False, scope=c["scope"], stage_B_sha256=mh, task_ids_sha256=digest(c["task_ids"]),
            maximum_total_GPU_hours=12, maximum_concurrent_jobs=4, inference_cutoff_utc="2026-11-29T17:00:00+00:00",
            automatic_submission=False,
            user_approval_text=("[authorization note redacted for public release]"))
(PKG / "authorization.json").write_text(json.dumps(auth, indent=1))
print("package frozen", mh, "partial", c["realized_partial_tasks"])
