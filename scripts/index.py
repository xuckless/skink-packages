#!/usr/bin/env python3
"""Print an index.json (schema 1, the format Skink reads) for the packages in
this repo. The docs site builds the real one from GitHub; this one is for
local testing (SKINK_INDEX_URL) and as an example."""
import json
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "xuckless/skink-packages"

entries = []
for d in sorted((ROOT / "packages").iterdir()):
    m = tomllib.loads((d / "skink-package.toml").read_text())
    p = m["package"]
    exts = sorted({e for g in m.get("grammar", []) for e in g.get("extensions", [])})
    names = sorted({f for g in m.get("grammar", []) for f in g.get("file-names", [])})
    kinds = [k for k, key in [("grammar", "grammar"), ("lsp", "lsp"), ("tool", "tool"), ("theme", "theme"), ("font", "font"), ("script", "script")] if m.get(key)]
    entries.append({
        "name": p["name"], "repo": REPO, "package": p["name"],
        "description": p.get("description", ""), "version": p["version"],
        "license": p.get("license", ""), "verified": True, "kinds": kinds,
        "extensions": exts, "file_names": names,
    })
json.dump({"schema": 1, "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "packages": entries}, sys.stdout, indent=2, ensure_ascii=False)
print()
