# Progress toward HAO-X299 experimental.4

**Status, December 7, 2026:** this is a physical-test inventory for the ASUS
WS X299 Sage/10G, Core i9-7980XE and Radeon VII running macOS 27.2.1 Golden
Gate (`26B131`). The [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4)
publishes a [credential-free combined EFI candidate](../efi/experimental4/README.md)
and the current documentation. Its exact package has not had a physical
boot regression. A complete System/EFI/Data installation package still needs
a reproducible assembly receipt.
Results on this machine are not a general compatibility claim.

## Already established by experimental.3

The [experimental.3 release](../RELEASE-NOTES.md) documented these X299
results. Its archive supplies sources, tools, evidence and a sanitised EFI
**template**; it does not contain a complete machine-specific EFI or the
third-party kext binaries.

1. HAO-based Golden Gate assembly, OpenCore/BootKC binding and physical 970 PRO
   boot, with the X299 recipe, Tahoe donors and Intel Recovery workflow.
2. Radeon VII Metal render and compute, accelerated OpenGL contexts and OpenCL
   compilation/execution. The MPSGraph heap correction let Geekbench 7 Metal
   complete; the OpenCL overlay restored the AMD compiler chain. Geekbench 7
   Metal/OpenCL and Cinebench Redshift results were measured on the earlier
   benchmark snapshot.
3. Optional RadeonBoost comparison: the same-snapshot Geekbench Metal score
   rose from 54,600 to 66,929 when it was enabled. The .3 template leaves it
   disabled and does not include its binary.
4. Finder, Dock, icons and normal desktop use through StefanAlMare-derived
   desktop work, a Radeon VII RenderBox correction and icon-cache recovery.
   Apple Account sign-in and the Intel ChatGPT/Codex app also worked.
5. SimpleHDA/AppleALC optical S/PDIF on the Realtek ALC S1220A; laobamac's
   SimpleBCM test build connected the Broadcom card to WPA3 Wi-Fi and an iPhone
   Personal Hotspot. IntelLucy Ethernet, Bluetooth keyboard/mouse and a
   physical sleep/wake test were also documented. SimpleHDA is enabled in the
   .3 template; SimpleBCM is disabled there and needed a matched local build.
6. Early Brave and YouTube launch paths, plus a dedicated Final Cut Pro
   launcher with timeline playback and an H.264/AAC export.
7. A compressed-APFS-hardlink correction in the local HAO live-patch tool,
   verified on a disposable APFS test volume.

## Physical progress after experimental.3

1. **About This Hack 5.3.0:** the app reports the Radeon VII/Metal 3, display,
   storage, SimpleHDA audio, IntelLucy Ethernet, SimpleBCM Wi-Fi and native
   Bluetooth on the X299. This is an upstream app integrated and documented
   here, not a new HAO kernel patch.
2. **Brave startup:** a per-user guard corrects occasional hidden browser
   starts that omit the compatibility flag. The controlled reproduction and
   later real replacements were logged; its files live outside the System
   snapshot and EFI.
3. **Native System Information and About This Mac:** corrected app signing and
   HAO Intel/ARM binding let both Apple windows open on the physical X299.
4. **Titan Ridge Thunderbolt:** System Information shows the controller and a
   connected LaCie drive at 10 Gb/s. The owner confirmed cold boot, warm
   restart and hotplug operation.
5. **Direct app launch:** removing `amfi_force_policy=8` from the tested EFI
   let the original WhatsApp, Final Cut Pro and GarageBand apps start without
   their earlier dedicated launchers. A narrower security-policy replacement
   remains open.
6. **Control Center:** the matching HAO runtime together with 1,895 interface
   and thunk files restored its panel and Wi-Fi/Bluetooth controls. Updating
   only the runtime libraries had not solved the crash.
7. **Weather:** a Radeon VII ASTC texture adapter restored the native app,
   including forecasts, alerts, air quality and the interactive precipitation
   map. The later global RenderBox correction restored the desktop widgets.
8. **Freeform:** a guarded HAO Swift value-borrow correction stopped the board
   crash. The owner reports regular use; the latest System snapshot passed a
   targeted physical regression check.
9. **Wi-Fi and Bluetooth menu bar symbols:** a scoped Radeon VII RenderBox
   destination-read correction made both visible while Control Center and
   their menus remained usable. The Wi-Fi image is currently a connection
   glyph rather than familiar Wi-Fi arcs.
