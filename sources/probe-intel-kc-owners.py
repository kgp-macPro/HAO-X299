#!/usr/bin/env python3.14
"""Compare kmutil discovery on one protected, regular-file-backed APFS test volume."""
from collections import Counter
from hashlib import file_digest
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import runpy
import shutil
import stat
import subprocess
import sys
import time

PROJECT = Path(__file__).resolve().parents[1]
WORK = PROJECT/'build/intel-kc-ownership'
IMAGE = WORK/'X299-kc-ownership.img'
ROOT = WORK/'mounts/system'
PATCHER = PROJECT/'upstream/hao-patcher'
MEMBERS = PATCHER/'patches/darwin27-kernel/src/members.py'
REPOS = ['System/Library/Extensions', 'System/Library/DriverExtensions', 'Library/Extensions',
         'Library/Apple/System/Library/Extensions']
EXCLUDE = Path(REPOS[-1])/'AppleKextExcludeList.kext'
EXCLUDE_ID = 'com.apple.driver.KextExcludeList'
KERNEL = Path('System/Library/Kernels/kernel')
KC_DIR = '.darwin27-kc-build'
BASE = PROJECT/'build/kc-byte-probe/root'
STOCK = Path('/usr/bin/kmutil')
BOUND = PROJECT/'build/kcbuilder-25G342-local/kmutil'
PROBE_SPEC = importlib.util.spec_from_file_location('probe', PROJECT/'sources/probe-image-layout.py')
probe = importlib.util.module_from_spec(PROBE_SPEC)
PROBE_SPEC.loader.exec_module(probe)
probe.IMAGE = IMAGE


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def save(name, result):
    (WORK/(name+'.json')).write_text(json.dumps(result, indent=2)+'\n')


def load(name):
    return json.loads((WORK/(name+'.json')).read_text())


def guard():
    if ROOT.resolve() != ROOT or not ROOT.is_mount() or not IMAGE.is_file() or IMAGE.is_symlink():
        raise RuntimeError('exact project image and mounted test root required')
    recorded = load('binding')
    own = probe.info(ROOT)
    whole = probe.info(recorded['whole'])
    images = probe.plist('hdiutil','info','-plist')['images']
    attached = [item for item in images if Path(item['image-path']).resolve() == IMAGE
                and item.get('writeable')
                and any(entity.get('dev-entry') == recorded['whole'] for entity in item['system-entities'])]
    stores = probe.container(recorded['store'])['PhysicalStores']
    if (len(attached) != 1 or own.get('VolumeUUID') != recorded['uuid'] or own.get('MountPoint') != str(ROOT)
            or own.get('DeviceIdentifier') != recorded['system'] or own.get('APFSSnapshot')
            or whole.get('VirtualOrPhysical') != 'Virtual' or not whole.get('WholeDisk')
            or stores[0]['DeviceIdentifier'] != recorded['store'] or len(stores) != 1
            or own.get('APFSContainerReference') != recorded['container']):
        raise RuntimeError('mounted target does not bind to the same virtual image, container and system UUID')
    return own


def copy_bytes(src, dst):
    shutil.copyfile(src, dst)
    os.chmod(dst, stat.S_IMODE(src.stat().st_mode) & 0o777)
    return dst


def copy_repo(src, dst):
    if src.is_dir():
        dst.parent.mkdir(parents=True, exist_ok=True)
        # Preserve bundle data, symlinks, mode and resource xattrs. Protected flags
        # are outside this ownership experiment.
        proc = subprocess.Popen(['/usr/bin/tar','-C',str(src.parent),'-cf','-','--no-fflags',src.name],
                                stdout=subprocess.PIPE)
        try:
            subprocess.run(['/usr/bin/tar','-C',str(dst.parent),'-xpf','-','--no-same-owner','--no-fflags','-'],
                           stdin=proc.stdout, check=True)
        finally:
            proc.stdout.close()
            code = proc.wait()
        if code:
            raise RuntimeError(f'tar source returned {code}: {src}')


