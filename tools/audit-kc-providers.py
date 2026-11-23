#!/usr/bin/env python3
"""Read the AMD provider graph and exported symbols from a staged, noncanonical Tahoe/KDK tree."""
from collections import defaultdict
from pathlib import Path
import json
import plistlib
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PROBE=ROOT/'build/kc-byte-probe'
BASE=PROBE/'root/System/Library/Extensions'
NM=Path('/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/nm')
BASELINE=ROOT/'extract/vega20-25G342-kext-imports.json'


def known_plists():
    found=defaultdict(list)
    for path in BASE.rglob('Info.plist'):
        bundle=next((p for p in path.parents if p.suffix=='.kext'),None)
        if not bundle or path.parent not in (bundle,bundle/'Contents'):
            continue
        try: info=plistlib.loads(path.read_bytes())
        except (ValueError,OSError,plistlib.InvalidFileException): continue
        if info.get('CFBundleIdentifier'):
            found[info['CFBundleIdentifier']].append((bundle,path,info))
    return found


def exports(bundle,info):
    name=info.get('CFBundleExecutable')
    if not name:return set(),None
    for exe in (bundle/'Contents/MacOS'/name,bundle/name):
        if exe.is_file():
            result=subprocess.run([NM,'-arch','x86_64','-g','-U','-j',exe],capture_output=True,text=True)
            return (set(result.stdout.splitlines()) if result.returncode==0 else set()),result.stderr.strip() or None
    return set(),'missing binary in staged tree'


def main():
    snapshot=json.loads(BASELINE.read_text())
    all_records=known_plists()
    seen={}
    groups={}
    missing=set()
    def walk(identifier):
        if identifier in seen:return
        items=all_records.get(identifier,[])
        if not items:
            missing.add(identifier)
            return
        items.sort(key=lambda x:(not bool(x[2].get('CFBundleExecutable')), x[1].as_posix()))
        bundle,path,properties=items[0]
        symbols,error=exports(bundle,properties)
        deps=properties.get('OSBundleLibraries',{})
        seen[identifier]=symbols
        groups[identifier]={'path':path.relative_to(BASE).as_posix(),'version':properties.get('CFBundleVersion'),
                            'compatible_version':properties.get('OSBundleCompatibleVersion'),'dependency_versions':deps,
                            'exports':len(symbols),'symbol_error':error,
                            'alternatives':[item[1].relative_to(BASE).as_posix() for item in items[1:]]}
        for name in deps:walk(name)
    for item in snapshot['driver_kexts'].values():walk(item['id'])
    kernel=set(snapshot['present_in_bare_tahoe_kernel'])
    union=set().union(*seen.values()) if seen else set()
    report={}
    for name,item in snapshot['driver_kexts'].items():
        imports=set(item['imports'])
        direct=set().union(*(seen.get(dep,set()) for dep in item['libraries']))
        report[name]={'direct_provider_names':sorted(item['libraries']), 'imports':len(imports),
              'direct_export_matches':len(imports & direct),'bare_kernel_symbol_matches':len(imports & kernel),
              'only_other_reachable_provider_export_matches':len(imports & (union-direct-kernel)),
              'not_found_in_sampled_tables':sorted(imports-direct-kernel-union)}
    result={'scope':'Local read-only provider audit. Raw nlist matches do not enforce KXLD/KPI exports, ordinals, symbol re-exports, or prove a link.',
            'required_provider_ids_not_present':sorted(missing),'providers':groups,'drivers':report}
    (PROBE/'provider-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(groups),'provider bundles inventoried; missing ids:',', '.join(sorted(missing)) or 'none')
    for name,row in report.items():print(name,'direct',row['direct_export_matches'],'out of',row['imports'],', no sampled definition',len(row['not_found_in_sampled_tables']))


if __name__=='__main__':main()
