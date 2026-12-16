#!/bin/sh
# Rebuild the December 16 Settings-host RenderBox helper from public source.
# This creates a local candidate only; it does not change a System volume.
set -eu

if [ "$#" -ne 3 ]; then
    echo "usage: $0 CLANG_PATH SDK_PATH NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi

clang=$1
sdk=$2
out=$3
test -x "$clang" || { echo "clang not executable: $clang" >&2; exit 1; }
test -d "$sdk" || { echo "SDK not found: $sdk" >&2; exit 1; }
test ! -e "$out" || { echo "output already exists: $out" >&2; exit 1; }

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo=$(CDPATH= cd -- "$here/../../.." && pwd)
common="$repo/tools/filesystems/physical-x299-20261209/renderbox/src"
fsapp="$repo/tools/filesystems/physical-x299-20261209/extfs-ui-20261209/DMManagerCompat-FSApp.m"
mkdir -p "$out"

"$clang" -isysroot "$sdk" -arch x86_64 -mmacosx-version-min=15.0 -O2 -fobjc-arc \
    -dynamiclib -install_name '@loader_path/rbfix.dylib' \
    -framework Foundation -framework Metal -framework CoreFoundation -late \
    -I "$common" "$here/StatusRenderBoxFix-SettingsSkip-20261216.m" \
    "$common/DestinationRead.m" "$common/WeatherASTCEnable.m" \
    "$common/astc-radeon-adapter.m" "$fsapp" -o "$out/rbfix.dylib"
/usr/bin/codesign --force --sign - --timestamp=none "$out/rbfix.dylib"
/usr/bin/codesign --verify --strict "$out/rbfix.dylib"
/usr/bin/shasum -a 256 "$out/rbfix.dylib"
echo 'Local candidate built; no installed file changed.'