def inventory(label):
    own = guard()
    mount = subprocess.check_output(['/sbin/mount'], text=True)
    facts = dict(euid=os.geteuid(),egid=os.getegid(), info={key:own.get(key) for key in
                 ('VolumeUUID','DeviceIdentifier','GlobalPermissionsEnabled','WritableVolume','APFSContainerReference')},
                 mount=next((line for line in mount.splitlines() if f' on {ROOT} (' in line),None), repositories={})
    for repo in REPOS:
        base = ROOT/repo
        entries, bad_mask, bundles = Counter(), [], []
        for folder, dirs, names in os.walk(base, followlinks=False):
            for path in [Path(folder), *(Path(folder)/n for n in names)]:
                info=path.lstat()
                entries[f'{info.st_uid}:{info.st_gid}'] += 1
                mode=stat.S_IMODE(info.st_mode)
                if mode & 0o022 and not stat.S_ISLNK(info.st_mode):
                    bad_mask.append((path.relative_to(ROOT).as_posix(), oct(mode)))
                if path.name!='Info.plist':
                    continue
                b=path.parent.parent if path.parent.name=='Contents' else path.parent
                if b.suffix not in ('.kext','.dext'):
                    continue
                p=plistlib.loads(path.read_bytes())
                executable=p.get('CFBundleExecutable')
                executable_path=b/'Contents/MacOS'/executable if executable else None
                owner=b.lstat()
                bundles.append(dict(path=b.relative_to(ROOT).as_posix(), id=p.get('CFBundleIdentifier'),
                       version=p.get('CFBundleVersion'), required=p.get('OSBundleRequired'),
                       owner=f'{owner.st_uid}:{owner.st_gid}', mode=oct(stat.S_IMODE(owner.st_mode)),
                       plist_mode=oct(mode), executable=executable,
                       executable_present=bool(executable_path and executable_path.is_file())))
        facts['repositories'][repo]=dict(present=base.is_dir(), owners=dict(entries),
                  count=len(bundles), writable_entries=bad_mask, bundles=bundles)
    found=[b for repo in facts['repositories'].values() for b in repo['bundles'] if b['id']==EXCLUDE_ID]
    facts['exclude_list']=found
    save('inventory-'+label, facts)
    return facts


def link(label, tool=BOUND, *, extra=(), kernel=KERNEL, system=True):
    own=guard()
    facts=inventory(label)
    out=WORK/label
    out.mkdir(exist_ok=False)
    link_dir=ROOT/KC_DIR
    if not link_dir.exists():
        link_dir.mkdir()
    if link_dir.is_symlink() or link_dir.resolve()!=link_dir:
        raise RuntimeError('unexpected KC output path')
    boot=link_dir/'BootKernelExtensions.kc'
    syskc=link_dir/'SystemKernelExtensions.kc'
    for path in (boot,syskc):
        if path.exists():
            path.unlink()
    common=[tool,'create','-v','-a','x86_64','--allow-missing-kdk','-R',ROOT,'-k',ROOT/kernel,
            '-V','release','-B','/'+KC_DIR+'/BootKernelExtensions.kc',*extra]
    env=dict(os.environ,TMPDIR=str(WORK/'tmp'))
    def run(which,args,src):
        with (out/f'kmutil-{which}.log').open('w') as stream:
            stream.write('$ '+__import__('shlex').join(map(str,args))+'\n')
            stream.flush()
            try:
                result=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT,env=env,timeout=240)
                code=result.returncode
            except subprocess.TimeoutExpired:
                code=124
        if not src.is_file():
            return dict(returncode=code, members=[])
        members=subprocess.run([sys.executable,'-I','-B',MEMBERS,src],capture_output=True,text=True)
        if members.returncode:
            (out/f'{which}-members.error').write_text(members.stderr)
        ids=members.stdout.splitlines()
        (out/f'{which}-members.txt').write_text(''.join(i+'\n' for i in ids))
        shutil.copyfile(src,out/src.name)
        return dict(returncode=code, members=ids, bytes=src.stat().st_size, sha256=sha(src))
    result=dict(phase=label, euid=os.geteuid(), global_permissions=own.get('GlobalPermissionsEnabled'),
                tool=str(tool), tool_sha256=sha(tool), kernel_sha256=sha(ROOT/kernel), exclude_list=bool(facts['exclude_list']))
    result['boot']=run('boot',common+['-n','boot'],boot)
    elides=[item for item in result['boot']['members'] if item!='com.apple.kernel']
    if elides and system:
        (out/'BootKernelExtensions.kc.elides').write_text(''.join(i+'\n' for i in elides))
        result['system']=run('system',common+['-n','sys','-S','/'+KC_DIR+'/SystemKernelExtensions.kc']+
                             [x for i in elides for x in ('--elide-identifier',i)],syskc)
    save('result-'+label,result)
    print(label, result['boot']['returncode'], len(result['boot']['members']), flush=True)
    return result


