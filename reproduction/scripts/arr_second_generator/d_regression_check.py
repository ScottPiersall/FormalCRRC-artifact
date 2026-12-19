"""Harness regression: re-executed truth for the ORIGINAL Mistral candidates must equal the frozen Stage B bindings.

Compares, task by task, the eight pass bits and z from artifacts/arr_second_generator/harness_regression/truth/*.json
against the hash-verified data/candidate_truth_bindings.json (a9d3c10c...). Writes harness_regression_result.json.

Usage: python -I d_regression_check.py <repo_root>
"""
from __future__ import annotations

import collections
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
B = Path(r"<ORIGINAL_SOURCE>\FormalCRRC\FormalCRRC\experiments\acl_main_extension_stage_b_frozen_v1")
bind_p = B / "data/candidate_truth_bindings.json"
assert hashlib.sha256(bind_p.read_bytes()).hexdigest() == "a9d3c10c083faed01fc82eb4308e10ffaefdf0f58900f2d85a7326f5c5b605e9"
bind = {b["task_id"]: b for b in json.loads(bind_p.read_text(encoding="utf-8"))["bindings"]}
W = root / "artifacts/arr_second_generator/harness_regression"
got = {}
for p in sorted((W / "truth").glob("*.json")):
    r = json.loads(p.read_text(encoding="utf-8"))
    got[r["task_id"]] = r
mism, status = [], collections.Counter()
for tid, b in bind.items():
    r = got.get(tid)
    if r is None:
        mism.append(dict(task_id=tid, reason="missing"))
        continue
    status[r["status"]] += 1
    if r["candidate_sha256"] != b["candidate_sha256"]:
        mism.append(dict(task_id=tid, reason="candidate hash differs"))
    elif r["pass_bits"] != b["pass_bits"] or r["z"] != b["z"]:
        mism.append(dict(task_id=tid, reason="truth differs", recorded_z=b["z"], new_z=r["z"],
                         recorded_bits=b["pass_bits"], new_bits=r["pass_bits"]))
zs = collections.Counter(r["z"] for r in got.values())
res = dict(tasks_recorded=len(bind), tasks_reexecuted=len(got), exact_matches=len(bind) - len(mism), mismatches=mism,
           status_counts=dict(status), z_distribution={str(k): v for k, v in sorted(zs.items(), key=lambda kv: (kv[0] is None, kv[0]))},
           partial_1_to_7=sum(1 for r in got.values() if r["z"] is not None and 1 <= r["z"] <= 7),
           verdict="PASS" if not mism and len(got) == 276 else "FAIL",
           bindings_sha256="a9d3c10c083faed01fc82eb4308e10ffaefdf0f58900f2d85a7326f5c5b605e9")
(root / "artifacts/arr_second_generator/harness_regression_result.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "mismatches"}, indent=1), "\nmismatches:", len(mism))
