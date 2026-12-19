# FormalCRRC vs. Weng Principle-2 comparative analysis

Frozen comparison specification SHA-256: `0b3520910ef6d40c720975efbb5dabe4bccea6b271e6023b695bd9819f5ef655`. No new model inference was performed. The analysis instantiates only Weng et al. Principle 2 (strict-to-lenient threshold invariance), not the complete Policy Invariance Score.

## Primary results

| Judge | Endpoint flip rate | R_dir | Transition sensitivity (288) | TRR (288) | Expected endpoint transition but TR=0 | TR=0 among endpoint-positive |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-14B | 36.4% | 81.4% | 33.3% | 47.9% | 11/288 (3.8%) | 11.5% |
| Llama-3.1-8B | 9.9% | 0.0% | 0.0% | 27.1% | 0/288 (0.0%) | NA |
| Mistral-7B | 18.2% | 72.9% | 14.9% | 33.3% | 19/288 (6.6%) | 44.2% |
| Gemma-2-9B | 22.2% | 94.4% | 23.6% | 60.4% | 26/288 (9.0%) | 38.2% |

## Exact endpoint/reachability cross-tabulations (nontrivial boundaries only)

- **Qwen2.5-14B:** expected endpoint transition + reachable = 85; expected endpoint transition + unreachable = 11; no expected endpoint transition + reachable = 53; no expected endpoint transition + unreachable = 139.
- **Llama-3.1-8B:** expected endpoint transition + reachable = 0; expected endpoint transition + unreachable = 0; no expected endpoint transition + reachable = 78; no expected endpoint transition + unreachable = 210.
- **Mistral-7B:** expected endpoint transition + reachable = 24; expected endpoint transition + unreachable = 19; no expected endpoint transition + reachable = 72; no expected endpoint transition + unreachable = 173.
- **Gemma-2-9B:** expected endpoint transition + reachable = 42; expected endpoint transition + unreachable = 26; no expected endpoint transition + reachable = 132; no expected endpoint transition + unreachable = 88.

## Interpretation

The comparison is designed to determine whether a coarse strict-versus-lenient directional response and exact boundary reachability capture the same evaluator property. The key quantity is the number of nontrivial artifacts that make the expected endpoint transition while the true boundary remains unreachable in the full nine-level margin ordering. Such cases satisfy the coarse directional endpoint behavior but fail the stricter FormalCRRC boundary-representability criterion.

Because the two studies use different domains and operationalizations, these values are not a direct performance comparison with the models reported by Weng et al.; they are a same-data instantiation of their Principle-2 measurement structure on FormalCRRC curves.

## Integrity

All four Analysis-3 TRR and mean-TCE values were independently reconstructed from the frozen source artifacts and matched the existing published-analysis values to <1e-12. No rows were excluded.
