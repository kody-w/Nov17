#!/usr/bin/env python3
"""build_catalog.py — Article XXIV (Static Data Covenant, kody-w/RAR CONSTITUTION.md).

Writes docs/state/catalog.json: a listing of experiments/, templates/, and
utils/ in the same shape docs/index.html used to fetch from the GitHub
contents API (`GET /repos/{owner}/{repo}/contents/{dir}` — a list of
{name, type, size}), plus each experiment's base64 file content (`content`,
`encoding: "base64"`) since the page decodes that client-side to pull a
docstring for the card description — exactly what the old per-file
`GET /repos/{owner}/{repo}/contents/experiments/<file>` call returned.

Since this script runs inside a checkout of the very repo the page was
listing, it reads the filesystem directly rather than re-deriving the same
answer through the network — no API call needed at all, here or in the browser.

Replaces: docs/index.html's API_BASE = `https://api.github.com/repos/...`
and every `fetch(`${API_BASE}/contents/...`)` (one call per page load per
directory, plus one more per experiment file for its description).
"""

import base64
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "state" / "catalog.json"
DIRS_PLAIN = ["templates", "utils"]  # listing only: name, type, size
DIR_WITH_CONTENT = "experiments"     # listing + base64 content (for docstring extraction)


def list_dir(name, with_content):
    d = ROOT / name
    entries = []
    if not d.is_dir():
        return entries
    for p in sorted(d.iterdir()):
        if not p.is_file():
            continue
        entry = {"name": p.name, "type": "file", "size": p.stat().st_size}
        if with_content:
            entry["encoding"] = "base64"
            entry["content"] = base64.b64encode(p.read_bytes()).decode("ascii")
        entries.append(entry)
    return entries


def main():
    catalog = {
        "schema": "nov17-catalog/1",
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "experiments": list_dir(DIR_WITH_CONTENT, with_content=True),
        "templates": list_dir("templates", with_content=False),
        "utils": list_dir("utils", with_content=False),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(catalog, indent=2, sort_keys=True) + "\n")
    print(f"✓ {OUT.relative_to(ROOT)} — "
          f"{len(catalog['experiments'])} experiments, "
          f"{len(catalog['templates'])} templates, "
          f"{len(catalog['utils'])} utils")
    return 0


if __name__ == "__main__":
    sys.exit(main())
