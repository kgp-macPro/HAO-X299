#!/bin/zsh
# Rebuild the five CLT 27.2 candidates from the owner's Apple and HAO inputs.
# This script writes only to XCODE27_WORKDIR. It does not install anything.
set -euo pipefail

here="${0:A:h}"
work="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to a fresh private directory}"
apple_xcode="${XCODE27_APP:?Set XCODE27_APP to the unmodified Apple Xcode 27.2 app}"
embed="${HAO_EMBED:?Set HAO_EMBED to Xxz's pinned hao-embed source}"
stub="${HAO_STUB:?Set HAO_STUB to the locally built x86_64 HAO stub}"
intel_dev="${INTEL_XCODE_DEV:?Set INTEL_XCODE_DEV to Xcode 26.5 Contents/Developer}"
clt="${CLT_ORIGINAL_DIR:-/Library/Developer/CommandLineTools}"
out="$work/clt-shadow"

die() { print -u2 -- "Aborted: $*"; exit 1; }
hash() { /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{print $1}'; }
expect() { [[ -f $1 && "$(hash "$1")" == "$2" ]] || die "SHA-256 mismatch: $1"; }

[[ ! -e $out ]] || die "Candidate directory already exists: $out"
[[ -x $intel_dev/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang ]] || die 'Intel Xcode 26.5 is missing'
[[ -d $intel_dev/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk ]] || die 'Intel Xcode 26.5 SDK is missing'
expect "$embed" 1747d2802382a3271b23f866c7ce878dff8540f6fc015c982610de57681c2870
expect "$stub" 6e5f3b37fe08d9930b78b3904f74044a15f69b8010bb3a0464186f3f75c38f82
expect "$clt/usr/bin/clang" fc5e3cbba6ad54059295cad716aacb05ace8235f5f7a6031f1d8c15d24bd6d66
expect "$clt/usr/bin/ld" 7f7041b1bb30e5e6a815a55edf374065d5c82e1ab93f84d5b6ed5656ded24bcf
expect "$clt/usr/lib/libxcrun.dylib" a820d7e878cdccc93dfebf387ef70a7095dac024cec38798f7badd220e611b14
expect "$apple_xcode/Contents/Developer/usr/lib/libxcrun.dylib" 4ac1c853dd1f73ecd928d46d87e15cda3846781f7f3b1c26539633bd3e19f08f

/bin/mkdir -p "$out/usr/bin" "$out/usr/lib" "$work/clt-linkguard" "$work/clt-python27" "$work/clt-swift27"
/bin/cp "$apple_xcode/Contents/Developer/usr/lib/libxcrun.dylib" "$out/usr/lib/libxcrun.dylib"
for tool in clang ld; do
  /usr/bin/env DEVELOPER_DIR="$intel_dev" \
    SDKROOT="$intel_dev/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk" \
    /usr/bin/python3 "$embed" --stub "$stub" --translate --keep-library-validation \
    --out "$out/usr/bin/$tool" "$clt/usr/bin/$tool"
done
/bin/cp "$here/clt-base-config/clang.cfg" "$out/usr/bin/clang.cfg"
/bin/cp "$here/clt-base-config/clang++.cfg" "$out/usr/bin/clang++.cfg"
/bin/cp "$here/clt-linkguard/clang.cfg" "$here/clt-linkguard/clang++.cfg" "$here/clt-linkguard/ld" "$work/clt-linkguard/"
/bin/cp "$here/clt-python27/python3" "$work/clt-python27/python3"
/bin/cp "$here/clt-swift27/swift" "$here/clt-swift27/swiftc" "$work/clt-swift27/"

expect "$out/usr/bin/clang" 2d9f90ba7f3d1e8fc27e67ed30b7493a50e81dc94f6332646e3aca7702cd933c
expect "$out/usr/bin/ld" d8f32bec8726db6945111b6951dabaa07f70f6f52222dfd2888bce9cc04cc986
expect "$out/usr/lib/libxcrun.dylib" 4ac1c853dd1f73ecd928d46d87e15cda3846781f7f3b1c26539633bd3e19f08f
expect "$out/usr/bin/clang.cfg" b81512c46409580bc02a223d30106ddaf0a3b0ee039fb07c422f8109fc4fa634
expect "$out/usr/bin/clang++.cfg" b81512c46409580bc02a223d30106ddaf0a3b0ee039fb07c422f8109fc4fa634
print 'CLT 27.2 candidates reproduced with the pinned hashes. No system files changed.'
