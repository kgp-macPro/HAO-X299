#!/usr/bin/env python3
"""Compare only the family's GPU Extensions files with an installed System.

No RenderBox comparison is made here: it is installed separately. A disk-file
match is not proof of the loaded collection or a successful hardware test.
"""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import stat
import subprocess


def main(a):
    raw_manifest = (a.role / 'manifest.json').read_bytes()
    expected_manifest = '7fa7ae1f2b62f287c2842e84fa028a53f364b4df0c606d00c53b63c60c10a250'
    if hashlib.sha256(raw_manifest).hexdigest() != expected_manifest:
        raise SystemExit('STOP: expected the exact published kaby role manifest')
    manifest = json.loads(raw_manifest)
    details = manifest.get('offline_gpu_role', {})
    if details.get('family') != 'kaby':
        raise SystemExit('STOP: expected the kaby family candidate')
    version = plistlib.loads((a.system / 'System/Library/CoreServices/SystemVersion.plist').read_bytes())
    if version.get('ProductBuildVersion') != '26B131':
        raise SystemExit('STOP: installed System must be Golden Gate 26B131')
    prefixes = ['System/Library/Extensions/' + name
                for name in details['source_extension_roots']]
    rows = {meta['path']: meta for meta in manifest['entries']
            if any(meta['path'] == prefix or meta['path'].startswith(prefix + '/')
                   for prefix in prefixes)}
    if not rows:
        raise SystemExit('STOP: no GPU Extensions entries')
    differences = []
    for path, meta in rows.items():
        target = a.system / path
        if not target.exists() and not target.is_symlink():
            differences.append({'path': path, 'reason': 'missing'})
            continue
        actual_mode = stat.S_IMODE(target.lstat().st_mode)
        if actual_mode != int(meta['mode'], 8):
            differences.append({'path': path, 'reason': 'mode differs'})
        if meta['kind'] == 'file':
            if not target.is_file() or target.is_symlink():
                differences.append({'path': path, 'reason': 'not regular file'})
            elif hashlib.sha256(target.read_bytes()).hexdigest() != meta['sha256']:
                differences.append({'path': path, 'reason': 'SHA-256 differs'})
        elif meta['kind'] == 'symlink' and (not target.is_symlink() or str(target.readlink()) != meta['link_target']):
            differences.append({'path': path, 'reason': 'link differs'})
        elif meta['kind'] == 'directory' and (not target.is_dir() or target.is_symlink()):
            differences.append({'path': path, 'reason': 'not directory'})
    report = {'family': 'kaby', 'checked_gpu_entries': len(rows), 'differences': differences,
              'scope': 'on-disk GPU files only; active BootKC and hardware are separate checks'}
    if differences:
        print(json.dumps(report, indent=2))
        raise SystemExit('STOP: installed GPU differs; do not install a GPU role with a userspace snapshot')
    roots = sorted({Path(*Path(path).parts[:4]) for path in rows})
    for relative in roots:
        bundle = a.system / relative
        if (bundle / 'Contents/Info.plist').is_file():
            subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(bundle)],
                           check=True, capture_output=True)
    print(json.dumps(report, indent=2))
    print('PASS: selected on-disk GPU inventory and strict bundle signatures match')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--role', type=Path, required=True)
    p.add_argument('--system', type=Path, default=Path('/'))
    try:
        main(p.parse_args())
    except (OSError, ValueError, KeyError, plistlib.InvalidFileException,
            subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
