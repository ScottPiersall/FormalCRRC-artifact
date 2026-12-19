"""2C-2 main run. Refuses to run unless the freeze verifies. Sends the 5,832 frozen request bodies (manifest order),
8 concurrent workers, checkpointing every completed request (append + fsync) to raw/responses.jsonl.

Rules (frozen):
  * a request with a final record (HTTP 200, or a non-retryable HTTP error) is NEVER re-sent;
  * retries: transport errors and HTTP 408/409/429/5xx only, <= 6 attempts per invocation with exponential backoff
    (Retry-After honoured); a request whose retries were exhausted may be re-attempted in at most ONE later
    invocation (attempt group 2), regardless of outcome of other requests;
  * budget: a request is sent only if spent + in-flight worst case + its own worst case <= $300; otherwise the run
    stops sending and reports BUDGET_STOP;
  * any returned model other than the frozen snapshot is recorded (not dropped) and reported;
  * completeness is verified from the records, independent of process exit status.

Usage: python -I c2_run.py <repo_root>
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import os
import sys
import threading
import time
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
import c2_common as C  # noqa: E402

T = root / C.OUT_REL
fz = T / "frozen"
pj = fz / "c2_protocol.json"
if C.sha256_file(pj) != (fz / "c2_protocol.sha256").read_text().split()[0]:
    raise SystemExit("REFUSING TO RUN: protocol hash mismatch")
P = json.loads(pj.read_text())
for rel, h in P["frozen_files"].items():
    if C.sha256_file(root / rel) != h:
        raise SystemExit(f"REFUSING TO RUN: {rel} does not match the freeze")
if P.get("amendments", 0) != 0:
    raise SystemExit("REFUSING TO RUN: unapproved amendments")
print(f"freeze verified {P['frozen_at_utc']} {C.sha256_file(pj)}", flush=True)

man = pd.read_parquet(T / "manifests/request_manifest.parquet").sort_values("seq")
raw = T / "raw"
raw.mkdir(exist_ok=True)
rp = raw / "responses.jsonl"
prev = {}
if rp.exists():
    for line in rp.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            prev.setdefault(r["request_id"], []).append(r)


def final(rs):
    last = rs[-1]
    return last["ok"] or (isinstance(last.get("final_status"), int) and last["final_status"] not in C.RETRYABLE)


spent0 = sum(C.cost_usd((r.get("response") or {}).get("usage")) for rs in prev.values() for r in rs)
todo = []
for x in man.itertuples(index=False):
    rs = prev.get(x.request_id)
    if rs is None:
        todo.append((x, 1))
    elif not final(rs) and len(rs) < 2:
        todo.append((x, 2))
print(f"previous records {sum(map(len, prev.values()))}, spent ${spent0:.4f}, to send {len(todo)}", flush=True)

budget = C.Budget(C.CAP_USD, spent0)
lock = threading.Lock()
stop = threading.Event()
fh = open(rp, "a", encoding="utf-8")
stats = dict(sent=0, ok=0, failed=0, model_mismatch=0, budget_stop=False)


def work(item):
    x, group = item
    if stop.is_set():
        return
    worst = float(x.worst_case_usd)
    if not budget.reserve(worst):
        stop.set()
        stats["budget_stop"] = True
        return
    body = json.loads(x.body_json)
    t0 = time.time()
    r = C.post_chat(body, max_attempts=6)
    actual = C.cost_usd((r.get("response") or {}).get("usage"))
    budget.settle(worst, actual)
    rec = dict(request_id=x.request_id, arm=x.arm, prompt_id=x.prompt_id, seq=int(x.seq), attempt_group=group,
               body_sha256=x.body_sha256, sent_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
               wall_s=round(time.time() - t0, 3), ok=r["ok"], final_status=r.get("final_status", 200),
               attempts=r["attempts"], response=r.get("response"), cost_usd=actual)
    with lock:
        fh.write(json.dumps(rec) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
        stats["sent"] += 1
        stats["ok" if r["ok"] else "failed"] += 1
        if r["ok"] and r["response"].get("model") != C.MODEL:
            stats["model_mismatch"] += 1
        if stats["sent"] % 250 == 0:
            print(f"sent {stats['sent']}/{len(todo)} ok {stats['ok']} failed {stats['failed']} "
                  f"spent ${budget.spent:.2f}", flush=True)


t0 = time.time()
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    list(ex.map(work, todo))
fh.close()

# completeness from records
final_recs = {}
for line in rp.read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        final_recs[r["request_id"]] = r
n_ok = sum(1 for r in final_recs.values() if r["ok"])
summary = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), wall_s=round(time.time() - t0, 1),
               stats=stats, requests_with_record=len(final_recs), requests_ok=n_ok, expected=len(man),
               complete=(len(final_recs) == len(man) and n_ok == len(man)), spent_usd=round(budget.spent, 4),
               cap_usd=C.CAP_USD, responses_sha256=C.sha256_file(rp), protocol_sha256=C.sha256_file(pj))
inv = len(list((raw).glob("run_summary_*.json"))) + 1
(raw / f"run_summary_{inv}.json").write_text(json.dumps(summary, indent=1))
print("RUN SUMMARY", json.dumps(summary), flush=True)
sys.exit(0 if summary["complete"] else 2)
