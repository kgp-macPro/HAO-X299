#!/bin/sh
# Offline A/B candidate only. Do not install without a matching graphics regression plan.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
out=${1:?usage: build-local.sh NEW_OUTPUT_DIRECTORY}
test ! -e "$out" || { echo "output already exists: $out" >&2; exit 1; }
mkdir -p "$out"
clang='/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
sdk='/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk'
"$clang" -isysroot "$sdk" -arch x86_64 -mmacosx-version-min=15.0 -O2 -fobjc-arc \
  -dynamiclib -install_name '@loader_path/rbfix.dylib' \
  -framework Foundation -framework Metal -framework CoreFoundation -late \
  -I "$here/src" "$here/src/StatusRenderBoxFix.m" \
  "$here/src/DestinationRead.m" "$here/src/WeatherASTCEnable.m" \
  "$here/src/astc-radeon-adapter.m" "$here/../DMManagerCompat.m" \
  -o "$out/rbfix.dylib"
/usr/bin/codesign --force --sign - --timestamp=none "$out/rbfix.dylib"
/usr/bin/codesign --verify --strict "$out/rbfix.dylib"
echo "Built local RenderBox exclusion candidate; no system file changed."
