"""Run pinned Lean, require full axiom-report coverage, record the result."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def run(lean, *args):
    test = subprocess.run([lean, *args], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8")
    if test.returncode:
        raise SystemExit(test.stdout + test.stderr)
    return (test.stdout + test.stderr).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Lean executable or path")
    opts = parser.parse_args()
    pin = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()
    version = run(opts.lean, "--short-version")
    if version != pin.split(":v")[-1]:
        raise SystemExit(f"Expected {pin}, got {version}")
    file = "formal/Exchange.lean"
    src = (ROOT / file).read_text(encoding="utf-8")
    names = re.findall(r"^theorem (\w+)\b", src, re.M)
    if not names or re.search(r"\b(sorry|admit|axiom|native_decide|unsafe)\b", src):
        raise SystemExit("Unexpected declaration or proof shortcut")
    flags = ["--trust=0", "-DwarningAsError=true"]
    text = run(opts.lean, *flags, file)
    reports = {}
    for line in text.splitlines():
        match = re.fullmatch(r"'Exchange\.(\w+)' (?:depends on axioms: \[(.*)\]|"
                             r"does not depend on any axioms)", line)
        if not match:
            raise SystemExit(f"Unexpected output: {line}")
        name, deps = match.groups()
        deps = sorted(deps.split(", ") if deps else [])
        if name in reports or not set(deps) <= ALLOWED:
            raise SystemExit(f"Unexpected dependencies: {line}")
        reports[name] = deps
    if names != list(reports):
        raise SystemExit("Every named theorem must report its dependencies, in order")
    record = dict(toolchain=pin, flags=flags, file=file,
                  source_sha256_lf=hashlib.sha256(src.encode()).hexdigest(),
                  named_theorems=len(names), axiom_dependencies=reports)
    dest = ROOT / "results" / "lean_check.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Lean {version} verified {len(names)} named theorems and their axiom reports.")


if __name__ == "__main__":
    main()
