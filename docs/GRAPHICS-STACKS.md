# Graphics support library

The [December 23 Radeon VII ring-sync trial](DECEMBER-23-RINGSYNC-TRIAL.md)
is an additional physical X299 snapshot above the unchanged scoped
RenderBox fix. It substantially reduced visible flicker but did not remove
the Spotlight trigger. The [Graphics Stacks build and post-install guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-RINGSYNC-TRIAL.md)
records the exact local source, hash checks and snapshot procedure. Its
separate RX 6800 XT variant remains an offline candidate.

**Significant Intel HD/UHD and RenderBox ring-sync advance:** all six
documented Intel graphics families and four AMD families now have
independently rebuilt, strictly signed offline trial overlays. The Intel
and Polaris variants use the scoped RenderBox helper as their carrier to
solve the Metal-driver header-space limit. The [cross-family build and
snapshot guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md)
records exact inputs, per-file hashes, first-install and update routes, and
the physical test gates. None of those ten family variants has yet been
installed or hardware-tested; the Radeon VII physical result above is a
separate, more specific branch.

[HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks) is a separate public repository for **graphics-specific** HAO work. HAO-X299 remains the tested whole-system recipe for the ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII and Golden Gate `26B131`. The graphics repository now also hosts dogansan's [Z790 / RX 6800 XT installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md), [post-boot results](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/POST-BOOT.md), [physical RenderBox stages](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md) and a [pinned KDK PCI-binding audit with optional Navi 21 trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-KERNEL-PCI-BINDING.md). These complement the [X299 build](BUILD.md); each board needs its own EFI, GPU inputs and physical checks.

## What is there now

| Entry | Contents | HAO Golden Gate evidence |
| --- | --- | --- |
| Polaris `67df`/`67ef`/`67ff`/`67e3`: selected RX 560/570/580 | [Tahoe Bronze/X4000 five-bundle userspace, HAO role and RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/POLARIS.md) | Offline package/role built and checked; no board-specific image or physical GPU result. |
| RX Vega 56/64 (`1002:687f`, Vega 10) | [Tahoe X5000 five-bundle userspace, HAO role and RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/VEGA10.md) | Offline package/role built and checked; no board-specific image or physical GPU result. Radeon VII is Vega 20. |
| Radeon VII / Vega 20 | [Two HAO x86_64 helper binaries, source, hashes and an offline build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/tree/main/drivers/radeon-vii-26b131). Use the [X299 overlay builders](../tools/renderbox/README.md) and locally obtained matching Apple inputs for the full system. | Physical X299/Radeon VII result for the specified `26B131` build. The helper package is not a complete graphics driver or an installer. |
| RX 5700 and other donor-only cards | [Apple donor porting briefs](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/APPLE-DONOR.md) | Donor inventory is not a HAO graphics stack or a physical result. |
| Navi 23 `1002:73ff`: RX 6600/6600 XT | [Tahoe X6000 donor, offline userspace and RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI23.md) | Offline five-bundle userspace build and guarded RenderBox source staging passed. No HAO image, EFI or physical GPU result. Other Navi 23 IDs are outside this candidate. |
| RX 6800 XT / Navi 21 on Z790 | [Current build and installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md), [Navi 21 stack record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21.md), [post-boot results](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/POST-BOOT.md), [RenderBox stages](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md), [scoped snapshot evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-scoped-renderbox-physical-20261221.json), [shared MPSGraph physical result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-shared-mpsgraph-physical-20261220.json) and [later qualification](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-qualification-20261219.md). The five-bundle userspace candidate was integrated in the `navi21-2` image. | **Contributor-reported physical GPU results:** DisplayPort desktop and scoped RenderBox boot with widgets, live Clock/Calendar icons, iWork and System Settings in the initial check; shared MPSGraph output reproduced 11/11, Metal render/compute readback and Geekbench 7 Metal all 11 workloads; OpenCL compile/readback and Geekbench; accelerated OpenGL contexts; H.264/HEVC hardware probe frames. Licensed NTFS/extFS volumes mounted. Glass hover/modal flicker remains with Reduce Transparency off; scoped long-uptime testing is open. |
| Shared Navi 21 candidate: RX 6800/6800 XT/6900 XT/6950 XT | [Shared PCI-guarded RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21-SHARED-RENDERBOX.md) and [offline PCI-binding trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-KERNEL-PCI-BINDING.md) | Donor `73bf` already matches; optional source edits for `73af`/`73a5` passed copied-kext signing checks. The shared source has no physical result on other cards. A final BootKC, board EFI, physical display and RenderBox tests remain open for those IDs. The RX 6800 XT result above applies to dogansan's specific card and board. |
| RX 7000 including RX 7700 XT/7800 XT, RX 9060/9070 | [Independent upstream source references](https://github.com/kgp-macPro/HAO-Graphics-Stacks#readme) with per-family porting briefs | Experimental upstream research; no HAO Golden Gate hardware result for these cards. |
| Intel HD 5500 / Broadwell | [Independent Broadwell family candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/BROADWELL.md), [historical external boot report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#historical-community-boot-reports) | Candidate built offline; no physical acceleration test. The separate community report used generic software graphics. |
| Intel HD 630 / Kaby Lake | [Independent Kaby/Coffee/Comet candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/KABY-COFFEE-COMET.md), [historical external desktop report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#historical-community-boot-reports) | Candidate built offline; no exact-package physical test. The external report shows a visible desktop, without Metal readback. |

Apple driver, framework and firmware files are **not** distributed by either repository. Owners obtain matching Apple inputs locally. The graphics repository's MIT licence applies to its original material; linked upstream projects retain their own licences and notices. [Credits and provenance](https://github.com/kgp-macPro/HAO-Graphics-Stacks#credits).

## How a card becomes supported

1. Select the [card-family brief](https://github.com/kgp-macPro/HAO-Graphics-Stacks#the-simple-path-for-a-tester) and verify your exact GPU PCI ID, macOS build and upstream source revision. A model name or an upstream driver release alone is not an HAO result.
2. Develop on a recoverable test installation using the appropriate HAO system profile, your own EFI and matching Apple inputs. The published [HAO-X299 build](BUILD.md) applies to the documented X299/Radeon VII configuration; adapt and validate another board or card separately.
3. Submit a [graphics PR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CONTRIBUTING.md) for one card and build with source, build instructions, component licences, checksums and a redacted physical report. Record what booted and which graphics functions actually passed. Maintainer review can then promote that exact result from candidate to community-tested.

Documentation and candidate updates can merge without a GitHub Release. A usable binary package gets its own release only after a physical result and component licence review, as described in the [update policy](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/UPDATING.md). The existing [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4) remains an X299/Radeon VII EFI candidate; opening this library does not update that EFI or the system image.
