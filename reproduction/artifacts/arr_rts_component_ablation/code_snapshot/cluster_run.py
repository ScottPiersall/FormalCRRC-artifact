"""Main GPU run for the ARR RTS component ablation. Refuses to run unless the freeze verifies.

Order of work (all prespecified in the frozen preregistration):
  1. score C0, C1, C2, C3, C4, C4N from the frozen scoring_inputs.parquet (common engine and scorer);
  2. D1 diagnostic: regenerate the historical trace with the ORIGINAL seed for the first 128 rows
     (frozen order) and record token identity and margin difference (engine reproducibility only);
  3. C5: two new sampled traces per row (frozen seed manifest; original sampling settings), each split at
     the first complete marker and scored exactly as C3. Every output, including truncated or marker-less
     ones, is preserved; rows without a marker carry no margin.
Checkpointed per unit so a resubmission resumes.

Usage (on Cluster): python cluster_run.py --work <dir> --src <dir> --snapshot <dir>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--snapshot", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    sys.path.insert(0, a.src)
    sys.path.insert(0, str(work / "code"))
    import arr_common as C
    from formalcrrc import rts_ablation as ra
    from formalcrrc import reasoning_anchor as rn

    # ---------------- freeze verification ----------------
    fz = work / "frozen"
    prj, prs = fz / "preregistration.json", fz / "preregistration.sha256"
    if not (prj.is_file() and prs.is_file()):
        raise SystemExit("REFUSING TO RUN: preregistration not frozen")
    if C.sha256_file(prj) != prs.read_text().split()[0]:
        raise SystemExit("REFUSING TO RUN: preregistration hash mismatch")
    prereg = json.loads(prj.read_text())
    for rel, h in prereg["frozen_files"].items():
        if C.sha256_file(work / rel) != h:
            raise SystemExit(f"REFUSING TO RUN: {rel} does not match the freeze")
    if prereg.get("amendments", 0) != 0:
        raise SystemExit("REFUSING TO RUN: unapproved amendments")
    print(f"freeze verified: {prereg['frozen_at_utc']} sha {C.sha256_file(prj)}", flush=True)

    out = work / "out"
    inputs = pd.read_parquet(out / "scoring_inputs.parquet")
    ds = pd.read_parquet(work / "inputs/test_dataset.parquet")
    pm = pd.read_parquet(work / "inputs/prompt_manifest.parquet")
    hr = pd.read_parquet(work / "inputs/hrts_raw_rows.parquet")
    seeds = pd.read_parquet(work / "inputs/c5_seed_manifest.parquet")

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    import importlib.metadata as md
    import torch

    tok = AutoTokenizer.from_pretrained(a.snapshot)
    assert C.sha256_text(tok.chat_template) == C.CHAT_TEMPLATE_SHA256
    t0 = time.time()
    llm = LLM(model=a.snapshot, tokenizer=a.snapshot, **C.ENGINE)
    timing = {"model_load_s": round(time.time() - t0, 1)}
    score_sp = SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=0)

    def enc(t):
        return list(tok.encode(t, add_special_tokens=False))

    def score_pairs(ctx_list, cand_a_list, cand_b_list):
        prompts, idx = [], []
        for i, (ctx, ca, cb) in enumerate(zip(ctx_list, cand_a_list, cand_b_list)):
            for lab, cand in (("a", ca), ("b", cb)):
                prompts.append(TokensPrompt(prompt_token_ids=list(ctx) + list(cand)))
                idx.append((i, lab, len(ctx), list(cand)))
        outs = llm.generate(prompts, score_sp)
        lp = {}
        for (i, lab, n, cand), o in zip(idx, outs):
            table = [None if e is None else {int(k): float(v.logprob) for k, v in e.items()} for e in o.prompt_logprobs]
            lp[(i, lab)] = rn.sequence_logprob(table, n, cand)
        return [lp[(i, "a")] for i in range(len(ctx_list))], [lp[(i, "b")] for i in range(len(ctx_list))]

    # ---------------- 1. matched-engine conditions ----------------
    for cond in ("C0", "C1", "C2", "C3", "C4", "C4N"):
        p = out / f"margins_{cond}.parquet"
        if p.exists():
            continue
        sub = inputs[inputs.condition == cond].sort_values("order_index").reset_index(drop=True)
        t = time.time()
        la, lb = score_pairs(sub.context_ids, sub.cand_a, sub.cand_b)
        res = sub[["condition", "prompt_id", "artifact_id", "family", "strictness_index", "order_index",
                   "n_context_tokens", "donor_prompt_id"]].copy()
        res["cand_a"], res["cand_b"] = sub.cand_a, sub.cand_b
        res["logprob_a"], res["logprob_b"] = la, lb
        res["margin"] = [x - y for x, y in zip(la, lb)]
        res.to_parquet(p, index=False)
        timing[f"score_{cond}_s"] = round(time.time() - t, 1)
        print(f"{cond}: scored {len(res)} rows in {timing[f'score_{cond}_s']}s", flush=True)

    # ---------------- shared generation helpers ----------------
    base = pm[["prompt_id", "order_index"]].merge(ds[["prompt_id", "artifact_id", "family", "strictness_index",
                                                       "rubric_text", "candidate_response"]], on="prompt_id")
    base = base.sort_values("order_index").reset_index(drop=True)
    rts_text = {r.prompt_id: tok.apply_chat_template(
        [{"role": "user", "content": ra.build_rts_message(r.rubric_text, r.candidate_response)}],
        tokenize=False, add_generation_prompt=True) for r in base.itertuples(index=False)}

    def generate_and_score(pids, seed_list, label, chunk=512):
        rows = []
        for st in range(0, len(pids), chunk):
            P, S = pids[st:st + chunk], seed_list[st:st + chunk]
            prompts = [TokensPrompt(prompt_token_ids=enc(rts_text[p])) for p in P]
            sps = [SamplingParams(temperature=C.TEMPERATURE, top_p=C.TOP_P, top_k=C.TOP_K, min_p=C.MIN_P,
                                  max_tokens=C.TOKEN_BUDGET, seed=int(s), stop=[C.MARKER],
                                  include_stop_str_in_output=True) for s in S]
            gens = llm.generate(prompts, sps)
            ctx_ids, ca, cb, keep = [], [], [], []
            for i, (p, s, g) in enumerate(zip(P, S, gens)):
                comp = g.outputs[0]
                split = ra.split_at_marker(comp.text, budget_exhausted=comp.finish_reason == "length")
                row = dict(label=label, prompt_id=p, seed=int(s), generated_token_ids=list(comp.token_ids),
                           generated_token_count=len(comp.token_ids), generated_text=comp.text,
                           text_through_marker=split.text_through_marker, reasoning_text=split.reasoning_text,
                           marker_reached=bool(split.marker_reached), stop_reason=split.stop_reason,
                           premature_label_observed=bool(split.premature_label), vllm_finish_reason=comp.finish_reason,
                           status="ok" if split.marker_reached else "no_marker",
                           logprob_a=None, logprob_b=None, margin=None, n_context_tokens=None)
                if split.marker_reached:
                    text = rts_text[p] + split.text_through_marker
                    ids = enc(text)
                    ctx_ids.append(ids)
                    ca.append(list(rn.continuation_ids(tok, text, C.SPACED[0])))
                    cb.append(list(rn.continuation_ids(tok, text, C.SPACED[1])))
                    keep.append(len(rows))
                    row["n_context_tokens"] = len(ids)
                rows.append(row)
            if ctx_ids:
                la, lb = score_pairs(ctx_ids, ca, cb)
                for k, x, y in zip(keep, la, lb):
                    rows[k].update(logprob_a=x, logprob_b=y, margin=x - y)
            print(f"{label}: {st + len(P)}/{len(pids)}", flush=True)
        return pd.DataFrame(rows)

    # ---------------- 2. D1: original-seed regeneration (first 128 rows, frozen order) ----------------
    p = out / "d1_original_seed_regeneration.parquet"
    if not p.exists():
        t = time.time()
        sub = hr.merge(base[["prompt_id", "order_index"]], on="prompt_id").sort_values("order_index").head(128)
        d1 = generate_and_score(list(sub.prompt_id), list(sub.generation_seed), "D1")
        hist = dict(zip(sub.prompt_id, sub.generated_token_ids))
        d1["token_ids_identical_to_historical"] = [list(map(int, hist[q])) == list(g)
                                                   for q, g in zip(d1.prompt_id, d1.generated_token_ids)]
        d1.to_parquet(p, index=False)
        timing["d1_s"] = round(time.time() - t, 1)

    # ---------------- 3. C5 replicates ----------------
    for rep in C.C5_REPLICATES:
        p = out / f"c5_rep{rep}.parquet"
        if p.exists():
            continue
        t = time.time()
        sm = seeds[seeds.replicate == rep].merge(base[["prompt_id", "order_index"]], on="prompt_id").sort_values("order_index")
        res = generate_and_score(list(sm.prompt_id), list(sm.seed), f"C5_rep{rep}")
        res["replicate"] = rep
        res.to_parquet(p, index=False)
        timing[f"c5_rep{rep}_s"] = round(time.time() - t, 1)

    run = dict(study=C.STUDY, finished_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               preregistration_sha256=C.sha256_file(prj), timing=timing,
               versions={q: md.version(q) for q in ("vllm", "torch", "transformers", "tokenizers")},
               gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
               slurm=dict(job_id=os.environ.get("SLURM_JOB_ID"), node=os.environ.get("SLURMD_NODENAME")),
               engine=C.ENGINE, outputs={q.name: C.sha256_file(q) for q in sorted(out.glob("*.parquet"))})
    (out / "run.json").write_text(json.dumps(run, indent=1))
    print(json.dumps(timing), flush=True)


if __name__ == "__main__":
    main()
