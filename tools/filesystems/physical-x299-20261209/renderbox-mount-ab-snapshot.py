"""Bound RenderBox process exclusions and extFS UI shim on shaderless X299."""

import fcntl
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
maps = runpy.run_path(str(HERE.parent / 'maps-renderbox-20261206/maps-snapshot.py'))
previous = runpy.run_path(str(HERE.parent / 'shaderless-maps-20261207/shaderless-snapshot.py'))
global_test = maps['global_test']
late = global_test['late']
status = global_test['status']
base, api, disk, run, sha, livepatch, inventory, require, select = (
    global_test[name] for name in ('base', 'api', 'disk', 'run', 'sha', 'livepatch',
                              'inventory', 'require', 'select'))
# Golden Gate can prepend a HAO status line to diskutil's plist output.
# Use the already proven parser for this experiment and its imported APFS helpers.
disk = global_test['disk']
base.audit.diskutil = disk


def hardware_command(*args):
    raw = subprocess.check_output(args, stderr=subprocess.STDOUT)
    if args and args[0] == '/usr/sbin/system_profiler':
        start = raw.find(b'{')
        require(start >= 0, 'system_profiler hat keine JSON-Ausgabe geliefert')
        return raw[start:]
    return raw


base.target.command = hardware_command
base.target.diskutil = disk
# The imported APFS helpers retain their own module globals after runpy.
# Route their read-only plist calls through the same status-tolerant parser.
api['live_layout'].__globals__['disk'] = disk
verify_hashes = global_test['verify_hashes']
entry = global_test['entry']

ACTIVE_XID = 507545
ACTIVE_UUID = '60DF88BB-0020-4AC8-AD79-EB5E3078077E'
REFERENCE_XID = 465063
REFERENCE_UUID = 'C34A75C7-2865-4EFF-8844-D55ACB3E708E'
FALLBACKS = ((493596, '67C571FF-0FBA-4858-8DFC-8A99339432B9'),
             (490063, '0E1B4951-E17D-4882-8938-8D0859376706'),
             (REFERENCE_XID, REFERENCE_UUID),
             (462652, '9421CF15-02A6-4F67-8E97-509C0BDE79B6'),
             (421804, 'EAB066A2-FF0F-41EC-9BFE-6E1B8C6CF605'),
             (460260, '3224E3EC-FA28-411A-8DC0-436F6A3F0521'),
             (416177, '70FDA68B-B5A0-4D95-BBBA-8021D847BC69'),
             (380024, 'E99776EE-4D6C-4D18-A8FF-4932662F10F1'),
             (344135, '7D77B56D-5D17-442D-AC22-BEDC663CAE43'),
             (219510, '95FF5719-D384-4846-82CE-148FFD7E1C25'))
VERSION = status['VERSION']
SHIM = late['SHIM']
CURRENT = previous['TARGET']
BACKING_STATES = (maps['BACKING'], maps['CURRENT'], maps['TARGET'], CURRENT)
NEW_FILES = {
    str(VERSION / 'RenderBox'): '0338c485382173649ca8d68889879a1ab798d5b40f632cc448763ea0374b0088',
    str(VERSION / 'rbfix.dylib'): 'c7584fa0622bf8a0b2582580d05dd2fdd650cff55d7bad76b647b0fe6a66848a',
    str(VERSION / '_CodeSignature/CodeResources'): 'b5796941ec6bdf8d5a186843534ce2245ff603f89502cffc0227f49a1ca26f22',
}
SHADER_PATH = str(VERSION / 'Resources/default.metallib')
RB_PATH = str(VERSION / 'rbfix.dylib')
TARGET = CURRENT | NEW_FILES
ALLOWED_BRIDGE = set(maps['NEW_FILES']) | set(previous['NEW_FILES']) | set(NEW_FILES)
CANDIDATE = HERE / 'snapshot-candidate/RenderBox.framework/Versions/A'
SOURCE_SHA = '4d91e7f1a87ced613455b9f08f5ac9bb019a45d37c1368afec1d0346ded7c336'
COMPAT_SHA = 'e194c1cab3c4fbec92076eb73a2d0028927da06ffa20878ec39e7631a55c5ad6'
RECEIPT = HERE / 'verified-renderbox-mount-ab-970.json'
PRIOR_RECEIPT = HERE.parent / 'shaderless-maps-20261207/verified-shaderless-maps-970.json'
LOCK = HERE / 'operation-renderbox-mount-ab.lock'


