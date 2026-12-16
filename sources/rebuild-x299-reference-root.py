#!/usr/bin/env python3
"""Rebuild the measured 26B131 KC probe root from local Apple inputs.

No disk device, snapshot or boot EFI is touched. The one unexplained 14-byte
SystemKC-only Radeon difference is intentionally *not* reproduced.
"""

import argparse
import filecmp
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import stat

KERNEL_SHA = '3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83'
KDK_SENTINEL_SHA = 'ab9e5e0998177c0f61867d453c5468106a72dfa8aad49421b75660298941ad1e'
EXCEPTION = Path('AMDRadeonX5000HWServices.kext/Contents/PlugIns/AMDRadeonX5400HWLibs.kext/Contents/MacOS/AMDRadeonX5400HWLibs')
EXCEPTION_SHA = 'a08a1f7270c40f2f2c86180aca5acdf742b8e3760247542051d599067168e697'
ROOT_EXTENSIONS = Path('System/Library/Extensions')


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def files(root):
    # One resource path is a symlink. Count it as a file, as the original
    # donor comparison did, then check its link target separately below.
    return {path.relative_to(root) for path in root.rglob('*') if path.is_file()}


def source_inventory(kdk, donor):
    kdk_files, donor_files = files(kdk), files(donor)
    filtered_kdk = {path for path in kdk_files if not any(part.endswith('.dSYM') for part in path.parts)}
    if len(kdk_files) != 3957 or len(filtered_kdk) != 3748 or len(donor_files) != 3700:
        raise ValueError(f'Unexpected KDK/donor file count: {len(kdk_files)}/{len(filtered_kdk)}/{len(donor_files)}')
    if len(filtered_kdk | donor_files) != 5335 or len((filtered_kdk | donor_files) - donor_files) != 1635:
        raise ValueError('KDK/donor path union differs from measured reference')
    return filtered_kdk, donor_files


def apply_donor_modes(target, manifest_path):
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('schema') != 1 or not isinstance(manifest.get('entries'), list):
        raise ValueError('Unexpected Tahoe extensions donor manifest')
    applied = 0
    for entry in manifest['entries']:
        source = Path(entry['path'])
        try:
            relative = source.relative_to(ROOT_EXTENSIONS)
        except ValueError:
            raise ValueError(f'Unexpected donor path: {source}')
        if '..' in relative.parts:
            raise ValueError(f'Unsafe donor path: {source}')
        path = target / relative
        if not path.exists() and not path.is_symlink():
            raise ValueError(f'Donor manifest path missing after copy: {source}')
        if entry['kind'] == 'symlink':
            if not path.is_symlink() or str(path.readlink()) != entry['link_target']:
                raise ValueError(f'Donor symlink mismatch: {source}')
            continue
        if entry['kind'] not in ('file', 'directory') or path.is_symlink():
            raise ValueError(f'Donor kind mismatch: {source}')
        if entry['kind'] == 'file' and sha(path) != entry['sha256']:
            raise ValueError(f'Donor file hash mismatch: {source}')
        path.chmod(int(entry['mode'], 8))
        applied += 1
    print(f'DONOR MODES: applied {applied} file/directory modes from manifest')


