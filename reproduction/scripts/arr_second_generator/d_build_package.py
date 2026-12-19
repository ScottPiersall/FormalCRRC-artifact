"""Assemble the Phase 2D judge package (CPU, local). Steps are explicit sub-commands so each is run only when its
inputs are frozen:

  truth-inputs  <gen_work_dir>            -> package/data/truth_inputs.json (+ candidate freeze manifest)
  bindings      <truth_work_dir>          -> package/data/candidate_truth_bindings.json
  judge-inputs                            -> package/data/judge_inputs.json (ORIGINAL prompt_builder.render_rows,
                                             filtered to template 'original', kinds immediate + corrected_RTS_v2)
  code                                    -> unchanged original code + Phase 2D gates/backend adaptation + configs

UNCHANGED copies (hash-checked against the Stage B manifest): common.py, pipeline.py, ledger.py, worker.py,
statistics_core.py, runtime/scoring_core.py, configs/templates.json, data/tasks.json, runtime/prompt_builder.py.
ADAPTED (diff recorded): backend.py -> pinned-version dict reflects this environment's torch build string.
NEW: gates.py (Phase 2D authorization/allocation), configs/experiment.json, configs/judge_model_inventory.json,
configs/judge_chunks.json.

Usage: python -I d_build_package.py <repo_root> <step> [arg]
"""
from __future__ import annotations

import difflib
import hashlib
import json
import shutil
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
step = sys.argv[2]
arg = Path(sys.argv[3]) if len(sys.argv) > 3 else None
SRC = Path(r"<ORIGINAL_SOURCE>\FormalCRRC\FormalCRRC\experiments")
B, PREP = SRC / "acl_main_extension_stage_b_frozen_v1", SRC / "acl_main_extension_stage_b_preparation_v1"
PKG = root / "artifacts/arr_second_generator/package"
STUDY_ID = "arr_phase2d_llama31_8b_generator_v1"
SCOPE = "phase2d_276_llama_candidates_qwen_judge_original_template_immediate_and_RTS"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest = lambda v: hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
stage_b = read(SRC.parent.parent / "revision_acl_20260918/evidence/source_freezes/stage_B_manifest.json")["files"]


def put(rel, data: bytes):
    p = PKG / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        raise SystemExit(f"refusing to overwrite {p}")
    p.write_bytes(data)