def prepare():
    WORK.mkdir(exist_ok=False)
    (WORK/'tmp').mkdir()
    ROOT.mkdir(parents=True)
    tool=runpy.run_path(str(PATCHER/'pipeline/stages/golden-image.py'))
    target=tool['ImageTarget'](IMAGE,20<<30,ROOT.parent)
    try:
        target.prepare(probe.command,probe.plist)
        probe.safe(target)
        target.partition(probe.command,'HAO-X299-Intel-KC')
        placeholder,=probe.container(target.store())['Volumes']
        system=probe.add(target,'HAO-X299-Intel-System','S')
        probe.safe(target)
        probe.command('diskutil','apfs','deleteVolume',placeholder['DeviceIdentifier'])
        probe.command('diskutil','mount','-mountOptions','nobrowse','-mountPoint',ROOT,system)
        own=probe.info(ROOT)
        save('binding',dict(whole=target.whole, store=target.store(), system=system, uuid=own['VolumeUUID'],
                             container=own['APFSContainerReference']))
        guard()
        inventory('initial-mount')
        for repo in REPOS:
            source=(BASE/repo) if (BASE/repo).is_dir() else Path('/')/repo
            copy_repo(source,ROOT/repo)
        kernel=ROOT/KERNEL
        kernel.parent.mkdir(parents=True,exist_ok=True)
        copy_bytes(PROJECT/'extract/26B131/kernel',kernel)
        copy_bytes(Path('/')/KERNEL,kernel.with_name('kernel.tahoe-control'))
        os.chmod(kernel,0o644)
        os.chmod(kernel.with_name('kernel.tahoe-control'),0o644)
        version=ROOT/'System/Library/CoreServices/SystemVersion.plist'
        version.parent.mkdir(parents=True,exist_ok=True)
        apple=WORK/'mounts/26B131'
        apple.mkdir()
        probe.command('hdiutil','attach','-readonly','-noautoopen','-nobrowse','-mountpoint',apple,
                      PROJECT/'extract/26B131/filesystem/filesystem.dmg')
        try:
            copy_bytes(apple/version.relative_to(ROOT),version)
        finally:
            probe.command('hdiutil','detach',apple)
        link('user-complete')
        park=ROOT/'exclude-list-while-testing.kext'
        (ROOT/EXCLUDE).rename(park)
        try:
            link('user-no-exclude')
        finally:
            park.rename(ROOT/EXCLUDE)
        print('Prepared virtual image remains attached for root-only comparison',flush=True)
    except BaseException:
        if target.attached:
            probe.safe(target)
            target.release(probe.command)
        raise


def root_test():
    if os.geteuid()!=0:
        raise SystemExit('root required for ownership correction')
    guard()
    link('root-mount-as-found')
    probe.command('diskutil','enableOwnership',ROOT)
    if guard().get('GlobalPermissionsEnabled') is not True:
        raise RuntimeError('diskutil did not enable ownership on the test volume')
    link('root-before-chown')
    for name in ('System','Library'):
        directory=ROOT/name
        if directory.is_symlink() or not directory.is_dir():
            raise RuntimeError(f'unsafe correction scope {directory}')
        subprocess.run(['/usr/sbin/chown','-R','-P','-h','0:0',directory],check=True)
    for repo in REPOS:
        for folder, dirs, names in os.walk(ROOT/repo,followlinks=False):
            for item in (Path(folder),*(Path(folder)/name for name in names)):
                mode=item.lstat().st_mode
                if not stat.S_ISLNK(mode) and mode & 0o022:
                    item.chmod(stat.S_IMODE(mode) & ~0o022)
    park=ROOT/'exclude-list-while-testing.kext'
    (ROOT/EXCLUDE).rename(park)
    try:
        link('root-corrected-no-exclude')
    finally:
        park.rename(ROOT/EXCLUDE)
    result=link('root-corrected-complete')
    if len(result['boot']['members'])<=1:
        explicit=[opt for path in REPOS if (ROOT/path).is_dir() for opt in ('-r','/'+path)]
        link('root-explicit-repositories', extra=explicit)
        link('root-explicit-amd', extra=('--explicit-only','-p',ROOT/REPOS[0]/'AMDRadeonX5000.kext'),system=False)
        link('root-stock-kmutil',tool=STOCK)
    version=ROOT/'System/Library/CoreServices/SystemVersion.plist'
    original=version.read_bytes()
    try:
        shutil.copyfile(Path('/')/version.relative_to(ROOT),version)
        link('root-tahoe-positive-control',tool=STOCK,kernel=KERNEL.with_name('kernel.tahoe-control'),system=False)
    finally:
        version.write_bytes(original)


def extra_root():
    if os.geteuid() != 0 or not guard().get('GlobalPermissionsEnabled'):
        raise SystemExit('root and ownership-enabled image required')
    link('root-stock-complete', tool=STOCK)
    link('root-explicit-apple-repository', extra=('-r','/System/Library/Extensions',
          '-r','/Library/Apple/System/Library/Extensions'), system=False)
    original = ROOT/EXCLUDE
    placed = ROOT/REPOS[0]/original.name
    if placed.exists() or placed.is_symlink() or original.is_symlink():
        raise RuntimeError('expected unique exclude-list bundle')
    original.rename(placed)
    try:
        link('root-exclude-in-system-repository', system=False)
    finally:
        placed.rename(original)
    probe.command('hdiutil','detach',load('binding')['whole'])


def main():
    mode,=sys.argv[1:]
    if mode=='prepare':
        prepare()
    elif mode=='root':
        root_test()
    elif mode=='root-extra':
        extra_root()
    elif mode=='detach':
        guard()
        probe.command('hdiutil','detach',load('binding')['whole'])
    else:
        raise SystemExit('usage: prepare | root | detach')


if __name__=='__main__':
    main()
