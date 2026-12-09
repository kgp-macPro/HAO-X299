"""Return to the preserved shaderless snapshot after a RenderBox A/B.

Standalone Python 3.9-compatible recovery path for Tahoe or Golden Gate.
It changes only the APFS boot selection on the bound physical 970 PRO.
"""

import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RECEIPT = HERE / 'verified-renderbox-mount-ab-970.json'
SYSTEM_UUID = '1BBDEAD5-0A23-450F-A2EF-125892F2BF40'
CONTAINER_UUID = '82004A61-C513-428A-89E9-D9F5DFF9328A'
STORE_UUID = '164CF76E-5A6E-4285-9422-2D7EE1F55241'
GROUP_UUID = 'F5AB4621-87DB-4FB5-AF3C-8C4BF0F65964'
FALLBACK_XID = 507545
FALLBACK_UUID = '60DF88BB-0020-4AC8-AD79-EB5E3078077E'
OLDER_UUID = 'C34A75C7-2865-4EFF-8844-D55ACB3E708E'
CANDIDATE_SHA = 'c7584fa0622bf8a0b2582580d05dd2fdd650cff55d7bad76b647b0fe6a66848a'
MAPS_HELPER_SHA = '6c3278682b8430b51b3feaa35474c77c4a19c1209ec3d33b2975c464d00591cb'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def command(*args):
    return subprocess.check_output([str(arg) for arg in args], stderr=subprocess.STDOUT)


def plist(*args):
    raw = command('/usr/sbin/diskutil', *args)
    offsets = [raw.find(marker) for marker in (b'<?xml', b'bplist00')]
    starts = [offset for offset in offsets if offset >= 0]
    require(starts, 'diskutil hat keine plist-Ausgabe geliefert')
    return plistlib.loads(raw[min(starts):])


def bound_system():
    containers = plist('apfs', 'list', '-plist')['Containers']
    found = []
    for container in containers:
        volumes = [volume for volume in container.get('Volumes', [])
                   if volume.get('APFSVolumeUUID') == SYSTEM_UUID]
        if volumes:
            found.append((container, volumes))
    require(len(found) == 1 and len(found[0][1]) == 1,
            'Gebundenes Golden-Gate-Systemvolume nicht eindeutig gefunden')
    container, volumes = found[0]
    stores = container['PhysicalStores']
    require(container['APFSContainerUUID'] == CONTAINER_UUID
            and len(stores) == 1 and stores[0]['DiskUUID'] == STORE_UUID,
            'Physische 970-PRO-Identität stimmt nicht')
    device = volumes[0]['DeviceIdentifier']
    info = plist('info', '-plist', device)
    require(info['APFSVolumeGroupID'] == GROUP_UUID
            and info['APFSContainerReference'] == container['ContainerReference']
            and not info.get('MountPoint'),
            'System-Volume-Gruppe falsch oder Hintergrundvolume schon eingehängt')
    return device


def row(rows, xid, uuid):
    matches = [item for item in rows
               if item.get('SnapshotXID') == xid and item.get('SnapshotUUID') == uuid]
    require(len(matches) == 1, f'Snapshot XID {xid} / {uuid} fehlt')
    return matches[0]


def main():
    require(sys.argv[1:] == ['--restore'], 'Verwendung: --restore')
    require(os.geteuid() == 0, 'Snapshot-Auswahl benötigt sudo')
    receipt = json.loads(RECEIPT.read_text())
    require(receipt['active'] == FALLBACK_UUID
            and receipt['fallback'] == FALLBACK_UUID
            and receipt['older_fallback'] == OLDER_UUID
            and receipt['candidate_sha256'] == CANDIDATE_SHA
            and receipt['maps_helper_sha256'] == MAPS_HELPER_SHA,
            'Rückfallquittung gehört nicht zu diesem RenderBox-Vergleich')
    candidate = receipt['candidate']
    require(candidate['SnapshotXID'] > FALLBACK_XID
            and candidate['SnapshotUUID'] != FALLBACK_UUID,
            'Kandidaten-Snapshot ungültig')
    target_uuid = FALLBACK_UUID
    target_xid = FALLBACK_XID
    device = bound_system()
    with tempfile.TemporaryDirectory(prefix='hao-renderbox-fallback.', dir='/private/tmp') as temp:
        root = Path(temp) / 'system'
        root.mkdir(mode=0o700)
        command('/sbin/mount_apfs', '-o', 'rw,nobrowse', '/dev/' + device, root)
        try:
            info = plist('info', '-plist', root)
            require(info['DeviceIdentifier'] == device and info['WritableVolume'],
                    'Falsches Volume eingehängt')
            rows = plist('apfs', 'listSnapshots', root, '-plist')['Snapshots']
            row(rows, FALLBACK_XID, FALLBACK_UUID)
            row(rows, candidate['SnapshotXID'], candidate['SnapshotUUID'])
            selected = [item for item in rows if item.get('RootTo') is True]
            require(len(selected) == 1 and selected[0]['SnapshotUUID'] in
                    (candidate['SnapshotUUID'], FALLBACK_UUID),
                    'Unbekannte Bootauswahl; keine Änderung')
            if selected[0]['SnapshotUUID'] == target_uuid:
                print(f'XID {target_xid} ist bereits für den nächsten Start ausgewählt.')
                return
            folder = root / 'System/Library/CoreServices'
            require(folder.is_dir() and not folder.is_symlink(),
                    'Systemordner des gebundenen Volumes fehlt')
            command('/usr/sbin/bless', '--folder', folder, '--bootefi',
                    '--snapshot', target_uuid)
            rows = plist('apfs', 'listSnapshots', root, '-plist')['Snapshots']
            selected = [item for item in rows if item.get('RootTo') is True]
            require(len(selected) == 1 and selected[0]['SnapshotUUID'] == target_uuid,
                    'Snapshot-Auswahl nicht bestätigt')
        finally:
            command('/sbin/umount', root)
    print(f'XID {target_xid} ist für den nächsten Start ausgewählt.')
    print('EFI, Snapshot-Inhalte und Benutzerdaten wurden nicht verändert.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Rückfall abgebrochen: {exc}', file=sys.stderr)
        sys.exit(1)
