#!/usr/bin/env python
"""Record a numbered amendment to the Qwen2.5-72B extension preregistration.

The original freeze is never rewritten: it must verify against its checksum
when this runs and is left byte-identical. The amendment is a separate
checksummed record stating the defect, why the change is outcome-independent,
exactly what changed, and the pinned code manifest in force from now on.

Refuses when any 72B S3 result, partial result, receipt, run record or analysis
output exists, so an amendment can only claim to precede inference if it does.

Usage: amend_qwen72_preregistration.py --number 1
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from formalcrrc import provenance  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402

ROOT = provenance.repo_root()

AMENDMENTS: dict[int, dict[str, str]] = {
    1: {
        "title": "Runner crash before model load: peak-memory reset on uninitialised devices",
        "defect": (
            "scripts/run_qwen72_inference.py called torch.cuda.reset_peak_memory_stats(i) "
            "for each GPU before any CUDA context existed in the process. PyTorch rejects "
            "that call ('RuntimeError: Invalid device argument'). The pre-flight never "
            "exercised the path because it reset the counters only after a model was "
            "already resident. The first formal submission, SLURM job 923112 on <COMPUTE_NODE>, "
            "therefore terminated 2 min 32 s after start, inside the 'loading model' step "
            "and before the model was loaded, before any prompt was rendered for scoring, "
            "and before any S3 condition was scored."
        ),
        "outcome_independence": (
            "No 72B S3 score exists: job 923112 raised before loading the model and wrote "
            "no result file, partial result, receipt or run record (verified on the "
            "cluster). This script refuses to run if any such file exists. The defect "
            "and its fix concern operational memory reporting only."
        ),
        "what_changed": (
            "The two-line reset loop is removed from scripts/run_qwen72_inference.py and "
            "replaced by a comment; peak-memory counters already start at zero in a fresh "
            "process, so the reported peaks are unchanged in meaning. No other file "
            "changed. No metric definition, population, contrast, test, bootstrap "
            "setting, flag, threshold, protocol element, model revision, placement or "
            "hardware configuration changed. The runner's pinned SHA-256 is superseded by "
            "the manifest below; every other pinned hash is unchanged."
        ),
    },
}


def inference_outputs() -> list[str]:
    paths = [xc.RESULTS_PARQUET_PATH, xc.PARTIAL_RESULTS_PATH, xc.RUN_RECORD_PATH,
             xc.RECEIPTS_PATH, xc.SUMMARY_PATH, xc.RESULTS_CSV_PATH]
    return [p for p in paths if (ROOT / p).exists()]


def render(a: dict, digest: str) -> str:
    out: list[str] = []
    add = out.append
    add(f"# {xc.STUDY_NAME} — Amendment {a['number']:03d}")
    add("")
    add(f"**{a['title']}**")
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| Created at (UTC) | `{a['created_at']}` |")
    add(f"| Amends freeze | `{a['preregistration_sha256']}` (frozen `{a['preregistration_frozen_at']}`) |")
    add(f"| Machine form | `{xc.amendment_json_path(a['number'])}` |")
    add(f"| Machine form SHA-256 | `{digest}` |")
    add(f"| 72B S3 inference existed | {a['inference_existed']} |")
    add("")
    add("The original preregistration is preserved byte-identical and still verifies against "
        "its checksum.")
    add("")
    add("## 1. The defect")
    add("")
    add(a["defect"])
    add("")
    add("## 2. Why the change is outcome-independent")
    add("")
    add(a["outcome_independence"])
    add("")
    add("## 3. Exactly what changed")
    add("")
    add(a["what_changed"])
    add("")
    add("| File | Status | SHA-256 now in force |")
    add("|---|---|---|")
    for name, sha in a["analysis_code"]["files"].items():
        status = "changed" if name in a["changed_files"] else "unchanged"
        add(f"| `{name}` | {status} | `{sha}` |")
    add("")
    add(f"Pinned tree SHA-256 now in force: `{a['analysis_code']['tree_sha256']}`.")
    add("")
    add(f"Amendment script SHA-256: `{a['amendment_script_sha256']}`.")
    add("")
    add("---")
    add("")
    add("*Rendered by `scripts/amend_qwen72_preregistration.py` from the same object as the "
        "machine form.*")
    add("")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--number", type=int, required=True)
    args = parser.parse_args()
    number = args.number

    prereg_path, sha_path = ROOT / xc.PREREG_JSON_PATH, ROOT / xc.PREREG_SHA_PATH
    if not provenance.verify_checksum_file(prereg_path, sha_path):
        print("REFUSING: the original preregistration does not verify")
        return 2
    existing = inference_outputs()
    if existing:
        print(f"REFUSING: 72B inference outputs exist: {existing}")
        return 2
    prior = qx.load_amendments(ROOT)
    if len(prior) != number - 1 or (ROOT / xc.amendment_json_path(number)).exists():
        print(f"REFUSING: amendment {number:03d} is not the next number")
        return 2
    if number not in AMENDMENTS:
        print(f"REFUSING: no text for amendment {number:03d}")
        return 2

    prereg = json.loads(prereg_path.read_text(encoding="utf-8"))
    before = qx.effective_code_manifest(ROOT)["files"]
    manifest = provenance.source_manifest(xc.ANALYSIS_CODE_PATHS, ROOT)
    changed = sorted(n for n, d in manifest["files"].items() if before.get(n) != d)
    if changed != ["scripts/run_qwen72_inference.py"]:
        print(f"REFUSING: unexpected set of changed pinned files: {changed}")
        return 2

    amendment = {
        "number": number,
        "study": xc.STUDY_NAME,
        "created_at": provenance.utc_now(),
        "preregistration_sha256": sha_path.read_text(encoding="utf-8").split()[0],
        "preregistration_frozen_at": prereg["frozen_at"],
        "inference_existed": False,
        **AMENDMENTS[number],
        "changed_files": changed,
        "previous_hashes": {n: before.get(n) for n in changed},
        "analysis_code": manifest,
        "amendment_script_sha256": provenance.sha256_file(Path(__file__).resolve()),
    }
    digest = provenance.write_json(ROOT / xc.amendment_json_path(number), amendment)
    provenance.write_checksum_file(ROOT / xc.amendment_json_path(number),
                                   ROOT / xc.amendment_sha_path(number))
    md = ROOT / f"docs/QWEN72_SCALE_EXTENSION_AMENDMENT_{number:03d}.md"
    md.write_text(render(amendment, digest), encoding="utf-8", newline="\n")

    in_force = qx.effective_code_manifest(ROOT)
    print(f"amendment {number:03d} written: {digest}")
    print(f"pinned code now from {in_force['source']}; changed: {changed}")
    print(f"unchanged pinned files now verify: {not qx.changed_pinned_files(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
