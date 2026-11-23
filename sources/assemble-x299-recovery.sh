#!/bin/sh
set -eu
kit=/Volumes/HAOX299KIT/stage/share
work=/Volumes/HAOX299WORK
test "$(uname -m)" = x86_64
test "$(sw_vers -buildVersion)" = 25G342
test "$(id -u)" = 0
test -f "$kit/kit.json"
"$kit/py-x86_64/bin/python3.12" -I -B - "$work" <<'PY'
import plistlib,subprocess,sys
for path, expected in (('/Volumes/HAOX299KIT','@KIT_UUID@'),(sys.argv[1],'@WORK_UUID@')):
    info=plistlib.loads(subprocess.check_output(['/usr/sbin/diskutil','info','-plist',path]))
    assert info['MountPoint']==path and info['VolumeUUID']==expected, 'unexpected virtual volume'
PY
umask 077
test ! -e "$work/assembly.exit"
exec >"$work/assembly.log" 2>&1
sw_vers
uname -a
id
csrutil status
csrutil authenticated-root status
sysctl kern.bootargs
case " $(sysctl -n kern.bootargs) " in *' amfi=0x80 '*) ;; *) exit 42 ;; esac
ret=0
/bin/sh "$kit/assembly-source/golden-assemble.sh" "$kit" "$work/assembly" --no-cryptex-cache || ret=$?
printf '%s\n' "$ret" >"$work/assembly.exit"
sync
exit "$ret"
