"""2C-2 capability preflight on a prospectively selected S3 subset (author approved S3 transmission 2026-11-27).

Subset rule (fixed before any S3 request): within each family, the 2 artifacts with the smallest
sha256('ARR2026-2C2-preflight|' + artifact_id); all 9 thresholds; both arms -> 108 requests.
Reports ONLY compatibility: returned model, parameter acceptance, format compliance (strict parsers),
marker/truncation behaviour, token use, latency, rate-limit headroom, margin availability per arm, projected cost.
NO accuracy, TCE, TRR or arm comparison is computed or printed.

Also builds the immutable full-run request manifest (5,832 rows) and its hash.

Usage: python -I c2_preflight.py <repo_root>
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import statistics as st
import sys
import time
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
sys.path.insert(0, str(root / "src"))
import c2_common as C  # noqa: E402
from formalcrrc import rts_ablation as ra  # noqa: E402

T = root / C.OUT_REL
(T / "preflight").mkdir(parents=True, exist_ok=True)
(T / "manifests").mkdir(parents=True, exist_ok=True)
probe = json.loads((T / "probe/parameter_probe.json").read_text())
PARAMS = dict(probe["accepted"])
PARAMS.pop("max_completion_tokens", None)
MAXTOK = {"P0": 16, "P1": 4096}

ds = pd.read_parquet(root / C.DATASET_PATH)
pm = pd.read_parquet(root / C.PROMPT_MANIFEST_PATH)
base = pm.merge(ds[["prompt_id", "rubric_text", "candidate_response", "formal_truth"]], on="prompt_id",
                validate="one_to_one").sort_values("order_index").reset_index(drop=True)
assert len(base) == C.N_ROWS
assert all(C.sha256_text(m) == h for m, h in zip(base.user_message, base.user_message_sha256))

# ---------------- immutable request manifest (both arms, interleaved by order_index) ----------------
rows = []
for r in base.itertuples(index=False):
    for arm in C.ARMS:
        msg = r.user_message if arm == "P0" else ra.build_rts_message(r.rubric_text, r.candidate_response)
        body = dict(model=C.MODEL, messages=C.build_messages(arm, msg), max_completion_tokens=MAXTOK[arm], **PARAMS)
        rows.append(dict(request_id=C.request_id(arm, r.prompt_id), arm=arm, prompt_id=r.prompt_id,
                         artifact_id=r.artifact_id, family=r.family, strictness_index=int(r.strictness_index),
                         order_index=int(r.order_index), seq=len(rows), user_message_sha256=C.sha256_text(msg),
                         body_json=json.dumps(body, sort_keys=True), body_sha256=C.sha256_text(json.dumps(body, sort_keys=True)),
                         worst_case_usd=C.worst_case_cost(len(msg), MAXTOK[arm])))
man = pd.DataFrame(rows)
assert man.request_id.is_unique and len(man) == 2 * C.N_ROWS
# P0 user bytes must equal the original manifest bytes; P1 must equal the original RTS builder output
assert (man[man.arm == "P0"].user_message_sha256.values == base.user_message_sha256.values).all()
man_path = T / "manifests/request_manifest.parquet"
man.to_parquet(man_path, index=False)

# ---------------- preflight subset ----------------
def hkey(a):
    return hashlib.sha256(f"{C.PREFLIGHT_TAG}|{a}".encode()).hexdigest()

arts = (base.drop_duplicates("artifact_id")[["artifact_id", "family"]]
        .assign(h=lambda d: d.artifact_id.map(hkey)).sort_values("h").groupby("family").head(2))
sub = man[man.artifact_id.isin(arts.artifact_id)].sort_values("seq")
assert len(sub) == 108


def one(row):
    body = json.loads(row.body_json)
    r = C.post_chat(body, max_attempts=4)
    rec = dict(request_id=row.request_id, arm=row.arm, family=row.family, ok=r["ok"], attempts=r["attempts"])
    if r["ok"]:
        resp = r["response"]
        ch = resp["choices"][0]
        txt = ch["message"].get("content")
        lp = (ch.get("logprobs") or {}).get("content")
        parsed = C.parse_p0(txt) if row.arm == "P0" else C.parse_p1(txt)
        rec.update(returned_model=resp.get("model"), finish_reason=ch.get("finish_reason"),
                   refusal=ch["message"].get("refusal"), usage=resp.get("usage"), text=txt,
                   parse=(dict(label=parsed) if row.arm == "P0" else parsed),
                   margin=C.margin_at_verdict(lp, row.arm, txt), cost=C.cost_usd(resp.get("usage")),
                   n_logprob_tokens=len(lp or []))
    return rec


t0 = time.time()
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    recs = list(ex.map(one, sub.itertuples(index=False)))
wall = time.time() - t0
(T / "preflight/preflight_raw.jsonl").write_text("\n".join(json.dumps(r) for r in recs))

# ---------------- compatibility summary (no outcome metrics) ----------------
def arm_summary(a):
    R = [r for r in recs if r["arm"] == a]
    ok = [r for r in R if r["ok"]]
    lab = [r for r in ok if (r["parse"].get("label") is not None)]
    out = dict(n=len(R), http_ok=len(ok), parsed=len(lab),
               finish_reasons=pd.Series([r["finish_reason"] for r in ok]).value_counts().to_dict(),
               refusals=sum(bool(r["refusal"]) for r in ok),
               returned_models=sorted({r["returned_model"] for r in ok}),
               margin_status=pd.Series([r["margin"]["status"] for r in ok]).value_counts().to_dict(),
               prompt_tokens_median=st.median(r["usage"]["prompt_tokens"] for r in ok) if ok else None,
               completion_tokens_median=st.median(r["usage"]["completion_tokens"] for r in ok) if ok else None,
               completion_tokens_max=max(r["usage"]["completion_tokens"] for r in ok) if ok else None,
               reasoning_tokens_total=sum((r["usage"].get("completion_tokens_details") or {}).get("reasoning_tokens", 0) for r in ok),
               cost_usd=round(sum(r["cost"] for r in ok), 5),
               latency_median_s=st.median(r["attempts"][-1]["latency_s"] for r in ok) if ok else None,
               retries=sum(len(r["attempts"]) - 1 for r in R))
    if a == "P1":
        out["parse_reasons"] = pd.Series([r["parse"]["reason"] for r in ok]).value_counts().to_dict()
        out["multiple_markers"] = sum((r["parse"].get("n_markers") or 0) > 1 for r in ok)
    unparsed = [r["text"] for r in ok if r["parse"].get("label") is None][:5]
    out["unparsed_examples"] = [(t or "")[-200:] for t in unparsed]
    return out


S = {a: arm_summary(a) for a in C.ARMS}
per_req = {a: S[a]["cost_usd"] / max(1, S[a]["http_ok"]) for a in C.ARMS}
proj = {a: per_req[a] * C.N_ROWS for a in C.ARMS}
last_hdr = next((r["attempts"][-1].get("headers") for r in reversed(recs) if r["ok"]), {})
pre = dict(study=C.STUDY, label=C.LABEL, utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), model=C.MODEL,
           params=PARAMS, max_completion_tokens=MAXTOK, subset_rule="2 artifacts per family by sha256 tag, all 9 "
           "thresholds, both arms", subset_artifacts=arts[["artifact_id", "family"]].to_dict("records"),
           n_requests=len(recs), wall_s=round(wall, 1), arms=S, projected_main_run_usd=dict(
               P0=round(proj["P0"], 2), P1=round(proj["P1"], 2), total=round(sum(proj.values()), 2),
               total_with_2x_contingency=round(2 * sum(proj.values()), 2)),
           ratelimit_headers_last=last_hdr, request_manifest_sha256=C.sha256_file(man_path),
           note="Compatibility only. No accuracy, TCE, TRR or between-arm comparison computed.")
(T / "preflight/preflight.json").write_text(json.dumps(pre, indent=1, default=str))
print(json.dumps({k: pre[k] for k in ("n_requests", "wall_s", "arms", "projected_main_run_usd", "ratelimit_headers_last")},
                 indent=1, default=str))
