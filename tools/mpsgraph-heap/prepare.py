#!/usr/bin/env python3
"""Stage the 26B131 Radeon VII MPSGraph overlay from a local driver bundle."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
from uuid import UUID


SOURCE = Path(__file__).with_name("mpsgraph-heap.m")
BUNDLE = Path("System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle")
DRIVER = Path("Contents/MacOS/AMDRadeonX5000MTLDriver")
HELPER = Path("Contents/Frameworks/libHAOMPSGraphHeap.dylib")
DEPENDENCY = "@loader_path/../Frameworks/libHAOMPSGraphHeap.dylib"
ORIGINAL_UUID = UUID("5B320123-D707-1B98-FACB-973325228378")
QUALIFIED_UUID = UUID("362C4E48-225A-57F9-9C39-51A1A09B21B3")


def add_dependency(original):
    data = bytearray(original)
    magic, cpu, _, kind, count, command_size, _, _ = struct.unpack_from("<8I", data)
    if (magic, cpu, kind) != (0xFEEDFACF, 0x01000007, 6):
        raise ValueError("Expected a thin x86_64 Radeon dylib")

    end = 32 + command_size
    first_section = len(data)
    uuid_offset = None
    cursor = 32
    for _ in range(count):
        command, size = struct.unpack_from("<II", data, cursor)
        if size < 8 or cursor + size > min(end, len(data)):
            raise ValueError("Invalid load commands")
        if command == 0x19:
            section_count = struct.unpack_from("<I", data, cursor + 64)[0]
            if size != 72 + 80 * section_count:
                raise ValueError("Invalid segment sections")
            for i in range(section_count):
                offset = struct.unpack_from("<I", data, cursor + 72 + 80 * i + 48)[0]
                if offset:
                    first_section = min(first_section, offset)
        if command == 0x1B:
            if size != 24 or uuid_offset is not None:
                raise ValueError("Invalid or duplicate driver UUID")
            uuid_offset = cursor + 8
        cursor += size
    if cursor != end or uuid_offset is None or data[uuid_offset:uuid_offset + 16] != ORIGINAL_UUID.bytes:
        raise ValueError("Unexpected Radeon driver UUID or command layout")

    name = DEPENDENCY.encode() + b"\0"
    length = (24 + len(name) + 7) & ~7
    if end + length > first_section or any(data[end:end + length]):
        raise ValueError("No verified load-command padding")
    command = struct.pack("<6I", 0x80000018, length, 24, 0, 0, 0)
    data[end:end + length] = (command + name).ljust(length, b"\0")
    struct.pack_into("<II", data, 16, count + 1, command_size + length)
    revision = UUID(bytes=sha256(data).digest()[:16], version=5)
    if revision != QUALIFIED_UUID:
        raise ValueError("The patched driver differs from the qualified 26B131 input")
    data[uuid_offset:uuid_offset + 16] = revision.bytes
    return data


def run(*args):
    subprocess.run(args, check=True)


def stage_overlay(source_bundle, output, clang, sdk):
    if source_bundle.name != BUNDLE.name or not source_bundle.is_dir():
        raise ValueError(f"Expected local {BUNDLE.name} input")
    if output.exists() or output.is_relative_to(source_bundle):
        raise ValueError("Provide a new output directory outside the input bundle")
    patched = add_dependency((source_bundle / DRIVER).read_bytes())

    with tempfile.TemporaryDirectory(prefix=".mpsgraph-heap-", dir=output.parent) as temporary:
        work = Path(temporary) / "overlay"
        bundle = work / "root" / BUNDLE
        shutil.copytree(source_bundle, bundle)
        (bundle / DRIVER).write_bytes(patched)
        helper = bundle / HELPER
        helper.parent.mkdir(exist_ok=True)
        run(clang, "-isysroot", sdk, "-arch", "x86_64", "-mmacosx-version-min=26.0",
            "-O2", "-fobjc-arc", "-dynamiclib", "-install_name", DEPENDENCY,
            "-framework", "Foundation", "-framework", "Metal", SOURCE, "-o", helper)
        for path in (helper, bundle / DRIVER, bundle):
            run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)

        changed = (DRIVER, HELPER, Path("Contents/_CodeSignature/CodeResources"))
        manifest = {
            "target_build": "26B131",
            "original_driver_uuid": str(ORIGINAL_UUID).upper(),
            "patched_driver_uuid": str(QUALIFIED_UUID).upper(),
            "payload_sha256": {
                (BUNDLE / path).as_posix(): sha256((bundle / path).read_bytes()).hexdigest()
                for path in changed
            },
        }
        (work / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        work.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--clang", default="clang")
    parser.add_argument("--sdk", type=Path, required=True)
    args = parser.parse_args()
    stage_overlay(args.bundle.resolve(), args.output.resolve(), args.clang, args.sdk.resolve())


if __name__ == "__main__":
    main()
