"""Public verification of the frozen file inventories (standard library + this repository's provenance module).

Twelve frozen records (fingerprints, prior-experiment manifests and study integrity manifests written when each study was frozen) list repository files
with their SHA-256 values. A few listed files are internal design notes or cluster job logs that are not part of the public
release. The frozen tests that walk these records therefore stop at the first absent file. This script performs the same
checks on everything that IS released and accounts explicitly for everything that is not:

  1. every listed file that is present must hash to its recorded value (redacted copies are accepted only at exactly the
     release hash given in REDACTION_HASHES.json, the same rule run_frozen.py applies);
  2. every listed file that is absent must appear in RELEASE_EXCLUSIONS.json with the same recorded hash and a reason;
     an absence that is not declared fails, and a declared exclusion that is in fact present fails (stale register);
  3. each record's combined_sha256 is recomputed with the frozen algorithm, using the verified hash of each present file and
     the recorded hash of each declared exclusion. This shows the record is intact and that the present files are the frozen
     ones; it cannot, by construction, re-verify the content of files that are not released.

Usage (from the repository root or anywhere):  python reproduction/validation/verify_frozen_inventories.py [--json OUT]
Exit status 0 only if every check passes.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # the reproduction/ directory
sys.path.insert(0, str(ROOT / "src"))
from formalcrrc import provenance  # noqa: E402  (same hashing helpers the frozen tests use)

RECORDS = [
    "artifacts/day2/day1_baseline_manifest.json",
    "artifacts/day3/prior_experiments_manifest.json",
    "artifacts/labelswap/frozen_record_fingerprint.json",
    "artifacts/reasoning_anchor/frozen_record_fingerprint.json",
    "artifacts/reason_then_score_ablation/frozen_record_fingerprint.json",
    "artifacts/qwen_scale_ablation/frozen_record_fingerprint.json",
    "artifacts/qwen72_scale_extension/frozen_record_fingerprint.json",
    "artifacts/day1/integrity_manifest.json",
    "artifacts/day2/integrity_manifest.json",
    "artifacts/day3/integrity_manifest.json",
    "artifacts/poststudy_baselines/integrity_manifest.json",
    "artifacts/poststudy_theory/integrity_manifest.json",
]


def listed_files(d: dict) -> dict:
    """{path: recorded sha256}. Fingerprints map path -> hash; integrity manifests map name -> {path, present, sha256}."""
    out = {}
    for key, v in d["files"].items():
        if isinstance(v, str):
            out[key] = v
        elif v.get("present", True) and v.get("sha256"):
            out[v["path"]] = v["sha256"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path, help="write a machine-readable report here")
    a = ap.parse_args()
    redacted = json.loads((ROOT / "REDACTION_HASHES.json").read_text(encoding="utf-8"))["files"]
    register = json.loads((Path(__file__).parent / "RELEASE_EXCLUSIONS.json").read_text(encoding="utf-8"))
    excluded = register["excluded_files"]

    def frozen_view_sha256(rel: str) -> str:
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        entry = redacted.get(rel)
        return entry["frozen_sha256"] if entry and actual == entry["release_sha256"] else actual

    report, ok = [], True
    for rec in RECORDS:
        d = json.loads((ROOT / rec).read_text(encoding="utf-8"))
        present_ok = changed = 0
        problems, effective = [], {}
        files = listed_files(d)
        for rel, recorded in files.items():
            if (ROOT / rel).is_file():
                if rel in excluded:
                    problems.append(f"{rel}: declared excluded but present")
                h = frozen_view_sha256(rel)
                if h == recorded:
                    present_ok += 1
                else:
                    changed += 1
                    problems.append(f"{rel}: hash differs from frozen record")
                effective[rel] = h
            else:
                x = excluded.get(rel)
                if x is None:
                    problems.append(f"{rel}: absent and not declared in RELEASE_EXCLUSIONS.json")
                elif x["recorded_sha256"] != recorded:
                    problems.append(f"{rel}: exclusion register hash differs from this record")
                effective[rel] = recorded
        combined = None
        if "combined_sha256" in d:
            combined = provenance.sha256_text("\n".join(f"{r}:{effective[r]}" for r in sorted(files))) == d["combined_sha256"]
            if not combined:
                problems.append("combined_sha256 does not recompute")
        n_abs = sum(1 for r in files if not (ROOT / r).is_file())
        status = "PASS" if not problems else "FAIL"
        ok &= status == "PASS"
        report.append(dict(record=rec, listed=len(files), present_verified=present_ok, present_changed=changed,
                           absent_declared=n_abs, combined_recomputes=combined, status=status, problems=problems[:20]))
        print(f"{status:5s} {rec}: {present_ok}/{len(files) - n_abs} released files verified, "
              f"{n_abs} declared exclusions, combined={combined}")
        for p in problems[:5]:
            print("      ", p)
    if a.json:
        a.json.write_text(json.dumps(dict(status="PASS" if ok else "FAIL", records=report), indent=1) + "\n", encoding="utf-8")
    print("PASS: all frozen inventories verified" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
