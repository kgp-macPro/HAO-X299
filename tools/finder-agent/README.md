# Finder IconServices for Golden Gate 26B131

This opt-in HAO overlay replaces `System/Library/CoreServices/iconservicesagent` with the Apple-signed Intel agent from Tahoe 25G422. It restores app icon rendering in the Golden Gate 26B131 Intel VM. The separate SkyLight Dock unit is outside this overlay. X299 later used this agent as part of the verified desktop profile. See the [combined hardware profile](../desktop-profile/README.md) and [icon-rendering adapter](../renderbox/README.md).

StefanAlMare measured the same Apple executable on GoldenGate-MBP91. This kit verifies its SHA-256, architecture and Apple code requirement before preparing the one-file HAO pack. The update leaves the Apple signature and the file bytes intact. Follow the original build instructions to supply Apple inputs locally. [Pinned MBP9,1 evidence](https://github.com/StefanAlMare/GoldenGate-MBP91/blob/551b6c20184b103486b51aa9af90e77a1c874e7e/golden-gate/REGISTRU-TEHNIC-B.md) · [Build instructions](../../docs/BUILD.md)

From the X299 kit root, provide the file extracted from your Intel Tahoe 25G422 system volume. The command creates a new standalone overlay under the local build directory.

```sh
donor=/path/to/Tahoe-25G422/System/Library/CoreServices/iconservicesagent
mkdir -p build/finder-agent
python3 -B tools/finder-agent/prepare.py "$donor" build/finder-agent/overlay
```

Use the patched HAO tool described in the [APFS regression notes](../apfs-livepatch/README.md). In the isolated 26B131 test system, confirm the current agent SHA-256 is `ecc6bb528fe4d2f012130b0e9a830be35e87d2c117f995018772740226266c0c`. In the HAO dry run expect exactly one replacement, with SHA-256 `0c34b609f914b0f1e1e263268528e04715ce59d4de34770cba3af1d40d752de8`, mode 0755, owner root:wheel and the restricted flag. Keep the baseline snapshot. When the Finder pack is the latest live patch, HAO revert selects the preceding system snapshot. Stage each combination independently if other overlays are also under test.

The Finder comparison includes app icons, time to a visible Applications title bar and four matching IconServices requests with per-request 4097 counts. Check the same items across a reboot before proposing a hardware deployment.
