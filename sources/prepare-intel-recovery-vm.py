#!/usr/bin/env python3.14
"""Create the disposable 25G342 HAOBOOT Recovery input for the Intel VM."""
import argparse
import importlib.util
import json
from pathlib import Path
import plistlib
import runpy
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'vm/intel-maintenance'
IMAGE = WORK / 'Tahoe-25G342-Recovery-VM.img'
BASE_SHA256 = 'a50b68cc5e3880a598dccc0dec09d2adc9ba00e2934acff85d8d380faf1b035b'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base-dmg', required=True, type=Path,
                    help='Locally extracted x86_64 BaseSystem.dmg from Tahoe 25G342')
    ap.add_argument('--efi-tree', required=True, type=Path,
                    help='Private, validated EFI directory (contains BOOT and OC)')
    ap.add_argument('--ocvalidate', required=True, type=Path)
    args = ap.parse_args()
    source = args.efi_tree.resolve()
    base = args.base_dmg.resolve()
    upstream = ROOT / 'upstream/hao-patcher'
    assert base.is_file() and source.is_dir()
    assert (upstream / 'pipeline/unpack/qemu-reference.plist').is_file()
    assert args.ocvalidate.is_file()

    spec = importlib.util.spec_from_file_location('probe', ROOT / 'sources/probe-image-layout.py')
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    probe.IMAGE = IMAGE
    stick = runpy.run_path(str(upstream / 'tools/hao/src/stick.py'))
    if stick['sha256'](base) != BASE_SHA256:
        raise RuntimeError('BaseSystem-x86_64.dmg is not the tested 25G342 input')

    # Refuse to overwrite any existing VM image or build record.
    WORK.mkdir(parents=True, exist_ok=False)
    tree = WORK / 'template'
    for sub in ('BOOT', 'OC/Drivers', 'OC/Kexts'):
        (tree / 'EFI' / sub).mkdir(parents=True, exist_ok=True)
    for name in ('BOOT/BOOTx64.efi', 'OC/OpenCore.efi',
                 'OC/Drivers/OpenRuntime.efi', 'OC/Drivers/HfsPlus.efi'):
        shutil.copyfile(source / name, tree / 'EFI' / name)
    for name in ('Lilu.kext', 'VirtualSMC.kext'):
        shutil.copytree(source / 'OC/Kexts' / name, tree / 'EFI/OC/Kexts' / name)

    config = plistlib.loads((upstream / 'pipeline/unpack/qemu-reference.plist').read_bytes())
    config['Kernel']['Add'] = [row for row in config['Kernel']['Add']
                               if row['BundlePath'] in {'Lilu.kext', 'VirtualSMC.kext'}]
    config['Kernel']['Emulate']['DummyPowerManagement'] = True
    config['PlatformInfo']['Generic']['SystemProductName'] = 'iMac20,1'
    config['Misc']['Security']['SecureBootModel'] = 'Disabled'
    config['Misc']['Boot']['ShowPicker'] = False
    nv = config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']
    nv.update({'boot-args': '-v keepsyms=1 debug=0x100',
               'csr-active-config': bytes.fromhex('ef0f0000')})
    config['NVRAM']['WriteFlash'] = True  # VM-local OVMF variable file only.
    config['Misc']['Tools'] = []
    template = tree / 'EFI/OC/config.plist'
    template.write_bytes(plistlib.dumps(config))
    subprocess.run([args.ocvalidate, template], check=True)
    tar = stick['esp_tar_of'](tree, WORK / 'maintenance-efi-input.tar')

    api = runpy.run_path(str(upstream / 'pipeline/stages/golden-image.py'))
    target = api['ImageTarget'](IMAGE, 3 << 30, WORK)
    volumes = []
    try:
        target.prepare(probe.command, probe.plist)
        probe.safe(target)
        probe.command('diskutil', 'partitionDisk', target.whole, 'GPT', 'FAT32', 'HAOBOOT', '100%')
        for name, device in [('esp', target.esp_device()), ('recovery', target.whole + 's2')]:
            probe.safe(target)
            state = probe.info(device)
            assert state['ParentWholeDisk'] == target.whole.removeprefix('/dev/')
            if state.get('MountPoint'):
                probe.command('diskutil', 'unmount', device)
            point = target.mount_point(name)
            point.mkdir()
            probe.command('diskutil', 'mount', '-mountOptions', 'nobrowse',
                          '-mountPoint', point, device)
            assert probe.info(device)['MountPoint'] == str(point)
            volumes.append((device, point))
        record = stick['write_boot'](volumes[0][1], volumes[1][1], base, tar, log=True)
        final = volumes[0][1] / 'EFI/OC/config.plist'
        cfg = plistlib.loads(final.read_bytes())
        cfg['Misc']['Boot']['ShowPicker'] = False
        cfg['Misc']['Debug']['AppleDebug'] = True
        cfg['Misc']['Security']['ScanPolicy'] = 0  # Isolated VM image only.
        final.write_bytes(plistlib.dumps(cfg))
        subprocess.run([args.ocvalidate, final], check=True)
        record.update(scope='disposable VM image only; no physical disk',
                      config_sha256=stick['sha256'](final))
        (WORK / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    finally:
        for device, _ in reversed(volumes):
            subprocess.run(['/usr/sbin/diskutil', 'unmount', device], check=False)
        if target.attached:
            probe.safe(target)
            target.release(probe.command)
    print(IMAGE)


if __name__ == '__main__':
    main()
