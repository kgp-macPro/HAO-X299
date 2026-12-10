#!/usr/bin/env python3
"""Prepare a Golden Gate OpenCore USB IOData compatibility patch offline."""

import argparse
import hashlib
import plistlib
from pathlib import Path


EXPECTED_SHA256 = "2c4299b3f9b517e22ab0002f0fb274af36ef04f56f9e1f7156ee9c75431ec383"
DRIVER = Path("/System/Library/Extensions/IOUSBHostFamily.kext/Contents/MacOS/IOUSBHostFamily")
COMMENT = "HAO Golden Gate IOUSBHost IOData: accept capacity plus options"

# The old user client expects one scalar (capacity); the macOS 27 framework
# sends two (capacity, options).  The preceding method expects zero inputs
# and two outputs.  This 48-byte pair occurs exactly twice in the driver:
# framework interface and framework device method tables.  Function pointers
# are wildcarded because the kernel collection relocates them.
PREVIOUS = bytes(8) + (0).to_bytes(4, "little") + bytes(4) + (2).to_bytes(4, "little") + bytes(4)
CURRENT = bytes(8) + (1).to_bytes(4, "little") + bytes(4) + (1).to_bytes(4, "little") + bytes(4)
FIND = PREVIOUS + CURRENT
MASK = bytes(8) + bytes([255]) * 16 + bytes(8) + bytes([255]) * 16
REPLACE = bytearray(len(FIND))
REPLACE[32] = 2  # scalar input count of framework createIOBuffer, entry 10
REPLACE = bytes(REPLACE)
REPLACE_MASK = bytes(32) + bytes([255]) + bytes(15)


def matches(data: bytes) -> list[int]:
    sought = bytes(x & y for x, y in zip(FIND, MASK))
    result = []
    for pos in range(len(data) - len(FIND) + 1):
        candidate = data[pos : pos + len(FIND)]
        if bytes(x & y for x, y in zip(candidate, MASK)) == sought:
            result.append(pos)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="input OpenCore config.plist")
    parser.add_argument("--output", type=Path, required=True, help="candidate config.plist to create")
    args = parser.parse_args()
    if args.config.resolve() == args.output.resolve():
        parser.error("input and output must differ")
    if args.output.exists():
        parser.error("output already exists")
    driver = DRIVER.read_bytes()
    digest = hashlib.sha256(driver).hexdigest()
    if digest != EXPECTED_SHA256:
        parser.error(f"USB driver SHA-256 differs: {digest}")
    offsets = matches(driver)
    if offsets != [0x7C528, 0x81F38]:
        parser.error(f"unexpected patch locations: {[hex(x) for x in offsets]}")
    patched = bytearray(driver)
    for offset in offsets:
        patched[offset + 32] = 2
    if sum(a != b for a, b in zip(driver, patched)) != 2:
        parser.error("offline patch did not change exactly two bytes")

    with args.config.open("rb") as stream:
        config = plistlib.load(stream)
    patches = config["Kernel"]["Patch"]
    if any(entry.get("Comment") == COMMENT for entry in patches):
        parser.error("candidate patch already exists")
    patches.append(
        {
            "Arch": "x86_64",
            "Base": "",
            "Comment": COMMENT,
            "Count": 2,
            "Enabled": True,
            "Find": FIND,
            "Identifier": "com.apple.iokit.IOUSBHostFamily",
            "Limit": 0,
            "Mask": MASK,
            "MaxKernel": "27.99.99",
            "MinKernel": "27.0.0",
            "Replace": REPLACE,
            "ReplaceMask": REPLACE_MASK,
            "Skip": 0,
        }
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as stream:
        plistlib.dump(config, stream, sort_keys=False)
    with args.output.open("rb") as stream:
        check = plistlib.load(stream)
    if len(check["Kernel"]["Patch"]) != len(patches):
        parser.error("candidate plist failed round-trip validation")
    print(f"Driver SHA-256: {digest}")
    print(f"Two exact match offsets: {', '.join(hex(x) for x in offsets)}")
    print(f"Candidate: {args.output}")
    print("Only Kernel/Patch gains one Golden Gate-only entry; the input and system files stay unchanged.")


if __name__ == "__main__":
    main()
