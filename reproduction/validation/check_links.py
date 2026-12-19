"""Check every relative Markdown link in the repository.

A link passes if its target exists. A link that points to a file deliberately withheld from the public release (declared in
validation/RELEASE_EXCLUSIONS.json, either as an excluded frozen file or as a withheld link target) is reported as
WITHHELD, not broken; such links occur only inside frozen historical documents, which are distributed unedited.
Any other unresolved link fails.

Usage:  python reproduction/validation/check_links.py [REPO_ROOT]
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[1]
REPRO = REPO / "reproduction"
reg = json.loads((HERE / "RELEASE_EXCLUSIONS.json").read_text(encoding="utf-8"))
withheld = {(REPRO / p).resolve() for p in [*reg["excluded_files"], *reg.get("withheld_link_targets", {})]}
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
n, broken, held = 0, [], []
for md in sorted(REPO.rglob("*.md")):
    if ".git" in md.parts:
        continue
    for m in LINK.finditer(md.read_text(encoding="utf-8", errors="replace")):
        t = m.group(1)
        if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", t):
            continue
        n += 1
        target = (md.parent / t).resolve()
        if target.exists():
            continue
        (held if target in withheld else broken).append(f"{md.relative_to(REPO).as_posix()} -> {t}")
print(f"relative links checked: {n}; resolved: {n - len(held) - len(broken)}; to declared withheld files: {len(held)}; broken: {len(broken)}")
for x in held:
    print("  WITHHELD", x)
for x in broken:
    print("  BROKEN  ", x)
raise SystemExit(1 if broken else 0)