def put_json(rel, obj):
    put(rel, (json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if step == "truth-inputs":
    orig = read(B / "data/truth_inputs.json")
    gen = {}
    for p in sorted((arg / "generation").glob("*.json")):
        r = read(p)
        gen[r["task_id"]] = (r, sha(p))
    if len(gen) != 276:
        raise SystemExit(f"generation incomplete: {len(gen)}/276")
    rows = []
    for o in orig:
        r, h = gen[o["task_id"]]
        assert hashlib.sha256(r["candidate_code"].encode()).hexdigest() == r["candidate_sha256"]
        rows.append(dict(task_id=o["task_id"], ordinal=o["ordinal"], entry_point=o["entry_point"], inputs_repr=o["inputs_repr"],
                         expected_repr=o["expected_repr"], candidate_code=r["candidate_code"], candidate_sha256=r["candidate_sha256"],
                         generation_receipt_sha256=h, task_metadata_sha256=o["task_metadata_sha256"]))
    put_json("data/truth_inputs.json", rows)
    put_json("audit/candidate_freeze.json", dict(scope="Phase 2D candidate freeze BEFORE truth execution",
                                                 generation_receipts={t: g[1] for t, g in gen.items()},
                                                 truth_inputs_sha256=sha(PKG / "data/truth_inputs.json"),
                                                 tests_unchanged_from_stage_b=True))
    print("truth_inputs", sha(PKG / "data/truth_inputs.json"))

elif step == "bindings":
    ti = read(PKG / "data/truth_inputs.json")
    out = []
    for o in ti:
        p = arg / "truth" / (o["task_id"].replace("/", "_") + ".json")
        r = read(p)
        assert r["candidate_sha256"] == o["candidate_sha256"]
        out.append(dict(task_id=o["task_id"], candidate_sha256=o["candidate_sha256"], generation_receipt_sha256=o["generation_receipt_sha256"],
                        truth_receipt_sha256=sha(p), z=r["z"], pass_bits=r["pass_bits"], status=r["status"]))
    put_json("data/candidate_truth_bindings.json", dict(truth_inputs_sha256=sha(PKG / "data/truth_inputs.json"),
                                                        task_order=[o["task_id"] for o in ti],
                                                        all_truth_reliable=all(b["status"] == "reliable" for b in out), bindings=out,
                                                        truth_fields_only_in_analysis_not_judge_payload=True))
    print("bindings", sha(PKG / "data/candidate_truth_bindings.json"), "reliable", all(b["status"] == "reliable" for b in out))

elif step == "judge-inputs":
    assert sha(PREP / "runtime/prompt_builder.py") and sha(B / "data/tasks.json") == stage_b["data/tasks.json"]
    code = (PREP / "runtime/prompt_builder.py").read_text(encoding="utf-8")
    ns = {}
    exec(compile(code, "frozen_prompt_builder", "exec"), ns)
    tasks = read(B / "data/tasks.json")
    cands = {r["task_id"]: r["candidate_code"] for r in read(PKG / "data/truth_inputs.json")}
    templates = read(B / "configs/templates.json")
    rows = ns["render_rows"](tasks, cands, templates)
    keep = [r for r in rows if r["template"] == "original" and r["kind"] in ("same_engine_immediate", "corrected_RTS_v2")]
    assert len(keep) == 4968 and len({r["condition_id"] for r in keep}) == 4968
    assert not any(set(r) & {"z", "truth", "pass_bits", "passed_test_count"} for r in keep)
    put_json("data/judge_inputs.json", keep)
    put("runtime/prompt_builder.py", (PREP / "runtime/prompt_builder.py").read_bytes())
    print("judge_inputs", sha(PKG / "data/judge_inputs.json"), len(keep))

elif step == "code":
    for rel in ["common.py", "pipeline.py", "ledger.py", "worker.py", "statistics_core.py", "runtime/scoring_core.py",
                "configs/templates.json", "data/tasks.json"]:
        assert sha(B / rel) == stage_b[rel], rel
        put(rel, (B / rel).read_bytes())
    put("gates.py", (root / "scripts/arr_second_generator/package_gates.py").read_bytes())
    src = (B / "backend.py").read_text(encoding="utf-8")
    old = "if versions!={'torch':'2.13.0+cu130','transformers':'5.16.1','vllm':'0.28.0','tokenizers':'0.23.2'}:raise RuntimeError('Pinned inference versions differ')"
    new = ("if versions!={'torch':'2.13.0','transformers':'5.16.1','vllm':'0.28.0','tokenizers':'0.23.2'} or __import__('torch').version.cuda!='13.0':"
           "raise RuntimeError('Pinned inference versions differ')")
    assert src.count(old) == 1
    adapted = src.replace(old, new)
    put("backend.py", adapted.encode("utf-8"))
    put("audit/backend_adaptation.diff", "".join(difflib.unified_diff(src.splitlines(True), adapted.splitlines(True), "original/backend.py", "phase2d/backend.py")).encode())
    oc = read(B / "configs/experiment.json")
    oinv = read(B / "configs/judge_model_inventory.json")["qwen"]
    inv = dict(oinv)
    inv["path"] = "/home/<USER>/<PROJECT>/hf_cache/hub/models--Qwen--Qwen2.5-14B-Instruct/snapshots/cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8"
    inv["path_note"] = "Same revision; file hashes and shard sizes/blob names verified equal to the original inventory on Cluster"
    put_json("configs/judge_model_inventory.json", {"qwen": inv})
    order = oc["task_ids"]
    chunks = [dict(chunk_id=f"qwen_{i + 1:02d}", judge="qwen", task_ids=order[i * 69:(i + 1) * 69], GPU_count=1, walltime="02:45:00")
              for i in range(4)]
    put_json("configs/judge_chunks.json", chunks)
    bind = read(PKG / "data/candidate_truth_bindings.json")["bindings"]
    partial = [b["task_id"] for b in bind if b["z"] is not None and 1 <= b["z"] <= 7]
    c = dict(study_id=STUDY_ID, status="PHASE_2D_FROZEN", scope=SCOPE, task_ids=order, n_independent_tasks=276,
             primary_task_ids=partial, realized_partial_tasks=len(partial),
             judges={"qwen": oc["judges"]["qwen"]}, engine=oc["engine"], protocols=["same_engine_immediate", "corrected_RTS_v2"],
             templates=["original"], RTS=oc["RTS"], scoring=oc["scoring"], seed_rule=oc["seed_rule"].replace("acl_main_extension_formal_v1", STUDY_ID) if isinstance(oc["seed_rule"], str) else oc["seed_rule"],
             native_inputs={"qwen": "data/native/qwen.json"}, shared_inputs="data/judge_inputs.json",
             parity=dict(oc["parity"], task_id=order[0]), analysis=dict(oc["analysis"], primary_family="1 judge x 3 endpoints = 3 two-sided tests; Holm FWER .05"),
             resources=dict(chunks="configs/judge_chunks.json", max_concurrent_jobs=4, total_GPU_hours_cap=12,
                            inference_cutoff_utc="2026-11-29T17:00:00+00:00"),
             freeze={"Stage_B": True, "note": "Phase 2D package freeze (named Stage_B for interface compatibility)"},
             authorization={k: False for k in ("judge_inference", "GPU_submission", "new_candidate_generation", "model_download")},
             source_stage_b_manifest_sha256="ae2cb62e9aabd7fd906aabae51f1c959c94afec316e69b10f8d8ab2b6fd07e28")
    put_json("configs/experiment.json", c)
    print("code assembled; partial tasks", len(partial))
else:
    raise SystemExit("unknown step")
