#!/usr/bin/env python3
"""Build each package's grammars to WebAssembly and pack the release assets
Skink downloads: dist/<name>.skink.tar.gz and dist/<name>.skink.tar.gz.sha256.

    scripts/build.py              # all packages
    scripts/build.py kotlin nord  # some

Needs tree-sitter-cli 0.27 (TREE_SITTER=/path/to/tree-sitter, else
`tree-sitter` on PATH). `tree-sitter build --wasm` fetches the WASI SDK on
first use; no root needed.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import source_dir  # noqa: E402

TS = os.environ.get("TREE_SITTER", "tree-sitter")

# tree-sitter's WASM libc lacks a few C functions some scanners pull in; the
# grammar builds from a copy with ASCII versions appended (see the NOTICE).
# (prefix, suffix) for scanner.c.
SHIMS = {
    # The out-of-memory message and exit become a trap.
    "swift": ("""#ifdef __wasm__
#include <stdio.h>
#include <stdlib.h>
#define fprintf(...) ((void)0)
#define exit(code) __builtin_trap()
#endif
""", """
#ifdef __wasm__
wint_t towlower(wint_t c) { return (c >= 'A' && c <= 'Z') ? c + 32 : c; }
wint_t towupper(wint_t c) { return (c >= 'a' && c <= 'z') ? c - 32 : c; }
#endif
"""),
}


def grammar_dir(g, src):
    d = source_dir(src) / src.get("sub", "")
    if g not in SHIMS:
        return d
    copy = ROOT / ".cache" / "build" / g
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(d, copy)
    scanner = copy / "src" / "scanner.c"
    prefix, suffix = SHIMS[g]
    scanner.write_text(prefix + scanner.read_text() + suffix)
    return copy


def build(name):
    pkg = ROOT / "packages" / name
    sources = pkg / "sources.json"
    if sources.is_file():
        for g, src in json.loads(sources.read_text()).items():
            out = pkg / "grammars" / f"{g}.wasm"
            out.parent.mkdir(exist_ok=True)
            grammar = grammar_dir(g, src)
            subprocess.run([TS, "build", "--wasm", "-o", str(out), str(grammar)], check=True)
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    archive = dist / f"{name}.skink.tar.gz"

    def keep(info):
        return None if info.name.endswith("sources.json") else info

    with tarfile.open(archive, "w:gz") as t:
        t.add(pkg, arcname=name, filter=keep)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (dist / f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n")
    print(f"{archive.relative_to(ROOT)}  {archive.stat().st_size // 1024} KB  {digest[:12]}")


def main():
    names = sys.argv[1:] or sorted(p.name for p in (ROOT / "packages").iterdir() if p.is_dir())
    for n in names:
        build(n)


if __name__ == "__main__":
    main()
