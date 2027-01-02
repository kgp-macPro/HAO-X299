# macOS 27 Golden Gate on Intel X299 with HAO

[![About This Hack on the physical X299 displays Golden Gate 27.2.1 and Radeon VII Metal 3](screenshots/images/physical-x299/about-this-hack-metal-3.png)](screenshots/images/physical-x299/about-this-hack-metal-3.png)

*Physical X299 desktop with About This Hack (Glass), Radeon VII and Metal 3.*

## About this project

**HAO-X299 documents our adaptation of [lythka’s HAO](https://github.com/lythka/hao-patcher)
for running macOS Golden Gate on an Intel X299 workstation.** The project
publishes source, pinned build inputs, build/test guides and measured physical
results so that others can reproduce the work and help extend it to their
own hardware.

Using HAO, we built and booted macOS 27.2.1 Golden Gate (`26B131`) on my ASUS WS X299 Sage/10G with an Intel Core i9-7980XE and Radeon VII. The current physical build supports AirDrop file transfers, AirPlay video and audio, and Screen Mirroring in both directions between the X299 and MacBook Pro M1, as well as Handoff, Apple Watch Unlock and wireless Continuity Camera video from an iPhone 18 Pro in QuickTime and FaceTime. AirDrop transfers with the iPhone also work in both directions. Finder, Dock, Broadcom Wi-Fi, 10GbE Ethernet, Ethernet-to-Wi-Fi Internet Sharing, Titan Ridge Thunderbolt storage and optical onboard audio work in the documented tests. The tested results, fixes and remaining limitations are documented below.

The companion [HAO Graphics Stacks library](https://github.com/kgp-macPro/HAO-Graphics-Stacks)
provides reproducible candidates for selected AMD families from Polaris/Vega
through RDNA3/RDNA4, six Intel HD/UHD/Iris families, and separate Xe-LP/UHD 770
and exact Core Ultra 8086:7d67 source routes. Each card and board retains its
own compatibility and hardware-test boundary. The
[current candidate overview and hardware-tester call](#december-28-2026--amd-and-intel-graphics-overview--hardware-testers-welcome)
links the central build guides and distinguishes offline candidates from
physical results.

**Starting a new Z790 build?** The Graphics Stacks [start-from-zero guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/START-HERE.md)
collects downloads, prerequisites, source pins and AI-assisted preparation.
Follow its board/GPU adaptation before using the Z790 build sequence;
the X299 EFI and Radeon VII recipe remain specific to this workstation.

**Full credit to [lythka](https://github.com/lythka) and the HAO contributors.** [HAO Patcher](https://github.com/lythka/hao-patcher) and [HAO Runtime](https://github.com/lythka/hao-runtime) provide the image assembly pipeline, Intel boot and recovery workflow, kernel-collection tooling, OpenCore patch binder and runtime. HAO-X299 is our experimental adaptation for this board.

[Breaking News](#breaking-news) · [Complete fix/source index](docs/FIX-SOURCE-INDEX.md) · [Tested applications](docs/APP-COMPATIBILITY.md) · [Build guide](docs/BUILD.md) · [Graphics library](https://github.com/kgp-macPro/HAO-Graphics-Stacks)

**Release boundary:** The current physical installation has advanced beyond the published [experimental.4 EFI candidate](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4). That exact EFI archive has passed static checks but has not had a physical regression boot; the later AirDrop and Apple Watch patches are public source, not a complete System/Data installation package.

**Before testing:** Read the [upgrade boundaries](docs/UPGRADING-EXPERIMENTAL-3-TO-4.md) before changing a disk. There is no supported in-place merge from experimental.3, and the .4 EFI is not a drop-in configuration for other machines. The separate Liberator Beta 8 shader variant caused lag and an overnight WindowServer crash in our physical A/B test and is excluded from the experimental.4 EFI; see the [stability record](docs/EXPERIMENTAL-4-PROGRESS.md#shader-stability-ab-on-december-7). [HAO Graphics Stacks](docs/GRAPHICS-STACKS.md) separates contributor-reported Intel desktop/boot results from candidate GPU ports without a Golden Gate hardware result.

## What we added for X299

Our starting point is [HAO Patcher](https://github.com/lythka/hao-patcher) and [HAO Runtime](https://github.com/lythka/hao-runtime) by lythka and the HAO contributors. HAO supplies the macOS 27 assembly pipeline, Intel boot/recovery workflow, kernel-collection and OpenCore patch binding, and translation runtime. We adapted that foundation to the ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII and Golden Gate 27.2.1 (`26B131`). The build ran in Intel Tahoe Recovery under QEMU/HVF on the X299 itself and booted a dedicated Samsung 970 PRO. The pinned source revisions are [HAO Patcher `b3367205`](https://github.com/lythka/hao-patcher/commit/b3367205d7244fb4289a186cb487fea3f3a40235) and [HAO Runtime `5a7d3fc4`](https://github.com/lythka/hao-runtime/commit/5a7d3fc49758f1555042a5a6f0fb6523a56b124b).

- **Board build and boot path:** We added the [X299 target and assembly recipe](patches/0001-hao-patcher-x299-local.patch), input locks and checked reference [EFI staging](efi/README.md). We selected and verified the Tahoe Vega 20 donor set, diagnosed the staged-kext ownership failure in `kmutil`, handled paths containing spaces and `TMPDIR`, and added a numeric Mach-O subtype fallback for CoreWiFi/IO80211 inspection. Final OpenCore patches must be generated against each build's own BootKC. The initial assembly used locally compiled HAO runtime inputs after the packaged runtime asset returned HTTP 404; the [build guide](docs/BUILD.md#the-missing-hao-runtime-release-asset) now records the public source archive, exact hashes, reproduction boundary and initial limitations. Subsequent targeted additions, including Control Center's matching interface and thunk files, are documented in the [physical progress record](docs/EXPERIMENTAL-4-PROGRESS.md).
- **Camera and audio permissions:** [Six app-specific TCC grants](docs/DECEMBER-26-DEVICE-PERMISSIONS.md) restored Logi Tune, OBS and Loopback/ARK on this X299 while keeping AMFI and the graphics stack unchanged. Exact executed source, a guarded public builder, the physical record and six screenshots are published. A December 27 live-use follow-up confirmed a successful telephone call and a FaceTime video call with clear video and Loopback audio, with no audible distortion reported.
- **Radeon VII and desktop:** We verified Metal render/compute readback against CPU reference values, then added build-specific MPSGraph allocation compatibility, an OpenGL subtype adjustment and an AMD OpenCL compiler overlay. We adapted StefanAlMare's Finder/IconServices, Dock, Option-key and Foundation desktop work, developed a Radeon VII RenderBox adapter and repaired the affected per-user icon caches. Later guarded HAO/RenderBox work brought Control Center, Weather, Freeform, Maps, widgets and dynamic Dock icons into the observed physical tests. We also [ported Stefan's compressed APFS hardlink fix](patches/0002-hao-livepatch-compressed-hardlinks.patch) into HAO's live-patch tool and verified an interrupted patch with rollback.
- **December 16 UI responsiveness:** Two recoverable physical A/B snapshots disabled an experimental WindowServer queue hook and excluded System Settings UI hosts from the global Radeon VII RenderBox adapter. The Dock background stayed normal in the first Handoff test. On the final snapshot, System Settings and About This Hack remained responsive after more than four hours, including a period with Brave running. [Exact source, hashes, snapshot sequence and test limits](docs/DECEMBER-16-UI-RESPONSIVENESS.md). This later System snapshot is not in the experimental.4 EFI release.
- **Devices and Continuity:** We diagnosed and published a build-specific [IOUSBHostFamily method-count patch](docs/DECEMBER-10-USB-HOST-BUFFER.md) that enabled the HyperX QuadCast 2 microphone and Logitech MX Brio microphone/camera. Two separate [HAO runtime ABI corrections](patches/0003-hao-runtime-airdrop-26B131.patch) restored Finder Share and outgoing AirDrop; incoming and outgoing transfers then completed with the iPhone 18 Pro and MacBook Pro M1. The corrected runtime also enabled two-way AirPlay movie playback with picture and sound in our tests. A third, narrowly scoped [HAO identity-library correction](patches/0004-hao-applekeystore-selector57-26B131.patch) resolved the AppleKeyStore selector-57 scalar-count mismatch, and one real Apple Watch unlock succeeded. Screen Mirroring in both directions used a separately tested [FeatureUnlock-Tahoe Screen configuration](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0). We then diagnosed Golden Gate's disabled [Continuity Camera host setting](docs/DECEMBER-12-CONTINUITY-CAMERA.md), enabled that one macOS preference and verified wireless iPhone video in QuickTime and FaceTime. The host setting required no additional HAO binary patch; the origin of its disabled value is not yet established. These are build- and hardware-specific results, not universal macOS 27 patches.
- **Other physical integrations:** We built an [exact `26B131` native ABI profile for laobamac's SimpleBCM](docs/SIMPLEBCM-X299-26B131.md) to use the Broadcom Wi-Fi card on this BootKC, and qualified [SimpleHDA](https://github.com/laobamac/SimpleHDA) for onboard optical audio, [IntelLucy](https://github.com/Mieze/IntelLucy) for the two X550 Ethernet ports, and the Titan Ridge Thunderbolt path. The built-in macOS Internet Sharing feature then passed an [Ethernet-to-Wi-Fi test with an iPhone](docs/DECEMBER-12-ETHERNET-WIFI-INTERNET-SHARING.md); this needed the correct source/target configuration, not another HAO patch. For my licensed Paragon extFS/NTFS drivers, we documented the [filesystem settings](docs/DECEMBER-9-FILESYSTEMS.md) and built a guarded Intel AuxKC; the later extFS 15.0.75 update restored the Ubuntu mount. These upstream and third-party components remain credited to their authors.

## Summary, Implementation and Source of all patches and changes

The [complete fix and source index](docs/FIX-SOURCE-INDEX.md) lists each physical X299 change, its available source or upstream component, build or configuration steps where established, checksums, observed result and remaining gap. These are the main entry points:

| Area | Implementation and source | Reproduction boundary |
| --- | --- | --- |
| Logi Tune, OBS and Loopback/ARK permissions | [App-scoped source and builder](tools/tcc/README.md), [complete cause/apply/verify/revoke guide](docs/DECEMBER-26-DEVICE-PERMISSIONS.md), [physical six-grant record](evidence/device-permissions-x299-26b131.json) | Physical X299 `26B131` result with existing AMFI retained; the exact executed source and the guarded public version are distinguished. |
| X299 assembly, EFI and APFS | [Board/Patcher source](patches/0001-hao-patcher-x299-local.patch), [staging and build guide](docs/BUILD.md), [compressed-hardlink fix](patches/0002-hao-livepatch-compressed-hardlinks.patch) | Pinned historical HAO Patcher and machine-specific Apple/EFI inputs. |
| Intel kernel repairs and BootKC binding | [Measured source-built chain and reference-root builder](docs/KERNEL-REPAIRS-26B131.md), [SHA-256 fingerprint](evidence/kernel-repair-chain-26B131.json) | The reference files, modes and link target were reproduced except for 14 bytes of one SystemKC-only Radeon file. A second independent BootKC link and the full later installation remain open. |
| Desktop, Control Center and System Information | [Desktop generators](tools/desktop-profile/README.md), [Control Center interface producer and 1,895-file manifest](tools/controlcenter/README.md), [System Information rebinder](tools/system-information/README.md) | Source and exact output checks are public; a generic sealed-System deployment is open. |
| Radeon VII and apps | [Metal and graphics tools](docs/FIX-SOURCE-INDEX.md#desktop-graphics-and-applications), [Weather, menu icon, widget and Maps RenderBox profiles](tools/renderbox/profiles/README.md), [AMD VA probes](tools/video-codec-20261206/README.md) | Exact historical profile source and helper hashes are public; independent RenderBox builds need matching Apple inputs and a documented builder. |
| Current scoped RenderBox and Metal ring-sync | [Corrected X299 RenderBox source and 48-hour physical result](docs/DECEMBER-20-SCOPED-RENDERBOX.md), [Radeon VII ring-sync snapshot](docs/DECEMBER-23-RINGSYNC-TRIAL.md), [upstream-derived local build route](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-RINGSYNC-TRIAL.md) | Two separate X299 snapshots: scoped RenderBox passed the reported 48-hour run; the later Metal snapshot substantially reduced flicker but still has a Spotlight trigger and needs its own uptime test. |
| Six Intel HD/UHD/Iris and four AMD graphics families | [Family build guides](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-FAMILY-BUILD.md), [RenderBox/ring-sync snapshot procedure](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md), [10-family hash and hardware-status matrix](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/STACK-PARITY-26B131.md) | Offline roles and signed ring-sync outputs built twice and checked on X299; Intel target EFI, BootKC and physical GPU tests remain open. No other GPU inherits the Radeon VII result. |
| Common RDNA3 Navi31/32/33 candidate | [Central build, qualification and credits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md), [model/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA3.md) | Offline checked native boot-trial source with Scoped RenderBox and Full-Sync; nine PCI/revision candidates; all RDNA3 hardware tests OPEN. |
| Common RDNA4 Navi 44/Navi 48 candidate | [Central source/build and qualification guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA4-FAMILY-BUILD.md), [model and test-status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA4.md) | Offline native-kernel UUID link, shared GPU build, Scoped RenderBox and Full-Sync checked. All RX 9000 physical tests remain open; Data/EFI restoration is separate from System snapshots. |
| Additional Tiger Lake and UHD 770 Xe-LP candidates | [Central source/build/assembly/native snapshot guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/XE-LP-FAMILY-BUILD.md), [offline validation record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/xe-lp-family-26b131.json) | `8086:9a40`, `9a59`, `4680` and `a780`: matching independent builds, scoped RenderBox/Full-Sync and exact-UUID offline collection links pass. All physical GPU/board tests remain open. |
| December 16 UI stability A/B | [Settings-host RenderBox source and verified helper builder](tools/renderbox/profiles/README.md), [WindowServer queue-hook source](tools/windowserver/README.md), [physical result](docs/DECEMBER-16-UI-RESPONSIVENESS.md) | This is a later X299 System snapshot test. The complete sealed-System deployment is machine-bound, and long-uptime behavior beyond the observed period remains to be measured. |
| Xcode 27.2 and Intel Command Line Tools 27.2 | [Launcher, guarded CLT adaptation and test sources](tools/xcode27/README.md), [physical build, input and rollback record](docs/DECEMBER-7-XCODE27-INTEL.md) | C/C++/Swift/SwiftPM and an incremental Xcode C-project build passed on this X299; LLDB, Simulator, LTO and a warning-free clean GUI build remain unverified. |
| Freeform, AirDrop and Apple Watch Unlock | [Ordered HAO Runtime source patches](patches/README.md) | The three patches apply in order to the audited Runtime source; a fresh complete build and physical regression remain open. |
| Wi-Fi, Continuity and sharing | [SimpleBCM X299 source delta](docs/SIMPLEBCM-X299-26B131.md), [Continuity Camera helper](docs/DECEMBER-12-CONTINUITY-CAMERA.md), [FeatureUnlock Screen build](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0), [Internet Sharing settings](docs/DECEMBER-12-ETHERNET-WIFI-INTERNET-SHARING.md) | Credit and test boundaries are separate: these services do not share one HAO patch. |
| USB, filesystems and local guards | [USB correction](docs/DECEMBER-10-USB-HOST-BUFFER.md), [FAT16/FAT32 and Paragon case-study source](tools/filesystems/physical-x299-20261209/README.md), [TCP PRR guard](tools/tcp-prr/README.md), [Brave guard](tools/brave-guard/README.md) | Guarded build-specific source or recorded configuration; licensed binaries remain local. |

The [comparison with current HAO source](docs/UPSTREAM-PR-READINESS-20261212.md) fixes the upstream revisions used in the audit and records which patches apply today. The Freeform, AirDrop and Apple Watch source patches apply in order to the audited current HAO Runtime tree. The older X299 board and APFS Patcher patches need porting to HAO Patcher's current structure before a pull request. This is a source compatibility check, **not** a new Runtime build or physical boot test.

An independent reconstruction of the entire current System/Data installation is still open. Historical APFS deployment steps, Apple-derived inputs, private EFI values and licensed Paragon binaries are not portable repository assets; the [index identifies the remaining gaps](docs/FIX-SOURCE-INDEX.md#source-integration-plan). The [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4) contains a statically checked combined EFI candidate but has not had its own physical regression boot. Obtain Apple and licensed inputs locally, use your own SMBIOS values, bind patches to your own BootKC, and use a dedicated test disk for the documented installation workflow. [Provenance and credits](docs/PROVENANCE.md) remain with each component. HAO maintainers can review the applicable changes as focused PRs after the documented build and regression checks.

**Community reuse:** [litemint09 reports](https://www.insanelymac.com/forum/topic/363527-macos-27-via-hao-patcher-on-hp-prodesk-400-g3-mini/) that he used this repository and its writeups to build a HAO generic Golden Gate image in a VM and install it on his HP ProDesk 400 G3 Mini with Intel HD 630. He says he first tried the approach on a Broadwell laptop with HD 5500; his [HD 5500 walkthrough](https://github.com/Litemint09/HowTo-Hao-Patcher) records a generic boot with severe flicker. The [Intel graphics records](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/INTEL-IGPU.md) distinguish those desktop/boot reports from verified graphics acceleration. These are valuable independent adaptations of the HAO workflow; neither is a second X299 build or a reproduction of our complete current System/Data installation.

## Hardware summary

| Component | Physical X299 configuration |
| --- | --- |
| Motherboard | ASUS WS X299 Sage/10G |
| CPU | Intel Core i9-7980XE, 18 cores / 36 threads |
| Memory | 128 GB Corsair DDR4-3200, 8 × 16 GB (`CMD128GX4M8B3200C16`) |
| GPU | AMD Radeon VII, 16 GB VRAM |
| Display | LG 5K2K HDR UltraWide, 5120 × 2160 at 60 Hz via DisplayPort |
| System disk | Dedicated Samsung 970 PRO NVMe SSD |
| Ethernet | Dual Intel X550-AT2 10GbE ports with IntelLucy |
| Wi-Fi | Broadcom BCM943602CDP with SimpleBCM |
| Bluetooth peripherals | Apple Magic Keyboard and Magic Mouse, both connected |
| Thunderbolt | Intel JHL7540 Titan Ridge Thunderbolt 3 controller; LaCie Rugged Thunderbolt USB-C drive connected through a TB2-to-TB3 adapter |
| Audio | Realtek ALC S1220A with SimpleHDA; optical S/PDIF playback verified on Edifier 361S speakers |
| USB devices | HyperX QuadCast 2 microphone and Logitech MX Brio camera/microphone |
| Network printer and scanner | Samsung ProXpress C2680FX; IPP printing, VueScan network scanning and iPhone printing through macOS Printer Sharing with AirPrint Bridge |
| Continuity test devices | MacBook Pro M1, iPhone 18 Pro and Apple Watch Ultra 4 |

The documented boot configuration uses OpenCore 1.0.5 and a `MacPro7,1` profile on Darwin 27.2.0 x86_64; its BootKC patches must be regenerated for each new build. The [System Information gallery](screenshots/README.md#december-3-system-information-and-titan-ridge) and [About This Hack 5.5.5 gallery](screenshots/README.md#about-this-hack-555-hardware-report) show the hardware and Thunderbolt connection. The list above describes **this machine**; tested functions and limits follow.

## Physical hardware results

*Updated December 27, 2026; older dated tests retain their original scope. Results below refer to the physical X299 installation, not an unbooted release candidate.*

- **App camera/audio access — December 26:** Logi Tune 3.16.46, OBS 33.0.3 and Loopback 2.5.1/ARK 13.5.6 work after the [scoped TCC repair](docs/DECEMBER-26-DEVICE-PERMISSIONS.md). Six permission rows and Settings switches were verified; the owner confirmed live use. No new GPU/USB driver, System snapshot, EFI or AMFI change was part of this repair.
- **Telephone and FaceTime calls — December 27:** The owner completed a telephone call and a FaceTime video call with clear video and audio through Loopback, with no audible audio distortion. [Live-call follow-up](docs/DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback).

- **Display and GPU:** Radeon VII drives the LG 34WK95U-W display (shown as LG HDR 5K in macOS). The earlier capture reported 5120 × 2160 at 60 Hz with HDR enabled. In the [December 25 controlled EFI test](docs/DECEMBER-25-NATIVE-HDR.md), disabling the legacy LG EDID override restored HDR/SDR switching without owner-observed artifacts, with original RadeonBoost retained. Native HDR capability was read independently; the scaled framebuffer is not the panel resolution. The Vega 20 accelerator is present; About This Hack reports Metal 3. Accelerated OpenGL contexts and OpenCL kernel execution were also verified.
- **Metal:** A physical Radeon VII probe matched the CPU reference for all 256 rendered RGBA pixels and all 64 compute words. Geekbench 7 Metal/OpenCL and Cinebench 2024.1 Redshift completed on this X299. [Benchmark record](#november-26-2026--radeon-vii-benchmarks-and-final-cut-pro) · [readback excerpt](evidence/physical-x299-metal-readback.txt).
- **Video codecs:** With the AMD VA correction, VideoToolbox hardware-encoded one 1280 × 720 frame in H.264 and one in HEVC. VideoProc reports both codecs available. Longer exports, direct hardware decoding and persistence after reboot have not yet been verified. [Codec test](docs/DECEMBER-6-VIDEO-CODEC.md).
- **Ethernet:** IntelLucy drives both onboard Intel X550-AT2 ports. The connected `en0` negotiated 10GBASE-T and completed an HTTPS request with TLS verification.
- **Wi-Fi:** The BCM943602CDP binds to `AirPort_BrcmNIC` as `en5` with SimpleBCM and AppleVTD active. WPA3-Personal and an interface-bound HTTPS request passed independently of Ethernet on 5 GHz, channel 44, 80 MHz. The DEBUG profile is bound to the matching `26B131` BootKC.
- **Bluetooth and power:** Magic Keyboard and Magic Mouse appeared connected. Sleep and wake worked in the physical test.
- **Thunderbolt:** The Intel JHL7540 Titan Ridge controller detected the LaCie Rugged Thunderbolt USB-C drive via a TB2-to-TB3 adapter at 10 Gb/s. About This Hack 5.5.5 shows a dedicated Thunderbolt pane with the bus and LaCie device, plus its mounted 4 TB APFS volume. An [earlier capture](screenshots/images/december-13-about-this-hack-5.5.3/lacie-share-volume.png) also documented the second, 1 TB APFS volume on the same 5 TB HDD. The drive worked after cold boot, warm restart and hotplug. Sustained throughput has not been measured. [Current hardware gallery](screenshots/README.md#about-this-hack-555-hardware-report).
- **FileVault:** FileVault was off; APFS reported System and Data as unencrypted, with no encryption migration in progress. [Physical FileVault record](evidence/physical-x299-filevault.json).
- **Audio:** SimpleHDA/AppleHDA provide the onboard Realtek ALC S1220A. Optical S/PDIF playback on Edifier 361S speakers passed at 44.1 kHz, two channels. Internal Speakers, two Line Out entries and LG display audio appeared as outputs; analog and display playback remain unverified. The Behringer USB Audio CODEC worked in the observed Golden Gate test. [Exact kext configuration](efi/README.md).
- **USB microphone and camera:** After the build-specific IOUSBHostFamily buffer-count patch, the HyperX QuadCast 2 and Logitech MX Brio microphones worked. The MX Brio showed live FaceTime video, and QuickTime recorded a short video. [USB host report](docs/DECEMBER-10-USB-HOST-BUFFER.md).
- **Network printing and scanning:** The Samsung ProXpress C2680FX is connected over IPP using macOS's Generic PostScript driver. VueScan 9.8.60.06 completed a two-page PDF scan through its duplex document feeder. Printing from an iPhone running iOS 27 worked through macOS Printer Sharing and sapireli's AirPrint Bridge; this is not a claim of native AirPrint support in the printer. [Test evidence and screenshots](screenshots/README.md#december-10-a-day-at-the-office).
- **Filesystems:** APFS, ExFAT, FAT16, FAT32 and HFS+ volumes mounted in the observed tests. Paragon extFS and NTFS supplied the Ubuntu extFS 4 and Windows NTFS mounts; small file copies passed in both directions. The updated extFS 15.0.75 AuxKC restored the Ubuntu mount after the Paragon update. [Filesystem record](docs/DECEMBER-9-FILESYSTEMS.md).
- **Boot and sleep/wake:** The owner reports 100% successful boots and 100% successful sleep/wake in recent tests. Earlier black-screen boots and their diagnostics remain in the [historical record](docs/FIRST-BOOT.md); this recent result is not a long-term reliability claim.

[Hardware screenshot gallery](screenshots/README.md) · [Physical progress and release boundary](docs/EXPERIMENTAL-4-PROGRESS.md)

## Continuity and remaining issues

*Continuity observations: December 16; graphics status updated December 24, 2026.*

- **Handoff:** Handoff works between the iPhone, MacBook Pro M1 and X299. When compatible apps are in use on the iPhone or MacBook Pro, their Handoff icons appear in the X299 Dock.
- **AirDrop:** Sending and receiving work on this physical X299. Incoming files arrived and opened in 4/4 iPhone → X299 and 5/5 MacBook Pro M1 → X299 tests. X299 → iPhone and X299 → MacBook Pro also completed; the files arrived and opened on both recipients. Two HAO runtime ABI corrections restored Finder Share and outgoing transfer. [Technical report and screenshots](docs/DECEMBER-11-AIRDROP-HAO.md).
- **AirPlay video and audio:** Movie playback worked with picture and sound at the receiver in both directions between the X299 and MacBook Pro M1. These tests used the corrected HAO runtime, with no separate AirPlay patch. [Two-way test record and photos](docs/DECEMBER-11-TWO-WAY-AIRPLAY.md).
- **Screen Mirroring:** Visible video was demonstrated in both directions between the X299 and MacBook Pro M1. The affected X299 → MacBook Pro sender path used the separately tested FeatureUnlock-Tahoe 1.4.0 Screen-only configuration with `-cdfxscreen`; the reverse direction had already shown video. The combined experimental.4 EFI still needs its own boot check.
- **Personal Hotspot:** The physical X299 connected to the iPhone 18 Pro hotspot and it worked in the observed test.
- **Ethernet-to-Wi-Fi Internet Sharing:** macOS shared the X550 `Ethernet 1` connection over the Broadcom Wi-Fi interface as a WPA2-Personal network named “Mac Pro.” The iPhone 18 Pro joined it and loaded the public HAO-X299 GitHub page in Safari with cellular data disabled. This confirms one physical client and browsing test; throughput, additional clients and behavior across reboots remain unmeasured. [Configuration, evidence and limits](docs/DECEMBER-12-ETHERNET-WIFI-INTERNET-SHARING.md).
- **Apple Watch Unlock:** After the first password login following reboot, a paired, unlocked Watch unlocked the physical X299. The Watch displayed “Mac Pro – Mit dieser Apple Watch entsperrt.” A third, narrowly scoped HAO ABI correction translated the legacy AppleKeyStore selector-57 scalar count from two to one. One physical unlock is confirmed; repeated reliability tests remain open. [Fix, test boundary and photo](docs/DECEMBER-11-APPLE-WATCH-UNLOCK.md).
- **Continuity Camera:** The iPhone 18 Pro now provides **wireless live video in QuickTime and FaceTime** on the physical X299. QuickTime also offered its camera and microphone over USB. A disabled macOS host preference was identified in the agent trace and enabled without changing the HAO runtime, EFI or System snapshot. The iPhone microphone is listed but its capture, reboot persistence and longer sessions remain untested. [Exact correction, four screenshots and test boundaries](docs/DECEMBER-12-CONTINUITY-CAMERA.md).
- **Liquid Glass:** On the [December 24 full-sync snapshot XID 972053](docs/DECEMBER-24-FLICKER-FREE-METAL.md), the owner reports Spotlight, Apps, AppleMonitorCenter and Magic EFI Plus flicker-free with transparent backgrounds retained and both accessibility switches off. The complete 12-file bundle and GPU readback checks pass. Longer uptime and repeated boot remain separate validation. The older Beta 8 shader-only trial remains a historical negative; the successful change combines proshkin2019's v20-compatible WindowServer synchronization mechanisms.
- **System Settings, About This Hack and Dock:** The [December 16 two-snapshot A/B](docs/DECEMBER-16-UI-RESPONSIVENESS.md) restored smooth Settings navigation and About This Hack use in the current physical observation, including with Brave running. The Dock background remained normal in one Handoff removal test. The internal cause and behavior beyond the observed uptime are still under study.
- **Apps and desktop features:** Weather works. Freeform passed a physical board launch and a one-minute regression test, and the owner reports regular use; long-term stability of its experimental HAO fix remains to be qualified. All widgets available under “Widgets” rendered and worked in the observed gallery and desktop tests. Dynamic Dock icons, including Calendar's current date and Clock's live hands, worked. Games/`gamed` remains limited. Local Apple TV movie playback failed in an earlier test and has not been separately retested; the successful two-way AirPlay movie tests above are a different workflow.

**Remaining validation:** Repeat Apple Watch Unlock over more lock/wake cycles; check Continuity Camera microphone capture and persistence after reboot; qualify the new transparent-Glass result across longer uptime and repeated boots, and investigate the Games issue; directly test hardware video decoding and longer exports; qualify display startup, System Information and About This Mac across further boots; boot-check the combined experimental.4 EFI and its packaged sensor binary. The exact current physical System/Data installation is beyond that pre-release. A method to reach macOS 27.3 while preserving this known-good 27.2.1 installation has not yet been validated.

The dated entries below preserve their results and limits as recorded at the time. Use the summaries above for the current cumulative status.

## Breaking News

### January 2, 2027 · galisrule confirms wireless AirDrop and Apple Watch on d25585f

Thank you, **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/)**!
On his Z370 / RX 6900 XT / `26B131`, the combined newer-Runtime candidate with
our SimpleBCM profile and AirDrop/Watch adaptations passed **3/3 wireless
AirDrop transfers in each direction and 4/4 Watch unlocks**. He reports about
twelve hours without another sharingd crash, including restarts, and no
noticed regression. This is separate from his earlier unpatched Runtime trial.
[Candidate provenance, results and limits](docs/JANUARY-2-GALISRULE-CONTINUITY.md).
The [support update](tools/continuity-support/README.md) replaces the pilot's
raw-log collector and clarifies maintenance rollback prerequisites without
changing the successful payloads. The daily X299 and reference packages are retained.

### Runtime follow-up · galisrule's RX 6900 XT user report

Thank you, **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/)**!
He reports smoother dragging and quicker menus on his Z370 / RX 6900 XT /
`26B131` after a separate newer-Runtime trial, keeping his graphics stack.
[The central report and its qualification limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/GALISRULE-RUNTIME-PERFORMANCE.md)
are maintained in Graphics Stacks. **Our daily X299, working AirDrop/Apple
Watch adaptations and reference packages remain unchanged.**

### December 29, 2026 · First Ryzen milestone: Navi 23 and Picasso desktop boots

**Our first user-reported successful Ryzen build reaching the desktop!**
Thank you and congratulations, **[artefvck](https://github.com/artefvck)**,
who [reports desktop boots with both Navi 23 and Picasso](https://github.com/kgp-macPro/HAO-X299/issues/2#issuecomment-8199589353)
after a Zen+-related workaround for the AvatarKit/VFX Setup Assistant blocker.
His preceding baseline is **ASRock B450M-HDV R4.0 / Ryzen 5 3400G /
Golden Gate 27.2.1 (`26B131`)**, with **RX 6600 `1002:73ff`** and
**Picasso `1002:15d8`**. The second screenshot displays **Ryzen 5 3400G,
16 GB RAM and Golden Gate 27.2.1**; the final build/driver fingerprint remains pending.

**Contributor report: Zen+ patch unreviewed; graphics/desktop post-installation
OPEN.** The screenshots still show missing/placeholder icons and black widgets.
This milestone is scoped to our project’s recorded results; complete
GPU/Full-Sync qualification remains open. Picasso's separate contributor
path does not create a maintained HAO APU package or extend the Navi 23 guard.
Existing packages and reference hashes remain unchanged.
[Full report, evidence and qualification limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md).

<a href="screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png"><img src="screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png" alt="artefvck's first user-reported Ryzen desktop milestone, with remaining placeholder icons and black widgets" width="760"></a>

<a href="screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png"><img src="screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png" alt="artefvck's second supplied screenshot showing Ryzen 5 3400G, 16 GB RAM and Golden Gate 27.2.1, with desktop graphics still incomplete" width="760"></a>

*Both original contributor screenshots are unmodified. [SHA-256 checksums](screenshots/images/december-29-artefvck-ryzen/SHA256SUMS).*

### December 28, 2026 · AMD and Intel graphics overview — hardware testers welcome

The companion **[HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks)** library now covers selected AMD
and Intel candidates from **Polaris/Vega and HD 4000 through RDNA3/RDNA4,
Xe-LP/UHD 770 and Core Ultra 8086:7d67**, for **Golden Gate 27.2.1 / 26B131**.
The guides connect pinned sources and build inputs, graphics roles, corrected
Scoped RenderBox and Full-Sync where implemented, and the exact test boundaries.

| Candidate family or route | Central source/build and status |
| --- | --- |
| AMD Polaris RX 560/570/580 and Vega 56/64 | [Polaris](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/POLARIS.md) · [Vega 10](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/VEGA10.md); offline HAO roles, physical qualification open. |
| AMD Radeon VII / Vega 20 | [X299 build and physical result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RADEON-VII.md); flicker-free transparent Glass and the separate tested LG HDR result are documented. |
| AMD Navi 10 RX 5700 / RX 5700 XT (`1002:731f`) | [Complete test candidate with Scoped RenderBox and Full-Sync](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/NAVI10-731F-BUILD.md); two matching offline builds. **All hardware tests OPEN.** |
| AMD Navi 21 and Navi 23 | [RX 6800/6800 XT/6900 XT/6950 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21.md) · [RX 6600/6600 XT, exact 1002:73ff](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI23.md); specific contributor results below do not qualify every shared output or mapping. |
| AMD RDNA3 / RX 7000 | [Common family build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md), with Scoped RenderBox and Full-Sync; exact desktop PCI/revision mappings apply. **All GG hardware tests OPEN.** |
| AMD RDNA4 / RX 9000 | [Common family build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA4-FAMILY-BUILD.md), with Scoped RenderBox and Full-Sync; exact PCI/revision exclusions apply. **All GG hardware tests OPEN.** |
| Intel Ivy Bridge, Haswell, Broadwell, Skylake, Kaby/Coffee/Comet and Ice Lake G4/G7 | [Six donor-based family guides](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-FAMILY-BUILD.md) · [Continue from an existing Intel HAO installation](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-EXISTING-HAO.md); exact-package board/BootKC and hardware qualification remain open. |
| Intel Tiger Lake Iris Xe / Xe-LP | [8086:9a49 GG1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/IRIS-XE-9A49-BUILD.md) · [8086:9a40/9a59 GG2](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/XE-LP-FAMILY-BUILD.md); kernel/userspace, Scoped RenderBox and Full-Sync candidates. **All hardware tests OPEN.** |
| Intel UHD 770 on an appropriate Z690/Z790 CPU/board | [8086:4680/a780 GG2 build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/XE-LP-FAMILY-BUILD.md), including Scoped RenderBox and Full-Sync. **All hardware tests OPEN.** |
| Intel Core Ultra 200S / 200S Plus | [Exact 8086:7d67 source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CORE-ULTRA-200S-7D67-BUILD.md), including Scoped RenderBox and Full-Sync. **26B131 activation binding retained; all hardware tests OPEN.** No family-wide qualification. |

Use the
**[full PCI/revision and test-status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks#graphics-cards-and-test-status)**
for exact identities, excluded models and component-specific evidence.

**Physical progress:** beyond the tested X299/Radeon VII,
[dogansan reports RX 6800 XT/Z790 SDR success](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md)
(HDR artifacts open), [galisrule reports RX 6900 XT/Z370 SDR and Metal/OpenCL success](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md)
(HDR untested; responsiveness open), and [bliss95 reports a flicker-free B360/RX 6600 XT desktop](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
(his scoped RenderBox + local synchronization/MPSGraph variant). These results belong to
the documented machines and components. Offline builds/signatures, CPU models
and collection links establish their stated checks; physical GPU/display and
workload results are separate. Later macOS builds are not qualified by this overview.

**Hardware testers are warmly welcome.** Start with your exact PCI ID/revision
and the matching guide, using a recoverable test installation. Some component
candidates still need board-specific image/EFI integration before a physical
boot. A report can start with board/CPU/GPU, OS build, exact source/package
and hashes, and a clear description of what worked or where it stopped.
Successful results, partial successes and reproducible failures are all useful.
[Reporting guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CONTRIBUTING.md) · [Graphics issues](https://github.com/kgp-macPro/HAO-Graphics-Stacks/issues).

Thank you to **dogansan, galisrule and bliss95** for hardware reports and
**mnfesq** for reproducibility work. **lythka/HAO, Acidanthera, NullMoth/RenderBox,
proshkin2019, WhateverXe, WTLIntelGfx, RX4Darwin, RedNavi, Vermilion and the
other component authors** retain their attribution and licences.
[Full credits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CREDITS.md). Existing packages and reference hashes
are unchanged; the detailed build documentation remains in Graphics Stacks.

### User workaround · Setup Assistant bypass by pre-created account

**[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)** reports
reaching login and Welcome after copying a source account record, preparing
its home from the target template and marking setup complete. This is a
**separate user workaround**, not a full user-data migration or a demonstrated
FSKit/TCC/AvatarKit root-cause repair. The original block can overwrite an
existing account record and has no target/collision, backup or rollback guards.

[Reported method, source post and qualification boundaries](docs/SETUP-BYPASS-USER-WORKAROUND.md).
**The standard first-boot route and Mike's existing-image repair remain unchanged.**
No account-migration helper or executable installation command is added.
Thank you, bliss95, for sharing the report.

### December 28, 2026 · LuLu 4.6.0: bliss95's Tahoe-migration user report

**Thank you, [bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)!** He reports
**LuLu 4.6.0 working on Golden Gate 27.2.1 / 26B131** after migrating an
installation already approved under **Tahoe 26.x**. His screenshot shows
`com.objective-see.lulu.extension` at `[activated enabled]` and LuLu enabled.

Recorded as **user-reported success after Tahoe migration**, with activation
visible in the supplied image. Independent connection allow/block testing and
repeated-reboot qualification remain open. Credit to
**[Objective-See / LuLu](https://github.com/objective-see/LuLu)**.

[Full report and scope](docs/DECEMBER-28-LULU-USER-REPORT.md) · [Application-list entry](docs/APP-COMPATIBILITY.md#december-28-community-report-lulu-460-after-tahoe-migration)

<a href="screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg"><img src="screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg" alt="bliss95's LuLu 4.6.0 activated and enabled on Golden Gate 27.2.1 build 26B131 after Tahoe migration" width="760"></a>

*Original unmodified contributor screenshot. [SHA-256 checksum](screenshots/images/december-28-bliss95-lulu/SHA256SUMS).*

### December 28, 2026 · Core Ultra 8086:7d67 offline candidate, bound to 26B131

A separate **WTLIntelGfx/XeGfx-based Core Ultra source candidate** now combines
native kernel components, the namespaced **HAOWTLMetal** carrier and Intel ANV
runtime with **Scoped RenderBox and Full-Sync**. The
[exact source/build and private-link guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CORE-ULTRA-200S-7D67-BUILD.md),
[component/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/CORE-ULTRA-200S.md) and
[offline evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/core-ultra-7d67-26b131.json) separate successful
offline checks from **all still-open hardware tests**.

This candidate is intentionally bound to **Golden Gate 27.2.1 / 26B131, native
Darwin 27.2.0** in its kernel and Metal/UI activation code. It does not claim
27.3/27.3.1 compatibility or support for every Core Ultra 200S/200S Plus model.
No physical accelerated desktop, display/modeset, HDR or sleep/wake result is
claimed. Existing GPU packages and reference hashes remain unchanged.
Primary credit to **watchthelight/WTLIntelGfx, FreeBSD/i915, Intel, NullMoth,
Metal2Vulkan, Mesa, Khronos, LLVM, HAO and proshkin2019**; full attribution and
[license boundaries](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/tools/core_ultra/NOTICE.md) are retained.


### December 28, 2026 · Common RDNA3 candidate with Scoped RenderBox and Full-Sync

One RX4Darwin-derived **Navi31/32/33 source build** now combines the experimental
RX-7000 native kernel/Metal path with **Scoped RenderBox and Full-Sync** for
Golden Gate **27.2.1 / 26B131**. Nine desktop PCI/revision mappings cover RX 7900
XTX/XT, RX 7800 XT/7700 XT, RX 7600 XT/7650 GRE/7600 and RX 7400/7300.

**Offline checked, all hardware tests OPEN.** The reviewed kernel has an exact
native 26B131/Lilu UUID link; the public source route rebuilds all components
and verifies the 95-entry payload, 13 Mach-O signatures and three strict bundles.
Actual GPU boot proofs must pass before Metal and the UI helpers can activate.
This is an experimental **existing boot-display SDR trial**; accelerated boot,
visible flicker fix, HDR, complete modesetting and sleep/wake are not established.

[Exact source, build and qualification guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md)
· [Model/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA3.md)
· [Offline evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/rdna3-family-26b131.json)

Credit to **Sunneva N. Mariu/RX4Darwin, NullMoth, Helemen7/RedNavi,
leolivm/Vermilion, AMD/Linux, Mesa/AddrLib, LLVM, vit9696/Acidanthera,
lythka/HAO and proshkin2019**; KGP/Codex implemented this common HAO integration
and its offline checks. [Retained source notices](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/tools/rdna3/NOTICE.md).

### December 28, 2026 · Common RDNA4 candidate with Scoped RenderBox and Full-Sync

A complete **Navi 44 / Navi 48 HAO source candidate** is now published in
HAO Graphics Stacks for Golden Gate **27.2.1 / `26B131`**, native Darwin
**27.2.0**. One shared build covers the listed **RX 9070 XT / 9070 /
9070 GRE, AI PRO R9700 and RX 9060 XT** models (`1002:7550`, `7551`,
`7590`; revision C8 excluded), with corrected **Scoped RenderBox** and
native RDNA4 **Full-Sync**.

The native kernel link contains the exact RDNA4/Lilu UUIDs; independent UI
builds reproduce the same 98-entry combined payload, with 13 Mach-O signatures
and three strict bundles. CPU scope/synchronization and shader-translation
checks pass. **All Golden Gate hardware tests remain OPEN.** No accelerated
RX 9000 boot or hardware-confirmed flicker/HDR/media result is claimed.

[Complete source, build and qualification guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA4-FAMILY-BUILD.md)
· [Model/status table](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/RDNA4.md)
· [Offline evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/rdna4-family-26b131.json).
Build details are maintained there; Data/EFI restoration is separate from
System snapshot rollback. Existing X299/Radeon VII files and references are
unchanged.

Credit to **[Sunneva N. Mariu / RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4)**
for the driver, **[NullMoth/Liberator](https://github.com/nullmoth/liberator)**
for RenderBox, **[proshkin2019](https://github.com/proshkin2019)** for v20
synchronization, **[lythka/HAO](https://github.com/lythka/hao)** and
**[Acidanthera](https://github.com/acidanthera/Lilu)** for the foundations.
KGP/Codex implemented the HAO adaptation, build integration and offline checks.

### December 28, 2026 · Mike confirms the UHD 630 offline build on Tahoe

Thank you, [mnfesq (Mike)](https://www.insanelymac.com/forum/profile/270804-mnfesq/):
the **8-byte signing allocation** now succeeds on his Tahoe **`25G5511c`**
host. His completion report records all four offline stages passing, including
the UHD 630 GPU/scoped RenderBox recovery, Extensions role and final Full-Sync;
the three reported final hashes match our **unchanged references**.
[Reviewed completion evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json).

The [updated ZBook guide](docs/ZBOOK-UHD630-BUILD.md) uses the reviewed
**original X299 assembly** with the completed UHD 630 role. It retains the
working ZBook EFI and includes the known first-boot language policy and
additional-drive isolation. **Mike's X299-origin image assembly is now
complete (`rc=0`); keep it, no rebuild required.** Final image/working-EFI
review, physical transfer and ZBook hardware tests remain open. The
[language-reason metadata correction](https://github.com/kgp-macPro/HAO-X299/blob/main/evidence/zbook-x299-assembly-20261228.json)
keeps the existing validator and working EFI unchanged. No physical boot
or new hardware acceleration result is claimed.

### December 27: bliss95 reports an accelerated Navi 23 desktop on B360

**Follow-up: flicker-free with Scoped RenderBox and his synchronization/MPSGraph variant.**
Thank you, **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)!**
On **ASUS TUF B360 Pro Gaming / Core i5-8400 / 32 GB DDR4 / RX 6600 XT
(`1002:73ff`, reported revision `0x00c1`)**, Golden Gate **27.2.1 / `26B131`**,
he reports **100% flicker-free transparent Liquid Glass**,
`ReduceTransparency=0` and stable sleep/wake. Scoped RenderBox and his external
`amd_onequeue.dylib` / bundled `73ff`-guarded MPSGraph configuration are active.

His follow-up supplies the **11-file Metal and seven-file RenderBox hash
inventories**, weak-dependency excerpt and GFX10 activation log with
`wait_mode=2`, `wait_us=25000`. The complete compiler hash matches our
`26B131` reference, and eight common Metal stock/resource files match.
This is a **contributor hardware report**, not a maintainer rerun or an
identical generic Full-Sync artifact. Reference packages/hashes and our
Full-Sync code remain unchanged; HDR and extended stability remain open.
The later separate [first Ryzen boot report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md) now records
Navi 23 and Picasso desktop boots; its Zen+ patch is unreviewed and
post-installation remains open.
[Configuration, inventories and comparison](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
· [Original report](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858385)
· [Follow-up](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858445).

<a href="screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg"><img src="screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg" alt="bliss95's user-reported ASUS B360, i5-8400 and RX 6600 XT Golden Gate 26B131 desktop" width="760"></a>

*Original screenshot supplied with bliss95's user report.
[Screenshot checksum](screenshots/images/december-27-bliss95-navi23/SHA256SUMS).*

### December 27: four additional Tiger Lake and UHD 770 offline candidates

Our X299 development host has built and checked four further experimental
Golden Gate **27.2.1 / 26B131** Xe-LP candidates: Tiger Lake **`8086:9a40` /
`9a59`**, Alder Lake-S UHD 770 **`8086:4680`** and Raptor Lake-S UHD 770
**`8086:a780`**. Each includes its GPU role, corrected scoped RenderBox and
final Full-Sync. Independent builds match, strict signatures and CPU/source
checks pass, and all four offline kernel collections contain the three exact
Xe UUIDs. **No physical accelerated boot, display or workload result is
claimed.** Each machine still needs its own board/image integration.

The [central build/assembly/snapshot guide and sources](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/XE-LP-FAMILY-BUILD.md)
and [offline validation record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/xe-lp-family-26b131.json)
are maintained in HAO Graphics Stacks. The source foundation is
b00t0x/WhateverXe and WhateverXe Graphics, with Acidanthera dependencies,
lythka/HAO, NullMoth/RenderBox and proshkin2019/Full-Sync retained in the
credits. Existing 9a49 and AMD/Intel reference packages remain unchanged.

### December 27: experimental Iris Xe 8086:9a49 source port

A separate **Tiger Lake Iris Xe 9a49** candidate now includes a Golden Gate
kernel adaptation, complete Xe GPU userspace, corrected scoped RenderBox and
final Full-Sync. Two complete builds match; CPU/native-input checks and the
three exact final Xe UUIDs in an offline BootKC pass. **No accelerated
physical Xe boot or Xe flicker-free result is claimed.** The target is
macOS **27.2.1 / 26B131**, native Darwin **27.2.0**.
[Implementation, sources, tests and complete build/trial guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/IRIS-XE-9A49-BUILD.md).
Existing X299/Radeon VII and other family references remain unchanged.

### December 27, 2026 · Public ZBook UHD 630 integration handoff

The [complete ZBook continuation](docs/ZBOOK-UHD630-BUILD.md) and both
[source helpers](tools/zbook/README.md) are now available in both repositories.
They cover GPU-role registration, read-only review against the unchanged
working EFI, installed GPU verification, and the final combined five-file
scoped RenderBox/Full-Sync trial using native `--deploy`/`--rollback`.
Reference hashes are unchanged. The Tahoe-host build is now confirmed and
the original X299 assembly is the reviewed working-image baseline. The new
image, collection/EFI compatibility and physical target test remain pending.

### December 26, 2026 · Intel signing reproducibility follow-up

The companion library has exactly reproduced the Kaby/UHD 630 report's **18
content differences**, including scoped RenderBox, using an extra 18,000-byte
signature reservation. Its [fixed build and guarded recovery guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#recover-the-reproduced-signature-reservation-variant)
was verified locally against the **unchanged published reference hashes**.
**December 27 correction:** the tester selected our exact compiler, SDK and
allocator; zero still retained the old signature allocation. The companion
library now uses an explicit **8-byte CMS estimate** throughout GPU recovery,
Intel role merge and final Full-Sync, preserving the original hashes. The
[single completion command](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#finish-the-preserved-kaby-build-in-one-command)
reuses existing inputs. **Tahoe-host confirmation has now passed:** Mike
reports all four stages successful on `25G5511c`, with unchanged final role
and Full-Sync hashes. Physical ZBook testing remains pending.
[Reviewed completion record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json).

**ZBook continuation audit:** the
[updated preparation and registration](docs/ZBOOK-UHD630-BUILD.md#2-prepare-a-derivative-of-the-original-zbook-assembly)
retain the working ZBook EFI and now select the reviewed original X299
assembly. The unused custom ZBook target's unsupported `provided` EFI base
is excluded from this continuation. Identical results are reused and
conflicting files preserved. Actual new-image/KC compatibility and hardware
testing remain open.

### December 26, 2026 · Camera and audio permissions restored

On the physical Intel X299/Radeon VII running Golden Gate `26B131`, app-specific TCC grants restored **Logi Tune MX Brio video, OBS camera/microphone use and Loopback/ARK audio routing**, with the existing AMFI configuration retained. All **six** intended grants were stored and the owner confirmed all three apps working. [Cause, exact source, Intel build, explicit app consent, verification and revocation](docs/DECEMBER-26-DEVICE-PERMISSIONS.md) · [Physical evidence](evidence/device-permissions-x299-26b131.json). This is a scoped permission repair, not a new GPU driver or a global repair of permission dialogs.

**December 27 follow-up:** the owner completed a **telephone call and a
FaceTime video call** with clear video and audio through **Loopback**, with
**no audible audio distortion**. This adds real-call use to the earlier
permission and routing checks. [Live-call result and scope](docs/DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback).

| Camera access | Microphone access |
| --- | --- |
| <a href="screenshots/images/december-26-device-permissions/camera.png"><img src="screenshots/images/december-26-device-permissions/camera.png" alt="Camera permissions: Logi Tune and OBS on" width="360"></a> | <a href="screenshots/images/december-26-device-permissions/microphone.png"><img src="screenshots/images/december-26-device-permissions/microphone.png" alt="Microphone permissions: ARK, Logi Tune and OBS on" width="360"></a> |

| System-audio access | Loopback routing |
| --- | --- |
| <a href="screenshots/images/december-26-device-permissions/screen-and-system-audio.png"><img src="screenshots/images/december-26-device-permissions/screen-and-system-audio.png" alt="Screen and system audio settings; ARK system-audio-only grant" width="360"></a> | <a href="screenshots/images/december-26-device-permissions/loopback-routing.png"><img src="screenshots/images/december-26-device-permissions/loopback-routing.png" alt="Loopback with active Pass-Thru routing and output meters" width="360"></a> |

| OBS camera preview | Logi Tune camera preview |
| --- | --- |
| <a href="screenshots/images/december-26-device-permissions/obs-mx-brio.png"><img src="screenshots/images/december-26-device-permissions/obs-mx-brio.png" alt="OBS 33.0.3 showing MX Brio video and an active Mic/Aux meter" width="360"></a> | <a href="screenshots/images/december-26-device-permissions/logi-tune-mx-brio.png"><img src="screenshots/images/december-26-device-permissions/logi-tune-mx-brio.png" alt="Logi Tune showing MX Brio camera preview" width="360"></a> |

*Six unchanged owner-provided screenshots. Existing unrelated permissions also appear; the fix added only the six named grants. The Loopback still shows Pass-Thru active and its two hardware microphone sources off. Still images do not establish recording duration; the owner separately confirmed live operation.*

### December 25, 2026 · Native LG HDR restored with RadeonBoost retained

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](docs/DECEMBER-25-NATIVE-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

<a href="screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png"><img src="screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png" alt="Physical X299 Radeon VII with LG 34WK95U-W: LG HDR 5K Displays settings at 60 Hz with High Dynamic Range switched on" width="420"></a>

*Physical X299/Radeon VII: LG 34WK95U-W (LG HDR 5K in macOS), 60 Hz, High Dynamic Range enabled. Original RadeonBoost and the disabled LG override were verified separately; artifact-free HDR/SDR switching is the owner's observed result.*

**A Golden Build for Golden Gate — now we just need to figure out how to reach macOS 27.3 without losing it. 😉**

### Current graphics and installation update summaries

[Graphics breakthrough](#december-23-graphics-breakthrough-renderbox-ring-sync-and-intel-hduhd) · [Six Intel family guides](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-FAMILY-BUILD.md) · [Current Radeon VII RenderBox fix](#current-radeon-vii-renderbox-fix) · [Metal ring-sync trial](docs/DECEMBER-23-RINGSYNC-TRIAL.md) · [Graphics candidate expansion](#graphics-candidate-expansion) · [Z790 / RX 6800 XT milestone](#z790--rx-6800-xt-golden-gate-milestone) · [What we added](#what-we-added-for-x299) · [Patch sources](#summary-implementation-and-source-of-all-patches-and-changes) · [Hardware summary](#hardware-summary) · [Physical results](#physical-hardware-results) · [Continuity and remaining issues](#continuity-and-remaining-issues) · [Breaking News](#breaking-news) · [Which build can I reproduce?](docs/BUILD-PATHS.md) · [Initial X299 build guide](docs/BUILD.md) · [Releases](https://github.com/kgp-macPro/HAO-X299/releases)

**New Christmas graphics milestone:** [flicker-free transparent Liquid Glass
on Radeon VII/X299, reported SDR success on RX 6800 XT/Z790 and RX 6900 XT/Z370, and full-sync
candidates for the supported AMD/Intel families](#december-24-christmas-breakthrough-flicker-free-transparent-glass).

**Native snapshot deployment and rollback — December 24:** the supplied
[`--check` / `--deploy` / `--rollback` helper](docs/SNAPSHOT-ROLLBACK.md)
uses the earlier native `bless --snapshot UUID` mechanism and records a fixed,
verified stable fallback. The current post-install instructions use this
helper rather than HAO's live revert. Native selection and a one-file
deployment have been exercised on the physical X299; GPU test results remain
specific to each documented stack.



### December 24 Christmas breakthrough: flicker-free transparent Glass

**A Christmas present from [proshkin2019](https://github.com/proshkin2019) to
all of us:** the HAO adaptation of his
[v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
has produced the first owner-reported **flicker-free Spotlight, Apps,
AppleMonitorCenter and Magic EFI Plus** result on this physical Radeon VII/X299.
**Reduce Transparency and Increase Contrast are both off.** Transparent panels,
widgets and Dock remain; scoped RenderBox and the MPSGraph helper are unchanged.
[Watch the demonstration](https://youtu.be/85fCpgX5zas).

New native snapshot **XID 972053** passed the full inventory/signature checks
and **12/12 Metal files**. Metal render/compute, private heap, MPSGraph and
OpenCL readback passed. The stable **925717** fallback remains intact.
The successful candidate contains the original filter without diagnostic
extensions. Its new uptime is separate from the earlier 48-hour scoped
RenderBox result. [Exact physical result, source and update route](docs/DECEMBER-24-FLICKER-FREE-METAL.md).

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

The companion library carries the same complete WindowServer synchronization
combination in **13/13 independently rebuilt outputs**, covering six Intel
families, selected Polaris, Vega 10, shared Navi 21 and Navi 23, plus the
separate Radeon VII and RX 6800 XT/RX 6900 XT MPSGraph configurations. All ten
family role-to-final build routes passed. **Radeon VII has the verified
installed-output result; RX 6800 XT and RX 6900 XT now have separate
contributor-tested SDR results above, with distinct verification depth and
open issues. The other ten outputs await their own hardware tests.** The [current build and native snapshot guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CHRISTMAS-METAL-SYNC.md)
provides inputs, hashes, first-install/update scopes and fixed rollback;
unsupported macOS GPU models remain excluded.

### December 23 graphics breakthrough: RenderBox, ring-sync and Intel HD/UHD

This dated checkpoint records the earlier ring-only result. The December 24
section above supersedes its residual-flicker status for the Radeon VII/X299.

**Current use:** Golden Gate on this Radeon VII/X299 is now my primary
production system. The corrected [scoped RenderBox snapshot](docs/DECEMBER-20-SCOPED-RENDERBOX.md)
completed **48 hours 15 minutes** of reported fluid operation. It retains
widgets, live Clock and Calendar icons, the first-login clock, iWork windows,
iCloud Settings and the About This Hack Network graph. This is the physical
X299 result; the scope and before/after evidence are in the linked record.

Our later [Radeon VII Metal ring-sync snapshot](docs/DECEMBER-23-RINGSYNC-TRIAL.md)
booted as XID `925717` without changing those RenderBox files. Apps and Dock
are steady, and System Settings > Appearance no longer triggers the Glass
flicker. **Spotlight still triggers residual flicker.** The ring-sync snapshot
has an early physical improvement result, not the earlier snapshot's
48-hour uptime qualification.

**Flicker-free display setting on this X299:** Open **System Settings →
Accessibility → Display → Reduce Transparency** and turn it **on** (German UI:
**Systemeinstellungen → Bedienungshilfen → Anzeige → Transparenz reduzieren**).
On the booted Radeon VII ring-sync snapshot XID `925717`, the owner repeated
the on/off comparison three times: visible Glass flicker, including Spotlight
and Apps, disappeared when enabled and returned when disabled. This takes
effect without a restart or System snapshot change. It also makes the Dock,
menu bar and affected window backgrounds dark and opaque on this installation.
It is a reversible accessibility workaround, not a correction of the live
transparent Glass path or a physical result for other GPUs. [Exact X299
observation](docs/DECEMBER-23-RINGSYNC-TRIAL.md#reduce-transparency-accessibility-workaround).

Separately, dogansan [reports a clean boot of the exact-input RX 6800 XT
ring-sync trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-ringsync-physical-26b131.json)
on his Z790, with HDR active and Geekbench 7 Metal **132,877**. Display
flicker still occurs; a before/after improvement and installed 12/12 file
check have not yet been reported. This does not change the Radeon VII result.

**Significant reproducible offline breakthrough:** the companion
[HAO Graphics Stacks library](https://github.com/kgp-macPro/HAO-Graphics-Stacks)
now builds six Intel HD/UHD/Iris GPU families—**Ivy Bridge HD 4000;
Haswell HD/Iris; Broadwell HD/Iris; Skylake HD/Iris; Kaby/Coffee/Comet
HD/UHD/Iris Plus; and Ice Lake Iris Plus G4/G7**—with their own GPU roles,
scoped RenderBox overlays and ring-sync trials. Selected **Polaris, Vega 10,
shared Navi 21 and Navi 23** candidates have corresponding offline routes.
All **10/10 family ring-sync outputs** were built twice on this Intel X299,
matched file for file, passed strict signature checks and gave the expected
HAO patch-scope dry runs.

The Intel and Polaris Metal drivers lack room for the new load command.
Their ring-sync helper is therefore carried by the already scoped RenderBox
adapter, leaving the GPU Metal driver byte-identical. This build path does
not edit EFI, BootKC or boot-policy settings. The [family build and snapshot
guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md)
provides pinned inputs, hashes and first-install/post-install routes; the
[card-by-card matrix](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/STACK-PARITY-26B131.md)
separates offline work from physical results. **These ten family ring-sync
outputs have not been installed or hardware-tested on their target GPUs.**
Intel board EFI, BootKC linking and Metal readback remain separate gates.





### Current Radeon VII RenderBox fix

For **Golden Gate `26B131` on the physical Radeon VII/X299**, use the
[corrected scoped RenderBox source](tools/renderbox/profiles/ScopedRenderBoxFix-FileProvider-20261220.m).
The [source builder](tools/renderbox/profiles/build-scoped-fileprovider.sh)
reproduces the tested helper. The [X299 build guide](docs/BUILD.md#desktop-overlays-and-rollback)
covers a four-file overlay after the first boot; the [post-install staging tool](tools/renderbox/stage-scoped-live-update.py)
prepares a three-file snapshot update from an existing signed RenderBox
framework. Follow the [physical result, failure analysis and exact update
procedure](docs/DECEMBER-20-SCOPED-RENDERBOX.md) before applying either route.

The owner ran this X299 for substantially longer periods before RenderBox
without the later systemwide lag. After broad RenderBox activation, lag
appeared and became severe after roughly 14 hours. The corrected helper limits
GPU work to relevant UI hosts and fixes early FileProvider initialization.
It retains widgets, dynamic icons, the first-login clock, iWork windows,
iCloud Settings and the ATH Network graph. On December 22, the owner reported
continued fluid operation at **48 hours 15 minutes of uptime** on the corrected
snapshot, with a [GT Uptime screenshot](screenshots/README.md#december-22-48-hour-x299-uptime)
recording the elapsed time. This is one machine's observed result; it is not
a guarantee for longer runs or other hardware.

The same corrected host policy and FileProvider initialization fix are also
integrated into the [RX 6800 XT, shared Navi 21, Navi 23, Polaris and Vega 10
RenderBox source candidates](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/SCOPED-RENDERBOX-TRIAL.md),
each with its own GPU guard. Dogansan has now
[physically booted the exact RX 6800 XT variant on Z790](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-scoped-renderbox-physical-20261221.json):
widgets, dynamic Clock/Calendar icons, iWork and System Settings worked in
his immediate check. Long-uptime responsiveness on that snapshot is still
under test, and the known Glass flicker remains. The shared Navi 21, Navi 23,
Polaris and Vega 10 variants still need physical RenderBox tests.

### Graphics candidate expansion

For Intel build failures, use the new [toolchain, staging-permission and
Kaby hash-recovery/resume guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md).
The existing reference hashes are unchanged. The reported ZBook scoped
RenderBox mismatch remains open; the new checks do not establish an Intel
BootKC or physical GPU result.

The [HAO Graphics Stacks card index](https://github.com/kgp-macPro/HAO-Graphics-Stacks#graphics-cards-and-test-status) now gives testers a common path for six Intel HD/UHD/Iris and several AMD families alongside the physically tested Radeon VII/X299 and contributor-tested RX 6800 XT/Z790 builds. Galisrule has also reported [a matching 11-file MPSGraph snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json) and a [separate 24-file OpenCL snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-opencl-physical-20261223.json) on an RX 6900 XT/Z370: Geekbench 7.1.0 Metal completed at `138,665` after a pre-patch Background Blur abort, and OpenCL completed at `121,447` after an earlier score of zero. Metal then completed all 11 workloads again on the combined snapshot at `136,904`. A later [exact-input ring-sync snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-ringsync-physical-26b131.json) booted and passed Metal/OpenCL compute tests, but galisrule reports no flicker improvement and possible slight worsening. These are earlier post-install results. The [later full-sync snapshot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md) is **SDR flicker-free**, with Metal **138,539** and OpenCL **119,209** (11/11 valid workloads each), retaining scoped RenderBox and compute fixes. **HDR untested; reported sluggishness open.** A fresh image/EFI remains unqualified. The [Intel family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-FAMILY-BUILD.md) links the six separate GPU/RenderBox build and test routes; the [ring-sync family guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md) adds the reproducible offline trial overlays and snapshot procedure. None of those six Intel candidates has an exact-package physical boot or Metal readback yet.

For AMD, the library includes a **[shared Navi 21 source candidate for RX 6800, RX 6800 XT, RX 6900 XT and RX 6950 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21-SHARED-RENDERBOX.md)**: a PCI-gated RenderBox source trial with the documented X6000 donor route and separate PCI-matching checks. It also contains offline five-bundle userspace candidates for selected **Polaris RX 560/570/580**, **Vega 56/64**, and **Navi 23 RX 6600/6600 XT** IDs, plus their guarded RenderBox source candidates. The [pinned KDK PCI audit](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-KERNEL-PCI-BINDING.md) confirms stock matches for `73bf` and the selected Navi 23, Polaris and Vega IDs; it supplies optional, copied-kext personality trials for Navi 21 `73af` and `73a5`. Those Navi 21 edits are placed **after** the KDK copy and **before** BootKC linking. Dogansan's `73bf` RX 6800 XT has the physical Z790 result, while galisrule's `73bf` RX 6900 XT has separate post-install MPSGraph and OpenCL results. An [exact-input RX 6900 XT ring-sync variant](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-rx6900xt-ringsync-physical-26b131.json) has physically booted and passed compute checks, without a reported flicker improvement at that older checkpoint. The [later RX 6900 XT full-sync result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md) is SDR flicker-free and identifies a retained corrected shared/status RenderBox profile; the newly rebuilt RenderBox binary overlay was not applied. Other cards and IDs still need their own physical tests.

These are **test candidates**, with card-specific PCI IDs, source, hashes and remaining gates stated in the graphics library. A matching PCI personality or a built package is not evidence that Golden Gate boots, accelerates or renders correctly on that card. Each tester still needs a board-specific EFI and image, a recoverable physical test and a report. [Choose a card and follow its status](docs/GRAPHICS-STACKS.md).

### Z790 / RX 6800 XT Golden Gate milestone

Dogansan reports reaching the **macOS 27.2.1 (`26B131`) desktop on physical Z790 hardware** using the HAO image built with our five-bundle Navi 21 / RX 6800 XT userspace candidate. The guarded transfer to his dedicated ADATA SU630 passed readback and EFI checks. With `agdpmod=pikera`, the DisplayPort output came online; after the Language Chooser correction and storage isolation for setup, he reached the desktop with RX 6800 XT output on a Samsung Odyssey G85SB at 3440 × 1440, wired Ethernet and working System Settings. A later post-setup boot succeeded with all three NVMe drives active. His redacted report shows Metal 3 in System Profiler, loaded X6000 kexts and the Navi 21 accelerator in IORegistry. Later snapshots restored Finder navigation and the Control Center panel. **Three physical RenderBox stages are now reported on his RX 6800 XT:** XID `10314` plus per-user icon-cache recovery restored Finder/Dock/app icons; the broader XID `11402` profile brought back network/Wi-Fi menu bar graphics, the live Dock Calendar icon and Liquid Glass. [Earlier RenderBox snapshots and hashes](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-renderbox-physical-20261219.json). The corrected scoped `rx6800xt` profile then booted as XID `41850`; widgets, live Clock/Calendar icons, iWork and System Settings passed the initial check. [Scoped snapshot and hashes](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-scoped-renderbox-physical-20261221.json). Earlier snapshots added an OpenCL compiler overlay and MPSGraph heap adapter. The tester reports passing Metal render/compute readback and Geekbench 7 Metal, OpenCL compile/readback and Geekbench, accelerated OpenGL contexts and H.264/HEVC hardware encode probe frames. Licensed NTFS/extFS drivers mounted volumes in Finder. [Qualification and limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-qualification-20261219.md). Long-uptime testing of scoped XID `41850` remains open; the known Glass hover/modal flicker persists with Reduce Transparency off. The later OpenCL and MPSGraph source and build route is independently reproducible and has a separate [physical RX 6800 XT compute trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/NAVI21-COMPUTE-TRIAL.md).

**Latest flicker result — December 24:** dogansan now [reports flicker-free SDR on Z790/Gigabyte RX 6800 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md), snapshot XID `62987`, with Reduce Transparency off and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. The complete supplied 12/12 installed hashes and overlay manifest now match our published output, with supplied native/fallback, strict-signature and active WindowServer synchronization checks. Earlier Finder/Dock flicker remains part of the dated history; it is superseded for the newly reported SDR test.

Thank you to [dogansan](https://github.com/dogansan) for the physical Z790 / RX 6800 XT tests, detailed snapshot and graphics diagnostics, and the sanitized OpenCL and MPSGraph source, builder and hash manifests submitted through the [merged HAO Graphics Stacks PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1). His RX 6800 XT compute result is recorded separately from our X299 / Radeon VII validation.

The [Z790 / Navi 21 step-by-step build and installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md) records the source pins, exact image and EFI checks, transfer and boot results. Its [post-boot record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/POST-BOOT.md) and [two-stage RenderBox and icon-cache procedure](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md) document the physical progression. These are **complementary to our [X299 build guide](docs/BUILD.md)**: they use the same HAO foundation but separate board EFIs, GPU donors and physical validation. [Graphics library status and scope](docs/GRAPHICS-STACKS.md).

**Additional graphics research candidates:** See the [graphics expansion](#graphics-candidate-expansion) and its [card-by-card test index](docs/GRAPHICS-STACKS.md). Only dogansan's RX 6800 XT has the physical Z790 result above. The new offline candidates do not change the X299 Radeon VII build or supply a transferable EFI.

### RX 6900 XT / Z370 verification follow-up: SDR flicker-free, Metal and OpenCL passed

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

Thanks to [galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/) for the physical tests and detailed verification. This post-install result qualifies the exact `rx6900xt-mpsgraph` branch at the reported test depth; it does not qualify another Navi 21 ID or a fresh Z370 image/EFI.

### December 24, 2026 · Independent RX 6800 XT/Z790 SDR success

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

The earlier `132,877` Metal/HDR result belongs to a different ring-only
snapshot. This new report does not qualify other Navi 21 IDs or Intel
candidates. Thanks to [dogansan](https://github.com/dogansan) for the
physical test and the separate HDR finding.

### December 24, 2026 · Christmas breakthrough: flicker-free transparent Liquid Glass

The HAO adaptation of **[proshkin2019's v20 synchronization package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)**
has eliminated the owner-observed flicker in Spotlight, Apps, AMC and Magic
EFI Plus on our physical Radeon VII/X299, with transparency enabled and both
accessibility workarounds off. Scoped RenderBox and MPSGraph are unchanged.
The 12-file bundle, signatures, native snapshot and GPU readback tests passed.
[Video](https://youtu.be/85fCpgX5zas) · [physical result and exact scope](docs/DECEMBER-24-FLICKER-FREE-METAL.md).

All **13/13** full-sync candidates were built twice on Intel X299 and matched
in hashes, modes, symlinks, signatures and overlay scope. The ten family
role-to-final routes also reproduced their expected final outputs. The
RX 6800 XT SDR report above is a later contributor hardware result with
matching supplied 12/12 hashes, signature/native and activation output.
Galisrule's separate RX 6900 XT SDR/compute result is linked above, with HDR
untested and sluggishness open. The other ten outputs await physical testing. [Complete source/build/update guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CHRISTMAS-METAL-SYNC.md).
The source is credited to proshkin2019 and the NullMoth/Liberator context;
HAO adaptation and integration were developed with Codex and physically tested
by KGP. The existing HAO and StefanAlMare foundation credits remain in place.

### December 23, 2026 · Breakthrough: Intel HD/UHD RenderBox and ring-sync families built on X299

The graphics work now extends beyond the Radeon VII and the physical
RX 6800 XT result. Using the Intel X299 alone, we independently rebuilt
**six Intel HD/UHD/Iris GPU roles**, their guarded scoped RenderBox overlays
and signed ring-sync trials for Ivy Bridge, Haswell, Broadwell, Skylake,
Kaby/Coffee/Comet Lake and Ice Lake. Polaris, Vega 10, shared Navi 21 and
Navi 23 bring the offline ring-sync total to **10/10 twice-matched family
outputs**. File hashes, strict code signatures and HAO patch-scope dry runs
passed. The Intel and Polaris route solves the Metal-driver header-space
barrier by carrying ring-sync through the scoped RenderBox helper while
leaving the GPU Metal driver unchanged. The [build and snapshot guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RINGSYNC-FAMILY-BUILD.md),
[hash evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/family-ringsync-offline-26b131.json)
and [per-family test matrix](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/STACK-PARITY-26B131.md)
are now public.

Separately, our [physical Radeon VII/X299 ring-sync snapshot](docs/DECEMBER-23-RINGSYNC-TRIAL.md)
has markedly reduced Glass flicker while preserving the corrected scoped
RenderBox files. Apps and Dock stay steady; System Settings > Appearance no
longer starts the flicker. Spotlight still does, so this is a strong but
incomplete result. The earlier scoped RenderBox snapshot's **48 hours 15
minutes** of fluid operation remains its own stability observation. The ten
new family overlays have **no target-GPU hardware result yet**; dogansan's
11-file RX 6800 XT MPSGraph stack has a separate, now booted ring-sync trial:
HDR active and Geekbench 7 Metal `132,877` are reported, while display flicker
continues. A visual improvement has not yet been established. [RX 6800 XT
report and limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-ringsync-physical-26b131.json).

On the Radeon VII/X299, enabling **System Settings → Accessibility → Display →
Reduce Transparency** removes the visible residual flicker in repeated
same-boot tests; disabling it brings the flicker back. The resulting Dock,
menu bar and window backgrounds are dark and opaque. This is a user setting
and reversible workaround, not a fix to transparent Glass or evidence for the
other GPU candidates. [Physical A/B and setting path](docs/DECEMBER-23-RINGSYNC-TRIAL.md#reduce-transparency-accessibility-workaround).

The [source and credit record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CREDITS.md)
identifies lythka's HAO/HD 4000 foundation, StefanAlMare's independent
MacBookPro9,1 reference and X299 desktop/APFS adaptations, dogansan's
RX 6800 XT contributions and proshkin2019's upstream dual-surface ring-sync
work. The latter's separate licence is retained in local build storage.

### December 20, 2026 · Scoped RenderBox trial repairs the immediate X299 UI regressions

Before RenderBox was introduced, the owner ran this X299 for substantially
longer periods without this systemwide lag. The earlier global Radeon VII
RenderBox helper activated GPU work in many unrelated processes. Lag first
appeared after its introduction, before 20 hours, and became severe after
roughly 14 hours across Mail, System Settings and other apps; a GPU-client
census and WindowServer logs motivated a narrower activation policy, though
they do not establish a single proven root cause. The first scoped snapshot
restored the login clock and dynamic icons but also exposed an early
FileProvider crash that left Pages, Keynote, Numbers and iCloud Settings
without usable windows. We corrected the constructor's bundle inspection
and added the exact About This Hack graph host. On the new XID `856185`, the
owner reports that all these immediate problems are resolved and, at
48 hours 15 minutes of uptime on December 22, the system is still fluid. The
previous checks of widgets, dynamic icons and the first-login clock remain
part of this snapshot's test record. Golden Gate on this X299 has become the
owner's primary production system. The
[source, before/after evidence and three-file post-install route](docs/DECEMBER-20-SCOPED-RENDERBOX.md)
document the physically tested X299 scope. This is one sustained observation,
not a guarantee for other hardware or longer runs.
The [X299 build guide](docs/BUILD.md#desktop-overlays-and-rollback) now also
shows how to build a four-file overlay for a new base installation. The
three-file update preserves an existing installation's shader resource.

Dogansan has separately [physically tested the complete shared Navi 21
MPSGraph source output](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/NAVI21-COMPUTE-TRIAL.md)
on his Z790 RX 6800 XT: all 11 generated bundle hashes matched the independent
offline build, Metal readback passed, and Geekbench 7 Metal completed all
11 workloads. The [source builder and snapshot route](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/NAVI21-COMPUTE-TRIAL.md)
need no private binary from his machine. Dock, Control Center, Terminal and
Finder rendering artifacts remain in his report, and other Navi 21 cards
have not undergone this test.

### December 20, 2026 · More AMD graphics candidates enter the HAO test pipeline 🧪

The [graphics library](https://github.com/kgp-macPro/HAO-Graphics-Stacks#graphics-cards-and-test-status) now includes a **[shared Navi 21 RX 6800/6800 XT/6900 XT/6950 XT source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/stacks/NAVI21-SHARED-RENDERBOX.md)**, locally checked userspace packages for selected Polaris, Vega 10 and Navi 23 cards, guarded RenderBox source for those families, and a [nine-ID KDK PCI-personality audit](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-KERNEL-PCI-BINDING.md). Navi 21 `73af` and `73a5` have an **optional source-level binding trial**: the missing PCI matches were added and signed in offline KDK copies, and the optional HAO patch places that step between KDK merge and BootKC construction. `73bf`, Navi 23 `73ff`, selected Polaris IDs and Vega 10 `687f` already match the pinned donor personalities. This broadens the **reproducible test path** across commonly used AMD generations. It is not a claim that all those cards already work on Golden Gate. The physical graphics results remain our Radeon VII/X299 and dogansan's RX 6800 XT/Z790; every additional card needs its own board image, GPU and RenderBox tests.

### December 19, 2026 · Breakthrough: Golden Gate reaches the desktop on Z790 with RX 6800 XT 🎉

[![Illustrative Z790 and RX 6800 XT cover artwork; not a photograph of the test computer](artwork/z790-rx6800xt-cover.png)](artwork/z790-rx6800xt-cover.png)

*Illustrative cover artwork. The physical test evidence is documented in the linked build and post-boot reports.*

**Dogansan reports a successful physical macOS 27.2.1 (`26B131`) desktop boot on his ASUS Z790 Dark Hero with a Gigabyte RX 6800 XT.** We built the Z790 image from the pinned HAO and Tahoe inputs, added the Navi 21 graphics candidate and CryptexFixup, verified the 100 GiB image and EFI, and checked the guarded transfer to a dedicated ADATA SU630 SATA SSD. His redacted live report shows a 3440 × 1440 DisplayPort image on a Samsung Odyssey G85SB, Metal 3 in System Profiler, loaded X6000 kexts and a Navi 21 accelerator in IORegistry. Wired Ethernet and System Settings work. Setup required `agdpmod=pikera`, a Language Chooser NVRAM correction and storage isolation. A later post-setup boot reached the desktop with all three NVMe drives active; this does not establish that Language Chooser setup would have completed with them active.

**December 19 graphics follow-up:** dogansan reports that XID `10314` mapped the `iconservicesagent` helper and that the [per-user cache recovery](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md#recover-stale-iconservices-and-dock-icon-caches) restored Finder, Dock and application icons. On XID `11402`, the broader RX 6800 XT helper mapped in `MenuBarAgent`, `Dock`, `ControlCenter` and `iconservicesagent`; the network/Wi-Fi menu bar graphics, live Calendar tile and Liquid Glass work. Subsequent XIDs `17138` and `20575` added OpenCL compiler and MPSGraph heap changes, with passing [physical GPU probes](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-qualification-20261219.md). The [Z790 / RX 6800 XT build and installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md) complements our [X299 build guide](docs/BUILD.md); each has its own board EFI and GPU inputs. Credit to [lythka and the HAO contributors](https://github.com/lythka/hao-patcher) for the foundation and to dogansan for the physical Z790 build and testing.

### December 12, 2026 · Breakthrough: wireless Continuity Camera completes the core X299 integration 📱📷

**The iPhone 18 Pro now delivers live camera video wirelessly to both QuickTime and FaceTime on our physical Golden Gate 27.2.1 (`26B131`) X299.** We tested QuickTime first: it showed the iPhone camera over USB. After disconnecting the cable, the owner reconnected the camera in QuickTime over Wi-Fi and obtained a new live view. The `ContinuityCaptureAgent` trace reported `Wired:0` at 02:23:47 and 31 dispatched iPhone video frames during the second at 02:24:46. Only after the QuickTime test did we open FaceTime, where the iPhone live view appeared with `iPhone 18 Pro Camera` selected, also without USB.

The initial agent trace said **“Continuity Camera is disabled on the host side.”** Its private macOS `global/continuitycapture/enabled-on-mac` Boolean was `0`. We set only that key to `1`, verified the new value in a separate process and restarted the per-user agent. The host-disabled message disappeared and the physical tests above passed. The [guarded source-only helper](tools/continuity-camera-host-flag.m) and [full diagnosis](docs/DECEMBER-12-CONTINUITY-CAMERA.md) make the correction inspectable and reversible. This was a macOS host setting change, **not an additional HAO runtime, EFI, kext or System snapshot patch**. We have not established whether HAO or macOS originally disabled the key. Credit for identifying the private setting goes to [quantumaks](https://github.com/quantumaks/macos-continuity-camera-fix); [laobamac's SimpleBCM](https://github.com/laobamac/SimpleBCM) supplies the working Broadcom wireless setup.

**Four physical test screenshots — click any preview for the full-size image:**

| QuickTime: iPhone camera selected without USB | QuickTime: wireless live video |
| --- | --- |
| <a href="screenshots/images/december-12-continuity-camera/quicktime-wireless-camera-selected.png"><img src="screenshots/images/december-12-continuity-camera/quicktime-wireless-camera-selected.png" alt="QuickTime menu showing the iPhone 18 Pro Camera reconnected over Wi-Fi" width="310"></a> | <a href="screenshots/images/december-12-continuity-camera/quicktime-wireless-live-video.png"><img src="screenshots/images/december-12-continuity-camera/quicktime-wireless-live-video.png" alt="QuickTime displaying live video from the reconnected iPhone camera over Wi-Fi" width="390"></a> |

| FaceTime: wireless live video | FaceTime: iPhone camera selected |
| --- | --- |
| <a href="screenshots/images/december-12-continuity-camera/facetime-wireless-live-video.png"><img src="screenshots/images/december-12-continuity-camera/facetime-wireless-live-video.png" alt="FaceTime displaying the iPhone camera live view without USB" width="390"></a> | <a href="screenshots/images/december-12-continuity-camera/facetime-wireless-camera-selected.png"><img src="screenshots/images/december-12-continuity-camera/facetime-wireless-camera-selected.png" alt="FaceTime Video menu showing iPhone 18 Pro Camera selected" width="250"></a> |

With this result, **the core X299 Golden Gate system integration is working in our documented physical tests**. Mission gorgeously accomplished. A small set of targeted fixes and longer validation remain, including the residual Liquid Glass flicker and Games limitation. The iPhone microphone was offered but not separately recorded, and persistence after reboot is still open. [Full-size image gallery and checksums](screenshots/README.md#december-12-wireless-continuity-camera-in-quicktime-and-facetime) · [exact test and rollback](docs/DECEMBER-12-CONTINUITY-CAMERA.md).

### December 12, 2026 · Breakthrough: X299 shares Ethernet Internet over Wi-Fi to an iPhone 📶

**Ethernet-to-Wi-Fi Internet Sharing works on our physical Golden Gate 27.2.1 (`26B131`) X299.** macOS shared the Intel X550 `Ethernet 1` connection through the Broadcom BCM943602CDP as a WPA2-Personal network named “Mac Pro.” The iPhone 18 Pro joined that network and loaded the public HAO-X299 GitHub page in Safari with cellular data switched off. The owner confirmed the cellular-data condition for this test.

This uses macOS's built-in Internet Sharing, IntelLucy for Ethernet and laobamac's SimpleBCM for Wi-Fi. **No new HAO binary patch was needed.** The working settings were `Share your connection from: Ethernet 1` and `To devices using: Wi-Fi` only. This result is one successful physical iPhone browsing test, not a throughput or multi-client qualification. [Configuration, test and limits](docs/DECEMBER-12-ETHERNET-WIFI-INTERNET-SHARING.md).

**Four test screenshots — click a preview to open the full-size image:**

| Wi-Fi Options: SSID and WPA2-Personal | Sharing on: Ethernet 1 → Wi-Fi |
| --- | --- |
| <a href="screenshots/images/december-12-internet-sharing/wifi-options-ssid.png"><img src="screenshots/images/december-12-internet-sharing/wifi-options-ssid.png" alt="macOS Internet Sharing Wi-Fi Options showing Mac Pro network name and WPA2-Personal security" width="310"></a> | <a href="screenshots/images/december-12-internet-sharing/ethernet-to-wifi-sharing-on.png"><img src="screenshots/images/december-12-internet-sharing/ethernet-to-wifi-sharing-on.png" alt="macOS Internet Sharing on with Ethernet 1 as source and Wi-Fi as the only destination" width="310"></a> |

| iPhone joined “Mac Pro” | Safari loaded GitHub on the shared Wi-Fi |
| --- | --- |
| <a href="screenshots/images/december-12-internet-sharing/iphone-joined-mac-pro.png"><img src="screenshots/images/december-12-internet-sharing/iphone-joined-mac-pro.png" alt="iPhone Wi-Fi settings showing the joined Mac Pro network" width="210"></a> | <a href="screenshots/images/december-12-internet-sharing/iphone-safari-over-shared-wifi.png"><img src="screenshots/images/december-12-internet-sharing/iphone-safari-over-shared-wifi.png" alt="iPhone Safari displaying the public HAO-X299 GitHub page on the Mac Pro Wi-Fi network" width="210"></a> |

[Four full-size screenshots and SHA-256 checksums](screenshots/README.md#december-12-ethernet-to-wi-fi-internet-sharing).

### December 11, 2026 · Breakthrough: Apple Watch unlocks the physical Golden Gate X299 ⌚

**Apple Watch Unlock now works on our physical X299 running macOS Golden Gate 27.2.1 (`26B131`).** After the first password login following reboot, the owner locked the Mac and unlocked it with the paired Watch. The Watch displayed “Mac Pro – Mit dieser Apple Watch entsperrt.” This is one confirmed physical unlock; repeated reliability tests remain open.

[![Apple Watch showing that it unlocked the physical Golden Gate X299](screenshots/images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)](screenshots/images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)

The failure was an AppleKeyStore ABI mismatch: Golden Gate's x86_64 framework passed two scalar inputs for selector 57 on the legacy remote-peer path, while the Tahoe Intel driver used by HAO accepts exactly one. A narrowly gated interposer in HAO's identity library translates this legacy request from two inputs to one. The existing AirDrop and AirPlay corrections remain present. [Detailed diagnosis and physical verification](docs/DECEMBER-11-APPLE-WATCH-UNLOCK.md) · [exact source patch on top of the AirDrop patch](patches/0004-hao-applekeystore-selector57-26B131.patch) · [upright full-size photo](screenshots/README.md#december-11-apple-watch-unlock-on-physical-golden-gate-x299).

### December 11, 2026 · Breakthrough: two-way AirPlay video and audio on HAO-X299 📺

**AirPlay movie playback now works in both directions between our physical Golden Gate X299 and a MacBook Pro M1.** The owner confirmed picture and sound on the MacBook Pro when the X299 sent the movie, and picture and sound on the X299 when the MacBook Pro sent it. The second photo shows the MacBook Pro player reporting “This video is playing on ‘Mac Pro’.”

| X299 → MacBook Pro | MacBook Pro → X299 |
| --- | --- |
| <a href="screenshots/images/december-11-airplay/x299-to-macbook-pro.jpg"><img src="screenshots/images/december-11-airplay/x299-to-macbook-pro.jpg" alt="AirPlay video from the physical Golden Gate X299 playing on the MacBook Pro M1" width="390"></a> | <a href="screenshots/images/december-11-airplay/macbook-pro-to-x299.jpg"><img src="screenshots/images/december-11-airplay/macbook-pro-to-x299.jpg" alt="AirPlay video from the MacBook Pro M1 playing on the physical Golden Gate X299 display" width="390"></a> |

This result followed the two [HAO runtime ABI corrections](docs/DECEMBER-11-AIRDROP-HAO.md) below. The same corrected library is installed; there is no separate AirPlay patch in this record. The tests do not distinguish which of the two corrections AirPlay needed. [Two-way test record and limits](docs/DECEMBER-11-TWO-WAY-AIRPLAY.md) · [full-size photos](screenshots/README.md#december-11-airplay-video-and-audio-in-both-directions).

### December 11, 2026 · Breakthrough: AirDrop sends and receives on physical HAO-X299 🎉

**AirDrop now works in both directions on our physical X299 running macOS Golden Gate 27.2.1 (`26B131`).** The X299 sent files to an iPhone 18 Pro and a MacBook Pro M1; both arrived and opened. Incoming transfers were verified four times from the iPhone and five times from the MacBook Pro. The send window shows **Sent** for both recipients below.

[![AirDrop on physical HAO-X299 shows Sent to iPhone 18 Pro and MacBook Pro M1](screenshots/images/december-11-airdrop/x299-to-iphone-and-macbook.png)](screenshots/images/december-11-airdrop/x299-to-iphone-and-macbook.png)

| MacBook Pro → X299 | iPhone → X299 |
| --- | --- |
| <a href="screenshots/images/december-11-airdrop/macbook-to-x299.png"><img src="screenshots/images/december-11-airdrop/macbook-to-x299.png" alt="MacBook Pro AirDrop shows a completed send to the physical X299 Mac Pro" width="390"></a> | <a href="screenshots/images/december-11-airdrop/iphone-to-x299.png"><img src="screenshots/images/december-11-airdrop/iphone-to-x299.png" alt="iPhone AirDrop share sheet shows a completed send to the physical X299 Mac Pro" width="230"></a> |

The fix required **two separate HAO runtime ABI corrections**. The first puts the URL object before the audit token in `_SFProcessCanShareURL`, restoring Finder Share and the AirDrop window. The second translates the observed native Swift `Error??` outer-nil value `2` to the arm64e guest value `1`; without it, `sharingd` tried to retain `0x2` and sending failed. [laobamac's SimpleBCM](https://github.com/laobamac/SimpleBCM) supplies the working Broadcom Wi-Fi connection; these two corrections address HAO's send path. Screen Mirroring and Personal Hotspot have already been demonstrated to work flawlessly in our physical tests; Screen Mirroring used its separately tested FeatureUnlock configuration.

**This is a tested result on this X299 and build, not a universal patch or a new release.** [Exact two-file patch](patches/0003-hao-runtime-airdrop-26B131.patch) · [failure analysis, validation and test boundaries](docs/DECEMBER-11-AIRDROP-HAO.md) · [three full-size screenshots](screenshots/README.md#december-11-two-way-airdrop-on-physical-golden-gate-x299).

### December 10, 2026 · Breaking News: A USB host patch brings the HyperX QuadCast 2 microphone and Logitech MX Brio webcam to HAO-X299 on macOS 27 🎙️📷

On our physical HAO-X299 running macOS Golden Gate 27.2.1 (`26B131`), the QuadCast 2 appeared in the USB tree but was unavailable as a microphone input. The MX Brio appeared in the device lists, yet neither its microphone nor its camera video worked. The Behringer USB Audio CODEC already worked without the patch.

An isolated probe traced the two devices' failures to USB buffer creation: the macOS 27 framework supplies two values to `IOUSBHostFamily`, while two dispatch entries in the loaded driver expect one. A targeted OpenCore patch corrects those entries for this build. After rebooting with the patched 970 PRO EFI, both microphones work and the MX Brio shows live video in FaceTime on its existing rear USB connection. QuickTime also recorded a short video. No second USB patch or port change was needed.

[![HyperX QuadCast 2 microphone in the physical HAO-X299 setup](screenshots/images/december-10-usb-host/hyperx-quadcast-2.jpeg)](screenshots/images/december-10-usb-host/hyperx-quadcast-2.jpeg)

<details>
<summary>Open eight microphone and camera images</summary>

| Logitech MX Brio | macOS microphone input: HyperX QuadCast 2 |
| --- | --- |
| <a href="screenshots/images/december-10-usb-host/mx-brio.jpg"><img src="screenshots/images/december-10-usb-host/mx-brio.jpg" alt="Logitech MX Brio on the physical X299 setup" width="390"></a> | <a href="screenshots/images/december-10-usb-host/sound-hyperx-quadcast-2.png"><img src="screenshots/images/december-10-usb-host/sound-hyperx-quadcast-2.png" alt="HyperX QuadCast 2 selected in macOS Sound inputs" width="250"></a> |

| macOS microphone input: MX Brio | System Information: microphones |
| --- | --- |
| <a href="screenshots/images/december-10-usb-host/sound-mx-brio.png"><img src="screenshots/images/december-10-usb-host/sound-mx-brio.png" alt="MX Brio selected in macOS Sound inputs" width="250"></a> | <a href="screenshots/images/december-10-usb-host/system-information-usb-audio.png"><img src="screenshots/images/december-10-usb-host/system-information-usb-audio.png" alt="System Information lists the HyperX QuadCast 2 and MX Brio audio devices" width="350"></a> |

| Audio MIDI Setup: HyperX QuadCast 2 | Audio MIDI Setup: MX Brio |
| --- | --- |
| <a href="screenshots/images/december-10-usb-host/audio-midi-hyperx-quadcast-2.png"><img src="screenshots/images/december-10-usb-host/audio-midi-hyperx-quadcast-2.png" alt="Audio MIDI Setup shows the HyperX QuadCast 2 input" width="390"></a> | <a href="screenshots/images/december-10-usb-host/audio-midi-mx-brio.png"><img src="screenshots/images/december-10-usb-host/audio-midi-mx-brio.png" alt="Audio MIDI Setup shows the MX Brio input" width="390"></a> |

| FaceTime: live MX Brio video | QuickTime: recorded MX Brio video |
| --- | --- |
| <a href="screenshots/images/december-10-usb-host/facetime-mx-brio-live-video.png"><img src="screenshots/images/december-10-usb-host/facetime-mx-brio-live-video.png" alt="FaceTime displays live video from the MX Brio on Golden Gate X299" width="390"></a> | <a href="screenshots/images/december-10-usb-host/quicktime-mx-brio-video.png"><img src="screenshots/images/december-10-usb-host/quicktime-mx-brio-video.png" alt="QuickTime plays a short MX Brio test recording" width="390"></a> |

</details>

**This is a tested fix for these devices and this macOS build, not a universal USB patch or a new release.** [Exact patch, validation and results](docs/DECEMBER-10-USB-HOST-BUFFER.md) · [full-size image gallery](screenshots/README.md#december-10-microphone-and-camera-on-physical-golden-gate-x299).

### December 10, 2026 · Breakthrough: A day at the Office 🖨️

**Our HAO-X299 system running macOS Golden Gate 27.2.1 (`26B131`) is now doing real office work.** Following a system restart after the initial installation, Adobe Acrobat, Microsoft Word, Excel and PowerPoint are working well. Apple Pages, Numbers and Keynote have been installed for some time; we retested editing in all three on December 10 and found no problems.

| Word and Excel | PowerPoint and Acrobat |
| --- | --- |
| <a href="screenshots/images/december-10-office/office-word-excel.png"><img src="screenshots/images/december-10-office/office-word-excel.png" alt="Word calendar and Excel budget open on Golden Gate X299" width="390"></a> | <a href="screenshots/images/december-10-office/office-powerpoint-acrobat.png"><img src="screenshots/images/december-10-office/office-powerpoint-acrobat.png" alt="PowerPoint presentation and Adobe Acrobat PDF open on Golden Gate X299" width="390"></a> |

**Pages, Numbers and Keynote, retested for editing:**

<a href="screenshots/images/december-10-office/iwork-pages-numbers-keynote.png"><img src="screenshots/images/december-10-office/iwork-pages-numbers-keynote.png" alt="Pages, Numbers and Keynote open together on Golden Gate X299" width="790"></a>

Our Samsung ProXpress C2680FX is connected over the network via IPP with macOS's Generic PostScript driver. VueScan 9.8.60.06 handles network scanning, including the duplex document feeder and a two-page PDF scan. With macOS Printer Sharing and [sapireli's AirPrint Bridge](https://github.com/sapireli/AirPrint_Bridge), we can also print from an iPhone running iOS 27. The complete setup is in [our updated C2680FX guide](https://www.insanelymac.com/forum/topic/361618-samsung-proxpress-c2680fx-fully-functional-on-macos-26-tahoe-airprint-on-iphoneipad-ios-1826/).

<details>
<summary>Open four printer, AirPrint and scanning screenshots</summary>

| macOS printer sharing and PostScript driver | VueScan duplex document scan |
| --- | --- |
| <a href="screenshots/images/december-10-office/printer-sharing-postscript.png"><img src="screenshots/images/december-10-office/printer-sharing-postscript.png" alt="ProXpress C2680FX shared on macOS with Generic PostScript Printer driver" width="300"></a> | <a href="screenshots/images/december-10-office/vuescan-duplex-pdf.png"><img src="screenshots/images/december-10-office/vuescan-duplex-pdf.png" alt="VueScan 9.8.60 showing a two-page PDF scan from the Samsung duplex feeder" width="480"></a> |

| iPhone AirPrint printer selection | iPhone print job |
| --- | --- |
| <a href="screenshots/images/december-10-office/iphone-airprint-selection.png"><img src="screenshots/images/december-10-office/iphone-airprint-selection.png" alt="iPhone print dialog selecting ProXpress C2680FX through AirPrint" width="230"></a> | <a href="screenshots/images/december-10-office/iphone-airprint-print-job.jpeg"><img src="screenshots/images/december-10-office/iphone-airprint-print-job.jpeg" alt="iPhone print job sent to ProXpress C2680FX through AirPrint" width="400"></a> |

</details>

These are physical results from this X299 installation, not a new HAO-X299 release or a claim that every feature of each app has been tested. [Full-size office and printer evidence](screenshots/README.md#december-10-a-day-at-the-office) · [Application status](docs/APP-COMPATIBILITY.md#december-10-office-workflows).

### December 9, 2026 · Update: Paragon apps and ESP Mounter on Golden Gate

**Both licensed Paragon applications now open on our physical Golden Gate X299.** NTFS for Mac shows the mounted Windows NTFS volume; extFS for Mac shows the mounted Ubuntu extFS 4 volume. The earlier filesystem result proved the drivers and two-way file copies, while the extFS main window still failed to open. A later guarded RenderBox A/B added the extFS `FSApp` executable to the existing process exclusions and to the narrowly scoped compatibility guard for the missing private `DMManager checkUEFIWindowsBootSupport:` selector. The new System snapshot XID `573426` booted and passed the 1,939-file postboot inventory. No Paragon app or driver binary was changed.

![Paragon NTFS for Mac and extFS for Mac open side by side with Windows and Ubuntu mounted on the physical Golden Gate X299](screenshots/images/december-9-paragon-esp-update/paragon-ntfs-extfs-apps.png)

**[ESP Mounter](https://www.insanelymac.com/forum/files/file/1077-esp-mounter-ultimate-espefi-mounter/) by [Cyberdevs](https://www.insanelymac.com/forum/topic/361492-esp-mounter/) also mounts the tested EFI partitions on this installation.** This is the unmodified app running with the combined FAT/FSKit/DiskArbitration settings documented in the [filesystem report](docs/DECEMBER-9-FILESYSTEMS.md); an EFI-only A/B was not done. Thank you to Cyberdevs for continuing to develop ESP Mounter.

![ESP Mounter showing mounted EFI partitions beside the physical X299 desktop volumes](screenshots/images/december-9-paragon-esp-update/esp-mounter-mounted-efi.png)

**Two distinctions in the ESP screenshot:** The Samsung 840 EVO's Windows **EFI** remains unmounted because read-only checks returned I/O errors at specific sectors in both FAT copies, including through the whole-disk device; the cause is not yet isolated. Its separate Windows **NTFS** volume is mounted and works. FAT16TEST uses MBR and has no EFI partition to mount; its FAT16 volume works. [Exact UI fix, source, ESP test boundaries and credits](docs/DECEMBER-9-PARAGON-ESP-UPDATE.md) · [full-size screenshots](screenshots/README.md#december-9-paragon-apps-and-esp-mounter-update).

### December 9, 2026 · Filesystem breakthrough on physical Golden Gate X299

**APFS, Paragon extFS 4 and NTFS, ExFAT, FAT16, FAT32 and journaled HFS+ are mounted on our physical Golden Gate 27.2.1 (`26B131`) X299.** The owner copied a small file to and from Ubuntu (extFS 4), Windows (NTFS), Scratch (ExFAT), FAT16TEST, FAT32TEST and HFS+TEST in the same booted session. FAT16 and FAT32 mounted automatically after a combined, guarded change to two FSKit feature flags and DiskArbitration's mount method. Scratch was then remounted read/write after its local `ro,noauto` fstab rule was removed. The two proprietary Paragon drivers supplied extFS and NTFS support; they are not HAO-X299 code or bundled here. HFS+ used Apple's existing support.

**All nine mounted desktop volumes:**

![Physical Golden Gate desktop showing nine mounted APFS, extFS, NTFS, ExFAT, FAT16, FAT32 and HFS+ volumes in a three by three grid](screenshots/images/december-9-filesystems/Breakthrough.png)

The remaining eleven original screenshots are in the gallery below. The last two show Disk Utility menu choices; the verified mounts and file copies are the separate results described above.

<details>
<summary>Open eleven filesystem screenshots</summary>

| APFS: Golden Gate Data | APFS: Tahoe Data | APFS: Tahoe-beta Data |
| --- | --- | --- |
| <a href="screenshots/images/december-9-filesystems/APFS-1.png"><img src="screenshots/images/december-9-filesystems/APFS-1.png" alt="Golden Gate APFS Data volume" width="260"></a> | <a href="screenshots/images/december-9-filesystems/APFS-2.png"><img src="screenshots/images/december-9-filesystems/APFS-2.png" alt="Tahoe APFS Data volume" width="260"></a> | <a href="screenshots/images/december-9-filesystems/APFS-3.png"><img src="screenshots/images/december-9-filesystems/APFS-3.png" alt="Tahoe-beta APFS Data volume" width="260"></a> |

| Ubuntu: Paragon extFS 4 | Windows: Paragon NTFS | Scratch: ExFAT |
| --- | --- | --- |
| <a href="screenshots/images/december-9-filesystems/extFS.png"><img src="screenshots/images/december-9-filesystems/extFS.png" alt="Ubuntu extFS 4 mounted using Paragon" width="260"></a> | <a href="screenshots/images/december-9-filesystems/NTFS.png"><img src="screenshots/images/december-9-filesystems/NTFS.png" alt="Windows NTFS mounted using Paragon" width="260"></a> | <a href="screenshots/images/december-9-filesystems/exFAT.png"><img src="screenshots/images/december-9-filesystems/exFAT.png" alt="Scratch ExFAT mounted" width="260"></a> |

| USB: FAT16 | USB: FAT32 | USB: HFS+ Journaled |
| --- | --- | --- |
| <a href="screenshots/images/december-9-filesystems/FAT16.png"><img src="screenshots/images/december-9-filesystems/FAT16.png" alt="FAT16TEST USB volume mounted" width="260"></a> | <a href="screenshots/images/december-9-filesystems/FAT32.png"><img src="screenshots/images/december-9-filesystems/FAT32.png" alt="FAT32TEST USB volume mounted" width="260"></a> | <a href="screenshots/images/december-9-filesystems/HFS+.png"><img src="screenshots/images/december-9-filesystems/HFS+.png" alt="HFS+TEST journaled USB volume mounted" width="260"></a> |

| Disk Utility format choices | Disk Utility partition map choices |
| --- | --- |
| <a href="screenshots/images/december-9-filesystems/System-File-Format.png"><img src="screenshots/images/december-9-filesystems/System-File-Format.png" alt="Disk Utility format menu" width="390"></a> | <a href="screenshots/images/december-9-filesystems/GUID.png"><img src="screenshots/images/december-9-filesystems/GUID.png" alt="Disk Utility GUID, MBR and Apple Partition Map menu" width="390"></a> |

</details>

This is a **tested result on one X299**, not a universal filesystem patch or a new release. At this original checkpoint, the extFS main window did not open and Scratch automatic mounting had not been checked; both were subsequently confirmed in the [later app and ESP update](#december-9-2026--update-paragon-apps-and-esp-mounter-on-golden-gate). The [detailed change sequence, source and rollback boundaries](docs/DECEMBER-9-FILESYSTEMS.md) and [twelve original screenshots](screenshots/README.md#december-9-filesystems-on-physical-golden-gate-x299) separate mount evidence from Disk Utility's format-menu choices.

### December 8, 2026 · HAO Graphics Stacks support library is public

We opened [HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks) as a separate support repository for HAO-specific graphics work beyond our X299 build. It contains the physically tested Radeon VII **helper** binaries, their source and hashes; the matching Apple Vega 20 driver and full local HAO build remain necessary. Six Intel and four AMD families now have reproducible offline GPU roles and scoped RenderBox/ring-sync candidates at the documented test depth. Those ten generic family ring-sync outputs still need target-GPU hardware tests; dogansan's separately built RX 6800 XT variant now has a [reported physical boot](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-ringsync-physical-26b131.json). Contributors can propose one card/build at a time through a PR with source, a reproducible build and a redacted physical report. [How the two repositories fit together](docs/GRAPHICS-STACKS.md). This publication does not change the experimental.4 EFI or constitute a new system release.

### December 7, 2026 · Xcode 27.2 and Intel Command Line Tools on Golden Gate

**Xcode 27.2 (`27B52`) now opens from Applications and the Dock on our physical Golden Gate 27.2.1 (`26B131`) X299.** A small C project built and ran as x86_64. The installed Apple Command Line Tools 27.2 compiled and ran C, C++, Swift 6.4.2 and a SwiftPM package on Intel; their Python path also ran. The full terminal proof produced `54` in every sample. These are bounded tests on this machine, **not a new HAO-X299 release**. A genuine Swift REPL, LLDB debugging, Simulator, LTO and a warning-free clean GUI build remain open.

| Installed Intel CLT 27.2 proof | Xcode 27.2 from the Dock | CProbe incremental build |
| --- | --- | --- |
| [![Physical X299 Terminal proof: installed CLT 27.2 compiled and ran C, C++, Swift, Python and SwiftPM on Intel](screenshots/images/december-7-xcode27-intel/installed-clt27-c-cpp-swift-python-swiftpm.png)](screenshots/images/december-7-xcode27-intel/installed-clt27-c-cpp-swift-python-swiftpm.png) | [![Xcode 27.2 project chooser and Dock icon on the physical X299](screenshots/images/december-7-xcode27-intel/xcode-27.2-welcome-from-dock.png)](screenshots/images/december-7-xcode27-intel/xcode-27.2-welcome-from-dock.png) | [![Xcode 27.2 CProbe project showing Build Succeeded and No Issues after an incremental build](screenshots/images/december-7-xcode27-intel/xcode-27.2-cprobe-build-succeeded-no-issues.png)](screenshots/images/december-7-xcode27-intel/xcode-27.2-cprobe-build-succeeded-no-issues.png) |

We independently built the native Swift Build service and X299 launcher. [StefanAlMare's Golden Gate R3](https://github.com/StefanAlMare/GoldenGate-HAO) provided a development-tool reference for `xcrun`, ARM64 LTO and CLT Python on his MacBookPro9,1; his published R3 checkpoint still lists Xcode project builds and SwiftPM as open. [Xxz's patched `hao-embed`](https://github.com/tarekwasfy01/Intel-Hao-Xcode27---Xcode-27-on-Intel-MacOS-26) was used on our locally obtained Xcode and CLT copies; his Tahoe-pinned installer and prebuilt payload were not used. [Exact inputs, source, installation, rollback, attribution and test limits](docs/DECEMBER-7-XCODE27-INTEL.md) · [full-size screenshot gallery](screenshots/README.md#december-7-xcode-272-and-installed-intel-command-line-tools).

### December 7, 2026 · experimental.4 preview: macOS 27 on Intel X299

[![Golden Gate 27.2.1 on the physical Intel X299 with Radeon VII, populated desktop widgets and the dynamic Calendar Dock icon](screenshots/images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)](https://youtu.be/HFIE5bFnNLw)

*Click the physical desktop image to watch the [18:39 demonstration](https://youtu.be/HFIE5bFnNLw), from boot to the working Golden Gate desktop.*

This is the combined **physical progress toward experimental.4**: all widgets available in the picker and all dynamic app icons worked on the owner's Radeon VII X299; the Calendar date and live Clock hands appeared in the Dock. Native About This Mac and System Information, Control Center, Weather, Freeform, Maps, visible Wi-Fi/Bluetooth menu bar symbols and AppleMonitorCenter telemetry became usable. The owner reported daily use of the installed standard and third-party apps, with Games/`gamed` limited. The December 7 XID `507545` snapshot retained the global RenderBox widget correction and Maps-specific helper while restoring the original shader library. The global process activation caused the widget breakthrough; the separate shader test did **not** solve the remaining Spotlight and AppleMonitorCenter flicker and is currently not recommended for this Radeon VII build. A later XID `553329` snapshot is documented in the [December 9 filesystem report](docs/DECEMBER-9-FILESYSTEMS.md). [Exact fixes, app inventory and test boundaries](docs/EXPERIMENTAL-4-PROGRESS.md) · [Maps compatibility test](docs/DECEMBER-6-MAPS-RENDERBOX.md).

**Release status:** The [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4) contains a [credential-free combined EFI candidate](efi/experimental4/README.md) and its static verification receipt. That exact archive has not had a physical regression boot. The complete System/EFI/Data installation package remains in preparation.

### December 6, 2026 · Giant Breakthrough: all widgets and dynamic app icons

**All widgets available under “Widgets” and all dynamic app icons now work on our physical Golden Gate X299, as confirmed by the owner.** On the booted System snapshot XID `465063`, Calendar, Weather, Photos, Screen Time and other desktop widgets display their content, and the widget picker renders every available widget. The same session shows the Calendar Dock tile with the current **Sunday, December 6** date and the Clock's live hands. These four physical screenshots show the result directly:

**Widget gallery, 18:44 — available previews render:**

[![Golden Gate widget picker displaying populated available widget previews on the physical Radeon VII X299](screenshots/images/december-6-widgets-calendar/widget-gallery.png)](screenshots/images/december-6-widgets-calendar/widget-gallery.png)

**Desktop widgets, 18:30 — Calendar, Weather, Photos, Screen Time and more:**

[![Close-up of populated Golden Gate desktop widgets on the physical Radeon VII X299](screenshots/images/december-6-widgets-calendar/desktop-widgets-closeup.png)](screenshots/images/december-6-widgets-calendar/desktop-widgets-closeup.png)

**Full desktop and Dock, 18:35 — Calendar displays the current Sun 6 date:**

[![Physical X299 desktop with populated widgets and the Calendar Dock tile showing Sun 6](screenshots/images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)](screenshots/images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)

**Login screen, 17:48 — the same Golden Gate installation renders correctly before sign-in:**

[![Golden Gate login screen rendered on the physical X299 Radeon VII](screenshots/images/december-6-widgets-calendar/login-screen.png)](screenshots/images/december-6-widgets-calendar/login-screen.png)

The decisive change was the **global process activation of our RenderBox destination-read adapter**, developed after comparing our X299 work with [nullmoth's Liberator Beta 8](https://github.com/nullmoth/liberator). Our earlier correction reached only selected processes; the new guarded helper reached `Dock`, `chronod`, the widget extensions and `loginwindow` on the Radeon VII. The later per-user `dock-extra` setting change from `false` back to `true` exposed Calendar's live tile again. No Calendar app-bundle file, EFI or donor plug-in was changed for that step. The separate Liberator shader variant was **not** installed in this snapshot. [Measured sequence, credits and limits](docs/DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md).

**Later shader A/B, 20:09:** We also ported and installed Liberator Beta 8's separate RenderBox shader correction in a new physical test snapshot, XID `482918`. The booted snapshot and all 1,939 registered System file hashes were verified. Widgets and dynamic app icons remain functional, but Spotlight flicker returns after repeated openings and AppleMonitorCenter still flickers. The shader change has therefore **not** resolved the remaining flicker. This later test does not change the cause or the XID `465063` attribution of the widget breakthrough. [Shader test and exact file scope](docs/DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md#later-liberator-shader-ab).

**Later Maps recovery, 22:16:** The rebuilt shader candidate XID `490063` exposed a Maps launch failure also seen without the shader. A narrower global RenderBox adapter now skips the Maps executable while retaining the other process corrections and the shader. The new System snapshot XID `493596` passed its postboot check for all 1,939 registered files; the runtime log confirmed the Maps exception. The owner confirms that Maps searches, map movement and repeated openings work, with widgets still functional. Spotlight and AppleMonitorCenter flicker remain. [Maps A/B and exact scope](docs/DECEMBER-6-MAPS-RENDERBOX.md).

**These December 6 screenshots and the shader test preceded the [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4); the current release status is above.**

### December 6, 2026 · Toward experimental.4: the combined X299 desktop

**Our current physical Golden Gate installation has moved well beyond the experimental.3 benchmark baseline.** It now combines native System Information and About This Mac, Control Center, Weather, Freeform, visible Wi-Fi/Bluetooth menu bar symbols, AppleMonitorCenter with CPU/GPU/fan sensors, visible two-way Screen Mirroring with the separate FeatureUnlock 1.4.0 Screen correction, Radeon VII H.264/HEVC hardware encoding, all available widgets and dynamic app icons. SimpleHDA optical audio and SimpleBCM Wi-Fi were already physically documented by experimental.3; its public archive was a source kit with a sanitised EFI template, not a complete kext-filled EFI. The owner reports that the installed standard and third-party apps used on this X299 run, with Games/`gamed` still limited. The remaining reported graphics flicker is in Spotlight and AMC. [Full fix and function inventory, with release limits](docs/EXPERIMENTAL-4-PROGRESS.md).

**The experimental.4 EFI/documentation pre-release is published; the full installation package is still in preparation.** The verified widget baseline is System snapshot XID `465063`; the December 7 shaderless comparison was XID `507545`. The December 9 filesystem result ran on the later XID `553329`, with XID `507545` as its direct snapshot fallback. The physical installation also depends on the EFI, per-user Dock settings and separate Data-volume components. The exact combined experimental.4 EFI and packaged sensor binary have not had a physical regression boot together.

### December 6, 2026 · Breakthrough: Radeon VII H.264 and HEVC hardware encoding

**H.264 and HEVC hardware encoding now work on our physical X299/Radeon VII under macOS 27.2.1 Golden Gate (`26B131`).** Before the correction, IORegistry and VideoToolbox advertised the GPU's hardware encoders, but every hardware-only session failed with `-12903`. The `VTEncoderXPCService` log identified the missing link: AppleGVA could not load `AMDRadeonVADriver2`. In our assembled Golden Gate image, its bundle had no executable and the active shared cache did not contain the module.

We reconstructed the module from our pinned Intel Tahoe `25G342` donor cache using [HAO's cache extraction tooling](https://github.com/lythka/hao-patcher), signed the bundle, and installed it on the Data volume at `/Library/GPUBundles`. **No EFI, System snapshot, boot-selection change or reboot was required for this test.** In a normal physical Terminal session, VideoToolbox then created hardware-only H.264 and HEVC sessions, reported hardware selected for both, and encoded one generated 1280 × 720 frame with each codec. Both completed with nonzero output. The [technical record](docs/DECEMBER-6-VIDEO-CODEC.md) separates this measured result from the remaining tests.

<a href="screenshots/images/december-6-video-codec/videoproc-h264-hevc-available.png"><img src="screenshots/images/december-6-video-codec/videoproc-h264-hevc-available.png" alt="VideoProc Converter AI on the physical Radeon VII X299 reports H.264 and HEVC available with hardware decoder, processing and encoder options enabled under Golden Gate 27.2.1" width="760"></a>

*VideoProc now reports both codecs as Available and shows its hardware acceleration options enabled. The screenshot reports 4K capability; the direct encoding test used 1280 × 720. A longer export, direct hardware decoding test and persistence after reboot remain to be checked. The donor-derived Apple binary is not included in this public repository.*

### December 5, 2026 · Breakthrough: AppleMonitorCenter and Radeon VII power telemetry

**[AppleMonitorCenter (AMC)](https://github.com/LorysMay/AppleMonitorCenter) now shows the full set of tested hardware readings on our physical Intel X299 running macOS 27.2.1 Golden Gate (`26B131`).** The [SMCRadeonSensors-RadeonVII 2.5.2 release](https://github.com/kgp-macPro/SMCRadeonSensors-RadeonVII/releases/tag/2.5.2) completes the missing Radeon VII power path and, with it, our AMC telemetry integration for this machine. AMC displays live GPU load, temperature, core frequency and power draw. The water-cooled Radeon VII correctly reports **0 RPM** for its absent GPU fan. The sensor also exposes the GPU memory clock through SMC.

AMC shows much more than the GPU: **CPU usage per core, CPU frequency, temperature and power; 128 GB of RAM and its current use; live network traffic; temperatures for the Samsung 860 EVO, 960 EVO and 970 PRO; and the system fans' RPM.** The screenshots below were captured on the physical X299. The GPU panel shows 24 W, while the overview captured a different live reading of 27 W. A direct SMC check returned `PG0R = 23 W`, and the sensor recorded 226 successful power updates in 226 attempts without a terminal error or transaction collision.

The tested EFI also loaded the upstream [SMCProcessor](https://github.com/acidanthera/VirtualSMC/tree/master/Sensors/SMCProcessor) and [SMCSuperIO](https://github.com/acidanthera/VirtualSMC/tree/master/Sensors/SMCSuperIO) plug-ins from [VirtualSMC](https://github.com/acidanthera/VirtualSMC), both at version 1.3.8. They add CPU temperature and system-fan SMC readings respectively; [SMCRadeonSensors-RadeonVII](https://github.com/kgp-macPro/SMCRadeonSensors-RadeonVII) supplies the separate Radeon VII sensor keys. AMC's CPU frequency and power displays are observed app results, not claims that SMCProcessor alone supplies those values. Neither upstream VirtualSMC plug-in was modified for this test.

| GPU: live power, temperature and frequency | AMC overview: CPU, GPU, memory and storage |
| --- | --- |
| <a href="screenshots/images/december-5-amc-radeon-vii/amc-gpu-power.png"><img src="screenshots/images/december-5-amc-radeon-vii/amc-gpu-power.png" alt="AppleMonitorCenter GPU page on Golden Gate showing Radeon VII at 24 W, 30 degrees Celsius and 0.70 GHz" width="420"></a> | <a href="screenshots/images/december-5-amc-radeon-vii/amc-overview.png"><img src="screenshots/images/december-5-amc-radeon-vii/amc-overview.png" alt="AppleMonitorCenter overview showing CPU and Radeon VII power, memory and drives on the physical X299" width="420"></a> |

| Menu bar and compact monitor | CPU: all 36 logical processors and CPU power |
| --- | --- |
| <a href="screenshots/images/december-5-amc-radeon-vii/amc-menu-panel.png"><img src="screenshots/images/december-5-amc-radeon-vii/amc-menu-panel.png" alt="AppleMonitorCenter menu panel on Golden Gate with live CPU and GPU readings, SSD temperatures and system fan speeds" width="420"></a> | <a href="screenshots/images/december-5-amc-radeon-vii/amc-cpu-cores.png"><img src="screenshots/images/december-5-amc-radeon-vii/amc-cpu-cores.png" alt="AppleMonitorCenter CPU page showing per-core activity, CPU frequency and power history" width="420"></a> |

**Thank you and congratulations, [LorysMay](https://github.com/LorysMay): AppleMonitorCenter has now made it onto our X299 under macOS 27 Golden Gate!** We also appreciate your work on the Radeon VII SMU investigation and your ongoing AMC adaptations. The 2.5.2 sensor source fixes a startup-order race that could suppress GPU power on Tahoe as well as Golden Gate. Its four opt-in telemetry boot arguments are the same on both systems. The corrected source was validated on this Golden Gate hardware in a source-equivalent pre-release build; a separate boot regression test of the packaged 2.5.2 binary is still pending. The previously observed AMC menu-panel flicker is a separate graphics issue.

### December 5, 2026 · Breakthrough: Control Center, Weather, Freeform and menu bar symbols

**Control Center now opens and stays usable on our physical Golden Gate X299.** Its Wi-Fi and Bluetooth controls show the connected network and devices. For the first time on this installation, the **separate Wi-Fi and Bluetooth menu bar symbols are visible**. Their menus already worked through clickable blank positions before this fix; this milestone corrects the missing status images. The Wi-Fi item currently uses a network/connection glyph rather than the familiar Wi-Fi arcs. Both menus were opened again after the fix and display the expected connections.

<a href="screenshots/images/december-5-breakthrough/control-center-wifi-bluetooth.png"><img src="screenshots/images/december-5-breakthrough/control-center-wifi-bluetooth.png" alt="Golden Gate Control Center open on the X299 with visible Wi-Fi and Bluetooth menu bar items" width="569"></a>

| Bluetooth menu: connected keyboard and mouse | Wi-Fi menu: connected test network |
| --- | --- |
| <a href="screenshots/images/december-5-breakthrough/bluetooth-menu.png"><img src="screenshots/images/december-5-breakthrough/bluetooth-menu.png" alt="Visible Bluetooth menu bar symbol and menu with Magic Keyboard and Magic Mouse" width="360"></a> | <a href="screenshots/images/december-5-breakthrough/wifi-menu.png"><img src="screenshots/images/december-5-breakthrough/wifi-menu.png" alt="Visible network menu bar symbol opening the Wi-Fi menu and connected network" width="360"></a> |

**Weather now runs** with forecasts, alerts, air quality and an interactive precipitation map. **Freeform now opens boards without its earlier roughly ten-second crash.** Both remained open for at least one minute in the targeted regression check, and the owner subsequently reports both apps fully functional in regular use. The later [global RenderBox result](#december-6-2026--giant-breakthrough-all-widgets-and-dynamic-app-icons) restored the previously incomplete desktop widgets.

<a href="screenshots/images/december-5-breakthrough/weather-precipitation-map.png"><img src="screenshots/images/december-5-breakthrough/weather-precipitation-map.png" alt="Golden Gate Weather on the Radeon VII showing forecast tiles and an interactive precipitation map" width="760"></a>

<a href="screenshots/images/december-5-breakthrough/freeform-board.png"><img src="screenshots/images/december-5-breakthrough/freeform-board.png" alt="Golden Gate Freeform board open on the X299 after the HAO Swift-value correction" width="680"></a>

**How we got here.** Updating the HAO runtime alone was a negative A/B test: Control Center still crashed. The next snapshot added the matching 1,895 HAO interface and thunk files and the panel opened, while the two menu bar images stayed blank. A Radeon VII specific ASTC texture adapter in RenderBox brought Weather to a working screen. A narrowly guarded HAO Swift value-borrow correction stopped Freeform's later `CRLBoardEntity` crash. Finally, a Radeon VII RenderBox destination-read correction scoped to `ControlCenter` and `MenuBarAgent` made the two status symbols visible. That last snapshot changed only three RenderBox framework files, leaving the Radeon driver and EFI untouched. The test snapshots were checked individually and the earlier bootable snapshots remain as fallbacks. [Detailed A/B chronology, technical scope and limits](docs/DECEMBER-5-BREAKTHROUGH.md)

At this December 5 test stage, **Screen Mirroring from the X299 to a MacBook Pro** connected but left the receiver black. The later [FeatureUnlock-Tahoe 1.4.0 Screen-only correction](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0) produced visible video in that direction on the same physical Golden Gate X299; [the current result and its release limits](docs/EXPERIMENTAL-4-PROGRESS.md#physical-progress-after-experimental3) supersede this historical negative observation.

The owner also retested Maps extensively and captured this **3D view of Berlin's Fernsehturm**. Maps 3D was already working before the latest status-symbol change; the image illustrates the broader desktop progress rather than a new menu bar fix.

<a href="screenshots/images/december-5-breakthrough/maps-3d-berlin.png"><img src="screenshots/images/december-5-breakthrough/maps-3d-berlin.png" alt="Apple Maps 3D view of Berlin's Fernsehturm on Golden Gate running on the physical Radeon VII X299" width="760"></a>

### December 3, 2026 · Breakthrough: System Information and Titan Ridge Thunderbolt

**Breakthrough: Apple's native System Information and About This Mac now work** on our physical Golden Gate X299. We corrected the System Information app's code-signing page error and HAO Intel/ARM binding, installed the fix in APFS snapshot XID 380024, and confirmed the native app after reboot. **The same fix also restored the Apple-menu About This Mac window.** It identifies our machine as a Mac Pro (2019) with 128 GB RAM, running macOS Golden Gate 27.2.1.

[![Native About This Mac on the physical X299 showing Mac Pro, 128 GB RAM and macOS Golden Gate 27.2.1](screenshots/images/december-3-system-information/about-this-mac.png)](screenshots/images/december-3-system-information/about-this-mac.png)

System Information reports the Radeon VII with Metal 3, memory, audio, Bluetooth, Ethernet, Wi-Fi and storage. Its PCI view reports the **Intel JHL7540 Titan Ridge Thunderbolt 3 controller** with a driver installed. The Thunderbolt view reports the GIGABYTE bus and a connected **LaCie Rugged Thunderbolt drive**, attached through a TB2-to-TB3 adapter at a negotiated **10 Gb/s**; the LaCie APFS volume is mounted. This confirms controller detection and a live Thunderbolt connection on this build. The owner has also confirmed that the LaCie works after a cold boot, a warm restart and hotplugging. Sustained transfer and repeated reconnect cycles remain unmeasured.

[![System Information showing the Titan Ridge Thunderbolt bus and connected LaCie Rugged drive at 10 Gb/s](screenshots/images/december-3-system-information/thunderbolt.png)](screenshots/images/december-3-system-information/thunderbolt.png)

**Three more apps now launch directly:** Removing the EFI boot argument `amfi_force_policy=8` lets the original **WhatsApp, Final Cut Pro and GarageBand** apps open without their dedicated launchers. The owner confirmed WhatsApp chats and completed GarageBand's content download and use; Final Cut opens directly, while its earlier timeline and export test was on a different snapshot. This is a working compatibility change, with a narrower security-policy replacement still under test.

<details>
<summary>Open the 14 System Information screenshots</summary>

Each preview opens its original-size PNG. The owner concealed serial numbers, MAC addresses and machine or device UIDs in the desktop captures before publication.

| Hardware overview | Radeon VII and display |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/hardware-overview.png"><img src="screenshots/images/december-3-system-information/hardware-overview.png" alt="System Information hardware overview of the physical X299" width="360"></a> | <a href="screenshots/images/december-3-system-information/graphics.png"><img src="screenshots/images/december-3-system-information/graphics.png" alt="Radeon VII with Metal 3 and LG UltraWide display" width="360"></a> |

| Memory | PCI devices and Titan Ridge controller |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/memory.png"><img src="screenshots/images/december-3-system-information/memory.png" alt="System Information memory slots" width="360"></a> | <a href="screenshots/images/december-3-system-information/pci.png"><img src="screenshots/images/december-3-system-information/pci.png" alt="PCI list showing the Intel JHL7540 Titan Ridge controller" width="360"></a> |

| Thunderbolt connection | Mounted volumes |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/thunderbolt.png"><img src="screenshots/images/december-3-system-information/thunderbolt.png" alt="Thunderbolt bus with connected LaCie Rugged drive" width="360"></a> | <a href="screenshots/images/december-3-system-information/storage.png"><img src="screenshots/images/december-3-system-information/storage.png" alt="Storage view with mounted LaCie APFS volume" width="360"></a> |

| NVMe drives | SATA drives |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/nvme.png"><img src="screenshots/images/december-3-system-information/nvme.png" alt="NVMe controllers and drives" width="360"></a> | <a href="screenshots/images/december-3-system-information/sata.png"><img src="screenshots/images/december-3-system-information/sata.png" alt="SATA controller and drives" width="360"></a> |

| Ethernet | Wi-Fi |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/ethernet.png"><img src="screenshots/images/december-3-system-information/ethernet.png" alt="Intel X550-AT2 Ethernet with IntelLucy" width="360"></a> | <a href="screenshots/images/december-3-system-information/wifi.png"><img src="screenshots/images/december-3-system-information/wifi.png" alt="Connected Wi-Fi interface" width="360"></a> |

| Bluetooth | Audio |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/bluetooth.png"><img src="screenshots/images/december-3-system-information/bluetooth.png" alt="Bluetooth controller and connected devices" width="360"></a> | <a href="screenshots/images/december-3-system-information/audio.png"><img src="screenshots/images/december-3-system-information/audio.png" alt="System Information audio devices" width="360"></a> |

| MX Brio detection | Power settings |
| --- | --- |
| <a href="screenshots/images/december-3-system-information/camera.png"><img src="screenshots/images/december-3-system-information/camera.png" alt="MX Brio detected as a USB camera" width="360"></a> | <a href="screenshots/images/december-3-system-information/power.png"><img src="screenshots/images/december-3-system-information/power.png" alt="System Information power settings" width="360"></a> |

At this December 3 checkpoint, the camera view confirmed USB detection only. Live MX Brio video was later shown in [FaceTime after the December 10 USB host patch](docs/DECEMBER-10-USB-HOST-BUFFER.md#result-after-boot).

</details>

[System Information evidence gallery](screenshots/README.md#december-3-system-information-and-titan-ridge)

### December 3, 2026 · Application status on the physical X299

We have begun a [maintained application compatibility list](docs/APP-COMPATIBILITY.md) for macOS 27.2.1 Golden Gate (`26B131`) on our Core i9-7980XE and Radeon VII X299. The owner reports successful everyday use of Finder, System Settings, Mail with Microsoft, Google and iCloud accounts, the iWork apps, Music, Photos, Maps, Messages, FaceTime and many other apps. Brave, the YouTube Dock app and Geekbench run with documented local fixes; WhatsApp, Final Cut Pro and GarageBand now launch directly under the current EFI test configuration. Spotlight and the AppleMonitorCenter menu panel still flicker. Freeform and Weather were open issues when this entry was first written; both passed their initial physical app tests in the December 5 update above. Native System Information and Apple-menu About This Mac now work after the XID 380024 reboot. The list separates observed use, limited launch tests and prior benchmark or export results so that these reports are not mistaken for full certification.

| Apps view | Other utilities |
| --- | --- |
| <a href="screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png"><img src="screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png" alt="Golden Gate Apps view showing the main application grid on the physical X299" width="360"></a> | <a href="screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png"><img src="screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png" alt="Golden Gate Apps view showing the Other utilities section on the physical X299" width="360"></a> |

*The two original captures show the main Apps view and its Other utilities section. An icon does not establish that an app works; see the [individual results](docs/APP-COMPATIBILITY.md) and the [gallery entry](screenshots/README.md#december-3-application-status).*

### December 1, 2026 · About This Hack adds Network reporting on Golden Gate

Thanks to the tremendous progress [@miliuco](https://www.insanelymac.com/forum/profile/23030-miliuco/) has made with **About This Hack**, the app now correctly reports what’s working on our X299 under **macOS 27.2.1 Golden Gate (26B131)**. The screenshots below show our **Radeon VII with Metal 3 support**, the **LG UltraWide connected via DisplayPort**, the **system disk**, **Realtek ALC S1220A audio** via [@laobamac_yyds](https://www.insanelymac.com/forum/profile/2650717-laobamac_yyds/)’s **SimpleHDA**, **Ethernet** via [@Mieze](https://www.insanelymac.com/forum/profile/983225-mieze/)’s **IntelLucy**, and **BCM943602CDP Wi-Fi** via laobamac’s **SimpleBCM**.

**GitHub profiles:** [perez987 (miliuco)](https://github.com/perez987), [Mieze (Laura Müller)](https://github.com/Mieze), and [laobamac](https://github.com/laobamac).

Thanks, man, for the extra effort and excellent work! The new Network pane looks fantastic. 👍

**December 15 hardware gallery:** About This Hack **5.5.5** reports the physical Golden Gate installation across Overview, Displays, Storage, Audio, Network, Bluetooth and a dedicated Thunderbolt pane. The ten original screenshots below show the Titan Ridge bus, connected LaCie device and mounted 4 TB APFS volume. The Mac serial number and network MAC addresses are masked in the captures.

| Overview: Radeon VII / Metal 3 | Displays: LG UltraWide / DisplayPort |
| --- | --- |
| [![About This Hack 5.5.5 Overview shows Golden Gate, Core i9-7980XE and Radeon VII Metal 3](screenshots/images/december-15-about-this-hack-5.5.5/overview.png)](screenshots/images/december-15-about-this-hack-5.5.5/overview.png) | [![About This Hack 5.5.5 Displays shows the LG UltraWide on DisplayPort](screenshots/images/december-15-about-this-hack-5.5.5/displays.png)](screenshots/images/december-15-about-this-hack-5.5.5/displays.png) |

| System disk | Audio: SimpleHDA / Realtek ALC S1220A / Layout ID 2 |
| --- | --- |
| [![About This Hack 5.5.5 Storage shows the macOS system volume](screenshots/images/december-15-about-this-hack-5.5.5/system-disk.png)](screenshots/images/december-15-about-this-hack-5.5.5/system-disk.png) | [![About This Hack 5.5.5 Audio shows SimpleHDA, Realtek ALC S1220A and Layout ID 2](screenshots/images/december-15-about-this-hack-5.5.5/audio.png)](screenshots/images/december-15-about-this-hack-5.5.5/audio.png) |

| Network: 10GBASE-T Ethernet / IntelLucy | Network: Wi-Fi / SimpleBCM |
| --- | --- |
| [![About This Hack 5.5.5 Network shows IntelLucy on X550-AT2 Ethernet 1 at 10GBASE-T](screenshots/images/december-15-about-this-hack-5.5.5/ethernet.png)](screenshots/images/december-15-about-this-hack-5.5.5/ethernet.png) | [![About This Hack 5.5.5 Network shows AirPort_BrcmNIC Wi-Fi on en5, channel 44](screenshots/images/december-15-about-this-hack-5.5.5/wifi.png)](screenshots/images/december-15-about-this-hack-5.5.5/wifi.png) |

| Bluetooth: BCM_20703A1 | Thunderbolt: Titan Ridge bus |
| --- | --- |
| [![About This Hack 5.5.5 Bluetooth shows the BCM_20703A1 controller on USB](screenshots/images/december-15-about-this-hack-5.5.5/bluetooth.png)](screenshots/images/december-15-about-this-hack-5.5.5/bluetooth.png) | [![About This Hack 5.5.5 Thunderbolt pane shows the GIGABYTE bus and connected Rugged THB USB-C](screenshots/images/december-15-about-this-hack-5.5.5/thunderbolt-bus.png)](screenshots/images/december-15-about-this-hack-5.5.5/thunderbolt-bus.png) |

| Thunderbolt: LaCie at 10 Gb/s | LaCie APFS volume: 4 TB |
| --- | --- |
| [![About This Hack 5.5.5 Thunderbolt device card shows the LaCie Rugged THB USB-C at 10 Gb/s](screenshots/images/december-15-about-this-hack-5.5.5/thunderbolt-device.png)](screenshots/images/december-15-about-this-hack-5.5.5/thunderbolt-device.png) | [![About This Hack 5.5.5 Storage shows the mounted 4 TB LaCie APFS volume](screenshots/images/december-15-about-this-hack-5.5.5/lacie-volume.png)](screenshots/images/december-15-about-this-hack-5.5.5/lacie-volume.png) |

The Thunderbolt pane shows the GIGABYTE/Titan Ridge bus and the LaCie Rugged THB USB-C on port 2 at **10 Gb/s**. That is the negotiated Thunderbolt link rate, not measured disk throughput. The current Storage image shows the mounted **4 TB** APFS volume; an [earlier capture](screenshots/images/december-13-about-this-hack-5.5.3/lacie-share-volume.png) documents the **1 TB LaCie Share** volume on the same 5 TB HDD.

[View all ten About This Hack 5.5.5 screenshots](screenshots/README.md#about-this-hack-555-hardware-report)

### November 29, 2026 · Full system tour on the physical X299

[Watch the 16:21 demonstration video](https://youtu.be/IHKebvZ7570) of macOS 27.2.1 Golden Gate running on the ASUS WS X299 Sage/10G with an 18-core Core i9-7980XE and Radeon VII. It shows the desktop and Dock; a broad System Settings tour with connected Wi-Fi, Bluetooth devices and Ethernet, General → About, Appearance and displays; web video and Music playback; Geekbench 7 result pages; the Final Cut Pro timeline; the App Store, Hackintool and About This Hack.

This is a system walkthrough. The benchmark figures below come from the separately archived XID 219510 runs, and the verified Final Cut H.264 export was tested on XID 211445. Intermittent Liquid Glass flicker remains under investigation. At the time of this video, native About This Mac and System Information were open issues; both now work following the December 3 fix reported above. General → About inside System Settings is shown working in the video.

### November 26, 2026 · Radeon VII benchmarks and Final Cut Pro

On the physical ASUS WS X299 Sage/10G, the Core i9-7980XE completed the single- and multi-core tests in both benchmark suites. The Radeon VII completed all eleven Geekbench 7 workloads under both Metal and OpenCL and rendered the full Cinebench Redshift scene over Metal. These results exercise CPU workloads, GPU compute through two APIs, and GPU rendering on the same Golden Gate installation.

The benchmark system ran macOS 27.2.1 (`26B131`) from APFS snapshot XID 219510 on the Samsung 970 PRO with RadeonBoost enabled. It has an 18-core, 36-thread Core i9-7980XE, 128 GB of DDR4 and a Radeon VII with 16 GB of VRAM.

| Benchmark | CPU single-core | CPU multi-core | Radeon VII Metal | Radeon VII OpenCL |
| --- | ---: | ---: | ---: | ---: |
| Geekbench 7.1.0 AVX2 | 1,419 | 14,776 | **66,929** | **54,120** |
| Cinebench 2024.1 | 69 | 1,482 | **4,658** (Redshift GPU render) | — |

- **Metal.** Geekbench used to abort in Background Blur because MPSGraph requested a Shared Placement Heap on the discrete Radeon VII. A helper loaded by the Radeon Metal userspace driver uses Private storage for that heap and its associated buffers at the two affected allocation sites. The original Geekbench app now completes the suite. A separate Metal check matched 256 RGBA pixels and 64 compute values against the CPU reference.
- **OpenGL and OpenCL.** A Mach-O subtype adjustment to the Radeon OpenGL plug-in restored accelerated RGB8 and RGB10 contexts and exposed the Radeon VII to OpenCL. We retained Golden Gate's OpenCL frontend and restored the AMD compiler chain and CVMS services from Tahoe `25G342`. The regular system services compiled and ran a test kernel on the Radeon VII, with all 256 output values matching the reference.
- **RadeonBoost.** Enabling it was the only EFI change between the two Geekbench 7.1.0 Metal runs on XID 219510. Metal went from **54,600 to 66,929 (+22.6%)**, and Background Blur went from **54.9 to 74.9 images/s**. An OpenCL A/B run on the same snapshot is pending.
- **Final Cut Pro Creator Studio 13.0 (460023).** On XID 211445, a separate Dock launcher with local administrator authorisation opened the Apple-signed Intel app. We imported a clip, played it in the timeline, exported H.264 with AAC and decoded all **5,121** frames of the export. At that time the regular launch hit a `dyld` path-resolution error; the December 3 EFI test above restored direct launch. Hardware encoding was unverified.

[November 26 screenshots](screenshots/README.md#november-26-radeon-vii-benchmarks-and-final-cut-pro) · [Hardware results and release checks](evidence/november-26-radeon-results.json)

### November 25, 2026 · Desktop, audio and Wi-Fi

This hardware follow-up covers Golden Gate 27.2.1 (`26B131`) on the same X299, Radeon VII and dedicated 970 PRO.

- **Finder, Dock and app icons are back.** We adapted StefanAlMare's Finder/IconServices, Dock, Option-key and Foundation desktop work. Our Radeon VII RenderBox adapter keeps Golden Gate's native blend shader and gives it a separate copy of the destination texture to read. The live IconServices service loaded the adapter, and rebuilding the affected per-user icon caches restored the app icons in the main account.
- **The desktop workflows we retested work again.** Finder copied and launched About This Hack from its DMG, the Intel ChatGPT app installed and ran with Codex, and Apple Account sign-in succeeded. KGP now uses Golden Gate directly for day-to-day work on the X299 port. Brave works through a dedicated Dock launcher with its own profile and `--disable-features=AperitifHelpers`. YouTube opens from the Dock as a Safari web app.
- **Optical audio works with SimpleHDA.** AppleHDA detected the Realtek ALC S1220A. We heard playback over optical S/PDIF on the Edifier 361S with **Digital Out** selected.
- **Broadcom Wi-Fi works in the SimpleBCM hardware test.** An X299 test build of laobamac's SimpleBCM 1.2.1 DEBUG joined WPA3-Personal on the BCM943602CDP with AppleVTD active. An HTTPS request bound to Wi-Fi interface `en5` returned HTTP 200 with successful TLS verification. iPhone 18 Pro Personal Hotspot also worked.
- **The Radeon VII still passes Metal render and compute tests.** The combined audio and Wi-Fi test boot returned all 256 RGBA pixels and 64 compute values correctly.

[![Restored application icons in Finder and Dock on the physical X299](screenshots/images/breaking-news/finder-dock-restored.png)](screenshots/images/breaking-news/finder-dock-restored.png)

[Watch the Finder, Dock and restored app icons on the physical X299](https://youtu.be/PfnWvd7GKYI)

<details>
<summary>SimpleHDA, Broadcom Wi-Fi and Personal Hotspot screenshots</summary>

| SimpleHDA and Digital Out | Broadcom Wi-Fi connected | iPhone 18 Pro Personal Hotspot |
| --- | --- | --- |
| [![Hackintool shows AppleHDA and the Sound menu lists Digital Out](screenshots/images/breaking-news/simplehda-digital-out.png)](screenshots/images/breaking-news/simplehda-digital-out.png) | [![Golden Gate and the connected Wi-Fi network in System Settings](screenshots/images/breaking-news/simplebcm-wifi-connected.png)](screenshots/images/breaking-news/simplebcm-wifi-connected.png) | [![iPhone 18 Pro Personal Hotspot selected in the Wi-Fi menu](screenshots/images/breaking-news/iphone-personal-hotspot.png)](screenshots/images/breaking-news/iphone-personal-hotspot.png) |

</details>

[All screenshots and test details](screenshots/README.md#november-25-hardware-follow-up) · [Releases](https://github.com/kgp-macPro/HAO-X299/releases)

## How the image was built

1. Stage the pinned Golden Gate `26B131` and Intel Tahoe `25G342` inputs, including the Tahoe KDK, Vega 20 kexts and Radeon Metal plug-in.
2. Boot Intel Tahoe Recovery in QEMU/HVF on the X299. Build the HAO runtime locally and assemble a virtual GPT/APFS image. Set the staged kext files to `root:wheel` so Tahoe's `kmutil` picks them up when linking BootKC and SystemKC.
3. Bind the X299 EFI to that build's BootKC. The tested boot path used the Tahoe APFS driver and HAO's AVX2 Cryptex setting. Boot the completed image in a separate Standard VGA guest, complete offline setup and verify FileVault status after restart.
4. Deploy the verified image to a dedicated Samsung 970 PRO, check the complete readback and GPT/APFS layout, then test the physical Radeon VII and devices. The published package supplies sources, a configuration template and evidence. Build and bind the EFI to your own output before testing. The physical deployment procedure writes a whole test disk.

[Intel build instructions](docs/BUILD.md) · [Intel Recovery VM inputs](docs/INTEL-RECOVERY-VM.md) · [QEMU x86_64/HVF source build](docs/QEMU-INTEL-HVF-BUILD.md) · [First hardware boot](docs/FIRST-BOOT.md) · [VM evidence and screenshots](screenshots/README.md#intel-build-and-installation-in-qemu)

## Contributors

- **KGP ([kgp-macPro](https://github.com/kgp-macPro))** led the X299 project, defined the build and test scope, supplied the system and reference EFI, and performed the physical hardware and Xcode 27.2/CLT 27.2 tests.
- **Codex** implemented the X299 build and verification work with KGP, including the recipe and EFI support, Intel build diagnostics, Vega 20 donor verification, the desktop adaptations, the Radeon VII RenderBox adapter, VM and hardware test tooling, the local Xcode 27.2/CLT 27.2 adaptation, and release preparation.
- **ChatGPT** helped interpret results and prepare the technical documentation.

## Community Credits

- **[artefvck](https://github.com/artefvck):** the [first user-reported successful
  Ryzen build reaching the desktop in this project](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md), on Ryzen 5 3400G
  with Navi 23 and Picasso, and the supplied screenshots. Thank you for the
  investigation and persistence. The announced Zen+ workaround is unreviewed;
  graphics/desktop post-installation and exact package qualification remain open.

- **[watchthelight / WTLIntelGfx/XeGfx](https://github.com/watchthelight-labs/WTLIntelGfx):**
  primary driver foundation for the separate [Core Ultra 8086:7d67 / 26B131 candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CORE-ULTRA-200S-7D67-BUILD.md).
  FreeBSD/LinuxKPI/i915, Intel, NullMoth's inherited carrier/display work,
  steelbrain/Metal2Vulkan, Mesa/ANV/libdrm, Khronos, LLVM/Rust/MacPorts and NVIDIA
  header authors retain their component credits and licenses. lythka/HAO,
  vit9696/Acidanthera, NullMoth/RenderBox and proshkin2019/Full-Sync retain their
  existing attribution. KGP/Codex implemented this HAO integration, namespaced
  carrier, scoped UI and offline checks. **Exact 26B131 binding retained; all
  hardware tests OPEN.** [License boundaries and source notices](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/tools/core_ultra/NOTICE.md).


- **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/):**
  The first [user-reported accelerated Navi 23 desktop](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
  on ASUS B360 / Core i5-8400 / RX 6600 XT / `26B131`, with a detailed working
  configuration, screenshot and follow-up documenting flicker-free operation,
  component hash inventories and synchronization activation. Thank you for sharing
  the result; this remains a user report of his local variant.
  Also reported the separate [Setup Assistant account-preparation workaround](docs/SETUP-BYPASS-USER-WORKAROUND.md),
  recorded with its limits and without changing the standard installation route.
  Also supplied the [LuLu 4.6.0 Tahoe-migration activation report](docs/DECEMBER-28-LULU-USER-REPORT.md) and its screenshot; thank you.


- **[mnfesq](https://www.insanelymac.com/forum/profile/270804-mnfesq/):** Kaby/UHD 630 reproducibility reports and the signature-allocation observation that enabled [exact offline reproduction and recovery](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#recover-the-reproduced-signature-reservation-variant). His Tahoe `25G5511c` completion report now confirms all four offline stages with unchanged final role/Full-Sync hashes, and his workflow reconstruction established the original X299 image baseline. His X299-origin image assembly now reports rc=0; final image/working-EFI review and physical ZBook tests remain pending.

- **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/):** Physical RX 6900 XT / Z370 testing of the shared MPSGraph/OpenCL fixes and [full-sync SDR result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md), with passing readbacks and benchmarks, retained scoped RenderBox and an explicit open responsiveness finding; HDR remains untested.

- **[dogansan](https://github.com/dogansan):** Physical Z790 / RX 6800 XT Golden Gate testing, snapshot hashes and graphics diagnostics, plus the sanitized OpenCL and MPSGraph source, builder and manifests in [HAO Graphics Stacks PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1). His [December 24 full-sync SDR test report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md) records flicker-free SDR with matching supplied 12/12 hashes, native/signature and activation output; HDR artifacts remain open. The separate X299 / Radeon VII results are documented above.

### Community testing and reports

Thank you to the community members whose hardware tests, reproducibility work
and diagnostic reports help improve these projects, including contributions
shared outside pull requests. The linked records retain their individual
verification limits.

- **[Doğan (dogansan)](https://github.com/dogansan):** Z790 / RX 6800 XT
  hardware testing, snapshot and signature checks, and graphics diagnostics;
  contributed the OpenCL/MPSGraph source, builder and manifests in
  [merged Graphics Stacks PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
  His [Full-Sync report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md)
  documents flicker-free SDR; HDR artifacts remain open.
- **[Mike (mnfesq)](https://www.insanelymac.com/forum/profile/270804-mnfesq/):**
  Kaby/UHD 630 build and signing reproducibility reports, preserved manifests
  and reconstruction of his X299-origin ZBook assembly. His signature-allocation
  observations helped establish the [recovery procedure](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md).
  His reduced shader-sampling test cases and compiler-crash evidence support
  the ongoing UHD 630 investigation; flicker-free desktop operation is not
  yet confirmed. [ZBook build and integration guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/ZBOOK-UHD630-BUILD.md).
- **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/):**
  detailed ASUS B360 / Core i5-8400 / RX 6600 XT `26B131` configuration,
  screenshots, installed hashes and activation output for his
  [flicker-free Navi 23 user report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md).
  His result uses Scoped RenderBox and his own dual weak-link synchronization
  and MPSGraph variant; he did not test our generic Full-Sync package. Also shared
  the [LuLu Tahoe-migration report](docs/DECEMBER-28-LULU-USER-REPORT.md) and
  the separate [Setup Assistant workaround](docs/SETUP-BYPASS-USER-WORKAROUND.md).
- **[artefvck](https://github.com/artefvck):** the
  [first user-reported Ryzen desktop milestone in these projects](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md),
  on Ryzen 5 3400G with Navi 23 and Picasso; supplied screenshots and
  investigated the Zen+ AvatarKit/VFX setup failure in
  [HAO-X299 issue #2](https://github.com/kgp-macPro/HAO-X299/issues/2).
  The announced Zen+ workaround is unreviewed and post-installation remains open.
- **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/):**
  Z370 / Core i9-9900K / RX 6900 XT hardware testing of MPSGraph, OpenCL,
  retained scoped RenderBox and Full-Sync, with readbacks, benchmarks and
  detailed performance/spindump investigations. His
  [Full-Sync user report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md)
  records flicker-free SDR; HDR is untested and desktop responsiveness is
  documented separately. His later [combined Continuity test](docs/JANUARY-2-GALISRULE-CONTINUITY.md)
  reports wireless AirDrop in both directions and repeated Apple Watch unlocks
  on the patched d25585f candidate; he also identified the pilot collector and
  maintenance-documentation issues.

## Upstream Credits

- **Common RDNA3 source and targeted ports:** **[Sunneva N. Mariu/RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext)** and **[NullMoth](https://github.com/nullmoth/nvidia-macos-driver)** provide the v0.5.0/GEN=3 foundation; **[Helemen7/RedNavi](https://github.com/Helemen7/RedNavi)** supplies selected BSD GC11 clear-state logic and **[leolivm/Vermilion](https://github.com/leolivm/vermilion)** selected canonical queue-address handling. AMD/Linux, Mesa/AddrLib, LLVM, vit9696/Acidanthera, lythka/HAO, NullMoth/RenderBox and proshkin2019/Full-Sync retain their component credits. KGP/Codex implemented the [common HAO source candidate, proof-gated UI integration and offline checks](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md). Original [notices and licenses](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/tools/rdna3/NOTICE.md) are retained; all Golden Gate RDNA3 hardware tests remain open.

- **[b00t0x and WhateverXe contributors](https://github.com/b00t0x/WhateverXe)** for WhateverXe 0.9.0, AppleIntelTGLCompat and [WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6), the foundation of the separate [experimental Iris Xe 9a49 HAO port](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/IRIS-XE-9A49-BUILD.md) and [four additional Tiger Lake/UHD 770 GG2 candidates](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/XE-LP-FAMILY-BUILD.md). Its inherited vit9696/WhateverGreen/Lilu/MacKernelSDK attribution and licenses are retained. KGP/Codex implemented the HAO kernel/userspace adaptation, exact owner/driver-start guards, scoped integration, tests and guide; physical Xe qualification remains open.

- **[Jeremy Legendre / TCCPlus](https://github.com/jslegendre/tccplus)** for the TCC.framework permission-management technique; **Dortania** for the missing-prompt configuration reference; and **[NullMoth / Liberator](https://github.com/nullmoth/liberator)** for the reviewed RuntimeCheck API reference. Our [app-scoped TCC source, exact physical reference and credits](tools/tcc/NOTICE.md) document the separate December 26 camera/audio permission repair.
- **[lythka](https://github.com/lythka) and the HAO contributors** for HAO Patcher and HAO Runtime, the foundation of this project. The HAO source patch retains its [MIT license](patches/HAO-Patcher.LICENSE) and [upstream notices](LICENSES/HAO-Patcher.NOTICE.md). [HAO Patcher](https://github.com/lythka/hao-patcher) · [HAO Runtime](https://github.com/lythka/hao-runtime)
- **[Acidanthera](https://github.com/acidanthera)** for [OpenCore](https://github.com/acidanthera/OpenCorePkg), [Lilu](https://github.com/acidanthera/Lilu), [AppleALC](https://github.com/acidanthera/AppleALC), [VirtualSMC](https://github.com/acidanthera/VirtualSMC), [CpuTscSync](https://github.com/acidanthera/CpuTscSync), [RTCMemoryFixup](https://github.com/acidanthera/RTCMemoryFixup), [RestrictEvents](https://github.com/acidanthera/RestrictEvents), [CryptexFixup](https://github.com/acidanthera/CryptexFixup), [FeatureUnlock](https://github.com/acidanthera/FeatureUnlock) and [WhateverGreen](https://github.com/acidanthera/WhateverGreen). VirtualSMC's SMCProcessor and SMCSuperIO plug-ins were loaded in our physical Golden Gate test. Its own credits name **[vit9696](https://github.com/vit9696)** for the software, **[07151129](https://github.com/07151129)** for co-development and **[joedmru](https://github.com/joedmru)** for Super I/O support. WhateverGreen is present but disabled in the currently documented EFI; KGP has also booted with it enabled.
- **[lvs1974](https://github.com/lvs1974)** for CpuTscSync and RTCMemoryFixup; **[khronokernel](https://github.com/khronokernel)** for the FeatureUnlock patch sets and CryptexFixup work. Our separate [FeatureUnlock-Tahoe 1.4.0 Screen-only release](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0) later restored visible Golden Gate Screen Mirroring on the physical X299.
- **[apfelnico](https://www.hackintosh-forum.de/user/34281-apfelnico/)** for the AGPMEnabler, X299SageSATA and ASMedia injectors in the reference EFI; **[AnV Software (Andy Vandijck)](https://github.com/andyvand/FixEDID)** for the historical LGUltraWide display injector (disabled for the [December 25 native-HDR result](docs/DECEMBER-25-NATIVE-HDR.md)); **[corpnewt](https://github.com/corpnewt)** for the [USBMap](https://github.com/corpnewt/USBMap) tool used to generate the board-specific USB mapping. Their authorship is recorded in the supplied kext metadata; KGP supplied the X299-specific map and reference EFI.
- **[Dortania](https://github.com/dortania)** for OpenCore Legacy Patcher and PatcherSupportPkg. [OpenCore Legacy Patcher](https://github.com/dortania/OpenCore-Legacy-Patcher)
- **[Mieze (Laura Müller)](https://github.com/Mieze)** for [IntelLucy](https://github.com/Mieze/IntelLucy), the driver providing Ethernet on this X299's onboard Intel X550-AT2 ports.
- **[QEMU](https://github.com/qemu)**, **[TianoCore/OVMF](https://github.com/tianocore)**, and **[Apple](https://github.com/apple)** for the virtualization, firmware, system and toolchain components used locally.
- **[Alexander Skula (0xCUB3)](https://github.com/0xCUB3), [perez987 (miliuco)](https://github.com/perez987) and the About This Hack contributors** for the app shown in the physical screenshot. [About This Hack](https://github.com/perez987/About-This-Hack) · [Original 2009-Nissan-Cube repository](https://github.com/2009-Nissan-Cube/About-This-Hack)
- **[StefanAlMare](https://github.com/StefanAlMare)** for the GoldenGate-MBP91 desktop work. We used the tested Tahoe `25G422` Finder/IconServices agent, reproduced the Dock and Option-key SkyLight adaptations and the Foundation `DateComponents` unit, and ported the compressed-APFS-hardlink fix. His [GoldenGate-HAO R3](https://github.com/StefanAlMare/GoldenGate-HAO) also showed `xcrun`, ARM64 LTO and CLT Python on his MacBookPro9,1, and provided a useful development-tool reference. His published R3 checkpoint still lists Xcode project builds and SwiftPM as open; our native Swift Build service, launcher and X299 project/CLT tests were built and verified separately. We did not copy his adapted binaries. [GoldenGate-MBP91 at the reviewed revision](https://github.com/StefanAlMare/GoldenGate-MBP91/tree/551b6c20184b103486b51aa9af90e77a1c874e7e)
- **[Xxz](https://github.com/tarekwasfy01)** for [Intel-Hao-Xcode27](https://github.com/tarekwasfy01/Intel-Hao-Xcode27---Xcode-27-on-Intel-MacOS-26). We used its patched `hao-embed` source to adapt locally obtained Xcode 27.2 and CLT 27.2 executables, and used its launcher experiment as a reference. Its Tahoe-specific installer and prebuilt HAO payload were not run on this Golden Gate X299. [Exact source revision and division of work](docs/DECEMBER-7-XCODE27-INTEL.md#origin-and-division-of-work).
- **[nullmoth](https://github.com/nullmoth)** for [Liberator](https://github.com/nullmoth/liberator). Our comparison with its Beta 8 global RenderBox approach informed the guarded Radeon VII process activation behind the December 6 widget and dynamic-icon result. We later ported its separate shader correction into the physical XID `482918` test snapshot; it preserved the widget result but did not eliminate Spotlight or AppleMonitorCenter flicker.
- **[proshkin2019](https://github.com/proshkin2019)** for publishing the
  [Liberator Community Kit ring-sync source](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840).
  Its separate `CoreDisplay Scanout` and `CoreDisplay Assembly` tracking
  informed our locally adapted Radeon VII trial. The X299 physical result
  is [documented separately](docs/DECEMBER-23-RINGSYNC-TRIAL.md); the
  upstream PolyForm Noncommercial terms still apply to the derived helper.
  The HAO adaptation of his [v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
  brought the [December 24 flicker-free transparent-Glass result](docs/DECEMBER-24-FLICKER-FREE-METAL.md)
  on Radeon VII/X299. Its queue, dual-ring, commit-time Managed synchronization
  and completed-wait mechanisms are credited to that upstream work; the
  HAO adaptation, build integration and verification were developed with Codex
  and physically tested by KGP. [Video demonstration](https://youtu.be/85fCpgX5zas).
- **[Cyberdevs](https://www.insanelymac.com/forum/topic/361492-esp-mounter/)** for developing and continuing to maintain [ESP Mounter](https://www.insanelymac.com/forum/files/file/1077-esp-mounter-ultimate-espefi-mounter/). We tested the unmodified application on the physical X299; it is not distributed in this repository. [Observed result and exception](docs/DECEMBER-9-PARAGON-ESP-UPDATE.md).
- **[Paragon Software](https://www.paragon-software.com/)** for the separately licensed proprietary NTFS for Mac and extFS for Mac applications and drivers used in the physical filesystem and GUI tests. We did not modify or redistribute their software.
- **[sapireli](https://github.com/sapireli)** for [AirPrint Bridge](https://github.com/sapireli/AirPrint_Bridge), used with macOS Printer Sharing to make the owner's ProXpress C2680FX available to an iPhone running iOS 27. The bridge is not distributed in this repository. [Office and printing evidence](screenshots/README.md#december-10-a-day-at-the-office).
- **[Hamrick Software](https://www.hamrick.com/)** for VueScan, used for the owner's network and duplex scan test with the ProXpress C2680FX. VueScan is not distributed in this repository.
- **[Sunneva N. Mariu / RX4Darwin contributors](https://github.com/RX4Darwin/AMDRadeonRDNA4)** for the v0.6.0 kernel, native Metal/runtime/display, firmware integration and compiler foundation of the [common RDNA4 HAO candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA4-FAMILY-BUILD.md). KGP/Codex implemented the HAO native PCI/KPI repairs, guards, Scoped RenderBox and Full-Sync integration and offline verification. Original component notices are retained; all Golden Gate RDNA4 hardware tests remain open.
- **[NullMoth Systems](https://github.com/nullmoth/nvidia-macos-driver)** for the separate Navi 22/24 research and the RDNA3 generation/IP/firmware groundwork used in the [common RDNA3 source candidate](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RDNA3-FAMILY-BUILD.md). All Golden Gate RDNA3 hardware tests remain open; the RDNA4 candidate is separate.
- **[laobamac (laobamac_yyds)](https://github.com/laobamac)** for SimpleHDA and SimpleBCM, the drivers used in the optical audio and Broadcom Wi-Fi hardware tests. [SimpleHDA](https://github.com/laobamac/SimpleHDA) · [SimpleBCM](https://github.com/laobamac/SimpleBCM)
- **[LorysMay](https://github.com/LorysMay)** for [AppleMonitorCenter](https://github.com/LorysMay/AppleMonitorCenter), the monitoring app used on this Golden Gate X299, and for his contributions to the Radeon VII SMU investigation and AMC telemetry support. [December 5 AMC results](#december-5-2026--breakthrough-applemonitorcenter-and-radeon-vii-power-telemetry)
- **[ChefKissInc](https://github.com/ChefKissInc)** and the SMCRadeonSensors contributors for the upstream sensor code from which [SMCRadeonSensors-RadeonVII](https://github.com/kgp-macPro/SMCRadeonSensors-RadeonVII) is derived.

[Source and component provenance](docs/PROVENANCE.md)

## Follow-up build tools

[Xcode 27.2 and Intel CLT 27.2](docs/DECEMBER-7-XCODE27-INTEL.md) · [Radeon VII OpenGL and OpenCL](tools/radeon-opencl/README.md) · [Radeon VII MPSGraph heap compatibility](tools/mpsgraph-heap/README.md) · [Optional RadeonBoost comparison](efi/README.md#optional-radeonboost-comparison)

[Desktop profile](tools/desktop-profile/README.md) · [Radeon VII RenderBox adapter](tools/renderbox/README.md) · [Per-user icon-cache recovery](tools/icon-cache/README.md) · [APFS live-patch regression](tools/apfs-livepatch/README.md) · [EFI configuration](efi/README.md)
