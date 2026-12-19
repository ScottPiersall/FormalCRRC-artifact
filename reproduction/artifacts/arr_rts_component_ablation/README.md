# RTS component ablation (prospectively specified extension, not blinded)

Qwen2.5-14B-Instruct on S3 (324 artifacts x 9 thresholds). All new conditions use one engine and one scorer.

| Condition | What it is | TRR |
|---|---|---:|
| H0 | Historical immediate readout | 47.9% |
| C0 | Immediate readout, common engine | 46.9% |
| C1 | Space-prefixed label tokens | 48.3% |
| C2 | RTS scaffold with empty analysis | 47.2% |
| C3 | Original generated analysis | 90.6% |
| C4 | Analysis from a different artifact | 24.7% |
| C4N | Length-matched neutral text | 44.4% |
| C5a / C5b | Two newly sampled traces (named `C5r1` / `C5r2` in the files) | 90.6% / 89.2% |
| HRTS | Historical RTS | 89.6% |

C3 vs C2: +43.4 pp, 95% CI [37.8, 49.0], 129 gains, 4 losses, Holm p = 7.1e-33.

- **Files:** `frozen/` (preregistration), `manifests/` (donors and seeds), `preflight/` (including scoring inputs), `raw/` (margins and generated traces), `results/` (including per-artifact metrics), `amendments/` (A1, A2, and the partial results from before A2), `code_snapshot/`, `INTEGRITY_REPORT.md`, `REPRODUCTION_VALIDATION.md`.
- **Reproduce:** `python -I scripts/arr_rts_component_ablation/analyze_a2.py .` from `reproduction/`.
- **Limits:** this measures the effect of context, not internal reasoning. The empty scaffold is off-distribution, and C4 and C4N are descriptive controls.
