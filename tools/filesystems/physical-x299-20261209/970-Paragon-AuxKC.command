#!/bin/zsh
set -euo pipefail

# Stage only the exact, offline-built Paragon AuxKC on Golden Gate's Data volume.
# No filesystem mount, disk repair, EFI edit, kext rebuild, or reboot.
exec /usr/bin/python3 - "$0" "$@" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys

HERE = Path(sys.argv[1]).resolve().parent
SOURCE = HERE / 'aux-offline/AuxiliaryKernelExtensions.kc'
STATE = HERE / 'paragon-auxkc-state.json'
DATA = Path('/System/Volumes/Data')
NAME = 'AuxiliaryKernelExtensions.kc'
SOURCE_SHA = '32398f47f256ca2f5d50048e0c1b888aba0eda72fd37900bc1f908b7a5036f7f'
BOOT_SHA = 'cd16f7f9b706916fddcfa22e560b5c8c2e33bb5dd717872a84492defd9b28d5d'
SYSTEM_SHA = '5853c29a5b1c632f936a11472b274fda5e369bec512f20bb70f0c4d87e64664a'
KEXT_FILES = {
    '/Library/Extensions/ufsd_ExtFS.kext/Contents/MacOS/ufsd_ExtFS':
        '152c8820ff119fd7e04c2507f39c422050b42ced0ec2fd2cc60d0ee085ccc85b',
    '/Library/Extensions/ufsd_NTFS.kext/Contents/MacOS/ufsd_NTFS':
        'ce6cb5fcb23875a87b5e4240014a8f94ff6c0e5a1f4d9de63bb81f48d81c7517',
    '/Library/Extensions/ufsd_ExtFS.kext/Contents/Info.plist':
        'e3870e5c9ac35eb629bdb8c67cb1c8b3e93753c4b81406e34168601715ee8399',
    '/Library/Extensions/ufsd_NTFS.kext/Contents/Info.plist':
        '9b4f24b33aea916c0398590b46ec806ef6ebc16374e23bc2ea61290689839e03',
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def command(*args):
    return subprocess.run(args, capture_output=True, timeout=20)


def data_uuid(root):
    result = command('/usr/sbin/diskutil', 'info', '-plist', str(root))
    require(result.returncode == 0, 'Datenvolume nicht identifizierbar')
    info = plistlib.loads(result.stdout)
    require(info.get('FilesystemType') == 'apfs' and info.get('VolumeUUID'),
            'Ziel ist kein eindeutig identifiziertes APFS-Volume')
    require(info.get('MountPoint') == str(root), 'Ziel ist nicht als eigenes Volume eingehaengt')
    return info['VolumeUUID']


def live_preflight():
    require(os.geteuid() == 0, 'Bitte sudo im eigenen Terminal verwenden')
    result = command('/usr/bin/sw_vers', '-buildVersion')
    require(result.returncode == 0 and result.stdout.decode().strip() == '26B131',
            'Nur auf Golden Gate 26B131 vorbereiten')
    args = command('/usr/sbin/sysctl', '-n', 'kern.bootargs')
    require(args.returncode == 0 and 'auxKCAtBoot=false' in args.stdout.decode(),
            'Unerwartete Boot-Argumente; abgebrochen')
    require(os.path.samefile('/Library/KernelCollections', DATA / 'Library/KernelCollections'),
            'Aktives /Library/KernelCollections ist nicht das Golden-Gate-Datenvolume')
    for path, digest in (
        ('/System/Library/KernelCollections/BootKernelExtensions.kc', BOOT_SHA),
        ('/System/Library/KernelCollections/SystemKernelExtensions.kc', SYSTEM_SHA),
        (SOURCE, SOURCE_SHA),
        *KEXT_FILES.items(),
    ):
        require(sha(path) == digest, f'Pruefsumme geaendert: {path}')
    headers = command('/usr/bin/otool', '-l', str(SOURCE))
    require(headers.returncode == 0, 'AuxKC-Inhalt nicht lesbar')
    entries = [line.strip().split()[1] for line in headers.stdout.decode().splitlines()
               if line.strip().startswith('entry_id ')]
    require(entries == ['com.paragon-software.filesystems.extfs',
                        'com.paragon-software.filesystems.ntfs'],
            'AuxKC enthaelt unerwartete Treiber')
    return data_uuid(DATA)


def write_new_state(record):
    old_umask = os.umask(0o077)
    try:
        fd = os.open(STATE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'w') as f:
            json.dump(record, f, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
    finally:
        os.umask(old_umask)


def update_state(record):
    temp = STATE.with_name(STATE.name + f'.{os.getpid()}.tmp')
    old_umask = os.umask(0o077)
    try:
        with open(temp, 'x') as f:
            json.dump(record, f, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, STATE)
    finally:
        os.umask(old_umask)
        if temp.exists():
            temp.unlink()


def stage():
    uuid = live_preflight()
    target = DATA / 'Library/KernelCollections' / NAME
    require(not target.exists() and not target.is_symlink(),
            'AuxKC bereits vorhanden; keine bestehende Sammlung ersetzen')
    require(not STATE.exists(), 'Fruehere Paragon-Transaktion vorhanden; abgebrochen')
    record = {'status': 'prepared', 'build': '26B131', 'data_volume_uuid': uuid,
              'source_sha256': SOURCE_SHA, 'original_target': 'absent'}
    write_new_state(record)
    temp = target.with_name('.' + NAME + f'.{os.getpid()}.tmp')
    installed = False
    try:
        with open(SOURCE, 'rb') as inp, open(temp, 'xb') as out:
            for chunk in iter(lambda: inp.read(1024 * 1024), b''):
                out.write(chunk)
            out.flush()
            os.fsync(out.fileno())
        os.chown(temp, 0, 0)
        os.chmod(temp, 0o644)
        require(sha(temp) == SOURCE_SHA, 'Kopie stimmt nicht mit Kandidat ueberein')
        require(not target.exists() and not target.is_symlink(), 'Ziel wurde inzwischen belegt')
        os.link(temp, target)
        installed = True
        temp.unlink()
        require(sha(target) == SOURCE_SHA, 'Installierte AuxKC hat falsche Pruefsumme')
        record['status'] = 'staged'
        update_state(record)
    except Exception:
        if temp.exists():
            temp.unlink()
        if installed and target.exists() and sha(target) == SOURCE_SHA:
            target.unlink()
        raise
    print('Paragon AuxKC fuer den naechsten Golden-Gate-Start vorgemerkt.')
    print('Nur extFS und NTFS; kein Treiber jetzt geladen, kein Volume gemountet.')
    print('Originalzustand: keine AuxKC. Rueckstellung per --restore, auch aus Tahoe moeglich.')


def restore(root):
    require(os.geteuid() == 0, 'Bitte sudo im eigenen Terminal verwenden')
    record = json.loads(STATE.read_text())
    require(record.get('status') in ('prepared', 'staged')
            and record.get('original_target') == 'absent'
            and record.get('source_sha256') == SOURCE_SHA,
            'Keine passende Rueckstelltransaktion')
    root = Path(root)
    require(data_uuid(root) == record.get('data_volume_uuid'),
            'Anderes Datenvolume; nichts entfernt')
    target = root / 'Library/KernelCollections' / NAME
    if not target.exists() and not target.is_symlink() and record['status'] == 'prepared':
        record['status'] = 'restored'
        update_state(record)
        print('Kein Paragon AuxKC installiert; abgebrochene Vorbereitung geschlossen.')
        return
    require(target.is_file() and not target.is_symlink() and sha(target) == SOURCE_SHA,
            'Installierte AuxKC weicht vom Kandidat ab; nichts entfernt')
    target.unlink()
    record['status'] = 'restored'
    update_state(record)
    print('Paragon AuxKC entfernt; urspruenglich war dort keine Sammlung.')
    print('Keine Festplatte, EFI oder System-Snapshot geaendert.')


def restore_auto():
    require(os.geteuid() == 0, 'Bitte sudo im eigenen Terminal verwenden')
    record = json.loads(STATE.read_text())
    expected_uuid = record.get('data_volume_uuid')
    require(isinstance(expected_uuid, str) and expected_uuid,
            'Gesicherte Data-Volume-UUID fehlt')
    candidates = [DATA] + [path for path in Path('/Volumes').iterdir() if path.is_dir()]
    matches = []
    for path in candidates:
        try:
            if data_uuid(path) == expected_uuid and not any(os.path.samefile(path, old)
                                                            for old in matches):
                matches.append(path)
        except (OSError, RuntimeError, ValueError, plistlib.InvalidFileException):
            continue
    require(len(matches) == 1,
            'Golden-Gate-Datenvolume nicht eindeutig eingehaengt; zuerst in Tahoe einhaengen')
    restore(matches[0])


def postboot():
    uuid = live_preflight()
    record = json.loads(STATE.read_text())
    require(record.get('status') == 'staged' and record.get('data_volume_uuid') == uuid,
            'Keine passende installierte Paragon-Sammlung')
    target = DATA / 'Library/KernelCollections' / NAME
    require(target.is_file() and not target.is_symlink() and sha(target) == SOURCE_SHA,
            'Paragon AuxKC stimmt nicht mit dem Kandidat ueberein')
    boot = command('/usr/sbin/sysctl', '-n', 'kern.boottime')
    found = re.search(r'sec\s*=\s*(\d+)', boot.stdout.decode()) if boot.returncode == 0 else None
    require(found is not None and int(found.group(1)) > STATE.stat().st_mtime,
            'Sammlung wurde nach diesem Systemstart installiert; zuerst neu starten')
    for identifier in ('com.paragon-software.filesystems.extfs',
                       'com.paragon-software.filesystems.ntfs'):
        result = command('/usr/bin/kmutil', 'showloaded', '-b', identifier)
        output = result.stdout.decode(errors='replace')
        error = result.stderr.decode(errors='replace')
        print(identifier + ':', 'geladen' if result.returncode == 0 and identifier in output
              else 'nicht als geladen nachgewiesen')
        if result.returncode != 0:
            print('  kmutil Exit-Code:', result.returncode, error[-300:])
    print('Keine Windows-, Linux- oder Scratch-Partition gemountet oder geaendert.')


args = sys.argv[2:]
if args == ['--stage']:
    stage()
elif args == ['--postboot']:
    postboot()
elif args == ['--restore']:
    restore(DATA)
elif args == ['--restore-auto']:
    restore_auto()
elif len(args) == 3 and args[:2] == ['--restore', '--data-root']:
    restore(args[2])
else:
    raise SystemExit('Verwendung: --stage | --postboot | --restore | --restore-auto | --restore --data-root /Volumes/Golden-Gate-Data')
PY