10. **Maps and applications:** Maps 3D was retested earlier. A later Maps
    launch failure reproduced with and without the separate Liberator shader.
    On XID `493596`, the global RenderBox adapter skips Maps; the runtime
    log confirmed that exception, and the owner reports that searches, map
    movement and repeated openings work while widgets remain functional.
    [Maps A/B and exact scope](DECEMBER-6-MAPS-RENDERBOX.md). The owner reports that
    installed standard and third-party apps used on this X299 are running,
    while Games/`gamed` remains limited. A December 6 inventory found 91
    visible application entries across the system, `/Applications` and the
    user's Applications directory. This is an owner-use report, not 91
    feature-by-feature app certifications. See the [app status page](APP-COMPATIBILITY.md).
11. **VirtualSMC sensor plug-ins:** upstream `SMCProcessor` and `SMCSuperIO`
    1.3.8 were loaded in the physical sensor EFI and provide CPU temperature
    and system-fan SMC readings. Both are disabled in the .3 template and
    enabled in the private experimental.4 EFI candidate.
12. **SMCRadeonSensors-RadeonVII and AppleMonitorCenter:** the Radeon VII
    sensor work provides observed GPU load, temperature, clocks, zero fan RPM
    on this water-cooled card, and power. Together with the VirtualSMC
    plug-ins, [AMC](https://github.com/LorysMay/AppleMonitorCenter) shows CPU,
    GPU, RAM, network, SSD and fan telemetry. The 2.5.2 startup-order source
    correction had a physical source-equivalent pre-release test; the exact
    packaged binary in the combined .4 EFI still needs a regression boot.
    [AMC report and screenshots](../README.md#december-5-2026--breakthrough-applemonitorcenter-and-radeon-vii-power-telemetry).
13. **Screen Mirroring:** the separate [FeatureUnlock-Tahoe 1.4.0 Screen-only
    release](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0)
    physically loaded on Golden Gate with `-cdfxscreen` applied and verified.
    New photographs show visible X299 → MacBook Pro M1 mirroring and the
    reverse direction. This is not a Sidecar result; the combined .4 EFI
    still needs its own boot check.
14. **Radeon VII hardware video encoding:** restoring the missing
    `AMDRadeonVADriver2` module from the owner's pinned Tahoe donor cache to
    `/Library/GPUBundles` let VideoToolbox hardware-encode a real test frame
    in each of H.264 and HEVC. VideoProc now reports both codecs available.
    The Apple-derived binary is private and will not be published. [Technical
    record](DECEMBER-6-VIDEO-CODEC.md).
15. **TCP PRR panic mitigation:** a build-limited launchd guard disables the
    PRR path associated with repeated divide faults. An additional
    three-entry EFI patch candidate was booted in an earlier physical A/B
    test but has not proved its rare branch or a Games correction. Treat
    this as experimental mitigation, not a completed Games fix.
16. **Widgets and Calendar Dock date:** the XID `465063` global Radeon VII
    RenderBox adapter, developed after comparison with nullmoth's Liberator
    Beta 8, reached Dock, `chronod` and widget extensions. The owner confirms
    that every widget available under “Widgets” and all dynamic app icons now
    work in this physical session. Restoring the
    earlier per-user Calendar `dock-extra` setting to `true` exposed the
    current-day **Sun 6** Dock tile. No Calendar app-bundle file, donor plug-in,
    EFI or Liberator shader variant was changed for this result. [Physical
    screenshots, technical record and credits](DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md).
17. **Liquid Glass:** the owner now observes remaining flicker in Spotlight
    and AMC. The broader desktop is substantially improved, but a final
    correction for those two surfaces remains open.
18. **Liberator RenderBox shader A/B:** after the XID `465063` widget result,
    we ported Liberator Beta 8's separate shader correction into a new physical
    System test snapshot, XID `482918`. The postboot check verified the active
    snapshot and all 1,939 registered System file hashes. Widgets and dynamic
    app icons remain functional. Spotlight flicker returns after repeated
    openings, and AMC still flickers, so the shader change is not a completed
    Liquid Glass fix. The later stability A/B below is why we currently advise
    omitting this separate shader variant on the Radeon VII.
    [Exact scope and attribution](DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md#later-liberator-shader-ab).
19. **Maps-specific RenderBox activation:** the XID `493596` candidate
    inherits the shader from rebuilt XID `490063`, but excludes the Maps
    executable from the global RenderBox adapter. Exactly three RenderBox
    framework files changed relative to XID `490063`; the shader binary,
    EFI and Maps app data were unchanged. The postboot check passed all 1,939
    registered System files, and the owner confirms working Maps and widgets.
    Spotlight and AMC flicker remain. [Technical record](DECEMBER-6-MAPS-RENDERBOX.md).

## Shader stability A/B on December 7

After the owner reported an overnight WindowServer crash and system-wide lag
affecting Internet use, System Settings and other UI on shader-bearing XID
`493596`, we compared a new System snapshot, XID `507545`
(`60DF88BB-0020-4AC8-AD79-EB5E3078077E`). It retains
the exact Maps-specific `rbfix.dylib` from XID `493596` and restores the
original RenderBox `default.metallib`; only that library, the RenderBox
executable's code signature and `CodeResources` differ from XID `493596`.
The postboot check verified XID `507545` active, all 1,939 registered System
file hashes and fallback XID `493596`. The owner reports immediate restoration
of responsiveness and stability without the shader. This controlled A/B
strongly implicates the separate shader variant on this Radeon VII build.
Observation over several hours is still pending, and the exact cause of the
WindowServer crash has not been independently established. The shader was
ported byte-for-byte from Liberator Beta 8's table and loaded successfully
in a prior test, but it
did not fix the visible flicker. **For this Radeon VII build, omit the separate
Liberator shader variant for now.** The widget and dynamic-icon breakthrough
predated it. The published EFI archive contains no Apple-derived shader binary.

## Release boundary and remaining work

The verified widget baseline is System snapshot XID `465063`; the December 7
shaderless comparison was XID `507545`, with the Maps candidate XID `493596`
as its direct fallback. A later RenderBox compatibility snapshot, XID
`553329`, booted for the [December 9 filesystem test](DECEMBER-9-FILESYSTEMS.md),
with XID `507545` as its direct fallback. The owner confirmed Maps, Brave and
the YouTube helper on XID `553329`; at that checkpoint, the extFS main app
window still did not open. A later guarded XID `573426` snapshot fixed the
[extFS main window and confirmed ESP Mounter](DECEMBER-9-PARAGON-ESP-UPDATE.md),
with XID `553329` as its direct fallback.
The physical installation also
depends on the tested EFI and separate Data/per-user files (including the AMD video module,
Dock setting and startup guards). The prepared combined experimental.4 EFI enables
SimpleHDA, SimpleBCM, VirtualSMC, SMCProcessor, SMCSuperIO,
SMCRadeonSensors-RadeonVII, RadeonBoost and FeatureUnlock 1.4.0;
WhateverGreen remains disabled. The [sanitised candidate archive](../efi/experimental4/README.md)
contains the exact packaged 2.5.2 sensor and FeatureUnlock-Tahoe 1.4.0,
with placeholder SMBIOS fields, verified hashes and an OpenCore validation
pass. The exact combined EFI has not been booted on the physical machine.
A complete experimental.4 System/EFI/Data archive and reproducible assembly
receipt are not yet ready.

Games/`gamed` and the residual Spotlight/AMC flicker remain open. AirDrop file
transfers, Continuity Camera and
MX Brio capture had not passed the earlier physical tests; [FaceTime video later worked after the December 10 USB host patch](DECEMBER-10-USB-HOST-BUFFER.md). Long hardware
video export, direct decode and AMD VA persistence after reboot also remain
to be checked. These feature-level boundaries do not contradict the owner's
report that the installed apps used day to day now run.

**Later result, December 11:** [Two-way AirDrop now works](DECEMBER-11-AIRDROP-HAO.md) on the physical X299 in the tested transfers after two HAO runtime corrections. The earlier AirDrop statement above describes the experimental.4 release checkpoint, not the current physical installation.

**Further December 12 result:** [Wireless Continuity Camera live video now works in QuickTime and FaceTime](DECEMBER-12-CONTINUITY-CAMERA.md) on the physical X299 after enabling a disabled macOS host setting. This is a later result on the current installation, not a retroactive claim for the experimental.4 package.

**Further December 11 result:** [AirPlay movie playback now works with picture and sound in both directions](DECEMBER-11-TWO-WAY-AIRPLAY.md) between the X299 and MacBook Pro M1 in the observed tests. The older failure above remains part of the release history; this is a later physical result on the corrected HAO runtime.
