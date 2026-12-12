#!/usr/bin/env python3
"""Read-only verification of the 26B131 Control Center HAO interface set."""

import argparse
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path

ARCHIVE_SHA256 = "bbf6d6674ec20895a9fa7253973e9fd327b558d39ff16320f3b9a7f0fdd69070"
ARCHIVE_PREFIX = (
    "hao-runtime-26B131-497f12609b76-public/"
    "payload/root/usr/lib/hao/if/"
)
MANIFEST = Path(__file__).resolve().parents[2] / "evidence/controlcenter-if-merged-26B131-sha256.json"
LOCAL_UNITS = {
    "21acabfab6cc3ec9a3cf6d4d6b637f5a": "SkyLight",
    "5119c02feccd3c209858a2d9e725c718": "Foundation",
}
ALLOWED_NAMES = re.compile(r"[0-9a-f]{32}|(?:swift|thunks|optional-data-nil)\.thunks")


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="HAO Runtime 26B131 fold-witness release tarball")
    parser.add_argument("--merged-dir", type=Path, help="prepared /usr/lib/hao/if directory to compare with the tested XID 408224 set")
    args = parser.parse_args()

    expected = json.loads(MANIFEST.read_text())
    if len(expected) != 1895 or any(not ALLOWED_NAMES.fullmatch(name) for name in expected):
        parser.error("repository manifest has an unexpected shape")
    if not LOCAL_UNITS.keys() <= expected.keys():
        parser.error("repository manifest lacks the two local units")
    if sha256_file(args.archive) != ARCHIVE_SHA256:
        parser.error("archive SHA-256 does not match the tested HAO release asset")

    actual = {}
    with tarfile.open(args.archive, "r:gz") as archive:
        for member in archive:
            if not member.name.startswith(ARCHIVE_PREFIX):
                continue
            name = member.name[len(ARCHIVE_PREFIX):]
            if not ALLOWED_NAMES.fullmatch(name) or not member.isfile() or name in actual:
                parser.error(f"unexpected interface archive member: {member.name}")
            stream = archive.extractfile(member)
            if stream is None:
                parser.error(f"cannot read archive member: {member.name}")
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
            actual[name] = digest.hexdigest()

    if actual.keys() != expected.keys():
        parser.error(f"interface names differ: archive={len(actual)}, manifest={len(expected)}")
    mismatches = [name for name in actual if name not in LOCAL_UNITS and actual[name] != expected[name]]
    if mismatches:
        parser.error(f"nonlocal interface hashes differ: {mismatches[:5]}")
    print(f"Verified official release archive and {len(actual)} interface/thunk members.")
    for name, role in LOCAL_UNITS.items():
        print(f"Local {role} replacement: {name} sha256={expected[name]}")

    if args.merged_dir is not None:
        folder = args.merged_dir
        if not folder.is_dir() or folder.is_symlink():
            parser.error("merged path must be a real directory")
        names = {path.name for path in folder.iterdir()}
        if names != expected.keys():
            parser.error(f"merged file names differ: found={len(names)}, expected={len(expected)}")
        for name, digest in expected.items():
            path = folder / name
            if not path.is_file() or path.is_symlink() or sha256_file(path) != digest:
                parser.error(f"merged file differs: {name}")
        print("Verified every file in the prepared merged interface directory.")
    else:
        print("Supply --merged-dir to verify the two local replacements and the full tested set.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, tarfile.TarError) as error:
        sys.exit(f"verification failed: {error}")
