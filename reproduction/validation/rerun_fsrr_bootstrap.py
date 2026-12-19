"""Re-run the original post hoc FSRR bootstrap (Tables 35-36; Appendix E.3 seed sensitivity) from released data.

Calls bootstrap() from code_evaluation/studies/synthetic_rts/original_analysis.py, unchanged (its source text is executed in a
private namespace; main() is not called because it needs the original archive inputs, which are not distributed), on the
released per-artifact table paired_curve_metrics.csv with the released config.json. Checks:
  * primary seed: all 24 interval bounds equal fsrr_summary.csv exactly;
  * secondary seed (config 'secondary_seed_sensitivity'): the overall change interval, as printed in Appendix E.3;
  * exact one-sided binomial bound for 96 of 96 successes, as printed in Table 35.
Usage:  python reproduction/validation/rerun_fsrr_bootstrap.py CODE_EVALUATION_DIR OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
D = Path(sys.argv[1]) / "studies/synthetic_rts"
ns = {"__name__": "original_analysis", "__file__": str(D / "original_analysis.py")}
exec(compile((D / "original_analysis.py").read_text(encoding="utf-8"), "original_analysis.py", "exec"), ns)
cfg = json.loads((D / "config.json").read_text(encoding="utf-8"))
c = pd.read_csv(D / "paired_curve_metrics.csv", dtype={"artifact_id": str})
n = c[c.nontrivial == 1].copy()
saved = pd.read_csv(D / "fsrr_summary.csv").set_index("family")
out, fails = {"n_nontrivial": len(n), "results": {}}, []
for label, seed in (("primary", cfg["bootstrap"]["primary_seed"]), ("secondary", cfg["bootstrap"]["secondary_seed_sensitivity"])):
    samples, _ = ns["bootstrap"](n, cfg, seed)
    res = {}
    for fam in ["all", *cfg["families"]]:
        rec = {}
        for metric, values, factor in zip(("immediate", "rts", "delta_pp"), samples[fam], (100, 100, 1)):
            lo, hi = (float(x) for x in np.quantile(values, [.025, .975], method=cfg["bootstrap"]["quantile_method"]) * factor)
            rec[metric + "_ci"] = [lo, hi]
            if label == "primary" and (lo, hi) != (float(saved.loc[fam, metric + "_ci_low"]), float(saved.loc[fam, metric + "_ci_high"])):
                fails.append(f"primary {fam} {metric}: {lo},{hi} differs from fsrr_summary.csv")
        res[fam] = rec
    out["results"][label] = {"seed": seed, "by_family": res}
sec = out["results"]["secondary"]["by_family"]["all"]["delta_pp_ci"]
if [round(x, 2) for x in sec] != [31.60, 43.40]:
    fails.append(f"secondary-seed overall change interval {sec} does not display as [31.60, 43.40] (Appendix E.3)")
binom = 100 * 0.025 ** (1 / 96)
if round(binom, 2) != 96.23:
    fails.append(f"binomial bound {binom}")
out.update(binomial_lower_bound_96_of_96=binom, failures=fails, status="FAIL" if fails else "PASS")
Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(out["status"], "24 primary bounds equal fsrr_summary.csv" if not fails else fails)
raise SystemExit(1 if fails else 0)
