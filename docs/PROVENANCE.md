# Source and credits

| Category | Origin and scope |
| --- | --- |
| Unchanged upstream sources | HAO Patcher and Runtime by lythka and contributors, pinned in the [build notes](BUILD.md). These provide the recipe engine, Intel collection and binder machinery, recovery workflow and translation runtime code. |
| Unchanged inputs | OpenCore 1.0.5, Lilu 1.7.2, CryptexFixup 1.0.5 and reference OpenCore components from their original releases. Applicable HAO locks pin the downloaded OCLP source, PatcherSupportPkg, Python wheels and donor inputs. Apple supplies Golden Gate, Tahoe, the matching KDK and local SDK. |
| Compiled locally from upstream | QEMU 11.1.3, the Runtime payload, HaoExec, IntelCommpage, the CodeID carrier, display-state shim, WindowServer filter and CoreSpotlight adapter. The local build and canonical hashes are compared in the [variant ledger](../evidence/input-variants.json). |
| X299-specific contributions | The target/profile and local lock rows, EFI staging and verification, APFS/AVX2 boot diagnosis, kext ownership matrix, Vega 20 donor inventory, VM setup evidence, and the Radeon VII Metal render/compute readback tool. |
| Binary-bound local output | The assembly generates its kernel collections and HAO's symbol-bound patches for the actual output. The EFI config fingerprints for this image differ from the public template after sanitisation. |
| Desktop and APFS adaptations | [StefanAlMare's GoldenGate-MBP91](https://github.com/StefanAlMare/GoldenGate-MBP91/tree/551b6c20184b103486b51aa9af90e77a1c874e7e) provided the tested Tahoe `25G422` Finder/IconServices agent reference, the Dock and Option-key SkyLight work, the Foundation `DateComponents` unit, and the compressed APFS hardlink fix. X299 reproduced the desktop units and ported and tested the APFS change in the HAO live-patch tool. Apple components are obtained locally and adapted on the build host. |
| X299 desktop additions | We traced transparent icon rendering on Radeon VII to a RenderBox blend pass. The X299 adapter preserves the native Golden Gate blend shader and uses a separate destination texture copy. The per-user IconServices and Dock cache recovery was tested in the main hardware account. |
| System information app | [About This Hack](https://github.com/perez987/About-This-Hack) is an upstream application credited to Alexander Skula (2009-Nissan-Cube), perez987 (miliuco) and its contributors. The Golden Gate Network reporting shown in the [December 1 Breaking News entry](../README.md#december-1-2026--about-this-hack-adds-network-reporting-on-golden-gate) is credited to miliuco. |
| X299 Radeon OpenGL and OpenCL | The [local builder](../tools/radeon-opencl/README.md) adapts the Radeon plug-in used by the 26B131 X299 assembly and restores the 25G342 AMD compiler path. The [HAO cache extractor at the pinned revision](https://github.com/lythka/hao-patcher/tree/b3367205d7244fb4289a186cb487fea3f3a40235/tools/cache-dylib) provides the two 3425AMD libraries from a local Apple cache. |
| X299 Radeon Metal | The [MPSGraph helper and builder](../tools/mpsgraph-heap/README.md) are X299 additions. The driver loaded the helper on 26B131 with the qualified Radeon VII. Apple supplies the original Radeon and MPSGraph binaries used locally. |
| Optional comparison EFI | RadeonBoost 1.3 is a third-party local input credited to CMMChris (ChinaMobileMag). The [comparison](../efi/README.md#optional-radeonboost-comparison) changes its enable flag in the sanitised template. |
| Onboard audio | [SimpleHDA](https://github.com/laobamac/SimpleHDA) by laobamac. SimpleHDA 1.0.2 was tested with Lilu and AppleALC on the X299 ALC S1220A, including an audible optical S/PDIF test. |
| Onboard Ethernet | [IntelLucy](https://github.com/Mieze/IntelLucy) by Mieze (Laura Müller) drives the board's two Intel X550-AT2 ports. The connected `en0` port reported 10GBASE-T and passed an HTTPS request with TLS verification. The driver remains an upstream input, not an X299 driver modification. |

| Wireless test dependency | [SimpleBCM](https://github.com/laobamac/SimpleBCM) by laobamac. The X299 Wi-Fi result is from a local 1.2.1 DEBUG profile bound to the tested `26B131` BootKC. Driver development stays with SimpleBCM. The local DEBUG kext and Apple driver binaries are build inputs. |

Credits to **lythka and HAO contributors**, the **Acidanthera** OpenCorePkg, Lilu, VirtualSMC, WhateverGreen, RestrictEvents and CryptexFixup contributors, the **Dortania/OpenCore Legacy Patcher** and PatcherSupportPkg contributors, **QEMU**, **TianoCore/OVMF**, Apple’s **XNU and toolchain** contributors, and the maintainers of the third-party dependencies listed by HAO. Thanks to **KGP** for the hardware, reference EFI and tests, and **Codex** and **ChatGPT** for engineering and documentation assistance. [HAO notices](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/NOTICE.md)

The HAO code in the source patch retains its original MIT license and notice. Build inputs and third-party code retain their own terms. This kit carries no Apple system image, installer, donor binary or dyld shared cache.

Commit trailer for substantive Codex contributions:

```text
Co-authored-by: Codex <noreply@openai.com>
```

The reference EFI activates CpuTscSync and RTCMemoryFixup, IntelLucy for the Intel X550, a board-specific USBMap, and board-specific AGPMEnabler, X299SageSATA, ASMedia and LGUltraWide profiles. RadeonBoost was disabled in the confirmed desktop baseline. These are local-input dependencies; their bundle names and filters are in the EFI inventory. Board-local archive provenance varies. Preserve the original notices when supplying your own builds. Credits extend to these maintainers and the USBMap tooling, and to CPython, LLVM and the supporting projects pinned by HAO.
