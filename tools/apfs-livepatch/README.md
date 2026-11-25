# APFS compressed-hardlink regression

The X299 HAO pin is `b3367205d7244fb4289a186cb487fea3f3a40235`. StefanAlMare's [Build C patch](https://github.com/StefanAlMare/GoldenGate-MBP91/blob/551b6c20184b103486b51aa9af90e77a1c874e7e/golden-gate/build-c/patches/hao-livepatch-compression.patch) applies at that pin. The copy in this tree retains the upstream patch bytes, SHA-256 `0e7c507e1b1b77ce45523f96f06b93da25a6e56a27342a0b9172055f383f2581`.

The original backend clears the flags on an old inode before replacement or unlink. On an APFS file holding decmpfs data this can clear `UF_COMPRESSED` for every surviving hardlink. The patch preserves that storage flag and uses the still-open old inode to restore the surviving peers' flags. New files written as plain bytes stay uncompressed. The rollback restores content at the replaced name and preserves old peers. The restored name can have its own inode.

Run the fixture from the root of this kit on Darwin with Python 3.14 and two local HAO clones at the X299 pin. Use one unmodified clone and one clone with the patch applied. The fixture accepts only a mounted APFS volume backed by the sibling `scratch.dmg`.

```sh
kit=$(pwd -P)
control=/absolute/path/to/pinned-hao-patcher
fixed=/absolute/path/to/a-second-hao-patcher-clone
git -C "$fixed" apply --check "$kit/patches/0002-hao-livepatch-compressed-hardlinks.patch"
git -C "$fixed" apply "$kit/patches/0002-hao-livepatch-compressed-hardlinks.patch"
for tree in "$control" "$fixed"; do
  (cd "$tree" && python3.14 -B -m unittest discover -s tools/hao/tests -p test_livepatch.py -v)
done

mkdir -p "$kit/build/livepatch-apfs/mount" "$kit/build/livepatch-apfs/tmp"
testroot="$kit/build/livepatch-apfs"
export TMPDIR="$testroot/tmp"
hdiutil create -size 300m -fs APFS -volname HAOX299APFS "$testroot/scratch.dmg"
hdiutil attach -nobrowse -owners on -mountpoint "$testroot/mount" "$testroot/scratch.dmg"
trap 'hdiutil detach "$testroot/mount"' EXIT
python3.14 -B tools/apfs-livepatch/hardlink-fixture.py "$control/tools/hao/src/livepatch.py" "$testroot/mount" control
python3.14 -B tools/apfs-livepatch/hardlink-fixture.py "$fixed/tools/hao/src/livepatch.py" "$testroot/mount" fixed
python3.14 -B tools/apfs-livepatch/transaction-fixture.py "$fixed/tools/hao/src" "$testroot/mount"
```

On X299 Tahoe `25G342`, the four control operations reduced the peer's logical payload from 5,400,000 bytes to zero. The corrected replacement, removal, flag update and rollback preserved both peers' data and their inode. The public HAO test suite passed `19/19` before and after. A full apply/revert and a forced snapshot failure both preserved the APFS peer in a separate transaction fixture. The forced failure uses a directory backend so the fixture can run without blessing a system volume.

The correction was also present in the local HAO tool that staged the all-on desktop profile for the hardware test. The compressed-peer regression was measured separately on a disposable APFS volume.
