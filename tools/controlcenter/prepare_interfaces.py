#!/usr/bin/env python3
"""Recreate the exact 26B131 HAO interface set used by Control Center on X299.

This writes only a new local output directory. It does not change a macOS volume.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ARCHIVE_SHA256 = "bbf6d6674ec20895a9fa7253973e9fd327b558d39ff16320f3b9a7f0fdd69070"
ARCHIVE_PREFIX = (
    "hao-runtime-26B131-497f12609b76-public/"
    "payload/root/usr/lib/hao/if/"
)
MANIFEST = Path(__file__).resolve().parents[2] / "evidence/controlcenter-if-merged-26B131-sha256.json"
SKYLIGHT = "21acabfab6cc3ec9a3cf6d4d6b637f5a"
FOUNDATION = "5119c02feccd3c209858a2d9e725c718"
NAME = re.compile(r"[0-9a-f]{32}|(?:swift|thunks|optional-data-nil)\.thunks")
SKYLIGHT_SYMBOLS = {
    "_CGSInputButtonState",
    "_CGSInputModifierKeyState",
    "_SLSInputButtonState",
    "_SLSInputModifierKeyState",
}
FOUNDATION_SYMBOL = (
    "_$s10Foundation14DateComponentsV8calendar8timeZone3era4year5month3day4hour6minute"
    "6second10nanosecond7weekday0O7Ordinal7quarter11weekOfMonth0rS4Year0h7ForWeeksU0"
    "AcA8CalendarVSg_AA04TimeF0VSgSiSgA13ZtcfC"
)
FOUNDATION_LAYOUT = (
    "0.8,8.1,16.8,24.1,32.8,40.1,48.8,56.1,64.8,72.1,80.8,88.1,96.8,104.1,"
    "112.8,120.1,128.8,136.1,144.8,152.1,160.8,168.1"
)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ifunit(generator, action, path, *extra):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(generator), action, str(path), *extra],
        text=True, capture_output=True, check=True,
    ).stdout


def rewrite_unit(folder, generator, uuid):
    path = folder / uuid
    lines = ifunit(generator, "dump", path).splitlines()
    rows = {}
    for index, line in enumerate(lines):
        if line.startswith("#"):
            continue
        symbol = line.split("\t", 1)[0]
        if symbol in rows:
            raise ValueError(f"duplicate interface symbol: {symbol}")
        rows[symbol] = index

    if uuid == SKYLIGHT:
        for symbol in SKYLIGHT_SYMBOLS:
            index = rows[symbol]
            original = lines[index].split("\t")
            if original[1:3] != ["TYPED", "B"]:
                raise ValueError(f"unexpected official SkyLight row: {symbol}")
            lines[index] = f"{symbol}\tTYPED\tC\t-\t-\t-\t-"
    elif uuid == FOUNDATION:
        index = rows[FOUNDATION_SYMBOL]
        original = lines[index].split("\t")
        if original[1:3] != ["TYPED", "-"]:
            raise ValueError("unexpected official DateComponents row")
        lines[index] = f"{FOUNDATION_SYMBOL}\tTYPED\tK\t-\t-\t{FOUNDATION_LAYOUT}\t-"
    else:
        raise ValueError(f"unexpected local UUID: {uuid}")

    records = folder / f".{uuid}.records.tsv"
    candidate = folder / f".{uuid}.candidate"
    records.write_text("\n".join(lines) + "\n")
    try:
        subprocess.run(
            [sys.executable, "-I", "-B", str(generator), "write", str(candidate),
             "--uuid", uuid, str(records)], check=True, capture_output=True, text=True,
        )
        ifunit(generator, "check", candidate, "--uuid", uuid)
        candidate.replace(path)
    finally:
        records.unlink(missing_ok=True)
        candidate.unlink(missing_ok=True)


def prepare(archive_path, generator, output):
    expected = json.loads(MANIFEST.read_text())
    if len(expected) != 1895 or any(not NAME.fullmatch(name) for name in expected):
        raise ValueError("repository manifest has an unexpected shape")
    if output.exists() or output.is_symlink():
        raise ValueError("output already exists")
    if not generator.is_file() or generator.is_symlink():
        raise ValueError("supply the pinned HAO Runtime hao_ifunit.py")
    if sha256_file(archive_path) != ARCHIVE_SHA256:
        raise ValueError("archive SHA-256 differs from the tested HAO release asset")
    with tempfile.TemporaryDirectory(prefix=".controlcenter-", dir=output.parent) as tmp:
        folder = Path(tmp) / "if"
        folder.mkdir()
        seen = set()
        with tarfile.open(archive_path, "r:gz") as archive:
            for member in archive:
                if not member.name.startswith(ARCHIVE_PREFIX):
                    continue
                name = member.name[len(ARCHIVE_PREFIX):]
                if not NAME.fullmatch(name) or not member.isfile() or name in seen:
                    raise ValueError(f"unexpected interface archive member: {member.name}")
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError(f"cannot read archive member: {member.name}")
                (folder / name).write_bytes(stream.read())
                seen.add(name)
        if seen != expected.keys():
            raise ValueError(f"archive contains {len(seen)} interface files, not 1,895")
        for uuid in (SKYLIGHT, FOUNDATION):
            rewrite_unit(folder, generator, uuid)
        for name, digest in expected.items():
            if sha256_file(folder / name) != digest:
                raise ValueError(f"prepared interface hash differs: {name}")
            (folder / name).chmod(0o644)
        folder.rename(output)
    print(f"Prepared and verified 1,895 files in {output}")
    print("No installed macOS file, EFI or boot selection was changed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="public 26B131 fold-witness release tarball")
    parser.add_argument("hao_ifunit", type=Path, help="tools/hao_ifunit.py from pinned HAO Runtime")
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args()
    try:
        prepare(args.archive, args.hao_ifunit, args.output)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, tarfile.TarError) as error:
        parser.exit(1, f"prepare failed: {error}\n")


if __name__ == "__main__":
    main()
