#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
/bin/zsh "$base/970-CLT27-Swift.command" --verify >/dev/null
/bin/zsh "$base/970-CLT27-Python.command" --verify >/dev/null
tmpdir=$(/usr/bin/mktemp -d /private/tmp/hao-swift-python-proof.XXXXXX)
trap '/bin/rm -rf -- "$tmpdir"' EXIT
export DEVELOPER_DIR=/Library/Developer/CommandLineTools

print '=== Installed CLT 27.2: Swift and Python on Intel ==='
/usr/bin/xcrun swiftc --version | /usr/bin/head -n 1
/usr/bin/xcrun swiftc "$base/swift-clt-probe.swift" -o "$tmpdir/swift-probe"
print "Swift binary: $(/usr/bin/file -b "$tmpdir/swift-probe")"
"$tmpdir/swift-probe"
/usr/bin/xcrun swift -e 'print("Swift inline Intel test: \(27*2)")'
/usr/bin/xcrun python3 -c 'print("CLT Python:", 27*2)'
print 'RESULT: Swift compiled and ran x86_64 code; Python ran through the installed CLT.'
print 'Swift REPL is not included in this result.'
