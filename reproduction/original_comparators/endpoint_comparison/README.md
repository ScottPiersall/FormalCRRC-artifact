# Endpoint comparator (post hoc; Tables 6, 27 and 28)

This compares exact boundary recoverability with a simpler check: does a judge's verdict change in the expected direction from the most lenient threshold (s = 0) to the strictest (s = 8)? Both use the same S3 scores. It covers only the strict-versus-lenient part of Weng, Feng and Xie (2026), *Beyond Accuracy: Policy Invariance as a Reliability Test for LLM Safety Judges*, not their full score. No new inference was run.

- **Directional consistency** (`R_dir`): of the artifacts whose verdict changes, the share that change from "met" to "not met". Gemma: 68/72 = 94.4%.
- **Unrecoverable given the expected change:** of the nontrivial artifacts with that expected change, the share whose boundary is unrecoverable. Gemma: 26/68 = 38.2%.

`frozen_spec/` has the specification, frozen before the results were computed, and an earlier draft with a formatting defect, kept for the record. The results match their original recorded hashes. In the script, only the hard-coded paths changed; they are now command-line arguments.

**Reproduce**, from `reproduction/`: `python -I original_comparators/endpoint_comparison/run_with_pandas.py artifacts/day3 OUT_DIR`. This runs the analysis script with pandas as the file reader. The original reader, `mini_parquet.py`, is included but needs extra packages.
