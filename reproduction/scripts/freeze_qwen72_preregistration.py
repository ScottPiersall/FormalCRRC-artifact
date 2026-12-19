#!/usr/bin/env python
"""Freeze the Qwen2.5-72B scale-extension preregistration.

Runs after the pre-flight passes and before any 72B S3 row is scored. Fails
closed: it refuses to run if any 72B result, partial result, receipt or run
record exists, if a freeze already exists, if the pinned revision or the
pre-flight does not verify, or if the frozen 7B/14B/32B scale results do not
reproduce exactly from their saved margins.

The freeze records the revision, the frozen hardware placement, the digests of
model_revision.json, preflight.json and environment.json, the S3 dataset and
prompt hashes, and the hash of every analysis and inference source file. The
machine form and the document are rendered from one object; the document cites
the machine form's SHA-256.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from formalcrrc import dataset as ds  # noqa: E402
from formalcrrc import day3_config as d3c  # noqa: E402
from formalcrrc import prompts, provenance  # noqa: E402
from formalcrrc import qwen72_extension as qx  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc import qwen_scale_config as qc  # noqa: E402
from formalcrrc.config import INFERENCE_BATCH_SIZE, LABEL_MET, LABEL_NOT_MET, PROMPT_TEMPLATE  # noqa: E402

ROOT = provenance.repo_root()


def refuse_if_not_prospective() -> None:
    blockers = [xc.PREREG_JSON_PATH, xc.PREREG_SHA_PATH, xc.RESULTS_PARQUET_PATH,
                xc.PARTIAL_RESULTS_PATH, xc.RUN_RECORD_PATH, xc.RECEIPTS_PATH,
                xc.SUMMARY_PATH, xc.RESULTS_CSV_PATH]
    existing = [p for p in blockers if (ROOT / p).exists()]
    if existing:
        print("REFUSING TO FREEZE: these files already exist:")
        for path in existing:
            print(f"  {path}")
        raise SystemExit(2)


def verify_inputs() -> tuple[dict, dict, dict, list[str]]:
    problems: list[str] = []
    rev, rev_sha = ROOT / xc.MODEL_REVISION_PATH, ROOT / xc.MODEL_REVISION_SHA_PATH
    if not (rev.is_file() and rev_sha.is_file() and provenance.verify_checksum_file(rev, rev_sha)):
        problems.append("model_revision.json missing or does not match its checksum")
        return {}, {}, {}, problems
    pin = json.loads(rev.read_text(encoding="utf-8"))
    preflight = json.loads((ROOT / xc.PREFLIGHT_PATH).read_text(encoding="utf-8"))
    environment = json.loads((ROOT / xc.ENVIRONMENT_PATH).read_text(encoding="utf-8"))
    if pin.get("status") != "PASS":
        problems.append("the pin stage did not pass")
    if preflight.get("status") != "PASS":
        problems.append("the GPU pre-flight did not pass")
    if preflight.get("model_revision_sha256") != provenance.sha256_file(rev):
        problems.append("the pre-flight ran against a different model_revision.json")
    if preflight.get("scores_any_s3_prompt") is not False:
        problems.append("the pre-flight does not certify that no S3 prompt was scored")
    return pin, preflight, environment, problems


def verify_panel() -> dict:
    frame = pd.read_parquet(ROOT / d3c.DATASET_PATH)
    manifest = json.loads((ROOT / d3c.DATASET_MANIFEST_PATH).read_text(encoding="utf-8"))
    verdict = qx.validate_panel(frame)
    verdict["checks"].update(
        {
            "seed_is_45": int(manifest["seed"]) == xc.SOURCE_SEED,
            "dataset_file_matches_manifest": provenance.sha256_file(ROOT / d3c.DATASET_PATH)
            == manifest["hashes"]["dataset_file_sha256"],
            "dataset_content_matches_manifest": ds.dataset_content_hash(frame)
            == manifest["hashes"]["dataset_content_sha256"],
            "prompt_manifest_matches_manifest": provenance.sha256_file(ROOT / d3c.PROMPT_MANIFEST_PATH)
            == manifest["hashes"]["prompt_manifest_file_sha256"],
            "prompt_template_matches_manifest": prompts.prompt_template_sha256()
            == manifest["hashes"]["prompt_template_sha256"],
        }
    )
    verdict["status"] = "PASS" if all(verdict["checks"].values()) else "FAIL"
    verdict["hashes"] = manifest["hashes"]
    verdict["dataset_path"] = d3c.DATASET_PATH
    verdict["prompt_manifest_path"] = d3c.PROMPT_MANIFEST_PATH
    return verdict


def build(panel, historical, pin, preflight, environment, fingerprint) -> dict:
    m72 = preflight["model_72b"]
    load = m72["loads"][0]
    return {
        "study": xc.STUDY_NAME,
        "study_type": xc.STUDY_TYPE,
        "amendments": 0,
        "frozen_at": provenance.utc_now(),
        "freeze_statement": xc.FREEZE_STATEMENT,
        "historical_statement": xc.HISTORICAL_STATEMENT,
        "post_submission_statement": xc.POST_SUBMISSION_STATEMENT,
        "not_a_rerun": xc.NOT_A_RERUN,
        "wording": xc.WORDING,
        "document": {"path": xc.PREREG_MD_PATH},
        "question": xc.PRIMARY_QUESTION,
        "ladder": {
            "order": list(xc.LADDER),
            "models": {t: xc.MODEL_IDS[t] for t in xc.LADDER},
            "short_names": {t: xc.MODEL_SHORT_NAMES[t] for t in xc.LADDER},
            "historical": list(xc.HISTORICAL_TAGS),
            "new": xc.NEW_TAG,
            "primary_comparator": xc.COMPARATOR_TAG,
            "historical_sources": xc.HISTORICAL_RAW_SCORES,
            "historical_sha256": xc.HISTORICAL_RAW_SCORES_SHA256,
            "historical_revisions": xc.HISTORICAL_REVISIONS,
        },
        "model": {
            "model_id": pin["model_id"],
            "revision": pin["revision"],
            "tokenizer_revision": pin["tokenizer_revision"],
            "license": pin.get("license"),
            "license_link": pin.get("license_link"),
            "config_sha256": pin["config_sha256"],
            "declared_dtype": pin["weight_dtype_declared"],
            "parameter_count": m72["parameter_count"],
            "parameter_metadata": pin.get("parameter_metadata"),
            "n_weight_files": len(pin["weight_files"]),
            "weight_files_match_hub_lfs": pin["checks"]["every_weight_file_matches_hub_lfs_sha256"],
            "chat_template_sha256": m72["chat_template_sha256"],
            "label_tokenization": m72["label_tokenization"],
            "revision_rule": xc.REVISION_RULE,
        },
        "protocol": {
            "name": xc.PROTOCOL,
            "held_fixed": list(xc.HELD_FIXED),
            "prompt_template": PROMPT_TEMPLATE,
            "prompt_template_sha256": prompts.prompt_template_sha256(),
            "label_met": LABEL_MET,
            "label_not_met": LABEL_NOT_MET,
            "label_resolution": xc.LABEL_RESOLUTION,
            "required_scoring_method": xc.REQUIRED_SCORING_METHOD,
            "canonical_margin": xc.CANONICAL_MARGIN,
            "probability": xc.PROBABILITY,
            "raw_verdict": xc.RAW_VERDICT,
            "dtype": xc.MODEL_DTYPE,
            "quantization": "none",
            "batch_size": INFERENCE_BATCH_SIZE,
            "continuity_requirements": list(xc.CONTINUITY_REQUIREMENTS),
            "stop_rule": xc.STOP_RULE,
            "development_prompts": list(xc.DEVELOPMENT_PROMPTS),
            "reference_stack": xc.REFERENCE_STACK,
        },
        "hardware": {
            "gpu_count": xc.GPU_COUNT,
            "gpu_type": xc.GPU_TYPE,
            "gpu_names": preflight["hardware"]["gpu_names"],
            "parallelism": xc.PARALLELISM,
            "device_map": xc.DEVICE_MAP,
            "max_memory_per_gpu": xc.MAX_MEMORY_PER_GPU,
            "frozen_placement_sha256": m72["placement"]["device_map_sha256"],
            "per_device_parameters": m72["placement"]["per_device"],
            "engine_continuity": xc.ENGINE_CONTINUITY,
            "accelerate_overlay": xc.ACCELERATE_OVERLAY,
            "accelerate_version": xc.ACCELERATE_VERSION,
            "sharding_equivalence_check": xc.SHARDING_EQUIVALENCE_CHECK,
            "determinism_check": xc.DETERMINISM_CHECK,
            "fallback": xc.HARDWARE_FALLBACK,
            "preflight_node": environment.get("slurm", {}).get("node"),
            "preflight_job": environment.get("slurm", {}).get("job_id"),
            "peak_gpu_memory_gib_preflight": load["peak_gpu_memory_gib"],
            "load_seconds_preflight": [l["load_seconds"] for l in m72["loads"]],
        },
        "environment": {
            "python_version": environment.get("python_version"),
            "packages": environment.get("packages"),
            "torch_cuda_version": environment.get("gpu", {}).get("torch_cuda_version"),
            "cudnn_version": environment.get("gpu", {}).get("cudnn_version"),
        },
        "preflight_summary": {
            "stack_checks": preflight["stack_checks"],
            "reference_14b": preflight["reference_14b"]["checks"],
            "sharding_equivalence_32b": {
                **preflight["sharding_equivalence_32b"]["checks"],
                "expected": preflight["sharding_equivalence_32b"]["expected_single_gpu"],
                "observed": preflight["sharding_equivalence_32b"]["observed_two_gpu"],
            },
            "model_72b": m72["checks"],
            "scores_any_s3_prompt": preflight["scores_any_s3_prompt"],
            "scope": xc.PREFLIGHT_SCOPE,
        },
        "frozen_inputs": {
            "model_revision": provenance.sha256_file(ROOT / xc.MODEL_REVISION_PATH),
            "preflight": provenance.sha256_file(ROOT / xc.PREFLIGHT_PATH),
            "environment": provenance.sha256_file(ROOT / xc.ENVIRONMENT_PATH),
            "reuse_audit": provenance.sha256_file(ROOT / xc.AUDIT_PATH),
        },
        "dataset": {
            "partition": xc.SOURCE_PARTITION,
            "seed": xc.SOURCE_SEED,
            "n_artifacts": xc.N_ARTIFACTS,
            "n_rows": xc.N_ROWS,
            "n_nontrivial": xc.N_NONTRIVIAL,
            "n_nontrivial_per_family": xc.N_NONTRIVIAL_PER_FAMILY,
            "nontrivial_rule": xc.NONTRIVIAL_RULE,
            "validation": panel,
        },
        "historical_reproduction": {
            "status": historical["status"],
            "checks": historical["checks"],
            "recomputed": historical["recomputed"],
        },
        "completeness": {
            "rule": xc.COMPLETENESS_RULE,
            "retry_rule": xc.RETRY_RULE,
            "no_peeking_rule": xc.NO_PEEKING_RULE,
        },
        "endpoints": {
            "primary": xc.PRIMARY_ENDPOINT,
            "primary_estimand": xc.PRIMARY_ESTIMAND,
            "supporting": list(xc.SUPPORTING_ENDPOINTS),
            "descriptive": list(xc.DESCRIPTIVE_DIAGNOSTICS),
            "population_statement": xc.POPULATION_STATEMENT,
            "definitions": xc.METRIC_DEFINITIONS,
            "population": xc.METRIC_POPULATION,
            "crossing_convention": xc.CROSSING_CONVENTION,
            "decision_convention": xc.DECISION_CONVENTION,
            "tie_policy": xc.TIE_POLICY,
            "mvr_tolerance": xc.MVR_TOLERANCE,
            "mvr_tolerance_strict": xc.MVR_TOLERANCE_STRICT,
            "table_metrics": list(xc.TABLE_METRICS),
            "paired_metrics": list(xc.PAIRED_METRICS),
        },
        "statistics": {
            "bootstrap_replicates": xc.BOOTSTRAP_REPLICATES,
            "bootstrap_seed": xc.BOOTSTRAP_SEED,
            "bootstrap_scheme": xc.BOOTSTRAP_SCHEME,
            "bootstrap_ci": xc.BOOTSTRAP_CI_DESCRIPTION,
            "primary_contrast": list(xc.PRIMARY_CONTRAST),
            "descriptive_contrasts": [list(c) for c in xc.DESCRIPTIVE_CONTRASTS],
            "zero_count_rule": xc.ZERO_COUNT_RULE,
            "mcnemar_family": xc.MCNEMAR_FAMILY,
            "mcnemar_outcomes": list(xc.MCNEMAR_OUTCOMES),
            "mcnemar_alpha": xc.MCNEMAR_ALPHA,
        },
        "interpretation": {
            "flags": xc.FLAGS,
            "flag_status": xc.FLAG_STATUS,
            "substantial_unreachable_min": xc.SUBSTANTIAL_UNREACHABLE_MIN,
            "r1_min_unreachable_count": xc.R1_MIN_UNREACHABLE_COUNT,
            "near_perfect_trr_min": xc.NEAR_PERFECT_TRR_MIN,
            "outcome_cases": xc.OUTCOME_CASES,
            "claims_not_made": list(xc.CLAIMS_NOT_MADE),
        },
        "family_analysis": xc.FAMILY_ANALYSIS,
        "context_table": xc.CONTEXT_TABLE,
        "context_sources": xc.CONTEXT_SOURCES,
        "amendment_rule": xc.AMENDMENT_RULE,
        "outputs": {
            "preregistration_md": xc.PREREG_MD_PATH,
            "results_md": xc.RESULTS_MD_PATH,
            "integrity_md": xc.INTEGRITY_MD_PATH,
            "results_parquet": xc.RESULTS_PARQUET_PATH,
            "results_csv": xc.RESULTS_CSV_PATH,
            "run_manifest": xc.RUN_MANIFEST_PATH,
            "artifact_level_metrics": xc.ARTIFACT_METRICS_PATH,
            "paired_72b_vs_32b": xc.PAIRED_PATH,
            "family_results": xc.FAMILY_RESULTS_PATH,
            "extended_scale_results": xc.EXTENDED_RESULTS_PATH,
            "scale_protocol_context": xc.CONTEXT_RESULTS_PATH,
            "summary": xc.SUMMARY_PATH,
            "integrity_report": xc.INTEGRITY_REPORT_PATH,
            "checksums": xc.CHECKSUMS_PATH,
            "tex_tables": list(xc.TEX_PATHS),
        },
        "read_only_inputs": provenance.source_manifest(xc.READ_ONLY_INPUTS, ROOT),
        "frozen_record": {"n_files": fingerprint["n_files"],
                          "combined_sha256": fingerprint["combined_sha256"]},
        "analysis_code": provenance.source_manifest(xc.ANALYSIS_CODE_PATHS, ROOT),
        "inference_code": provenance.source_manifest(xc.PROTOCOL_SOURCE_PATHS, ROOT),
        "provenance_only_code": provenance.source_manifest(xc.PROVENANCE_ONLY_CODE_PATHS, ROOT),
        "git": provenance.git_state(ROOT),
    }


def render(prereg: dict, digest: str) -> str:
    out: list[str] = []
    add = out.append
    model, hw, p = prereg["model"], prereg["hardware"], prereg["protocol"]
    pct = lambda v: f"{100 * v:.1f}%"  # noqa: E731

    add(f"# {prereg['study']} — Preregistration")
    add("")
    add(f"**{prereg['freeze_statement']}**")
    add("")
    add(f"**{prereg['historical_statement']}**")
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| Study type | {prereg['study_type']} |")
    add(f"| Frozen at (UTC) | `{prereg['frozen_at']}` |")
    add(f"| Machine form | `{xc.PREREG_JSON_PATH}` |")
    add(f"| Machine form SHA-256 | `{digest}` |")
    add(f"| Amendments | {prereg['amendments']} |")
    add(f"| Model | `{model['model_id']}` |")
    add(f"| Revision (model and tokenizer) | `{model['revision']}` |")
    add("")
    add("## 1. Status of this document")
    add("")
    add(prereg["post_submission_statement"])
    add("")
    add(prereg["not_a_rerun"])
    add("")
    add(prereg["wording"])
    add("")
    add(prereg["amendment_rule"])
    add("")
    add("## 2. Scientific question")
    add("")
    add(f"> {prereg['question']}")
    add("")
    add("The ladder becomes 7B → 14B → 32B → 72B. The primary comparison is 72B versus "
        "32B: the adjacent upper-scale checkpoints of the same instruction-model family. "
        "They may differ in training dynamics as well as in parameter count, so parameter "
        "count is not claimed to be the causal mechanism under any outcome.")
    add("")
    add("| Rung | Model | Revision | Role |")
    add("|---|---|---|---|")
    for tag in prereg["ladder"]["order"]:
        if tag == prereg["ladder"]["new"]:
            rev, role = model["revision"], "**new**, run under this preregistration"
        else:
            rev = prereg["ladder"]["historical_revisions"][tag]
            role = "fixed historical comparator; not rerun"
            if tag == prereg["ladder"]["primary_comparator"]:
                role += " — **primary comparator**"
        add(f"| {tag.upper()} | `{prereg['ladder']['models'][tag]}` | `{rev}` | {role} |")
    add("")
    add("## 3. Frozen S3 panel (reused, not regenerated)")
    add("")
    d = prereg["dataset"]
    add(f"Partition `{d['partition']}`, seed {d['seed']}: {d['n_artifacts']} artifacts × 9 "
        f"thresholds = {d['n_rows']} conditions; {d['n_nontrivial']} nontrivial curves, "
        f"{d['n_nontrivial_per_family']} per family. {d['nontrivial_rule']}")
    add("")
    add("| Asset | SHA-256 |")
    add("|---|---|")
    for key, value in d["validation"]["hashes"].items():
        add(f"| {key} | `{value}` |")
    add("")
    for name, ok in d["validation"]["checks"].items():
        add(f"- {'PASS' if ok else 'FAIL'} `{name}`")
    add("")
    add("## 4. Historical comparators, reproduced before freezing")
    add("")
    add("The 7B/14B/32B values are recomputed from their frozen saved margins and must "
        "reproduce the frozen scale-ablation outputs exactly — counts, point estimates, "
        "artifact-level table and every bootstrap interval. The analysis repeats this "
        "check and refuses to proceed on any mismatch.")
    add("")
    add("| Rung | Raw margins | SHA-256 |")
    add("|---|---|---|")
    for tag in prereg["ladder"]["historical"]:
        add(f"| {tag.upper()} | `{prereg['ladder']['historical_sources'][tag]}` "
            f"| `{prereg['ladder']['historical_sha256'][tag]}` |")
    add("")
    rec = prereg["historical_reproduction"]["recomputed"]
    add("| Metric | 7B | 14B | 32B |")
    add("|---|---:|---:|---:|")
    for metric in prereg["endpoints"]["table_metrics"]:
        cells = []
        for tag in prereg["ladder"]["historical"]:
            v = rec[tag]["metrics"][metric]
            cells.append(pct(v) if metric in ("accuracy", "trr", "fsrr") else f"{v:.3f}")
        add(f"| {metric} | " + " | ".join(cells) + " |")
    add("")
    add(f"Reproduction status: **{prereg['historical_reproduction']['status']}** "
        f"({sum(prereg['historical_reproduction']['checks'].values())}/"
        f"{len(prereg['historical_reproduction']['checks'])} checks).")
    add("")
    add("## 5. Model identity")
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| Repository | `{model['model_id']}` (instruction-tuned, unquantized) |")
    add(f"| Model revision | `{model['revision']}` |")
    add(f"| Tokenizer revision | `{model['tokenizer_revision']}` |")
    add(f"| License | {model['license']} {model.get('license_link') or ''} |")
    add(f"| Declared dtype | {model['declared_dtype']} |")
    add(f"| Parameters (measured at load) | {model['parameter_count']:,} |")
    add(f"| Weight files | {model['n_weight_files']} safetensors, each SHA-256 equal to the hub LFS digest: "
        f"{model['weight_files_match_hub_lfs']} |")
    add(f"| config.json SHA-256 | `{model['config_sha256']}` |")
    add(f"| Chat template SHA-256 | `{model['chat_template_sha256']}` (identical to 14B) |")
    add(f"| Label tokens | A = {model['label_tokenization']['met_token_ids']}, "
        f"B = {model['label_tokenization']['not_met_token_ids']} (single token each) |")
    add("")
    add(model["revision_rule"])
    add("")
    add("Excluded: GPTQ, AWQ, INT8, INT4, GGUF and every other quantized derivative; "
        "Qwen2-72B; the base (non-Instruct) Qwen2.5-72B.")
    add("")
    add("## 6. Inference protocol")
    add("")
    add("Identical to the 7B/14B/32B rungs. Held fixed:")
    add("")
    for item in p["held_fixed"]:
        add(f"- {item}")
    add("")
    add("```text")
    add(p["prompt_template"])
    add("```")
    add("")
    add(f"Canonical margin `{p['canonical_margin']}` (A = met, B = not met). "
        f"`{p['probability']}`. {p['raw_verdict']} Labels resolved by "
        f"`{p['label_resolution']}`; scoring `{p['required_scoring_method']}`.")
    add("")
    add("Per condition: one forward scoring operation; no sampled generation, no chain of "
        "thought, no reason-then-score scaffold, no calibration, no prompt optimization, "
        "no adaptation, no fine-tuning, no LoRA, no quantization, no system prompt, no "
        "few-shot examples.")
    add("")
    add("Continuity requirements, all verified at pre-flight:")
    add("")
    for item in p["continuity_requirements"]:
        add(f"1. {item}")
    add("")
    add(p["stop_rule"])
    add("")
    add("## 7. Hardware and execution (frozen)")
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| GPUs | {hw['gpu_count']} × {hw['gpu_type']} on one node |")
    add(f"| Parallelism | {hw['parallelism']} |")
    add(f"| device_map / max_memory | `{hw['device_map']}` / {hw['max_memory_per_gpu']} per GPU |")
    add(f"| Frozen placement SHA-256 | `{hw['frozen_placement_sha256']}` |")
    add(f"| Accelerate | {hw['accelerate_version']} (overlay `{hw['accelerate_overlay']}`) |")
    add(f"| Peak memory at pre-flight (GiB) | {hw['peak_gpu_memory_gib_preflight']} |")
    add(f"| Load time at pre-flight (s) | {hw['load_seconds_preflight']} |")
    add(f"| Pre-flight node / job | `{hw['preflight_node']}` / {hw['preflight_job']} |")
    add("")
    add(hw["engine_continuity"])
    add("")
    add(hw["sharding_equivalence_check"] + " Expected "
        f"{prereg['preflight_summary']['sharding_equivalence_32b']['expected']}, observed "
        f"{prereg['preflight_summary']['sharding_equivalence_32b']['observed']}.")
    add("")
    add(hw["determinism_check"])
    add("")
    add(hw["fallback"])
    add("")
    e = prereg["environment"]
    add("Stack: Python " + str(e["python_version"]) + ", "
        + ", ".join(f"{k} {v}" for k, v in sorted(e["packages"].items()) if v)
        + f", torch CUDA {e['torch_cuda_version']}.")
    add("")
    add("Pre-flight checks (development prompts only; no S3 prompt scored):")
    add("")
    for section in ("stack_checks", "reference_14b", "sharding_equivalence_32b", "model_72b"):
        for name, ok in prereg["preflight_summary"][section].items():
            if isinstance(ok, bool):
                add(f"- {'PASS' if ok else 'FAIL'} `{section}.{name}`")
    add("")
    add("## 8. Completeness")
    add("")
    c = prereg["completeness"]
    add(c["rule"])
    add("")
    add(c["retry_rule"])
    add("")
    add(c["no_peeking_rule"])
    add("")
    add("## 9. Endpoints")
    add("")
    en = prereg["endpoints"]
    add(f"**Primary endpoint:** TRR over the 288 nontrivial artifacts. **Primary estimand:** "
        f"`{en['primary_estimand']}`.")
    add("")
    add("**Supporting endpoints:** FSRR, E*, TCE, accuracy. **Descriptive diagnostics:** "
        + ", ".join(en["descriptive"]) + ".")
    add("")
    add(en["population_statement"])
    add("")
    add(f"Conventions: {en['crossing_convention']} {en['decision_convention']}. {en['tie_policy']}")
    add("")
    for name in en["table_metrics"]:
        add(f"- **{name}** — {en['definitions'][name]}")
    add("")
    add("No metric is added after outcomes are inspected.")
    add("")
    add("## 10. Statistical analysis")
    add("")
    s = prereg["statistics"]
    add(s["bootstrap_scheme"])
    add("")
    add(f"Replicates {s['bootstrap_replicates']}, seed {s['bootstrap_seed']}, interval "
        f"{s['bootstrap_ci']}. All differences are 72B − 32B. Paired differences with "
        "intervals: accuracy, TCE, TRR, FSRR, E*. Descriptive only (point difference and "
        "interval, no test): 72B − 14B and 72B − 7B.")
    add("")
    add(s["zero_count_rule"])
    add("")
    add("### Confirmatory binary test family")
    add("")
    add(s["mcnemar_family"])
    add("")
    add("Reported per test: gains, losses, concordant positive, concordant negative, "
        "exact unadjusted p, Holm-adjusted p, and the 2×2 transition table (32B rows, 72B "
        "columns).")
    add("")
    add("## 11. Prespecified interpretation flags")
    add("")
    i = prereg["interpretation"]
    add("| Flag | Name | Condition |")
    add("|---|---|---|")
    for key, flag in i["flags"].items():
        add(f"| {key} | {flag['name']} | {flag['condition']} |")
    add("")
    add(i["flag_status"])
    add("")
    add("Outcome descriptions, selected mechanically (more than one may apply):")
    add("")
    add("| Case | Condition | Interpretation |")
    add("|---|---|---|")
    for key, case in i["outcome_cases"].items():
        add(f"| {key} | {case['condition']} | {case['interpretation']} |")
    add("")
    add("Under no outcome will the report claim:")
    add("")
    for claim in i["claims_not_made"]:
        add(f"- {claim}")
    add("")
    add("## 12. Family analysis and descriptive context")
    add("")
    add(prereg["family_analysis"])
    add("")
    add(prereg["context_table"])
    add("")
    add("## 13. Frozen inputs and code")
    add("")
    add("| Input | SHA-256 |")
    add("|---|---|")
    for key, value in prereg["frozen_inputs"].items():
        add(f"| {key} | `{value}` |")
    add("")
    add(f"Frozen record: {prereg['frozen_record']['n_files']} files, combined SHA-256 "
        f"`{prereg['frozen_record']['combined_sha256']}`; re-verified after the run.")
    add("")
    add(f"Analysis code tree SHA-256 `{prereg['analysis_code']['tree_sha256']}`; inference code "
        f"tree SHA-256 `{prereg['inference_code']['tree_sha256']}`. The runner and the analysis "
        "refuse to run if any pinned file has changed.")
    add("")
    add("| File | SHA-256 |")
    add("|---|---|")
    for name, sha in prereg["analysis_code"]["files"].items():
        add(f"| `{name}` | `{sha}` |")
    add("")
    add("Provenance-only (hashed, not execution-blocking):")
    add("")
    add("| File | SHA-256 |")
    add("|---|---|")
    for name, sha in prereg["provenance_only_code"]["files"].items():
        add(f"| `{name}` | `{sha}` |")
    add("")
    add("## 14. Outputs")
    add("")
    for label, path in prereg["outputs"].items():
        for item in (path if isinstance(path, list) else [path]):
            add(f"- `{item}`")
    add("")
    add("The submitted manuscript is not edited. Manuscript-ready text and LaTeX tables are "
        "produced for author approval.")
    add("")
    add("---")
    add("")
    add("*Rendered by `scripts/freeze_qwen72_preregistration.py` from the same object as the "
        "machine form.*")
    add("")
    return "\n".join(out)


def main() -> int:
    print("=" * 74)
    print("QWEN2.5-72B SCALE EXTENSION PREREGISTRATION FREEZE")
    print("=" * 74)
    refuse_if_not_prospective()
    print("hard stop          PASS  no 72B inference and no prior freeze exist")

    pin, preflight, environment, problems = verify_inputs()
    if problems:
        for problem in problems:
            print(f"REFUSING TO FREEZE: {problem}")
        return 2
    print(f"pin + pre-flight   PASS  {pin['model_id']} @ {pin['revision']}")

    panel = verify_panel()
    print(f"S3 panel           {panel['status']}")
    if panel["status"] != "PASS":
        print(panel["checks"])
        return 2

    dataset = pd.read_parquet(ROOT / d3c.DATASET_PATH)
    historical = qx.load_historical(ROOT, dataset)
    frozen_day3 = pd.read_parquet(ROOT / d3c.METRICS_PATH)
    frozen_day3 = frozen_day3[frozen_day3["model_id"] == qc.MODEL_IDS[qc.REFERENCE_TAG]]
    reproduction = qx.reproduce_scale_study(historical["tables"], ROOT, frozen_day3)
    print(f"historical rungs   {reproduction['status']}")
    if reproduction["status"] != "PASS":
        print({k: v for k, v in reproduction["checks"].items() if not v})
        return 2

    missing = [p for p in xc.ANALYSIS_CODE_PATHS + xc.PROVENANCE_ONLY_CODE_PATHS
               if not (ROOT / p).is_file()]
    if missing:
        print(f"REFUSING TO FREEZE: code missing: {missing}")
        return 2

    fingerprint = qx.build_frozen_fingerprint(ROOT)
    print(f"frozen record      {fingerprint['n_files']} files {fingerprint['combined_sha256'][:16]}...")

    prereg = build(panel, reproduction, pin, preflight, environment, fingerprint)
    digest = provenance.write_json(ROOT / xc.PREREG_JSON_PATH, prereg)
    provenance.write_checksum_file(ROOT / xc.PREREG_JSON_PATH, ROOT / xc.PREREG_SHA_PATH)
    document = render(prereg, digest)
    (ROOT / xc.PREREG_MD_PATH).write_text(document, encoding="utf-8", newline="\n")
    (ROOT / xc.PREREG_FROZEN_COPY_PATH).write_text(document, encoding="utf-8", newline="\n")
    provenance.write_json(ROOT / xc.FROZEN_FINGERPRINT_PATH, fingerprint)

    print()
    print(f"frozen_at              {prereg['frozen_at']}")
    print(f"preregistration.json   {digest}")
    print(f"document sha256        {provenance.sha256_file(ROOT / xc.PREREG_MD_PATH)}")
    print("FREEZE COMPLETE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
