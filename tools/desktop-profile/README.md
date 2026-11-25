# Optional desktop profile for Golden Gate 26B131

The hardware profile combines four modules into three files. Finder uses the Apple-signed x86_64 IconServices agent from Tahoe 25G422. Dock and Option-key handling share one SkyLight interface unit. Foundation uses an independent interface unit for the Swift `DateComponents` initializer. Select any combination. The generator checks the same input signatures and output digests used in the X299 investigation.

```sh
runtime=/path/to/hao-runtime
agent=/path/to/Tahoe-25G422/System/Library/CoreServices/iconservicesagent
mkdir -p build/desktop
python3.14 -B tools/desktop-profile/prepare.py "$runtime/tools/hao_ifunit.py" \
  build/desktop/all-on finder dock option foundation --agent "$agent"
```

Use the HAO Runtime pin in [BUILD.md](../../docs/BUILD.md). The SkyLight and Foundation interfaces bind to the exact 26B131 library UUIDs. On the Golden Gate test installation, compare the active libraries with `21acabfa-b6cc-3ec9-a3cf-6d4d6b637f5a` and `5119c02f-eccd-3c20-9858-a2d9e725c718`, respectively. The combined SkyLight file supersedes separate Dock and Option overlays. Use one selection per deployment.

The isolated Intel VM confirmed the corrected Dock button return, labels, magnification and edge reveal across a restart. The translated Option-key test confirmed the modifier return. The all-on VM produced a date for `DateComponents` with hour zero in native and translated probes. An isolated Foundation before/after result is still open. The all-on profile was deployed on X299 before [Radeon VII rendering and per-user cache recovery](../renderbox/README.md). The later desktop result includes both steps. [Selected evidence](../../evidence/desktop-follow-up.json)

Use the [patched HAO live-patch tool](../apfs-livepatch/README.md) to plan and apply the overlay on a test copy. Maintain the previous snapshot and check the expected file list in a dry run. [HAO patch commands](../../docs/BUILD.md#desktop-overlays-and-rollback) · [Source credit and license](../../LICENSES/GoldenGate-MBP91.NOTICE.md)
