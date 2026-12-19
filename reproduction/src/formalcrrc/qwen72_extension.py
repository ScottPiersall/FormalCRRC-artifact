"""Metrics, paired uncertainty and flags for the Qwen2.5-72B scale extension.

Nothing here defines a new metric. Every artifact-level quantity -- accuracy,
TCE, TRR, FSRR, E*, MVR, OTCE, RC, Brier -- comes from
``formalcrrc.qwen_scale.artifact_table``, the frozen scale ablation's
implementation, called unchanged. The McNemar test, the Holm adjustment and the
paired bootstrap are likewise the scale ablation's and the protocol ablation's
own functions. What this module adds is the wiring for a fourth rung: loading
the frozen historical margins, proving the frozen scale results reproduce, a
four-rung paired bootstrap on the scale ablation's plan, the two-test McNemar
family, the R1-R3 flags, and the multi-GPU loader.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd

from formalcrrc import provenance, scoring
from formalcrrc import qwen72_extension_config as xc
from formalcrrc import qwen_scale as qs
from formalcrrc import qwen_scale_config as qc
from formalcrrc import rts_ablation_bootstrap as rb
from formalcrrc.config import FAMILIES, MODEL_DTYPE, N_STRICTNESS
from formalcrrc.rts_ablation import clopper_pearson

# --------------------------------------------------------------------------
# Artifact-level tables
# --------------------------------------------------------------------------


def artifact_table(scores: pd.DataFrame, tag: str, model_id: str | None = None) -> pd.DataFrame:
    """The scale ablation's artifact table for any rung or context condition.

    ``qwen_scale.artifact_table`` reads ``MODEL_IDS[tag]`` only to fill the
    ``model_id`` label column, and its ladder has no 72B entry. It is called
    under a historical tag and the two label columns are then overwritten; no
    computed column depends on the tag.
    """
    proxy = tag if tag in qc.MODEL_IDS else qc.TAG_32B
    table = qs.artifact_table(scores, proxy)
    table["model_tag"] = tag
    table["model_id"] = model_id if model_id is not None else xc.MODEL_IDS[tag]
    return table


def validate_panel(dataset: pd.DataFrame) -> dict[str, Any]:
    """The scale ablation's panel assertions plus 96 nontrivial per family."""
    verdict = qs.validate_panel(dataset)
    per = dataset.drop_duplicates("artifact_id")
    nontrivial = per[per["true_first_fail_index"].astype(int) <= N_STRICTNESS - 1]
    by_family = nontrivial.groupby("family").size()
    verdict["checks"]["96_nontrivial_per_family"] = bool(
        sorted(by_family.index) == sorted(FAMILIES)
        and set(int(v) for v in by_family) == {xc.N_NONTRIVIAL_PER_FAMILY}
    )
    verdict["nontrivial_by_family"] = {str(k): int(v) for k, v in by_family.items()}
    verdict["status"] = "PASS" if all(verdict["checks"].values()) else "FAIL"
    return verdict


def load_historical(root: Path, dataset: pd.DataFrame) -> dict[str, Any]:
    """Frozen 7B/14B/32B margins, digest-checked, as artifact tables."""
    raw: dict[str, pd.DataFrame] = {}
    digests: dict[str, dict[str, Any]] = {}
    for tag in xc.HISTORICAL_TAGS:
        path = root / xc.HISTORICAL_RAW_SCORES[tag]
        digest = provenance.sha256_file(path)
        digests[tag] = {
            "path": xc.HISTORICAL_RAW_SCORES[tag],
            "sha256": digest,
            "expected_sha256": xc.HISTORICAL_RAW_SCORES_SHA256[tag],
            "matches": digest == xc.HISTORICAL_RAW_SCORES_SHA256[tag],
        }
        if not digests[tag]["matches"]:
            raise ValueError(f"{tag}: frozen raw scores do not match their digest")
        raw[tag] = pd.read_parquet(path)
        revisions = set(raw[tag]["revision"]) if "revision" in raw[tag] else set()
        digests[tag]["revision"] = sorted(revisions)
        digests[tag]["revision_matches"] = revisions == {xc.HISTORICAL_REVISIONS[tag]}
    tables = {
        tag: artifact_table(qs.attach_truth(raw[tag], dataset), tag)
        for tag in xc.HISTORICAL_TAGS
    }
    return {"raw": raw, "tables": tables, "digests": digests}


