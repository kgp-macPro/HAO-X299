#!/usr/bin/env python3
"""Build a signed x86_64 control and a one-byte-invalidated copy."""
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
VALID = HERE / 'amfi-valid'
TAMPERED = HERE / 'amfi-tampered'
MARKER = bytes.fromhex('57584172')


def main():
    if VALID.exists() or TAMPERED.exists():
        raise RuntimeError('Remove old local probe outputs before rebuilding')
    subprocess.run(['clang', '-arch', 'x86_64', str(HERE / 'amfi-probe.s'),
                    '-o', str(VALID)], check=True)
    subprocess.run(['codesign', '--force', '--sign', '-', '--options', 'runtime',
                    str(VALID)], check=True)
    subprocess.run(['codesign', '--verify', '--strict', str(VALID)], check=True)
    data = VALID.read_bytes()
    if data.count(MARKER) != 1:
        raise RuntimeError('Expected code marker is not unique; refusing to alter binary')
    position = data.index(MARKER)
    damaged = bytearray(data)
    damaged[position] ^= 0x11
    TAMPERED.write_bytes(damaged)
    shutil.copymode(VALID, TAMPERED)
    if subprocess.run(['codesign', '--verify', '--strict', str(TAMPERED)],
                      capture_output=True).returncode == 0:
        raise RuntimeError('Negative control still verifies; refusing to continue')
    print('Signed probe verifies; one-byte-damaged copy fails signature verification.')
    print('Run these only inside the disposable Recovery VM.')


if __name__ == '__main__':
    main()
