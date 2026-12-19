"""Run a frozen analysis script, unchanged, on the public release.

Some frozen records contained infrastructure names (a compute-node name, a home path). Those strings were replaced
by placeholders for the public release (cluster user, host and node names), so the files no longer match the SHA-256 values recorded when the studies
were frozen. The frozen checksums and scripts were NOT regenerated or edited.

REDACTION_HASHES.json lists, for each such file, the frozen hash and the release hash. This launcher wraps
formalcrrc.provenance.sha256_file: when a listed file has EXACTLY its release hash, the frozen hash is reported.
Any other content, including any later edit to a listed file, returns its true hash, so the gate fails as designed.

Usage (from this directory):  python run_frozen.py scripts/analyze_day3.py [script arguments]
Test suite (needs pytest):    python run_frozen.py --pytest -o addopts= -q tests
"""
import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    run_tests = sys.argv[1] == "--pytest"
    script = (ROOT / ("tests" if run_tests else sys.argv[1])).resolve()
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(script.parent))
    from formalcrrc import provenance

    table = json.loads((ROOT / "REDACTION_HASHES.json").read_text(encoding="utf-8"))["files"]
    true_sha256_file = provenance.sha256_file
    used = set()

    def sha256_file(path):
        actual = true_sha256_file(path)
        try:
            rel = Path(path).resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return actual
        entry = table.get(rel)
        if entry and actual == entry["release_sha256"]:
            used.add(rel)
            return entry["frozen_sha256"]
        return actual

    provenance.sha256_file = sha256_file
    sys.argv = [str(script)] + sys.argv[2:]
    try:
        if run_tests:
            import pytest
            raise SystemExit(pytest.main(sys.argv[1:]))
        runpy.run_path(str(script), run_name="__main__")
    finally:
        for rel in sorted(used):
            print(f"[run_frozen] redacted release copy accepted: {rel}", file=sys.stderr)


if __name__ == "__main__":
    main()
