#!/usr/bin/env python3
"""Back up and rebuild only the logged-in user's IconServices and Dock icon caches."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import plistlib
import re
import signal
import subprocess
import tempfile
import time

FRAMEWORK = Path('/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A')
AGENT = 'com.apple.iconservices.iconservicesagent'
FINDER = 'com.apple.Finder'
DOCK = 'com.apple.Dock.agent'
CACHE_NAMES = ('com.apple.iconservices', 'com.apple.dock.iconcache')


def run(*command):
    return subprocess.check_output(command, stderr=subprocess.STDOUT, timeout=20)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def pid(domain, service):
    found = re.search(rb'^\s*pid = (\d+)$', run('/bin/launchctl', 'print', f'{domain}/{service}'), re.M)
    return int(found[1]) if found else None


def restart(domain, service, previous):
    run('/bin/launchctl', 'kickstart', '-k', f'{domain}/{service}')
    for _ in range(40):
        current = pid(domain, service)
        if current and current != previous:
            return current
        time.sleep(0.25)
    raise RuntimeError(f'No replacement process for {service}')


def owned(path, uid):
    return path.exists() and path.resolve(strict=True) == path and path.stat().st_uid == uid


def inputs():
    uid = os.getuid()
    require(uid != 0 and uid == os.geteuid() == Path('/dev/console').stat().st_uid,
            'Run as the signed-in Golden Gate desktop user.')
    require(run('/usr/bin/sw_vers', '-buildVersion').strip() == b'26B131', 'Expected Golden Gate build 26B131.')
    cache = Path(os.fsdecode(run('/usr/bin/getconf', 'DARWIN_USER_CACHE_DIR').strip())).resolve(strict=True)
    require(cache.is_relative_to('/private/var/folders') and cache.name == 'C' and owned(cache, uid),
            'Unexpected per-user Darwin cache location.')
    return uid, cache, f'gui/{uid}'


def rebuild(cache, backup, domain, name, service, check, previous_inode):
    source = cache / name
    saved = backup / name
    earlier = pid(domain, service)
    require(earlier is not None and not saved.exists(), 'The relevant GUI service and a fresh backup are required.')
    os.kill(earlier, signal.SIGSTOP)
    moved = False
    try:
        require(previous_inode() == check, 'The existing cache changed before it could be backed up.')
        os.rename(source, saved)
        moved = True
        restart(domain, service, earlier)
    except BaseException:
        if moved:
            if source.exists():
                os.rename(source, backup / ('unexpected-' + name))
            os.rename(saved, source)
        raise
    finally:
        try:
            os.kill(earlier, signal.SIGCONT)
        except ProcessLookupError:
            pass


def new_inode(path, previous, uid, *, allow_empty=False):
    for _ in range(60):
        if owned(path, uid):
            state = path.stat()
            if state.st_ino != previous and (allow_empty or state.st_size > 0):
                return state.st_ino
        time.sleep(0.25)
    raise RuntimeError(f'No replacement cache observed for {path.name}. The dated backup was kept.')


def rebuild_caches(uid, cache, domain):
    primary = {service: pid(domain, service) for service in (AGENT, FINDER, DOCK)}
    require(all(primary.values()), 'Open Finder and wait for Dock and IconServices before rebuilding.')
    mappings = run('/usr/sbin/lsof', '-nP', '-p', str(primary[AGENT]))
    require(str(FRAMEWORK / 'rbfix.dylib').encode() in mappings,
            'The signed-in IconServices agent must already map the X299 RenderBox adapter.')
    index = cache / CACHE_NAMES[0] / 'store.index'
    dock = cache / CACHE_NAMES[1]
    require(owned(index, uid) and index.is_file() and owned(index.parent, uid) and owned(dock, uid) and dock.is_file(),
            'The existing user caches must be regular, owned paths.')
    private_root = Path.home().resolve() / 'Library/Application Support/HAO-X299/IconServices Backups'
    private_root.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(owned(private_root, uid) and private_root.stat().st_dev == cache.stat().st_dev,
            'The private backup must support an atomic move from the cache volume.')
    before = plistlib.loads(run('/usr/bin/defaults', 'export', 'com.apple.dock', '-'))
    with (private_root / 'rebuild.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        backup = Path(tempfile.mkdtemp(prefix=time.strftime('%Y%m%d-%H%M%S-'), dir=private_root))
        print(f'Private cache backup directory: {backup}', flush=True)
        old_index = index.stat().st_ino
        rebuild(cache, backup, domain, CACHE_NAMES[0], AGENT, old_index, lambda: index.stat().st_ino)
        restart(domain, FINDER, primary[FINDER])
        fresh_index = new_inode(index, old_index, uid)
        old_dock = dock.stat().st_ino
        rebuild(cache, backup, domain, CACHE_NAMES[1], DOCK, old_dock, lambda: dock.stat().st_ino)
        fresh_dock = new_inode(dock, old_dock, uid)
        after = plistlib.loads(run('/usr/bin/defaults', 'export', 'com.apple.dock', '-'))
        require(all(before.get(key) == after.get(key) for key in ('persistent-apps', 'persistent-others')),
                'The observed Dock pins differ. The original caches are in the named backup.')
        require(index.stat().st_ino == fresh_index, 'IconServices index changed during the Dock step.')
        (backup / 'receipt.json').write_text(json.dumps({
            'old_index_inode': old_index, 'new_index_inode': fresh_index,
            'old_dock_inode': old_dock, 'new_dock_inode': fresh_dock,
            'pinned_tiles_unchanged': True,
        }, indent=2) + '\n')
    print('IconServices and Dock rebuilt their user caches. Verify the affected app icons in both views.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='move the two caches into the dated private backup')
    args = parser.parse_args()
    os.umask(0o077)
    try:
        uid, cache, domain = inputs()
        if args.apply:
            rebuild_caches(uid, cache, domain)
        else:
            print('Plan: move com.apple.iconservices and com.apple.dock.iconcache to a private same-volume backup.')
            print('The rebuild requires the running X299 RenderBox adapter. Use --apply after reviewing the recovery guide.')
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
