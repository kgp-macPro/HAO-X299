#!/usr/bin/env python3
"""Prepare the Finder-only HAO overlay from a locally supplied Tahoe 25G422 agent."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

AGENT = Path('System/Library/CoreServices/iconservicesagent')
DONOR_SHA256 = '0c34b609f914b0f1e1e263268528e04715ce59d4de34770cba3af1d40d752de8'


def prepare(source: Path, output: Path) -> None:
    if output.exists() or output.is_symlink():
        raise ValueError(f'Overlay already exists: {output}')
    with tempfile.TemporaryDirectory(prefix='.finder-overlay-', dir=output.parent) as temporary:
        overlay = Path(temporary) / 'overlay'
        agent = overlay / 'files' / AGENT
        agent.parent.mkdir(parents=True)
        shutil.copyfile(source, agent)
        with agent.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != DONOR_SHA256:
            raise ValueError(f'Agent SHA-256 {digest} differs from the verified 25G422 donor.')
        agent.chmod(0o755)
        subprocess.run(['/usr/bin/lipo', agent, '-verify_arch', 'x86_64'], check=True)
        subprocess.run(
            ['/usr/bin/codesign', '--verify', '--strict', '--architecture', 'x86_64',
             '-R', '=anchor apple and identifier "com.apple.iconservicesagent"', agent],
            check=True,
        )
        manifest = {
            'format': 1,
            'pack': 'x299-26b131-finder',
            'phase': 'live-capable',
            'files': {
                AGENT.as_posix(): {
                    'sha256': DONOR_SHA256,
                    'mode': '0755',
                    'owner': 'root:wheel',
                    'flags': ['restricted'],
                },
            },
        }
        (overlay / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        overlay.rename(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('agent', type=Path, help='locally extracted Tahoe 25G422 iconservicesagent')
    parser.add_argument('output', type=Path, help='new overlay directory in local build storage')
    args = parser.parse_args()
    try:
        prepare(args.agent, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
