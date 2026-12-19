"""Phase 2D truth execution: the ORIGINAL Stage B truth harness, host-adapted only.

Imported unchanged from the read-only recovered source (hash-checked at start):
  runtime/truth_programs.py (WORKER, SUPERVISOR)   aab05c23d11032fd7e0ce4a7505c4af27f0a5d65e757bf5bc09c1185cecb008d
Logic copied from the original truth.py (d46f0a05...) invoke()/execute(): identical docker flags, payload, 16-receipt
coverage check, pass-bit type check, max 3 attempts (infrastructure only), two-verifier agreement rule, z = sum(bits).

Documented host adaptations (no change to truth semantics):
  A1  WSL distro name 'Ubuntu' instead of 'Ubuntu-24.04' (this workstation).
  A2  image presence check inspects 'python@sha256:80f5d259...' (Docker 29.9.3 returns nothing for a bare-ID
      inspect); the container is still RUN by the pinned image ID with --pull=never, exactly as the original.
  A3  receipts are written under a Phase 2D work directory given on the command line; never-overwrite atomic saves.

Untrusted candidate code is executed ONLY inside the container (network none, read-only root, ALL caps dropped,
no-new-privileges, uid 65534, 32 pids, 768m memory, 1 CPU, 64m noexec tmpfs). Never on the host.

Usage: python -I d_truth.py <truth_inputs.json> <work_dir> [--limit N]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

SRC = Path(r"<ORIGINAL_SOURCE>\FormalCRRC\FormalCRRC\experiments\acl_main_extension_stage_b_preparation_v1")
TRUTH_PROGRAMS_SHA = "aab05c23d11032fd7e0ce4a7505c4af27f0a5d65e757bf5bc09c1185cecb008d"
IMAGE = "sha256:80f5d259a5969c86f6c92145d572de4a68c68e0edd28d4367dec0fb411b42af3"
IMAGE_REF = "python@sha256:80f5d259a5969c86f6c92145d572de4a68c68e0edd28d4367dec0fb411b42af3"
DISTRO = "Ubuntu"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def digest(v):
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    tmp = path.with_name(path.name + ".writing-" + uuid.uuid4().hex)
    with tmp.open("x", encoding="utf-8", newline="\n") as h:
        json.dump(value, h, ensure_ascii=False, indent=2, allow_nan=False)
        h.write("\n")
        h.flush()
        os.fsync(h.fileno())
    os.replace(tmp, path)


if sha(SRC / "runtime/truth_programs.py") != TRUTH_PROGRAMS_SHA:
    raise SystemExit("recovered truth_programs.py does not match its frozen hash")
sys.path.insert(0, str(SRC / "runtime"))
from truth_programs import WORKER, SUPERVISOR  # noqa: E402


def environment():
    r = subprocess.run(["wsl.exe", "-d", DISTRO, "--", "docker", "image", "inspect", IMAGE_REF, "--format", "{{.Id}}"],
                       capture_output=True, timeout=30)
    if r.returncode or r.stdout.decode().strip() != IMAGE:
        raise RuntimeError("Existing pinned CPU image required; never pull")
    return {"checked_utc": now(), "image": IMAGE, "image_ref_inspected": IMAGE_REF, "present": True,
            "inspection_only": True, "new_image_pull": False, "distro": DISTRO}


def invoke(row):
    command = ["wsl.exe", "-d", DISTRO, "--", "docker", "run", "--rm", "--pull=never", "--network=none", "--read-only",
               "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534", "--pids-limit=32",
               "--memory=768m", "--memory-swap=768m", "--cpus=1", "--tmpfs=/tmp:rw,noexec,nosuid,size=64m", "-i", IMAGE,
               "python", "-I", "-c", SUPERVISOR]
    payload = {k: row[k] for k in ["candidate_code", "entry_point", "inputs_repr", "expected_repr"]}
    payload["worker"] = WORKER
    started = time.monotonic()
    try:
        p = subprocess.run(command, input=json.dumps(payload).encode(), capture_output=True, timeout=150)
        if p.returncode:
            return {"status": "container_infrastructure_failure", "returncode": p.returncode,
                    "stderr": p.stderr.decode(errors="replace")[-4000:], "wall_seconds": time.monotonic() - started, "tests": []}
        tests = json.loads(p.stdout)
        if len(tests) != 16 or [(r["verifier"], r["test_index"]) for r in tests] != [(v, i) for v in [0, 1] for i in range(8)]:
            raise ValueError("Unexpected test receipt coverage")
        if any(r.get("passed") is not None and type(r["passed"]) is not bool for r in tests):
            raise ValueError("Unexpected pass bit type")
        infra = any(r.get("passed") is None for r in tests)
        return {"status": "infrastructure_missing" if infra else "completed", "tests": tests,
                "wall_seconds": time.monotonic() - started}
    except (subprocess.TimeoutExpired, json.JSONDecodeError, ValueError) as exc:
        return {"status": "container_or_receipt_infrastructure_failure", "exception": type(exc).__name__,
                "detail": str(exc)[:1000], "wall_seconds": time.monotonic() - started, "tests": []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("truth_inputs")
    ap.add_argument("work")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    rows = json.loads(Path(a.truth_inputs).read_text(encoding="utf-8"))
    work = Path(a.work)
    if len(rows) != 276 or len({r["task_id"] for r in rows}) != 276:
        raise SystemExit("Complete 276-task population required")
    for r in rows:
        if len(r["inputs_repr"]) != 8 or len(r["expected_repr"]) != 8:
            raise SystemExit("Exactly eight tests required")
        if hashlib.sha256(r["candidate_code"].encode()).hexdigest() != r["candidate_sha256"]:
            raise SystemExit("Candidate code changed")
    if list(work.rglob("*.writing-*")):
        raise SystemExit("Partial write requires review")
    env = environment()
    ti_sha = sha(a.truth_inputs)
    if not (work / "environment_at_execution.json").exists():
        save(work / "environment_at_execution.json", dict(env, truth_inputs_sha256=ti_sha))
    n = 0
    for row in rows:
        if a.limit is not None and n >= a.limit:
            break
        tid = row["task_id"].replace("/", "_")
        rp, sp = work / "truth" / f"{tid}.json", work / "started" / f"{tid}.json"
        if rp.exists():
            if json.loads(rp.read_text(encoding="utf-8"))["input_sha256"] != digest(row):
                raise SystemExit("Completed truth receipt binding changed")
            continue
        if sp.exists():
            raise SystemExit(f"Ambiguous prior task {row['task_id']}; preserve and review instead of silently rerunning")
        save(sp, {"task_id": row["task_id"], "started_utc": now(), "input_sha256": digest(row), "truth_inputs_sha256": ti_sha})
        attempts = []
        for i in range(3):
            res = invoke(row)
            ap_ = work / "executions" / f"{tid}_{i}.json"
            save(ap_, dict(res, task_id=row["task_id"], attempt_index=i, input_sha256=digest(row)))
            attempts.append({"path": ap_.relative_to(work).as_posix(), "sha256": sha(ap_)})
            if res["status"] == "completed":
                break
        tests = res["tests"]
        bits = [r["passed"] for r in tests[:8]] if len(tests) == 16 else [None] * 8
        reliable = res["status"] == "completed" and bits == [r["passed"] for r in tests[8:]]
        save(rp, {"task_id": row["task_id"], "candidate_sha256": row["candidate_sha256"],
                  "generation_receipt_sha256": row.get("generation_receipt_sha256"), "input_sha256": digest(row),
                  "truth_inputs_sha256": ti_sha, "image": IMAGE, "attempts": attempts, "tests": tests,
                  "truth_reliable": reliable, "pass_bits": bits, "z": sum(bits) if reliable else None,
                  "status": "reliable" if reliable else ("verifier_disagreement" if res["status"] == "completed" else "infrastructure_missing"),
                  "candidate_repaired": False, "new_model_requests": 0, "completed_utc": now()})
        n += 1
        print(json.dumps({"ordinal": row.get("ordinal"), "task_id": row["task_id"], "z": sum(bits) if reliable else None,
                          "attempts": len(attempts)}), flush=True)
    done = len(list((work / "truth").glob("*.json"))) if (work / "truth").exists() else 0
    print(json.dumps({"truth_receipts": done, "of": 276}), flush=True)


if __name__ == "__main__":
    main()
