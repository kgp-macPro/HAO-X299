#!/bin/zsh
set -eu
root=${0:A:h:h}
media="$root/vm/intel-assembly-media"
build="$root/build"
stage="$build/intel-stage-source"
record="$build/intel-x299-stage-record"
py=${PYTHON3_14:-python3.14}
mkdir -p "$root/tmp"
export TMPDIR="$root/tmp" PYTHONDONTWRITEBYTECODE=1
current=$(diskutil info -plist /Volumes/HAOX299KIT | plutil -extract VolumeUUID raw -o - -)
expected=$("$py" -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["kit"]["uuid"])' "$media/media.json")
test "$current" = "$expected"
if [[ "${1:-}" != --resume-staged ]]; then
"$py" -I -B "$root/tools/zbook/fix_kdk_gpu_order.py" --hao "$stage" --apply
test ! -e "$record"
test ! -e /Volumes/HAOX299KIT/stage
test "$(cat "$build/intel-runtime-full-work/runtime-exit")" = 0
corewifi=$(find "$build/intel-x299-corewifi/artifacts" -type f -name 'corewifi_compat.dylib')
test -f "$corewifi"
"$py" -B "$root/sources/register-intel-x299-inputs.py" --runtime --corewifi "$corewifi"
"$py" -B "$root/sources/check-intel-x299-stage-inputs.py"
"$py" -B "$stage/pipeline/golden-run" "$stage/pipeline/assemblies/x299-26B131-local.json" \
    --stage-kit --link-on-target --no-cryptex-cache --work /Volumes/HAOX299KIT/stage --record "$record"
fi
"$py" -I -B "$root/tools/zbook/fix_kdk_gpu_order.py" --hao "$stage"
cmp "$stage/pipeline/stages/golden-pristine.sh" /Volumes/HAOX299KIT/stage/share/assembly-source/golden-pristine.sh
cmp "$record/kit.json" /Volumes/HAOX299KIT/stage/share/kit.json
test -f /Volumes/HAOX299KIT/stage/share/kit.json
"$py" -B - "$media" <<'PY'
import json,sys
from pathlib import Path
media=Path(sys.argv[1])
state=json.loads((media/'media.json').read_text())
kit=Path(state['kit']['mount'])
script=(media.parents[1]/'sources/assemble-x299-recovery.sh').read_text()
for tag, key in [('@KIT_UUID@','kit'),('@WORK_UUID@','work')]:
    script=script.replace(tag, state[key]['uuid'])
entry = kit/'assemble.sh'
if not entry.is_file() or entry.read_text() != script:
    entry.write_text(script)
PY
sync
dev=$(hdiutil info -plist | "$py" -B -c 'import pathlib,plistlib,re,sys; path=pathlib.Path(sys.argv[1]).resolve(); a=[i for i in plistlib.loads(sys.stdin.buffer.read())["images"] if i.get("image-path") and pathlib.Path(i["image-path"]).resolve()==path]; assert len(a)==1; d,=[e["dev-entry"] for e in a[0]["system-entities"] if e.get("content-hint")=="GUID_partition_scheme" and re.fullmatch(r"/dev/disk\d+",e.get("dev-entry",""))]; print(d)' "$media/kit.img")
diskutil unmountDisk "$dev"
hdiutil detach "$dev"
if [[ "${1:-}" != --stage-only ]]; then
    exec "$py" -B "$root/sources/intel-recovery-console.py" build
fi
