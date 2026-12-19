"""Tests for the Qwen2.5-72B same-family scale extension.

Covers the frozen-design invariants (thresholds and populations reused from the
scale ablation), the direction of McNemar gains, the R1-R3 flag logic, the
four-rung trend label, and -- on the real frozen record -- exact reproduction
of the 7B/14B/32B scale study. No model is run.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from formalcrrc import day3_config as d3c
from formalcrrc import qwen72_extension as qx
from formalcrrc import qwen72_extension_config as xc
from formalcrrc import qwen_scale as qs
from formalcrrc import qwen_scale_config as qc

# --------------------------------------------------------------------------
# Design invariants
# --------------------------------------------------------------------------


def test_thresholds_are_the_scale_ablations():
    assert xc.SUBSTANTIAL_UNREACHABLE_MIN == qc.SUBSTANTIAL_UNREACHABLE_MIN == 0.10
    assert xc.NEAR_PERFECT_TRR_MIN == qc.NEAR_PERFECT_TRR_MIN == 0.95


def test_r1_count_is_the_smallest_count_reaching_ten_percent():
    assert xc.R1_MIN_UNREACHABLE_COUNT == math.ceil(0.10 * xc.N_NONTRIVIAL) == 29
    assert 28 / 288 < 0.10 <= 29 / 288


def test_populations_and_definitions_unchanged():
    assert xc.METRIC_POPULATION == qc.METRIC_POPULATION
    assert xc.METRIC_DEFINITIONS == qc.METRIC_DEFINITIONS
    for metric in ("accuracy", "tce", "mvr_05", "mvr_0"):
        assert xc.METRIC_POPULATION[metric] == "all"
    for metric in ("trr", "fsrr", "oracle_errors"):
        assert xc.METRIC_POPULATION[metric] == "nontrivial"


def test_ladder_and_primary_contrast():
    assert xc.LADDER == ("7b", "14b", "32b", "72b")
    assert xc.PRIMARY_CONTRAST == ("72b", "32b")
    assert xc.MODEL_IDS["72b"] == "Qwen/Qwen2.5-72B-Instruct"
    assert xc.PRIMARY_ENDPOINT == "trr"


def test_bootstrap_settings_match_the_scale_ablation():
    assert xc.BOOTSTRAP_REPLICATES == qc.BOOTSTRAP_REPLICATES == 5000
    assert xc.BOOTSTRAP_SEED == qc.BOOTSTRAP_SEED == 42


def test_new_study_paths_are_additive():
    for path in (xc.PREREG_JSON_PATH, xc.RESULTS_PARQUET_PATH, xc.SUMMARY_PATH):
        assert path.startswith(xc.ARTIFACT_DIR + "/")
    for tree in xc.PROTECTED_TREES:
        assert not xc.ARTIFACT_DIR.startswith(tree)
    assert "artifacts/qwen_scale_ablation" in xc.PROTECTED_TREES


# --------------------------------------------------------------------------
# Synthetic tables
# --------------------------------------------------------------------------


def _synthetic(tr: list[bool], fs: list[bool], tag: str) -> pd.DataFrame:
    n = len(tr)
    return pd.DataFrame(
        {
            "artifact_id": [f"a{i:03d}" for i in range(n)],
            "family": ["coverage"] * n,
            "true_first_fail_index": [3] * n,
            "nontrivial": [True] * n,
            "translation_reachable": tr,
            "full_sequence_recovered": fs,
            "model_tag": tag,
        }
    )


def test_mcnemar_gain_means_32b_fails_and_72b_passes():
    tr_32 = [False, False, False, True, True]
    tr_72 = [True, True, False, True, False]
    tables = {"32b": _synthetic(tr_32, tr_32, "32b"), "72b": _synthetic(tr_72, tr_72, "72b")}
    tests = qx.mcnemar_72_vs_32(tables)
    assert [t["outcome"] for t in tests] == list(xc.MCNEMAR_OUTCOMES)
    tr = tests[0]
    assert (tr["gains"], tr["losses"]) == (2, 1)
    assert (tr["concordant_positive"], tr["concordant_negative"]) == (1, 1)
    assert tr["transition"] == {
        "ref_yes_new_yes": 1, "ref_yes_new_no": 1, "ref_no_new_yes": 2, "ref_no_new_no": 1,
    }
    assert len(tests) == 2
    assert all(t["p_holm"] >= t["p_value"] for t in tests)


def test_holm_over_two_tests():
    assert qs.holm_adjust([0.01, 0.04]) == [0.02, 0.04]
    assert qs.holm_adjust([0.04, 0.01]) == [0.04, 0.02]


def _flag_inputs(trr72: float, trr32: float, ci: tuple[float, float], reachable: int):
    summaries = {
        "72b": {"metrics": {"trr": trr72}, "counts": {"trr": [reachable, 288]}},
        "32b": {"metrics": {"trr": trr32}, "counts": {"trr": [225, 288]}},
    }
    low, high = ci
    boot = {"paired": {"72b_minus_32b": {"metrics": {"trr": {
        "point": trr72 - trr32, "ci_low": low, "ci_high": high,
        "excludes_zero": low > 0 or high < 0,
        "entirely_above_zero": low > 0, "entirely_below_zero": high < 0,
    }}}}}
    return summaries, boot


def test_flags_improvement_with_residual():
    s, b = _flag_inputs(250 / 288, 225 / 288, (0.03, 0.14), 250)
    f = qx.flags(s, b)
    assert f["flags"]["R1"]["holds"]  # 38 unreachable
    assert not f["flags"]["R2"]["holds"]
    assert f["flags"]["R3"]["holds"]
    assert f["cases"]["A"]["holds"] and not f["cases"]["C"]["holds"]


def test_flags_boundary_at_29_unreachable():
    s, b = _flag_inputs(259 / 288, 225 / 288, (0.05, 0.18), 259)
    assert qx.flags(s, b)["flags"]["R1"]["holds"]  # exactly 29
    s, b = _flag_inputs(260 / 288, 225 / 288, (0.05, 0.18), 260)
    assert not qx.flags(s, b)["flags"]["R1"]["holds"]  # 28


def test_flags_near_complete_and_indistinguishable_and_decline():
    s, b = _flag_inputs(0.96, 225 / 288, (0.12, 0.24), 277)
    assert qx.flags(s, b)["flags"]["R2"]["holds"]
    s, b = _flag_inputs(230 / 288, 225 / 288, (-0.03, 0.06), 230)
    f = qx.flags(s, b)
    assert not f["flags"]["R3"]["holds"] and f["cases"]["C"]["holds"]
    s, b = _flag_inputs(210 / 288, 225 / 288, (-0.10, 0.01), 210)
    f = qx.flags(s, b)
    assert f["cases"]["D"]["holds"] and f["cases"]["C"]["holds"]
    assert not f["d_interval_entirely_below_zero"]


def test_four_rung_trend_label():
    assert qx.trend_label([0.6, 0.5, 0.8, 0.9], True) == "not monotonic"
    assert qx.trend_label([0.5, 0.6, 0.6, 0.9], True) == "monotonic improvement"
    assert qx.trend_label([4.0, 3.0, 1.4, 1.0], False) == "monotonic improvement"
    assert qx.trend_label([1.0, 1.0, 1.0, 1.0], False) == "flat"


# --------------------------------------------------------------------------
# The frozen record
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def frozen(repo_root):
    dataset = pd.read_parquet(repo_root / d3c.DATASET_PATH)
    historical = qx.load_historical(repo_root, dataset)
    day3 = pd.read_parquet(repo_root / d3c.METRICS_PATH)
    day3 = day3[day3["model_id"] == qc.MODEL_IDS[qc.REFERENCE_TAG]]
    return repo_root, dataset, historical, day3


def test_panel_has_96_nontrivial_per_family(frozen):
    _, dataset, _, _ = frozen
    verdict = qx.validate_panel(dataset)
    assert verdict["status"] == "PASS", verdict["checks"]
    assert verdict["nontrivial_by_family"] == {
        "coverage": 96, "max_violation": 96, "numeric_tolerance": 96,
    }


def test_historical_scale_study_reproduces_exactly(frozen):
    root, _, historical, day3 = frozen
    result = qx.reproduce_scale_study(historical["tables"], root, day3)
    assert result["status"] == "PASS", {k: v for k, v in result["checks"].items() if not v}
    assert result["recomputed"]["32b"]["counts"]["trr"] == [225, 288]


def test_artifact_table_relabel_changes_only_labels(frozen):
    _, dataset, historical, _ = frozen
    joined = qs.attach_truth(historical["raw"]["32b"], dataset)
    as_72 = qx.artifact_table(joined, "72b")
    as_32 = qs.artifact_table(joined, "32b")
    assert set(as_72["model_tag"]) == {"72b"}
    assert set(as_72["model_id"]) == {"Qwen/Qwen2.5-72B-Instruct"}
    computed = [c for c in as_32.columns if c not in ("model_tag", "model_id")]
    pd.testing.assert_frame_equal(as_72[computed], as_32[computed])


def test_identical_rungs_give_null_paired_effects(frozen):
    """A 72B rung equal to 32B must give zero deltas and McNemar p = 1."""
    _, dataset, historical, _ = frozen
    tables = dict(historical["tables"])
    tables["72b"] = qx.artifact_table(qs.attach_truth(historical["raw"]["32b"], dataset), "72b")
    boot = qx.bootstrap_ladder(tables, replicates=200)
    for metric in xc.PAIRED_METRICS:
        block = boot["paired"]["72b_minus_32b"]["metrics"][metric]
        assert block["point"] == 0.0 and block["ci_low"] == 0.0 == block["ci_high"]
    tests = qx.mcnemar_72_vs_32(tables)
    assert all(t["gains"] == 0 and t["losses"] == 0 and t["p_value"] == 1.0 for t in tests)
    assert np.isclose(boot["models"]["72b"]["trr"]["point"], 225 / 288)
