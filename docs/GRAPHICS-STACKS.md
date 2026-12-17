# Graphics support library

[HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks) is a separate public repository for **graphics-specific** HAO work. HAO-X299 remains the tested whole-system recipe for the ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII and Golden Gate `26B131`. The graphics repository lets other owners work on a card without treating this board's EFI, APFS image or physical test results as theirs.

## What is there now

| Entry | Contents | HAO Golden Gate evidence |
| --- | --- | --- |
| Radeon VII / Vega 20 | [Two HAO x86_64 helper binaries, source, hashes and an offline build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/tree/main/drivers/radeon-vii-26b131). Use the [X299 overlay builders](../tools/renderbox/README.md) and locally obtained matching Apple inputs for the full system. | Physical X299/Radeon VII result for the specified `26B131` build. The helper package is not a complete graphics driver or an installer. |
| RX 6800 XT / Navi 21 on Z790 | [Dogansan's Z790 first-boot source and step-by-step handoff](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/firstboot/INPUT-PRODUCTION.md). His Tahoe host reports 22 verified core inputs, with only three BootKC-dependent repair rows outstanding. A guarded, file-only bootstrap producer is published. | No Z790 HAO image, boot, display output or RX 6800 XT acceleration has been verified yet. The bootstrap image is not bootable or deployable. |
| Intel HD 630 / Kaby Lake | [litemint09's HP ProDesk HAO port and graphics record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#intel-hd-graphics-630-kaby-lake) | Contributor-reported visible Golden Gate desktop on physical hardware, using the generic HAO build workflow described in this repository. Metal render/readback and a complete graphics test remain open. |
| Intel HD 5500 / Broadwell | [litemint09's generic HAO boot record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#intel-hd-graphics-5500-broadwell) | Contributor-reported boot with severe flicker; no demonstrated hardware acceleration. |
| RX 580/590, Vega 56/64, RX 5700, RX 6600/6650, RX 6800/6900/6950 | [Apple donor porting briefs](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/APPLE-DONOR.md) | No HAO Golden Gate hardware result for these cards. |
| RX 6700/6750, RX 6400/6500, RX 7000 including RX 7700 XT/7800 XT, RX 9060/9070 | [NullMoth and RX4Darwin source references](https://github.com/kgp-macPro/HAO-Graphics-Stacks#readme) with per-family porting briefs | Experimental upstream research; no HAO Golden Gate hardware result for these cards. |

Apple driver, framework and firmware files are **not** distributed by either repository. Owners obtain matching Apple inputs locally. The graphics repository's MIT licence applies to its original material; linked upstream projects retain their own licences and notices. [Credits and provenance](https://github.com/kgp-macPro/HAO-Graphics-Stacks#credits).

## How a card becomes supported

1. Select the [card-family brief](https://github.com/kgp-macPro/HAO-Graphics-Stacks#the-simple-path-for-a-tester) and verify your exact GPU PCI ID, macOS build and upstream source revision. A model name or an upstream driver release alone is not an HAO result.
2. Develop on a recoverable test installation using the appropriate HAO system profile, your own EFI and matching Apple inputs. The published [HAO-X299 build](BUILD.md) applies to the documented X299/Radeon VII configuration; adapt and validate another board or card separately.
3. Submit a [graphics PR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CONTRIBUTING.md) for one card and build with source, build instructions, component licences, checksums and a redacted physical report. Record what booted and which graphics functions actually passed. Maintainer review can then promote that exact result from candidate to community-tested.

Documentation and candidate updates can merge without a GitHub Release. A usable binary package gets its own release only after a physical result and component licence review, as described in the [update policy](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/UPDATING.md). The existing [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4) remains an X299/Radeon VII EFI candidate; opening this library does not update that EFI or the system image.
