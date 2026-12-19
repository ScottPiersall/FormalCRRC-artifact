"""2C-1 preflight (Cluster GPU). Compatibility, coverage, repeatability and infrastructure ONLY.

No accuracy, TRR or other comparative quantity is computed or written. Steps:
  1. identity: snapshot revision, config dtype, chat template hash, compliance transform vs formal_truth;
  2. rendering for all 2,916 rows with the native template in non-thinking mode: user-message bytes equal the
     frozen manifest (sha256), the user message appears verbatim in the rendered prompt, the prompt ends with
     the non-thinking generation prefix; rendered-prompt hashes and token counts are written for the freeze;
  3. labels: bare 'A' and 'B' continuation ids at the actual scoring position, for EVERY row: single, distinct,
     identical across rows; naive encodings recorded;
  4. GPU: load bf16 on one H100 (no quantization), check dtypes and memory; score the first 128 rows (frozen
     order) twice, forward then reversed order; record max |dM|, verdict flips, finiteness, the
     logit-difference vs log-prob-difference identity, and the share of rows whose top token is A or B
     (readout-position sanity). Margins of this subset are NOT written.

Usage (Cluster): python -I c1_preflight.py --work <dir> --snapshot <dir>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--no-gpu", action="store_true")
    a = ap.parse_args()
    work = Path(a.work)
    sys.path.insert(0, str(work / "code"))
    import c1_common as C
    import pandas as pd
    from transformers import AutoTokenizer

    out = work / "out"
    out.mkdir(exist_ok=True)
    checks, problems, info = {}, [], {}
    snap = Path(a.snapshot)
    checks["snapshot_is_pinned_revision"] = snap.name == C.REVISION
    cfg = json.loads((snap / "config.json").read_text())
    info["config"] = {k: cfg.get(k) for k in ("model_type", "architectures", "dtype", "torch_dtype", "num_hidden_layers",
                                               "hidden_size", "vocab_size", "max_position_embeddings")}
    checks["config_bf16"] = (cfg.get("dtype") or cfg.get("torch_dtype")) == "bfloat16"
    tmpl_path = snap / "chat_template.jinja"
    info["chat_template_sha256"] = C.sha256_file(tmpl_path)

    ds = pd.read_parquet(work / "inputs/test_dataset.parquet")
    pm = pd.read_parquet(work / "inputs/prompt_manifest.parquet")
    base = pm.merge(ds[["prompt_id", "formal_truth", "true_first_fail_index"]], on="prompt_id", validate="one_to_one")
    base = base.sort_values("order_index").reset_index(drop=True)
    checks["n_rows"] = len(base) == C.N_ROWS
    checks["n_artifacts"] = base.artifact_id.nunique() == C.N_ARTIFACTS
    per = base.drop_duplicates("artifact_id")
    nt = per[per.true_first_fail_index.astype(int) <= 8]
    checks["n_nontrivial_288_96_per_family"] = (len(nt) == C.N_NONTRIVIAL and
                                                set(nt.groupby("family").size()) == {C.N_PER_FAMILY})
    checks["compliance_transform_verified"] = bool(all(
        int(t) == int(C.compliance_z(f, l) >= s) for t, f, l, s in
        zip(base.formal_truth, base.family, base.latent_level, base.strictness_index)))
    checks["true_boundary_matches_z"] = bool(all(
        int(j) == (C.compliance_z(f, l) + 1 if C.compliance_z(f, l) < 8 else 9)
        for j, f, l in zip(base.true_first_fail_index, base.family, base.latent_level)))

    tok = AutoTokenizer.from_pretrained(snap)
    info["tokenizer_class"] = type(tok).__name__
    info["bos_token"], info["eos_token"] = tok.bos_token, tok.eos_token
    msg_ok = verb_ok = end_ok = 0
    ida_set, idb_set, rows = set(), set(), []
    for r in base.itertuples(index=False):
        msg_ok += C.sha256_text(r.user_message) == r.user_message_sha256
        rendered = C.render(tok, r.user_message)
        verb_ok += r.user_message in rendered
        end_ok += rendered.endswith("<|im_start|>assistant\n<think></think>")
        ca = C.continuation_ids(tok, rendered, C.LABEL_MET)
        cb = C.continuation_ids(tok, rendered, C.LABEL_NOT_MET)
        ida_set.add(tuple(ca)), idb_set.add(tuple(cb))
        n_tok = len(tok.encode(rendered, add_special_tokens=False))
        rows.append(dict(prompt_id=r.prompt_id, order_index=int(r.order_index), artifact_id=r.artifact_id,
                         family=r.family, strictness_index=int(r.strictness_index),
                         rendered_prompt_sha256=C.sha256_text(rendered), n_prompt_tokens=int(n_tok),
                         cand_a=[int(x) for x in ca], cand_b=[int(x) for x in cb]))
    checks["user_message_bytes_match_manifest"] = msg_ok == C.N_ROWS
    checks["user_message_verbatim_in_render"] = verb_ok == C.N_ROWS
    checks["non_thinking_generation_prefix"] = end_ok == C.N_ROWS
    single = len(ida_set) == 1 and len(idb_set) == 1 and all(len(x) == 1 for x in ida_set | idb_set)
    checks["labels_single_token_identical_all_rows"] = single
    if single:
        id_a, id_b = next(iter(ida_set))[0], next(iter(idb_set))[0]
        checks["labels_distinct"] = id_a != id_b
        info["label_ids"] = dict(A=id_a, B=id_b, A_decoded=tok.decode([id_a]), B_decoded=tok.decode([id_b]),
                                 naive_A=[int(x) for x in tok.encode("A", add_special_tokens=False)],
                                 naive_B=[int(x) for x in tok.encode("B", add_special_tokens=False)])
    else:
        problems.append(f"label continuation sets A={sorted(ida_set)[:3]} B={sorted(idb_set)[:3]}")
    ex = C.render(tok, "<USER MESSAGE>")
    info["rendered_wrapper_example"] = ex
    inp = pd.DataFrame(rows)
    inp_path = out / "c1_render_manifest.parquet"
    inp.to_parquet(inp_path, index=False)
    # Phase 2B lesson: persisted token ids come back as numpy ints; prove the int cast works on the reloaded file.
    back = pd.read_parquet(inp_path)
    checks["persisted_ids_cast_to_python_int"] = all(type(int(x)) is int for x in back.cand_a.iloc[0])
    info["render_manifest_sha256"] = C.sha256_file(inp_path)
    info["n_prompt_tokens"] = dict(min=int(inp.n_prompt_tokens.min()), median=float(inp.n_prompt_tokens.median()),
                                   max=int(inp.n_prompt_tokens.max()))

    pre = dict(study=C.STUDY, started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), model_id=C.MODEL_ID,
               revision=C.REVISION, template_kwargs=C.TEMPLATE_KWARGS, checks=checks, info=info, problems=problems)

    if not a.no_gpu and single:
        import torch
        import importlib.metadata as md
        checks["cuda_available"] = torch.cuda.is_available()
        info["gpu"] = torch.cuda.get_device_name(0)
        free, total = torch.cuda.mem_get_info(0)
        info["gpu_mem_free_before_load_gib"] = round(free / 2**30, 2)
        t0 = time.time()
        model = C.load_model(snap)
        info["model_load_seconds"] = round(time.time() - t0, 1)
        dts = sorted({str(p.dtype) for p in model.parameters()})
        info["param_dtypes"] = dts
        checks["weights_bf16"] = dts == ["torch.bfloat16"]
        info["attn_implementation"] = getattr(model.config, "_attn_implementation", None)
        info["n_params"] = int(sum(p.numel() for p in model.parameters()))
        info["gpu_mem_allocated_gib"] = round(torch.cuda.memory_allocated(0) / 2**30, 2)
        sub = base.head(C.PREFLIGHT_SUBSET)
        r1, r2 = {}, {}
        t1 = time.time()
        for r in sub.itertuples(index=False):
            r1[r.prompt_id] = C.score_one(model, tok, C.render(tok, r.user_message), id_a, id_b)
        info["seconds_per_row"] = round((time.time() - t1) / len(sub), 4)
        for r in sub.iloc[::-1].itertuples(index=False):
            r2[r.prompt_id] = C.score_one(model, tok, C.render(tok, r.user_message), id_a, id_b)
        d = [abs(r1[p]["margin"] - r2[p]["margin"]) for p in r1]
        flips = sum((r1[p]["margin"] >= 0) != (r2[p]["margin"] >= 0) for p in r1)
        ident = [abs((r1[p]["margin"]) - (r1[p]["logprob_a"] - r1[p]["logprob_b"])) for p in r1]
        import math
        finite = all(math.isfinite(v[k]) for v in list(r1.values()) + list(r2.values())
                     for k in ("raw_score_met", "raw_score_not_met", "margin"))
        top_ab = sum(v["argmax_token_id"] in (id_a, id_b) for v in r1.values())
        pre["repeat_scoring"] = dict(n=len(d), max_abs_diff=max(d), mean_abs_diff=sum(d) / len(d), verdict_flips=int(flips),
                                     order="forward then reversed, one prompt per forward pass")
        pre["logit_logprob_identity"] = dict(max_abs_diff=max(ident), note="margin (logit diff) vs log-softmax diff, same logits")
        pre["readout_position"] = dict(rows_top_token_is_A_or_B=int(top_ab), n=len(r1))
        checks["finite_margins_subset"] = finite
        checks["identity_within_1e-3"] = max(ident) < 1e-3
        info["gpu_mem_peak_gib"] = round(torch.cuda.max_memory_allocated(0) / 2**30, 2)
        def _v(q):
            try:
                return md.version(q)
            except md.PackageNotFoundError:
                return None
        info["versions"] = {q: _v(q) for q in ("torch", "transformers", "tokenizers", "accelerate", "safetensors")}
    pre["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    pre["status"] = "PASS" if (all(checks.values()) and not problems) else "FAIL"
    (out / "c1_preflight.json").write_text(json.dumps(pre, indent=1, default=str))
    print(json.dumps({k: pre.get(k) for k in ("status", "checks", "repeat_scoring", "logit_logprob_identity",
                                                "readout_position")}, indent=1, default=str), flush=True)
    return 0 if pre["status"] == "PASS" else 2


if __name__ == "__main__":
    try:
        rc = main()
    except BaseException:
        traceback.print_exc()
        rc = 1
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(rc)