def verify_candidate():
    require(len(CURRENT) == 1939 and CURRENT[SHIM] == late['NEW_SHA'],
            'Die bekannte Systemreferenz ist unvollständig')
    require(len(TARGET) == 1939 and set(NEW_FILES).issubset(CURRENT)
            and CURRENT[RB_PATH] == maps['NEW_FILES'][RB_PATH],
            'RenderBox-Dateien fehlen im gebooteten Inventar')
    source = HERE / 'paragon-ui-compat/renderbox-exclusions'
    require(sha(source / 'src/StatusRenderBoxFix.m') == SOURCE_SHA
            and sha(HERE / 'paragon-ui-compat/DMManagerCompat.m') == COMPAT_SHA,
            'Quellen des RenderBox-/extFS-Helfers verändert')
    require(sha(source / 'output-combined-20261209/rbfix.dylib') == NEW_FILES[RB_PATH],
            'Gebauter Helfer verändert')
    for relative, digest in NEW_FILES.items():
        candidate = CANDIDATE / Path(relative).relative_to(VERSION)
        require(candidate.is_file() and not candidate.is_symlink()
                and sha(candidate) == digest,
                f'RenderBox-Kandidat verändert: {relative}')
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', '--deep',
                    str(HERE / 'snapshot-candidate/RenderBox.framework')], check=True)
    require(sha(CANDIDATE / 'rbfix.dylib') == NEW_FILES[RB_PATH],
            'Prozessausnahmen im Helfer verändert')
    for name in status['weather']['OTHER_RESOURCES']:
        if name == 'Resources/default.metallib':
            continue
        require(sha(CANDIDATE / name) == sha(Path('/') / VERSION / name),
                f'Nicht ausgewählte RenderBox-Ressource verändert: {name}')
    before = (Path('/') / VERSION / 'RenderBox').read_bytes()
    after = (CANDIDATE / 'RenderBox').read_bytes()
    a, n = status['weather']['signature_offset'](before)
    b, m = status['weather']['signature_offset'](after)
    require(a == b and n == m and before[:a] == after[:b],
            'RenderBox-Code statt nur Signatur verändert')
    prior = json.loads(PRIOR_RECEIPT.read_text())
    require(prior['candidate']['SnapshotXID'] == ACTIVE_XID
            and prior['candidate']['SnapshotUUID'] == ACTIVE_UUID
            and prior['candidate_sha256'] == CURRENT[SHADER_PATH]
            and prior['maps_helper_sha256'] == CURRENT[RB_PATH]
            and prior['fallback'] == previous['ACTIVE_UUID'],
            'Quittung des aktuellen Test-Snapshots stimmt nicht')


def check():
    verify_candidate()
    require(run('/usr/bin/sw_vers', '-buildVersion') == '26B131',
            'Anderes Golden-Gate-Build')
    info = disk('info', '-plist', '/')
    require(info['APFSSnapshotUUID'] == ACTIVE_UUID and not info['WritableVolume'],
            'XID 507545 ist nicht aktiv')
    verify_hashes(Path('/'), CURRENT)
    rows = base.snap('/')
    entry(rows, ACTIVE_XID, ACTIVE_UUID)
    for xid, uuid in FALLBACKS:
        entry(rows, xid, uuid)
    require(base.selected(rows)['SnapshotUUID'] == ACTIVE_UUID,
            'Für den nächsten Start ist ein anderer Snapshot gewählt')
    print('XID 507545, 1.939 Systemdateien, RenderBox-Kandidat und Rückfallpunkte geprüft.',
          flush=True)


def physical_layout():
    whole, system, layout = api['live_layout'](allow_other_build=True)
    info = disk('info', '-plist', '/')
    require({p['APFSPhysicalStore'] for p in info['APFSPhysicalStores']} ==
            {whole + 's2'} and info['APFSVolumeGroupID'] == layout['group'],
            'Andere physische APFS-Basis')
    require(not disk('info', '-plist', system).get('MountPoint'),
            'Beschreibbares Systemvolume ist bereits eingehängt')
    return whole, system, layout


