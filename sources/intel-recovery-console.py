#!/usr/bin/env python3.14
"""Boot a disposable HAOBOOT clone under Intel HVF. Storage is entirely file-backed."""
import argparse
import importlib.util
import json
import plistlib
from pathlib import Path
import re
import shutil
import subprocess
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
QEMU = ROOT/'vm/qemu-intel-11.1.3'
SOURCES = ROOT/'vm/intel-recovery-shell'
PROBES = ROOT/'tools/intel-recovery'
ORIGINAL = ROOT/'vm/intel-maintenance/Tahoe-25G342-Recovery-VM.img'
FIRMWARE = QEMU/'firmware'
spec = importlib.util.spec_from_file_location('probe', ROOT/'sources/probe-image-layout.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def partitions(image, work, *, collect=False, security_control=False):
    flags = ['-readonly'] if collect else []
    attached = probe.plist('hdiutil', 'attach', *flags, '-nomount', '-imagekey',
                           'diskimage-class=CRawDiskImage', '-plist', image)
    device, = [item['dev-entry'] for item in attached['system-entities']
               if re.fullmatch(r'/dev/disk\d+', item.get('dev-entry', ''))]
    assert probe.info(device)['VirtualOrPhysical'] == 'Virtual', device
    try:
        for part, point in [('s1', work/'esp'), ('s2', work/'haoboot')]:
            volume = device+part
            assert probe.info(volume)['ParentWholeDisk'] == device.removeprefix('/dev/')
            point.mkdir(exist_ok=True)
            mount_flags = ['readOnly'] if collect else []
            probe.command('diskutil', 'mount', *mount_flags, '-mountOptions', 'nobrowse',
                          '-mountPoint', point, volume)
            assert probe.info(volume)['MountPoint'] == str(point)
            try:
                if part == 's1':
                    if collect:
                        for logfile in point.glob('opencore-*.txt'):
                            (work/'opencore.txt').write_bytes(logfile.read_bytes().split(b'\0', 1)[0])
                        continue
                    with zipfile.ZipFile(ROOT/'downloads/OpenCore-1.0.5-DEBUG.zip') as archive:
                        for path in ('BOOT/BOOTx64.efi', 'OC/OpenCore.efi', 'OC/Drivers/OpenRuntime.efi'):
                            (point/'EFI'/path).write_bytes(archive.read('X64/EFI/'+path))
                    config = point/'EFI/OC/config.plist'
                    pl = plistlib.loads(config.read_bytes())
                    pl['Misc']['Debug'].update(Target=67, DisplayLevel=2147483650)
                    pl['Misc']['Boot'].update(ShowPicker=True, Timeout=5, HideAuxiliary=False, PickerMode='Builtin')
                    pl['Misc']['BlessOverride'] = [chr(92) + 'com.apple.recovery.boot' + chr(92)]
                    (point/'EFI/BOOT/.contentVisibility').write_text('Disabled')
                    (point/'EFI/OC/.contentVisibility').write_text('Disabled')
                    boot = pl['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']
                    boot['boot-args'] += ' serial=3'
                    if security_control:
                        boot['boot-args'] = boot['boot-args'].replace(' amfi=0x80', '')
                    config.write_bytes(plistlib.dumps(pl))
                    subprocess.run([ROOT/'cache/OpenCore-1.0.5/ocvalidate', config], check=True)
                elif collect:
                    evidence = point/'recovery-proof.txt'
                    if evidence.is_file():
                        shutil.copy2(evidence, work/evidence.name)
                else:
                    for name in ('probe-recovery.sh', 'amfi-valid', 'amfi-tampered'):
                        shutil.copyfile(PROBES/name, point/name)
            finally:
                probe.command('diskutil', 'unmount', volume)
    finally:
        probe.command('hdiutil', 'detach', device)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('normal', 'amfi-control', 'build'))
    parser.add_argument('--collect', action='store_true')
    parser.add_argument('--cpu-model', choices=('host', 'Skylake-Client'), default='host',
                        help='QEMU/HVF guest CPU model; host is the tested X299 default')
    args = parser.parse_args()
    work = SOURCES/args.case
    image = work/'recovery.img'
    socket = ROOT/'vm'/dict(normal='rec.qmp', **{'amfi-control':'rec-control.qmp'}, build='rec-build.qmp')[args.case]
    if args.collect:
        if socket.exists():
            raise RuntimeError('Power off QEMU before opening the image')
        partitions(image, work, collect=True)
        return
    work.mkdir()
    subprocess.run(['/bin/cp', '-c', ORIGINAL, image], check=True)
    partitions(image, work, security_control=args.case=='amfi-control')
    vars_image = work/'vars.fd'
    shutil.copyfile(FIRMWARE/'edk2-i386-vars.fd', vars_image)
    command = [
        QEMU/'bin/qemu-system-x86_64-display', '-L', QEMU/'qemu-11.1.3/pc-bios',
        '-machine', 'q35,accel=hvf', '-cpu', args.cpu_model, '-smp', '4,sockets=1,cores=2,threads=2',
        '-m', '16G', '-vga', 'std', '-display', 'none', '-nic', 'none', '-monitor', 'none',
        '-serial', f'file:{work/"guest-serial.log"}', '-qmp', f'unix:{socket},server=on,wait=off',
        '-no-reboot', '-no-shutdown', '-drive',
        f'if=pflash,unit=0,format=raw,readonly=on,file={FIRMWARE/"edk2-x86_64-code.fd"}',
        '-drive', f'if=pflash,unit=1,format=raw,file={vars_image}', '-device', 'qemu-xhci,id=xhci',
        '-device', 'usb-kbd,bus=xhci.0', '-device', 'usb-tablet,bus=xhci.0',
        '-drive', f'id=boot,if=none,format=raw,file={image}',
        '-device', 'usb-storage,bus=xhci.0,drive=boot,removable=on,bootindex=0',
    ]
    if args.case=='build':
        media_dir = ROOT/'vm/intel-assembly-media'
        media = json.loads((media_dir/'media.json').read_text())
        attached = {Path(item['image-path']).resolve() for item in
                    probe.plist('hdiutil','info','-plist')['images'] if item.get('image-path')}
        disks = [('kit', 'snapshot=on', 'ide-hd,bus=ide.0,drive=kit'),
                 ('work', 'snapshot=off', 'ide-hd,bus=ide.1,drive=work')]
        for key, ro, device in disks:
            path = Path(media[key].get('vm_path', media[key]['path']))
            allowed = {media_dir/(key+'.img')}
            if key == 'kit':
                allowed.add(media_dir/'kit-qemu.img')
            assert path in allowed and path.is_file() and not path.is_symlink()
            assert path not in attached, f'{path} is still mounted on the host'
            command.extend(['-drive', f'id={key},if=none,format=raw,{ro},file={path}',
                            '-device', device])
    (work/'qemu-launch.json').write_text(json.dumps(list(map(str, command)), indent=2)+'\n')
    with (work/'qemu.log').open('wb') as log:
        vm = subprocess.Popen(command, stdout=log, stderr=log)
        print(f'QEMU PID {vm.pid}', flush=True)
        try:
            result = vm.wait()
            (work/'qemu-exit.txt').write_text(f'{result}\n')
            if result:
                raise SystemExit(result)
        finally:
            if vm.poll() is None:
                vm.terminate()
                vm.wait(timeout=20)
            socket.unlink(missing_ok=True)
    partitions(image, work, collect=True)


if __name__ == '__main__':
    main()
