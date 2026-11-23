"""Add the verified Tahoe APFS driver and HAO’s AVX2 setting to a new test image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import plistlib
import re
import runpy
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'build/intel-x299-image-result'
MASTER=PACKAGE/'HAO-X299-26B131-test.img'
spec=importlib.util.spec_from_file_location('image_probe',ROOT/'sources/probe-image-layout.py')
probe=importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
upstream=ROOT/'upstream/hao-patcher'
add_apfs=runpy.run_path(str(upstream/'tools/kernel-foundation/vm_esp.py'))['add_apfs_driver']
force_avx=runpy.run_path(str(upstream/'patches/opencore-generic/src/generic.py'))['force_avx']
add_filevault_guard=runpy.run_path(str(ROOT/'sources/filevault-guard.py'))['apply']


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--cryptex-avx2',action='store_true')
    modes.add_argument('--filevault-verified',action='store_true')
    options=parser.parse_args()
    use_avx2=options.cryptex_avx2 or options.filevault_verified
    if options.filevault_verified:
        need=json.loads((PACKAGE/'qemu-filevault-choice/filevault-choice.json').read_text())
        assert need['build']=='26B131' and need['requires_filevault_without_opt_out'] is True
        proof=PACKAGE/'qemu-desktop-filevault/guest-filevault-status.json'
        status=json.loads(proof.read_text())
        assert status['build']=='26B131' and status['fdesetup']=='FileVault is Off.'
        assert status['apfs_system_data_unencrypted'] and status['encryption_in_progress'] is False
        out=PACKAGE/'boot-candidate-filevault'
        image_name='HAO-X299-26B131-FileVaultOff-test.img'
    else:
        out=PACKAGE/('boot-candidate-avx2' if use_avx2 else 'boot-candidate')
        image_name='HAO-X299-26B131-APFS-AVX2-test.img' if use_avx2 else 'HAO-X299-26B131-APFS-test.img'
    layout=json.loads((PACKAGE/'image-layout.json').read_text())
    assert layout['verified_read_only'] and MASTER.is_file() and not MASTER.is_symlink()
    native=ROOT/'build/intel-x299-donor-roles/native'
    rel='usr/standalone/i386/apfs_aligned.efi'
    source=native/'payload/system'/rel
    manifest=json.loads((native/'manifest.json').read_text())
    want,=[r['sha256'] for r in manifest['entries'] if r['path']==rel and r['role']=='system']
    assert sha(source)==want=='b671a487460b26bc5db0f7f3e7149d40f0c0c53a9e42930ba9081286d178162d'
    out.mkdir(mode=0o700)
    candidate=out/image_name
    subprocess.run(['/bin/cp','-c',MASTER,candidate],check=True)
    original=PACKAGE/'work/boot-efi'
    shutil.copytree(original,out/'boot-efi')
    detach=probe.plist('hdiutil','attach','-nobrowse','-nomount','-imagekey',
                       'diskimage-class=CRawDiskImage','-plist',candidate)
    dev,=[r['dev-entry'] for r in detach['system-entities'] if r.get('content-hint')=='GUID_partition_scheme'
          and re.fullmatch(r'/dev/disk\d+',r.get('dev-entry',''))]
    assert probe.info(dev)['VirtualOrPhysical']=='Virtual'
    mount=out/'esp-mount'
    mount.mkdir()
    try:
        assert probe.info(dev+'s1')['ParentWholeDisk']==dev.removeprefix('/dev/')
        probe.command('diskutil','mount','-mountOptions','nobrowse','-mountPoint',mount,dev+'s1')
        assert probe.info(dev+'s1')['MountPoint']==str(mount)
        base=out/'boot-efi/payload'
        config=base/'EFI/OC/config.plist'
        val=plistlib.loads(config.read_bytes())
        add_apfs(val,base,source)
        if use_avx2:
            records=val['Kernel']['Add']
            lilu,=[i for i,r in enumerate(records) if r['BundlePath']=='Lilu.kext' and r['Enabled']]
            cryptex,=[i for i,r in enumerate(records) if r['BundlePath']=='CryptexFixup.kext' and r['Enabled']]
            assert lilu<cryptex
            pin=json.loads((upstream/'patches/hao-opencore/src/kext-provenance.json').read_text())
            for name in ('Lilu.kext','CryptexFixup.kext'):
                assert all(sha(base/'EFI/OC/Kexts'/name/file)==digest
                           for file,digest in pin[name]['files'].items())
            force_avx(val)
        if options.filevault_verified:
            guard=add_filevault_guard(val,out/'apfs-filevault-patch.json')
        config.write_bytes(plistlib.dumps(val))
        (base/'EFI/BOOT/.contentVisibility').write_text('Disabled')
        changed=('EFI/OC/config.plist','EFI/OC/Drivers/apfs_aligned.efi','EFI/BOOT/.contentVisibility')
        for dest in changed:
            shutil.copyfile(base/dest,mount/dest)
        subprocess.run([ROOT/'cache/OpenCore-1.0.5/ocvalidate',config],check=True)
        record=json.loads((original/'manifest.json').read_text())
        for dest in changed:
            record['files'][dest]=sha(base/dest)
        assert all(sha(mount/name)==digest for name,digest in record['files'].items())
        record['apfs_boot_driver']=dict(build='25G342',source=rel,sha256=want,global_connect=True)
        (out/'boot-efi/manifest.json').write_text(json.dumps(record,indent=2)+'\n')
        probe.command('diskutil','unmount',dev+'s1')
    finally:
        probe.command('hdiutil','detach',dev)
    decision=dict(original_image_sha256=layout['image_sha256'], boot_kc_sha256=record['kernel_collection_sha256'],
                  derivative=candidate.name, changed_esp_files=list(changed), driver_sha256=want,
                  source_tahoe_installer_sha256=manifest['origin']['installer_sha256'],
                  cryptexfixup_force_avx=use_avx2,validated_esp_files=len(record['files']))
    if options.filevault_verified:
        decision['filevault_guard']=guard
        decision['guest_filevault_status_sha256']=sha(proof)
    (out/'candidate.json').write_text(json.dumps(decision,indent=2)+'\n')


if __name__=='__main__':
    main()
