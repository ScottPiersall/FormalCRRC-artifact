# IBM Granite-4.2-30B (prospectively specified extension, not blinded)

`ibm-granite/granite-4.2-30b` at `9e668ce1c538387ef24d3644e9b0606647762636`, on all 2,916 S3 conditions, using the immediate readout of the two label logits (bf16).

- **Order of events:** the model was chosen and recorded (`selection/`), then the preflight was run (`preflight/`), the protocol was frozen (`frozen/`), and the main run followed. The first-ranked model was used.
- **Results:** accuracy 75.9%; TRR 58.3% (168/288); FSRR 57.6%. Of the 120 unrecoverable boundaries, 100 are strict inversions and 20 are bf16 ties. TRR is 10.4 pp higher than Qwen2.5-14B's (95% CI [5.3, 15.4]).
- **Limits:** S3 is a reused panel, so comparisons are descriptive. For 33.2% of conditions, the model's top token was neither label; the readout compares the two labels' logits regardless.
- **Reproduce:** `python -I scripts/arr_contemporary_judges/c1_analyze.py .` from `reproduction/`.