# --------------------------------------------------------------------------
# Reproducing the frozen scale ablation
# --------------------------------------------------------------------------

_ARTIFACT_COMPARE_COLUMNS: tuple[str, ...] = (
    "true_first_fail_index",
    "nontrivial",
    "j_hat",
    "tce",
    "n_correct",
    "mvr_05_violations",
    "mvr_0_violations",
    "translation_reachable",
    "full_sequence_recovered",
    "oracle_min_errors",
    "otce",
    "reachable_count",
)


def reproduce_scale_study(
    tables: Mapping[str, pd.DataFrame], root: Path, frozen_day3_metrics: pd.DataFrame
) -> dict[str, Any]:
    """Recompute 7B/14B/32B and compare with every frozen scale output.

    Compares exact integer counts, point estimates, the artifact-level table,
    and -- because the bootstrap plan depends only on artifact order, family
    and seed -- every frozen bootstrap interval, which must reproduce
    bit-for-bit. Also asserts the 32B values the author listed.
    """
    summary = json.loads((root / xc.SCALE_SUMMARY_PATH).read_text(encoding="utf-8"))
    frozen_artifacts = pd.read_csv(root / xc.SCALE_ARTIFACT_METRICS_PATH)
    checks: dict[str, bool] = {}
    detail: dict[str, Any] = {}

    reference = qs.verify_reference(tables[xc.TAG_14B], frozen_day3_metrics)
    checks["14b_reference_reproduces_frozen_day3"] = reference["status"] == "PASS"

    for tag in xc.HISTORICAL_TAGS:
        ours = qs.summarise_model(tables[tag])
        frozen = summary["models"][tag]
        checks[f"{tag}_counts_match_frozen_summary"] = ours["counts"] == frozen["counts"]
        checks[f"{tag}_metrics_match_frozen_summary"] = all(
            ours["metrics"][m] == frozen["metrics"][m] for m in frozen["metrics"]
        )
        detail[tag] = {"counts": ours["counts"], "metrics": ours["metrics"]}

        a = tables[tag].sort_values("artifact_id").reset_index(drop=True)
        b = (
            frozen_artifacts[frozen_artifacts["model_tag"] == tag]
            .sort_values("artifact_id")
            .reset_index(drop=True)
        )
        same_ids = a["artifact_id"].tolist() == b["artifact_id"].tolist()
        checks[f"{tag}_artifact_table_matches_frozen_csv"] = same_ids and all(
            bool((a[c].astype(int) == b[c].astype(int)).all())
            for c in _ARTIFACT_COMPARE_COLUMNS
        )

    boot = bootstrap_ladder(tables, tags=xc.HISTORICAL_TAGS)
    frozen_boot = summary["bootstrap"]
    interval_matches = []
    for tag in xc.HISTORICAL_TAGS:
        for metric in xc.TABLE_METRICS:
            mine, theirs = boot["models"][tag][metric], frozen_boot["models"][tag][metric]
            interval_matches.append(
                mine["ci_low"] == theirs["ci_low"] and mine["ci_high"] == theirs["ci_high"]
            )
    checks["historical_bootstrap_intervals_reproduce_exactly"] = all(interval_matches)
    frozen_step = frozen_boot["paired"][f"{xc.TAG_32B}_minus_{xc.TAG_14B}"]["metrics"]["trr"]
    mine_step = _contrast_block(boot, xc.TAG_32B, xc.TAG_14B, "trr")
    checks["32b_minus_14b_trr_interval_reproduces_exactly"] = (
        mine_step["ci_low"] == frozen_step["ci_low"]
        and mine_step["ci_high"] == frozen_step["ci_high"]
    )

    m32 = detail[xc.TAG_32B]["metrics"]
    for metric, (value, digits) in xc.EXPECTED_32B_ROUNDED.items():
        checks[f"32b_{metric}_equals_{value}"] = round(m32[metric], digits) == value
    reachable, n_nt = detail[xc.TAG_32B]["counts"]["trr"]
    checks["32b_unreachable_is_63_of_288"] = (n_nt - reachable, n_nt) == xc.EXPECTED_32B_UNREACHABLE

    return {
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
        "recomputed": detail,
        "reference_14b": reference,
        "frozen_summary": xc.SCALE_SUMMARY_PATH,
        "frozen_artifact_table": xc.SCALE_ARTIFACT_METRICS_PATH,
    }


