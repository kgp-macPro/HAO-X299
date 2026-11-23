#!/usr/bin/env python3
"""Exercise a HAO patch receipt, rollback and revert with real APFS peers."""
import hashlib
import json
from pathlib import Path
import plistlib
import stat
import os
import subprocess
import sys

source, mount = map(Path, sys.argv[1:])
images = plistlib.loads(subprocess.check_output(['/usr/bin/hdiutil','info','-plist']))['images']
assert any(Path(i['image-path']).resolve()==mount.parent/'scratch.dmg'
           and any(e.get('mount-point')==str(mount) for e in i['system-entities']) for i in images)
volume=plistlib.loads(subprocess.check_output(['/usr/sbin/diskutil','info','-plist',mount]))
assert volume['FilesystemType']=='apfs' and volume['MountPoint']==str(mount)
assert os.geteuid()!=0
sys.path.insert(0,str(source))
import livepatch as lp

content=b'livepatch transaction and APFS peer content\n' * 150_000
new=b'new plain-byte target'
rel='usr/lib/test-link'

def verify(target, peer, original_inode, expected, links):
    assert peer.read_bytes()==content
    st=peer.stat()
    assert st.st_ino==original_inode and st.st_flags==0x8020 and st.st_nlink==links
    assert target.read_bytes()==expected


class AbortedSnapshot(lp.DirectoryBackend):
    def snapshot(self, *args):
        raise OSError('intentional snapshot failure on disposable fixture')


for case in ('revert','aborted-snapshot'):
    tmp=mount/'transactions'/case
    root=tmp/'root'
    state=tmp/'state'
    pack=tmp/'pack'
    target=root/rel
    target.parent.mkdir(parents=True)
    original=tmp/'original'
    original.write_bytes(content)
    subprocess.run(['/usr/bin/ditto','--hfsCompression',original,target],check=True)
    os.chflags(target,target.stat().st_flags|stat.UF_HIDDEN,follow_symlinks=False)
    peer=target.with_name('peer')
    os.link(target,peer)
    inode=peer.stat().st_ino
    verify(target,peer,inode,content,2)
    donor=pack/'files'/rel
    donor.parent.mkdir(parents=True)
    donor.write_bytes(new)
    (pack/'manifest.json').write_text(json.dumps(dict(format=1,pack=case,phase='live-capable',files={
       rel:dict(sha256=hashlib.sha256(new).hexdigest(),mode='0644',owner='root:wheel',flags=['hidden'])})))
    overlay = lp.load_overlay(pack)
    try:
        record = lp.apply([overlay],root,state,mode='installer',
                     backend=AbortedSnapshot() if case=='aborted-snapshot' else lp.DirectoryBackend())
    except OSError as exc:
        assert case=='aborted-snapshot' and str(exc)=='intentional snapshot failure on disposable fixture'
        assert lp.records(state)[0]['state']=='rolled-back'
        verify(target,peer,inode,content,1)
        assert target.stat().st_ino!=inode and not target.stat().st_flags&0x20
        print('aborted snapshot: PASS, transaction rolled back and peer inode preserved')
    else:
        assert case=='revert' and record['state']=='applied'
        verify(target,peer,inode,new,1)
        assert not target.stat().st_flags&0x20
        lp.revert(root,state,patch_id=record['id'])
        verify(target,peer,inode,content,1)
        assert target.stat().st_ino!=inode and not target.stat().st_flags&0x20
        print('apply and revert: PASS, receipt, replacement and original peer verified')
