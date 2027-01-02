#!/usr/bin/env python3
"""Read-only summary for the private d25585f / 26B131 Continuity candidate.

No unified logs, crash reports, EFI, transaction state or pairing records are
read or copied. Only fixed diagnostic fields enter the report.
"""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import tempfile
import zipfile

VERSION = "1.1"
REQUIRED_CSR_BITS = 0x802
RUNTIME = {
    "libhao.dylib": "b07fc5cde6e067898b1f2e347a666fa216ba112795234a1c98dba994b7d5f360",
    "libhao_identity.dylib": "5622a92127c47d9b3b3545a86d8bba7af137cf7cc0c6dbb508ffb96a098b8643",
}
NETWORK = {
    "custom_simplebcm": "0FC034C6-5BD3-37F1-A529-E18C4039C6C5",
    "native_ioskywalk": "A6EDB8DB-175B-3A49-8919-5769FCDB6BED",
    "native_io80211": "4C2B4969-2B92-3646-9512-C1769BE0F9A4",
}
TEST_TEMPLATE = """Optional manual results; no new tests are required if already reported.
Wi-Fi usable:
AirDrop iPhone -> Mac, USB disconnected (successes / attempts):
AirDrop Mac -> iPhone, USB disconnected (successes / attempts):
Apple Watch Unlock after initial password login (successes / attempts):
Observed time without a sharingd crash:
Regressions noticed:

Do not add device names, addresses, identifiers, pairing data or raw logs.
The automatic summary contains no transfer or Watch event log.
"""


def query(argv):
    """Keep tool output in memory; never export stderr or exception details."""
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=30)
        return result.stdout if result.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None


def digest(path):
    try:
        with Path(path).open("rb") as stream:
            h = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(block)
            return h.hexdigest()
    except OSError:
        return None


def csr_mask():
    try:
        value = ctypes.c_uint32(0)
        lib = ctypes.CDLL("/usr/lib/libSystem.B.dylib")
        return value.value if lib.csr_get_active_config(ctypes.byref(value)) == 0 else None
    except (OSError, AttributeError):
        return None


def summary(build, loaded, interfaces, csr, hashes):
    """Project untrusted command output into a fixed set of fields."""
    build = build.strip() if isinstance(build, str) else ""
    build = build if re.fullmatch(r"[0-9]{2}[A-Z][0-9]+[a-z]?", build) else None
    csr = csr if type(csr) is int and 0 <= csr <= 0xFFFFFFFF else None
    binaries = {}
    for name, expected in RUNTIME.items():
        actual = hashes.get(name)
        if not isinstance(actual, str) or not re.fullmatch(r"[0-9a-f]{64}", actual):
            actual = None
        binaries[name] = {"sha256": actual, "matches_candidate": None if actual is None else actual == expected}
    return {
        "format": 1,
        "support_version": VERSION,
        "build": build,
        "target_build_matches": None if build is None else build == "26B131",
        "runtime": binaries,
        "loaded_candidate_components": {
            name: None if loaded is None else identifier in loaded.upper()
            for name, identifier in NETWORK.items()
        },
        "awdl0_present": None if interfaces is None else "awdl0" in interfaces.split(),
        "current_boot_csr_mask": csr,
        "current_boot_has_snapshot_helper_bits": None if csr is None else csr & REQUIRED_CSR_BITS == REQUIRED_CSR_BITS,
        "maintenance_boot_or_rollback_qualified": False,
        "limits": [
            "Current boot only; CSR bits alone do not qualify a maintenance boot or rollback.",
            "No transfer counts, Watch events or sharingd crash history are collected automatically.",
            "No logs, crash files, EFI, transaction state or pairing data are included.",
        ],
    }


def collect_summary():
    return summary(
        query(["/usr/bin/sw_vers", "-buildVersion"]),
        query(["/usr/bin/kmutil", "showloaded", "--list-only"]),
        query(["/sbin/ifconfig", "-l"]),
        csr_mask(),
        {name: digest(Path("/usr/lib/hao") / name) for name in RUNTIME},
    )


def write_report(parent, data):
    parent = Path(parent).expanduser().resolve()
    if not parent.is_dir():
        raise ValueError("Output folder must already exist")
    directory = Path(tempfile.mkdtemp(prefix="HAO-Continuity-Summary-", dir=parent))
    contents = {
        "summary.json": json.dumps(data, indent=2, sort_keys=True) + "\n",
        "TEST-RESULTS.txt": TEST_TEMPLATE,
    }
    for name, body in contents.items():
        with (directory / name).open("x", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(body)
    archive = directory.with_suffix(".zip")
    with archive.open("xb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            for name in contents:
                z.write(directory / name, name)
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path.home() / "Desktop")
    args = parser.parse_args()
    if platform.system() != "Darwin" or platform.machine() != "x86_64":
        parser.exit(1, "Use the existing Intel macOS installation. Nothing was changed.\n")
    try:
        archive = write_report(args.output, collect_summary())
    except (OSError, ValueError):
        parser.exit(1, "Could not write the summary to the selected folder. No system setting was changed.\n")
    print("Summary:", archive)
    print("No raw logs or crash reports collected. Keep the original package and state unchanged.")


if __name__ == "__main__":
    main()
