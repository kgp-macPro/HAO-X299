# Source and credits

| Category | Origin and scope |
| --- | --- |
| Unchanged upstream sources | HAO Patcher and Runtime by lythka and contributors, pinned in the [build notes](BUILD.md). These provide the recipe engine, Intel collection and binder machinery, recovery workflow and translation runtime code. |
| Unchanged inputs | OpenCore 1.0.5, Lilu 1.7.2, CryptexFixup 1.0.5 and reference OpenCore components from their original releases. Applicable HAO locks pin the downloaded OCLP source, PatcherSupportPkg, Python wheels and donor inputs. Apple supplies Golden Gate, Tahoe, the matching KDK and local SDK. |
| Compiled locally from upstream | QEMU 11.1.3, the Runtime payload, HaoExec, IntelCommpage, the CodeID carrier, display-state shim, WindowServer filter and CoreSpotlight adapter. The local build and canonical hashes are compared in the [variant ledger](../evidence/input-variants.json). |
| X299-specific contributions | The target/profile and local lock rows, EFI staging and verification, APFS/AVX2 boot diagnosis, kext ownership matrix, Vega 20 donor inventory, VM setup evidence, and the Radeon VII Metal render/compute readback tool. |
| Binary-bound local output | The assembly generates its kernel collections and HAO's symbol-bound patches for the actual output. The EFI config fingerprints for this image differ from the public template after sanitisation. |
| Comparison project | StefanAlMare's GoldenGate-MBP91 was reviewed at `6b70fde2cb79e882904af43c1aa2ec983ed51a05`. A separate VM comparison ended at the media-attachment stage. The X299 assembly, config and source kit use the existing HAO-based path. The MBP91 results cover its HD 4000, Kepler and GMUX hardware. |

Credits to **lythka and HAO contributors**, the **Acidanthera** OpenCorePkg, Lilu, VirtualSMC, WhateverGreen, RestrictEvents and CryptexFixup contributors, the **Dortania/OpenCore Legacy Patcher** and PatcherSupportPkg contributors, **QEMU**, **TianoCore/OVMF**, Apple’s **XNU and toolchain** contributors, and the maintainers of the third-party dependencies listed by HAO. Thanks to **KGP** for the hardware, reference EFI and tests, and **Codex** and **ChatGPT** for engineering and documentation assistance. [HAO notices](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/NOTICE.md)

The HAO code in the source patch retains its original MIT license and notice. Build inputs and third-party code retain their own terms. This kit carries no Apple system image, installer, donor binary or dyld shared cache.

Commit trailer for substantive Codex contributions:

```text
Co-authored-by: Codex <noreply@openai.com>
```

The reference EFI activates CpuTscSync and RTCMemoryFixup, IntelLucy for the Intel X550, a board-specific USBMap, and board-specific AGPMEnabler, X299SageSATA, ASMedia and LGUltraWide profiles. RadeonBoost was disabled in the confirmed desktop baseline. These are local-input dependencies; their bundle names and filters are in the EFI inventory. Board-local archive provenance varies. Preserve the original notices when supplying your own builds. Credits extend to these maintainers and the USBMap tooling, and to CPython, LLVM and the supporting projects pinned by HAO.
