# Graphics support library

**Already running HAO with an Intel iGPU?** Use the central
[existing-installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-EXISTING-HAO.md)
before choosing a fresh-image route. The read-only HD 630/HD 5500 inventory,
family-specific continuation and final Scoped RenderBox/Full-Sync selection
are maintained there; no instructions or helper scripts are duplicated here.

**Separate Runtime user report:** [galisrule reports improved RX 6900 XT /
Z370 desktop responsiveness](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/GALISRULE-RUNTIME-PERFORMANCE.md)
after a newer unpatched Runtime trial with the graphics stack retained.
Measurements and open questions are recorded centrally; the daily X299,
Continuity adaptations and reference packages are unchanged.

**December 29 — our first user-reported successful Ryzen desktop build:**
[artefvck reports Navi 23 and Picasso boots on Ryzen 5 3400G](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md)
after a Zen+-related AvatarKit/VFX workaround. Thank you for the result and
screenshot. **The CPU patch is unreviewed and post-installation is OPEN.**
This is a contributor milestone, not an X299 rerun, completed graphics
qualification or a new maintained Picasso package.

**December 28 overview:** the [current AMD/Intel candidate summary and hardware-tester call](../README.md#december-28-2026--amd-and-intel-graphics-overview--hardware-testers-welcome)
now includes RDNA3/RDNA4, all documented Xe-LP/UHD 770 IDs and the exact Core Ultra
8086:7d67 candidate. The [central card/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks#graphics-cards-and-test-status)
and family guides remain authoritative for current mappings and qualification;
the dated entries below preserve their individual test scopes.

**Navi 23 follow-up user report:** [bliss95 reports a flicker-free desktop
on ASUS B360 / Core i5-8400 / RX 6600 XT / `26B131`](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md),
with Scoped RenderBox and his external `amd_onequeue` / guarded MPSGraph
variant, transparent Liquid Glass and stable sleep/wake. His follow-up
supplies 11 Metal / 7 RenderBox hashes and activation/dependency output.
The complete compiler hash and eight common Metal stock/resource hashes
match; this is a contributor report of a different local helper layout,
not an identical generic Full-Sync artifact. References and Full-Sync code
are unchanged. HDR and extended stability remain open. The separate Ryzen
issue now has the user-reported boot milestone above, with its own unreviewed
CPU workaround and open post-installation. Thank you for the detailed follow-up.

**Experimental Iris Xe 9a49:** the [central implementation/build guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/IRIS-XE-9A49-BUILD.md)
covers its kernel, GPU, scoped RenderBox and Full-Sync source candidate.
Offline builds and exact-UUID linking pass; physical Xe/Surface tests remain
open. Existing six-family Intel and AMD references are unchanged.

**Intel build maintenance:** the [reproducibility and recovery procedure](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md)
checks the exact Xcode/SDK selection and stock-role staging modes, compares
Kaby GPU/scoped RenderBox files against the unchanged references, and resumes
the offline role/full-sync build without re-extracting the installer.
Corrections are confined to new offline copies and retain strict signature
and hash checks. The reported 18-path signature-reservation variant, including
scoped RenderBox, was reproduced and recovered locally to the original hashes.
Mike's Tahoe `25G5511c` completion report now confirms all four stages,
with unchanged final role/Full-Sync hashes. New-image/KC and physical ZBook
tests remain pending; this is not a new Intel hardware result or System overlay.
[Reviewed completion record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json).

For the subsequent ZBook stage, use the
[complete public handoff](ZBOOK-UHD630-BUILD.md) and
[the two local source helpers](../tools/zbook/README.md). Identical copies
are included in Graphics Stacks. The guide covers the new role registration
and five-file scoped RenderBox/Full-Sync native snapshot, with the working
EFI and reference hashes retained. It now derives from the reviewed original
X299 assembly; the unused custom ZBook target's `provided` EFI base is unsupported.
The new image, collection/EFI binding and physical verification remain pending.

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](DECEMBER-25-NATIVE-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

For a new HAO image **or** a post-install trial, start with the
[fresh-build and existing-snapshot route map](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md).
It connects the AMD/Intel GPU roles, board BootKC/EFI checks, scoped
RenderBox and ring-sync in order, and lists the distinct starting points
for dogansan, galisrule, litemint09 and mnfesq.

The [December 23 Radeon VII ring-sync trial](DECEMBER-23-RINGSYNC-TRIAL.md)
is an additional physical X299 snapshot above the unchanged scoped
RenderBox fix. It substantially reduced visible flicker but did not remove
the Spotlight trigger. The [Graphics Stacks build and post-install guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-RINGSYNC-TRIAL.md)
records the exact local source, hash checks and snapshot procedure. Dogansan
has separately [reported a physical boot of its RX 6800 XT variant](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-ringsync-physical-26b131.json):
HDR active, Geekbench 7 Metal `132,877` and flicker still present. He has
not yet reported a same-trigger flicker comparison or installed 12/12 hashes.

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
| Navi 23 `1002:73ff`: RX 6600/6600 XT | [Tahoe X6000 donor, offline userspace and RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI23.md) | [bliss95 reports a flicker-free RX 6600 XT desktop on ASUS B360 / i5-8400 / `26B131`](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md), with scoped RenderBox and synchronization/MPSGraph activation. 11 Metal / 7 RenderBox hashes and activation supplied; reported local sync/MPSGraph variant, not an identical generic reference package. HDR/extended stability not qualified; other Navi 23 IDs remain outside this candidate. **Separate Ryzen milestone:** [artefvck reports an RX 6600 desktop boot on Ryzen 5 3400G](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md); Zen+ patch unreviewed and post-installation OPEN. |
| Ryzen Picasso APU (`1002:15d8`), contributor path only | [First Ryzen boot report and limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md) | Desktop boot user-reported alongside Navi 23. Zen+ workaround unreviewed; post-installation and driver provenance OPEN. No maintained HAO Picasso package and no extension of the Navi 23 guard. |
| RX 6800 XT / Navi 21 on Z790 | [Current build and installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md), [Navi 21 stack record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21.md), [post-boot results](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/POST-BOOT.md), [RenderBox stages](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md), [scoped snapshot evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-scoped-renderbox-physical-20261221.json), [shared MPSGraph physical result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-shared-mpsgraph-physical-20261220.json) and [later qualification](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-qualification-20261219.md). The five-bundle userspace candidate was integrated in the `navi21-2` image. | **Contributor-reported physical graphics results:** earlier DisplayPort desktop, scoped RenderBox, compute and video probes are in the linked records. **Latest December 24 full-sync SDR test:** [dogansan reports flicker-free SDR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md) with Reduce Transparency off, XID `62987`, Geekbench 7 Metal **133,000**. **HDR cursor-following black boxes remain open.** **12/12 supplied installed hashes and manifest match** the published output; native/fallback, strict-signature and active WindowServer synchronization output are supplied. Benchmark files, fresh OpenCL/RenderBox hashes and sustained stability remain separate evidence. Other cards and the generic shared carrier are not qualified by this result. |
| Shared Navi 21 candidate: RX 6800/6800 XT/6900 XT/6950 XT | [Shared PCI-guarded RenderBox source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21-SHARED-RENDERBOX.md), [compute build/snapshot route](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/NAVI21-COMPUTE-TRIAL.md) and [offline PCI-binding trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-KERNEL-PCI-BINDING.md) | Donor `73bf` already matches; optional source edits for `73af`/`73a5` passed copied-kext signing checks. Galisrule reports the exact [11-file MPSGraph output](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json) and a [separate 24-file OpenCL snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-opencl-physical-20261223.json) on an RX 6900 XT/Z370: Geekbench 7.1.0 Metal `138,665` after a pre-patch abort, OpenCL `121,447` after an earlier score of zero, and Metal again `136,904` on the combined snapshot with all 11 workloads valid. A later [exact-input ring-sync snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-ringsync-physical-26b131.json) booted and passed Metal/OpenCL tests, without a reported flicker improvement. Those are earlier post-install tests. The [later full-sync result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md) is SDR flicker-free, Metal **138,539** / OpenCL **119,209**, with 11/11 valid workloads each, retained corrected shared/status RenderBox and compute fixes. **HDR untested; sluggishness open.** A fresh image/EFI and newly rebuilt RenderBox overlay remain unqualified. The RX 6800 XT result above applies to dogansan's separate card and board. No physical `73af`/`73a5` result is claimed. |
| RDNA3 RX 7000: nine desktop PCI/revision mappings across Navi31/32/33 | [Common source/build with Scoped RenderBox and Full-Sync](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md), [model/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA3.md) | Offline checked native SDR boot-trial path; all Golden Gate hardware tests OPEN. Full modesetting, HDR, media and sleep/wake remain open. |
| Common RDNA4 RX 9070 XT/9070/9070 GRE, AI PRO R9700, RX 9060 XT | [Central source/build guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA4-FAMILY-BUILD.md), [model/PCI boundaries](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA4.md) | Offline native-kernel exact-UUID link, shared Navi 44/Navi 48 core, Scoped RenderBox and Full-Sync verified. C8 excluded. All Golden Gate hardware tests OPEN; no System-only update/rollback of Data/EFI. |
| Intel Ivy Bridge HD 4000 | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/IVY-BRIDGE.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; no exact-package BootKC, EFI or physical GPU result. Lythka's separate MBP9,2 result belongs to his upstream build. |
| Intel Haswell HD/Iris | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/HASWELL.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; target BootKC, EFI and hardware tests open. |
| Intel Broadwell HD/Iris, including HD 5500 | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/BROADWELL.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; no physical acceleration test. A [historical external report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#historical-community-boot-reports) used generic software graphics. |
| Intel Skylake HD/Iris | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/SKYLAKE.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; target BootKC, EFI and hardware tests open. |
| Intel Kaby/Coffee/Comet HD/UHD/Iris Plus, including HD 630 and UHD 630 | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/KABY-COFFEE-COMET.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; no exact-package physical GPU result. A [historical external report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md#historical-community-boot-reports) reached a visible HD 630 desktop without Metal readback. |
| Intel Ice Lake Iris Plus G4/G7 | [GPU/RenderBox family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/intel/ICE-LAKE.md), [ring-sync build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) | Offline role and signed RenderBox/ring-sync overlays rebuilt; target BootKC, EFI and hardware tests open. G1 excluded. |

Apple driver, framework and firmware files are **not** distributed by either repository. Owners obtain matching Apple inputs locally. The graphics repository's MIT licence applies to its original material; linked upstream projects retain their own licences and notices. [Credits and provenance](https://github.com/kgp-macPro/HAO-Graphics-Stacks#credits).

Galisrule now reports an installed corrected **`shared-navi21 / status`**
RenderBox profile and supplies its file hashes. It was retained for his
[RX 6900 XT full-sync test](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md). A newly staged
four-file overlay passed its own checks but differed in three generated files
and was **not applied**. This qualifies the retained source profile at the
reported test depth, not the current four-file rebuild or generic GPU role.

## How a card becomes supported

1. Select the [card-family brief](https://github.com/kgp-macPro/HAO-Graphics-Stacks#the-simple-path-for-a-tester) and verify your exact GPU PCI ID, macOS build and upstream source revision. A model name or an upstream driver release alone is not an HAO result.
2. Develop on a recoverable test installation using the appropriate HAO system profile, your own EFI and matching Apple inputs. The published [HAO-X299 build](BUILD.md) applies to the documented X299/Radeon VII configuration; adapt and validate another board or card separately.
3. Submit a [graphics PR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CONTRIBUTING.md) for one card and build with source, build instructions, component licences, checksums and a redacted physical report. Record what booted and which graphics functions actually passed. Maintainer review can then promote that exact result from candidate to community-tested.

Documentation and candidate updates can merge without a GitHub Release. A usable binary package gets its own release only after a physical result and component licence review, as described in the [update policy](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/UPDATING.md). The existing [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4) remains an X299/Radeon VII EFI candidate; opening this library does not update that EFI or the system image.
