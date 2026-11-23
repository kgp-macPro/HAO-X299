"""Collect FileVault evidence by reading the completed VM's virtual disk."""
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'build/intel-x299-image-result'
WORK = PACKAGE / 'qemu-filevault-choice'
REPORT = WORK / 'filevault-choice.json'


def main():
    if (ROOT / 'vm/filevault-choice.qmp').exists():
        raise RuntimeError('Shut down the choice VM before mounting its disk')
    image = WORK / 'guest.img'
    assert image.is_file() and not image.is_symlink()
    spec = importlib.util.spec_from_file_location('image_probe', ROOT / 'sources/probe-image-layout.py')
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    attach = probe.plist('hdiutil', 'attach', '-readonly', '-owners', 'off', '-nobrowse', '-nomount',
                         '-imagekey', 'diskimage-class=CRawDiskImage', '-plist', image)
    (dev,) = [e['dev-entry'] for e in attach['system-entities']
              if e.get('content-hint') == 'GUID_partition_scheme'
              and re.fullmatch(r'/dev/disk\d+', e.get('dev-entry', ''))]
    mount = WORK / 'inspect-data'
    mount.mkdir(exist_ok=True)
    keys = ('FileVault', 'Encryption', 'CryptoMigrationOn')
    try:
        assert probe.info(dev)['VirtualOrPhysical'] == 'Virtual'
        container = probe.container(dev.removeprefix('/dev/') + 's2')
        volumes = {role: v for v in container['Volumes'] for role in v['Roles'] if role in ('System', 'Data')}
        assert set(volumes) == {'System', 'Data'}
        rows = {role: {key: volume[key] for key in keys} for role, volume in volumes.items()}
        info = [probe.info(volumes[role]['DeviceIdentifier']) for role in ('System', 'Data')]
        expected = json.loads((PACKAGE / 'boot-candidate-avx2/image-layout.json').read_text())['group_uuid']
        assert all(row['APFSVolumeGroupID'] == expected and row['Encryption'] is False for row in info)
        system_data_unencrypted = all(value is False for fields in rows.values() for value in fields.values())
        data = volumes['Data']['DeviceIdentifier']
        probe.command('diskutil', 'mount', 'readOnly', '-mountOptions', 'nobrowse', '-mountPoint', mount, data)
        try:
            assert probe.info(data)['MountPoint'] == str(mount) and not probe.info(data)['WritableVolume']
            finished = (mount / 'private/var/db/.AppleSetupDone').is_file()
            transcript = mount / 'Users/haotest/filevault.txt'
            message = ''
            if transcript.is_file():
                assert not transcript.is_symlink() and transcript.stat().st_size < 128 * 1024
                text = transcript.read_text(errors='replace')
                (WORK / 'guest-terminal-filevault.txt').write_text(text)
                matches = [line for line in text.splitlines() if line in ('FileVault is Off.', 'FileVault is On.')]
                if len(matches) == 1 and 'fdesetup status' in text and 'diskutil apfs list' in text:
                    message = matches[0]
        finally:
            probe.command('diskutil', 'unmount', data)
    finally:
        probe.command('hdiutil', 'detach', dev)
    record = dict(build='26B131', apfs_volume_group=expected, apple_setup_done=finished,
                  fdesetup=message or None, apfs_system_data_unencrypted=system_data_unencrypted,
                  encryption_in_progress=any(fields['CryptoMigrationOn'] for fields in rows.values()),
                  apfs=rows, vm_mode='offline local account, no Darwin 27 FileVault kernel patch')
    if finished and message == 'FileVault is Off.' and system_data_unencrypted:
        record['requires_filevault_without_opt_out'] = False
    REPORT.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
