"""Compare a minimal Lean core or the hash-verified official Windows archive.

The core fingerprint covers the runtime actually used in this project.
It is computed over sorted relative names and per-file SHA-256 digests.
"""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import argparse

ARCHIVE = "c2fcf1cba1089e526e184de2a6f6763a6e15596a2991f096dfacd4a6e3ce2cdd"
CORE = "4b928ffe1246be8b5a69d0b89bd708756827280565796751cf4e979b23996fe6"
BASE = "lean-4.24.0-windows/"


def core_files(root):
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        name = p.relative_to(root).as_posix()
        if (name in ("LICENSE", "LICENSES", "bin/lean.exe")
                or (name.startswith("bin/") and name.endswith(".dll"))
                or (name.startswith(("lib/lean/Init/", "lib/lean/Init."))
                    and name.endswith((".ir", ".olean", ".olean.private", ".olean.server")))):
            yield name


def verify_core(root):
    names = sorted(core_files(root))
    h = sha256()
    for name in names:
        digest = sha256((root / name).read_bytes()).hexdigest()
        h.update(f"{digest}  {name}\n".encode("utf-8"))
    if len(names) != 1764 or h.hexdigest() != CORE:
        raise SystemExit(f"Unexpected Lean core ({len(names)} files, {h.hexdigest()})")
    print(f"Lean core matched all {len(names)} files, manifest SHA-256 {CORE}")


def unpack(path, out):
    h = sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            h.update(block)
    if h.hexdigest() != ARCHIVE:
        raise SystemExit(f"Unexpected Lean Windows archive SHA-256 {h.hexdigest()}")
    print(f"Full Lean release archive SHA-256 verified: {ARCHIVE}")
    if out.exists():
        raise SystemExit("Choose a fresh extraction directory")
    with ZipFile(path) as z:
        for name in z.namelist():
            if not name.startswith(BASE) or ".." in Path(name).parts:
                raise SystemExit(f"Unexpected member {name}")
        # Use the complete prebuilt toolchain from the verified archive.
        z.extractall(out)
    return out / BASE


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--core", type=Path)
    group.add_argument("--archive", type=Path)
    p.add_argument("--extract-to", type=Path)
    opts = p.parse_args()
    if opts.archive:
        if not opts.extract_to:
            p.error("--extract-to is required for a full archive")
        root = unpack(opts.archive, opts.extract_to)
    else:
        root = opts.core
    verify_core(root)


if __name__ == "__main__":
    main()
