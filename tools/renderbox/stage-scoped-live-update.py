#!/usr/bin/env python3
"""Stage a three-file scoped Radeon VII update from the running 26B131 framework.

This reads the installed framework and writes only to a new local directory.
It neither patches the System volume nor selects a boot snapshot.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FRAMEWORK = Path('/System/Library/PrivateFrameworks/RenderBox.framework')
VERSION = Path('Versions/A')
HELPER_SHA256 = '5cc11bf5a0fd3907535e42e7cd82e7e94c9041e4ae08fffcf09c0d65e63bb20f'
CHANGED = {'RenderBox', 'rbfix.dylib', '_CodeSignature/CodeResources'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*argv):
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout


def files(root):
    return {str(p.relative_to(root)): sha(p) for p in root.rglob('*') if p.is_file() and not p.is_symlink()}


def copy_framework(source, destination):
    destination.mkdir()
    for path in sorted(source.rglob('*')):
        target = destination / path.relative_to(source)
        if path.is_symlink():
            target.symlink_to(os.readlink(path))
        elif path.is_dir():
            target.mkdir(exist_ok=True)
        elif path.is_file():
            shutil.copyfile(path, target)
            target.chmod(path.stat().st_mode & 0o777)
        else:
            raise ValueError(f'Unexpected framework item: {path}')


def stage(helper, output):
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new, nonexistent output directory')
    if run('/usr/bin/sw_vers', '-buildVersion').strip() != '26B131':
        raise ValueError('Boot the target Golden Gate 26B131 installation first')
    if sha(helper) != HELPER_SHA256:
        raise ValueError('Helper differs from the physically tested X299 build')
    run('/usr/bin/codesign', '--verify', '--strict', helper)
    current = FRAMEWORK / VERSION
    if not (current / 'rbfix.dylib').is_file():
        raise ValueError('The installed Radeon VII RenderBox helper is missing')
    if '@loader_path/rbfix.dylib' not in run('/usr/bin/otool', '-L', current / 'RenderBox'):
        raise ValueError('The installed RenderBox does not load rbfix.dylib')
    run('/usr/bin/codesign', '--verify', '--strict', '--deep', FRAMEWORK)
    before = files(current)
    with tempfile.TemporaryDirectory(prefix='.scoped-renderbox-', dir=output.parent) as tmp:
        temp = Path(tmp)
        copied = temp / 'RenderBox.framework'
        copy_framework(FRAMEWORK, copied)
        staged = copied / VERSION
        shutil.copyfile(helper, staged / 'rbfix.dylib')
        (staged / 'rbfix.dylib').chmod(0o755)
        run('/usr/bin/codesign', '--force', '--sign', '-', '--timestamp=none', copied)
        run('/usr/bin/codesign', '--verify', '--strict', '--deep', copied)
        after = files(staged)
        if before.keys() != after.keys():
            raise ValueError('The framework file list changed unexpectedly')
        changed = {p for p in before if before[p] != after[p]}
        if not changed <= CHANGED or 'rbfix.dylib' not in changed:
            raise ValueError(f'Unexpected framework changes: {sorted(changed)}')
        manifest = {'format': 1, 'pack': 'x299-scoped-renderbox-26b131-candidate',
                    'phase': 'live-capable', 'files': {}}
        overlay = temp / 'overlay'
        for name in sorted(CHANGED):
            source = staged / name
            relative = str(Path('System/Library/PrivateFrameworks/RenderBox.framework') / VERSION / name)
            destination = overlay / 'files' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            mode = '0644' if name == '_CodeSignature/CodeResources' else '0755'
            destination.chmod(int(mode, 8))
            manifest['files'][relative] = {'sha256': sha(source), 'mode': mode,
                                           'owner': 'root:wheel', 'flags': ['restricted']}
        (overlay / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        (temp / 'before-sha256.json').write_text(json.dumps({p: before[p] for p in sorted(CHANGED)}, indent=2) + '\n')
        shutil.move(str(overlay), str(output))
        shutil.copyfile(temp / 'before-sha256.json', output / 'before-sha256.json')
    print(f'Staged three-file update: {output}')
    print('No System file or boot snapshot changed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('helper', type=Path, help='locally built scoped Radeon VII rbfix.dylib')
    parser.add_argument('output', type=Path, help='new local overlay directory')
    args = parser.parse_args()
    try:
        stage(args.helper, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
