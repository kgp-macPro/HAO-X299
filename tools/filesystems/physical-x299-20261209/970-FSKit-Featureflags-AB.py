#!/usr/bin/python3
"""Guarded, reversible Golden Gate filesystem probe A/B. Local experiment."""

import hashlib
import json
import os
import platform
import plistlib
import sys
import tempfile
from pathlib import Path


ROOT = Path('/Library/Preferences/FeatureFlags/Domain')
STATE = Path(__file__).with_name('fskit-featureflags-ab-state.json')
FLAGS = {
    'FSKit': 'msdosUseFSKitModule',
    'DiskArbitration': 'FSKitModulesProbe',
}
EXPECTED_BUILD = '26B131'


def fail(message):
    raise RuntimeError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def target_bytes(domain, flag):
    return plistlib.dumps({flag: {'Enabled': False}}, fmt=plistlib.FMT_XML)


def check_host():
    import subprocess
    version = subprocess.check_output(['/usr/bin/sw_vers', '-buildVersion'], text=True).strip()
    if version != EXPECTED_BUILD or platform.machine() != 'x86_64':
        fail(f'Nur Golden Gate Intel {EXPECTED_BUILD}; gefunden {version} {platform.machine()}')
    for domain, flag in FLAGS.items():
        system = Path('/System/Library/FeatureFlags/Domain') / (domain + '.plist')
        if not system.is_file() or flag not in plistlib.loads(system.read_bytes()):
            fail(f'System-Feature fehlt: {domain}/{flag}')


def check_parent():
    for path in (ROOT.parent.parent, ROOT.parent, ROOT):
        if path.exists() and (path.is_symlink() or not path.is_dir()):
            fail(f'Unerwarteter Pfad: {path}')


def files():
    return [(ROOT / (domain + '.plist'), target_bytes(domain, flag))
            for domain, flag in FLAGS.items()]


def inspect():
    check_host()
    check_parent()
    if STATE.exists():
        fail('A/B ist bereits vorgemerkt; --check oder --restore verwenden')
    for path, _ in files():
        if path.exists() or path.is_symlink():
            fail(f'Vorhandene lokale Feature-Flag-Datei nicht überschreiben: {path}')
    print('Golden Gate 26B131 Intel; beide System-Flags vorhanden.')
    for domain, flag in FLAGS.items():
        print(f'Vorgemerkt: {domain}/{flag} = false (lokale Data-Volume-Überschreibung)')
    print('Beide Zieldateien und A/B-Beleg fehlen derzeit; keine bestehende Einstellung wird ersetzt.')
    print('Wirksamkeit erst nach Neustart anhand der DiskArbitration-Logs und Mounts prüfen.')
    print('Kein Zugriff auf Dateisystem-Volumes, EFI, Kernel Collection oder System-Snapshot.')


def write_atomic(path, data, mode):
    fd, temp = tempfile.mkstemp(prefix='.hao-fskit-', dir=str(path.parent))
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def deploy():
    inspect()
    if os.geteuid() != 0:
        fail('Zum Schreiben sudo im eigenen Terminal verwenden')
    created = []
    try:
        for directory in (ROOT.parent, ROOT):
            if not directory.exists():
                directory.mkdir(mode=0o755)
                created.append(str(directory))
        for path, data in files():
            write_atomic(path, data, 0o644)
            if path.read_bytes() != data:
                fail(f'Nachprüfung fehlgeschlagen: {path}')
        state = {'build': EXPECTED_BUILD, 'created_directories': created,
                 'files': {str(path): sha256(data) for path, data in files()}}
        write_atomic(STATE, json.dumps(state, sort_keys=True, indent=2).encode(), 0o600)
    except Exception:
        if not STATE.exists():
            for path, data in files():
                if path.is_file() and sha256(path.read_bytes()) == sha256(data):
                    path.unlink()
            for directory in reversed(created):
                path = Path(directory)
                if path.is_dir() and not any(path.iterdir()):
                    path.rmdir()
        raise
    print('Zwei Feature-Flag-Überschreibungen geprüft vorgemerkt; erst nach Neustart testen.')
    print(f'Rückstellung: sudo /usr/bin/python3 {__file__!r} --restore')


def check():
    check_host()
    check_parent()
    if not STATE.is_file():
        fail('A/B-Beleg fehlt')
    state = json.loads(STATE.read_text())
    if state.get('build') != EXPECTED_BUILD:
        fail('Build im Beleg stimmt nicht')
    expected = {str(path): sha256(data) for path, data in files()}
    if state.get('files') != expected:
        fail('A/B-Beleg stimmt nicht mit Kandidat überein')
    for path, data in files():
        if path.is_symlink() or not path.is_file() or path.read_bytes() != data:
            fail(f'Zieldatei verändert: {path}')
    print('Beide A/B-Feature-Flag-Dateien und Prüfsummen stimmen.')
    return state


def restore():
    state = check()
    if os.geteuid() != 0:
        fail('Zum Rückstellen sudo im eigenen Terminal verwenden')
    for path, _ in files():
        path.unlink()
    for directory in reversed(state.get('created_directories', [])):
        path = Path(directory)
        if path in (ROOT, ROOT.parent) and path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    STATE.unlink()
    print('Beide lokalen Feature-Flag-Überschreibungen entfernt; Standard nach Neustart wirksam.')


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2 or sys.argv[1] not in ('--inspect', '--deploy', '--check', '--restore'):
            fail('Verwendung: --inspect | --deploy | --check | --restore')
        {'--inspect': inspect, '--deploy': deploy, '--check': check, '--restore': restore}[sys.argv[1]]()
    except Exception as error:
        print(f'ABBRUCH: {error}', file=sys.stderr)
        sys.exit(1)
