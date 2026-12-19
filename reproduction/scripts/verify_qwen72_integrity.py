#!/usr/bin/env python
"""Integrity audit for the Qwen2.5-72B scale extension.

Recomputes every artifact-level quantity for all four rungs with the scale
ablation's *independent* recomputation (``verify_qwen_scale_integrity``), which
uses neither ``formalcrrc.qwen_scale`` nor ``formalcrrc.day3`` nor
``formalcrrc.metrics``: reachability by brute-force intercept enumeration,
oracle errors over a redundant cut set, decisions from the margin sign. Requires
exact agreement with the primary analysis output.

Also verifies the freeze, the pinned revision, completeness, the absence of
duplicates, that no frozen record changed, and writes ``checksums.sha256`` over
every final machine-readable file and the three LaTeX tables.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formalcrrc import day3_config as d3c  # noqa: E402
from formalcrrc import provenance  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from verify_qwen_scale_integrity import compare, independent_table  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(provenance.repo_root()))
    args = parser.parse_args()
    root = Path(args.root)

    report: dict[str, Any] = {"study": xc.STUDY_NAME, "checked_at": provenance.utc_now()}
    dataset = pd.read_parquet(root / d3c.DATASET_PATH)
    manifest = json.loads((root / d3c.DATASET_MANIFEST_PATH).read_text(encoding="utf-8"))
    primary = pd.read_csv(root / xc.ARTIFACT_METRICS_PATH)
    summary = json.loads((root / xc.SUMMARY_PATH).read_text(encoding="utf-8"))
    prereg = json.loads((root / xc.PREREG_JSON_PATH).read_text(encoding="utf-8"))
    run = json.loads((root / xc.RUN_RECORD_PATH).read_text(encoding="utf-8"))
    pin = json.loads((root / xc.MODEL_REVISION_PATH).read_text(encoding="utf-8"))
    raw72 = pd.read_parquet(root / xc.RESULTS_PARQUET_PATH)

    report["preregistration"] = {
        "checksum_verifies": provenance.verify_checksum_file(
            root / xc.PREREG_JSON_PATH, root / xc.PREREG_SHA_PATH),
        "frozen_at": prereg["frozen_at"],
        "amendments": len(qx.load_amendments(root)),
        "pinned_code_source": qx.effective_code_manifest(root)["source"],
        "analysis_code_unchanged": not qx.changed_pinned_files(root),
        "frozen_copy_matches_document": provenance.sha256_file(root / xc.PREREG_MD_PATH)
        == provenance.sha256_file(root / xc.PREREG_FROZEN_COPY_PATH),
        "model_revision_checksum_verifies": provenance.verify_checksum_file(
            root / xc.MODEL_REVISION_PATH, root / xc.MODEL_REVISION_SHA_PATH),
        "frozen_inputs_unchanged": all(
            provenance.sha256_file(root / path) == prereg["frozen_inputs"][label]
            for label, path in (("model_revision", xc.MODEL_REVISION_PATH),
                                ("preflight", xc.PREFLIGHT_PATH),
                                ("environment", xc.ENVIRONMENT_PATH),
                                ("reuse_audit", xc.AUDIT_PATH))),
        "run_used_pinned_revision": run["revision"] == pin["revision"] == prereg["model"]["revision"]
        and set(raw72["revision"]) == {pin["revision"]},
        "run_preregistration_sha_matches": run["preregistration_sha256"]
        == (root / xc.PREREG_SHA_PATH).read_text(encoding="utf-8").split()[0],
        "freeze_precedes_first_receipt": prereg["frozen_at"] < min(
            json.loads(l)["invoked_at"] for l in
            (root / xc.RECEIPTS_PATH).read_text(encoding="utf-8").splitlines() if l.strip()),
    }

    report["panel"] = qx.validate_panel(dataset)
    report["dataset"] = {
        "dataset_file_matches_manifest": provenance.sha256_file(root / d3c.DATASET_PATH)
        == manifest["hashes"]["dataset_file_sha256"],
        "prompt_manifest_matches_manifest": provenance.sha256_file(root / d3c.PROMPT_MANIFEST_PATH)
        == manifest["hashes"]["prompt_manifest_file_sha256"],
        **{f"historical_{tag}_raw_scores_unchanged": provenance.sha256_file(
            root / xc.HISTORICAL_RAW_SCORES[tag]) == xc.HISTORICAL_RAW_SCORES_SHA256[tag]
           for tag in xc.HISTORICAL_TAGS},
        "results_72b_matches_run_record": provenance.sha256_file(root / xc.RESULTS_PARQUET_PATH)
        == run["raw_scores_sha256"],
    }

    c = run["completeness"]
    report["completeness"] = {
        **c,
        "planned_is_2916": c["planned"] == xc.N_ROWS,
        "completed_is_2916": c["completed"] == xc.N_ROWS and len(raw72) == xc.N_ROWS,
        "missing_is_0": c["missing"] == 0,
        "failed_is_0": c["failed"] == 0,
        "duplicates_is_0": c["duplicates"] == 0 and raw72["prompt_id"].is_unique,
    }

    sources = {**xc.HISTORICAL_RAW_SCORES, xc.TAG_72B: xc.RESULTS_PARQUET_PATH}
    report["independent_recomputation"] = {}
    for tag, source in sources.items():
        raw = pd.read_parquet(root / source)
        mine = primary[primary["model_tag"] == tag]
        checks = compare(mine, independent_table(raw, dataset))
        checks["truth_and_j_star_match_s3"] = bool(
            (mine.set_index("artifact_id")["true_first_fail_index"].sort_index()
             == dataset.drop_duplicates("artifact_id").set_index("artifact_id")[
                 "true_first_fail_index"].sort_index()).all())
        report["independent_recomputation"][tag] = {
            "source": source, "checks": checks,
            "status": "PASS" if all(checks.values()) else "FAIL"}

    # Headline counts recomputed from the independent tables.
    indep72 = independent_table(raw72, dataset)
    nt = indep72[indep72["nontrivial"]]
    report["headline_counts_independent"] = {
        "tr_reachable": int(nt["translation_reachable"].sum()),
        "fs_recoverable": int(nt["full_sequence_recovered"].sum()),
        "n_nontrivial": int(len(nt)),
        "correct": int(indep72["n_correct"].sum()),
        "matches_summary": int(nt["translation_reachable"].sum())
        == summary["models"][xc.TAG_72B]["raw_counts"]["tr_reachable"]
        and int(nt["full_sequence_recovered"].sum())
        == summary["models"][xc.TAG_72B]["raw_counts"]["fs_recoverable"]
        and int(indep72["n_correct"].sum())
        == summary["models"][xc.TAG_72B]["raw_counts"]["correct_conditions"],
    }

    report["historical_reproduction"] = summary["historical_reproduction"]["status"]
    report["row_integrity_72b"] = summary["row_integrity_72b"]
    report["ab_semantics_unchanged"] = {
        "label_tokenization": run["label_tokenization"],
        "identical_to_preflight": run["label_tokenization"]
        == json.loads((root / xc.PREFLIGHT_PATH).read_text(encoding="utf-8"))["model_72b"]["label_tokenization"],
    }
    fingerprint = json.loads((root / xc.FROZEN_FINGERPRINT_PATH).read_text(encoding="utf-8"))
    report["frozen_record"] = qx.verify_frozen_fingerprint(fingerprint, root)

    statuses = [
        all(report["preregistration"][k] for k in report["preregistration"]
            if k not in ("frozen_at", "amendments", "pinned_code_source")),
        report["panel"]["status"] == "PASS",
        all(report["dataset"].values()),
        all(v for k, v in report["completeness"].items() if k.endswith(("_2916", "_0"))),
        all(r["status"] == "PASS" for r in report["independent_recomputation"].values()),
        report["headline_counts_independent"]["matches_summary"],
        report["historical_reproduction"] == "PASS",
        report["row_integrity_72b"]["status"] == "PASS",
        report["ab_semantics_unchanged"]["identical_to_preflight"],
        report["frozen_record"]["status"] == "PASS",
    ]
    report["status"] = "PASS" if all(statuses) else "FAIL"
    provenance.write_json(root / xc.INTEGRITY_REPORT_PATH, report)

    targets = sorted(p for p in (root / xc.ARTIFACT_DIR).rglob("*")
                     if p.is_file() and p.name != Path(xc.CHECKSUMS_PATH).name)
    targets += [root / t for t in xc.TEX_PATHS]
    lines = [f"{provenance.sha256_file(p)}  {p.relative_to(root).as_posix()}"
             for p in targets if p.is_file()]
    (root / xc.CHECKSUMS_PATH).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    print(f"INTEGRITY STATUS: {report['status']}")
    for tag, block in report["independent_recomputation"].items():
        print(f"  independent recomputation {tag}: {block['status']}")
    print(f"  frozen record: {report['frozen_record']['status']} "
          f"({report['frozen_record']['n_recorded']} files)")
    print(f"  wrote {xc.INTEGRITY_REPORT_PATH} and {xc.CHECKSUMS_PATH} ({len(lines)} files)")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
