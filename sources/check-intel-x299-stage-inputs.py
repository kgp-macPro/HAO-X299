#!/usr/bin/env python3
"""Read-only preflight of every row used by the initial X299 HAO kit stage.

Derives patch rows from HAO's actual plan, adds golden-run's fixed support
rows, checks hashes and source ownership, and rejects directory-symlink
roots that HAO's cp -Rpc would preserve as links.
"""

import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def fail(message):
    raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hao", type=Path, default=ROOT / "build/intel-stage-source")
    args = parser.parse_args()
    hao = args.hao.resolve(strict=True)
    locks = [hao / "pipeline/inputs/golden/26B131", hao / "pipeline/inputs/25G342",
             hao / "pipeline/inputs/common"]
    recipe = json.loads((hao / "pipeline/assemblies/x299-26B131-local.json").read_text())
    target = hao / "pipeline/targets/x299.json"
    if (recipe.get("target"), recipe.get("golden_build"), recipe.get("donor_build"),
            recipe.get("patch_set")) != ("x299", "26B131", "25G342", "x299"):
        fail("X299 staging recipe differs from the measured build")
    if json.loads(target.read_text()).get("efi_build", {}).get("base") != "x299_reference":
        fail("X299 target no longer names the measured reference EFI")
    plan = subprocess.check_output([
        sys.executable, "-I", str(hao / "pipeline/patches.py"), "plan",
        str(hao / "pipeline/sets/x299.txt"), str(target), "26B131/25G342",
        "--locks", ":".join(str(folder) for folder in locks)], text=True)
    needed = set(recipe["inputs"].values()) | {
        "kdk", "fl", "psp_2.0.5", "python_arm64", "python_x86_64",
        "python_site", "opencore_release", "x299_reference_efi"}
    for line in plan.splitlines():
        if line and not line.startswith("#"):
            needed.update(line.split()[2:])
    lock = runpy.run_path(str(hao / "pipeline/lock.py"))
    tables = [lock["rows"](str(folder)) for folder in locks]
    for name in sorted(needed):
        found = next(((folder, table[name]) for folder, table in zip(locks, tables)
                     if name in table), None)
        if found is None:
            fail(f"No active HAO lock row for {name}")
        folder, (expected, path) = found
        path = Path(path)
        if not path.exists():
            fail(f"HAO input missing: {name}: {path}")
        if path.is_symlink() and path.is_dir():
            fail(f"HAO cannot stage root directory symlink {name}: {path}")
        if expected == "-" and not lock["in_checkout"](str(path)):
            fail(f"Unhashed input is not in the pinned HAO checkout: {name}: {path}")
        lock["path"](str(folder), name)
        lock["source_check"](str(folder), name, str(path))
        print(f"Checked {name}", flush=True)
    print(f"X299 HAO staging preflight passed: {len(needed)} active rows; no root directory symlinks")


if __name__ == "__main__":
    main()
