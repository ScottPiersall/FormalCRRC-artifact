#!/usr/bin/env python
"""Frozen analysis for the Qwen2.5-72B same-family scale extension.

Runs once, after all 2,916 72B conditions are complete. Refuses to start unless
the preregistration verifies, every pinned source file is unchanged, the 72B
result file is complete and matches its run record, and the frozen 7B/14B/32B
scale results reproduce exactly from their saved margins. There is no partial
mode.

The historical columns are always recomputed from frozen margins and checked
against the frozen scale-ablation outputs; no historical number is typed in.
Only the two preregistered McNemar tests are computed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from formalcrrc import day3_config as d3c  # noqa: E402
from formalcrrc import provenance  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc import qwen_scale as qs  # noqa: E402
from formalcrrc import qwen_scale_config as qc  # noqa: E402
from formalcrrc.config import FAMILIES  # noqa: E402

LABELS = {
    "accuracy": "Accuracy",
    "tce": "TCE",
    "trr": "TRR",
    "fsrr": "FSRR",
    "oracle_errors": "E*",
    "mvr_05": "MVR(.05)",
    "mvr_0": "MVR(0)",
}
TEX_LABELS = {
    "accuracy": "Accuracy $\\uparrow$",
    "tce": "TCE $\\downarrow$",
    "trr": "TRR $\\uparrow$",
    "fsrr": "FSRR $\\uparrow$",
    "oracle_errors": "$E^{*}$ $\\downarrow$",
    "mvr_05": "MVR ($\\delta=.05$) $\\downarrow$",
    "mvr_0": "MVR ($\\delta=0$) $\\downarrow$",
}
FAMILY_NAMES = {
    "coverage": "Coverage",
    "max_violation": "Maximum violations",
    "numeric_tolerance": "Numeric tolerance",
}
PERCENT_METRICS = ("accuracy", "trr", "fsrr")


def gate(root: Path) -> tuple[dict, dict]:
    problems: list[str] = []
    prereg_path, sha_path = root / xc.PREREG_JSON_PATH, root / xc.PREREG_SHA_PATH
    if not (prereg_path.is_file() and sha_path.is_file()):
        print("GATE FAIL: the preregistration is not frozen", flush=True)
        raise SystemExit(2)
    if not provenance.verify_checksum_file(prereg_path, sha_path):
        problems.append("the preregistration checksum does not match")
    prereg = json.loads(prereg_path.read_text(encoding="utf-8"))
    try:
        in_force = qx.effective_code_manifest(root)
        for relative in qx.changed_pinned_files(root):
            problems.append(f"{relative} differs from the {in_force['source']} manifest")
    except ValueError as error:
        problems.append(str(error))
    if not provenance.verify_checksum_file(
        root / xc.MODEL_REVISION_PATH, root / xc.MODEL_REVISION_SHA_PATH
    ):
        problems.append("model_revision.json does not match its checksum")
    for label, path in (("model_revision", xc.MODEL_REVISION_PATH),
                        ("preflight", xc.PREFLIGHT_PATH),
                        ("environment", xc.ENVIRONMENT_PATH)):
        if provenance.sha256_file(root / path) != prereg["frozen_inputs"][label]:
            problems.append(f"{path} differs from the digest the preregistration recorded")
    run: dict = {}
    if not (root / xc.RESULTS_PARQUET_PATH).is_file():
        problems.append(f"{xc.RESULTS_PARQUET_PATH} is missing; the 72B run is not complete")
    else:
        run = json.loads((root / xc.RUN_RECORD_PATH).read_text(encoding="utf-8"))
        if run.get("status") != "COMPLETE":
            problems.append(f"72B run status is {run.get('status')!r}")
        if provenance.sha256_file(root / xc.RESULTS_PARQUET_PATH) != run.get("raw_scores_sha256"):
            problems.append("72B result file does not match its run record")
        if run.get("revision") != prereg["model"]["revision"]:
            problems.append("72B was run at a revision other than the frozen one")
    if problems:
        for problem in problems:
            print(f"GATE FAIL: {problem}", flush=True)
        raise SystemExit(2)
    return prereg, run


def row_integrity(raw: pd.DataFrame, dataset: pd.DataFrame, frozen_14b: pd.DataFrame,
                  raw_32b: pd.DataFrame, revision: str) -> dict:
    """The scale ablation's row checks plus the extension's own."""
    from analyze_qwen_scale import row_integrity as scale_row_integrity

    verdict = scale_row_integrity(xc.TAG_72B, raw, dataset, frozen_14b)
    checks = dict(verdict["checks"])
    ordered = raw.sort_values(["artifact_id", "strictness_index"])
    ordered_32 = raw_32b.sort_values(["artifact_id", "strictness_index"])
    checks.update(
        {
            "revision_is_frozen_revision": set(raw["revision"]) == {revision},
            "every_row_status_scored": set(raw["status"]) == {"scored"},
            "artifact_ids_identical_to_32b": sorted(set(raw["artifact_id"]))
            == sorted(set(raw_32b["artifact_id"])),
            "threshold_ordering_identical_to_32b": ordered[["artifact_id", "strictness_index", "prompt_id"]]
            .reset_index(drop=True)
            .equals(ordered_32[["artifact_id", "strictness_index", "prompt_id"]].reset_index(drop=True)),
            "324_unique_artifacts": raw["artifact_id"].nunique() == xc.N_ARTIFACTS,
        }
    )
    return {"checks": checks, "status": "PASS" if all(checks.values()) else "FAIL"}


# --------------------------------------------------------------------------
# Formatting
# --------------------------------------------------------------------------


def fmt(value: float, metric: str, tex: bool = False) -> str:
    if metric in PERCENT_METRICS:
        return f"{100 * value:.1f}" + ("\\%" if tex else "%")
    return f"{value:.3f}"


def fmt_delta(value: float, metric: str, tex: bool = False) -> str:
    if metric in PERCENT_METRICS:
        return f"{100 * value:+.1f}" + (" pp" if not tex else "")
    return f"{value:+.3f}"


def interval_of(block: dict) -> tuple[float, float]:
    exact = block.get("exact_interval")
    return (exact["ci_low"], exact["ci_high"]) if exact else (block["ci_low"], block["ci_high"])


# --------------------------------------------------------------------------
# LaTeX
# --------------------------------------------------------------------------


def write_tex_paired(root: Path, summaries: dict, boot: dict, tests: list[dict]) -> None:
    new, ref = xc.PRIMARY_CONTRAST
    by_outcome = {t["outcome"]: t for t in tests}
    lines = [
        "% Generated by scripts/analyze_qwen72.py from",
        f"% {xc.SUMMARY_PATH}. Do not edit by hand.",
        "\\begin{table}[t]",
        "\\centering",
        "\\small",
        "\\caption{Post-submission same-family scale extension: Qwen2.5-72B versus "
        "Qwen2.5-32B on the identical S3 panel under the identical immediate-readout "
        "protocol. Differences are 72B $-$ 32B with paired artifact-clustered bootstrap "
        "95\\% intervals (5{,}000 replicates, stratified by predicate family). TRR, FSRR "
        "and $E^{*}$ are over the 288 nontrivial artifacts; accuracy and TCE over all "
        "324. Differences in accuracy, TRR and FSRR are in percentage points. Exact "
        "McNemar, Holm-adjusted over two tests: TR $p_{\\mathrm{Holm}}="
        + _p_tex(by_outcome["translation_reachable"]["p_holm"])
        + "$, FS $p_{\\mathrm{Holm}}="
        + _p_tex(by_outcome["full_sequence_recovered"]["p_holm"])
        + "$. The 32B column is the frozen historical result.}",
        "\\label{tab:qwen72-vs-32b}",
        "\\begin{tabular}{lccc}",
        "\\toprule",
        " & Qwen2.5-32B & Qwen2.5-72B & $\\Delta$ (72B $-$ 32B) \\\\",
        "\\midrule",
    ]
    for metric in xc.PAIRED_METRICS:
        cells = []
        for tag in (ref, new):
            low, high = interval_of(boot["models"][tag][metric])
            point = summaries[tag]["metrics"][metric]
            cells.append(f"{fmt(point, metric, True)} {{\\scriptsize[{fmt(low, metric, True)}, "
                         f"{fmt(high, metric, True)}]}}")
        d = boot["paired"][f"{new}_minus_{ref}"]["metrics"][metric]
        scale, digits = (100, 1) if metric in PERCENT_METRICS else (1, 3)
        cells.append(f"{d['point'] * scale:+.{digits}f} "
                     f"{{\\scriptsize[{d['ci_low'] * scale:+.{digits}f}, "
                     f"{d['ci_high'] * scale:+.{digits}f}]}}")
        lines.append(f"{TEX_LABELS[metric]} & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    _write(root / xc.TEX_PAIRED_PATH, lines)


def _p_tex(p: float) -> str:
    if p < 1e-4:
        mantissa, exponent = f"{p:.1e}".split("e")
        return f"{mantissa}\\times 10^{{{int(exponent)}}}"
    return f"{p:.4f}"


def write_tex_scale(root: Path, summaries: dict, boot: dict) -> None:
    lines = [
        "% Generated by scripts/analyze_qwen72.py from",
        f"% {xc.SUMMARY_PATH}. Do not edit by hand.",
        "\\begin{table*}[t]",
        "\\centering",
        "\\small",
        "\\caption{Qwen2.5 same-family scale ladder on the identical S3 panel under the "
        "immediate-readout protocol. The 7B, 14B and 32B columns are the frozen historical "
        "results; the 72B column is a prospectively frozen post-submission extension. "
        "Brackets give paired artifact-clustered bootstrap 95\\% intervals (5{,}000 "
        "replicates, stratified by predicate family). TRR, FSRR and $E^{*}$ are over the "
        "288 nontrivial artifacts; the remaining rows over all 324. Descriptive only beyond "
        "the 72B--32B comparison.}",
        "\\label{tab:qwen-scale-7-14-32-72}",
        "\\begin{tabular}{lcccc}",
        "\\toprule",
        " & " + " & ".join(xc.MODEL_SHORT_NAMES[t] for t in xc.LADDER) + " \\\\",
        "\\midrule",
    ]
    for metric in xc.TABLE_METRICS:
        cells = []
        for tag in xc.LADDER:
            low, high = interval_of(boot["models"][tag][metric])
            point = summaries[tag]["metrics"][metric]
            cells.append(f"{fmt(point, metric, True)} {{\\scriptsize[{fmt(low, metric, True)}, "
                         f"{fmt(high, metric, True)}]}}")
        lines.append(f"{TEX_LABELS[metric]} & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}", ""]
    _write(root / xc.TEX_SCALE_PATH, lines)


def write_tex_family(root: Path, families: dict, boot: dict) -> None:
    new, ref = xc.PRIMARY_CONTRAST
    lines = [
        "% Generated by scripts/analyze_qwen72.py from",
        f"% {xc.SUMMARY_PATH}. Do not edit by hand.",
        "\\begin{table*}[t]",
        "\\centering",
        "\\small",
        "\\caption{Predicate-family results across the Qwen2.5 ladder (descriptive). "
        "$\\Delta$ is 72B $-$ 32B with a paired family-restricted bootstrap 95\\% interval; "
        "no family-level test is performed. TRR, FSRR and $E^{*}$ are over the 96 nontrivial "
        "artifacts of each family; accuracy and TCE over its 108 artifacts.}",
        "\\label{tab:qwen72-family}",
        "\\begin{tabular}{llccccc}",
        "\\toprule",
        "Family & Metric & 7B & 14B & 32B & 72B & $\\Delta$ (72B $-$ 32B) \\\\",
        "\\midrule",
    ]
    for f_index, family in enumerate(FAMILIES):
        for m_index, metric in enumerate(xc.FAMILY_METRICS):
            cells = [fmt(families[t][family][metric], metric, True) for t in xc.LADDER]
            d = boot["by_family"][family]["paired"][f"{new}_minus_{ref}"][metric]
            scale, digits = (100, 1) if metric in PERCENT_METRICS else (1, 3)
            cells.append(f"{d['point'] * scale:+.{digits}f} {{\\scriptsize[{d['ci_low'] * scale:+.{digits}f}, "
                         f"{d['ci_high'] * scale:+.{digits}f}]}}")
            name = FAMILY_NAMES[family] if m_index == 0 else ""
            lines.append(f"{name} & {TEX_LABELS[metric]} & " + " & ".join(cells) + " \\\\")
        if f_index < len(FAMILIES) - 1:
            lines.append("\\midrule")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table*}", ""]
    _write(root / xc.TEX_FAMILY_PATH, lines)


def _write(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(provenance.repo_root()))
    args = parser.parse_args()
    root = Path(args.root)
    prereg, run = gate(root)

    dataset = pd.read_parquet(root / d3c.DATASET_PATH)
    panel = qx.validate_panel(dataset)
    if panel["status"] != "PASS":
        print(f"STOP: S3 panel validation failed: {panel['checks']}", flush=True)
        return 2

    historical = qx.load_historical(root, dataset)
    frozen_day3 = pd.read_parquet(root / d3c.METRICS_PATH)
    frozen_day3 = frozen_day3[frozen_day3["model_id"] == qc.MODEL_IDS[qc.REFERENCE_TAG]]
    reproduction = qx.reproduce_scale_study(historical["tables"], root, frozen_day3)
    if reproduction["status"] != "PASS":
        print(f"STOP: historical rungs do not reproduce: "
              f"{ {k: v for k, v in reproduction['checks'].items() if not v} }", flush=True)
        return 2

    raw72 = pd.read_parquet(root / xc.RESULTS_PARQUET_PATH)
    integrity = row_integrity(raw72, dataset, historical["raw"][xc.TAG_14B],
                              historical["raw"][xc.TAG_32B], prereg["model"]["revision"])
    if integrity["status"] != "PASS":
        print(f"STOP: 72B row integrity failed: {integrity['checks']}", flush=True)
        return 2

    joined72 = qs.attach_truth(raw72, dataset)
    tables = {**historical["tables"], xc.TAG_72B: qx.artifact_table(joined72, xc.TAG_72B)}
    summaries = {tag: qs.summarise_model(tables[tag]) for tag in xc.LADDER}
    families = {tag: qx.family_summary(tables[tag]) for tag in xc.LADDER}
    counts = {tag: qx.raw_counts(tables[tag]) for tag in xc.LADDER}
    boot = qx.bootstrap_ladder(tables)
    tests = qx.mcnemar_72_vs_32(tables)
    flags = qx.flags(summaries, boot)

    # The extended bootstrap must still reproduce every frozen historical interval.
    frozen_summary = json.loads((root / xc.SCALE_SUMMARY_PATH).read_text(encoding="utf-8"))
    historical_intervals_stable = all(
        boot["models"][t][m]["ci_low"] == frozen_summary["bootstrap"]["models"][t][m]["ci_low"]
        and boot["models"][t][m]["ci_high"] == frozen_summary["bootstrap"]["models"][t][m]["ci_high"]
        for t in xc.HISTORICAL_TAGS for m in xc.TABLE_METRICS
    )
    if not historical_intervals_stable:
        print("STOP: the four-rung plan does not reproduce the frozen historical intervals", flush=True)
        return 2

    trends = {
        metric: {
            "values": {t: summaries[t]["metrics"][metric] for t in xc.LADDER},
            "label": qx.trend_label([summaries[t]["metrics"][metric] for t in xc.LADDER],
                                    metric in xc.HIGHER_IS_BETTER),
        }
        for metric in xc.TABLE_METRICS
    }

    mv = {tag: families[tag]["max_violation"]["trr"] for tag in xc.LADDER}
    max_violation_question = {
        "question": "Does 72B resolve the max_violation recoverability deficit (32B TRR below 7B)?",
        "trr": mv,
        "historical_deficit_present": mv[xc.TAG_32B] < mv[xc.TAG_7B],
        "72b_exceeds_7b": mv[xc.TAG_72B] > mv[xc.TAG_7B],
        "72b_exceeds_32b": mv[xc.TAG_72B] > mv[xc.TAG_32B],
        "delta_72b_minus_32b": boot["by_family"]["max_violation"]["paired"][
            f"{xc.TAG_72B}_minus_{xc.TAG_32B}"]["trr"],
        "note": "Descriptive only; no family-level test was preregistered.",
    }

    context_rows: dict[str, Any] = {}
    for key in xc.CONTEXT_SOURCES:
        table, verdict = qx.context_table(root, key)
        if verdict["status"] != "PASS":
            print(f"STOP: context condition {key} does not reproduce: {verdict['checks']}", flush=True)
            return 2
        context_rows[key] = {**verdict,
                             "metrics": {m: qs.metric_value(table, m) for m in xc.PAIRED_METRICS},
                             "counts": qx.raw_counts(table)}

    out = root / xc.ARTIFACT_DIR

    # ---- per-condition results with truth ---------------------------------
    per_condition = joined72.sort_values("order_index").copy()
    per_condition["verdict_met"] = per_condition["margin"] >= 0.0
    per_condition["correct"] = per_condition["verdict_met"].astype(int) == per_condition["formal_truth"].astype(int)
    per_condition = per_condition.rename(columns={"raw_score_met": "score_A_met",
                                                  "raw_score_not_met": "score_B_not_met"})
    per_condition[[
        "order_index", "prompt_id", "artifact_id", "family", "latent_level", "strictness_index",
        "formal_truth", "true_first_fail_index", "model_id", "revision", "rendered_prompt_sha256",
        "n_prompt_tokens", "score_A_met", "score_B_not_met", "margin", "p_met", "verdict_met",
        "correct", "scoring_method", "status", "invocation", "slurm_job_id",
    ]].to_csv(root / xc.RESULTS_CSV_PATH, index=False, lineterminator="\n", float_format="%.10g")

    pd.concat([tables[t] for t in xc.LADDER], ignore_index=True).to_csv(
        root / xc.ARTIFACT_METRICS_PATH, index=False, lineterminator="\n")

    # ---- paired 72B vs 32B --------------------------------------------------
    new, ref = xc.PRIMARY_CONTRAST
    paired_rows = []
    for metric in xc.PAIRED_METRICS + ("mvr_05", "mvr_0"):
        d = boot["paired"][f"{new}_minus_{ref}"]["metrics"][metric]
        paired_rows.append({
            "metric": metric,
            "role": "primary" if metric == xc.PRIMARY_ENDPOINT
            else "supporting" if metric in xc.SUPPORTING_ENDPOINTS else "descriptive",
            "population": xc.METRIC_POPULATION[metric],
            "value_32b": summaries[ref]["metrics"][metric],
            "value_72b": summaries[new]["metrics"][metric],
            "delta_72b_minus_32b": d["point"],
            "ci_low": d["ci_low"],
            "ci_high": d["ci_high"],
            "excludes_zero": d["excludes_zero"],
            "count_32b": "/".join(map(str, summaries[ref]["counts"].get(metric, ["", ""]))),
            "count_72b": "/".join(map(str, summaries[new]["counts"].get(metric, ["", ""]))),
        })
    for name, block in boot["paired"].items():
        if block["kind"] != "descriptive":
            continue
        for metric in xc.PAIRED_METRICS:
            d = block["metrics"][metric]
            paired_rows.append({
                "metric": metric, "role": f"descriptive contrast {name}",
                "population": xc.METRIC_POPULATION[metric],
                "value_32b": None, "value_72b": summaries[new]["metrics"][metric],
                "delta_72b_minus_32b": None, "ci_low": d["ci_low"], "ci_high": d["ci_high"],
                "excludes_zero": d["excludes_zero"], "count_32b": "", "count_72b": "",
                "contrast": name, "delta": d["point"],
            })
    pd.DataFrame(paired_rows).to_csv(root / xc.PAIRED_PATH, index=False, lineterminator="\n")

    # ---- extended scale table -----------------------------------------------
    ext_rows = []
    for metric in xc.TABLE_METRICS:
        row: dict[str, Any] = {"metric": metric, "label": LABELS[metric],
                               "population": xc.METRIC_POPULATION[metric],
                               "trend_4_rungs": trends[metric]["label"]}
        for tag in xc.LADDER:
            low, high = interval_of(boot["models"][tag][metric])
            row[tag] = summaries[tag]["metrics"][metric]
            row[f"{tag}_ci_low"], row[f"{tag}_ci_high"] = low, high
            c = summaries[tag]["counts"].get(metric)
            row[f"{tag}_count"] = f"{c[0]}/{c[1]}" if c else ""
            row[f"{tag}_source"] = (xc.HISTORICAL_RAW_SCORES[tag] if tag in xc.HISTORICAL_TAGS
                                    else xc.RESULTS_PARQUET_PATH)
        ext_rows.append(row)
    pd.DataFrame(ext_rows).to_csv(root / xc.EXTENDED_RESULTS_PATH, index=False, lineterminator="\n")

    # ---- family -------------------------------------------------------------
    fam_rows = []
    for family in FAMILIES:
        for metric in xc.FAMILY_METRICS:
            row = {"family": family, "metric": metric}
            for tag in xc.LADDER:
                block = boot["by_family"][family]["models"][tag][metric]
                row[tag] = families[tag][family][metric]
                row[f"{tag}_ci_low"], row[f"{tag}_ci_high"] = block["ci_low"], block["ci_high"]
                c = families[tag][family]["counts"][metric]
                row[f"{tag}_count"] = f"{c[0]}/{c[1]}"
            d = boot["by_family"][family]["paired"][f"{new}_minus_{ref}"][metric]
            row.update({"delta_72b_minus_32b": d["point"], "delta_ci_low": d["ci_low"],
                        "delta_ci_high": d["ci_high"],
                        "trend_4_rungs": qx.trend_label(
                            [families[t][family][metric] for t in xc.LADDER],
                            metric in xc.HIGHER_IS_BETTER)})
            fam_rows.append(row)
    pd.DataFrame(fam_rows).to_csv(root / xc.FAMILY_RESULTS_PATH, index=False, lineterminator="\n")

    # ---- descriptive cross-condition context --------------------------------
    ctx_rows = []
    for tag in (xc.TAG_32B, xc.TAG_72B):
        ctx_rows.append({"condition": f"{xc.MODEL_SHORT_NAMES[tag]} immediate",
                         "model_id": xc.MODEL_IDS[tag],
                         "protocol": "immediate next-token A/B readout",
                         **{m: summaries[tag]["metrics"][m] for m in xc.PAIRED_METRICS},
                         "tr_unreachable": counts[tag]["tr_unreachable"],
                         "source": xc.HISTORICAL_RAW_SCORES.get(tag, xc.RESULTS_PARQUET_PATH)})
    for key, block in context_rows.items():
        ctx_rows.append({"condition": xc.CONTEXT_SOURCES[key]["label"],
                         "model_id": block["model_id"],
                         "protocol": xc.CONTEXT_SOURCES[key]["protocol"],
                         **block["metrics"],
                         "tr_unreachable": block["counts"]["tr_unreachable"],
                         "source": block["source"]})
    pd.DataFrame(ctx_rows).to_csv(root / xc.CONTEXT_RESULTS_PATH, index=False, lineterminator="\n")

    # ---- identities ---------------------------------------------------------
    identities = {
        tag: {
            "fsr_iff_zero_oracle_errors_on_nontrivial": bool(
                (t.loc[t["nontrivial"], "full_sequence_recovered"].astype(bool)
                 == (t.loc[t["nontrivial"], "oracle_min_errors"] == 0)).all()),
            "full_sequence_recovery_implies_reachability": bool(
                (~t.loc[t["nontrivial"], "full_sequence_recovered"].astype(bool)
                 | t.loc[t["nontrivial"], "translation_reachable"].astype(bool)).all()),
            "otce_le_tce": bool((t["otce"] <= t["tce"]).all()),
        }
        for tag, t in tables.items()
    }

    # ---- run manifest -------------------------------------------------------
    preflight = json.loads((root / xc.PREFLIGHT_PATH).read_text(encoding="utf-8"))
    receipts = [json.loads(l) for l in
                (root / xc.RECEIPTS_PATH).read_text(encoding="utf-8").splitlines() if l.strip()]
    provenance.write_json(root / xc.RUN_MANIFEST_PATH, {
        "study": xc.STUDY_NAME,
        "created_at": provenance.utc_now(),
        "preregistration_sha256": (root / xc.PREREG_SHA_PATH).read_text(encoding="utf-8").split()[0],
        "model_revision_sha256": provenance.sha256_file(root / xc.MODEL_REVISION_PATH),
        "pinned_code": qx.effective_code_manifest(root),
        "provenance_only_code": provenance.source_manifest(xc.PROVENANCE_ONLY_CODE_PATHS, root),
        "run_72b": {k: run[k] for k in (
            "model_id", "revision", "tokenizer_revision", "status", "dtype", "quantization",
            "batch_size", "scoring_method", "label_tokenization", "chat_template_sha256",
            "hardware", "load_seconds", "scoring_seconds", "total_seconds", "gpu_hours",
            "peak_gpu_memory_gib", "invocations", "retried", "slurm", "environment",
            "raw_scores_sha256", "failures", "completeness")},
        "receipts": receipts,
        "preflight": {"status": preflight["status"], "node": preflight.get("hardware"),
                      "sha256": provenance.sha256_file(root / xc.PREFLIGHT_PATH)},
        "row_integrity_72b": integrity,
        "historical": historical["digests"],
    })

    # ---- summary ------------------------------------------------------------
    provenance.write_json(root / xc.SUMMARY_PATH, {
        "study": xc.STUDY_NAME,
        "study_type": xc.STUDY_TYPE,
        "created_at": provenance.utc_now(),
        "analysis_run": "single frozen run",
        "preregistration_sha256": (root / xc.PREREG_SHA_PATH).read_text(encoding="utf-8").split()[0],
        "preregistration_frozen_at": prereg["frozen_at"],
        "amendments": len(qx.load_amendments(root)),
        "panel": panel,
        "historical_reproduction": {k: v for k, v in reproduction.items() if k != "reference_14b"},
        "historical_intervals_stable_under_four_rung_plan": historical_intervals_stable,
        "models": {
            tag: {"model_id": xc.MODEL_IDS[tag], "short_name": xc.MODEL_SHORT_NAMES[tag],
                  "revision": xc.HISTORICAL_REVISIONS.get(tag, prereg["model"]["revision"]),
                  "role": "new" if tag == xc.TAG_72B else "historical",
                  **summaries[tag], "raw_counts": counts[tag], "by_family": families[tag],
                  "identities": identities[tag]}
            for tag in xc.LADDER
        },
        "row_integrity_72b": integrity,
        "bootstrap": boot,
        "mcnemar": {"family": xc.MCNEMAR_FAMILY, "tests": tests},
        "trends": trends,
        "interpretation": flags,
        "max_violation_question": max_violation_question,
        "context": context_rows,
        "run": {k: run[k] for k in ("load_seconds", "scoring_seconds", "total_seconds",
                                    "gpu_hours", "peak_gpu_memory_gib", "completeness",
                                    "invocations", "retried", "slurm", "hardware")},
    })

    write_tex_paired(root, summaries, boot, tests)
    write_tex_scale(root, summaries, boot)
    write_tex_family(root, families, boot)
    print("ANALYSIS COMPLETE", flush=True)
    print(f"wrote {out.relative_to(root).as_posix()}/ and {', '.join(xc.TEX_PATHS)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
