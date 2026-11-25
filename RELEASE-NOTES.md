# HAO-X299 v0.1.0-experimental.2

**Finder, Dock and app icon rendering are back on the physical X299.** This follow-up to the first experimental release covers macOS Golden Gate 27.2.1 (`26B131`) on an ASUS WS X299 Sage/10G with a Core i9-7980XE, Radeon VII and dedicated Samsung 970 PRO.

HAO-X299 is based on the build, boot and Intel runtime work by **lythka and the HAO contributors**. We adapted **StefanAlMare's GoldenGate-MBP91** desktop modules and compressed-APFS-hardlink fix. X299 adds the Radeon VII RenderBox adapter, the per-user icon recovery procedure, and board-specific integration and verification. **laobamac** develops SimpleHDA and SimpleBCM, which we used for the hardware tests. [HAO Patcher](https://github.com/lythka/hao-patcher) · [GoldenGate-MBP91](https://github.com/StefanAlMare/GoldenGate-MBP91) · [SimpleHDA](https://github.com/laobamac/SimpleHDA) · [SimpleBCM](https://github.com/laobamac/SimpleBCM)

## What changed

- **Finder, Dock and icons.** The four-module desktop profile covers Finder/IconServices, Dock, Option-key handling and Foundation `DateComponents`. The Radeon VII icon workaround preserves the original blend shader and reads the destination from a separate texture. On hardware, rebuilding the affected user caches restored the Finder and Dock icons. [Desktop demonstration](https://youtu.be/PfnWvd7GKYI)
- **Desktop workflows.** The tested DMG installation flows work again, including About This Hack and the Intel ChatGPT app with Codex. Apple Account sign-in succeeded. The Brave Dock launcher works with a dedicated profile and the Aperitif helper disabled. Safari's YouTube web app also opens from the Dock.
- **Optical S/PDIF.** AppleHDA detected the Realtek ALC S1220A with SimpleHDA 1.0.2, and playback was audible on the Edifier 361S through `Digital Out`. Built-in speaker and analog Line Out entries were visible.
- **Broadcom Wi-Fi.** The build-specific SimpleBCM 1.2.1 DEBUG test joined WPA3-Personal on the BCM943602CDP with AppleVTD active. An HTTPS request bound to `en5` returned HTTP 200 with successful TLS verification. iPhone 18 Pro Personal Hotspot and MacBook Pro to X299 Screen Mirroring also worked. SimpleBCM remains a third-party driver, and this hardware result applies to the tested DEBUG profile and matching BootKC.
- **Metal regression test.** All 256 rendered pixels and 64 compute values matched the CPU reference on the combined audio and Wi-Fi hardware boot.
- **APFS live-patch tool.** The compressed-hardlink correction preserved peer contents and inode identity in local APFS testing, including a forced rollback case.

[Breaking News and hardware results](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.2/README.md#breaking-news) · [Screenshots](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.2/screenshots/README.md#november-25-hardware-follow-up)

## Known issues

- Control Center still crashes. Its icon disappears when clicked and blocks Screen Mirroring from the X299 to the MacBook Pro. System Information and the native Apple-menu About This Mac also remain open issues.
- AirDrop discovery works in both directions. File transfers failed. AirPlay video from the MacBook Pro to the X299 failed. Local Apple TV movie playback failed on the X299, leaving reverse AirPlay video untested. Continuity Camera did not list the iPhone.
- Dock and toolbar flicker and black Dock shadows were absent in the later diagnostic session. The cause, persistence and faulty live WindowServer pass remain open. Boot and display startup still need repeatability testing.
- Calendar shows its static Dock icon. Its dynamic date remains open in the live Dock. Geekbench 7's GPU Metal test aborted, and hardware video decoding remains unverified.

## Release assets

- `HAO-X299-0.1.0-experimental.2.tar.gz` contains the X299 sources, build and verification tools, updated sanitised OpenCore EFI template, documentation, screenshots and selected hardware evidence.
- `HAO-X299-0.1.0-experimental.2.tar.gz.sha256` carries the archive checksum.

Use local Golden Gate and Tahoe inputs, your own SMBIOS values and the EFI patches bound to your BootKC. The archive contains configuration and source material. Apple installers, system images, donor binaries and the SimpleBCM DEBUG kext are local inputs. [Build guide](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.2/docs/BUILD.md) · [EFI guide](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.2/efi/README.md)
