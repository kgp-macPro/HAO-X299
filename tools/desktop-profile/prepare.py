#!/usr/bin/env python3
"""Generate a 26B131 desktop overlay from the pinned HAO Runtime and a local signed agent."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

FINDER = Path(__file__).resolve().parents[1] / 'finder-agent/prepare.py'
MODULES = ('finder', 'dock', 'option', 'foundation')
ABI_DIR = 'usr/lib/hao/if'
SKYLIGHT = '21acabfab6cc3ec9a3cf6d4d6b637f5a'
FOUNDATION = '5119c02feccd3c209858a2d9e725c718'
DOCK_SYMBOLS = ('_CGSInputButtonState', '_SLSInputButtonState')
OPTION_SYMBOLS = ('_CGSInputModifierKeyState', '_SLSInputModifierKeyState')
FOUNDATION_SYMBOL = (
    '_$s10Foundation14DateComponentsV8calendar8timeZone3era4year5month3day4hour6minute'
    '6second10nanosecond7weekday0O7Ordinal7quarter11weekOfMonth0rS4Year0h7ForWeeksU0'
    'AcA8CalendarVSg_AA04TimeF0VSgSiSgA13ZtcfC'
)
FOUNDATION_LAYOUT = (
    '0.8,8.1,16.8,24.1,32.8,40.1,48.8,56.1,64.8,72.1,80.8,88.1,96.8,104.1,'
    '112.8,120.1,128.8,136.1,144.8,152.1,160.8,168.1'
)
SKYLIGHT_SHA256 = {
    ('dock',): 'a0bb9d28b8c3b030cbebd2b995d4470269e7c3955ff208b2f7fc5a1ded520a1f',
    ('option',): '9f298b9fd7a3196ade14f2aafb3a3c9a8d1679eba4bdf2148bdf2623863e67e4',
    ('dock', 'option'): 'cd2a77b0e61af60abd4c23e860809aad0af4837dc81886a600831379c2546b3f',
}
FOUNDATION_SHA256 = '1a1220644804cd8b9ea448d9a55421dcd3742b8542862fc54c48d2c11541d48d'


def unit(tool, overlay, manifest, uuid, rows, digest):
    relative = f'{ABI_DIR}/{uuid}'
    path = overlay / 'files' / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([*tool, 'write', path, '--uuid', uuid], input=rows, text=True, check=True)
    subprocess.run([*tool, 'check', path, '--uuid', uuid], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected interface-unit digest for {uuid}')
    path.chmod(0o644)
    manifest['files'][relative] = {'sha256': digest, 'mode': '0644', 'owner': 'root:wheel', 'flags': []}
    manifest['dirs'] = {ABI_DIR: {'mode': '0755', 'owner': 'root:wheel'}}


def prepare(generator, output, agent, selected):
    enabled = tuple(name for name in MODULES if name in selected)
    if output.exists() or output.is_symlink():
        raise ValueError(f'Output already exists: {output}')
    if 'finder' in enabled and agent is None:
        raise ValueError('Supply the local Apple-signed Tahoe 25G422 agent with --agent.')
    tool = [sys.executable, '-I', '-B', generator.resolve()]
    with tempfile.TemporaryDirectory(prefix='.desktop-', dir=output.parent) as tmp:
        overlay = Path(tmp) / 'overlay'
        manifest = {'format': 1, 'phase': 'live-capable', 'files': {}}
        if 'finder' in enabled:
            subprocess.run([sys.executable, '-I', '-B', FINDER, agent, overlay], check=True)
            manifest = json.loads((overlay / 'manifest.json').read_text())
        else:
            overlay.mkdir()
        manifest['pack'] = 'x299-26b131-' + '-'.join(enabled)
        pair = tuple(name for name in ('dock', 'option') if name in enabled)
        if pair:
            symbols = (DOCK_SYMBOLS if 'dock' in pair else ()) + (OPTION_SYMBOLS if 'option' in pair else ())
            rows = ''.join(f'{symbol}\tTYPED\tC\t-\t-\t-\t-\n' for symbol in sorted(symbols))
            unit(tool, overlay, manifest, SKYLIGHT, rows, SKYLIGHT_SHA256[pair])
        if 'foundation' in enabled:
            rows = f'{FOUNDATION_SYMBOL}\tTYPED\tK\t-\t-\t{FOUNDATION_LAYOUT}\t-\n'
            unit(tool, overlay, manifest, FOUNDATION, rows, FOUNDATION_SHA256)
        (overlay / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        overlay.rename(output)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('generator', type=Path, help='tools/hao_ifunit.py in the pinned HAO Runtime')
    cli.add_argument('output', type=Path, help='new overlay directory with an existing parent')
    cli.add_argument('modules', choices=MODULES, nargs='+')
    cli.add_argument('--agent', type=Path, help='local Intel iconservicesagent from Tahoe 25G422')
    args = cli.parse_args()
    try:
        prepare(args.generator, args.output, args.agent, args.modules)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
