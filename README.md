# macOS 27 Golden Gate on Intel X299 with HAO

**This project is built on HAO by lythka and the HAO contributors.** HAO provides the Golden Gate image assembly pipeline, the Intel boot and recovery workflow, the kernel-collection tools, the OpenCore patch binder and the runtime. This repository documents our X299 adaptation and the results of running it on physical hardware. [HAO Patcher](https://github.com/lythka/hao-patcher) · [HAO Runtime](https://github.com/lythka/hao-runtime)

Using HAO, we built macOS 27.2.1 Golden Gate (`26B131`) entirely on an ASUS WS X299 Sage/10G in Intel Tahoe Recovery under QEMU/HVF. The resulting image reached the desktop on a dedicated Samsung 970 PRO with an Intel Core i9-7980XE and a Radeon VII. The build is experimental and has known desktop and application failures.

![About This Hack on the physical X299 displays Golden Gate 27.2.1 and Radeon VII Metal 3](screenshots/images/physical-x299/about-this-hack-metal-3.png)

*Physical X299 desktop. About This Hack (Glass) reports an AMD Radeon VII with 16 GB and Metal 3. The render and compute test below ran separately on the same Radeon VII.*

## What comes from HAO and what we added

The tested upstream pins are HAO Patcher [`b3367205`](https://github.com/lythka/hao-patcher/commit/b3367205d7244fb4289a186cb487fea3f3a40235) and HAO Runtime [`5a7d3fc4`](https://github.com/lythka/hao-runtime/commit/5a7d3fc49758f1555042a5a6f0fb6523a56b124b). HAO supplies the assembly stages, input and donor mechanisms, runtime and compatibility shim sources, and BootKC-dependent patch generation. The X299 build runs those components with a local recipe, an Intel-built runtime payload and board-specific inputs.

| X299 contribution | What we implemented or verified |
| --- | --- |
| X299 target and OpenCore integration | Added the X299 target, assembly recipe, patch set and profile for `26B131` with Tahoe `25G342` donors. Added a checked `x299_reference` EFI source for the board’s `MacPro7,1` configuration and a staging path that records the EFI inputs. HAO’s binder generates the final patches against the BootKC from each build. |
| Intel build and kext linking | Ran the complete HAO assembly in Intel Tahoe Recovery on the X299. Isolated the kernel-only link to the staged kext files’ ownership. Added a diagnostic probe for that condition and verified that correcting the files to `root:wheel` allowed Tahoe’s `kmutil` to link both collections. |
| Build-tool fixes | Updated staging to handle paths with spaces and respect `TMPDIR`. Added a fallback for CoreWiFi and IO80211 inspection when the Intel host tools cannot name an ARM Mach-O subtype in `26B131`. It selects the slice by numeric CPU type and subtype. WLAN device support is a separate issue. |
| Local HAO runtime inputs | Built and recorded the payload and shim variants from pinned HAO sources after the packaged runtime asset returned HTTP 404 during the build. The tested variant lacks the external interface units, prebuilt ABI thunks and Swift async provider. |
| Radeon VII support and evidence | Selected the Tahoe Vega 20 kexts and the Radeon Metal plug-in with its userspace dependencies. Verified seven Vega 20 providers in the collections and wrote a Metal test that reads back rendered pixels and compute results from the physical Radeon VII. |
| Boot and installation verification | Diagnosed APFS discovery and AVX2 Cryptex startup on the test image. The working candidate used the Tahoe APFS EFI driver and HAO’s AVX2 option. Verified VM setup, FileVault status, and readback of the image deployed to the 970 PRO. |

### Contributions back to HAO

HAO maintainers are welcome to review, adapt or incorporate these changes. The first candidates for upstream review are the staging fixes for paths with spaces, the Mach-O slice inspection fallback, and a staged-kext ownership check before linking. The X299 EFI, Vega 20 donor selection and Radeon VII readback are available as a tested hardware case.

## Physical hardware results

| Check | Result |
| --- | --- |
| Boot and desktop | Golden Gate `26B131`, Darwin `27.2.0 x86_64`, and a local desktop on the 970 PRO. The successful baseline used OpenCore 1.0.5 with `MacPro7,1`, WhateverGreen disabled and RadeonBoost disabled. An earlier start reached a black screen. |
| Radeon VII | Physical output to the LG HDR 5K display. The AMD Vega 20 driver and accelerator were present. About This Hack reports Metal 3. GPU render and compute readbacks passed. Hackintool reported a VDA decoder failure. |
| Ethernet | IntelLucy bound both X550-AT2 ports. The connected `en0` port reported 10GBASE-T and completed an HTTPS request with successful TLS verification. |
| Bluetooth | Magic Keyboard and Magic Mouse showed as connected in Bluetooth settings. |
| Audio | USB Audio and LG display audio via HDAU were listed as outputs. Playback and onboard analog audio remain unverified. |
| Sleep and wake | Sleep and wake worked in the physical X299 test. |
| FileVault | The post-setup desktop run reported FileVault off. APFS reported no encryption or migration on System or Data. |
| Wi-Fi | The BCM943602CDP (`14e4:43ba`) appeared on PCI. WLAN driver binding and Wi-Fi connectivity were absent. |

```text
PASS Radeon VII PCI 1002:66af: 256 RGBA pixels and 64 compute words matched CPU expectations
```

[Hardware screenshot gallery](screenshots/README.md) · [Metal readback excerpt](evidence/physical-x299-metal-readback.txt) · [Physical FileVault record](evidence/physical-x299-filevault.json)

### Known issues

- Finder became unresponsive when a window was opened during the live test.
- Safari’s toolbar and the Dock flickered intermittently. Empty icon placeholders were visible on hardware and in the Standard VGA VM.
- The tested DMGs mounted. Their graphical installation flows immediately became unresponsive when dragging About This Hack to Applications or launching Install ChatGPT from the mounted image. About This Hack later ran from an extracted app bundle.
- Apple’s **System Information** and **About This Mac** failed to open. A direct launch of System Information returned exit 126 and a HAO code-signature page hash error. The installed file at snapshot XID 1382 matched the build manifest. Both ARM slices passed the static CodeDirectory check for the reported slice-relative offset `0x28000`. The runtime cause remains open.
- Apple Account sign-in failed.
- Geekbench 7’s Metal test aborted. Hardware video decoding and repeatable display startup still need validation.

## How the image was built

1. Stage the pinned Golden Gate `26B131` and Intel Tahoe `25G342` inputs, including the Tahoe KDK, Vega 20 kexts and Radeon Metal plug-in.
2. Boot Intel Tahoe Recovery in QEMU/HVF on the X299. Build the HAO runtime locally and assemble a virtual GPT/APFS image. Set the staged kext files to `root:wheel` so Tahoe's `kmutil` picks them up when linking BootKC and SystemKC.
3. Bind the X299 EFI to that build's BootKC. The tested boot path used the Tahoe APFS driver and HAO's AVX2 Cryptex setting. Boot the completed image in a separate Standard VGA guest, complete offline setup and verify FileVault status after restart.
4. Deploy the verified image to a dedicated Samsung 970 PRO, check the complete readback and GPT/APFS layout, then test the physical Radeon VII and devices. The published package supplies sources, a configuration template and evidence. Build and bind the EFI to your own output before testing. The physical deployment procedure writes a whole test disk.

[Intel build instructions](docs/BUILD.md) · [First hardware boot](docs/FIRST-BOOT.md) · [VM evidence and screenshots](screenshots/README.md#intel-build-and-installation-in-qemu)

## Contributors

- **KGP ([kgp-macPro](https://github.com/kgp-macPro))** led the X299 project, defined the build and test scope, supplied the system and reference EFI, and performed the physical hardware tests.
- **Codex** implemented the X299 build and verification work with KGP, including the recipe and EFI support, Intel build diagnostics, Vega 20 donor verification, VM and hardware test tooling, and release preparation.
- **ChatGPT** helped interpret results and prepare the technical documentation.

## Upstream Credits

- **lythka and the HAO contributors** for HAO Patcher and HAO Runtime, the foundation of this project. The HAO source patch retains its [MIT license](patches/HAO-Patcher.LICENSE) and [upstream notices](LICENSES/HAO-Patcher.NOTICE.md). [HAO Patcher](https://github.com/lythka/hao-patcher) · [HAO Runtime](https://github.com/lythka/hao-runtime)
- **Acidanthera** for OpenCore, Lilu, CryptexFixup and related tooling, **Dortania** for OpenCore Legacy Patcher and PatcherSupportPkg, and the **IntelLucy** maintainers for the X550 Ethernet driver. [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) · [OpenCore Legacy Patcher](https://github.com/dortania/OpenCore-Legacy-Patcher)
- **QEMU**, **TianoCore/OVMF**, and **Apple** for the virtualization, firmware, system and toolchain components used locally.
- **Alexander Skula (2009-Nissan-Cube), perez987 (miliuco) and the About This Hack contributors** for the app shown in the physical screenshot. [About This Hack](https://github.com/perez987/About-This-Hack)

StefanAlMare’s **GoldenGate-MBP91** was reviewed as an independent hardware reference. [Comparison at the reviewed revision](https://github.com/StefanAlMare/GoldenGate-MBP91/tree/6b70fde2cb79e882904af43c1aa2ec983ed51a05)
