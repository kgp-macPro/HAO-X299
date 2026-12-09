# December 9, 2026: Paragon app and ESP Mounter update

This is a follow-up to the [physical X299 filesystem result](DECEMBER-9-FILESYSTEMS.md), on the same ASUS WS X299 Sage/10G, Core i9-7980XE and Radeon VII running Golden Gate 27.2.1 (`26B131`). It records the later extFS GUI result on System snapshot XID `573426` and the owner's [two original screenshots](../screenshots/README.md#december-9-paragon-apps-and-esp-mounter-update). It is an observed result on one machine, not a new HAO-X299 release or a general installer.

## Paragon application result and exact local fix

The separately licensed **Paragon NTFS for Mac 18.0.64** and **extFS for Mac 15.0.30** applications both opened. The owner confirmed normal use of their windows; the screenshot shows Windows mounted in the NTFS app and Ubuntu mounted in the extFS app. The earlier [two-driver AuxKC](DECEMBER-9-FILESYSTEMS.md#exact-change-sequence) had already mounted both data volumes and supported small two-way file copies. This later step addresses the **extFS main application's GUI**, not its disk driver. The screenshot and owner confirmation do not amount to a test of every Paragon feature.

The previous XID `553329` candidate already excluded extFS `FSMenuApp` from our global Radeon VII RenderBox destination-read adapter and guarded the absent private `DMManager checkUEFIWindowsBootSupport:` selector for that menu process. Its main `FSApp` window still failed to open. The follow-up candidate made two narrowly scoped source changes:

1. Add `/Applications/extFS for Mac.app/Contents/MacOS/FSApp` to the exact executable paths for the existing selector guard. Only if the method is absent, the guard adds it to `DMManager` and reports Windows UEFI boot support as unavailable. It does not replace an Apple implementation or modify Paragon's application.
2. Add that same `FSApp` path to the RenderBox helper's process exclusions. The Radeon VII destination-read adapter continues to serve its other targeted processes.

Both changes are present in the new candidate; no separate A/B isolated their individual effects. The guarded local deploy changed only `RenderBox.framework/Versions/A/RenderBox`, its `_CodeSignature/CodeResources`, and `rbfix.dylib` in a new APFS System snapshot. XID `573426` (UUID `76169006-944A-4E98-ACFD-A384551459C0`) booted, and the postboot check matched all 1,939 registered System files. XID `553329` remained the direct fallback. No Paragon app, driver, EFI, filesystem volume or Data-volume setting was changed in this GUI step. The [two changed source files](../tools/filesystems/physical-x299-20261209/extfs-ui-20261209/README.md) extend the [published filesystem A/B source](../tools/filesystems/physical-x299-20261209/README.md); Apple and Paragon binaries are not included.

## ESP Mounter and EFI test boundary

The unmodified **[ESP Mounter 2.6.1](https://www.insanelymac.com/forum/files/file/1077-esp-mounter-ultimate-espefi-mounter/)** by **[Cyberdevs](https://www.insanelymac.com/forum/topic/361492-esp-mounter/)** ran on the physical X299. The screenshot shows mounted EFI partitions for the tested macOS, Ubuntu, Scratch, FAT32TEST and HFS+TEST disks. The owner also confirmed that **Scratch ExFAT auto-mounted after reboot**. The previously documented combined FSKit feature flags and `DAMountMethod=kext` settings were active; no ESP Mounter binary was modified. Their causal contribution to ESP mounting was **not separately A/B tested**.

Two screenshot details matter:

- The Samsung 840 EVO's 100-MB **Windows EFI** remains unmounted. A direct `diskutil mount readOnly` failed; `fsck_msdos -n` could not read the FAT. Read-only probes of selected sectors in both FAT copies returned I/O errors through both `/dev/rdisk6s1` and the corresponding whole-disk offsets on `/dev/rdisk6`. This local result does **not** establish whether the SSD, the Golden Gate/HAO storage path or another layer causes those errors. No repair or write to the Windows EFI was attempted. The separate Windows NTFS volume mounted and passed the owner's two-way file-copy test.
- FAT16TEST uses an MBR partition map and has no EFI partition to mount. Its FAT16 volume mounted and passed the file-copy test.

The two screenshots show the applications and mount state, rather than a full ESP Mounter feature test. The EFI exception does not negate the mounted data volumes or the working EFIs shown there.

## Credits and release status

Thanks to **[Cyberdevs](https://www.insanelymac.com/forum/topic/361492-esp-mounter/)** for developing and continuing to maintain [ESP Mounter](https://www.insanelymac.com/forum/files/file/1077-esp-mounter-ultimate-espefi-mounter/). [Paragon Software](https://www.paragon-software.com/) supplies the proprietary extFS and NTFS applications and drivers, separately licensed by the owner. HAO-X299 contributed the host-specific RenderBox/selector compatibility experiment, filesystem settings, A/B verification and documentation. No Cyberdevs, Paragon or Apple binary is redistributed here, and the experimental.4 EFI pre-release is unchanged.
