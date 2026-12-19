# FormalCRRC Qwen2.5-72B Same-Family Scale Extension — Amendment 001

**Runner crash before model load: peak-memory reset on uninitialised devices**

| | |
|---|---|
| Created at (UTC) | `2026-10-15T15:19:47+00:00` |
| Amends freeze | `69e71d81bbef795e04d974b2c92672cf14678395bf22963da431bad41e6aa3f1` (frozen `2026-10-15T08:23:12+00:00`) |
| Machine form | `artifacts/qwen72_scale_extension/amendment_001.json` |
| Machine form SHA-256 | `ace9590a8f4b73be48c535938a37b6b9ac844da24220af2075574034ead7c7f6` |
| 72B S3 inference existed | False |

The original preregistration is preserved byte-identical and still verifies against its checksum.

## 1. The defect

scripts/run_qwen72_inference.py called torch.cuda.reset_peak_memory_stats(i) for each GPU before any CUDA context existed in the process. PyTorch rejects that call ('RuntimeError: Invalid device argument'). The pre-flight never exercised the path because it reset the counters only after a model was already resident. The first formal submission, SLURM job 923112 on <COMPUTE_NODE>, therefore terminated 2 min 32 s after start, inside the 'loading model' step and before the model was loaded, before any prompt was rendered for scoring, and before any S3 condition was scored.

## 2. Why the change is outcome-independent

No 72B S3 score exists: job 923112 raised before loading the model and wrote no result file, partial result, receipt or run record (verified on the cluster). This script refuses to run if any such file exists. The defect and its fix concern operational memory reporting only.

## 3. Exactly what changed

The two-line reset loop is removed from scripts/run_qwen72_inference.py and replaced by a comment; peak-memory counters already start at zero in a fresh process, so the reported peaks are unchanged in meaning. No other file changed. No metric definition, population, contrast, test, bootstrap setting, flag, threshold, protocol element, model revision, placement or hardware configuration changed. The runner's pinned SHA-256 is superseded by the manifest below; every other pinned hash is unchanged.

| File | Status | SHA-256 now in force |
|---|---|---|
| `scripts/analyze_qwen72.py` | unchanged | `eb909bfe4023b3805541c784ed24385f8ae5fc57f94d17240800bb1e94233c41` |
| `scripts/analyze_qwen_scale.py` | unchanged | `9357726db94429ceb2b98457b6ad8cd288ef3f93653bbcb5730f7710a467e8ff` |
| `scripts/run_day3_inference.py` | unchanged | `f5576be477db475fae7328b8bccbb0243f0588d57f78f95912072d2c7475bf79` |
| `scripts/run_qwen72_inference.py` | changed | `8220f516ec6243582ae19c6c216ebbc41222a4c5464164abfd757d474cb4b632` |
| `scripts/verify_qwen72_integrity.py` | unchanged | `44e7d7593ba345c3829bb74db41c2103286b9461a06ff81981875070d8f46ef3` |
| `scripts/verify_qwen_scale_integrity.py` | unchanged | `fddd432090b6441fdbf24f3da8373467e083f69573415ec1c608920faf9af791` |
| `src/formalcrrc/config.py` | unchanged | `4558ccfdcdd55e2ffd7cd30dbd0b06d07fbbcf659dd1bbf5d8dbef7e209efa52` |
| `src/formalcrrc/dataset.py` | unchanged | `8a6cb27c91c8d05ab3c9ca29ec7808ed067b0c7d215044c892bb3e059c240d2d` |
| `src/formalcrrc/day2.py` | unchanged | `5b61a03e18610a3cd646fad4028f89e0c3b95056297c33caf1c89782d087de32` |
| `src/formalcrrc/day2_bootstrap.py` | unchanged | `fd3062c196add2e7af00a227294d95de92c0642ce893f75a26961fa7dfb58993` |
| `src/formalcrrc/day3.py` | unchanged | `213fcd331a67d73b8ec5cdcd30dafa778da9b7d22107c8cd756b8a6ada713cc5` |
| `src/formalcrrc/day3_config.py` | unchanged | `1c9c2cb1aa4462ee29fcc0215078f99acc2de518d74994efe3169620494cbb5c` |
| `src/formalcrrc/metrics.py` | unchanged | `7f9e7909272c7bcbe6f0971d140027088ac8cc7a98a582563c08b8fce570ed39` |
| `src/formalcrrc/predicates.py` | unchanged | `5c119021ffa69d2dc875bb931a249e5f12811fda791227bc0716cb075fc56b68` |
| `src/formalcrrc/prompts.py` | unchanged | `a5350ba6687fecb2d7526677bb31ad12373df58064e1096d1a15603a03308dd4` |
| `src/formalcrrc/provenance.py` | unchanged | `34e1c06f91514642b0bcc1beb946997ad275d2b69030f80d83b6e7df9920bd55` |
| `src/formalcrrc/qwen72_extension.py` | unchanged | `aec048576d5779c8e7c2ef547e5fa387a6c3a04a2eee257c85b6157b5d60a324` |
| `src/formalcrrc/qwen72_extension_config.py` | unchanged | `044b11167002342deeabbc33df46a4f4a70eed5283b64ea61d4511e88710d198` |
| `src/formalcrrc/qwen_scale.py` | unchanged | `0294434fdafad873f72b3e97b240ea575eeefb90964dfa52efc796cdf1496e06` |
| `src/formalcrrc/qwen_scale_config.py` | unchanged | `d267b298b84584947fe587675999f2e54948dce8cf7e880ec01b3deb7d195750` |
| `src/formalcrrc/rts_ablation.py` | unchanged | `aab7694a8564fd5fb8645f3e65552bb07f8f35fe731b0baa4821788b482df2d6` |
| `src/formalcrrc/rts_ablation_bootstrap.py` | unchanged | `ec4fcb12e3414c6c2eeee189bb634b5b0e2f18e3aab61d45c256c0e2f5902a53` |
| `src/formalcrrc/rts_ablation_config.py` | unchanged | `df020c365e4e73d1b3d48868d19967f70b60a9f9c987d903aad6537add2e21f8` |
| `src/formalcrrc/scoring.py` | unchanged | `e9dea77babcb60820ad679226d2d826265fe0d844948163296c71be56510c8d4` |

Pinned tree SHA-256 now in force: `2f635e8c2dd4ae890025633e34a3aad4018dea4ccea43af683c8d214236cfa8f`.

Amendment script SHA-256: `dfed529a6b20249e267b625b9042d88de03b5e78e259eebf5c99b6308e288f34`.

---

*Rendered by `scripts/amend_qwen72_preregistration.py` from the same object as the machine form.*
