#!/bin/zsh
set -euo pipefail

# Stage Apple's DiskArbitration mount-method preference. No disk is mounted,
# repaired, erased or changed here, and diskarbitrationd is not restarted.
exec /usr/bin/python3 - "$0" "$@" <<'PY'
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shlex
import stat
import subprocess
import sys
import tempfile
import uuid

EXPECTED_BUILD = '26B131'
PREFERENCE = Path('/Library/Preferences/SystemConfiguration/com.apple.DiskArbitration.diskarbitrationd.plist')
STATE = Path(sys.argv[1]).resolve().parent / 'mountmethod-state.json'
EXFAT = Path('/System/Library/Filesystems/exfat.fs/Contents/Info.plist')
MSDOS = Path('/System/Library/Filesystems/msdos.fs/Contents/Info.plist')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(path):
    if not path.exists() and not path.is_symlink():
        return None, None
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode), f'Keine regulaere Datei: {path}')
    require(st.st_size <= 1024 * 1024, f'Konfigurationsdatei unerwartet gross: {path}')
    return path.read_bytes(), st


def atomic_write(path, data, mode, owner=None):
    fd, temporary = tempfile.mkstemp(prefix='.hao-mountmethod-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            os.fchmod(stream.fileno(), mode)
            if owner is not None:
                os.fchown(stream.fileno(), owner[0], owner[1])
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def save_state(data):
    raw = json.dumps(data, sort_keys=True, indent=2).encode() + b'\n'
    atomic_write(STATE, raw, 0o600)


def verify_machine():
    result = subprocess.run(['/usr/bin/sw_vers', '-buildVersion'], capture_output=True,
                            text=True, timeout=5, check=True)
    build = result.stdout.strip()
    require(build == EXPECTED_BUILD, f'Anderer macOS-Build: {build}; erwartet {EXPECTED_BUILD}')
    for label, path in (('ExFAT', EXFAT), ('FAT', MSDOS)):
        with path.open('rb') as stream:
            data = plistlib.load(stream)
        implementation = data.get('FSImplementation')
        require(implementation == ['UserFS', 'kext'],
                f'{label}: FSImplementation unerwartet: {implementation!r}')
    return build


def inspect():
    print('Golden Gate:', verify_machine())
    current, _ = read_regular(PREFERENCE)
    if current is None:
        print('DiskArbitration-Praeferenz: nicht vorhanden')
    else:
        data = plistlib.loads(current)
        require(isinstance(data, dict), 'DiskArbitration-Praeferenz ist kein Dictionary')
        print('DAMountMethod:', repr(data.get('DAMountMethod', '(nicht gesetzt)')))
        print('Praeferenz SHA-256:', digest(current))
    print('ExFAT und FAT: FSImplementation = UserFS, kext')
    print('Lokale Sicherung:', 'vorhanden' if STATE.exists() else 'keine')
    print('Nur gelesen; keine Aenderung an Volumes oder Bootzustand.')


def deploy():
    require(os.geteuid() == 0, 'Fuer die Einstellung sudo im eigenen Terminal verwenden')
    verify_machine()
    require(not STATE.exists(), 'Eine Mountmethoden-Transaktion ist bereits offen; zuerst --restore')
    original, st = read_regular(PREFERENCE)
    data = plistlib.loads(original) if original is not None else {}
    require(isinstance(data, dict), 'DiskArbitration-Praeferenz ist kein Dictionary')
    require(data.get('DAMountMethod') in (None, 'UserFS'),
            f'Bestehende Mountmethode wird nicht ueberschrieben: {data.get("DAMountMethod")!r}')
    require(data.get('DAMountAlwaysRepair') is not True,
            'DAMountAlwaysRepair ist aktiv; keine Aenderung vor einer Einzelpruefung')
    data['DAMountMethod'] = 'kext'
    staged = plistlib.dumps(data, fmt=plistlib.FMT_BINARY, sort_keys=True)
    backup = None
    if original is not None:
        backup = str(STATE.parent / ('mountmethod-original-' + uuid.uuid4().hex + '.plist'))
        backup_path = Path(backup)
        require(not backup_path.exists(), 'Sicherungsdatei existiert bereits; Stopp')
        atomic_write(backup_path, original, 0o600)
    record = {
        'build': EXPECTED_BUILD,
        'preference': str(PREFERENCE),
        'had_original': original is not None,
        'original_sha256': digest(original) if original is not None else None,
        'staged_sha256': digest(staged),
        'original_mode': stat.S_IMODE(st.st_mode) if st is not None else None,
        'original_uid': st.st_uid if st is not None else None,
        'original_gid': st.st_gid if st is not None else None,
        'backup': backup,
        'status': 'pending',
    }
    save_state(record)
    atomic_write(PREFERENCE, staged, stat.S_IMODE(st.st_mode) if st is not None else 0o644,
                 (st.st_uid, st.st_gid) if st is not None else (0, 0))
    actual, _ = read_regular(PREFERENCE)
    require(actual == staged, 'Geschriebene Praeferenz stimmt nicht mit dem Bauplan ueberein')
    record['status'] = 'staged'
    save_state(record)
    print('DAMountMethod=kext gesichert gesetzt; Transaktion:', STATE)
    print('DiskArbitration wurde nicht neu gestartet; Wirkung erst nach Neustart pruefen.')
    print('Keine Festplatte, EFI, Kernel Collection oder System-Snapshot geaendert.')
    print('Rueckstellung: sudo /bin/zsh ' + shlex.quote(sys.argv[1]) + ' --restore')


def restore():
    require(os.geteuid() == 0, 'Fuer die Rueckstellung sudo im eigenen Terminal verwenden')
    verify_machine()
    require(STATE.is_file() and not STATE.is_symlink(), 'Keine offene Mountmethoden-Transaktion')
    record = json.loads(STATE.read_text())
    require(record.get('build') == EXPECTED_BUILD and record.get('preference') == str(PREFERENCE),
            'Sicherungsdaten passen nicht zu diesem System')
    current, _ = read_regular(PREFERENCE)
    require(current is not None and digest(current) == record.get('staged_sha256'),
            'Praeferenz wurde seit dem Test geaendert; Sicherungsstand nicht blind ueberschreiben')
    if record.get('had_original'):
        backup_path = Path(record['backup'])
        backup, _ = read_regular(backup_path)
        require(backup is not None and digest(backup) == record.get('original_sha256'),
                'Originalsicherung fehlt oder hat sich geaendert')
        atomic_write(PREFERENCE, backup, record['original_mode'],
                     (record['original_uid'], record['original_gid']))
        require(PREFERENCE.read_bytes() == backup, 'Rueckstellung konnte nicht verifiziert werden')
    else:
        PREFERENCE.unlink()
        require(not PREFERENCE.exists(), 'Praeferenzdatei blieb nach Rueckstellung bestehen')
    STATE.unlink()
    print('Vorheriger DiskArbitration-Zustand exakt wiederhergestellt.')
    print('DiskArbitration wurde nicht neu gestartet; Wirkung nach Neustart pruefen.')


def main():
    require(len(sys.argv) == 3 and sys.argv[2] in ('--inspect', '--deploy', '--restore'),
            'Verwendung: 970-DiskArbitration-Kextpfad.command --inspect|--deploy|--restore')
    {'--inspect': inspect, '--deploy': deploy, '--restore': restore}[sys.argv[2]]()


if __name__ == '__main__':
    main()
PY
