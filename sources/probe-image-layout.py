#!/usr/bin/env python3
"""Exercise GPT/APFS/ESP against a new regular file, with no physical-target support."""
from pathlib import Path
import hashlib
import json
import plistlib
import re
import runpy
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'build/layout-probe'
IMAGE = WORK / 'HAO-X299-layout-only.img'
DISK = '/usr/sbin/diskutil'
HDI = '/usr/bin/hdiutil'
EFI = ROOT / 'efi/test/EFI'
report = {'scope': 'layout-only image; collected BootKC, installed system and firmware boot are outside this probe', 'steps': []}


def command(*args, capture=False):
    mapped = {'diskutil': DISK, 'hdiutil': HDI}.get(str(args[0]), str(args[0]))
    cmd = [mapped, *map(str,args[1:])]
    return subprocess.check_output(cmd) if capture else subprocess.run(cmd,check=True)


def plist(*args):
    return plistlib.loads(command(*args,capture=True))


def info(device):
    return plist('diskutil','info','-plist',device)


def container(physical_store):
    rows=plist('diskutil','apfs','list','-plist')['Containers']
    return next(row for row in rows if any(s['DeviceIdentifier']==physical_store for s in row['PhysicalStores']))


def safe(target):
    disk=info(target.whole)
    assert disk['WholeDisk'] and disk['VirtualOrPhysical']=='Virtual'
    matches=[x for x in plist('hdiutil','info','-plist')['images'] if Path(x['image-path']).resolve()==IMAGE]
    assert len(matches)==1 and any(x.get('dev-entry')==target.whole for x in matches[0]['system-entities'])
    assert re.fullmatch(r'/dev/disk[0-9]+',target.whole)


def add(target,name,role,group=None):
    safe(target)
    row=container(target.store())
    before={v['DeviceIdentifier'] for v in row['Volumes']}
    args=['diskutil','apfs','addVolume',row['ContainerReference'],'APFS',name,'-role',role,'-nomount']
    if group: args+=['-groupWith',group]
    command(*args)
    after={v['DeviceIdentifier'] for v in container(target.store())['Volumes']}
    dev,=after-before
    return dev


def files(folder):
    return {p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob('*')) if p.is_file() and not p.name.startswith('._') and p.name != '.DS_Store'}


def main():
    WORK.mkdir(parents=True,exist_ok=True)
    upstream=ROOT/'upstream/hao-patcher/pipeline/stages/golden-image.py'
    target=runpy.run_path(str(upstream))['ImageTarget'](IMAGE,80 << 30,WORK/'mounts')
    try:
        target.prepare(command,plist)
        safe(target)
        target.partition(command,'HAO-X299-layout-probe')
        report['steps'].append('pinned ImageTarget created GPT, ESP and APFS')
        placeholder,=container(target.store())['Volumes']
        system=add(target,'HAO-X299-layout-System','S')
        safe(target)
        command('diskutil','apfs','deleteVolume',placeholder['DeviceIdentifier'])
        data=add(target,'HAO-X299-layout-Data','D',system)
        s,d=map(info,(system,data))
        assert s['APFSVolumeGroupID']==d['APFSVolumeGroupID']
        report['steps'].append('System/Data volume group created and verified')
        row=container(target.store())
        for r,name,role in (('Preboot','Preboot','B'),('Recovery','Recovery','R'),('VM','VM','V')):
            if not any(r in v['Roles'] for v in row['Volumes']):add(target,name,role)
        report['volumes']=container(target.store())['Volumes']
        point=WORK/'mounts/esp'
        point.mkdir(parents=True,exist_ok=True)
        safe(target)
        esp=target.esp_device()
        assert info(esp)['ParentWholeDisk']==target.whole.removeprefix('/dev/')
        command('diskutil','mount','-mountOptions','nobrowse','-mountPoint',point,esp)
        try:
            assert Path(info(esp)['MountPoint']).resolve()==point.resolve()
            command('/usr/bin/ditto','--norsrc','--noextattr','--noacl',EFI,point/'EFI')
            assert files(EFI)==files(point/'EFI')
            report['steps'].append('test EFI copied to virtual ESP and verified by SHA-256')
            report['esp_payload_files']=len(files(EFI))
        finally:
            command('diskutil','unmount',esp)
        report['status']='passed'
    except (AssertionError,subprocess.CalledProcessError,KeyError,StopIteration,ValueError) as exc:
        report['status']='blocked'
        report['error']=str(exc) or type(exc).__name__
        raise
    finally:
        try:
            if target.attached:
                safe(target)
                target.release(command)
        finally:
            (WORK/'result.json').write_text(json.dumps(report,indent=2,default=str)+'\n')


if __name__=='__main__':main()
