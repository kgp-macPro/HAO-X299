#!/usr/bin/env python3
"""Stage the Radeon VII OpenCL components for a separate 26B131 system image."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import struct
import subprocess
import sys
import tempfile

REFERENCE = Path(__file__).resolve().parents[2] / "evidence/radeon-opencl-26B131.json"
SYSTEM = Path("System/Library")
OPENCL = SYSTEM / "Frameworks/OpenCL.framework/Versions/A"
OPENGL = SYSTEM / "Frameworks/OpenGL.framework/Versions/A"
GL_BUNDLE = SYSTEM / "Extensions/AMDRadeonX5000GLDriver.bundle"
GL_DRIVER = GL_BUNDLE / "Contents/MacOS/AMDRadeonX5000GLDriver"
CVM_SERVER = OPENGL / "Libraries/CVMServer"
AMD_COMPILER = OPENGL / "Libraries/3425AMD/CVMCompiler"
AMD_BACKENDS = (
    OPENCL / "Libraries/AMDil.dylib",
    OPENCL / "Libraries/libCLVMAMDilPlugin.dylib",
    AMD_COMPILER,
)
CACHE_IMAGES = (
    OPENCL / "Libraries/3425AMD/libcl2module.dylib",
    OPENGL / "Libraries/3425AMD/libLLVMContainer.dylib",
)
AMD_AGENTS = tuple(
    SYSTEM / f"LaunchAgents/com.apple.cvmsCompAgent3425AMD_x86_64{suffix}.plist"
    for suffix in ("", "_1")
)
EXTRACTOR_HASHES = {
    "cache_dylib.py": "f6c2f712537de58134dcdfb8d8c26362988a5252defa377b8de5a63dd8439af6",
    "dsc.py": "724e63e109ab6aa1f3d4ad47f010c5795540ca27b49806e88ae63e7fa0e3ad77",
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def build_version(root):
    info = root / SYSTEM / "CoreServices/SystemVersion.plist"
    return plistlib.loads(info.read_bytes())["ProductBuildVersion"]


def sign(path):
    subprocess.run(
        ["/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path],
        check=True,
    )
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", path], check=True)


def normalize_x86_subtype(path):
    data = bytearray(path.read_bytes())
    magic, cpu, subtype, kind = struct.unpack_from("<IIII", data)
    if (magic, cpu, subtype) != (0xFEEDFACF, 0x01000007, 8) or kind not in (2, 6, 8):
        raise ValueError(f"Expected a thin x86_64h executable, dylib or bundle: {path}")
    struct.pack_into("<I", data, 8, 3)
    path.write_bytes(data)


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    destination.chmod(source.stat().st_mode & 0o777)


def copy_bundle(source, destination):
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if "_CodeSignature" in relative.parts:
            continue
        result = destination / relative
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in the qualified Radeon OpenGL bundle: {relative}")
        elif path.is_dir():
            result.mkdir(parents=True, exist_ok=True)
        else:
            copy_file(path, result)


def extract_image(extractor, cache, relative, stage, reports):
    destination = stage / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    report = reports / f"{relative.name}.json"
    with (reports / f"{relative.name}.log").open("w") as log:
        subprocess.run(
            [sys.executable, "-I", "-B", extractor, "extract", cache, "x86_64h",
             f"/{relative}", destination, "--report", report],
            stdout=log, stderr=subprocess.STDOUT, check=True,
        )
    sign(destination)


def stage_overlay(target, donor, cache, extractor, output):
    target_build = build_version(target)
    donor_build = build_version(donor)
    if (target_build, donor_build) != ("26B131", "25G342"):
        raise ValueError(f"Expected target 26B131 and donor 25G342, found {target_build}/{donor_build}")
    if output.exists():
        raise FileExistsError(output)
    if plistlib.loads((cache / "SystemVersion.plist").read_bytes())["ProductBuildVersion"] != donor_build:
        raise ValueError("The cache and Tahoe donor must have the same build")
    if extractor.name != "cache_dylib.py" or any(
        digest(extractor.with_name(name)) != expected for name, expected in EXTRACTOR_HASHES.items()
    ):
        raise ValueError("Use the cache extractor from the pinned HAO Patcher revision")

    resources = donor / OPENCL / "Resources"
    amd_resources = sorted(
        list(resources.glob("cl_kernel.amd*.pch")) + list(resources.glob("runtime.amdil*.bc"))
    )
    relative_resources = [OPENCL / "Resources" / path.name for path in amd_resources]
    donor_inputs = (*AMD_BACKENDS, CVM_SERVER, *AMD_AGENTS, *relative_resources)
    reference = json.loads(REFERENCE.read_text())
    input_hashes = {f"{donor_build}/{relative}": digest(donor / relative) for relative in donor_inputs}
    input_hashes[f"{target_build}/{GL_DRIVER}"] = digest(target / GL_DRIVER)
    if input_hashes != reference["inputs_sha256"]:
        raise ValueError("The OpenGL plug-in or AMD compiler inputs differ from the qualified inputs")

    with tempfile.TemporaryDirectory(prefix=".radeon-opencl-", dir=output.parent) as temporary:
        work = Path(temporary) / "overlay"
        root = work / "root"
        reports = work / "extraction"
        reports.mkdir(parents=True)
        for relative in donor_inputs:
            copy_file(donor / relative, root / relative)

        copy_bundle(target / GL_BUNDLE, root / GL_BUNDLE)
        for relative in (GL_DRIVER, *AMD_BACKENDS):
            normalize_x86_subtype(root / relative)
            sign(root / relative)
        sign(root / GL_BUNDLE)

        with ThreadPoolExecutor(max_workers=len(CACHE_IMAGES)) as pool:
            jobs = [pool.submit(extract_image, extractor, cache, relative, root, reports)
                    for relative in CACHE_IMAGES]
            for job in jobs:
                job.result()

        subprocess.run(["/usr/bin/codesign", "--verify", "--strict", root / CVM_SERVER], check=True)
        for relative in AMD_AGENTS:
            subprocess.run(["/usr/bin/plutil", "-lint", root / relative], check=True)
        hashes = {
            path.relative_to(root).as_posix(): digest(path)
            for path in sorted(root.rglob("*")) if path.is_file() and not path.is_symlink()
        }
        if hashes.keys() != reference["payload_sha256"].keys():
            raise ValueError("Unexpected overlay file inventory")
        manifest = {
            "target_build": target_build,
            "donor_build": donor_build,
            "status": "candidate: requires GPU kernel compilation, execution and readback",
            "source_cache": str(cache),
            "inputs_sha256": input_hashes,
            "payload_sha256": hashes,
        }
        (work / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        work.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--target", type=Path, required=True, help="unmodified 26B131 OpenGL input tree")
    parser.add_argument("--donor", type=Path, required=True, help="Tahoe 25G342 donor root")
    parser.add_argument("--cache", type=Path, required=True, help="matching Tahoe x86_64h cache directory")
    parser.add_argument("--extractor", type=Path, required=True, help="pinned HAO cache_dylib.py")
    args = parser.parse_args()
    stage_overlay(args.target.resolve(), args.donor.resolve(), args.cache.resolve(),
                  args.extractor.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
