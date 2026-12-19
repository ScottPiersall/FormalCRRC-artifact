"""Phase 2D judge launcher: runs the UNCHANGED original worker.main() and then force-exits the process.

Reason (Phase 2B lesson): after a vLLM run returns or raises, the EngineCore subprocess can keep the Slurm job alive
with an idle GPU. This launcher adds nothing to the scientific path; it only guarantees process termination and a
truthful exit code. Usage (cwd = package dir): python -I d_judge_launch.py --slot N --chunk C
"""
import os
import runpy
import sys
import traceback

sys.path.insert(0, os.getcwd())
rc = 0
try:
    sys.argv = ["worker.py"] + sys.argv[1:]
    runpy.run_path(os.path.join(os.getcwd(), "worker.py"), run_name="__main__")
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 1
except BaseException:
    traceback.print_exc()
    rc = 1
sys.stdout.flush()
sys.stderr.flush()
os._exit(rc)