def compare(reference, rebuilt):
    old, new = reference / ROOT_EXTENSIONS, rebuilt / ROOT_EXTENSIONS
    old_files, new_files = files(old), files(new)
    if old_files != new_files:
        raise ValueError(f'Reference file-list mismatch: only-old={len(old_files-new_files)}, only-new={len(new_files-old_files)}')
    different = [path for path in sorted(new_files) if not filecmp.cmp(old / path, new / path, shallow=False)]
    if different != [EXCEPTION]:
        raise ValueError(f'Unexpected reference differences: {different[:8]} (total {len(different)})')
    old_links = {path.relative_to(old): path.readlink() for path in old.rglob('*') if path.is_symlink()}
    new_links = {path.relative_to(new): path.readlink() for path in new.rglob('*') if path.is_symlink()}
    if old_links != new_links:
        raise ValueError('Reference symlink paths or targets differ')
    mode_differences = [path for path in old.rglob('*')
                        if stat.S_IMODE(path.lstat().st_mode) !=
                        stat.S_IMODE((new / path.relative_to(old)).lstat().st_mode)]
    if mode_differences:
        raise ValueError(f'Reference mode mismatch: {len(mode_differences)} paths, first {mode_differences[:3]}')
    if sha(old / EXCEPTION) != EXCEPTION_SHA or sha(new / EXCEPTION) != KDK_SENTINEL_SHA:
        raise ValueError('Radeon exception does not match the two measured hashes')
    for path in (Path('System/Library/Kernels/kernel'), Path('System/Library/CoreServices/SystemVersion.plist')):
        if not filecmp.cmp(reference / path, rebuilt / path, shallow=False):
            raise ValueError(f'Reference differs: {path}')
    original, source = (old / EXCEPTION).read_bytes(), (new / EXCEPTION).read_bytes()
    offsets = [i for i, (a, b) in enumerate(zip(original, source)) if a != b]
    if len(original) != len(source) or len(offsets) != 14 or offsets[0] != 16297966 or offsets[-1] != 16297980:
        raise ValueError('Radeon difference is not the measured 14-byte exception')
    print('REFERENCE COMPARE: 5,333 regular files byte-identical, one symlink target identical; one known SystemKC-only 14-byte exception')
    print('REFERENCE COMPARE: kernel and SystemVersion.plist byte-identical')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kdk-extensions', type=Path, required=True)
    p.add_argument('--donor-extensions', type=Path, required=True)
    p.add_argument('--donor-manifest', type=Path, required=True)
    p.add_argument('--kernel', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--compare-reference', type=Path)
    a = p.parse_args()
    for source in (a.kdk_extensions, a.donor_extensions):
        if source.is_symlink() or not source.is_dir():
            p.error(f'Expected an actual source directory: {source}')
    if a.output.exists() or a.output.is_symlink():
        p.error(f'Output already exists: {a.output}')
    if not a.output.parent.is_dir() or a.output.parent.is_symlink():
        p.error('Output parent must be an existing real directory')
    if sha(a.kernel) != KERNEL_SHA or sha(a.kdk_extensions / EXCEPTION) != KDK_SENTINEL_SHA:
        p.error('Kernel or 25G342 KDK sentinel hash mismatch')
    source_inventory(a.kdk_extensions, a.donor_extensions)

    out = a.output
    out.mkdir()
    target = out / ROOT_EXTENSIONS
    target.parent.mkdir(parents=True)
    shutil.copytree(a.kdk_extensions, target, symlinks=True,
                    ignore=lambda _folder, names: {name for name in names if name.endswith('.dSYM')})
    shutil.copytree(a.donor_extensions, target, symlinks=True, dirs_exist_ok=True)
    apply_donor_modes(target, a.donor_manifest)
    if len(files(target)) != 5335 or sha(target / EXCEPTION) != KDK_SENTINEL_SHA:
        raise ValueError('Copied extension tree differs from the measured input shape')
    (out / 'System/Library/Kernels').mkdir(parents=True)
    shutil.copy2(a.kernel, out / 'System/Library/Kernels/kernel')
    version = out / 'System/Library/CoreServices/SystemVersion.plist'
    version.parent.mkdir(parents=True)
    version.write_bytes(plistlib.dumps({'ProductBuildVersion': '26B131',
                                       'ProductName': 'macOS', 'ProductVersion': '27.2.1'}))
    if sha(version) != '8f0c14f9999e4cd54737553090ce17ee273e9a9e82e3ee993b8e2a0ceddfab44':
        raise ValueError('SystemVersion.plist generation mismatch')
    print('REBUILT: 5,335 extension files, pinned kernel and SystemVersion.plist')
    if a.compare_reference:
        compare(a.compare_reference, out)


if __name__ == '__main__':
    main()
