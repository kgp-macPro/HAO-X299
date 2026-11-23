"""Register verified compiler and donor outputs in the independent X299 kit lock."""
import argparse
import copy
import json
import os
from pathlib import Path
import runpy
import shutil

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT/'upstream/hao-patcher'
STAGE = ROOT/'build/intel-stage-source'
WORK = ROOT/'build/intel-x299-kit-inputs'
DONOR = ROOT/'build/intel-x299-donor-roles'
SHIMS = ROOT/'build/intel-local-shims/artifacts'
PINS = ('golden/26B131', '25G342', 'common')
LOCK = runpy.run_path(str(STAGE/'pipeline/lock.py'))


def write(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n')


def lock_row(name, path):
    base = next(group for group in PINS if (UP/'pipeline/inputs'/group/name).is_file())
    original = UP/'pipeline/inputs'/base/name
    variant = STAGE/'pipeline/inputs'/base/name
    rel = os.path.relpath(path, STAGE)
    assert ' ' not in rel
    old = original.read_text().splitlines()
    canonical = next(line.split()[0] for line in old if line and not line.lstrip().startswith('#'))
    opts = [line for line in old if line.startswith(('# check:', '# hash:'))]
    if name == 'hao_runtime':
        manifest = LOCK['sha256'](path/'payload-manifest.json')
        opts = [line.split(' manifest_sha256=')[0] + ' manifest_sha256='+manifest
                if line.startswith('# check:') else line for line in opts]
    digest = LOCK['row_hash'](UP/'pipeline/inputs'/base, name, path)
    if digest == canonical and opts == [line for line in old if line.startswith(('# check:', '# hash:'))]:
        label = '# Reproduced locally and matches the canonical SHA-256.'
    else:
        label = f'# Local X299 build. Canonical SHA-256 {canonical} retained in upstream.'
    variant.write_text('\n'.join([label, *opts, f'{digest} {rel}'])+'\n')
    verified = LOCK['path'](str(variant.parent), name)
    assert Path(verified).resolve() == path.resolve()
    print(name, digest, flush=True)
    return dict(path=str(path), sha256=digest, upstream_sha256=canonical, exact=digest==canonical)


def vega_extensions():
    upstream_package = DONOR/'extensions'
    out = DONOR/'x299-extensions'
    if (out/'build.json').is_file():
        return out
    run = runpy.run_path(str(UP/'tools/tahoe-donors/make'))
    overlay = ROOT/'build/vega20-overlay-25G342'
    vega = json.loads((overlay/'manifest.json').read_text())
    directory = Path('System/Library/Extensions')
    source = overlay/'root'/directory
    for rel, digest in vega['sha256'].items():
        assert LOCK['sha256'](source/rel)==digest, rel
    work = DONOR/'x299-extensions.staging'
    shutil.copytree(upstream_package, work, symlinks=True)
    manifest = json.loads((work/'manifest.json').read_text())
    paths = {directory/name for name in vega['bundles']}
    existing = {row['path']: row for row in manifest['entries']}
    new_entries = [row for row in manifest['entries'] if not any(
        Path(row['path']).is_relative_to(path) for path in paths)]
    for path in sorted(paths):
        destination = work/'payload/extensions'/path
        if destination.is_dir():
            shutil.rmtree(destination)
        for item in run['entries'](source/path.name):
            rel = directory/item.relative_to(source)
            target = work/'payload/extensions'/rel
            run['copy_entry'](item, target)
            row = run['describe'](item, target, 'extensions', rel)
            row.update(uid=0, gid=0, flags=existing.get(rel.as_posix(),{}).get('flags','0'),
                       mtime_ns=existing.get(rel.as_posix(),{}).get('mtime_ns'),
                       metadata_source='X299 Vega 20 fixed and ad-hoc signed Tahoe donor',
                       source='vega20-overlay-25G342/root/'+rel.as_posix())
            new_entries.append(row)
    total = dict(files=0, symlinks=0, directories=0, regular_bytes=0)
    for row in new_entries:
        if row['kind']=='file':
            total['files']+=1
            total['regular_bytes']+=row['size']
        elif row['kind']=='symlink':
            total['symlinks']+=1
        else:
            total['directories']+=1
    manifest['entries'] = sorted(new_entries, key=lambda x: x['path'])
    manifest['totals']['extensions'] = total
    write(work/'manifest.json',manifest)
    write(work/'build.json',dict(operation='X299 Vega 20 extensions donor',
          original_manifest_sha256=LOCK['sha256'](upstream_package/'manifest.json'),
          vega_manifest_sha256=LOCK['sha256'](overlay/'manifest.json'),
          manifest_sha256=LOCK['sha256'](work/'manifest.json'),
          pin='b3367205d7244fb4289a186cb487fea3f3a40235',
          scope='Local X299 variant for regular-file-backed test image only.'))
    work.rename(out)
    return out


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--runtime',action='store_true')
parser.add_argument('--corewifi',type=Path)
a=parser.parse_args()
rows={
    'codeid_carrier':next(SHIMS.glob('codeid-carrier-*')),
    'display_state_shim':SHIMS/'display-state/dss_shim.dylib',
    'windowserver_filter_shim':next(SHIMS.glob('windowserver-filter-*/windowserver_filter.dylib')),
    'corespotlight_compat_shim':next(SHIMS.glob('corespotlight-compat-*/corespotlight_compat.dylib')),
    'intel_commpage_abi':ROOT/'build/intel-commpage-x299/build/commpage_abi.hpp',
    'kernel_repair_efi':ROOT/'build/intel-kernel-repairs-x299',
    'kernel_repair_binding':ROOT/'build/intel-kernel-binding-x299',
    'tahoe_native_donors':DONOR/'native',
    'tahoe_extensions_donors':vega_extensions(),
    'tahoe_driverkit_donors':DONOR/'driverkit',
    'tahoe_boot_donors':DONOR/'boot',
    'tahoe_recovery_donors':DONOR/'recovery',
}
if a.runtime:
    rows.update(hao_runtime=ROOT/'build/intel-runtime-full-x299')
if a.corewifi:
    rows.update(corewifi_compat=a.corewifi.resolve())
result_path = WORK/'variant-rows.json'
old = json.loads(result_path.read_text()) if result_path.exists() else {}
for name, path in rows.items():
    if name in old and name not in ('hao_runtime', 'corewifi_compat'):
        assert Path(old[name]['path']) == path
        continue
    old[name]=lock_row(name, path)
    write(result_path,old)
