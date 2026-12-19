"""Phase 2D candidate generation (Cluster GPU). Generation logic copied from the ORIGINAL candidate worker
(acl_main_extension_candidate_run_v1/runtime/worker.py + common.py extract_code/validate_receipt) with only the
generator identity changed to meta-llama/Llama-3.1-8B-Instruct @ 0e9e39f2.

Unchanged from the original: user-only native template with add_generation_prompt=True; prompt re-verification
against transformers before loading weights; torch.manual_seed(seed); model.generate(do_sample=False,
max_new_tokens=1024, pad_token_id=eos); decode skip_special_tokens=True, clean_up_tokenization_spaces=False;
extract_code (first python/py fence, else first untagged fence, else full text; strip + LF; no repair); a begun
request is never retried; immutable never-overwrite receipts; truncation flag at 1024 tokens; tf32 disabled.

Modes:
  preflight  verify all 276 renderings against transformers, load the model, generate for ONE mock non-study prompt,
             write gen/preflight.json. No study prompt is generated.
  run        requires gen/frozen/generation_freeze.json (+ .sha256) whose file hashes verify; generates the 276
             frozen requests in order; resumes; refuses ambiguous started requests.

Usage: python -I d_generate.py {preflight|run} <gen_dir> <snapshot_dir>
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback
import uuid
from pathlib import Path

MODEL, REV = "meta-llama/Llama-3.1-8B-Instruct", "0e9e39f249a16976918f6564b8830bc894c89659"
MOCK = ("Complete the following Python function. Return the full Python code, including required standard-library "
        "imports, in one Python code block.\n\n\"\"\"\nWrite a function that returns the sum of two integers.\n"
        "assert add_two(2, 3)==5\n\"\"\"\n\ndef add_two(a, b):\n    pass\n")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def digest(v):
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def now():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    tmp = path.with_name(path.name + ".writing-" + uuid.uuid4().hex)
    with tmp.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp, path)
    tmp.unlink()


def extract_code(text):  # ORIGINAL, verbatim
    tagged = re.search(r'```(?:python|py)\s*\n(.*?)```', text, re.S | re.I)
    bare = re.search(r'```[ \t]*\n(.*?)```', text, re.S)
    return (tagged.group(1) if tagged else bare.group(1) if bare else text).strip() + '\n'


def main():
    mode, gen, snap = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    assert snap.name == REV and mode in ("preflight", "run")
    reqs = json.loads((gen / "requests.json").read_text(encoding="utf-8"))
    if mode == "run":
        fj, fs = gen / "frozen/generation_freeze.json", gen / "frozen/generation_freeze.sha256"
        if not (fj.is_file() and fs.is_file()) or sha(fj) != fs.read_text().split()[0]:
            raise SystemExit("REFUSING TO RUN: generation freeze missing or hash mismatch")
        F = json.loads(fj.read_text())
        for rel, h in F["files"].items():
            if sha(gen / rel) != h:
                raise SystemExit(f"REFUSING TO RUN: {rel} differs from the freeze")
        if F.get("amendments", 0) != 0:
            raise SystemExit("REFUSING TO RUN: unapproved amendments")
        print(f"generation freeze verified {F['frozen_utc']} {sha(fj)}", flush=True)
        work = gen / "work"
        if list(work.rglob("*.writing-*")):
            raise SystemExit("Uncommitted write remnant; inspect without regenerating")
        for r in reqs:
            n = r["task_id"].replace("/", "_") + ".json"
            if (work / "attempts" / n).exists() and not (work / "generation" / n).exists():
                raise SystemExit("AMBIGUOUS_STARTED_REQUEST: " + r["task_id"] + "; no regeneration")
    from transformers import AutoTokenizer, AutoModelForCausalLM
    import importlib.metadata as md
    import torch
    if not torch.cuda.is_available() or torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
        raise SystemExit("One bf16-capable CUDA GPU required")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")
    tok = AutoTokenizer.from_pretrained(snap, local_files_only=True, trust_remote_code=False)
    for r in reqs:
        text = tok.apply_chat_template([{"role": "user", "content": r["user_message"]}], tokenize=False, add_generation_prompt=True)
        if text != r["rendered_prompt"] or tok.encode(text, add_special_tokens=False) != r["prompt_token_ids"]:
            raise SystemExit("Native generator manifest mismatch before model loading: " + r["task_id"])
    print("all 276 renderings verified against transformers", flush=True)
    t0 = time.monotonic()
    model = AutoModelForCausalLM.from_pretrained(snap, local_files_only=True, trust_remote_code=False, dtype=torch.bfloat16,
                                                 attn_implementation="sdpa").to("cuda").eval()
    load_s = time.monotonic() - t0
    versions = {k: md.version(k) for k in ("torch", "transformers", "tokenizers", "safetensors")}
    env = dict(model_id=MODEL, revision=REV, versions=versions, torch_cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(),
               load_seconds=round(load_s, 1), eos_token_id=tok.eos_token_id,
               generation_config_eos=getattr(model.generation_config, "eos_token_id", None),
               slurm_job=os.environ.get("SLURM_JOB_ID"), node=os.environ.get("SLURMD_NODENAME"))

    def gen_one(prompt_ids, seed):
        ids = torch.tensor([prompt_ids], device="cuda")
        torch.manual_seed(seed)
        s = time.monotonic()
        with torch.inference_mode():
            out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), do_sample=False, max_new_tokens=1024,
                                 pad_token_id=tok.eos_token_id)
        g = [int(x) for x in out[0, len(prompt_ids):].tolist()]
        txt = tok.decode(g, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        return g, txt, time.monotonic() - s

    if mode == "preflight":
        text = tok.apply_chat_template([{"role": "user", "content": MOCK}], tokenize=False, add_generation_prompt=True)
        ids = tok.encode(text, add_special_tokens=False)
        runs = [gen_one(ids, 20260914) for _ in range(3)]
        base = runs[0][0]

        def first_diff(a, b):
            for i, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    return i
            return None if len(a) == len(b) else min(len(a), len(b))
        rep = [dict(run=i, tokens=len(g), seconds=round(el, 2), tokens_per_second=round(len(g) / el, 1),
                    identical_to_run0=(g == base), first_divergent_token_index=first_diff(base, g),
                    extracted_code_identical_to_run0=(extract_code(t) == extract_code(runs[0][1])))
               for i, (g, t, el) in enumerate(runs)]
        save(gen / "preflight.json", dict(utc=now(), environment=env, mock_prompt=MOCK, mock_runs=rep,
                                          mock_raw_run0=runs[0][1], mock_raw_run1=runs[1][1],
                                          mock_repeat_identical=all(r["identical_to_run0"] for r in rep),
                                          study_prompts_generated=0, renderings_verified=len(reqs),
                                          max_cuda_allocated_gib=round(torch.cuda.max_memory_allocated() / 2**30, 2)))
        print("PREFLIGHT OK", json.dumps(rep), flush=True)
        return 0

    fh = sha(gen / "frozen/generation_freeze.json")
    work = gen / "work"
    if not (work / "environment.json").exists():
        save(work / "environment.json", dict(env, started_utc=now(), freeze_sha256=fh))
    last = {"t": time.time()}

    def watchdog():
        while True:
            time.sleep(30)
            if time.time() - last["t"] > 900:
                print("WATCHDOG: no candidate completed for 15 minutes; aborting", flush=True)
                os._exit(3)
    threading.Thread(target=watchdog, daemon=True).start()
    for r in reqs:
        n = r["task_id"].replace("/", "_") + ".json"
        if (work / "generation" / n).exists():
            continue
        rh = digest(r)
        save(work / "attempts" / n, dict(task_id=r["task_id"], request_sha256=rh, freeze_sha256=fh, started_utc=now(),
                                         input_tokens=len(r["prompt_token_ids"]), job_id=os.environ.get("SLURM_JOB_ID")))
        # Begun requests are never retried, including exceptions after this point (original rule).
        g, txt, el = gen_one(r["prompt_token_ids"], r["seed"])
        code = extract_code(txt)
        rec = dict(task_id=r["task_id"], status="completed", request_sha256=rh, freeze_sha256=fh, model_id=MODEL, revision=REV,
                   seed=r["seed"], prompt_token_ids=r["prompt_token_ids"], rendered_prompt_sha256=r["rendered_prompt_sha256"],
                   generated_token_ids=g, generated_tokens=len(g), raw_response=txt, candidate_code=code,
                   candidate_sha256=hashlib.sha256(code.encode()).hexdigest(), truncated=len(g) >= 1024,
                   elapsed_seconds=el, test_outputs_seen_by_generator=False, reference_body_seen_by_generator=False,
                   job_id=os.environ.get("SLURM_JOB_ID"))
        # original validate_receipt checks
        assert all(type(x) is int and x >= 0 for x in g) and len(g) <= 1024 and rec["truncated"] == (len(g) >= 1024)
        assert rec["candidate_code"] == extract_code(rec["raw_response"])
        save(work / "generation" / n, rec)
        last["t"] = time.time()
        print(json.dumps(dict(task_id=r["task_id"], tokens=len(g), seconds=round(el, 2))), flush=True)
    done = len(list((work / "generation").glob("*.json")))
    save(work / f"checkpoint_{int(time.time())}.json", dict(utc=now(), completed=done, expected=276,
                                                             max_cuda_allocated_gib=round(torch.cuda.max_memory_allocated() / 2**30, 2)))
    print(f"GENERATION {'COMPLETE' if done == 276 else 'INCOMPLETE'} {done}/276", flush=True)
    return 0 if done == 276 else 2


if __name__ == "__main__":
    try:
        rc = main()
    except SystemExit as e:
        print(f"EXIT: {e}", flush=True)
        rc = e.code if isinstance(e.code, int) else 1
    except BaseException:
        traceback.print_exc()
        rc = 1
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(rc)
