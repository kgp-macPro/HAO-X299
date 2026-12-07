#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"

case "${1:-}" in
  --isolated)
    developer="$base/CommandLineTools"
    label='Isolated CLT 27.2 test (not installed system-wide)'
    ;;
  --installed)
    developer='/Library/Developer/CommandLineTools'
    label='Installed CLT 27.2 Intel test'
    /bin/zsh "$base/970-CLT27-Linker-Guard.command" --verify >/dev/null
    ;;
  *)
    print -u2 'Usage: 970-CLT27-Nachweis.command --isolated | --installed'
    exit 64
    ;;
esac

tmpdir=$(/usr/bin/mktemp -d /private/tmp/hao-clt27-proof.XXXXXX)
trap '/bin/rm -rf -- "$tmpdir"' EXIT
export DEVELOPER_DIR="$developer"

print "=== $label ==="
print "macOS: $(/usr/bin/sw_vers -productVersion) ($(/usr/bin/sw_vers -buildVersion))"
print "SDK: $(/usr/bin/xcrun --sdk macosx --show-sdk-version)"
print "Clang: $(/usr/bin/xcrun --find clang)"
"$developer/usr/bin/clang" --version | /usr/bin/head -n 1
if [[ "${1:-}" == --installed ]]; then
  print 'Linker: CLT 27.2 via HAO interpreter guard'
fi

cat > "$tmpdir/probe.c" <<'SOURCE'
#include <stdio.h>
int main(void) { printf("C x86_64: %d\n", 27*2); return 0; }
SOURCE
"$developer/usr/bin/clang" "$tmpdir/probe.c" -o "$tmpdir/probe-c"
print "C binary: $(/usr/bin/file -b "$tmpdir/probe-c")"
"$tmpdir/probe-c"

cat > "$tmpdir/probe.cpp" <<'SOURCE'
#include <iostream>
int main() { std::cout << "C++ x86_64: " << 27*2 << '\n'; return 0; }
SOURCE
"$developer/usr/bin/clang++" "$tmpdir/probe.cpp" -o "$tmpdir/probe-cpp"
print "C++ binary: $(/usr/bin/file -b "$tmpdir/probe-cpp")"
"$tmpdir/probe-cpp"
print 'RESULT: C and C++ compiled, linked and ran successfully on Intel.'
