#!/usr/bin/python3
"""Remove only Scratch's ro,noauto fstab row, with exact-byte rollback."""

import hashlib
import json
import os
import plistlib
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
FSTAB = Path('/private/etc/fstab')
STATE = HERE / 'scratch-fstab-unlock-state.json'
BACKUP = HERE / 'scratch-fstab-original.bak'
TARGET = b'UUID=DFAA2268-0E7E-3C53-9242-6D8F100483DF\tnone\texfat\tro,noauto\t0\t0\n'
EXPECTED = {
    'VolumeUUID': 'DFAA2268-0E7E-3C53-9242-6D8F100483DF',
    'DiskUUID': 'F7486D1C-C581-496F-9571-EEB02E397097',
    'FilesystemType': 'exfat', 'VolumeName': 'Scratch',
    'Size': 999993376768, 'MountPoint': '/Volumes/Scratch',
}


def fail(message):
    raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path, data, mode, uid, gid):
    fd, temp = tempfile.mkstemp(prefix='.hao-scratch-fstab-', dir=str(path.parent))
    try:
        os.fchmod(fd, mode)
        os.fchown(fd, uid, gid)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def machine_and_volume():
    build = subprocess.check_output(['/usr/bin/sw_vers', '-buildVersion'], text=True).strip()
    if build != '26B131':
        fail(f'Nur Golden Gate 26B131; gefunden {build}')
    if Path('/etc/fstab').resolve() != FSTAB or FSTAB.is_symlink():
        fail('fstab-Pfad unerwartet')
    result = subprocess.run(['/usr/sbin/diskutil', 'info', '-plist', '/Volumes/Scratch'],
                            capture_output=True, timeout=10)
    if result.returncode:
        fail('Scratch-Identität nicht lesbar')
    info = plistlib.loads(result.stdout)
    for key, value in EXPECTED.items():
        if info.get(key) != value:
            fail(f'Scratch-Identität unklar: {key}')
    mount = subprocess.check_output(['/sbin/mount'], text=True, timeout=5)
    row = next((line for line in mount.splitlines()
                if line.startswith('/dev/' + info['DeviceIdentifier'] + ' on /Volumes/Scratch (')), None)
    if not row or 'read-only' not in row:
        fail('Scratch muss vor der fstab-Änderung schreibgeschützt eingehängt sein')
    return info['DeviceIdentifier']


def plan():
    current = FSTAB.read_bytes()
    lines = current.splitlines(keepends=True)
    if lines.count(TARGET) != 1:
        fail('Genau der erwartete Scratch-Eintrag muss einmal vorhanden sein')
    if any(b'DFAA2268-0E7E-3C53-9242-6D8F100483DF' in line and line != TARGET
           for line in lines):
        fail('Weitere Scratch-Regel in fstab; Abbruch')
    updated = b''.join(line for line in lines if line != TARGET)
    if b'LABEL=Windows\tnone\tntfs\tro,noauto\t0\t0\n' not in updated:
        fail('Windows-Schutzregel nicht wie erwartet vorhanden')
    return current, updated


def inspect():
    device = machine_and_volume()
    if STATE.exists() or BACKUP.exists():
        fail('Scratch-fstab-Transaktion bereits vorhanden')
    before, after = plan()
    print(f'Scratch {device} eindeutig geprüft; aktuell nur lesend eingehängt.')
    print('Entfernt wird nur: ' + TARGET.decode().strip())
    print(f'fstab: {len(before)} -> {len(after)} Bytes; Windows-Regel bleibt exakt erhalten.')
    print('Keine Änderung an EFI, Snapshot, Paragon oder anderen Volumes.')


def deploy():
    inspect()
    if os.geteuid() != 0:
        fail('Bitte sudo im eigenen Terminal verwenden')
    before, after = plan()
    st = FSTAB.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_gid != 0:
        fail('fstab-Eigentümer oder Dateityp unerwartet')
    mode = stat.S_IMODE(st.st_mode)
    atomic(BACKUP, before, 0o600, 0, 0)
    record = {'build': '26B131', 'before': digest(before), 'after': digest(after),
              'mode': mode, 'uid': st.st_uid, 'gid': st.st_gid, 'status': 'prepared'}
    atomic(STATE, json.dumps(record, sort_keys=True).encode(), 0o600, 0, 0)
    atomic(FSTAB, after, mode, st.st_uid, st.st_gid)
    if FSTAB.read_bytes() != after:
        fail('Nachprüfung der geänderten fstab fehlgeschlagen')
    record['status'] = 'staged'
    atomic(STATE, json.dumps(record, sort_keys=True).encode(), 0o600, 0, 0)
    print('Scratch-ro,noauto-Eintrag vollständig entfernt; Original bytegenau gesichert.')
    print('Scratch ist noch schreibgeschützt eingehängt; jetzt nur Scratch neu mounten.')
    print(f'Rückstellung: sudo /usr/bin/python3 {__file__!r} --restore')


def restore():
    if os.geteuid() != 0:
        fail('Bitte sudo im eigenen Terminal verwenden')
    if not STATE.is_file() or STATE.is_symlink() or not BACKUP.is_file() or BACKUP.is_symlink():
        fail('Sicherungsbeleg oder Original fehlt')
    record = json.loads(STATE.read_text())
    before = BACKUP.read_bytes()
    after = FSTAB.read_bytes()
    if (record.get('build') != '26B131' or record.get('before') != digest(before)
            or record.get('after') != digest(after)):
        fail('fstab oder Original seit dem A/B verändert; keine blinde Rückstellung')
    atomic(FSTAB, before, record['mode'], record['uid'], record['gid'])
    if FSTAB.read_bytes() != before:
        fail('Rückstellung nicht verifiziert')
    STATE.unlink()
    BACKUP.unlink()
    print('Original-fstab bytegenau wiederhergestellt.')


if __name__ == '__main__':
    try:
        if sys.argv[1:] not in (['--inspect'], ['--deploy'], ['--restore']):
            fail('Verwendung: --inspect | --deploy | --restore')
        {'--inspect': inspect, '--deploy': deploy, '--restore': restore}[sys.argv[1]]()
    except Exception as error:
        print(f'ABBRUCH: {error}', file=sys.stderr)
        sys.exit(1)
