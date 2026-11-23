#!/usr/bin/env python3
"""Build the Dock-only interface overlay for Golden Gate 26B131."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

UUID = '21acabfab6cc3ec9a3cf6d4d6b637f5a'
UNIT_SHA256 = 'a0bb9d28b8c3b030cbebd2b995d4470269e7c3955ff208b2f7fc5a1ded520a1f'
ABI_DIR = Path('usr/lib/hao/if')
SYMBOLS = ('_CGSInputButtonState', '_SLSInputButtonState')


def prepare(tool: Path, output: Path) -> None:
    if output.exists() or output.is_symlink():
        raise ValueError(f'Overlay already exists: {output}')
    command = [sys.executable, '-I', '-B', tool.resolve()]
    with tempfile.TemporaryDirectory(prefix='.dock-overlay-', dir=output.parent) as temporary:
        overlay = Path(temporary) / 'overlay'
        unit = overlay / 'files' / ABI_DIR / UUID
        unit.parent.mkdir(parents=True)
        rows = ''.join(f'{symbol}\tTYPED\tC\t-\t-\t-\t-\n' for symbol in SYMBOLS)
        subprocess.run(command + ['write', unit, '--uuid', UUID], input=rows, text=True, check=True)
        subprocess.run(command + ['check', unit, '--uuid', UUID], check=True)
        if hashlib.sha256(unit.read_bytes()).hexdigest() != UNIT_SHA256:
            raise ValueError('The generated SkyLight unit differs from the tested unit.')
        unit.chmod(0o644)
        manifest = {
            'format': 1,
            'pack': 'x299-26b131-dock',
            'phase': 'live-capable',
            'files': {
                (ABI_DIR / UUID).as_posix(): {
                    'sha256': UNIT_SHA256,
                    'mode': '0644',
                    'owner': 'root:wheel',
                    'flags': [],
                },
            },
            'dirs': {ABI_DIR.as_posix(): {'mode': '0755', 'owner': 'root:wheel'}},
        }
        (overlay / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        overlay.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generator', type=Path, help='hao_ifunit.py from the pinned HAO Runtime')
    parser.add_argument('output', type=Path, help='new overlay directory in local build storage')
    args = parser.parse_args()
    try:
        prepare(args.generator, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')