def backed_state(root):
    rows = base.snap(root)
    entry(rows, ACTIVE_XID, ACTIVE_UUID)
    for xid, uuid in FALLBACKS:
        entry(rows, xid, uuid)
    require(base.selected(rows)['SnapshotUUID'] == ACTIVE_UUID,
            'Die Bootauswahl hat sich verändert')
    backing = inventory(root, TARGET)
    require(all(backing.values()), 'Eine verzeichnete Systemdatei fehlt im Hintergrund')
    changed = {name for name, digest in TARGET.items()
               if backing[name]['sha256'] != digest}
    known_backing = [state for state in BACKING_STATES
                     if all(backing[name]['sha256'] == digest
                            for name, digest in state.items())]
    require(known_backing and changed <= ALLOWED_BRIDGE,
            f'Hintergrund-Bruecke: bekannte Stände={len(known_backing)}, '
            f'tatsaechliche Aenderungen={sorted(changed)}, '
            f'gepruefte Hashes={[(name, backing[name]["sha256"]) for name in sorted(ALLOWED_BRIDGE)]}')
    return backing, changed


def overlay(work, live, changed):
    folder = work / 'renderbox-overlay'
    files = {}
    for relative in sorted(changed):
        source = Path('/') / relative if relative == SHIM else CANDIDATE / Path(relative).relative_to(VERSION)
        require(sha(source) == TARGET[relative], f'Quellhash abweichend: {relative}')
        target = folder / 'files' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        require(sha(target) == TARGET[relative], f'Kopierfehler: {relative}')
        facts = live[relative]
        files[relative] = {'sha256': TARGET[relative],
                           'mode': f"{facts['mode']:04o}",
                           'owner': 'root:wheel',
                           'flags': livepatch.flag_names(facts['flags'])}
    (folder / 'manifest.json').write_text(json.dumps({
        'format': 1, 'phase': 'installer',
        'pack': 'x299-radeon-vii-renderbox-process-ab-20261209',
        'files': files}, indent=2) + '\n')
    return livepatch.load_overlay(folder)


def narrow_plan(plan, changed):
    writes = {row['path'] for row in plan['write']}
    require(not plan['attrs'] and writes == changed,
            f'Der Änderungsplan ist nicht auf die geprüften Dateien begrenzt: {writes}')
    return writes


def inspect():
    require(os.geteuid() == 0, 'Nur-Lese-Mount benötigt sudo für sauberes Aushängen')
    check()
    whole, system, _ = physical_layout()
    live = verify_hashes(Path('/'), CURRENT)
    with tempfile.TemporaryDirectory(prefix='hao-renderbox-inspect.', dir='/private/tmp') as temp:
        with base.mount(whole, system, Path(temp) / 'backing', read_only=True) as root:
            backing, changed = backed_state(root)
            with tempfile.TemporaryDirectory(prefix='renderbox-plan.', dir=HERE) as workdir:
                manifest = overlay(Path(workdir), live, changed)
                plan = livepatch.plan([manifest], root, mode='installer')
                narrow_plan(plan, changed)
            print('Nur-Lese-Dateiplan:', flush=True)
            for name in sorted(changed):
                print(f'  {name}: {backing[name]["sha256"]} -> {TARGET[name]}', flush=True)
    print('Hintergrundvolume und Bootauswahl unverändert.', flush=True)


