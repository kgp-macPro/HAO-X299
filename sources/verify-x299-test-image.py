"""Check the finished regular-file X299 image by attaching it read-only."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/intel-x299-image-result'
spec=importlib.util.spec_from_file_location('probe',ROOT/'sources/probe-image-layout.py')
probe=importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def mount(device, name, out):
    mp=out/name
    mp.mkdir(exist_ok=True)
    if probe.info(device).get('MountPoint'):
        raise RuntimeError(f'{device} unexpectedly mounted already')
    probe.command('diskutil','mount','readOnly','-mountOptions','nobrowse','-mountPoint',mp,device)
    state=probe.info(device)
    assert state['MountPoint']==str(mp) and not state['WritableVolume'],state
    return mp


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--avx2-candidate',action='store_true')
    modes.add_argument('--filevault-candidate',action='store_true')
    options=parser.parse_args()
    if os.geteuid()!=0:
        raise SystemExit('Use sudo on the Intel maintenance host for the read-only selected-snapshot mount')
    native_spec=importlib.util.spec_from_file_location('x299_snapshot_reader',ROOT/'tools/snapshots/snapshot.py')
    native=importlib.util.module_from_spec(native_spec)
    native_spec.loader.exec_module(native)
    candidate_mode=options.avx2_candidate or options.filevault_candidate
    if options.filevault_candidate:
        out=OUT/'boot-candidate-filevault'
        name='HAO-X299-26B131-FileVaultOff-test.img'
    elif options.avx2_candidate:
        out=OUT/'boot-candidate-avx2'
        name='HAO-X299-26B131-APFS-AVX2-test.img'
    else:
        out=OUT
        name='HAO-X299-26B131-test.img'
    record=json.loads((OUT/'result.json').read_text())
    build=json.loads((OUT/'assembly/work/build.json').read_text())
    kc=json.loads((OUT/'efi-and-kcs.json').read_text())
    assert record['exit']==0 and build['status']=='assembled'
    image=out/name
    assert image.is_file() and not image.is_symlink()
    if candidate_mode:
        candidate=json.loads((out/'candidate.json').read_text())
        assert candidate['original_image_sha256']==record['image_sha256']
        assert candidate['boot_kc_sha256']==kc['boot_kc_sha256']
        assert candidate['cryptexfixup_force_avx']
        manifest_path=out/'boot-efi/manifest.json'
    else:
        assert image.name==record['image']
        manifest_path=out/'work/boot-efi/manifest.json'
    assert image.stat().st_size==record['image_bytes']
    attached=probe.plist('hdiutil','attach','-readonly','-owners','off','-nobrowse','-nomount',
                         '-imagekey','diskimage-class=CRawDiskImage','-plist',image)
    dev,=[e['dev-entry'] for e in attached['system-entities'] if e.get('content-hint')=='GUID_partition_scheme'
          and re.fullmatch(r'/dev/disk\d+',e.get('dev-entry',''))]
    assert probe.info(dev)['VirtualOrPhysical']=='Virtual'
    try:
        node=dev.removeprefix('/dev/')
        apfs=probe.container(node+'s2')
        vols={role:v for v in apfs['Volumes'] for role in v.get('Roles',[])}
        assert {'System','Data','Preboot','Recovery'}<=vols.keys()
        sysdev=vols['System']['DeviceIdentifier']
        sys=probe.info(sysdev)
        data=probe.info(vols['Data']['DeviceIdentifier'])
        assert sys['APFSVolumeGroupID']==data['APFSVolumeGroupID']==build['group_uuid']
        if options.filevault_candidate:
            crypto={role:{key:vols[role][key] for key in ('FileVault','Encryption','CryptoMigrationOn')}
                    for role in ('System','Data')}
            assert all(value is False for row in crypto.values() for value in row.values()),crypto

        assert probe.info(dev+'s1')['ParentWholeDisk']==node
        esp=mount(dev+'s1','inspect-esp',out)
        manifest=json.loads(manifest_path.read_text())
        for fname, wanted in manifest['files'].items():
            path=esp/fname
            assert '..' not in Path(fname).parts and path.is_relative_to(esp) and path.is_file(),fname
            assert sha(path)==wanted,fname
        if candidate_mode:
            config=plistlib.loads((esp/'EFI/OC/config.plist').read_bytes())
            original=plistlib.loads((OUT/'work/boot-efi/payload/EFI/OC/config.plist').read_bytes())
            boot_args=config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['boot-args']
            assert boot_args.split().count('-crypt_force_avx')==1
            if options.filevault_candidate:
                metadata=candidate['filevault_guard']
                guard,=[p for p in config['Kernel']['Patch'] if p['Comment']==metadata['comment']]
                expected=dict(next(p for p in original['Kernel']['Patch'] if p['Base']==metadata['symbol']),
                              Comment=metadata['comment'],MinKernel=metadata['darwin'],MaxKernel=metadata['darwin'],
                              Find=bytes.fromhex(metadata['original']),Replace=bytes.fromhex(metadata['replacement']),
                              Count=1,Limit=6)
                assert guard==expected
                config['Kernel']['Patch'].remove(guard)
            assert config['Kernel']==original['Kernel']
            assert config['UEFI']['APFS']['GlobalConnect']
        probe.command('diskutil','unmount',dev+'s1')

        snapshots=probe.plist('diskutil','apfs','listSnapshots',sysdev,'-plist')
        selected_snapshot=native.selected(snapshots['Snapshots'])
        with native.mounted(sysdev,out/'inspect-selected-snapshot',snapshot=selected_snapshot) as system:
            ver=plistlib.loads((system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
            assert ver['ProductBuildVersion']=='26B131'
            for kind, label in (('Boot','boot_kc_sha256'),('System','system_kc_sha256')):
                path=system/f'System/Library/KernelCollections/{kind}KernelExtensions.kc'
                assert sha(path)==kc[label],label
            vega=json.loads((ROOT/'build/vega20-overlay-25G342/manifest.json').read_text())
            for rel, wanted in vega['sha256'].items():
                path=system/'System/Library/Extensions'/rel
                assert sha(path)==wanted,rel
            runtime=ROOT/'build/intel-runtime-full-x299/root'
            runtime_paths=('usr/libexec/hao','usr/lib/hao/libhao.dylib','usr/lib/hao/libhao_identity.dylib')
            for rel in runtime_paths:
                assert sha(system/rel)==sha(runtime/rel),rel
        layout=dict(scheme='GPT',os_build=ver['ProductBuildVersion'],group_uuid=sys['APFSVolumeGroupID'],
                    roles=sorted(vols),snapshots=snapshots['Snapshots'],esp_manifest_files=len(manifest['files']),
                    vega_userspace_files=len(vega['sha256']),runtime_binaries=list(runtime_paths),
                    boot_and_system_kcs_verified=True,verified_read_only=True,
                    selected_snapshot=selected_snapshot)
    finally:
        probe.command('hdiutil','detach',dev)
    if options.filevault_candidate:
        layout['apfs_crypto_state']=crypto
        layout['filevault_guard']=candidate['filevault_guard']
    layout['image_sha256']=sha(image)
    if not candidate_mode:
        assert layout['image_sha256']==record['image_sha256'],'base image hash differs'
    if candidate_mode:
        (out/'SHA256SUMS').write_text(f"{layout['image_sha256']}  {image.name}\n")
    (out/'image-layout.json').write_text(json.dumps(layout,indent=2,default=str)+'\n')
    print(json.dumps(layout,indent=2,default=str))


if __name__=='__main__':
    main()
