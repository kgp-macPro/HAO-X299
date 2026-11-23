#!/usr/bin/env python3
"""Compare HAO livepatch operations on compressed hardlinks on a disposable APFS mount."""
import hashlib
import importlib.util
import os
from pathlib import Path
import plistlib
import stat
import subprocess
import sys

src, mount, mode = map(Path,sys.argv[1:])
mode = mode.name
info = plistlib.loads(subprocess.check_output(['/usr/sbin/diskutil','info','-plist',mount]))
assert info['MountPoint']==str(mount) and info['FilesystemType']=='apfs'
devices = plistlib.loads(subprocess.check_output(['/usr/bin/hdiutil','info','-plist']))
allowed = [v for v in devices['images'] if Path(v['image-path']).resolve()==mount.parent/'scratch.dmg']
assert len(allowed)==1 and any(e.get('mount-point')==str(mount) for e in allowed[0]['system-entities'])
assert os.geteuid() != 0
spec=importlib.util.spec_from_file_location('livepatch',src)
lp=importlib.util.module_from_spec(spec)
sys.path.insert(0,str(src.parent))
spec.loader.exec_module(lp)
root=mount/mode
root.mkdir()
contents=(b'X299 APFS compressed hardlinks test\n' * 150_000)
digest=hashlib.sha256(contents).hexdigest()
expected = {'mode':0o644,'uid':'root','gid':'wheel','flags':0}
attributes = lp.Attributes(root, privileged=False)
ops=('replace','unlink','flags','rollback')
results=[]

def examine(path):
    obs=path.stat()
    return {'sha':hashlib.sha256(path.read_bytes()).hexdigest(),
            'size':obs.st_size, 'flags':obs.st_flags, 'links':obs.st_nlink,'inode':obs.st_ino}

for operation in ops:
    case=root/operation
    case.mkdir()
    plain=case/'source'
    plain.write_bytes(contents)
    target=case/'target'
    peer=case/'peer'
    spare=case/'spare'
    subprocess.run(['/usr/bin/ditto','--hfsCompression',plain,target],check=True)
    os.chflags(target,target.stat().st_flags | stat.UF_HIDDEN,follow_symlinks=False)
    target.chmod(0o644)
    os.link(target,peer)
    os.link(target,spare)
    before=examine(peer)
    assert before['sha']==digest and before['flags'] & 0x20 and before['flags'] & stat.UF_HIDDEN and before['links']==3
    donor=case/'new'
    donor.write_bytes(b'plain replacement\n')
    if operation in ('replace','rollback'):
        if mode=='fixed':
            lp._replace_preserving_peers(donor,target,attributes)
        else:
            attributes.clear_flags(target)
            os.replace(donor,target)
        assert target.read_bytes()==b'plain replacement\n' and not target.stat().st_flags & 0x20
        if operation=='rollback':
            # Preserved peers keep the original inode. HAO's byte backup restores one path separately.
            if mode=='fixed':
                lp._replace_preserving_peers(plain,target,attributes)
            else:
                attributes.clear_flags(target)
                os.replace(plain,target)
            assert target.read_bytes()==contents and not target.stat().st_flags & 0x20
    elif operation=='unlink':
        if mode=='fixed':
            lp._unlink_preserving_peers(target,attributes)
        else:
            attributes.clear_flags(target)
            target.unlink()
        assert not target.exists()
    else:
        attributes.clear_flags(target)
        assert not target.stat().st_flags & stat.UF_HIDDEN
    after=examine(peer)
    second=examine(spare)
    assert after==second and before['inode']==after['inode']
    preserved=(after['sha']==digest and after['size']==len(contents)
               and bool(after['flags'] & 0x20)
               and after['links']==(3 if operation=='flags' else 2)
               and bool(after['flags'] & stat.UF_HIDDEN)==(operation!='flags'))
    results.append(preserved)
    print(f'{mode} {operation}: {"PASS" if preserved else "FAIL"} '
          f'bytes={before["size"]}->{after["size"]} flags={before["flags"]:#x}->{after["flags"]:#x} '
          f'links={before["links"]}->{after["links"]}')
assert all(results) if mode=='fixed' else not all(results)
