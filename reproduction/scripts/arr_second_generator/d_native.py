"""Build the Phase 2D native Qwen judge manifest (Cluster login node; tokenizers + jinja2 only, no torch).

Rendering and answer-path logic are the ORIGINAL native_cpu.py embedded code (Stage B preparation), unchanged:
jinja2 Environment(trim_blocks, lstrip_blocks, StrictUndefined, loopcontrols) over the pinned tokenizer_config
chat_template; tokenizers encode(add_special_tokens=False); exact_answer_paths / prefix_requests from the frozen
runtime/scoring_core.py (a39beed9...). Seed rule unchanged in form:
  sha256('20260914|<study_id>|qwen|<kind>|<template>|<task>|<k>') first 8 bytes mod 2147483647.

REGRESSION (must pass before any Phase 2D row is written): re-render every ORIGINAL Stage B Qwen row with
template='original' and kind in {same_engine_immediate, corrected_RTS_v2} from the original judge_inputs.json and
require identical rendered-prompt hash, prompt_token_ids and answer_paths to the frozen original data/native/qwen.json.

Usage: python -I d_native.py <orig_stage_b_dir> <p2d_judge_inputs.json> <snapshot_dir> <study_id> <out.json>
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import importlib.metadata
import json
import sys
from pathlib import Path

from jinja2 import Environment, StrictUndefined
from tokenizers import Tokenizer

orig, p2d_inputs, snap, study_id, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], Path(sys.argv[5])
assert snap.name == "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8"
assert hashlib.sha256((orig / "runtime/scoring_core.py").read_bytes()).hexdigest().startswith("a39beed9")
core = {}
exec(compile((orig / "runtime/scoring_core.py").read_text(encoding="utf-8"), "scoring_core_cpu", "exec"), core)
cfg = json.loads((snap / "tokenizer_config.json").read_text())
tok = Tokenizer.from_file(str(snap / "tokenizer.json"))
env = Environment(trim_blocks=True, lstrip_blocks=True, undefined=StrictUndefined, extensions=["jinja2.ext.loopcontrols"])


def fail(msg):
    raise ValueError(msg)


env.globals["raise_exception"] = fail
template = env.from_string(cfg["chat_template"])
TEMPLATE_SHA = hashlib.sha256(cfg["chat_template"].encode()).hexdigest()
assert TEMPLATE_SHA == "cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f"


def render(user):
    return template.render(messages=[{"role": "user", "content": user}], add_generation_prompt=True, tools=None,
                           **{k: cfg.get(k, "") for k in ["bos_token", "eos_token", "unk_token"]})


encode = lambda x: tok.encode(x, add_special_tokens=False).ids
decode = lambda ids: tok.decode(list(ids), skip_special_tokens=False)
KINDS = ("same_engine_immediate", "corrected_RTS_v2")

# ---------------- regression against the frozen original manifest ----------------
o_users = {r["condition_id"]: r for r in json.loads((orig / "data/judge_inputs.json").read_text(encoding="utf-8"))}
o_native = json.loads((orig / "data/native/qwen.json").read_text(encoding="utf-8"))
checked = 0
for r in o_native["rows"]:
    if r["template"] != "original" or r["kind"] not in KINDS:
        continue
    text = render(o_users[r["condition_id"]]["user_message"])
    ids = encode(text)
    if hashlib.sha256(text.encode()).hexdigest() != r["rendered_prompt_sha256"] or ids != r["prompt_token_ids"]:
        raise SystemExit("REGRESSION FAILED: rendering differs for original " + r["condition_id"])
    if r["kind"] == "same_engine_immediate":
        paths = core["exact_answer_paths"](ids, encode, decode)
        if {k: list(v) for k, v in paths.items()} != r["answer_paths"]:
            raise SystemExit("REGRESSION FAILED: answer paths differ for original " + r["condition_id"])
    checked += 1
assert checked == 276 * 9 * 2, checked

# ---------------- Phase 2D rows ----------------
users = json.loads(p2d_inputs.read_text(encoding="utf-8"))
assert len(users) == 4968 and all(u["template"] == "original" and u["kind"] in KINDS for u in users)
rows, counts, prefix_counts = [], collections.Counter(), collections.Counter()
for u in users:
    text = render(u["user_message"])
    ids = encode(text)
    assert decode(ids) == text and len(ids) + 8192 + 32 < 32768
    native = dict(condition_id=u["condition_id"], task_id=u["task_id"], kind=u["kind"], template=u["template"], k=u.get("k"),
                  rendered_prompt_sha256=hashlib.sha256(text.encode()).hexdigest(), prompt_token_ids=[int(x) for x in ids],
                  n_prompt_tokens=len(ids))
    seed_text = "|".join(map(str, [20260914, study_id, "qwen", u["kind"], u["template"], u["task_id"], u.get("k", "NA")]))
    native["seed"] = int.from_bytes(hashlib.sha256(seed_text.encode()).digest()[:8], "big") % 2147483647
    if u["kind"] == "same_engine_immediate":
        paths = core["exact_answer_paths"](ids, encode, decode)
        nodes = core["prefix_requests"](ids, paths)
        native["answer_paths"] = {key: list(path) for key, path in paths.items()}
        native["scoring_prefix_nodes"] = len(nodes)
        prefix_counts[len(nodes)] += 1
    rows.append(native)
    counts[u["kind"]] += 1
assert not any(m in sys.modules for m in ["torch", "transformers", "vllm"])
output = dict(checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), judge="qwen",
              model_id="Qwen/Qwen2.5-14B-Instruct", revision=snap.name, native_chat_template_sha256=TEMPLATE_SHA, rows=rows,
              counts=dict(counts), max_prompt_tokens=max(r["n_prompt_tokens"] for r in rows),
              immediate_scoring_prefix_node_distribution=dict(prefix_counts),
              original_rows_regression_exact_match=checked, study_id_in_seed_rule=study_id,
              shared_inputs_sha256=hashlib.sha256(p2d_inputs.read_bytes()).hexdigest(),
              versions={k: importlib.metadata.version(k) for k in ["tokenizers", "jinja2"]}, model_loaded=False,
              context_limit=32768, generation_reserve=8192, conditional_suffix_reserve=32)
out.write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in output.items() if k != "rows"}, indent=1))
