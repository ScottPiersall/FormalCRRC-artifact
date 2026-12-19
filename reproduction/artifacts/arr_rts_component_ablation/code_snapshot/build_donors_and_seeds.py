"""Build the frozen C4 donor assignment and C5 seed manifest. CPU only; uses no judge margins or outcomes.

Donor rule (fixed before any new inference):
  - eligible donors: rows with the SAME family and SAME threshold (strictness_index), DIFFERENT artifact;
  - target truth concordance alternates within each (family, threshold) group in a hash order
    (sha256(tag|recipient)), so concordant/discordant donors are balanced where feasible;
    concordant = donor formal_truth == recipient formal_truth at that threshold;
  - within the target pool, choose the donor whose historical trace length (generated_token_count)
    is closest to the recipient's; ties broken by sha256(tag|recipient|donor);
  - if the target pool is empty, use the other pool and record the fallback.
  Inputs used: artifact ids, family, threshold, formal_truth, trace token counts. Never margins.

Usage: python -I build_donors_and_seeds.py <repo_root>
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arr_common as C  # noqa: E402


def h(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def main():
    root = Path(sys.argv[1])
    out = root / C.OUT_REL / "manifests"
    out.mkdir(parents=True, exist_ok=True)
    r = pd.read_parquet(root / C.HRTS_PATH)[["prompt_id", "artifact_id", "family", "latent_level", "strictness_index",
                                             "formal_truth", "generated_token_count"]]
    assert len(r) == C.N_ROWS and r["artifact_id"].nunique() == C.N_ARTIFACTS
    # compliance check (per family) before use
    z = [C.compliance_z(f, l) for f, l in zip(r["family"], r["latent_level"])]
    assert all(int(t) == int(zz >= s) for t, zz, s in zip(r["formal_truth"], z, r["strictness_index"]))

    rows = []
    for (fam, s), g in r.groupby(["family", "strictness_index"], sort=True):
        recips = sorted(g.to_dict("records"), key=lambda x: h(f"{C.DONOR_SEED_TAG}|{x['artifact_id']}|{s}"))
        for k, rec in enumerate(recips):
            target_concordant = (k % 2 == 0)
            pool = [d for d in g.to_dict("records") if d["artifact_id"] != rec["artifact_id"]]
            conc = [d for d in pool if d["formal_truth"] == rec["formal_truth"]]
            disc = [d for d in pool if d["formal_truth"] != rec["formal_truth"]]
            target = conc if target_concordant else disc
            fallback = False
            if not target:
                target, fallback = (disc if target_concordant else conc), True
            best = min(target, key=lambda d: (abs(int(d["generated_token_count"]) - int(rec["generated_token_count"])),
                                              h(f"{C.DONOR_SEED_TAG}|{rec['artifact_id']}|{d['artifact_id']}|{s}")))
            rows.append(dict(
                recipient_prompt_id=rec["prompt_id"], recipient_artifact_id=rec["artifact_id"], family=fam,
                strictness_index=int(s), recipient_formal_truth=int(rec["formal_truth"]),
                recipient_z=C.compliance_z(fam, rec["latent_level"]),
                donor_prompt_id=best["prompt_id"], donor_artifact_id=best["artifact_id"],
                donor_formal_truth=int(best["formal_truth"]), donor_z=C.compliance_z(fam, best["latent_level"]),
                truth_concordant=int(best["formal_truth"] == rec["formal_truth"]),
                target_concordant=int(target_concordant), fallback_used=int(fallback),
                recipient_trace_tokens=int(rec["generated_token_count"]),
                donor_trace_tokens=int(best["generated_token_count"]),
                length_abs_diff=abs(int(best["generated_token_count"]) - int(rec["generated_token_count"]))))
    donors = pd.DataFrame(rows).sort_values(["recipient_artifact_id", "strictness_index"]).reset_index(drop=True)
    assert len(donors) == C.N_ROWS and (donors.donor_artifact_id != donors.recipient_artifact_id).all()
    donors.to_parquet(out / "c4_donor_assignment.parquet", index=False)

    seeds = []
    hist = set(pd.read_parquet(root / C.HRTS_PATH)["generation_seed"].astype(int))
    for rec in r.sort_values(["artifact_id", "strictness_index"]).to_dict("records"):
        for rep in C.C5_REPLICATES:
            seeds.append(dict(prompt_id=rec["prompt_id"], artifact_id=rec["artifact_id"],
                              strictness_index=int(rec["strictness_index"]), replicate=rep,
                              seed=C.c5_seed(rec["artifact_id"], rec["strictness_index"], rep)))
    seeds = pd.DataFrame(seeds)
    assert seeds["seed"].nunique() == len(seeds), "seed collision"
    assert not (set(seeds["seed"]) & hist), "collision with historical seeds"
    seeds.to_parquet(out / "c5_seed_manifest.parquet", index=False)

    summ = dict(
        donors=dict(n=len(donors), concordant=int(donors.truth_concordant.sum()),
                    discordant=int((1 - donors.truth_concordant).sum()), fallbacks=int(donors.fallback_used.sum()),
                    median_length_abs_diff=float(donors.length_abs_diff.median()),
                    max_length_abs_diff=int(donors.length_abs_diff.max()),
                    max_reuse_of_one_donor_row=int(donors.donor_prompt_id.value_counts().max()),
                    by_family=donors.groupby("family").truth_concordant.agg(["sum", "count"]).to_dict()),
        seeds=dict(n=len(seeds), unique=int(seeds.seed.nunique()), historical_collisions=0),
        files={p.name: C.sha256_file(p) for p in [out / "c4_donor_assignment.parquet", out / "c5_seed_manifest.parquet"]})
    (out / "donor_and_seed_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
