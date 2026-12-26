#!/usr/bin/env python3
"""Build/check or explicitly grant one fixed app's 26B131 device permissions."""
import argparse
import hashlib
import json
import os
import pathlib
import plistlib
import subprocess
import sys

ROLES = {
    'logitune': ('--grant-logitune', 'com.logitech.logitune'),
    'obs': ('--grant-obs', 'com.obsproject.obs-studio'),
    'loopback': ('--grant-ark', 'com.rogueamoeba.arkaudiod'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check', action='store_true', help='build and inspect; no grants')
    action.add_argument('--grant', action='store_true', help='grant only the selected app/service pair')
    parser.add_argument('--app', choices=ROLES, required=True)
    parser.add_argument('--owner-consent', action='store_true', help='explicitly authorize the selected device access')
    parser.add_argument('--out', type=pathlib.Path, required=True, help='new local output directory')
    parser.add_argument('--developer-dir', type=pathlib.Path, required=True,
                        help='explicit Xcode Contents/Developer; global selection is not used')
    args = parser.parse_args()
    if args.grant and not args.owner_consent:
        parser.error('--grant requires --owner-consent for the named app and services')
    uid = os.getuid()
    if uid == 0 or os.geteuid() != uid or os.stat('/dev/console').st_uid != uid:
        parser.error('run as the logged-in desktop user, without sudo')
    build = subprocess.check_output(['/usr/bin/sw_vers', '-buildVersion'], text=True).strip()
    if build != '26B131':
        parser.error('this private-API recipe is limited to tested macOS build 26B131')
    base = pathlib.Path(__file__).resolve().parent
    output = args.out.expanduser().resolve()
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    env = os.environ.copy()
    developer = args.developer_dir.expanduser().resolve()
    env['DEVELOPER_DIR'] = str(developer)
    env.pop('SDKROOT', None)
    receipt = {'os_build': build, 'desktop_uid': uid, 'app': args.app,
               'owner_consent': args.owner_consent, 'operations': [],
               'app_bundles_changed': False, 'boot_configuration_changed': False,
               'system_snapshot_changed': False, 'database_edited_directly': False,
               'hardware_capture_started': False}

    def run(argv, required=True):
        result = subprocess.run([str(x) for x in argv], env=env, text=True,
                                capture_output=True, timeout=60)
        receipt['operations'].append({'command': [str(x) for x in argv],
                                      'returncode': result.returncode,
                                      'stdout': result.stdout, 'stderr': result.stderr})
        if required and result.returncode:
            raise RuntimeError(result.stderr.strip() or result.stdout.strip()
                               or 'command failed: ' + str(argv[0]))
        return result

    helper = output / 'device-consent'
    privileged_attempted = False
    failure = None
    try:
        clang = developer / 'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
        sdk = developer / 'Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk'
        if not clang.is_file() or not sdk.is_dir():
            raise RuntimeError('the selected Xcode clang or macOS SDK is missing')
        settings = plistlib.loads((sdk / 'SDKSettings.plist').read_bytes())
        receipt['toolchain'] = {'clang': str(clang), 'sdk': str(sdk.resolve()),
                                'sdk_version': settings['Version'],
                                'clang_sha256': sha(clang),
                                'sdk_settings_sha256': sha(sdk / 'SDKSettings.plist'),
                                'clang_version': run([clang, '--version']).stdout.splitlines()[0]}
        receipt['source_sha256'] = {name: sha(base / name) for name in
                                    ['consent.m', 'manager.entitlements', 'empty.entitlements']}
        run([clang, '-arch', 'x86_64', '-mmacosx-version-min=26.0', '-isysroot', sdk,
             '-O2', '-fobjc-arc', '-Wall', '-Wextra', '-Werror',
             '-framework', 'Foundation', '-framework', 'Security',
             base / 'consent.m', '-o', helper])
        run(['/usr/bin/codesign', '--force', '--sign', '-', '--entitlements',
             base / 'empty.entitlements', helper])
        check = json.loads(run([helper, '--check']).stdout)
        if not check['ok'] or check['manager_entitlement_present']:
            raise RuntimeError('unprivileged API/entitlement check differs')
        selected = next(t for t in check['proposed_scope'] if t['app'] == ROLES[args.app][1])
        if not selected['available']:
            raise RuntimeError('selected app identity or required usage descriptions differ: ' + selected['app'])
        receipt['selected_scope'] = selected
        receipt['unprivileged_check'] = check
        if args.grant:
            privileged_attempted = True
            run(['/usr/bin/codesign', '--force', '--sign', '-', '--entitlements',
                 base / 'manager.entitlements', helper])
            signed = json.loads(run([helper, '--check']).stdout)
            if not signed['manager_entitlement_present']:
                raise RuntimeError('temporary manager entitlement was not verified')
            grant = run([helper, ROLES[args.app][0], '--owner-consent'], required=False)
            result = json.loads(grant.stdout)
            receipt['grant_result'] = result
            if grant.returncode or not result.get('ok'):
                raise RuntimeError('one or both requests failed; inspect the per-service receipt')
        else:
            receipt['permissions_changed'] = False
    except Exception as error:
        failure = str(error)
        receipt['error'] = failure
    finally:
        if privileged_attempted:
            try:
                run(['/usr/bin/codesign', '--force', '--sign', '-', '--entitlements',
                     base / 'empty.entitlements', helper])
                check = json.loads(run([helper, '--check']).stdout)
                if check['manager_entitlement_present']:
                    raise RuntimeError('manager entitlement still present')
                receipt['temporary_manager_entitlement_removed'] = True
            except Exception as error:
                receipt['temporary_manager_entitlement_removed'] = False
                receipt['cleanup_error'] = str(error)
                if helper.exists():
                    helper.chmod(0o600)
                failure = 'cleanup failed; helper made non-executable; inspect receipt before continuing'
        else:
            receipt['temporary_manager_entitlement_removed'] = True
        if helper.exists():
            receipt['final_helper_sha256'] = sha(helper)
        receipt['status'] = 'FAIL' if failure else ('API accepted; verify Settings and actual capture' if args.grant
                                                   else 'PASS: read-only check; no grants')
        record = output / 'receipt.json'
        record.write_text(json.dumps(receipt, indent=2) + '\n')
        record.chmod(0o600)
        print(json.dumps({key: receipt[key] for key in ['status', 'app', 'temporary_manager_entitlement_removed']}, indent=2))
        print('Local receipt:', record)
    if failure:
        raise SystemExit(failure)


if __name__ == '__main__':
    main()
