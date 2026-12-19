"""Re-run the post-study step-function proposition audit (Appendix C.5) from released code and data.

Calls the unchanged computational functions of scripts/audit_step_proposition.py: canonicalization (3 families x 9 latent
levels x 9 strictness levels = 243 cells), Day-3 convention checks (2,000 synthetic curves, seed 20260908), empirical counts
(1,296 S3 curves) and the synthetic cases. Each regenerated section must equal the released
artifacts/poststudy_theory/step_proposition_audit.json exactly. The script's main() is not called: it also re-hashes the
complete frozen archive, including internal notes not distributed (see validation/verify_frozen_inventories.py).
Usage (from reproduction/):  python run_frozen.py validation/rerun_step_proposition.py OUT.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_step_proposition as A  # noqa: E402
from formalcrrc import step_proposition as sp  # noqa: E402

# The key "day3_conventions" (panel S3) is the frozen record's own key name and must match it exactly.
saved = json.loads((ROOT / "artifacts/poststudy_theory/step_proposition_audit.json").read_text(encoding="utf-8"))
regen = {"canonicalization": sp.verify_canonicalization(), "day3_conventions": A.convention_checks(),
         "empirical": A.empirical_counts(), "synthetic": A.synthetic_cases()}
regen = json.loads(json.dumps(regen, default=str))
result = {k: ("equal" if regen[k] == saved[k] else "DIFFERENT") for k in regen}
fails = [k for k, v in result.items() if v != "equal"]
Path(sys.argv[1]).write_text(json.dumps(dict(sections=result, status="FAIL" if fails else "PASS", regenerated=regen), indent=1) + "\n",
                             encoding="utf-8")
print("FAIL" if fails else "PASS", result)
raise SystemExit(1 if fails else 0)
