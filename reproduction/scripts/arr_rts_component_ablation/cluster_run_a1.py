"""Amendment A1 launcher for the ARR RTS component ablation main run (non-material, implementation only).

Why: the first main-run attempt (Slurm job 1251080) failed at its first vLLM call, before any margin was
computed or written. The frozen cluster_run.py passes token ids read back from scoring_inputs.parquet; pandas
returns them as numpy.int64 arrays, which vLLM 0.28's msgspec request serializer rejects
("Object of type numpy.int64 is not serializable"). The preflight never hit this because it scored lists
built in memory (Python ints). The vLLM engine subprocess then kept the job alive with the GPU idle.

What this launcher changes (and nothing else):
  1. vllm.inputs.TokensPrompt is wrapped so prompt_token_ids are cast element-wise to Python int before
     the request is built. Values are unchanged; only the integer container type changes.
  2. Any exception ends the process with os._exit(1) so a crash cannot leave the job hanging.
The frozen cluster_run.py is executed unmodified (byte-identical to the freeze); its own freeze verification
(preregistration hash, every frozen file, amendments == 0 in the preregistration) runs as before. This
launcher additionally refuses to run unless frozen/amendment_A1.json exists and records this file's hash.

Usage (on Cluster): python cluster_run_a1.py --work <dir> --src <dir> --snapshot <dir>
"""
from __future__ import annotations

import hashlib
import json
import os
import runpy
import sys
import traceback
from pathlib import Path


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    work = Path(sys.argv[sys.argv.index("--work") + 1])
    amend = work / "frozen" / "amendment_A1.json"
    if not amend.is_file():
        raise SystemExit("REFUSING TO RUN: amendment_A1.json missing")
    rec = json.loads(amend.read_text())
    me = Path(__file__).resolve()
    if rec["launcher_sha256"] != _sha(me):
        raise SystemExit("REFUSING TO RUN: launcher does not match amendment A1 record")
    target = work / "code" / "cluster_run.py"
    if rec["frozen_cluster_run_sha256"] != _sha(target):
        raise SystemExit("REFUSING TO RUN: cluster_run.py is not the frozen file")
    print(f"amendment A1 verified: {rec['recorded_utc']} launcher {rec['launcher_sha256'][:12]}", flush=True)

    # Import vLLM completely first: its own modules use TokensPrompt in type unions at import time and must
    # bind the original TypedDict. Only the later `from vllm.inputs import TokensPrompt` in cluster_run.py
    # (executed inside its main()) picks up the wrapper. (Revision 2 of A1; revision 1 patched too early.)
    from vllm import LLM, SamplingParams  # noqa: F401
    import vllm.entrypoints.llm  # noqa: F401
    import vllm.inputs as vi
    _orig = vi.TokensPrompt

    def TokensPrompt(prompt_token_ids, **kw):  # noqa: N802 - mirrors the vLLM name
        return _orig(prompt_token_ids=[int(x) for x in prompt_token_ids], **kw)

    vi.TokensPrompt = TokensPrompt
    sys.argv = [str(target)] + sys.argv[1:]
    runpy.run_path(str(target), run_name="__main__")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(e.code if isinstance(e.code, int) else 1)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(1)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
