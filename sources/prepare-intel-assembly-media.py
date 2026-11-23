"""Prepare only regular-file APFS media for the Intel Recovery assembly."""
from pathlib import Path
import importlib.util
import json
import re

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'vm/intel-assembly-media'
spec = importlib.util.spec_from_file_location('probe', ROOT/'sources/probe-image-layout.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
WORK.mkdir()
result = {}
for key, name, size in (('kit','HAOX299KIT',160), ('work','HAOX299WORK',210)):
    path = WORK/(key+'.img')
    with path.open('xb') as stream:
        stream.truncate(size<<30)
    attached = probe.plist('hdiutil','attach','-nomount','-imagekey',
                           'diskimage-class=CRawDiskImage','-plist',path)
    device, = [item['dev-entry'] for item in attached['system-entities']
               if re.fullmatch(r'/dev/disk\d+',item.get('dev-entry',''))]
    current = probe.info(device)
    attached_images = probe.plist('hdiutil','info','-plist')['images']
    assert current['VirtualOrPhysical']=='Virtual' and current['WholeDisk']
    assert sum(Path(i['image-path']).resolve()==path and
               any(e.get('dev-entry')==device for e in i['system-entities'])
               for i in attached_images)==1
    probe.command('diskutil','partitionDisk',device,'GPT','APFS',name,'100%')
    mount = Path('/Volumes')/name
    volume = probe.info(mount)
    assert volume['VolumeName']==name and volume['MountPoint']==str(mount)
    store = probe.info(device+'s2')
    assert volume['APFSContainerReference']==store['APFSContainerReference']
    result[key] = dict(path=str(path), mount=str(mount), uuid=volume['VolumeUUID'], allocated_gib=size)
    if key=='work':
        probe.command('hdiutil','detach',device)
    else:
        result[key]['device']=device
(WORK/'media.json').write_text(json.dumps(result,indent=2)+'\n')
print(WORK/'media.json')
