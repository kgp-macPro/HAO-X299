#!/usr/bin/env python3
"""Rebind the exact 26B131 System Information HAO Intel stub in a local copy."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

LIVE_SHA = "f409474a65d13e9e5ea3f8f896db60c18410c5607d715f45c554d1590a6232e9"
RESIGNED_SHA = "90898431d4d139f79cede324043b8f5c82ed10c13b9184e92fbca72b142e2ae6"
BOUND_SHA = "e1a12723e9e01aa6720a29e23cc7351fbf488cc8d0378ba1d02167ac879f8e6b"
BOUND_RESOURCES_SHA = "91249074d69882e501583bd3fca89f39db8b5033cc22d480c3cb652505b28d24"
OLD_ARM_CDHASH = bytes.fromhex("767f722598497dd119837d556d1069e805e83688")
RESIGNED_ARM_CDHASH = bytes.fromhex("63ca20e3c66794dbb3d75d6fc46d47d585c66acf")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sign(app):
    subprocess.run(["/usr/bin/codesign", "-f", "-s", "-",
                    "--preserve-metadata=entitlements,requirements,flags,runtime",
                    str(app)], check=True)
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(app)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_app", type=Path, help="locally obtained 26B131 System Information.app")
    parser.add_argument("hao_tools", type=Path, help="tools/ in the audited HAO Runtime source")
    parser.add_argument("output_app", type=Path, help="new output path; must not exist")
    parser.add_argument("--resigned-input", action="store_true",
                        help="offline regression from the saved first-signature probe")
    args = parser.parse_args()
    source = args.source_app.resolve(strict=True)
    tools = args.hao_tools.resolve(strict=True)
    output = args.output_app.absolute()
    require(source.is_dir() and tools.is_dir(), "source app or HAO tools missing")
    require(not output.exists() and not output.is_symlink(), "output already exists")
    require(output.parent.is_dir(), "output parent missing")
    executable = source / "Contents/MacOS/System Information"
    expected = RESIGNED_SHA if args.resigned_input else LIVE_SHA
    require(sha(executable) == expected, "source executable does not match the audited 26B131 input")
    sys.path.insert(0, str(tools))
    import hao_codesig  # type: ignore
    import hao_fat  # type: ignore

    with tempfile.TemporaryDirectory(prefix=".hao-systeminfo-", dir=output.parent) as temp:
        candidate = Path(temp) / "System Information.app"
        shutil.copytree(source, candidate, symlinks=True)
        target = candidate / "Contents/MacOS/System Information"
        if not args.resigned_input:
            sign(candidate)
            require(sha(target) == RESIGNED_SHA, "first signature differs from audited probe")
        bits = target.read_bytes()
        slices = hao_fat.slices(bits)
        require(len(slices) == 3, "unexpected Mach-O slice count")
        arm = hao_codesig.check(slices[0][2])
        require(arm["verdict"] == "valid" and arm["cdhash"] == RESIGNED_ARM_CDHASH,
                "new ARM cdhash differs from the audited first signature")
        marker = b"haoslice"
        at = bits.find(marker)
        require(at >= 0 and bits.find(marker, at + 1) < 0, "HAO binding marker is not unique")
        require(bits[at + 8:at + 12] == bytes.fromhex("01020000"), "unknown HAO binding format")
        require(bits[at + 12:at + 32] == OLD_ARM_CDHASH, "old ARM binding differs")
        target.write_bytes(bits[:at + 12] + RESIGNED_ARM_CDHASH + bits[at + 32:])
        sign(candidate)
        require(sha(target) == BOUND_SHA, "bound executable differs from tested candidate")
        resources = candidate / "Contents/_CodeSignature/CodeResources"
        require(sha(resources) == BOUND_RESOURCES_SHA, "bundle resource signature differs")
        final = hao_fat.slices(target.read_bytes())
        require(len(final) == 3 and all(hao_codesig.check(part)["verdict"] == "valid"
                                         for _, _, part in final), "HAO slice verification failed")
        require(hao_codesig.check(final[0][2])["cdhash"] == RESIGNED_ARM_CDHASH,
                "ARM cdhash changed after rebinding")
        os.rename(candidate, output)
    print(f"Verified X299 System Information candidate: {BOUND_SHA}")
    print(f"Verified CodeResources: {BOUND_RESOURCES_SHA}")
    print(f"Output (not installed): {output}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"ABORT: {error}", file=sys.stderr)
        sys.exit(1)
