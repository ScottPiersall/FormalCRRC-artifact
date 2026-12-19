"""POST HOC verification check (no inference): re-score saved Qwen2.5 S3 immediate and
RTS margins on the coarse grid L=5 (s in {0,2,4,6,8}) and compute nontrivial TRR,
to check the manuscript statement 'Qwen2.5 under RTS reaches 91.3% TRR versus 54.5%
under immediate readout' (Appendix G). Truth/crossing recomputed from formal_truth.
"""
import json
from pathlib import Path
import pandas as pd

import sys  # noqa: E402
MAIN = Path(sys.argv[1])  # reproduction/
OUT = Path(sys.argv[2]) / "coarse_grid_check.json"
rts = pd.read_parquet(MAIN / "artifacts/reason_then_score_ablation/raw_rows.parquet")[
    ["artifact_id", "family", "strictness_index", "formal_truth", "margin"]]
imm = pd.read_parquet(MAIN / "artifacts/day3/raw_scores/qwen2_5_14b_instruct.parquet")[
    ["artifact_id", "strictness_index", "margin"]].rename(columns={"margin": "imm"})
d = rts.merge(imm, on=["artifact_id", "strictness_index"])
assert len(d) == 2916


def trr(df, col, levels):
    n = tr = 0
    for _, g in df[df.strictness_index.isin(levels)].sort_values("strictness_index").groupby("artifact_id"):
        t = g.formal_truth.to_numpy(); m = g[col].to_numpy()
        if t.all() or not t.any():
            continue  # constant truth on this grid
        j = int((t == 0).argmax())
        if j == 0:
            continue
        n += 1
        tr += int(m[j] < m[:j].min())
    return n, tr, 100 * tr / n


res = {"label": "POST HOC check"}
for L, lv in [("L9", list(range(9))), ("L5", [0, 2, 4, 6, 8])]:
    for col in ["imm", "margin"]:
        n, tr, pct = trr(d, col, lv)
        res[f"{L}_{'immediate' if col == 'imm' else 'rts'}"] = {"n_nontrivial": n, "tr": tr, "trr_pct": pct}
OUT.write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