def deploy():
    require(os.geteuid() == 0, 'APFS-Testsnapshot benötigt sudo')
    check()
    require(not RECEIPT.exists(), 'Dieser Grafik-Snapshot wurde bereits erstellt')
    require(run('/usr/bin/csrutil', 'authenticated-root', 'status') ==
            'Authenticated Root status: disabled', 'APFS-Testworkflow nicht verfügbar')
    whole, system, layout = physical_layout()
    preboot = api['boot_hashes'](layout)
    live = verify_hashes(Path('/'), CURRENT)
    work = Path(tempfile.mkdtemp(prefix='renderbox-mount-ab-deploy.', dir=HERE))
    print(f'Aktiv XID {ACTIVE_XID}; Transaktion: {work}', flush=True)
    with tempfile.TemporaryDirectory(prefix='hao-global-renderbox.', dir='/private/tmp') as temp:
        mounts = Path(temp)
        with base.mount(whole, system, mounts / 'backing', read_only=False) as root:
            before = base.snap(root)
            backing, changed = backed_state(root)
            manifest = overlay(work, live, changed)
            plan = livepatch.plan([manifest], root, mode='installer')
            narrow_plan(plan, changed)
            journal = work / 'journal'
            with (work / 'events.ndjson').open('x', buffering=1) as log:
                def emit(event):
                    log.write(json.dumps(event) + '\n')
                applied = livepatch.apply([manifest], root, journal,
                                          mode='installer', on_event=emit)
                try:
                    require(not any(row['not_set'] for row in applied['files']),
                            'Dateiattribute weichen ab')
                    verify_hashes(root, TARGET)
                    subprocess.run(['/usr/bin/codesign', '--verify', '--strict',
                                    str(root / SHIM)], check=True)
                    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', '--deep',
                                    str(root / VERSION.parents[1])], check=True)
                    run('/bin/sync')
                    base.set_snapshot(root)
                    candidate = base.selected(base.snap(root))
                    require(candidate['SnapshotUUID'] not in
                            {row['SnapshotUUID'] for row in before}
                            and candidate['SnapshotXID'] > ACTIVE_XID,
                            'Kein neuer Testsnapshot erstellt')
                finally:
                    try:
                        select(root, ACTIVE_UUID)
                    finally:
                        livepatch.revert(root, journal, patch_id=applied['id'],
                                         on_event=emit)
            require(inventory(root, TARGET) == backing,
                    'Beschreibbares Hintergrundvolume nicht exakt zurückgesetzt')
            with base.mount(whole, system, mounts / 'candidate-ro',
                            snapshot=candidate) as target:
                verify_hashes(target, TARGET)
                subprocess.run(['/usr/bin/codesign', '--verify', '--strict',
                                str(target / SHIM)], check=True)
                subprocess.run(['/usr/bin/codesign', '--verify', '--strict', '--deep',
                                str(target / VERSION.parents[1])], check=True)
            require(inventory(Path('/'), CURRENT) == live
                    and api['boot_hashes'](layout) == preboot,
                    'Laufender Root oder Preboot verändert')
            for xid, uuid in ((ACTIVE_XID, ACTIVE_UUID),) + FALLBACKS:
                entry(base.snap(root), xid, uuid)
            select(root, candidate['SnapshotUUID'])
    try:
        require(base.selected(base.snap('/'))['SnapshotUUID'] == candidate['SnapshotUUID']
                and disk('info', '-plist', '/')['APFSSnapshotUUID'] == ACTIVE_UUID,
                'Bootauswahl oder laufender Root unerwartet')
        base.report(RECEIPT, {'candidate': candidate, 'active': ACTIVE_UUID,
                              'fallback': ACTIVE_UUID, 'older_fallback': REFERENCE_UUID,
                              'preboot_sha256': preboot,
                              'journal': str(work), 'candidate_sha256': NEW_FILES[RB_PATH],
                              'maps_helper_sha256': CURRENT[RB_PATH],
                              'changed': sorted(changed)})
    except BaseException:
        with tempfile.TemporaryDirectory(prefix='hao-renderbox-restore.', dir='/private/tmp') as temp:
            with base.mount(whole, system, Path(temp) / 'restore-selection',
                            read_only=False) as root:
                select(root, ACTIVE_UUID)
        raise
    print(f"Grafik-Testsnapshot XID {candidate['SnapshotXID']} UUID {candidate['SnapshotUUID']}")
    print('Für nächsten Start ausgewählt. XID 507545 bleibt direkter Rückfallpunkt; XID 493596 zusätzlich.')


