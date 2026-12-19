"""2C-2 parameter probe with a NEUTRAL DUMMY prompt (no S3 content). Tests which requested Chat Completions
parameters the account accepts for the selected model. Each rejected parameter is recorded with the API's error and
removed; nothing else is changed. Writes probe/parameter_probe.json. Expected cost < $0.01.

Usage: python -I c2_probe.py <repo_root>
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
import c2_common as C  # noqa: E402

out = root / C.OUT_REL / "probe"
out.mkdir(parents=True, exist_ok=True)
DUMMY = "Reply with exactly one capital letter, A or B. Choose A."
requested = dict(reasoning_effort="none", temperature=0, logprobs=True, top_logprobs=20, store=False, seed=42,
                 max_completion_tokens=16)
log, spent = [], 0.0


def call(params):
    global spent
    body = dict(model=C.MODEL, messages=[{"role": "user", "content": DUMMY}], **params)
    r = C.post_chat(body, max_attempts=3)
    rec = dict(params=params, ok=r["ok"], attempts=r["attempts"])
    if r["ok"]:
        resp = r["response"]
        ch = resp["choices"][0]
        rec.update(returned_model=resp.get("model"), system_fingerprint=resp.get("system_fingerprint"),
                   service_tier=resp.get("service_tier"), usage=resp.get("usage"), finish_reason=ch.get("finish_reason"),
                   content=ch["message"].get("content"), refusal=ch["message"].get("refusal"),
                   logprobs_present=bool((ch.get("logprobs") or {}).get("content")),
                   first_token_top=((ch.get("logprobs") or {}).get("content") or [{}])[0].get("top_logprobs"))
        spent += C.cost_usd(resp.get("usage"))
    log.append(rec)
    return r


params = dict(requested)
rejected = []
for _ in range(8):
    r = call(params)
    if r["ok"]:
        break
    err = r["attempts"][-1].get("error", {})
    p = err.get("param")
    if r["attempts"][-1].get("status") == 400 and p in params:
        rejected.append(dict(param=p, value=params[p], message=err.get("message"), code=err.get("code")))
        params.pop(p)
        continue
    if r["attempts"][-1].get("status") == 400 and p is None:
        msg = (err.get("message") or "").lower()
        hit = [k for k in params if k in msg]
        if hit:
            rejected.append(dict(param=hit[0], value=params[hit[0]], message=err.get("message"), code=err.get("code")))
            params.pop(hit[0])
            continue
    break

# top_logprobs maximum (only if logprobs accepted): try 20 already; if rejected, step down
tl = None
if "top_logprobs" not in params and params.get("logprobs"):
    for v in (10, 5):
        r = call({**params, "top_logprobs": v})
        if r["ok"]:
            tl = v
            params["top_logprobs"] = v
            break

res = dict(study=C.STUDY, utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), model_requested=C.MODEL,
           endpoint=C.ENDPOINT, dummy_prompt=DUMMY, requested=requested, accepted=params, rejected=rejected,
           top_logprobs_fallback=tl, calls=log, est_cost_usd=round(spent, 6),
           note="Neutral dummy prompt only; no S3 content transmitted by this probe.")
(out / "parameter_probe.json").write_text(json.dumps(res, indent=1))
print(json.dumps(dict(accepted=params, rejected=rejected, n_calls=len(log), est_cost_usd=round(spent, 6),
                      last=dict((k, log[-1].get(k)) for k in ("ok", "returned_model", "system_fingerprint", "usage",
                                                                "finish_reason", "content", "logprobs_present",
                                                                "first_token_top"))), indent=1))
