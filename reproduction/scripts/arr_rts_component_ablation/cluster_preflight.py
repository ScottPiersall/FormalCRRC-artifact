"""GPU preflight for the ARR RTS component ablation. Runs BEFORE the freeze.

Does three things and nothing else:
  1. Identity checks: model/tokenizer revision, chat template, rendered prompts vs the historical hashes,
     label token ids in context, historical Stage-D context lengths, trace-token identity.
  2. Builds every condition's scoring inputs (C0-C4N) as token ids and hashes them, so the freeze can pin them.
  3. Numerical tolerance from REPEATED IDENTICAL scoring (no treatment comparison): the first 128 rows of
     C0 and of C3 are each scored twice in different batch orders; only within-condition repeat differences
     are written. No margin is compared with any historical value or with another condition.

Usage (on Cluster): python preflight.py --work <dir> --src <dir with formalcrrc> --snapshot <hf snapshot dir>
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--no-gpu", action="store_true")
    a = ap.parse_args()
    work = Path(a.work)
    sys.path.insert(0, a.src)
    sys.path.insert(0, str(work / "code"))
    import arr_common as C
    from formalcrrc import rts_ablation as ra
    from formalcrrc import reasoning_anchor as rn

    inp = work / "inputs"
    ds = pd.read_parquet(inp / "test_dataset.parquet")
    pm = pd.read_parquet(inp / "prompt_manifest.parquet")
    h0 = pd.read_parquet(inp / "h0_qwen2_5_14b_instruct.parquet")
    hr = pd.read_parquet(inp / "hrts_raw_rows.parquet")
    donors = pd.read_parquet(inp / "c4_donor_assignment.parquet")

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.snapshot)
    checks, problems = {}, []
    tmpl_sha = C.sha256_text(tok.chat_template)
    checks["chat_template_matches"] = tmpl_sha == C.CHAT_TEMPLATE_SHA256
    checks["snapshot_is_pinned_revision"] = Path(a.snapshot).name == C.REVISION

    base = pm[["prompt_id", "user_message", "user_message_sha256", "order_index"]].merge(
        ds[["prompt_id", "artifact_id", "family", "latent_level", "strictness_index", "formal_truth",
            "true_first_fail_index", "rubric_text", "candidate_response"]], on="prompt_id", validate="one_to_one")
    base = base.merge(h0[["prompt_id", "rendered_prompt_sha256", "n_prompt_tokens"]], on="prompt_id", validate="one_to_one")
    base = base.merge(hr[["prompt_id", "rts_message_sha256", "formatted_prompt_sha256", "n_prompt_tokens", "n_context_tokens",
                          "text_through_marker", "reasoning_text", "generated_token_ids", "candidate_a_token_ids",
                          "candidate_b_token_ids"]].rename(columns={"n_prompt_tokens": "rts_n_prompt_tokens"}),
                      on="prompt_id", validate="one_to_one")
    assert len(base) == C.N_ROWS
    base = base.sort_values("order_index").reset_index(drop=True)
    checks["compliance_transform_verified"] = bool(all(
        int(t) == int(C.compliance_z(f, l) >= s) for t, f, l, s in
        zip(base.formal_truth, base.family, base.latent_level, base.strictness_index)))

    def enc(t):
        return list(tok.encode(t, add_special_tokens=False))

    def render(msg):
        return tok.apply_chat_template([{"role": "user", "content": msg}], tokenize=False, add_generation_prompt=True)

    rows, counts = [], dict(imm_sha=0, imm_len=0, rts_msg_sha=0, rts_sha=0, rts_len=0, c3_ctx_len=0, c3_cands=0,
                            trace_ids_equal_retok=0, trace_ids_overshoot_marker=0, trace_ids_other=0)
    trace_examples = []
    text_by_pid = dict(zip(base.prompt_id, base.text_through_marker))
    neutral_ids_all = enc(C.NEUTRAL_PASSAGE * 40)
    for r in base.itertuples(index=False):
        imm = render(r.user_message)
        counts["imm_sha"] += C.sha256_text(imm) == r.rendered_prompt_sha256
        imm_ids = enc(imm)
        counts["imm_len"] += len(imm_ids) == int(r.n_prompt_tokens)
        msg = ra.build_rts_message(r.rubric_text, r.candidate_response)
        counts["rts_msg_sha"] += C.sha256_text(msg) == r.rts_message_sha256
        rts = render(msg)
        counts["rts_sha"] += C.sha256_text(rts) == r.formatted_prompt_sha256
        rts_ids = enc(rts)
        counts["rts_len"] += len(rts_ids) == int(r.rts_n_prompt_tokens)

        # trace-token identity: saved generated ids vs re-tokenised text through the marker
        gen = [int(x) for x in r.generated_token_ids]
        retok = enc(rts + r.text_through_marker)[len(rts_ids):]
        if gen == retok:
            counts["trace_ids_equal_retok"] += 1
        elif tok.decode(gen).startswith(r.text_through_marker) and len(tok.decode(gen)) > len(r.text_through_marker):
            counts["trace_ids_overshoot_marker"] += 1
            if len(trace_examples) < 5:
                trace_examples.append(dict(prompt_id=r.prompt_id, tail_gen=gen[-3:], tail_retok=retok[-3:],
                                           decoded_tail=tok.decode(gen[-3:])))
        else:
            counts["trace_ids_other"] += 1

        don = donors.loc[donors.recipient_prompt_id == r.prompt_id].iloc[0]
        n_reason = len(enc(r.reasoning_text))
        neutral = tok.decode(neutral_ids_all[:n_reason]).rstrip()
        ctx = {
            "C0": (imm, C.BARE), "C1": (imm, C.SPACED),
            "C2": (rts + C.MARKER, C.SPACED),
            "C3": (rts + r.text_through_marker, C.SPACED),
            "C4": (rts + text_by_pid[don.donor_prompt_id], C.SPACED),
            "C4N": (rts + neutral + "\n\n" + C.MARKER, C.SPACED),
        }
        for cond, (text, labels) in ctx.items():
            cids = enc(text)
            ca = list(rn.continuation_ids(tok, text, labels[0]))
            cb = list(rn.continuation_ids(tok, text, labels[1]))
            exp = C.EXPECTED_IDS["bare" if labels == C.BARE else "spaced"]
            if (ca, cb) != exp:
                problems.append(f"{cond} {r.prompt_id}: label ids {ca},{cb} != {exp}")
            if cond == "C3":
                counts["c3_ctx_len"] += len(cids) == int(r.n_context_tokens)
                counts["c3_cands"] += (ca == [int(x) for x in r.candidate_a_token_ids]
                                       and cb == [int(x) for x in r.candidate_b_token_ids])
            rows.append(dict(condition=cond, prompt_id=r.prompt_id, artifact_id=r.artifact_id, family=r.family,
                             strictness_index=int(r.strictness_index), order_index=int(r.order_index),
                             context_ids=cids, cand_a=ca, cand_b=cb, n_context_tokens=len(cids),
                             context_text_sha256=C.sha256_text(text),
                             donor_prompt_id=don.donor_prompt_id if cond == "C4" else None,
                             neutral_tokens=n_reason if cond == "C4N" else None))
    checks.update({k: v == C.N_ROWS for k, v in counts.items() if not k.startswith("trace_ids")})
    inputs = pd.DataFrame(rows)
    inputs_path = work / "out" / "scoring_inputs.parquet"
    inputs_path.parent.mkdir(parents=True, exist_ok=True)
    inputs.to_parquet(inputs_path, index=False)

    pre = dict(study=C.STUDY, started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), chat_template_sha256=tmpl_sha,
               snapshot=a.snapshot, checks=checks, counts=counts, problems=problems[:50], n_problems=len(problems),
               trace_identity_examples=trace_examples,
               scoring_inputs=dict(path="out/scoring_inputs.parquet", sha256=C.sha256_file(inputs_path),
                                   rows=len(inputs), per_condition=inputs.condition.value_counts().to_dict(),
                                   context_tokens=inputs.groupby("condition").n_context_tokens.describe()
                                   [["min", "50%", "max"]].to_dict("index")))

    if not a.no_gpu:
        from vllm import LLM, SamplingParams
        from vllm.inputs import TokensPrompt
        import importlib.metadata as md
        t0 = time.time()
        llm = LLM(model=a.snapshot, tokenizer=a.snapshot, **C.ENGINE)
        pre["model_load_seconds"] = round(time.time() - t0, 1)
        sp = SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=0)

        def score(sub):
            prompts, idx = [], []
            for i, r in enumerate(sub.itertuples(index=False)):
                for lab, cand in (("a", r.cand_a), ("b", r.cand_b)):
                    prompts.append(TokensPrompt(prompt_token_ids=list(r.context_ids) + list(cand)))
                    idx.append((i, lab, len(r.context_ids), list(cand)))
            outs = llm.generate(prompts, sp)
            lp = {}
            for (i, lab, n, cand), o in zip(idx, outs):
                table = [None if e is None else {int(k): float(v.logprob) for k, v in e.items()} for e in o.prompt_logprobs]
                lp[(i, lab)] = rn.sequence_logprob(table, n, cand)
            return [lp[(i, "a")] - lp[(i, "b")] for i in range(len(sub))]

        tol = {}
        for cond in ("C0", "C3"):
            sub = inputs[inputs.condition == cond].sort_values("order_index").head(128).reset_index(drop=True)
            m1 = score(sub)
            rev = sub.iloc[::-1].reset_index(drop=True)
            m2 = score(rev)[::-1]
            d = [abs(x - y) for x, y in zip(m1, m2)]
            flips = sum((x >= 0) != (y >= 0) for x, y in zip(m1, m2))
            tol[cond] = dict(n=len(d), max_abs_diff=max(d), mean_abs_diff=sum(d) / len(d), verdict_flips=int(flips))
        pre["repeat_scoring_tolerance"] = tol
        pre["versions"] = {p: md.version(p) for p in ("vllm", "torch", "transformers", "tokenizers")}
    pre["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    pre["status"] = "PASS" if (all(checks.values()) and not problems) else "FAIL"
    (work / "out" / "preflight.json").write_text(json.dumps(pre, indent=1, default=str))
    print(json.dumps({k: pre[k] for k in ("status", "checks", "counts", "n_problems")}, indent=1, default=str))
    print(json.dumps(pre.get("repeat_scoring_tolerance"), indent=1))


if __name__ == "__main__":
    main()
