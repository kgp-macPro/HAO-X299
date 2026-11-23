# HAO-X299 v0.1.0-experimental.1

This experimental source and evidence release adapts **HAO by lythka and the HAO contributors** to the ASUS WS X299 Sage/10G. HAO provides the build and boot pipeline and runtime. The X299 changes add the board profile, EFI staging, Intel build and linker diagnostics, Tahoe Vega 20 donor selection, and a Radeon VII Metal readback test. HAO maintainers are welcome to review and incorporate the applicable changes. [HAO Patcher](https://github.com/lythka/hao-patcher) · [HAO Runtime](https://github.com/lythka/hao-runtime)

The X299 built macOS 27.2.1 Golden Gate (`26B131`) in Intel Tahoe Recovery under QEMU/HVF. The image reached the desktop on a dedicated 970 PRO on the same machine with an Intel Core i9-7980XE and a Radeon VII.

## Host results

- About This Hack reports **Metal 3** on the Radeon VII. The separate Metal test returned all **256 rendered pixels and 64 compute values** correctly.
- Intel X550 Ethernet reached a 10GBASE-T link and passed an HTTPS test. Bluetooth settings showed the Magic Keyboard and Magic Mouse connected.
- Sleep and wake worked on the physical X299.
- FileVault was off after setup in both the VM and the physical test. The [VM evidence gallery](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.1/screenshots/README.md#intel-build-and-installation-in-qemu) records assembly, the Setup Assistant opt-out and the desktop after restart.

## Current limitations

Finder became unresponsive when a window opened. Safari’s toolbar and the Dock flickered, and icon placeholders appeared on hardware and in the Standard VGA VM. The tested DMGs mounted, and their graphical installation flows immediately became unresponsive. System Information, About This Mac and Apple Account sign-in failed. Geekbench 7’s Metal test aborted. Wi-Fi driver binding was absent on the BCM943602CDP. Hardware video decoding remains unverified.

## Assets

- `HAO-X299-0.1.0-experimental.1.tar.gz` contains the X299 source changes, local build and diagnostic scripts, pinned-input instructions, a sanitised EFI template, screenshots and selected test evidence.
- `HAO-X299-0.1.0-experimental.1.tar.gz.sha256` records the checksum of that exact archive.

Apple installers, system images, KDKs, donor kexts and plug-ins, and caches are local build inputs. The EFI template requires local components and binding to the linked BootKC. The hardware report covers one experimental configuration. The [build guide](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.1/docs/BUILD.md) describes the local input and EFI binding steps.
