#!/usr/bin/env python3
"""Register a complete local X299 OpenCore reference with a patched HAO checkout."""
import argparse
import os
from pathlib import Path
import plistlib
import runpy
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build/intel-stage-source"
BANK = STAGE / "pipeline/inputs/25G342"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="directory containing the local EFI directory")
    parser.add_argument("--ocvalidate", required=True, type=Path, help="OpenCore 1.0.5 validator")
    args = parser.parse_args()
    reference = args.reference.resolve()
    efi = reference / "EFI"
    config = efi / "OC/config.plist"
    if not (STAGE / "pipeline/targets/x299.json").is_file():
        parser.error("apply the X299 patch to build/intel-stage-source first")
    for path in (efi / "BOOT/BOOTx64.efi", efi / "OC/OpenCore.efi", config):
        if not path.is_file():
            parser.error(f"missing local X299 input: {path.name}")
    plist = plistlib.loads(config.read_bytes())
    generic = plist["PlatformInfo"]["Generic"]
    if generic["SystemProductName"] != "MacPro7,1":
        parser.error("the X299 target requires MacPro7,1")
    if any(generic[key] == value for key, value in {
        "SystemSerialNumber": "SERIAL000000", "MLB": "00000000000000000",
        "SystemUUID": "00000000-0000-0000-0000-000000000000", "ROM": bytes(6),
    }.items()):
        parser.error("substitute your local identifiers in the private reference before staging")
    subprocess.run([args.ocvalidate.resolve(), config], check=True)
    lock = runpy.run_path(str(STAGE / "pipeline/lock.py"))
    digest = lock["row_sha256"](str(reference))
    row = BANK / "x299_reference_efi"
    relative = os.path.relpath(reference, STAGE)
    if any(c.isspace() or c == "#" for c in relative):
        parser.error("the EFI input path relative to the HAO checkout must use simple path components")
    row.write_text(f"# Local MacPro7,1 EFI input.\n{digest} {relative}\n")
    if Path(lock["path"](str(BANK), row.name)).resolve() != reference:
        raise SystemExit("The X299 EFI input did not resolve through HAO's lock reader")
    print(f"X299 EFI reference registered and validated: {digest}")


if __name__ == "__main__":
    main()
