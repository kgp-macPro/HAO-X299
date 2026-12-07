# Moving from experimental.3 toward experimental.4

**Current answer (December 7, 2026): there is no supported in-place
experimental.3 → experimental.4 merge command.** The
[experimental.3 release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.3)
is a source kit with a sanitised EFI template. The
[experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4)
adds an X299-specific, credential-free **EFI candidate**, a verification
receipt and the current results. It does not contain a complete System/Data
installer or all of the locally reconstructed Apple-derived graphics and video
components. The exact combined .4 EFI archive passed static checks but has
not had its own physical boot regression. Our observed desktop results came
from a separately tested physical EFI and System snapshot.

This distinction matters if an experimental.3 installation already holds
files, applications and accounts: do not overwrite that disk with a HAO
assembly image, copy the .4 EFI over the existing EFI, or mix System and Data
files from the two builds. The [data-preserving update design question](https://github.com/lythka/hao-patcher/issues/102)
is still open upstream. An APFS System snapshot alone is not a backup of an
entire disk or its Data volume.

## Identify what you want to carry forward

| Existing material | How to handle it |
| --- | --- |
| Personal documents, accounts and app data on the Data volume | Keep the original installation untouched and make a separately verified backup. After a new target boots, transfer selected data from the old disk or backup. |
| Your own changes to the experimental.3 source kit | Compare the `.3` and `.4` Git tags and review each local change. Port only changes that still apply to your target; keep generated output separate. |
| System snapshot, Preboot, kernel collections and build-specific runtime | Treat them as one build-bound set. Reassemble and validate against the chosen Golden Gate build; do not combine files from different builds or copy the X299 snapshot to another machine. |
| OpenCore EFI | Preserve your working EFI. Build a target-specific candidate using your own ACPI, USB map, device properties, kexts and SMBIOS identity; regenerate patches bound to the resulting BootKC and validate it. |
| Radeon VII RenderBox, shader and video-acceleration components | The physical X299 results do not establish compatibility with another GPU. Apple-derived binaries are not shipped in the public release; reproduce only applicable corrections from your own matching inputs. On our Radeon VII, omit Liberator Beta 8's separate RenderBox shader variant for now: it did not fix flicker and was associated with system-wide lag, including Internet use and System Settings, plus an overnight WindowServer crash. Restoring the original library brought responsiveness back in our initial A/B test; longer stability observation is underway. |

For source changes, the public tags can be compared without changing either
installation:

```sh
git diff --stat v0.1.0-experimental.3 v0.1.0-experimental.4
git diff --name-status v0.1.0-experimental.3 v0.1.0-experimental.4
```

Those commands describe repository changes, **not** a ready-to-apply OS or
EFI upgrade. Keep your modified experimental.3 tree as a separate copy while
reviewing the diff.

## Practical route while the in-place procedure is unfinished

1. Keep the existing experimental.3 disk bootable. Make a backup of its Data
   volume and a separate copy of its **private** EFI. Verify that the backup
   can be read before writing to any target disk. Keep SMBIOS values and
   account data out of public logs or screenshots.
2. Record your machine model, CPU, GPU, Wi-Fi/audio devices, current Golden
   Gate build and the locally generated BootKC/EFI relationship. Select a
   *different* disk or disk image for the new build. The
   [X299 build guide](BUILD.md) and [first-boot checks](FIRST-BOOT.md) describe
   our tested 26B131 target and validation boundaries.
3. Build and validate a configuration for **your own hardware** on the new
   target. Regenerate BootKC-bound OpenCore patches and local runtime/graphics
   inputs. Do not boot the published ASUS WS X299 Sage/10G EFI on an HP ZBook
   or assume that a Radeon VII RenderBox result applies to its GPU. The full
   public .4 System/Data assembly recipe is still incomplete, so the public
   files cannot yet reproduce our exact .4 physical desktop by themselves.
4. Only after the new installation boots and its storage and graphics are
   checked, transfer selected accounts, documents and compatible applications
   from the old installation or backup. Apple's
   [Migration Assistant guide](https://support.apple.com/guide/mac-help/transfer-information-mac-computer-device-mh27921/mac)
   describes migration from another startup disk or Time Machine backup and
   notes that some applications may not transfer or work. Migration into this
   experimental HAO-built Golden Gate setup has **not** been qualified by our
   project; keep the original disk and backup available until the result is
   checked.
5. Test the new target's login, Finder, GPU acceleration, input devices,
   network, audio and essential apps before selecting it as your regular
   boot. If it fails, boot the unchanged experimental.3 disk. Do not treat
   our X299 APFS snapshot IDs as rollback points on another machine.

If the goal is to **keep the same Data volume in place**, wait for a tested
data-preserving HAO procedure. We are discussing the necessary System,
Preboot, kernel-collection and EFI replacement rules in
[upstream issue #102](https://github.com/lythka/hao-patcher/issues/102). We
will document a reproducible procedure once it has been tested on disposable
images and a recoverable physical target.

For help with an individual build, share the machine model, CPU/GPU, Golden
Gate build, whether “many files” means user data or locally modified build
sources, and which disk is available as an untouched fallback. Do **not**
publish serial numbers, MLB, ROM, account data or a private EFI.
