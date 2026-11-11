#!/usr/bin/env python3
"""Grammar sources in .cache/src: a crate from the local cargo registry or
crates.io, or a git repo at a pinned commit. source_dir() returns the
crate or repo root (queries live there; the parser is under "sub")."""
import glob
import io
import os
import shutil
import subprocess
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "src"


def source_dir(src):
    CACHE.mkdir(parents=True, exist_ok=True)
    if "crate" in src:
        name = f"{src['crate']}-{src['version']}"
        dest = CACHE / name
        if dest.is_dir():
            return dest
        local = glob.glob(os.path.expanduser(f"~/.cargo/registry/src/*/{name}"))
        if local:
            shutil.copytree(local[0], dest)
            return dest
        url = f"https://static.crates.io/crates/{src['crate']}/{name}.crate"
        data = urllib.request.urlopen(url, timeout=60).read()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
            t.extractall(CACHE, filter="data")
        return dest
    rev = src["rev"]
    dest = CACHE / f"{src['git'].rstrip('/').rsplit('/', 1)[1]}-{rev[:12]}"
    if not dest.is_dir():
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", src["git"], str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "checkout", "-q", rev], check=True)
    return dest
