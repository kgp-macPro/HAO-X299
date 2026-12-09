# Physical X299 filesystem A/B: audit source

This folder preserves the local source used for the [December 9 physical test](../../../docs/DECEMBER-9-FILESYSTEMS.md). It is **a case study tied to Golden Gate build `26B131`, this owner's exact APFS snapshots, volume identities, installed Paragon versions and local Tahoe toolchain**. Do not execute it as a general filesystem installer. Several files intentionally refuse to run on any other host. The scripts need root only for their documented write modes; inspection and source review require no installation.

| Source | Recorded role |
| --- | --- |
| `970-FSKit-Featureflags-AB.py` | Inspect, stage, check and restore the two local FSKit feature-flag overrides. |
| `970-DiskArbitration-Kextpfad.command` | Inspect, stage and restore `DAMountMethod=kext`, preserving the previous preference. |
| `970-Scratch-fstab-Entsperren.py` | Remove exactly the recorded Scratch `ro,noauto` line, retaining the Windows line and an exact-byte rollback. Contains this machine's volume identifiers. |
| `970-Paragon-AuxKC.command` | Stage and verify only the two-driver, locally built Paragon AuxKC, and restore the recorded previous state. The AuxKC and Paragon binaries are **not included**. |
| `970-RenderBox-Filesystem-AB.command`, `renderbox-mount-ab-snapshot.py`, `renderbox-mount-ab-rollback.py` | Guard, install, check and roll back the three-file RenderBox System-snapshot A/B. They depend on the exact local inventory, snapshot candidate and source-tree helpers, which are not distributed. |
| `renderbox/` | Full local RenderBox helper source and build command for this A/B, including process exclusions and the extFS `DMManager` selector guard. The build references the owner's Tahoe Xcode/SDK paths and must be adapted for any other host. |

The source files are copied without edits from the local test folder. The [checksums](SHA256SUMS) identify the exact published copies. The generated `rbfix.dylib`, Apple RenderBox framework files, proprietary Paragon binaries, signed AuxKC and local transaction receipts are intentionally absent. This means the snapshot and Paragon scripts are **auditable records**, not runnable deployment instructions from this checkout alone. At this original checkpoint, the helper's menu-app selector guard let the extFS menu process run, while the extFS main app window still did not open.

**Later December 9 follow-up:** A new guarded System snapshot XID `573426` added the main extFS `FSApp` executable to that selector guard and to the RenderBox exclusion list. The owner confirmed that the extFS main window now opens. The [two changed source files](extfs-ui-20261209/README.md) and [technical update](../../../docs/DECEMBER-9-PARAGON-ESP-UPDATE.md) preserve this later result separately from the original A/B checkpoint above.

The new KGP/HAO-X299 script and helper contributions in this folder are offered under the [MIT license](LICENSE). The RenderBox helper evolves the repository's existing [RenderBox source](../../renderbox/README.md) and retains its existing upstream credit; [lythka's HAO](https://github.com/lythka/hao-patcher) and [nullmoth's Liberator comparison](../../../docs/DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md) are credited in the technical report. This license does not apply to Apple software or Paragon's separately licensed products.
