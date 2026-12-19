"""2C-1 main run (Cluster GPU): score all 2,916 S3 conditions with ibm-granite/granite-4.2-30b immediate readout.

Refuses to run unless the freeze verifies (protocol hash, every frozen file hash, amendments == 0). One deterministic
forward pass per prompt, native template in non-thinking mode, bare A/B continuation ids from the frozen render
manifest, bf16, no generation, no batching. Rows are keyed by immutable prompt_id; checkpointed every 100 rows;
a resubmission resumes and never re-scores a completed row. A watchdog thread aborts the process if no row
completes for 15 minutes. Exits non-zero on any failure, including an incomplete or non-finite output.

Usage (Cluster): python -I c1_run.py --work <dir> --snapshot <dir>
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import threading
import time
import traceback
from pathlib import Path

COLUMNS = ["prompt_id", "artifact_id", "family", "latent_level", "strictness_index", "order_index", "partition",
           "model_id", "revision", "raw_score_met", "raw_score_not_met", "margin", "p_met", "scoring_method",
           "n_prompt_tokens", "rendered_prompt_sha256", "logprob_a", "logprob_b", "argmax_token_id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--snapshot", required=True)
    a = ap.parse_args()
    work = Path(a.work)
    sys.path.insert(0, str(work / "code"))
    import c1_common as C
    import pandas as pd

    fz = work / "frozen"
    pj, ps = fz / "c1_protocol.json", fz / "c1_protocol.sha256"
    if not (pj.is_file() and ps.is_file()):
        raise SystemExit("REFUSING TO RUN: protocol not frozen")
    if C.sha256_file(pj) != ps.read_text().split()[0]:
        raise SystemExit("REFUSING TO RUN: protocol hash mismatch")
    P = json.loads(pj.read_text())
    for rel, h in P["frozen_files"].items():
        if C.sha256_file(work / rel) != h:
            raise SystemExit(f"REFUSING TO RUN: {rel} does not match the freeze")
    if P.get("amendments", 0) != 0:
        raise SystemExit("REFUSING TO RUN: unapproved amendments")
    if Path(a.snapshot).name != P["model"]["revision"]:
        raise SystemExit("REFUSING TO RUN: snapshot is not the frozen revision")
    print(f"freeze verified: {P['frozen_at_utc']} sha {C.sha256_file(pj)}", flush=True)

    id_a, id_b = int(P["labels"]["A"]), int(P["labels"]["B"])
    ds = pd.read_parquet(work / "inputs/test_dataset.parquet")
    pm = pd.read_parquet(work / "inputs/prompt_manifest.parquet")
    rm = pd.read_parquet(work / "out/c1_render_manifest.parquet").set_index("prompt_id")
    base = pm.merge(ds[["prompt_id", "partition"]] if "partition" in ds.columns else ds[["prompt_id"]],
                    on="prompt_id", validate="one_to_one").sort_values("order_index").reset_index(drop=True)

    out = work / "out"
    final, partial = out / "c1_raw_scores.parquet", out / "c1_raw_scores.partial.parquet"
    rows = pd.read_parquet(partial).to_dict("records") if partial.exists() else []
    done = {r["prompt_id"] for r in rows}
    if len(done) != len(rows):
        raise SystemExit("partial checkpoint has duplicate prompt_ids")
    print(f"resuming with {len(done)} completed rows", flush=True)

    from transformers import AutoTokenizer
    import torch
    import importlib.metadata as md
    tok = AutoTokenizer.from_pretrained(a.snapshot)
    if C.sha256_file(Path(a.snapshot) / "chat_template.jinja") != P["model"]["chat_template_sha256"]:
        raise SystemExit("REFUSING TO RUN: chat template differs from the freeze")
    free, _ = torch.cuda.mem_get_info(0)
    if free < 70 * 2**30:
        raise SystemExit(f"REFUSING TO RUN: only {free / 2**30:.1f} GiB free on the GPU")
    t0 = time.time()
    model = C.load_model(a.snapshot)
    load_s = round(time.time() - t0, 1)
    if sorted({str(p.dtype) for p in model.parameters()}) != ["torch.bfloat16"]:
        raise SystemExit("weights are not uniformly bf16")
    print(f"model loaded in {load_s}s", flush=True)

    last = {"t": time.time()}

    def watchdog():
        while True:
            time.sleep(30)
            if time.time() - last["t"] > C.WATCHDOG_SECONDS:
                print("WATCHDOG: no progress for 15 minutes; aborting", flush=True)
                os._exit(3)
    threading.Thread(target=watchdog, daemon=True).start()

    t1, n_new = time.time(), 0
    for r in base.itertuples(index=False):
        if r.prompt_id in done:
            continue
        rendered = C.render(tok, r.user_message)
        h = C.sha256_text(rendered)
        if h != rm.loc[r.prompt_id, "rendered_prompt_sha256"]:
            raise SystemExit(f"rendered prompt hash differs from the freeze for {r.prompt_id}")
        s = C.score_one(model, tok, rendered, id_a, id_b)
        if not all(math.isfinite(s[k]) for k in ("raw_score_met", "raw_score_not_met", "margin")):
            raise SystemExit(f"non-finite score for {r.prompt_id}")
        p_met = 1.0 / (1.0 + math.exp(-s["margin"]))
        rows.append(dict(prompt_id=r.prompt_id, artifact_id=r.artifact_id, family=r.family,
                         latent_level=int(r.latent_level), strictness_index=int(r.strictness_index),
                         order_index=int(r.order_index), partition=getattr(r, "partition", "test"),
                         model_id=C.MODEL_ID, revision=C.REVISION, raw_score_met=s["raw_score_met"],
                         raw_score_not_met=s["raw_score_not_met"], margin=s["margin"], p_met=p_met,
                         scoring_method="single_token_next_logit", n_prompt_tokens=s["n_prompt_tokens"],
                         rendered_prompt_sha256=h, logprob_a=s["logprob_a"], logprob_b=s["logprob_b"],
                         argmax_token_id=s["argmax_token_id"]))
        done.add(r.prompt_id)
        n_new += 1
        last["t"] = time.time()
        if n_new % C.CHECKPOINT_EVERY == 0:
            pd.DataFrame(rows, columns=COLUMNS).to_parquet(partial, index=False)
            print(f"scored {len(rows)}/{C.N_ROWS}", flush=True)
    score_s = round(time.time() - t1, 1)
    frame = pd.DataFrame(rows, columns=COLUMNS)
    frame.to_parquet(partial, index=False)

    # completeness, independent of Slurm status
    ok = (len(frame) == C.N_ROWS and frame.prompt_id.nunique() == C.N_ROWS
          and set(frame.prompt_id) == set(base.prompt_id)
          and all(math.isfinite(x) for x in frame.margin))
    if not ok:
        raise SystemExit("OUTPUT INCOMPLETE: not 2,916 unique finite rows")
    frame.sort_values("order_index").to_parquet(final, index=False)

    def _v(q):
        try:
            return md.version(q)
        except md.PackageNotFoundError:
            return None
    run = dict(study=C.STUDY, finished_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               protocol_sha256=C.sha256_file(pj), model_load_s=load_s, scoring_s=score_s, rows_scored_this_job=n_new,
               rows_total=len(frame), versions={q: _v(q) for q in ("torch", "transformers", "tokenizers", "safetensors")},
               gpu=torch.cuda.get_device_name(0), gpu_mem_peak_gib=round(torch.cuda.max_memory_allocated(0) / 2**30, 2),
               slurm=dict(job_id=os.environ.get("SLURM_JOB_ID"), node=os.environ.get("SLURMD_NODENAME")),
               outputs={final.name: C.sha256_file(final)})
    (out / "c1_run.json").write_text(json.dumps(run, indent=1))
    print("RUN COMPLETE", json.dumps(run), flush=True)
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except SystemExit as e:
        print(f"EXIT: {e}", flush=True)
        rc = e.code if isinstance(e.code, int) else 1
    except BaseException:
        traceback.print_exc()
        rc = 1
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(rc)
