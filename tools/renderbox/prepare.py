#!/usr/bin/env python3
"""Build a local Golden Gate 26B131 X299 RenderBox overlay from native Intel inputs."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent
FRAMEWORK = Path('System/Library/PrivateFrameworks/RenderBox.framework')
VERSION = FRAMEWORK / 'Versions/A'
INSTALL_NAME = '@loader_path/rbfix.dylib'
PATCHER = 'b3367205d7244fb4289a186cb487fea3f3a40235'
CACHE_UUID = '262fa161f25b34f2b18bc7ed4369d620'
EXTRACTED = 'c57899e8e4f2ece8a0c40454bb7b06a7fe1789dfe6fec82c7d1987d1b0d48f7b'
SCOPED_HELPER = '5cc11bf5a0fd3907535e42e7cd82e7e94c9041e4ae08fffcf09c0d65e63bb20f'
RESOURCES = {
    'default.metallib': '50f771b5b2564d36ab25e80b9642cf5e97fbe86e715befea1e37d8ec29252230',
    'archive.metallib': 'a80e810e9185a1226113d6f229ac960a243980fbaa20c2db728be0e495c020b3',
    'Info.plist': 'ed6b3f5ba921ca3465b1c8d2e7c4bc76f4b5238d89e82f840e781385580a0e41',
    'version.plist': '432c57baf5cac5ef6c02b48995c0b632424a11c7c6182b3a88cc7131c9983ef1',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*parts, **kwargs):
    return subprocess.run(parts, check=True, **kwargs)


def restore_tlv(data):
    # The pinned extraction has three 24-byte cache TLV descriptors. Recover
    # their relative offsets into its 24-byte standalone __thread_bss.
    data = bytearray(data)
    for index in range(3):
        offset = 0x2212C0 + 24 * index
        entry = struct.unpack_from('<3Q', data, offset)
        if entry != (0, 0x91 | (8 * index << 32), 0x1800000000):
            raise ValueError('Unexpected cached thread-local descriptor')
        struct.pack_into('<3Q', data, offset, 0, 0, 8 * index)
    return bytes(data)


def prepare(args):
    if args.output.exists() or args.output.is_symlink():
        raise ValueError('Choose a new output directory.')
    pin = run('/usr/bin/git', '-C', args.patcher, 'rev-parse', 'HEAD', capture_output=True, text=True).stdout.strip()
    if pin != PATCHER:
        raise ValueError('The RenderBox extractor requires the documented HAO Patcher pin.')
    for name, expected in RESOURCES.items():
        if sha(args.resources / name) != expected:
            raise ValueError(f'Unexpected Golden Gate resource: {name}')
    with tempfile.TemporaryDirectory(prefix='.renderbox-', dir=args.output.parent) as tmp:
        temp = Path(tmp)
        env = os.environ | {'TMPDIR': str(temp) + '/'}
        overlay = temp / 'overlay'
        framework = temp / 'RenderBox.framework'
        version = framework / 'Versions/A'
        resource_dir = version / 'Resources'
        resource_dir.mkdir(parents=True)
        for name in RESOURCES:
            shutil.copyfile(args.resources / name, resource_dir / name)
        (framework / 'Versions/Current').symlink_to('A')
        (framework / 'RenderBox').symlink_to('Versions/Current/RenderBox')
        (framework / 'Resources').symlink_to('Versions/Current/Resources')
        raw = temp / 'extracted'
        report = temp / 'extract.json'
        run(sys.executable, '-I', '-B', args.patcher / 'tools/cache-dylib/cache_dylib.py',
            'extract', args.cache, 'x86_64', '/' + str(VERSION / 'RenderBox'), raw, '--report', report, env=env)
        if json.loads(report.read_text())['cache']['uuid'] != CACHE_UUID or sha(raw) != EXTRACTED:
            raise ValueError('The extracted native RenderBox is outside the tested 26B131 baseline.')
        spec = importlib.util.spec_from_file_location('hao_edit_macho', args.patcher / 'tools/edit-engine/src/macho.py')
        macho = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(macho)
        # The pinned HAO helper validates absolute paths. Use it to allocate the
        # command and replace only the equal-length name field with our fixed loader path.
        temporary_name = '/' + INSTALL_NAME[1:]
        patched, (start, end), _ = macho.add_dylib(restore_tlv(raw.read_bytes()), temporary_name,
            timestamp=2, current_version=0x10000, compat_version=0x10000)
        patched = bytearray(patched)
        field = start + 24
        name = temporary_name.encode()
        if field + len(name) >= end or patched[field:field + len(name) + 1] != name + b'\0':
            raise ValueError('Unexpected adapter load-command layout.')
        patched[field:field + len(name)] = INSTALL_NAME.encode()
        if macho.Image(patched).dylib_names()[-1] != (macho.LC_LOAD_DYLIB, INSTALL_NAME):
            raise ValueError('Adapter dependency did not round-trip.')
        image = version / 'RenderBox'
        image.write_bytes(patched)
        image.chmod(0o755)
        adapter = version / 'rbfix.dylib'
        if args.scoped_helper:
            if sha(args.scoped_helper) != SCOPED_HELPER:
                raise ValueError('Scoped helper differs from the physically tested X299 binary')
            run('/usr/bin/codesign', '--verify', '--strict', args.scoped_helper)
            shutil.copyfile(args.scoped_helper, adapter)
            adapter.chmod(0o755)
        else:
            run('/usr/bin/xcrun', '--sdk', 'macosx', 'clang', '-arch', 'x86_64', '-mmacosx-version-min=26.0',
                '-O2', '-fobjc-arc', '-dynamiclib', '-install_name', INSTALL_NAME,
                '-framework', 'Foundation', '-framework', 'Metal', '-framework', 'CoreFoundation',
                SOURCE / 'AgentRenderBoxFix.m', SOURCE / 'DestinationRead.m', '-o', adapter, env=env)
            run('/usr/bin/codesign', '--force', '--sign', '-', adapter)
        run('/usr/bin/codesign', '--force', '--sign', '-', framework)
        run('/usr/bin/codesign', '--verify', '--strict', '--deep', framework)
        run('/usr/bin/otool', '-L', image)
        manifest = {'format': 1, 'pack': 'x299-renderbox-26b131', 'phase': 'live-capable', 'files': {}}
        paths = ('RenderBox', 'rbfix.dylib', 'Resources/default.metallib', '_CodeSignature/CodeResources')
        for name in paths:
            source = version / name
            relative = str(VERSION / name)
            destination = overlay / 'files' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            mode = '0755' if name in ('RenderBox', 'rbfix.dylib') else '0644'
            destination.chmod(int(mode, 8))
            manifest['files'][relative] = {'sha256': sha(source), 'mode': mode,
                                          'owner': 'root:wheel', 'flags': ['restricted']}
        (overlay / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        overlay.rename(args.output)
        print(f'Generated four-file HAO overlay at {args.output}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('patcher', type=Path, help='local checkout at the pinned HAO Patcher commit')
    cli.add_argument('cache', type=Path, help='native 26B131 OS cache directory, with its x86_64 subcaches')
    cli.add_argument('resources', type=Path, help='original 26B131 RenderBox.framework/Versions/A/Resources')
    cli.add_argument('output', type=Path, help='new local HAO overlay directory')
    cli.add_argument('--scoped-helper', type=Path,
                     help='locally built, exact tested X299 scoped helper; default keeps historical builder')
    args = cli.parse_args()
    try:
        prepare(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