def rollback():
    require(os.geteuid() == 0, 'APFS-Rückfall benötigt sudo')
    receipt = json.loads(RECEIPT.read_text())
    require(receipt['active'] == ACTIVE_UUID and receipt['fallback'] == ACTIVE_UUID
            and receipt['older_fallback'] == REFERENCE_UUID
            and receipt['candidate_sha256'] == NEW_FILES[RB_PATH]
            and receipt['maps_helper_sha256'] == CURRENT[RB_PATH],
            'Rückfallquittung passt nicht')
    candidate = receipt['candidate']
    whole, system, _ = api['live_layout'](allow_other_build=True)
    require(not disk('info', '-plist', system).get('MountPoint'),
            'Beschreibbares Systemvolume ist bereits eingehängt')
    with tempfile.TemporaryDirectory(prefix='hao-renderbox-rollback.', dir='/private/tmp') as temp:
        with base.mount(whole, system, Path(temp) / 'backing', read_only=False) as root:
            rows = base.snap(root)
            entry(rows, candidate['SnapshotXID'], candidate['SnapshotUUID'])
            entry(rows, ACTIVE_XID, ACTIVE_UUID)
            entry(rows, REFERENCE_XID, REFERENCE_UUID)
            require(base.selected(rows)['SnapshotUUID'] == candidate['SnapshotUUID'],
                    'Ein anderer Snapshot ist ausgewählt')
            with base.mount(whole, system, Path(temp) / 'fallback-ro',
                            snapshot=entry(rows, ACTIVE_XID, ACTIVE_UUID)) as fallback:
                verify_hashes(fallback, CURRENT)
            select(root, ACTIVE_UUID)
    print('XID 507545 ist wieder für den nächsten Start ausgewählt.')


def postboot():
    receipt = json.loads(RECEIPT.read_text())
    candidate = receipt['candidate']
    info = disk('info', '-plist', '/')
    require(info['APFSSnapshotUUID'] == candidate['SnapshotUUID']
            and not info['WritableVolume'], 'Grafik-Testsnapshot ist nicht aktiv')
    rows = base.snap('/')
    entry(rows, candidate['SnapshotXID'], candidate['SnapshotUUID'])
    entry(rows, ACTIVE_XID, ACTIVE_UUID)
    entry(rows, REFERENCE_XID, REFERENCE_UUID)
    require(base.selected(rows)['SnapshotUUID'] == candidate['SnapshotUUID'],
            'Für nächsten Start ist nicht der Grafik-Kandidat gewählt')
    verify_hashes(Path('/'), TARGET)
    print(f"Grafik-Testsnapshot XID {candidate['SnapshotXID']} aktiv; "
          '1.939 Systemdateien und Rückfall XID 507545 geprüft.')


def preboot():
    receipt = json.loads(RECEIPT.read_text())
    candidate = receipt['candidate']
    require(receipt['active'] == ACTIVE_UUID and receipt['fallback'] == ACTIVE_UUID
            and receipt['candidate_sha256'] == NEW_FILES[RB_PATH]
            and receipt['maps_helper_sha256'] == CURRENT[RB_PATH],
            'Kandidatenquittung passt nicht')
    info = disk('info', '-plist', '/')
    if info['APFSSnapshotUUID'] == candidate['SnapshotUUID']:
        print('Test-Snapshot ist bereits gestartet; prüfe ihn jetzt wie nach dem Neustart.')
        postboot()
        return
    require(info['APFSSnapshotUUID'] == ACTIVE_UUID and not info['WritableVolume'],
            'Laufender Snapshot hat sich vor dem Neustart verändert')
    rows = base.snap('/')
    entry(rows, candidate['SnapshotXID'], candidate['SnapshotUUID'])
    entry(rows, ACTIVE_XID, ACTIVE_UUID)
    entry(rows, REFERENCE_XID, REFERENCE_UUID)
    require(base.selected(rows)['SnapshotUUID'] == candidate['SnapshotUUID'],
            'Grafikkandidat ist nicht für den nächsten Start ausgewählt')
    verify_hashes(Path('/'), CURRENT)
    print(f"Noch aktiv XID {ACTIVE_XID}; für nächsten Start XID {candidate['SnapshotXID']} "
          f"({candidate['SnapshotUUID']}) gewählt. Rückfall XID {ACTIVE_XID} und "
          f"XID {REFERENCE_XID} vorhanden; 1.939 laufende Dateien unverändert.")


def main():
    require(sys.argv[1:] in (['--check'], ['--inspect'], ['--deploy'],
                             ['--rollback'], ['--preboot'], ['--postboot']),
            'usage: --check|--inspect|--deploy|--rollback|--preboot|--postboot')
    LOCK.touch(exist_ok=True)
    with LOCK.open() as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        action = sys.argv[1]
        {'--check': check, '--inspect': inspect, '--deploy': deploy,
         '--rollback': rollback, '--preboot': preboot, '--postboot': postboot}[action]()


if __name__ == '__main__':
    main()
