#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
tmpdir=$(/usr/bin/mktemp -d /private/tmp/hao-clt27-complete-proof.XXXXXX)
trap '/bin/rm -rf -- "$tmpdir"' EXIT
export DEVELOPER_DIR=/Library/Developer/CommandLineTools

print '=== Golden Gate 27.2.1 / installed Intel CLT 27.2 ==='

if ! /bin/zsh "$base/970-CLT27-Nachweis.command" --installed > "$tmpdir/clang.log" 2>&1; then
  /usr/bin/tail -n 25 "$tmpdir/clang.log"
  exit 1
fi
/usr/bin/awk '/^macOS:|^SDK:|^Clang:|^Apple clang version|^Linker:|^C binary:|^C x86_64:|^C\+\+ binary:|^C\+\+ x86_64:|^RESULT:/' "$tmpdir/clang.log"

if ! /bin/zsh "$base/970-Swift-Python-CLT27-Nachweis.command" > "$tmpdir/swift.log" 2>&1; then
  /usr/bin/tail -n 25 "$tmpdir/swift.log"
  exit 1
fi
/usr/bin/awk '/^swift-driver version:|^Swift binary:|^Swift 27.2 Intel test:|^Swift inline Intel test:|^CLT Python:|^RESULT:/' "$tmpdir/swift.log"

print 'Building a fresh SwiftPM package (native engine; sandbox disabled for this test)...'
if ! /usr/bin/timeout 120 /usr/bin/xcrun swift build --disable-sandbox \
  --package-path "$base/SwiftPMProbe" \
  --scratch-path "$tmpdir/build" \
  --cache-path "$tmpdir/cache" \
  --config-path "$tmpdir/config" \
  --security-path "$tmpdir/security" > "$tmpdir/swiftpm.log" 2>&1; then
  /usr/bin/tail -n 30 "$tmpdir/swiftpm.log"
  exit 1
fi
product="$tmpdir/build/x86_64-apple-macos/debug/SwiftPMProbe"
[[ -f "$product" ]] || { print -u2 'SwiftPM product missing'; exit 1; }
arch=$(/usr/bin/file -b "$product")
[[ "$arch" == *x86_64* ]] || { print -u2 "Wrong SwiftPM architecture: $arch"; exit 1; }
print "SwiftPM binary: $arch"
"$product"
print 'RESULT: installed CLT 27.2 compiled and ran C, C++, Swift, Python and SwiftPM on Intel.'
print 'Open: genuine Swift REPL and LLDB debugging.'
