"""2C-2 analysis (frozen before the main run). Verdict-level FormalCRRC diagnostics, P1 (RTS) vs P0 (direct).

Definitions (original FormalCRRC verdict-level definitions where they exist):
  truth Y(s)=1[z>=s]; true boundary j=z+1 (9 if z=8); verdict yhat=1 for 'A' (met), 0 for 'B'.
  A request is VALID if the frozen strict parser extracts a label; otherwise (HTTP failure after bounded retries,
  refusal, truncation, no marker, unparseable) it is INVALID and kept in the record.
  complete curve = 9 valid verdicts. jhat = first s with yhat=0, else 9. TCE = |jhat - j|.
PRIMARY: paired mean dTCE = TCE(P1) - TCE(P0) over artifacts with complete curves in BOTH arms (expected 324);
  95% paired artifact-clustered family-stratified percentile bootstrap (5,000, seed 20261128); exact two-sided
  sign test on nonzero artifact differences. One primary endpoint: no multiplicity correction.
SECONDARY (descriptive, unadjusted 95% bootstrap CIs; exact McNemar for paired binary artifact outcomes):
  pointwise accuracy over all 2,916 conditions (invalid = incorrect); all-nine correctness (incomplete = not
  correct); exact-boundary rate (TCE = 0, complete curves); verdict reversals = adjacent pairs with yhat[s-1]=0 and
  yhat[s]=1 (pass after fail as strictness increases), rate per 8 adjacent pairs of complete curves, and share of
  complete curves with >= 1 reversal; level-0 rejection rate = share of valid level-0 verdicts that are 'B'
  (every artifact truly passes s=0); family results; extraction success, refusal, invalid and truncation rates.
SENSITIVITY: TCE and reversal endpoints are complete-case; the number of artifacts excluded per arm is reported; all-
  nine correctness already counts incomplete curves as failing.
MARGINS (conditional): computed only if BOTH labels' logprobs are available at the same verdict position for all
  2,916 rows of an arm; otherwise reported as unavailable with an availability audit. Never imputed.

Usage: python -I c2_analyze.py <repo_root> [raw_jsonl_override]
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts/arr_contemporary_judges"))
sys.path.insert(0, str(root / "src"))
import c2_common as C  # noqa: E402

T = root / C.OUT_REL
RAW = Path(sys.argv[2]) if len(sys.argv) > 2 else T / "raw/responses.jsonl"
RES = (T / "results") if len(sys.argv) <= 2 else (Path(sys.argv[2]).parent / "results")
RES.mkdir(parents=True, exist_ok=True)
L = 9
FAMS = ("coverage", "max_violation", "numeric_tolerance")

ds = pd.read_parquet(root / C.DATASET_PATH)[["prompt_id", "artifact_id", "family", "latent_level", "strictness_index",
                                             "formal_truth", "true_first_fail_index"]]
ds["z"] = [C.compliance_z(f, l) for f, l in zip(ds.family, ds.latent_level)]
assert (ds.formal_truth == (ds.z >= ds.strictness_index).astype(int)).all()

recs = {}
for line in RAW.read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        recs[r["request_id"]] = r        # last record per request_id is the final one
man = pd.read_parquet(T / "manifests/request_manifest.parquet")
missing_records = sorted(set(man.request_id) - set(recs))


def row_of(rid, arm):
    r = recs.get(rid)
    d = dict(request_id=rid, arm=arm, http_ok=False, label=None, status="no_record", finish_reason=None,
             refusal=False, returned_model=None, margin_status=None, margin=None, margin_verdict=None,
             prompt_tokens=0, completion_tokens=0, reasoning_tokens=0, cost=0.0, n_attempts=0)
    if r is None:
        return d
    d["n_attempts"] = len(r.get("attempts", []))
    if not r.get("ok"):
        d["status"] = f"http_failure:{r.get('final_status')}"
        return d
    resp = r["response"]
    ch = resp["choices"][0]
    txt = ch["message"].get("content")
    u = resp.get("usage") or {}
    d.update(http_ok=True, finish_reason=ch.get("finish_reason"), refusal=bool(ch["message"].get("refusal")),
             returned_model=resp.get("model"), prompt_tokens=u.get("prompt_tokens", 0),
             completion_tokens=u.get("completion_tokens", 0),
             reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0),
             cost=C.cost_usd(u))
    if arm == "P0":
        lab = C.parse_p0(txt)
        d["status"] = "ok" if lab else ("refusal" if d["refusal"] else ("truncated" if d["finish_reason"] == "length"
                                                                         else "unparseable"))
    else:
        p = C.parse_p1(txt)
        lab = p["label"]
        d["status"] = "ok" if lab else ("refusal" if d["refusal"] else ("truncated" if d["finish_reason"] == "length"
                                                                         else p["reason"]))
    d["label"] = lab
    m = C.margin_at_verdict((ch.get("logprobs") or {}).get("content"), arm, txt)
    d["margin_status"] = m["status"]
    if m["status"] == "ok":
        d.update(margin=m["margin"], margin_verdict=m["margin_verdict"])
    return d


rows = []
for x in man.itertuples(index=False):
    d = row_of(x.request_id, x.arm)
    d.update(prompt_id=x.prompt_id)
    rows.append(d)
R = pd.DataFrame(rows).merge(ds, on="prompt_id", how="left")
R["valid"] = R.label.notna()
R["yhat"] = np.where(R.label == "A", 1, np.where(R.label == "B", 0, -1))
R["correct"] = (R.valid & (R.yhat == R.formal_truth)).astype(int)
R.drop(columns=[]).to_csv(RES / "row_level_verdicts.csv", index=False)


def artifact_table(arm):
    out = []
    for aid, g in R[R.arm == arm].groupby("artifact_id", sort=True):
        g = g.sort_values("strictness_index")
        assert list(g.strictness_index) == list(range(L))
        y, v, yh = g.formal_truth.to_numpy(), g.valid.to_numpy(), g.yhat.to_numpy()
        z = int(g.z.iloc[0])
        j = z + 1 if z < L - 1 else L
        rec = dict(artifact_id=aid, family=g.family.iloc[0], z=z, j=j, nontrivial=1 <= j <= L - 1,
                   complete=bool(v.all()), n_valid=int(v.sum()), n_correct=int(g.correct.sum()),
                   all_nine=int(g.correct.sum() == L),
                   level0_valid=bool(v[0]), level0_reject=int(v[0] and yh[0] == 0))
        if rec["complete"]:
            fails = np.where(yh == 0)[0]
            jhat = int(fails[0]) if len(fails) else L
            rev = int(sum(1 for s in range(1, L) if yh[s - 1] == 0 and yh[s] == 1))
            rec.update(jhat=jhat, tce=abs(jhat - j), exact_boundary=int(jhat == j), reversals=rev,
                       any_reversal=int(rev > 0))
        out.append(rec)
    return pd.DataFrame(out).set_index("artifact_id")


A = {a: artifact_table(a) for a in C.ARMS}
for a in C.ARMS:
    A[a].to_csv(RES / f"artifact_metrics_{a}.csv")
assert (A["P0"].index == A["P1"].index).all() and len(A["P0"]) == C.N_ARTIFACTS

# ---------------- bootstrap plan: family-stratified artifact resampling, shared by both arms ----------------
rng = np.random.default_rng(C.BOOT_SEED)
fam = A["P0"].family.to_numpy()
cols = []
for f in FAMS:
    pos = np.flatnonzero(fam == f)
    cols.append(pos[rng.integers(0, len(pos), size=(C.NBOOT, len(pos)))])
PLAN = np.concatenate(cols, axis=1)


def boot_mean(values, mask):
    v = np.asarray(values, float)
    m = np.asarray(mask, bool)
    drawn, elig = v[PLAN], m[PLAN]
    cnt = elig.sum(1)
    tot = np.where(elig, np.nan_to_num(drawn), 0).sum(1)
    est = np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan)
    est = est[np.isfinite(est)]
    point = float(v[m].mean()) if m.any() else float("nan")
    lo, hi = (np.percentile(est, [2.5, 97.5]) if len(est) else (np.nan, np.nan))
    return dict(point=point, ci_low=float(lo), ci_high=float(hi), n=int(m.sum()))


def sign_test(d):
    d = np.asarray(d, float)
    pos, neg = int((d > 0).sum()), int((d < 0).sum())
    n = pos + neg
    if n == 0:
        return dict(n_nonzero=0, positive=0, negative=0, p=1.0)
    k = min(pos, neg)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return dict(n_nonzero=n, positive=pos, negative=neg, p=p)


def mcnemar(b0, b1):
    gain, loss = int(((b0 == 0) & (b1 == 1)).sum()), int(((b0 == 1) & (b1 == 0)).sum())
    n = gain + loss
    p = 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(gain, loss) + 1)) / 2 ** n)
    return dict(gains_P1=gain, losses_P1=loss, p=p)


P0, P1 = A["P0"], A["P1"]
both = (P0.complete & P1.complete).to_numpy()
tce0, tce1 = P0.tce.to_numpy(float), P1.tce.to_numpy(float)
dtce = tce1 - tce0


def arm_endpoints(t, arm, extra=None):
    m_all = np.ones(len(t), bool) if extra is None else extra
    comp = t.complete.to_numpy() & m_all
    rows_arm = R[R.arm == arm]
    if extra is not None:
        rows_arm = rows_arm[rows_arm.artifact_id.isin(t.index[extra])]
    acc_art = t.n_correct.to_numpy(float) / L
    return dict(
        accuracy=boot_mean(acc_art, m_all), accuracy_count=[int(rows_arm.correct.sum()), int(len(rows_arm))],
        all_nine=boot_mean(t.all_nine.to_numpy(float), m_all), all_nine_count=int(t.all_nine[m_all].sum()),
        tce=boot_mean(t.tce.to_numpy(float), comp), tce_total=float(np.nansum(t.tce.to_numpy(float)[comp])),
        exact_boundary=boot_mean(t.exact_boundary.to_numpy(float), comp),
        reversal_rate_per_pair=boot_mean(t.reversals.to_numpy(float) / (L - 1), comp),
        reversals_total=int(np.nansum(t.reversals.to_numpy(float)[comp])), reversal_pairs=int(comp.sum() * (L - 1)),
        any_reversal=boot_mean(t.any_reversal.to_numpy(float), comp),
        level0_reject=boot_mean(t.level0_reject.to_numpy(float), t.level0_valid.to_numpy() & m_all),
        level0_reject_count=[int(t.level0_reject[m_all].sum()), int(t.level0_valid[m_all].sum())],
        complete_curves=int(comp.sum()), n_artifacts=int(m_all.sum()))


ends = {a: arm_endpoints(A[a], a) for a in C.ARMS}
primary = dict(endpoint="paired mean dTCE (P1 - P0), complete curves in both arms",
               **boot_mean(dtce, both), sign_test=sign_test(dtce[both]),
               excluded_artifacts=int((~both).sum()))
paired = {
    "accuracy": boot_mean(P1.n_correct.to_numpy(float) / L - P0.n_correct.to_numpy(float) / L, np.ones(len(P0), bool)),
    "all_nine": {**boot_mean(P1.all_nine.to_numpy(float) - P0.all_nine.to_numpy(float), np.ones(len(P0), bool)),
                 "mcnemar": mcnemar(P0.all_nine.to_numpy(), P1.all_nine.to_numpy())},
    "exact_boundary": {**boot_mean(P1.exact_boundary.to_numpy(float) - P0.exact_boundary.to_numpy(float), both),
                       "mcnemar": mcnemar(P0.exact_boundary.to_numpy()[both], P1.exact_boundary.to_numpy()[both])},
    "reversal_rate_per_pair": boot_mean(P1.reversals.to_numpy(float) / 8 - P0.reversals.to_numpy(float) / 8, both),
    "level0_reject": boot_mean(P1.level0_reject.to_numpy(float) - P0.level0_reject.to_numpy(float),
                               (P0.level0_valid & P1.level0_valid).to_numpy()),
}
family = {}
for f in FAMS:
    fm = (P0.family == f).to_numpy()
    family[f] = dict(P0=arm_endpoints(P0, "P0", fm), P1=arm_endpoints(P1, "P1", fm),
                     dTCE=boot_mean(dtce, both & fm))


def audit(arm):
    g = R[R.arm == arm]
    return dict(requests=int(len(g)), records=int(g.status.ne("no_record").sum()), http_ok=int(g.http_ok.sum()),
                valid=int(g.valid.sum()), extraction_success=float(g.valid.mean()),
                status=dict(Counter(g.status)), finish_reasons=dict(Counter(g.finish_reason.dropna())),
                refusals=int(g.refusal.sum()), truncated=int((g.finish_reason == "length").sum()),
                returned_models=dict(Counter(g.returned_model.dropna())),
                retried_requests=int((g.n_attempts > 1).sum()),
                prompt_tokens=int(g.prompt_tokens.sum()), completion_tokens=int(g.completion_tokens.sum()),
                reasoning_tokens=int(g.reasoning_tokens.sum()), cost_usd=round(float(g.cost.sum()), 4))


aud = {a: audit(a) for a in C.ARMS}
marg = {}
for a in C.ARMS:
    g = R[R.arm == a]
    ok = g[g.margin_status == "ok"]
    marg[a] = dict(status=dict(Counter(g.margin_status.fillna("no_response"))), available=int(len(ok)),
                   complete_for_arm=bool(len(ok) == C.N_ROWS),
                   text_vs_margin_verdict_disagreements=int((ok.margin_verdict != ok.label).sum()))
score_based = {a: ("computed" if marg[a]["complete_for_arm"] else "UNAVAILABLE: alternative-label log-probability "
                   "not returned at the verdict position for every row; not imputed") for a in C.ARMS}
if all(marg[a]["complete_for_arm"] for a in C.ARMS):
    from formalcrrc import qwen72_extension as qx
    from formalcrrc import qwen_scale as qs
    sb = {}
    for a in C.ARMS:
        g = R[R.arm == a][["prompt_id", "margin"]].copy()
        g["p_met"] = 1 / (1 + np.exp(-g.margin))
        sc = ds.merge(g, on="prompt_id")
        sb[a] = qs.summarise_model(qx.artifact_table(sc, a, model_id=C.MODEL))
    score_based["metrics"] = sb

out = dict(study=C.STUDY, label=C.LABEL, model=C.MODEL, missing_records=missing_records, primary=primary,
           arms=ends, paired_secondary=paired, family=family, extraction_audit=aud, margin_audit=marg,
           score_based=score_based,
           bootstrap=dict(replicates=C.NBOOT, seed=C.BOOT_SEED, unit="artifact", stratified_by="family",
                          ci="percentile 95%"),
           total_cost_usd=round(float(R.cost.sum()), 4))
(RES / "results.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print(json.dumps(dict(primary=primary, audit={a: {k: aud[a][k] for k in ("valid", "status", "cost_usd")} for a in C.ARMS},
                      margins={a: marg[a]["status"] for a in C.ARMS}), indent=1, default=str))
