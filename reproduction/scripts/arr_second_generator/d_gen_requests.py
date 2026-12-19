"""Build the Phase 2D generation request manifest and generator inventory (Cluster login node; no torch import).

Each request keeps the ORIGINAL Stage A task_id, ordinal, user_message (user_sha256 re-checked) and seed; only the
native rendering changes to Llama-3.1-8B-Instruct's pinned chat template (user-only, add_generation_prompt=True),
rendered with jinja2 + tokenizers exactly as the original native_cpu.py did. The GPU worker re-verifies every rendered
prompt and token list against transformers.apply_chat_template before loading weights.

Usage: python -I d_gen_requests.py <stage_a_requests.json> <snapshot_dir> <out_dir>
"""
from __future__ import annotations

import hashlib
import importlib.metadata as md
import json
import sys
from pathlib import Path

from jinja2 import Environment, StrictUndefined
from tokenizers import Tokenizer

src, snap, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
MODEL, REV = "meta-llama/Llama-3.1-8B-Instruct", "0e9e39f249a16976918f6564b8830bc894c89659"
assert snap.name == REV
assert not any(m in sys.modules for m in ("torch", "transformers", "vllm"))
out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest = lambda v: hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                             allow_nan=False).encode()).hexdigest()

cfg = json.loads((snap / "tokenizer_config.json").read_text())
tmpl_text = (snap / "chat_template.jinja").read_text() if (snap / "chat_template.jinja").exists() else cfg["chat_template"]
tok = Tokenizer.from_file(str(snap / "tokenizer.json"))
env = Environment(trim_blocks=True, lstrip_blocks=True, undefined=StrictUndefined, extensions=["jinja2.ext.loopcontrols"])


def fail(msg):
    raise ValueError(msg)


env.globals["raise_exception"] = fail
template = env.from_string(tmpl_text)


def render(user):
    return template.render(messages=[{"role": "user", "content": user}], add_generation_prompt=True, tools=None,
                           **{k: (cfg.get(k) if isinstance(cfg.get(k), str) else "") for k in ("bos_token", "eos_token", "unk_token")})


reqs = json.loads(src.read_text(encoding="utf-8"))
assert len(reqs) == 276 and len({r["task_id"] for r in reqs}) == 276
rows = []
for r in reqs:
    assert hashlib.sha256(r["user_message"].encode()).hexdigest() == r["user_sha256"]
    text = render(r["user_message"])
    ids = tok.encode(text, add_special_tokens=False).ids
    assert tok.decode(ids, skip_special_tokens=False) == text
    rows.append(dict(task_id=r["task_id"], ordinal=r["ordinal"], user_message=r["user_message"], user_sha256=r["user_sha256"],
                     rendered_prompt=text, rendered_prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),
                     prompt_token_ids=[int(x) for x in ids], model_id=MODEL, revision=REV, seed=int(r["seed"]),
                     do_sample=False, max_new_tokens=1024, n=1, source_request_sha256=digest(r)))
(out / "requests.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

files = {}
for name in ("config.json", "generation_config.json", "model.safetensors.index.json", "tokenizer.json",
             "tokenizer_config.json", "special_tokens_map.json"):
    p = snap / name
    if p.exists():
        files[name] = dict(bytes=p.stat().st_size, sha256=sha(p), resolved_basename=p.resolve().name)
idx = json.loads((snap / "model.safetensors.index.json").read_text())
shards = [dict(name=n, bytes=(snap / n).stat().st_size, resolved_basename=(snap / n).resolve().name)
          for n in sorted(set(idx["weight_map"].values()))]
inv = dict(model_id=MODEL, revision=REV, path=str(snap), files=files, shards=shards,
           chat_template_sha256=hashlib.sha256(tmpl_text.encode()).hexdigest(),
           chat_template_source="chat_template.jinja" if (snap / "chat_template.jinja").exists() else "tokenizer_config.json",
           versions={k: md.version(k) for k in ("tokenizers", "jinja2")})
(out / "model_inventory.json").write_text(json.dumps(inv, indent=1))
print(json.dumps(dict(requests=len(rows), prompt_tokens_min=min(len(r["prompt_token_ids"]) for r in rows),
                      prompt_tokens_max=max(len(r["prompt_token_ids"]) for r in rows),
                      requests_sha256=sha(out / "requests.json"), template_sha256=inv["chat_template_sha256"],
                      example_head=rows[0]["rendered_prompt"][:240]), indent=1))
