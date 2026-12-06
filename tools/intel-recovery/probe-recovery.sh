#!/bin/sh
set -u
umask 077
HERE=$(dirname "$0")
OUT="$HERE/recovery-proof.txt"
exec >"$OUT" 2>&1
echo 'HAOBOOT guest recovery check'
date -u
sw_vers
uname -a
printf '\nEffective UID: '; id -u
id
printf '\nSIP\n'; csrutil status
printf '\nAuthenticated root\n'; csrutil authenticated-root status
printf '\nBoot configuration\n'; nvram csr-active-config; nvram boot-args
sysctl kern.bootargs
printf '\nRoot mount\n'; mount; diskutil info /
W=$(mktemp -d /tmp/hao-recovery-check.XXXXXX) || exit 1
cp "$HERE/amfi-valid" "$HERE/amfi-tampered" "$W/" || exit 1
chmod 700 "$W/amfi-valid" "$W/amfi-tampered" || exit 1
printf '\nAMFI execution controls\n'
"$W/amfi-valid"; signed_status=$?
"$W/amfi-tampered"; tampered_status=$?
printf 'signed=%s\ntampered=%s\n' "$signed_status" "$tampered_status"
rm -f "$W/amfi-valid" "$W/amfi-tampered"
rmdir "$W"
printf '\nHAOBOOT_PROBE_END\n'
sync
