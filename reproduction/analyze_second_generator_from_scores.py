"""Run the frozen second-generator statistics on the released derived scores.

The frozen script scripts/arr_second_generator/d_analyze.py reads raw judging records and re-validates each margin
against its raw evidence. Those records embed benchmark tests whose redistribution licence is unresolved, so they are
not in this release. This adapter executes the frozen source text with ONLY its loading block replaced by a reader of
derived/score_records.json. Every statistic, bootstrap, test and missing-data bound is the frozen code.

NOT performed here: re-validation of margins against raw evidence. results.json says so explicitly.

Usage (from this directory):  python -I analyze_second_generator_from_scores.py OUT_DIR
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SG = ROOT / "artifacts/arr_second_generator"
script = ROOT / "scripts/arr_second_generator/d_analyze.py"
source = script.read_text(encoding="utf-8")
START, END = "# ---------------- load + re-validate results ----------------", "planned = 276 * 9 * 2"
if source.count(START) != 1 or source.count(END) != 1:
    raise SystemExit("frozen script layout not recognised")
loader = f'''
records, status_counts = {{}}, collections.Counter()
invalid = ["not re-run: raw judging records are not part of this release"]
marker = {{}}
for r in read({str(SG / "derived/score_records.json")!r})["records"]:
    status_counts[(r["kind"], r["status"])] += 1
    key = (r["judge"], r["task_id"], r["template"], r["kind"], r["k"])
    if r["status"] == "ok" and "rts" in r:
        marker[key] = bool(r["rts"]["marker_only"])
    records[key] = {{k: v for k, v in r.items() if k in ("result_id", "status", "scores", "rts", "reason")}}
'''
source = source[:source.index(START)] + loader + source[source.index(END):]
if len(sys.argv) != 2:
    raise SystemExit(__doc__)
sys.argv = [str(script), str(ROOT), str(SG / "package"), sys.argv[1]]
exec(compile(source, str(script), "exec"), {"__name__": "__main__", "__file__": str(script)})
