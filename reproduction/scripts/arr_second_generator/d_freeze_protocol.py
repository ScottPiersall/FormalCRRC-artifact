"""Freeze the Phase 2D protocol BEFORE candidate generation (requires harness regression PASS and generator preflight).

Writes artifacts/arr_second_generator/frozen/phase2d_protocol.json + .sha256 and gen/frozen/generation_freeze.json
(the subset the GPU generation worker verifies). Usage: python -I d_freeze_protocol.py <repo_root> <gen_dir_local_copy>
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

root, gen = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
A = root / "artifacts/arr_second_generator"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
reg = read(A / "harness_regression_result.json")
pre = read(gen / "preflight.json")
assert reg["verdict"] == "PASS", "harness regression must pass first"
assert pre["study_prompts_generated"] == 0 and pre["renderings_verified"] == 276 and pre["mock_repeat_identical"]
S = "scripts/arr_second_generator/"
code = {S + f: sha(root / S / f) for f in ("d_generate.py", "d_truth.py", "d_build_package.py", "package_gates.py", "d_native.py",
                                           "d_analyze.py", "d_regression_check.py", "d_gen_requests.py", "d_freeze_protocol.py")}
code["scripts/arr_rts_component_ablation/analyze_a2.py"] = sha(root / "scripts/arr_rts_component_ablation/analyze_a2.py")
gen_files = {"requests.json": sha(gen / "requests.json"), "model_inventory.json": sha(gen / "model_inventory.json"),
             "preflight.json": sha(gen / "preflight.json")}
P = {
 "study": "FormalCRRC ARR 9437 Phase 2D: second-generator MBPP+ sensitivity study",
 "label": "POST-SUBMISSION, PROSPECTIVELY FROZEN, NOT BLINDED, REUSED 276-TASK PANEL",
 "frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "amendments": 0,
 "authorization": "[authorization note redacted for public release]",
 "historical_outcomes_known": "Original Mistral-generator results (n=33 partial; Qwen accuracy 52.86->65.66, FSRR 48.48->27.27, E* .758->1.545) known.",
 "outcomes_seen_before_freeze": "None for Phase 2D. Harness regression re-executed the ORIGINAL Mistral candidates (truth reproduced). "
                                 "Generator preflight generated only a mock non-study prompt. Tokenization regression on original Qwen rows.",
 "source_authentication": {"stage_A_manifest": "955a7d1dc03562f9fc0563a0d09f9765a599efce1c651b23a1cc00bc029d90fa (24/24)",
                           "stage_B_manifest": "ae2cb62e9aabd7fd906aabae51f1c959c94afec316e69b10f8d8ab2b6fd07e28 (60/60)",
                           "harness_regression": {k: reg[k] for k in ("tasks_reexecuted", "exact_matches", "verdict")}},
 "generator": {"model_id": "meta-llama/Llama-3.1-8B-Instruct", "revision": "0e9e39f249a16976918f6564b8830bc894c89659",
               "selection_record_sha256": sha(A / "selection/model_selection.json"), "engine": "HF Transformers (env versions in preflight)",
               "environment": pre["environment"], "dtype": "bfloat16", "attention": "sdpa", "quantization": None,
               "decoding": "greedy do_sample=False, max_new_tokens=1024, torch.manual_seed(original per-task seed 20260914), n=1",
               "prompt": "ORIGINAL Stage A user_message per task (user_sha256 re-checked), user-only native template, add_generation_prompt=True",
               "wrapper_difference": "Llama 3.1 native template prepends its fixed default system header ('Cutting Knowledge Date: December 2023 / Today Date: 26 Jul 2024'); Mistral's template had none. User message bytes unchanged.",
               "extraction": "ORIGINAL extract_code: first python/py fence, else first untagged fence, else full text; strip + LF; no repair",
               "failures": "empty/syntax/truncated/missing entry point preserved and evaluated; never regenerated; begun requests never retried",
               "candidates_frozen_before_truth": True},
 "truth": {"tasks": 276, "tests_per_task": 8, "tests": "ORIGINAL frozen tests (Stage B data/truth_inputs.json inputs/expected, bound to data/tasks.json 93e2e91d...)",
           "harness": "ORIGINAL truth_programs WORKER/SUPERVISOR (aab05c23...), invoke/execute logic of truth.py (d46f0a05...)",
           "image": "python@sha256:80f5d259a5969c86f6c92145d572de4a68c68e0edd28d4367dec0fb411b42af3 (obtained by digest pull 2026-11-27; Id verified)",
           "sandbox": "network none, read-only, cap-drop ALL, no-new-privileges, uid 65534, pids 32, 768m, 1 CPU, tmpfs 64m noexec; never on host",
           "rule": "z = sum of 8 pass bits if both verifiers agree, else unreliable (missing, never 0); <=3 infrastructure attempts",
           "host_adaptations": ["WSL distro 'Ubuntu' (original 'Ubuntu-24.04')", "image presence inspected via python@sha256 reference"],
           "truth_frozen_before_judge": True},
 "judge": {"model_id": "Qwen/Qwen2.5-14B-Instruct", "revision": "cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8",
           "template": "original (primary code rubric)", "protocols": ["same_engine_immediate", "corrected_RTS_v2"],
           "conditions": "276 tasks x 9 thresholds x 2 protocols = 4,968", "readout_primary": "bare A vs B (union readout recorded, sensitivity)",
           "implementation": "ORIGINAL Stage B pipeline.py, backend.py (version-string adaptation only), ledger.py, worker.py, runtime/scoring_core.py (a39beed9...), runtime/prompt_builder.py; vLLM 0.28.0 engine settings unchanged; RTS greedy temperature 0, max 8192, stop FINAL:",
           "excluded": "no explicit template, no count control, no Mistral judge, no second judge, no HumanEval",
           "tokenization_regression": "4,968/4,968 original Qwen rows re-rendered identically (prompt hash, token ids, answer paths)",
           "seed_rule_study_id": "arr_phase2d_llama31_8b_generator_v1 (temperature 0; seeds do not affect greedy outputs)"},
 "analysis": {"script": S + "d_analyze.py", "primary_population": "naturally occurring partial programs 1<=z<=7, paired by task",
              "primary_contrasts": "RTS - immediate: accuracy, FSRR, oracle_errors (E*) for judge qwen, template original, readout bare",
              "tests": "accuracy and E*: two-sided task-paired studentized bootstrap-t (9,999 PCG64, seed 20260914; degenerate -> NA); FSRR: exact conditional McNemar (original primary test)",
              "multiplicity": "Holm over the THREE new-generator contrasts (original study used a SIX-test family across two judges; not comparable as significance)",
              "missing": "complete-paired estimates + original identification bounds; invalid/missing never imputed; accuracy bounds count missing as incorrect/correct",
              "small_n": "if partial programs < 30: emphasise low precision, descriptive interpretation; if 0: primary endpoints unavailable",
              "no_extension": "no sample-size extension or regeneration after outcomes",
              "secondary": "strata all/partial/z0/z8/nonconstant; TCE, exact boundary, TRR, inversion vs tie, marker-only rate; per-task changes; leave-one-out; Phase 2B code cross-check",
              "historical_comparison": "descriptive only (different programs and partial subsets); no causal generator claim",
              "pooled_analysis": "not performed (not prespecified as feasible)"},
 "resources": {"GPU_cap_hours": 12, "max_concurrent_H100": 4, "inference_cutoff_utc": "2026-11-29T17:00:00Z (noon US Eastern)",
               "stop_rule": "at cap or cutoff stop and report incomplete; no extensions, no outcome-driven reruns"},
 "generator_preflight": {"attempt_1_job_1254254": "mock prompt generated twice; repeat NOT token-identical (cold-start first call, 5.6 tok/s incl. warm-up)",
                         "attempt_2_job_1254259": pre.get("mock_runs"),
                         "decision": "Original generation settings kept unchanged (no deterministic-algorithm flags added, as the original did not use them). "
                                     "Run-to-run GPU nondeterminism is disclosed as a limitation; each task is generated once and never regenerated.",
                         "attempt_1_record_sha256": sha(gen / "preflight_attempt1/preflight.json")},
 "code_sha256": code, "generation_files_sha256": gen_files,
 "harness_regression_result_sha256": sha(A / "harness_regression_result.json"),
}
fz = A / "frozen"
fz.mkdir(exist_ok=True)
pj = fz / "phase2d_protocol.json"
if pj.exists():
    raise SystemExit("protocol already frozen")
pj.write_text(json.dumps(P, indent=1))
ph = sha(pj)
(fz / "phase2d_protocol.sha256").write_text(f"{ph}  phase2d_protocol.json\n")
gf = gen / "frozen"
gf.mkdir(exist_ok=True)
G = dict(frozen_utc=P["frozen_utc"], protocol_sha256=ph, amendments=0, files=gen_files)
(gf / "generation_freeze.json").write_text(json.dumps(G, indent=1))
(gf / "generation_freeze.sha256").write_text(f"{sha(gf / 'generation_freeze.json')}  generation_freeze.json\n")
print("frozen", P["frozen_utc"], ph)
