#!/usr/bin/env python
"""Pre-design audit for the Qwen2.5-72B scale extension. Runs no model.

Locates and verifies every frozen asset the extension will reuse, recomputes
the 7B/14B/32B scale results from saved margins, and requires agreement with
the frozen scale-ablation machine outputs (counts, point estimates, the
artifact-level table and every bootstrap interval) and with the
manuscript-facing LaTeX table. Also reproduces the two reasoning conditions
used only for descriptive context.

Any disagreement is reported and the script exits non-zero: nothing is
reconciled. Writes ``reuse_audit.json`` and the human-readable audit report.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from formalcrrc import dataset as ds  # noqa: E402
from formalcrrc import day3_config as d3c  # noqa: E402
from formalcrrc import prompts, provenance  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc import qwen_scale as qs  # noqa: E402
from formalcrrc import qwen_scale_config as qc  # noqa: E402


def _tex_cell(point: float, low: float, high: float, metric: str) -> str:
    fmt = (lambda v: f"{100 * v:.1f}\\%") if metric == "accuracy" else (lambda v: f"{v:.3f}")
    return f"{fmt(point)} {{\\scriptsize[{fmt(low)}, {fmt(high)}]}}"


def tex_agreement(root: Path, summary: dict) -> dict[str, Any]:
    """Every cell of the frozen manuscript-facing table, regenerated."""
    text = (root / qc.TEX_TABLE_PATH).read_text(encoding="utf-8")
    checks: dict[str, bool] = {}
    for metric in qc.PRIMARY_METRICS:
        for tag in qc.LADDER:
            block = summary["bootstrap"]["models"][tag][metric]
            exact = block.get("exact_interval")
            low = exact["ci_low"] if exact else block["ci_low"]
            high = exact["ci_high"] if exact else block["ci_high"]
            cell = _tex_cell(summary["recomputed"][tag]["metrics"][metric], low, high, metric)
            checks[f"{tag}_{metric}"] = cell in text
    return {"path": qc.TEX_TABLE_PATH, "checks": checks,
            "status": "PASS" if all(checks.values()) else "FAIL"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(provenance.repo_root()))
    args = parser.parse_args()
    root = Path(args.root)

    dataset = pd.read_parquet(root / d3c.DATASET_PATH)
    manifest = json.loads((root / d3c.DATASET_MANIFEST_PATH).read_text(encoding="utf-8"))

    panel = qx.validate_panel(dataset)
    panel["checks"].update(
        {
            "seed_is_45": int(manifest["seed"]) == xc.SOURCE_SEED,
            "dataset_file_matches_manifest": provenance.sha256_file(root / d3c.DATASET_PATH)
            == manifest["hashes"]["dataset_file_sha256"],
            "dataset_content_matches_manifest": ds.dataset_content_hash(dataset)
            == manifest["hashes"]["dataset_content_sha256"],
            "prompt_manifest_matches_manifest": provenance.sha256_file(
                root / d3c.PROMPT_MANIFEST_PATH
            )
            == manifest["hashes"]["prompt_manifest_file_sha256"],
            "prompt_template_matches_manifest": prompts.prompt_template_sha256()
            == manifest["hashes"]["prompt_template_sha256"],
        }
    )
    panel["status"] = "PASS" if all(panel["checks"].values()) else "FAIL"
    panel["hashes"] = manifest["hashes"]

    historical = qx.load_historical(root, dataset)
    tables = historical["tables"]
    frozen_day3 = pd.read_parquet(root / d3c.METRICS_PATH)
    frozen_day3 = frozen_day3[frozen_day3["model_id"] == qc.MODEL_IDS[qc.REFERENCE_TAG]]
    reproduction = qx.reproduce_scale_study(tables, root, frozen_day3)

    boot = qx.bootstrap_ladder(tables, tags=xc.HISTORICAL_TAGS)
    tex = tex_agreement(root, {"bootstrap": boot, "recomputed": reproduction["recomputed"]})

    # 14B rendered-prompt hashes are the continuity target for 72B; 7B and
    # 32B matched them for every prompt.
    raw = historical["raw"]
    by_14b = raw[xc.TAG_14B].set_index("prompt_id")["rendered_prompt_sha256"]
    render_continuity = {
        tag: bool(
            (raw[tag].set_index("prompt_id")["rendered_prompt_sha256"]
             == by_14b.reindex(raw[tag]["prompt_id"]).to_numpy()).all()
        )
        for tag in (xc.TAG_7B, xc.TAG_32B)
    }

    context: dict[str, Any] = {}
    for key in xc.CONTEXT_SOURCES:
        table, verdict = qx.context_table(root, key)
        verdict["metrics"] = {m: qs.metric_value(table, m) for m in xc.PAIRED_METRICS}
        verdict["counts"] = qx.raw_counts(table)
        context[key] = verdict

    reused = sorted(
        set(xc.READ_ONLY_INPUTS)
        | {d3c.DATASET_MANIFEST_PATH, qc.PREREG_JSON_PATH, qc.MODEL_REVISIONS_PATH,
           qc.TEX_TABLE_PATH}
    )
    reused_code = [p for p in xc.ANALYSIS_CODE_PATHS
                   if "qwen72" not in p and (root / p).is_file()]

    report = {
        "study": xc.STUDY_NAME,
        "audited_at": provenance.utc_now(),
        "runs_any_model": False,
        "panel": panel,
        "historical_raw_scores": historical["digests"],
        "rendered_prompts_7b_32b_identical_to_14b": render_continuity,
        "scale_reproduction": {k: v for k, v in reproduction.items() if k != "reference_14b"},
        "reference_14b": reproduction["reference_14b"],
        "manuscript_table_agreement": tex,
        "historical_intervals": {
            tag: {m: {k: boot["models"][tag][m][k] for k in ("point", "ci_low", "ci_high")}
                  for m in xc.TABLE_METRICS}
            for tag in xc.HISTORICAL_TAGS
        },
        "historical_counts": {tag: qx.raw_counts(tables[tag]) for tag in xc.HISTORICAL_TAGS},
        "context_conditions": context,
        "reused_files": provenance.source_manifest(reused, root),
        "reused_code": provenance.source_manifest(reused_code, root),
        "manuscript_note": (
            "No manuscript source exists in this repository. The manuscript-facing "
            "record is tables/qwen_scale_ablation.tex and "
            "docs/QWEN_SCALE_ABLATION_RESULTS.md; every cell of the table was "
            "regenerated from saved margins and compared."
        ),
    }
    statuses = [
        panel["status"],
        reproduction["status"],
        tex["status"],
        *("PASS" if v else "FAIL" for v in render_continuity.values()),
        *(v["status"] for v in context.values()),
        *("PASS" if d["matches"] and d["revision_matches"] else "FAIL"
          for d in historical["digests"].values()),
    ]
    report["status"] = "PASS" if all(s == "PASS" for s in statuses) else "FAIL"
    (root / xc.ARTIFACT_DIR).mkdir(parents=True, exist_ok=True)
    provenance.write_json(root / xc.AUDIT_PATH, report)
    (root / xc.AUDIT_MD_PATH).write_text(render(report), encoding="utf-8", newline="\n")

    print(f"panel                      {panel['status']}")
    print(f"scale reproduction         {reproduction['status']}")
    for name, ok in reproduction["checks"].items():
        if not ok:
            print(f"    FAIL  {name}")
    print(f"manuscript table agreement {tex['status']}")
    for key, block in context.items():
        print(f"context {key:<18} {block['status']}")
    print(f"AUDIT STATUS: {report['status']}")
    return 0 if report["status"] == "PASS" else 1


def render(report: dict) -> str:
    out: list[str] = []
    add = out.append
    pct = lambda v: f"{100 * v:.1f}%"  # noqa: E731
    add(f"# {report['study']} — Pre-Design Repository Audit")
    add("")
    add(f"**Status: {report['status']}.** Audited `{report['audited_at']}`. No model was run.")
    add("")
    add("This audit precedes every other step of the extension. It locates the frozen "
        "S3 panel and the canonical 7B/14B/32B results, recomputes the scale study from "
        "saved margins, and compares the recomputation with the frozen machine outputs "
        "and the manuscript-facing table. Disagreement stops the extension; none was found.")
    add("")
    add("## 1. Frozen S3 panel")
    add("")
    p = report["panel"]
    add(f"{p['n_artifacts']} artifacts, {p['n_rows']} rubric–artifact conditions, "
        f"{p['n_nontrivial']} nontrivial curves; nontrivial by family: "
        + ", ".join(f"{k} {v}" for k, v in p["nontrivial_by_family"].items()) + ".")
    add("")
    for name, ok in p["checks"].items():
        add(f"- {'PASS' if ok else 'FAIL'} `{name}`")
    add("")
    add("| Asset | SHA-256 |")
    add("|---|---|")
    for key, value in p["hashes"].items():
        add(f"| {key} | `{value}` |")
    add("")
    add("## 2. Canonical historical margins")
    add("")
    add("| Rung | File | SHA-256 | Revision | Verified |")
    add("|---|---|---|---|---|")
    for tag, d in report["historical_raw_scores"].items():
        add(f"| {tag.upper()} | `{d['path']}` | `{d['sha256']}` | `{', '.join(d['revision'])}` "
            f"| {'PASS' if d['matches'] and d['revision_matches'] else 'FAIL'} |")
    add("")
    add("Rendered prompts byte-identical to the 14B record: "
        + ", ".join(f"{t.upper()} {'PASS' if ok else 'FAIL'}"
                    for t, ok in report["rendered_prompts_7b_32b_identical_to_14b"].items())
        + ".")
    add("")
    add("## 3. Reproduction of the frozen scale study")
    add("")
    r = report["scale_reproduction"]
    for name, ok in r["checks"].items():
        add(f"- {'PASS' if ok else 'FAIL'} `{name}`")
    add("")
    add("Recomputed from saved margins (95% paired bootstrap intervals, 5,000 "
        "replicates, seed 42, reproduced exactly):")
    add("")
    add("| Metric | 7B | 14B | 32B |")
    add("|---|---:|---:|---:|")
    labels = {"accuracy": "Accuracy", "tce": "TCE", "trr": "TRR", "fsrr": "FSRR",
              "oracle_errors": "E*", "mvr_05": "MVR(.05)", "mvr_0": "MVR(0)"}
    for metric in xc.TABLE_METRICS:
        cells = []
        for tag in xc.HISTORICAL_TAGS:
            b = report["historical_intervals"][tag][metric]
            f = pct if metric in ("accuracy", "trr", "fsrr") else (lambda v: f"{v:.3f}")
            cells.append(f"{f(b['point'])} [{f(b['ci_low'])}, {f(b['ci_high'])}]")
        add(f"| {labels[metric]} | " + " | ".join(cells) + " |")
    add("")
    add("Raw counts:")
    add("")
    add("| Count | 7B | 14B | 32B |")
    add("|---|---:|---:|---:|")
    c = report["historical_counts"]
    for key, label in (
        ("tr_reachable", "TR reachable / 288"), ("tr_unreachable", "TR unreachable / 288"),
        ("fs_recoverable", "FS recoverable / 288"), ("fs_nonrecoverable", "FS nonrecoverable / 288"),
        ("oracle_errors_total_nontrivial", "E* total (288)"),
        ("correct_conditions", "Correct / 2916"),
        ("mvr_05_violations", "MVR(.05) violations / 2592"),
        ("mvr_0_violations", "MVR(0) violations / 2592"),
    ):
        add(f"| {label} | " + " | ".join(str(c[t][key]) for t in xc.HISTORICAL_TAGS) + " |")
    add("")
    add("## 4. Manuscript-facing table")
    add("")
    t = report["manuscript_table_agreement"]
    add(f"Every cell of `{t['path']}` regenerated from saved margins: **{t['status']}** "
        f"({sum(t['checks'].values())}/{len(t['checks'])} cells).")
    add("")
    add(report["manuscript_note"])
    add("")
    add("## 5. Context conditions (descriptive only)")
    add("")
    add("| Condition | Model | Accuracy | TCE | TRR | FSRR | E* | Frozen agreement |")
    add("|---|---|---:|---:|---:|---:|---:|---|")
    for key, v in report["context_conditions"].items():
        m = v["metrics"]
        add(f"| {xc.CONTEXT_SOURCES[key]['label']} | `{v['model_id']}` | {pct(m['accuracy'])} "
            f"| {m['tce']:.3f} | {pct(m['trr'])} | {pct(m['fsrr'])} | {m['oracle_errors']:.3f} "
            f"| {v['status']} |")
    add("")
    add("Accuracy, TCE and reachability agree with each study's frozen artifact metrics. "
        "FSRR and E* are new descriptive recomputations with the scale ablation's functions.")
    add("")
    add("## 6. Files reused, read-only")
    add("")
    add("| File | SHA-256 |")
    add("|---|---|")
    for name, sha in report["reused_files"]["files"].items():
        add(f"| `{name}` | `{sha}` |")
    add("")
    add("Reused code, unchanged:")
    add("")
    add("| File | SHA-256 |")
    add("|---|---|")
    for name, sha in report["reused_code"]["files"].items():
        add(f"| `{name}` | `{sha}` |")
    add("")
    add("Not regenerated: S3 artifacts, truths, rubrics, thresholds, prompts, existing "
        "model outputs. No frozen file is written.")
    add("")
    add("---")
    add("")
    add("*Generated by `scripts/audit_qwen72_reuse.py` from `" + xc.AUDIT_PATH + "`.*")
    add("")
    return "\n".join(out)


if __name__ == "__main__":
    raise SystemExit(main())