# --------------------------------------------------------------------------
# Paired artifact-clustered bootstrap over the ladder
# --------------------------------------------------------------------------


def _population(table: pd.DataFrame, metric: str) -> np.ndarray:
    if xc.METRIC_POPULATION[metric] == "nontrivial":
        return table["nontrivial"].to_numpy(dtype=bool)
    return np.ones(len(table), dtype=bool)


def _rate_interval(table: pd.DataFrame, metric: str) -> dict[str, Any] | None:
    """Exact interval for a nontrivial rate sitting at 0 or 1 (frozen rule)."""
    if metric not in ("trr", "fsrr"):
        return None
    numerator, denominator = qs.exact_counts(table)[metric]
    if numerator not in (0, denominator):
        return None
    low, high = clopper_pearson(numerator, denominator, xc.CLOPPER_PEARSON_LEVEL)
    return {
        "method": "clopper_pearson",
        "level": xc.CLOPPER_PEARSON_LEVEL,
        "successes": numerator,
        "trials": denominator,
        "ci_low": low,
        "ci_high": high,
    }


def bootstrap_ladder(
    tables: Mapping[str, pd.DataFrame],
    *,
    tags: Sequence[str] = xc.LADDER,
    replicates: int = xc.BOOTSTRAP_REPLICATES,
    seed: int = xc.BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Every interval from one plan shared by all rungs.

    The plan is built from the 14B table in ``artifact_id`` order, exactly as
    the scale ablation built it, so the historical intervals are reproduced.
    """
    aligned = qs.align_tables({tag: tables[tag] for tag in tags})
    reference = aligned[xc.TAG_14B]
    plan = rb.build_plan(
        reference["artifact_id"].tolist(),
        reference["family"].tolist(),
        replicates=replicates,
        seed=seed,
    )

    def values(tag: str, metric: str) -> np.ndarray:
        return aligned[tag][xc.METRIC_COLUMN[metric]].to_numpy(dtype=float)

    def mask_for(metric: str, extra: np.ndarray | None) -> np.ndarray:
        mask = _population(reference, metric)
        return mask & extra if extra is not None else mask

    def interval(tag: str, metric: str, extra: np.ndarray | None = None) -> dict[str, Any]:
        mask = mask_for(metric, extra)
        column = values(tag, metric)
        return rb.summarise(
            rb.replicate_means(column, plan, mask=mask), float(column[mask].mean())
        )

    def contrast(
        first: str, second: str, metric: str, extra: np.ndarray | None = None
    ) -> dict[str, Any]:
        mask = mask_for(metric, extra)
        difference = values(first, metric) - values(second, metric)
        block = rb.summarise(
            rb.replicate_means(difference, plan, mask=mask),
            float(difference[mask].mean()),
        )
        block["excludes_zero"] = bool(block["ci_low"] > 0.0 or block["ci_high"] < 0.0)
        block["entirely_above_zero"] = bool(block["ci_low"] > 0.0)
        block["entirely_below_zero"] = bool(block["ci_high"] < 0.0)
        return block

    all_metrics = qc.PRIMARY_METRICS + qc.SECONDARY_METRICS
    results: dict[str, Any] = {
        "bootstrap": {
            "replicates": replicates,
            "seed": seed,
            "unit": "artifact_curve",
            "pairing": "every rung's curve for one artifact drawn together",
            "stratified_by": "family",
            "ci": xc.BOOTSTRAP_CI_DESCRIPTION,
            "rungs": list(tags),
        },
        "models": {},
        "unreachable_fraction": {},
        "paired": {},
        "by_family": {},
    }

    nontrivial = reference["nontrivial"].to_numpy(dtype=bool)
    for tag in tags:
        block: dict[str, Any] = {}
        for metric in all_metrics:
            block[metric] = interval(tag, metric)
            exact = _rate_interval(aligned[tag], metric)
            if exact is not None:
                block[metric]["exact_interval"] = exact
        results["models"][tag] = block
        unreachable = 1.0 - values(tag, "trr")
        results["unreachable_fraction"][tag] = rb.summarise(
            rb.replicate_means(unreachable, plan, mask=nontrivial),
            float(unreachable[nontrivial].mean()),
        )

    contrasts: list[tuple[str, str, str]] = []
    if xc.TAG_72B in tags:
        contrasts.append((*xc.PRIMARY_CONTRAST, "primary"))
        contrasts += [(a, b, "descriptive") for a, b in xc.DESCRIPTIVE_CONTRASTS]
    for first, second, kind in contrasts:
        results["paired"][f"{first}_minus_{second}"] = {
            "kind": kind,
            "first": first,
            "second": second,
            "metrics": {
                metric: contrast(first, second, metric)
                for metric in xc.PAIRED_METRICS + ("mvr_05", "mvr_0")
            },
        }
    if xc.TAG_72B not in tags:
        # Historical-only call: expose the frozen scale contrasts for checking.
        for first, second in qc.PRIMARY_CONTRASTS:
            results["paired"][f"{first}_minus_{second}"] = {
                "kind": "historical",
                "first": first,
                "second": second,
                "metrics": {m: contrast(first, second, m) for m in xc.PAIRED_METRICS},
            }

    for family in FAMILIES:
        in_family = (reference["family"] == family).to_numpy(dtype=bool)
        family_block: dict[str, Any] = {
            "models": {
                tag: {m: interval(tag, m, in_family) for m in xc.FAMILY_METRICS}
                for tag in tags
            },
            "paired": {},
        }
        if xc.TAG_72B in tags:
            first, second = xc.PRIMARY_CONTRAST
            family_block["paired"][f"{first}_minus_{second}"] = {
                m: contrast(first, second, m, in_family) for m in xc.FAMILY_METRICS
            }
        results["by_family"][family] = family_block
    return results


def _contrast_block(boot: Mapping[str, Any], first: str, second: str, metric: str) -> dict:
    return boot["paired"][f"{first}_minus_{second}"]["metrics"][metric]


# --------------------------------------------------------------------------
# Summaries
# --------------------------------------------------------------------------


def family_summary(table: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Accuracy, TCE, TRR, FSRR and E* per family, with exact counts."""
    out: dict[str, dict[str, Any]] = {}
    for family in FAMILIES:
        part = table[table["family"] == family]
        counts = qs.exact_counts(part)
        out[family] = {
            "n_artifacts": int(len(part)),
            "n_nontrivial": int(part["nontrivial"].sum()),
            **{m: qs.metric_value(part, m) for m in xc.FAMILY_METRICS},
            "counts": {m: counts[m] for m in ("accuracy", "tce", "trr", "fsrr", "oracle_errors")},
        }
    return out


def raw_counts(table: pd.DataFrame) -> dict[str, Any]:
    """The integer quantities the author asked to see for one rung."""
    counts = qs.exact_counts(table)
    reachable, n_nt = counts["trr"]
    recovered, _ = counts["fsrr"]
    return {
        "tr_reachable": reachable,
        "tr_unreachable": n_nt - reachable,
        "fs_recoverable": recovered,
        "fs_nonrecoverable": n_nt - recovered,
        "n_nontrivial": n_nt,
        "oracle_errors_total_nontrivial": counts["oracle_errors"][0],
        "oracle_errors_total_all": counts["oracle_errors_all"][0],
        "correct_conditions": counts["accuracy"][0],
        "n_conditions": counts["accuracy"][1],
        "tce_total": counts["tce"][0],
        "mvr_05_violations": counts["mvr_05"][0],
        "mvr_0_violations": counts["mvr_0"][0],
        "n_adjacent_steps": counts["mvr_05"][1],
    }


def trend_label(values: Sequence[float], higher_is_better: bool) -> str:
    """The scale ablation's descriptive trend rule, applied to four rungs."""
    v = np.asarray([float(x) for x in values])
    steps = np.diff(v)
    if np.all(steps == 0):
        return "flat"
    rising, falling = bool(np.all(steps >= 0)), bool(np.all(steps <= 0))
    if not (rising or falling):
        return "not monotonic"
    improving = rising if higher_is_better else falling
    return "monotonic improvement" if improving else "monotonic decline"


# --------------------------------------------------------------------------
# The two prespecified McNemar tests
# --------------------------------------------------------------------------


def transition_table(new: Sequence[bool], reference: Sequence[bool]) -> dict[str, int]:
    """2x2 counts with 32B as rows and 72B as columns."""
    a = np.asarray(new, dtype=bool)
    b = np.asarray(reference, dtype=bool)
    return {
        "ref_yes_new_yes": int(np.sum(b & a)),
        "ref_yes_new_no": int(np.sum(b & ~a)),
        "ref_no_new_yes": int(np.sum(~b & a)),
        "ref_no_new_no": int(np.sum(~b & ~a)),
    }


def mcnemar_72_vs_32(tables: Mapping[str, pd.DataFrame]) -> list[dict[str, Any]]:
    """TR and FS, 72B versus 32B, over the 288 nontrivial artifacts, Holm."""
    new_tag, ref_tag = xc.PRIMARY_CONTRAST
    aligned = qs.align_tables({new_tag: tables[new_tag], ref_tag: tables[ref_tag]})
    nontrivial = aligned[ref_tag]["nontrivial"].to_numpy(dtype=bool)
    tests: list[dict[str, Any]] = []
    for outcome in xc.MCNEMAR_OUTCOMES:
        new = aligned[new_tag][outcome].to_numpy(dtype=bool)[nontrivial]
        ref = aligned[ref_tag][outcome].to_numpy(dtype=bool)[nontrivial]
        result = qs.mcnemar_exact(new, ref)
        tests.append(
            {
                "new": new_tag,
                "reference": ref_tag,
                "outcome": outcome,
                "gains": result["gains"],
                "losses": result["losses"],
                "concordant_positive": result["both_true"],
                "concordant_negative": result["both_false"],
                "n_pairs": result["n_pairs"],
                "p_value": result["p_value"],
                "transition": transition_table(new, ref),
            }
        )
    for test, adjusted in zip(tests, qs.holm_adjust([t["p_value"] for t in tests])):
        test["p_holm"] = adjusted
        test["significant_at_family_alpha"] = bool(adjusted < xc.MCNEMAR_ALPHA)
    return tests


# --------------------------------------------------------------------------
# Prespecified flags and outcome description
# --------------------------------------------------------------------------


def flags(summaries: Mapping[str, Mapping[str, Any]], boot: Mapping[str, Any]) -> dict[str, Any]:
    """R1-R3 and the outcome cases A-D. Non-exclusive, descriptive."""
    new_tag, ref_tag = xc.PRIMARY_CONTRAST
    trr_new = summaries[new_tag]["metrics"]["trr"]
    trr_ref = summaries[ref_tag]["metrics"]["trr"]
    reachable, n_nt = summaries[new_tag]["counts"]["trr"]
    unreachable = n_nt - reachable
    delta = _contrast_block(boot, new_tag, ref_tag, "trr")

    holds = {
        "R1": unreachable >= xc.R1_MIN_UNREACHABLE_COUNT
        and (unreachable / n_nt) >= xc.SUBSTANTIAL_UNREACHABLE_MIN,
        "R2": trr_new >= xc.NEAR_PERFECT_TRR_MIN,
        "R3": bool(trr_new > trr_ref and delta["ci_low"] > 0.0),
    }
    cases = {
        "A": holds["R3"] and holds["R1"],
        "B": holds["R2"],
        "C": not delta["excludes_zero"],
        "D": trr_new < trr_ref,
    }
    return {
        "primary_endpoint": xc.PRIMARY_ENDPOINT,
        "primary_estimand": xc.PRIMARY_ESTIMAND,
        "status": xc.FLAG_STATUS,
        "trr": {new_tag: trr_new, ref_tag: trr_ref},
        "unreachable": {"count": unreachable, "n": n_nt, "fraction": unreachable / n_nt},
        "delta_trr": {
            k: delta[k]
            for k in ("point", "ci_low", "ci_high", "excludes_zero",
                      "entirely_above_zero", "entirely_below_zero")
        },
        "flags": {
            key: {"holds": bool(value), **xc.FLAGS[key]} for key, value in holds.items()
        },
        "cases": {
            key: {"holds": bool(value), **xc.OUTCOME_CASES[key]}
            for key, value in cases.items()
        },
        "d_interval_entirely_below_zero": bool(delta["entirely_below_zero"]),
    }


# --------------------------------------------------------------------------
# Descriptive cross-condition context
# --------------------------------------------------------------------------


def context_table(root: Path, key: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Artifact table for one reasoning condition, from its frozen margins.

    The margin is that study's canonical ``L_A - L_B``; ``P_met`` is the same
    two-way softmax every FormalCRRC study uses. Accuracy, TCE and
    reachability are checked against the study's own frozen artifact metrics.
    """
    source = xc.CONTEXT_SOURCES[key]
    raw = pd.read_parquet(root / source["path"])
    if "condition" in raw.columns:
        conditions = sorted(set(raw["condition"]))
    else:
        conditions = sorted(set(raw.get("condition_tag", pd.Series(["single"]))))
    if len(raw) != xc.N_ROWS or not raw["prompt_id"].is_unique:
        raise ValueError(f"{key}: expected {xc.N_ROWS} unique rows, got {len(raw)}")
    if not np.all(np.isfinite(raw["margin"].to_numpy(dtype=float))):
        raise ValueError(f"{key}: non-finite margins present")
    scores = raw.copy()
    scores["p_met"] = [
        scoring.normalized_probability(float(m), 0.0) for m in scores["margin"]
    ]
    table = artifact_table(scores, key, model_id=str(raw["model_id"].iloc[0]))

    frozen = pd.read_parquet(root / source["frozen_metrics"]).sort_values("artifact_id")
    ours = table.sort_values("artifact_id").reset_index(drop=True)
    frozen = frozen.reset_index(drop=True)
    if key == "rts_14b":
        pairs = (("tce", "tce_r"), ("translation_reachable", "reachable_r"),
                 ("accuracy", "accuracy_r"))
    else:
        pairs = (("tce", "tce_raw"), ("translation_reachable", "translation_reachable"),
                 ("accuracy", "artifact_accuracy"))
    checks = {"artifact_ids_match": ours["artifact_id"].tolist() == frozen["artifact_id"].tolist()}
    for mine, theirs in pairs:
        checks[f"{mine}_matches_frozen_{theirs}"] = bool(
            np.allclose(ours[mine].to_numpy(float), frozen[theirs].to_numpy(float),
                        rtol=0, atol=1e-12)
        )
    return table, {
        "source": source["path"],
        "conditions_in_file": conditions,
        "model_id": str(raw["model_id"].iloc[0]),
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL",
    }


# --------------------------------------------------------------------------
# Preregistration, amendments and pinned code
# --------------------------------------------------------------------------


def load_amendments(root: Path) -> list[dict[str, Any]]:
    """Every numbered amendment, contiguous from 1, each checksum-verified."""
    amendments: list[dict[str, Any]] = []
    number = 1
    while (root / xc.amendment_json_path(number)).is_file():
        path, sha = root / xc.amendment_json_path(number), root / xc.amendment_sha_path(number)
        if not sha.is_file() or not provenance.verify_checksum_file(path, sha):
            raise ValueError(f"amendment {number:03d} does not match its checksum")
        amendments.append(json.loads(path.read_text(encoding="utf-8")))
        number += 1
    return amendments


def effective_code_manifest(root: Path) -> dict[str, Any]:
    """Pinned code hashes in force: the freeze, superseded by the latest amendment."""
    prereg_path, sha_path = root / xc.PREREG_JSON_PATH, root / xc.PREREG_SHA_PATH
    if not provenance.verify_checksum_file(prereg_path, sha_path):
        raise ValueError("the preregistration does not match its checksum")
    prereg = json.loads(prereg_path.read_text(encoding="utf-8"))
    amendments = load_amendments(root)
    source = amendments[-1] if amendments else prereg
    return {
        "source": f"amendment {amendments[-1]['number']:03d}" if amendments else "freeze",
        "n_amendments": len(amendments),
        "files": dict(source["analysis_code"]["files"]),
        "tree_sha256": source["analysis_code"]["tree_sha256"],
    }


def changed_pinned_files(root: Path) -> list[str]:
    manifest = effective_code_manifest(root)
    return sorted(
        relative
        for relative, digest in manifest["files"].items()
        if not (root / relative).is_file()
        or provenance.sha256_file(root / relative) != digest
    )


# --------------------------------------------------------------------------
# Frozen-record immutability
# --------------------------------------------------------------------------


def _protected_files(root: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for tree in xc.PROTECTED_TREES:
        base = root / tree
        if base.is_dir():
            for path in sorted(p for p in base.rglob("*") if p.is_file()):
                files[path.relative_to(root).as_posix()] = provenance.sha256_file(path)
    for relative in xc.PROTECTED_DOCS:
        if (root / relative).is_file():
            files[relative] = provenance.sha256_file(root / relative)
    return files


def _combined(files: Mapping[str, str]) -> str:
    if not files:
        raise ValueError("refusing to compute a combined hash over an empty file list")
    return provenance.sha256_text(
        "\n".join(f"{name}:{digest}" for name, digest in sorted(files.items()))
    )


def build_frozen_fingerprint(root: Path) -> dict[str, Any]:
    files = _protected_files(root)
    return {
        "created_at": provenance.utc_now(),
        "purpose": (
            "Immutable fingerprint of every completed FormalCRRC scientific "
            "artifact prior to the Qwen2.5-72B scale extension, including the "
            "frozen S3 panel and the 7B/14B/32B scale-ablation record."
        ),
        "trees": list(xc.PROTECTED_TREES),
        "documents": list(xc.PROTECTED_DOCS),
        "n_files": len(files),
        "files": files,
        "combined_sha256": _combined(files),
    }


def verify_frozen_fingerprint(fingerprint: Mapping[str, Any], root: Path) -> dict[str, Any]:
    recorded = dict(fingerprint["files"])
    current = _protected_files(root)
    changed = sorted(n for n, d in recorded.items() if n in current and current[n] != d)
    missing = sorted(n for n in recorded if n not in current)
    added = sorted(n for n in current if n not in recorded)
    return {
        "checked_at": provenance.utc_now(),
        "n_recorded": len(recorded),
        "combined_sha256_before": fingerprint["combined_sha256"],
        "combined_sha256_after": _combined(current),
        "changed": changed,
        "missing": missing,
        "added": added,
        "status": "PASS" if not (changed or missing or added) else "FAIL",
    }


# --------------------------------------------------------------------------
# Multi-GPU loader (torch / transformers imported lazily)
# --------------------------------------------------------------------------


def max_memory_map(n_gpus: int = xc.GPU_COUNT) -> dict[int, str]:
    return {index: xc.MAX_MEMORY_PER_GPU for index in range(n_gpus)}


def load_model_sharded(
    model_id: str, revision: str, token: str | None, cache_dir: str | None
):
    """The Day-3 loader with layer-wise placement across the node's GPUs.

    Same tokenizer call, same ``AutoModelForCausalLM.from_pretrained``, same
    bf16 dtype as ``run_day3_inference.load_model``; only device placement
    differs (``device_map`` instead of ``.to('cuda')``). Refuses any placement
    that puts a module on the CPU or disk.
    """
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if len(revision) != 40:
        raise ValueError("refusing to load a revision that is not a full commit hash")
    tokenizer = AutoTokenizer.from_pretrained(
        model_id, revision=revision, token=token, cache_dir=cache_dir
    )
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        revision=revision,
        dtype=getattr(torch, MODEL_DTYPE),
        token=token,
        cache_dir=cache_dir,
        device_map=xc.DEVICE_MAP,
        max_memory=max_memory_map(torch.cuda.device_count()),
    )
    placement = device_placement(model)
    offloaded = sorted({str(d) for d in placement.values()} & {"cpu", "disk", "meta"})
    if offloaded:
        raise RuntimeError(f"model placement offloads to {offloaded}; refusing")
    return tokenizer, model.eval()


def device_placement(model: Any) -> dict[str, str]:
    """``hf_device_map`` with values normalised to strings."""
    mapping = getattr(model, "hf_device_map", None) or {}
    return {str(k): str(v) for k, v in mapping.items()}


def placement_summary(model: Any) -> dict[str, Any]:
    """Which GPU holds what: parameter counts and bytes per device."""
    per_device: dict[str, dict[str, int]] = {}
    for parameter in model.parameters():
        key = str(parameter.device)
        slot = per_device.setdefault(key, {"parameters": 0, "bytes": 0})
        slot["parameters"] += int(parameter.numel())
        slot["bytes"] += int(parameter.numel() * parameter.element_size())
    return {
        "device_map": device_placement(model),
        "device_map_sha256": provenance.sha256_json(device_placement(model)),
        "per_device": per_device,
        "dtypes": sorted({str(p.dtype) for p in model.parameters()}),
        "all_parameters_on_gpu": all(p.is_cuda for p in model.parameters()),
    }
