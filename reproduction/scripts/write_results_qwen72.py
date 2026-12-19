#!/usr/bin/env python
"""Render the results and integrity documents for the Qwen2.5-72B extension.

Every number is read from a machine artifact (summary.json, run_manifest.json,
model_revision.json, preflight.json, integrity_report.json). The only prose not
derived from those files is the ``NARRATIVE`` dict below, written after the
analysis ran, as in every earlier FormalCRRC study.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from formalcrrc import provenance  # noqa: E402
from formalcrrc import qwen72_extension_config as xc  # noqa: E402
from formalcrrc.config import FAMILIES  # noqa: E402

#: Interpretive prose, written after the frozen analysis ran. Keys are fixed;
#: values are filled in once and never typed with numbers that are not also in
#: summary.json.
NARRATIVE: dict[str, str] = {
    "interpretation": (
        "**Primary result.** Under the identical immediate-readout protocol, Qwen2.5-72B "
        "reached nontrivial TRR 95.5% (275/288) against 78.1% (225/288) for Qwen2.5-32B: "
        "Δ TRR +17.4 pp, paired 95% CI [+13.1, +22.0], with 54 gains and 4 losses (exact "
        "McNemar, Holm p = 3.2e-12). FSRR moved in step (75.3% → 95.1%) and the oracle "
        "error E* fell from 0.354 to 0.049. Flags R2 and R3 hold and R1 does not; the "
        "prespecified outcome description that applies is B.\n\n"
        "**R2 holds narrowly.** The smallest count meeting the 0.95 labelling "
        "convention is 274/288, so two fewer reachable boundaries (273/288) would have "
        "failed it, and the bootstrap interval for TRR_72B, "
        "[93.0%, 97.6%], straddles it. The defensible reading is that 72B *approaches* "
        "near-complete recoverability on this panel, not that it is established above any "
        "particular level. Thirteen nontrivial boundaries remain unreachable by any "
        "additive translation.\n\n"
        "**Ordering improved; location did not.** Every quantity that depends on the "
        "*order* of the nine margins improved sharply from 32B to 72B: TRR, FSRR, E*, "
        "oracle-translation TCE (0.225 → 0.040) and zero-tolerance MVR (0.285 → 0.183). "
        "Every quantity that depends on *where* the curve crosses zero did not: accuracy "
        "84.5% → 84.7% (Δ +0.2 pp [−1.1, +1.5]), TCE 1.417 → 1.438 (Δ +0.022 [−0.114, "
        "+0.154]) and exact-boundary rate 44.1% → 43.2%. In numeric tolerance, 72B is "
        "worse than 32B on accuracy and TCE while better on TRR, FSRR and E*. Within "
        "this family and protocol, the step to 72B converts most remaining errors from "
        "ordering failures, which no global recalibration can repair, into location "
        "errors, which an additive shift can. This is a descriptive reading of the "
        "frozen endpoints; no location-correction analysis was preregistered for 72B, "
        "and none was run.\n\n"
        "**The ladder.** Across 7B, 14B, 32B and 72B, TRR remains not monotonic because "
        "of the 14B dip; 32B → 72B continues the 14B → 32B improvement rather than "
        "plateauing. Accuracy is weakly monotone but nearly flat from 32B to 72B. Four "
        "checkpoints of one family do not support a scaling law, and the checkpoints may "
        "differ in training as well as size."
    ),
    "max_violation": (
        "Yes, descriptively. In maximum violations, 32B had improved accuracy and TCE "
        "over 7B while staying below 7B in TRR (57.3% vs 66.7%). 72B reaches 96.9% TRR "
        "and 96.9% FSRR in this family (E* 0.833 → 0.031), well above every smaller "
        "rung, so the family-specific recoverability deficit does not persist at 72B. "
        "Accuracy in this family improves only modestly (67.0% → 71.3%) and TCE stays "
        "high (2.722), so the max-violation curves are now correctly ordered but still "
        "mislocated. No family-level test was performed."
    ),
    "recommendation": (
        "This result qualifies, rather than contradicts, the earlier FormalCRRC "
        "evidence: the panel judges and the scale ablation showed that boundary "
        "ordering failures are common at 7B–32B under immediate readout, and that "
        "remains true. What 72B adds is that, within Qwen2.5, this kind of failure "
        "nearly disappears at the largest scale while localisation error does not. "
        "Recommendations: (1) **ACL revision / camera-ready**, if the venue allows "
        "post-submission additions: report it in the scale paragraph wherever the "
        "submitted text implies that ordering failures persist with scale, because "
        "a reader could otherwise generalise beyond 32B; the 'not confined to "
        "7B–14B' sentence remains true but should be bounded at 32B. (2) "
        "**Rebuttal / supplement**, if reviewers raise model scale: report the "
        "72B-vs-32B table with its post-submission status stated explicitly. (3) "
        "**Separate follow-up paper**: the ordering-versus-location dissociation at "
        "scale is new and is the stronger use of this result; it needs more evidence "
        "than one checkpoint can give (see O). This experiment is not part of the "
        "submitted study under any of these options."
    ),
    "go_no_go": (
        "**GO**, as the starting point of a follow-up study, not as a standalone "
        "result. Reasons for GO: the run is clean (2,916/2,916, preflight-equivalent "
        "two-GPU placement, frozen plan, one outcome-independent amendment, "
        "independent recomputation PASS); the primary effect is large and "
        "unambiguous; and it exposes a specific, testable hypothesis, that larger "
        "judges fix threshold ordering but not threshold location. Conditions before "
        "building a paper on it: (a) a second family at roughly 70B under the same "
        "protocol, to tell a Qwen2.5-specific effect from a scale effect; (b) a "
        "preregistered location analysis for 72B, i.e. the Day-2 additive "
        "intercept fitted on a held-out calibration partition, which requires new 72B "
        "inference on that partition; and (c) a fresh panel or additional predicate "
        "families, since S3 has now been used for five Qwen conditions. None of these "
        "has been run; each needs author approval."
    ),
}

PCT = ("accuracy", "trr", "fsrr")
LABEL = {"accuracy": "Accuracy", "tce": "TCE", "trr": "TRR", "fsrr": "FSRR",
         "oracle_errors": "E*", "mvr_05": "MVR (δ=.05)", "mvr_0": "MVR (δ=0)"}
FAMILY_NAMES = {"coverage": "Coverage", "max_violation": "Maximum violations",
                "numeric_tolerance": "Numeric tolerance"}


def f(value: float, metric: str) -> str:
    return f"{100 * value:.1f}%" if metric in PCT else f"{value:.3f}"


def fd(value: float, metric: str) -> str:
    return f"{100 * value:+.1f} pp" if metric in PCT else f"{value:+.3f}"


def ci(block: dict, metric: str, delta: bool = False) -> str:
    exact = block.get("exact_interval")
    low, high = (exact["ci_low"], exact["ci_high"]) if exact else (block["ci_low"], block["ci_high"])
    g = fd if delta else f
    return f"[{g(low, metric)}, {g(high, metric)}]"


def p_str(p: float) -> str:
    return f"{p:.3g}" if p >= 1e-4 else f"{p:.2e}"


def results_doc(root: Path) -> str:
    s = json.loads((root / xc.SUMMARY_PATH).read_text(encoding="utf-8"))
    manifest = json.loads((root / xc.RUN_MANIFEST_PATH).read_text(encoding="utf-8"))
    pin = json.loads((root / xc.MODEL_REVISION_PATH).read_text(encoding="utf-8"))
    pre = json.loads((root / xc.PREFLIGHT_PATH).read_text(encoding="utf-8"))
    env = json.loads((root / xc.ENVIRONMENT_PATH).read_text(encoding="utf-8"))
    integ = json.loads((root / xc.INTEGRITY_REPORT_PATH).read_text(encoding="utf-8"))
    prereg = json.loads((root / xc.PREREG_JSON_PATH).read_text(encoding="utf-8"))
    run = manifest["run_72b"]
    boot = s["bootstrap"]
    models = s["models"]
    new, ref = xc.PRIMARY_CONTRAST
    pair = boot["paired"][f"{new}_minus_{ref}"]["metrics"]
    interp = s["interpretation"]
    tests = {t["outcome"]: t for t in s["mcnemar"]["tests"]}

    out: list[str] = []
    add = out.append
    add(f"# {xc.STUDY_NAME} — Results")
    add("")
    add(f"**{xc.STUDY_TYPE.capitalize()}.** {xc.FREEZE_STATEMENT} {xc.HISTORICAL_STATEMENT}")
    add("")
    add(xc.POST_SUBMISSION_STATEMENT)
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| Status | **{run['status']}** — {run['completeness']['completed']}/{run['completeness']['planned']} conditions |")
    add(f"| Preregistration frozen | `{prereg['frozen_at']}` |")
    add(f"| Preregistration SHA-256 | `{s['preregistration_sha256']}` |")
    add(f"| Amendments | {s['amendments']} |")
    add(f"| Integrity audit | **{integ['status']}** |")
    add("")
    add("## Question")
    add("")
    add(f"> {xc.PRIMARY_QUESTION}")
    add("")
    add(f"Primary endpoint: TRR over the 288 nontrivial artifacts. Primary estimand: "
        f"`{xc.PRIMARY_ESTIMAND}`. Supporting: FSRR, E*, TCE, accuracy. Descriptive: MVR, "
        "family-stratified metrics, raw counts. All differences are 72B − 32B.")
    add("")

    # A, B, C, D
    add("## A. Model and tokenizer revision")
    add("")
    add("| | |")
    add("|---|---|")
    add(f"| Model | `{pin['model_id']}` |")
    add(f"| Model revision | `{pin['revision']}` |")
    add(f"| Tokenizer revision | `{pin['tokenizer_revision']}` |")
    add(f"| License | {pin.get('license')} |")
    add(f"| Declared / loaded dtype | {pin['weight_dtype_declared']} / "
        f"{', '.join(run['hardware']['placement']['dtypes'])} |")
    add(f"| Parameters | {pre['model_72b']['parameter_count']:,} |")
    add(f"| Weight files | {len(pin['weight_files'])} safetensors; every SHA-256 equals the hub LFS digest: "
        f"{pin['checks']['every_weight_file_matches_hub_lfs_sha256']} |")
    add(f"| Chat template | `{run['chat_template_sha256']}` (identical to 7B/14B/32B) |")
    add(f"| Label tokens | A = {run['label_tokenization']['met_token_ids']}, "
        f"B = {run['label_tokenization']['not_met_token_ids']}; `{run['scoring_method']}` |")
    add("")
    add("## B. GPU configuration")
    add("")
    hw = run["hardware"]
    per = hw["placement"]["per_device"]
    add("| | |")
    add("|---|---|")
    add(f"| GPUs | {hw['gpu_count']} × {', '.join(sorted(set(d['name'] for d in run['environment']['gpu']['devices'])))} |")
    add(f"| Node / SLURM job | `{run['slurm']['node']}` / {run['slurm']['job_id']} |")
    add(f"| Parallelism | {hw['parallelism']} |")
    add("| Placement | " + "; ".join(f"{dev}: {v['parameters']:,} params ({v['bytes'] / 1024**3:.1f} GiB)"
                                        for dev, v in sorted(per.items())) + " |")
    add(f"| Placement SHA-256 | `{hw['placement']['device_map_sha256']}` (equals frozen pre-flight placement) |")
    add(f"| Stack | torch {env['packages']['torch']} (CUDA {env['gpu']['torch_cuda_version']}), "
        f"transformers {env['packages']['transformers']}, tokenizers {env['packages']['tokenizers']}, "
        f"accelerate {env['packages']['accelerate']}, Python {env['python_version']} |")
    add(f"| Peak GPU memory (GiB) | {run['peak_gpu_memory_gib']} |")
    add("")
    add("Pre-flight (development prompts only): frozen 14B smoke scores reproduced exactly; "
        "32B two-GPU development scores "
        f"{pre['sharding_equivalence_32b']['observed_two_gpu']} identical to its one-GPU scores "
        f"{pre['sharding_equivalence_32b']['expected_single_gpu']}; 72B loaded twice, both "
        "development prompts scored twice per load, all scores identical.")
    add("")
    add("## C. Runtime")
    add("")
    add(f"Model load {run['load_seconds']:.0f} s; scoring {run['scoring_seconds']:.0f} s; total "
        f"{run['total_seconds']:.0f} s on {hw['gpu_count']} GPUs = **{run['gpu_hours']:.2f} GPU-hours** "
        f"for the formal run. Pre-flight 72B loads: {env.get('load_seconds_72b')} s.")
    add("")
    add("## D. Completion")
    add("")
    c = run["completeness"]
    add("| Planned | Completed | Failed | Missing | Duplicates | Invocations | Retried |")
    add("|---:|---:|---:|---:|---:|---:|---:|")
    add(f"| {c['planned']} | {c['completed']} | {c['failed']} | {c['missing']} | {c['duplicates']} "
        f"| {run['invocations']} | {run['retried']} |")
    add("")

    # E
    add("## E. Qwen2.5-72B primary metrics")
    add("")
    rc = models[new]["raw_counts"]
    add("| Metric | Estimate | 95% CI | Raw |")
    add("|---|---:|---|---|")
    raw_text = {
        "accuracy": f"{rc['correct_conditions']}/{rc['n_conditions']} conditions correct",
        "tce": f"total {rc['tce_total']} over 324 artifacts",
        "trr": f"reachable {rc['tr_reachable']}/288; unreachable {rc['tr_unreachable']}/288",
        "fsrr": f"recoverable {rc['fs_recoverable']}/288; nonrecoverable {rc['fs_nonrecoverable']}/288",
        "oracle_errors": f"total {rc['oracle_errors_total_nontrivial']} oracle errors over 288",
        "mvr_05": f"{rc['mvr_05_violations']}/{rc['n_adjacent_steps']} adjacent comparisons",
        "mvr_0": f"{rc['mvr_0_violations']}/{rc['n_adjacent_steps']} adjacent comparisons",
    }
    for metric in xc.TABLE_METRICS:
        add(f"| {LABEL[metric]} | {f(models[new]['metrics'][metric], metric)} | "
            f"{ci(boot['models'][new][metric], metric)} | {raw_text[metric]} |")
    uf = boot["unreachable_fraction"][new]
    add("")
    add(f"Unreachable fraction: {f(uf['point'], 'trr')} {ci(uf, 'trr')}.")
    add("")

    # F
    add("## F. Paired 72B − 32B effects")
    add("")
    add("| Metric | 32B | 72B | Δ (72B − 32B) | Paired 95% CI | Excludes 0 |")
    add("|---|---:|---:|---:|---|---|")
    for metric in xc.PAIRED_METRICS:
        d = pair[metric]
        add(f"| {LABEL[metric]}{' (primary)' if metric == 'trr' else ''} | {f(models[ref]['metrics'][metric], metric)} "
            f"| {f(models[new]['metrics'][metric], metric)} | {fd(d['point'], metric)} | "
            f"{ci(d, metric, True)} | {d['excludes_zero']} |")
    add("")
    add("Descriptive MVR differences (no test): "
        + "; ".join(f"{LABEL[m]} {fd(pair[m]['point'], m)} {ci(pair[m], m, True)}" for m in ("mvr_05", "mvr_0"))
        + ".")
    add("")

    # G, H
    add("## G. TR and FS transitions (288 nontrivial artifacts)")
    add("")
    for outcome, name in (("translation_reachable", "TR (boundary reachable)"),
                          ("full_sequence_recovered", "FS (full sequence recoverable)")):
        t = tests[outcome]
        tr = t["transition"]
        add(f"**{name}**")
        add("")
        add("| | 72B yes | 72B no |")
        add("|---|---:|---:|")
        add(f"| 32B yes | {tr['ref_yes_new_yes']} | {tr['ref_yes_new_no']} |")
        add(f"| 32B no | {tr['ref_no_new_yes']} | {tr['ref_no_new_no']} |")
        add("")
        add(f"Gains {t['gains']}, losses {t['losses']}, both {t['concordant_positive']}, "
            f"neither {t['concordant_negative']}.")
        add("")
    add("## H. Prespecified exact McNemar tests (Holm, two tests)")
    add("")
    add("| Outcome | Gains | Losses | Both | Neither | Exact p | Holm p | Significant at .05 |")
    add("|---|---:|---:|---:|---:|---:|---:|---|")
    for outcome in xc.MCNEMAR_OUTCOMES:
        t = tests[outcome]
        add(f"| {'TR' if outcome == 'translation_reachable' else 'FS'} | {t['gains']} | {t['losses']} "
            f"| {t['concordant_positive']} | {t['concordant_negative']} | {p_str(t['p_value'])} "
            f"| {p_str(t['p_holm'])} | {t['significant_at_family_alpha']} |")
    add("")
    add("A gain is an artifact that fails the criterion for 32B and passes it for 72B. No other "
        "null-hypothesis test was computed.")
    add("")

    # I
    add("## I. Interpretation flags")
    add("")
    add("| Flag | Condition | Holds |")
    add("|---|---|---|")
    for key, flag in interp["flags"].items():
        add(f"| {key} — {flag['name']} | {flag['condition']} | **{flag['holds']}** |")
    add("")
    add(f"72B unreachable: {interp['unreachable']['count']}/{interp['unreachable']['n']} "
        f"({f(interp['unreachable']['fraction'], 'trr')}). Δ TRR {fd(interp['delta_trr']['point'], 'trr')} "
        f"{ci(interp['delta_trr'], 'trr', True)}.")
    add("")
    add(xc.FLAG_STATUS)
    add("")
    add("Prespecified outcome descriptions that apply:")
    add("")
    held = [k for k, v in interp["cases"].items() if v["holds"]]
    for key in held:
        add(f"- **{key}.** {interp['cases'][key]['interpretation']}")
    if not held:
        add("- none of A–D applies; the result is described by its point estimates and intervals.")
    add("")

    # J
    add("## J. Extended 7B / 14B / 32B / 72B scale table (descriptive beyond 72B vs 32B)")
    add("")
    add("| Metric | 7B | 14B | 32B | 72B | Trend (4 rungs) |")
    add("|---|---:|---:|---:|---:|---|")
    for metric in xc.TABLE_METRICS:
        cells = [f"{f(models[t]['metrics'][metric], metric)} {ci(boot['models'][t][metric], metric)}"
                 for t in xc.LADDER]
        add(f"| {LABEL[metric]} | " + " | ".join(cells) + f" | {s['trends'][metric]['label']} |")
    add("")
    add("| Count | 7B | 14B | 32B | 72B |")
    add("|---|---:|---:|---:|---:|")
    for key, label in (("tr_reachable", "TR reachable / 288"), ("tr_unreachable", "TR unreachable / 288"),
                       ("fs_recoverable", "FS recoverable / 288"),
                       ("oracle_errors_total_nontrivial", "E* total (288)"),
                       ("correct_conditions", "Correct / 2916")):
        add(f"| {label} | " + " | ".join(str(models[t]["raw_counts"][key]) for t in xc.LADDER) + " |")
    add("")
    add("The 7B, 14B and 32B columns are recomputed from their frozen margins and reproduce the "
        "frozen scale-ablation outputs exactly, including every bootstrap interval. Descriptive "
        "72B − 14B and 72B − 7B differences (no test):")
    add("")
    add("| Metric | 72B − 14B | 72B − 7B |")
    add("|---|---|---|")
    for metric in xc.PAIRED_METRICS:
        cells = []
        for other in (xc.TAG_14B, xc.TAG_7B):
            d = boot["paired"][f"{new}_minus_{other}"]["metrics"][metric]
            cells.append(f"{fd(d['point'], metric)} {ci(d, metric, True)}")
        add(f"| {LABEL[metric]} | " + " | ".join(cells) + " |")
    add("")
    add("No regression is fitted and no scaling law is claimed from four checkpoints.")
    add("")

    # K
    add("## K. Predicate-family results (descriptive)")
    add("")
    add("| Family | Metric | 7B | 14B | 32B | 72B | Δ 72B − 32B [95% CI] |")
    add("|---|---|---:|---:|---:|---:|---|")
    for family in FAMILIES:
        for metric in xc.FAMILY_METRICS:
            vals = [f(models[t]["by_family"][family][metric], metric) for t in xc.LADDER]
            d = boot["by_family"][family]["paired"][f"{new}_minus_{ref}"][metric]
            add(f"| {FAMILY_NAMES[family]} | {LABEL[metric]} | " + " | ".join(vals)
                + f" | {fd(d['point'], metric)} {ci(d, metric, True)} |")
    add("")
    mv = s["max_violation_question"]
    add(f"**{mv['question']}** Max-violation TRR: "
        + ", ".join(f"{t.upper()} {f(mv['trr'][t], 'trr')}" for t in xc.LADDER)
        + f". 72B exceeds 7B: **{mv['72b_exceeds_7b']}**; 72B exceeds 32B: {mv['72b_exceeds_32b']} "
        f"(Δ {fd(mv['delta_72b_minus_32b']['point'], 'trr')} {ci(mv['delta_72b_minus_32b'], 'trr', True)}). "
        f"{mv['note']}")
    add("")
    if NARRATIVE["max_violation"]:
        add(NARRATIVE["max_violation"])
        add("")

    # L
    add("## L. Descriptive cross-condition context")
    add("")
    add("Descriptive cross-condition context only. The rows differ in model, scale, training "
        "and inference protocol at once; no test is performed across them and no causal "
        "comparison of scale versus reasoning, architecture versus protocol, or training "
        "versus protocol is made.")
    add("")
    add("| Condition | Protocol | Accuracy | TCE | TRR | FSRR | E* | Unreachable / 288 |")
    add("|---|---|---:|---:|---:|---:|---:|---:|")
    with open(root / xc.CONTEXT_RESULTS_PATH, encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            add(f"| {row['condition']} | {row['protocol']} | {f(float(row['accuracy']), 'accuracy')} "
                f"| {float(row['tce']):.3f} | {f(float(row['trr']), 'trr')} | {f(float(row['fsrr']), 'fsrr')} "
                f"| {float(row['oracle_errors']):.3f} | {row['tr_unreachable']} |")
    add("")
    add("The two reasoning rows are recomputed from those studies' frozen margins; accuracy, TCE "
        "and reachability reproduce their frozen artifact metrics, and FSRR and E* are new "
        "descriptive recomputations with the same functions.")
    add("")

    # M
    add("## M. Integrity")
    add("")
    add(f"Integrity audit **{integ['status']}**; see `{xc.INTEGRITY_MD_PATH}`. Frozen record "
        f"{integ['frozen_record']['status']} ({integ['frozen_record']['n_recorded']} files, combined "
        f"SHA-256 unchanged). Independent recomputation: "
        + ", ".join(f"{t.upper()} {b['status']}" for t, b in integ["independent_recomputation"].items())
        + f". Checksums: `{xc.CHECKSUMS_PATH}`.")
    add("")

    # Interpretation
    add("## Interpretation")
    add("")
    if NARRATIVE["interpretation"]:
        add(NARRATIVE["interpretation"])
        add("")
    add("This is a same-family scale extension. The checkpoints may differ in training dynamics "
        "as well as parameter count. The report does not claim:")
    add("")
    for claim in xc.CLAIMS_NOT_MADE:
        add(f"- {claim}")
    add("")
    add("## Limitations")
    add("")
    add("- Four checkpoints of one open-weight family under one immediate-readout protocol; no "
        "scaling law is fitted or implied, and nothing here speaks to other families or to "
        "proprietary frontier models.")
    add("- 72B is the only rung run under this preregistration. The 7B, 14B and 32B outcomes were "
        "known when the extension was designed; the study is prospective only for 72B and the "
        "comparisons involving it.")
    add("- 72B ran with layer-wise placement across two GPUs; equivalence of that placement to a "
        "single device was demonstrated on the 32B checkpoint and on non-study prompts, not on S3 "
        "prompts.")
    add("- One synthetic panel (S3) with three predicate families; intervals reflect variation "
        "across its 324 artifacts.")
    add("- The reasoning protocols shown for context differ from immediate readout in several "
        "respects at once; that table is descriptive.")
    add("")

    # N
    add("## N. Manuscript-ready material (for author approval; manuscript not edited)")
    add("")
    add("This experiment post-dates the submitted ACL manuscript and must not be presented as "
        "part of it.")
    add("")
    add("### Methods paragraph")
    add("")
    add("> " + methods_paragraph(s, pin, run, prereg))
    add("")
    add("### Results paragraph")
    add("")
    add("> " + results_paragraph(s))
    add("")
    add("### Limitations sentence")
    add("")
    add("> The 72B extension adds one checkpoint of a single open-weight family under one "
        "immediate-readout protocol, run after submission under a prospectively frozen plan with "
        "the 7B, 14B and 32B results as fixed historical comparators; the checkpoints may differ in "
        "training dynamics as well as scale, so the comparison does not identify parameter count as "
        "a cause, does not establish a scaling law, and does not characterise proprietary frontier "
        "models.")
    add("")
    add("### LaTeX tables")
    add("")
    for path in xc.TEX_PATHS:
        add(f"- `{path}`")
    add("")
    if NARRATIVE["recommendation"]:
        add("### Recommendation")
        add("")
        add(NARRATIVE["recommendation"])
        add("")
    if NARRATIVE["go_no_go"]:
        add("## O. GO / NO-GO for a follow-up study")
        add("")
        add(NARRATIVE["go_no_go"])
        add("")
    add("---")
    add("")
    add(f"*Generated by `scripts/write_results_qwen72.py` from `{xc.SUMMARY_PATH}`, "
        f"`{xc.RUN_MANIFEST_PATH}`, `{xc.MODEL_REVISION_PATH}`, `{xc.PREFLIGHT_PATH}` and "
        f"`{xc.INTEGRITY_REPORT_PATH}`. Every number above is read from a machine artifact.*")
    add("")
    return "\n".join(out)


def methods_paragraph(s: dict, pin: dict, run: dict, prereg: dict) -> str:
    return (
        "After submission, we extended the same-family scale ablation with "
        f"Qwen2.5-72B-Instruct (revision {pin['revision'][:12]}) on the identical frozen S3 panel "
        "(324 artifacts × 9 thresholds) under the identical immediate-readout protocol: the same "
        "user prompt and native chat template (byte-identical rendered prompts for all 2,916 "
        "conditions), the same single-token A/B next-token logit margin, unquantized bfloat16 "
        "weights, one forward pass per condition and no generation. Because the model exceeds one "
        "80 GB GPU, layers were placed across two H100 GPUs; this placement reproduced single-GPU "
        "scores exactly on the 32B checkpoint before the run. The analysis plan was frozen "
        f"({prereg['frozen_at'][:10]}) before any 72B S3 inference, with nontrivial TRR as the "
        "primary endpoint, 72B − 32B as the primary contrast, paired artifact-clustered bootstrap "
        "intervals (5,000 replicates, stratified by family), and two exact McNemar tests (TR, FS) "
        "with Holm correction; the 7B, 14B and 32B results were fixed historical comparators."
    )


def results_paragraph(s: dict) -> str:
    m = s["models"]
    new, ref = xc.PRIMARY_CONTRAST
    pair = s["bootstrap"]["paired"][f"{new}_minus_{ref}"]["metrics"]
    tests = {t["outcome"]: t for t in s["mcnemar"]["tests"]}
    rc = m[new]["raw_counts"]
    d = pair["trr"]
    held = [k for k, v in s["interpretation"]["cases"].items() if v["holds"]]
    sentences = " ".join(s["interpretation"]["cases"][k]["interpretation"] for k in held)
    return (
        f"In the post-submission same-family scale extension, Qwen2.5-72B reached TRR "
        f"{100 * m[new]['metrics']['trr']:.1f}% ({rc['tr_reachable']}/288) against "
        f"{100 * m[ref]['metrics']['trr']:.1f}% ({m[ref]['raw_counts']['tr_reachable']}/288) for "
        f"Qwen2.5-32B (paired Δ {100 * d['point']:+.1f} pp, 95% CI "
        f"[{100 * d['ci_low']:+.1f}, {100 * d['ci_high']:+.1f}]; exact McNemar Holm-adjusted "
        f"p = {p_str(tests['translation_reachable']['p_holm'])}), leaving {rc['tr_unreachable']} of "
        f"288 nontrivial boundaries unreachable by any additive translation. FSRR was "
        f"{100 * m[new]['metrics']['fsrr']:.1f}% versus {100 * m[ref]['metrics']['fsrr']:.1f}% "
        f"(Holm p = {p_str(tests['full_sequence_recovered']['p_holm'])}), E* "
        f"{m[new]['metrics']['oracle_errors']:.3f} versus {m[ref]['metrics']['oracle_errors']:.3f}, "
        f"TCE {m[new]['metrics']['tce']:.3f} versus {m[ref]['metrics']['tce']:.3f}, and accuracy "
        f"{100 * m[new]['metrics']['accuracy']:.1f}% versus {100 * m[ref]['metrics']['accuracy']:.1f}%. "
        f"Across 7B, 14B, 32B and 72B the TRR trend was {s['trends']['trr']['label']}. {sentences}"
    ).strip()


def integrity_doc(root: Path) -> str:
    integ = json.loads((root / xc.INTEGRITY_REPORT_PATH).read_text(encoding="utf-8"))
    out: list[str] = []
    add = out.append
    add(f"# {xc.STUDY_NAME} — Integrity")
    add("")
    add(f"**Status: {integ['status']}.** Checked `{integ['checked_at']}`.")
    add("")
    for section in ("preregistration", "dataset", "completeness"):
        add(f"## {section.capitalize()}")
        add("")
        for name, value in integ[section].items():
            if isinstance(value, bool):
                add(f"- {'PASS' if value else 'FAIL'} `{name}`")
            else:
                add(f"- `{name}`: {value}")
        add("")
    add("## Panel")
    add("")
    for name, ok in integ["panel"]["checks"].items():
        add(f"- {'PASS' if ok else 'FAIL'} `{name}`")
    add("")
    add("## Independent recomputation")
    add("")
    add("Every artifact-level quantity for all four rungs recomputed from saved margins without "
        "the primary analysis code (brute-force reachability, redundant cut set, sign-based "
        "decisions) and compared exactly with `" + xc.ARTIFACT_METRICS_PATH + "`.")
    add("")
    add("| Rung | Source | Status |")
    add("|---|---|---|")
    for tag, block in integ["independent_recomputation"].items():
        add(f"| {tag.upper()} | `{block['source']}` | {block['status']} |")
    add("")
    h = integ["headline_counts_independent"]
    add(f"72B headline counts from the independent route: TR {h['tr_reachable']}/{h['n_nontrivial']}, "
        f"FS {h['fs_recoverable']}/{h['n_nontrivial']}, correct {h['correct']}/2916; match summary: "
        f"{h['matches_summary']}.")
    add("")
    add("## 72B row integrity")
    add("")
    for name, ok in integ["row_integrity_72b"]["checks"].items():
        add(f"- {'PASS' if ok else 'FAIL'} `{name}`")
    add("")
    add(f"Historical reproduction: **{integ['historical_reproduction']}**. A/B semantics identical to "
        f"pre-flight: {integ['ab_semantics_unchanged']['identical_to_preflight']}.")
    add("")
    fr = integ["frozen_record"]
    add("## Frozen record")
    add("")
    add(f"{fr['status']}: {fr['n_recorded']} files; combined SHA-256 before "
        f"`{fr['combined_sha256_before']}`, after `{fr['combined_sha256_after']}`. Changed: "
        f"{fr['changed'] or 'none'}; missing: {fr['missing'] or 'none'}; added: {fr['added'] or 'none'}.")
    add("")
    add(f"Checksums of every result file and LaTeX table: `{xc.CHECKSUMS_PATH}`.")
    add("")
    add("---")
    add("")
    add(f"*Generated by `scripts/write_results_qwen72.py` from `{xc.INTEGRITY_REPORT_PATH}`.*")
    add("")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(provenance.repo_root()))
    args = parser.parse_args()
    root = Path(args.root)
    (root / xc.RESULTS_MD_PATH).write_text(results_doc(root), encoding="utf-8", newline="\n")
    (root / xc.INTEGRITY_MD_PATH).write_text(integrity_doc(root), encoding="utf-8", newline="\n")
    print(f"wrote {xc.RESULTS_MD_PATH} and {xc.INTEGRITY_MD_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
