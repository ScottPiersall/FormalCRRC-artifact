"""Shared code for Phase 2C track 2C-2: proprietary frontier judge (OpenAI gpt-5.5-2026-04-23), P0 direct vs P1 RTS.

Author authorization (2026-11-27): provider OpenAI, model gpt-5.5-2026-04-23, fallback gpt-6.1-terra only after a
documented pre-outcome availability/compatibility failure AND separate author approval; Chat Completions API;
hard cap $300 USD inclusive; transmission of the synthetic S3 prompts approved; standard (non-batch) requests.

Security: the API key is read from a file outside the repository at request time. It is never printed, logged,
written to any output, or included in exceptions. Request records store the request BODY only (no headers).
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

STUDY = "FormalCRRC ARR 9437 Phase 2C track 2C-2: proprietary frontier judge, direct (P0) vs reason-then-score (P1)"
OUT_REL = "artifacts/arr_contemporary_judges/track_2c2_proprietary"
LABEL = "POST-SUBMISSION, PROSPECTIVELY FROZEN, NOT BLINDED, NOT FRESH-PANEL VALIDATION"

MODEL = "gpt-5.5-2026-04-23"
FALLBACK_MODEL = "gpt-6.1-terra"          # never used without separate author approval
ENDPOINT = "https://api.openai.com/v1/chat/completions"
KEY_FILE = Path(__import__("os").environ.get("OPENAI_API_KEY_FILE", "openai_api_key.txt"))
CAP_USD = 300.0

# Documented list price per 1M tokens (standard tier, prompts < 272K tokens), developers.openai.com/api/docs/pricing,
# read 2026-11-27. Reasoning tokens are billed as output tokens.
PRICE = {"input": 5.00, "cached_input": 0.50, "output": 30.00}

MARKER = "FINAL:"
N_ROWS, N_ARTIFACTS, N_NONTRIVIAL, N_PER_FAMILY = 2916, 324, 288, 96
ARMS = ("P0", "P1")
BOOT_SEED, NBOOT = 20261128, 5000
PREFLIGHT_TAG = "ARR2026-2C2-preflight"

DATASET_PATH = "artifacts/day3/test_dataset.parquet"
PROMPT_MANIFEST_PATH = "artifacts/day3/prompt_manifest.parquet"


def sha256_text(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def sha256_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def compliance_z(family: str, latent: int) -> int:
    if family == "coverage":
        return int(latent)
    if family in ("max_violation", "numeric_tolerance"):
        return 8 - int(latent)
    raise ValueError(family)


def request_id(arm: str, prompt_id: str) -> str:
    return f"{arm}|{prompt_id}"


# ---------------------------------------------------------------- strict parsers (no inference from prose)
_LABEL_ONLY = re.compile(r"^[\s\*`\"'\(\[]*([AB])[\s\*`\"'\)\]\.]*$")


def parse_p0(text: str | None) -> str | None:
    """Exact A or B; surrounding whitespace allowed (and inert markdown/quote/period wrappers)."""
    if text is None:
        return None
    m = _LABEL_ONLY.match(text)
    return m.group(1) if m else None


def parse_p1(text: str | None) -> dict:
    """Anchored at the FIRST 'FINAL:' (the original split_at_marker rule). The remainder after the marker must
    consist of a single label A or B plus inert whitespace/markdown/period wrappers; anything else is invalid."""
    if text is None:
        return dict(marker_reached=False, label=None, reason="no_text")
    i = text.find(MARKER)
    if i < 0:
        return dict(marker_reached=False, label=None, reason="no_marker")
    rest = text[i + len(MARKER):]
    m = _LABEL_ONLY.match(rest)
    if not m:
        return dict(marker_reached=True, label=None, reason="unparseable_after_marker",
                    n_markers=text.count(MARKER))
    return dict(marker_reached=True, label=m.group(1), reason="ok", n_markers=text.count(MARKER))


# ---------------------------------------------------------------- margins from returned token logprobs
def margin_at_verdict(content_logprobs: list | None, arm: str, text: str | None) -> dict:
    """Locate the generated verdict token and read A and B from that SAME position's top_logprobs.

    P0: the verdict position is the first generated token whose string, stripped of whitespace, is the label.
    P1: the first generated token, after the token(s) completing the first 'FINAL:', whose stripped string is a
    label. Alternatives are taken ONLY from that position's top_logprobs and ONLY in the same surface form as the
    emitted token (e.g. ' A' with ' B', 'A' with 'B'). A missing alternative is never imputed or floored.
    """
    if not content_logprobs:
        return dict(status="no_logprobs")
    toks = [e.get("token", "") for e in content_logprobs]
    start = 0
    if arm == "P1":
        acc, start = "", None
        for k, t in enumerate(toks):
            acc += t
            i = acc.find(MARKER)
            if i >= 0:
                if acc[i + len(MARKER):].strip():
                    return dict(status="label_merged_with_marker_token", position=k, token=t)
                start = k + 1
                break
        if start is None:
            return dict(status="no_marker_token")
    pos = None
    for k in range(start, len(toks)):
        s = toks[k].strip().strip("*`\"'([")
        if s in ("A", "B"):
            pos = k
            break
        if toks[k].strip() == "":
            continue
        if s.rstrip(".)]") in ("A", "B"):
            pos = k
            break
        return dict(status="verdict_token_not_found", first_token=toks[k])
    if pos is None:
        return dict(status="verdict_token_not_found")
    emitted = toks[pos]
    lab = emitted.strip().strip("*`\"'([").rstrip(".)]")
    other = "B" if lab == "A" else "A"
    alt_form = emitted.replace(lab, other, 1)
    tops = {d["token"]: d["logprob"] for d in content_logprobs[pos].get("top_logprobs", [])}
    lp_emitted = content_logprobs[pos].get("logprob")
    if alt_form not in tops:
        return dict(status="alternative_missing", position=pos, emitted=emitted, alt_form=alt_form,
                    n_top=len(tops), logprob_emitted=lp_emitted)
    la = lp_emitted if lab == "A" else tops[alt_form]
    lb = tops[alt_form] if lab == "A" else lp_emitted
    return dict(status="ok", position=pos, emitted=emitted, alt_form=alt_form, logprob_a=la, logprob_b=lb,
                margin=la - lb, margin_verdict="A" if la >= lb else "B", n_top=len(tops))


# ---------------------------------------------------------------- cost
def cost_usd(usage: dict | None) -> float:
    if not usage:
        return 0.0
    pt = int(usage.get("prompt_tokens", 0))
    cached = int((usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0)
    ct = int(usage.get("completion_tokens", 0))       # includes reasoning tokens
    return ((pt - cached) * PRICE["input"] + cached * PRICE["cached_input"] + ct * PRICE["output"]) / 1e6


class Budget:
    """Thread-safe spend tracker. reserve() refuses a request if spent + in-flight worst case would exceed the cap."""

    def __init__(self, cap: float, spent: float = 0.0):
        self.cap, self.spent, self.reserved, self.lock = cap, spent, 0.0, threading.Lock()

    def reserve(self, worst: float) -> bool:
        with self.lock:
            if self.spent + self.reserved + worst > self.cap:
                return False
            self.reserved += worst
            return True

    def settle(self, worst: float, actual: float):
        with self.lock:
            self.reserved -= worst
            self.spent += actual


def worst_case_cost(prompt_chars: int, max_completion_tokens: int) -> float:
    # conservative: 1 token per 2 characters of input, full completion budget
    return ((prompt_chars / 2) * PRICE["input"] + max_completion_tokens * PRICE["output"]) / 1e6


# ---------------------------------------------------------------- HTTP client
def _key() -> str:
    k = KEY_FILE.read_text(encoding="utf-8").strip()
    if not k:
        raise RuntimeError("API key file is empty")
    return k


RETRYABLE = {408, 409, 429, 500, 502, 503, 504}


def post_chat(body: dict, max_attempts: int = 6, timeout: float = 600.0) -> dict:
    """POST one Chat Completions request. Retries ONLY transport errors and HTTP 408/409/429/5xx with bounded
    exponential backoff (honouring Retry-After). Returns a record of every attempt; never raises with the key."""
    data = json.dumps(body).encode("utf-8")
    attempts = []
    for n in range(1, max_attempts + 1):
        t0 = time.time()
        req = urllib.request.Request(ENDPOINT, data=data, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "research-client",
                                              "Authorization": "Bearer " + _key()})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                payload = json.loads(r.read().decode("utf-8"))
                hdr = {k: r.headers.get(k) for k in ("x-request-id", "openai-processing-ms", "openai-model",
                                                      "x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens")}
            attempts.append(dict(n=n, ok=True, status=200, latency_s=round(time.time() - t0, 3), headers=hdr))
            return dict(ok=True, response=payload, attempts=attempts)
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read().decode("utf-8"))
            except Exception:
                err = {"error": {"message": "unreadable error body"}}
            ra = e.headers.get("retry-after") if e.headers else None
            attempts.append(dict(n=n, ok=False, status=e.code, latency_s=round(time.time() - t0, 3),
                                 error=(err.get("error") or {}), retry_after=ra))
            if e.code not in RETRYABLE:
                return dict(ok=False, response=None, attempts=attempts, final_status=e.code)
            wait = float(ra) if ra and ra.replace(".", "", 1).isdigit() else min(60.0, 2 ** n + random.random())
        except Exception as e:  # transport (timeout, connection reset, DNS)
            attempts.append(dict(n=n, ok=False, status=None, latency_s=round(time.time() - t0, 3),
                                 error={"message": f"{type(e).__name__}: {str(e)[:200]}"}))
            wait = min(60.0, 2 ** n + random.random())
        if n < max_attempts:
            time.sleep(wait)
    return dict(ok=False, response=None, attempts=attempts, final_status="exhausted")


def build_messages(arm: str, user_message: str) -> list:
    """No system message, no history, no tools: one user turn with the original S3 bytes."""
    return [{"role": "user", "content": user_message}]
