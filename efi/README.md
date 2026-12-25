# X299 OpenCore configuration template

**Current LG display correction — December 25:** the tested LG 34WK95U-W (macOS display name: LG HDR 5K) uses
native EDID with `LGUltraWide.kext` disabled and original RadeonBoost retained.
The historical template/archive identities below are unchanged. Apply the
[one-flag private-EFI delta](lg-native-hdr.patch) before registering a new
build, or follow the [existing-EFI procedure](../docs/DECEMBER-25-NATIVE-HDR.md).
This restores owner-tested artifact-free HDR/SDR switching on XID 972053;
it is not a blanket setting for other monitors.

**experimental.4 update:** A separate [credential-free combined EFI
candidate](experimental4/README.md) is available with FeatureUnlock-Tahoe
1.4.0 and SMCRadeonSensors-RadeonVII 2.5.2. The template below remains the
experimental.3 source-kit configuration and does not describe the exact
combined .4 candidate. The .4 archive has passed static validation but not
a physical boot regression of that exact package.

The template retains `MacPro7,1` and the tested physical boot settings. Replace these OpenCore placeholders in a private working copy before use.

| Field in `PlatformInfo → Generic` | Published placeholder | Local replacement |
| --- | --- | --- |
| `SystemSerialNumber` | `SERIAL000000` | Your own MacPro7,1 system serial |
| `MLB` | `00000000000000000` | Your own board serial |
| `SystemUUID` | `00000000-0000-0000-0000-000000000000` | Your own system UUID |
| `ROM` | `000000000000` | Your own six-byte Data value, shown here in hex |

Keep a single copy of each placeholder field. Supply the ACPI tables, port map, OpenCore 1.0.5 drivers and kexts from your local build inputs. The [dependency inventory](../evidence/efi-template-dependencies.json) lists their paths. The template directory contains the configuration and picker visibility setting.

The kernel patch entries represent the tested BootKC. Regenerate them with HAO's binder for each newly linked collection and validate with matching OpenCore 1.0.5 `ocvalidate`. Keep the existing Tahoe FileVault guard limited to Darwin 21–25. Select **Later** in the Golden Gate FileVault prompt. The tested boot path used Tahoe's `apfs_aligned.efi`, APFS `GlobalConnect` and `-crypt_force_avx`. The desktop baseline had WhateverGreen and RadeonBoost disabled.

For the first Golden Gate setup, the published template and experimental.4
candidate omit `prev-lang:kbd` from `NVRAM/Add` and include it once in
`NVRAM/Delete` under Apple's NVRAM GUID. Preserve that setting in your private
EFI; otherwise the Language Chooser may not appear. See the
[first-boot steps](../docs/FIRST-BOOT.md).

## Local inputs and BootKC binding

Supply matching OpenCore 1.0.5 `BOOTx64.efi`, `OpenCore.efi`, `OpenRuntime.efi`, `OpenCanopy.efi`, its resources, HfsPlus and the Tahoe APFS driver. Bring compatible ACPI tables, a board-specific USB map, and the enabled local kext bundles listed in the dependency inventory, including Lilu, VirtualSMC, CpuTscSync, RTCMemoryFixup, IntelLucy, AGPMEnabler, RestrictEvents, the board and display injectors, CryptexFixup, IntelCommpage and HaoExec. Confirm each device path and board table before enabling its entry.

The four early VM/page-alias XNU patches and the HAO AMFI patch are bound by HAO against the newly linked BootKC. Regenerate them and stamp HaoExec with the matching build inputs. The existing Tahoe-compatible guards and patch entries have their own kernel ranges. Use `plutil -lint` and OpenCore 1.0.5 `ocvalidate` on the final EFI. [Collection binding evidence](../evidence/collection-binding.json) · [Assembly guide](../docs/BUILD.md)

## SimpleHDA 1.0.2 and optical audio

The tested release variant loads Lilu 1.7.2, AppleALC 1.9.8 and SimpleHDA 1.0.2 RELEASE in that order, with `DisableLinkeditJettison`, `shda-lang=en`, and a Darwin 27 range for SimpleHDA. Supply those bundles locally. The enabled board HDEF SSDT must provide input `layout-id` 2 at the X299 HDEF path. Select **Digital Out** in Sound and play known audio. The test confirmed audible two-channel optical S/PDIF at 44.1 kHz through the Realtek ALC S1220A and Edifier 361S. Internal Speakers and Line Out were listed. [SimpleHDA 1.0.2 release](https://github.com/laobamac/SimpleHDA/releases/tag/v1.0.2) · [Selected hardware results](../evidence/desktop-follow-up.json)

## Optional SimpleBCM compatibility

The template leaves SimpleBCM disabled. The hardware test used laobamac's SimpleBCM 1.2.1 with a local 26B131 DEBUG profile at `74b43f647398505b5968b517019451a5548fe5b6`, bound to the matching local BootKC. Keep that binary local. Enable its single Darwin-27 entry only when you have verified a matched build. Keep AppleVTD active for this tested Wi-Fi configuration (`DisableIoMapper=false`), use native IOSkywalkFamily and IO80211Family, and leave the competing legacy injectors disabled. See the [exact X299 source delta and build notes](../docs/SIMPLEBCM-X299-26B131.md), [hardware and Continuity results](../README.md#continuity-and-remaining-issues) and [SimpleBCM release](https://github.com/laobamac/SimpleBCM/releases/tag/v1.2.1). Driver development belongs in laobamac's project.

## Optional RadeonBoost comparison

The sanitised template carries the disabled `RadeonBoost.kext` entry. For the tested Radeon VII comparison, supply the original RadeonBoost 1.3 bundle credited to CMMChris (ChinaMobileMag) as a local input and apply the [single-flag delta](radeonboost.patch) to a separate copy of the source kit. Alternatively, set `Enabled = true` on the RadeonBoost entry in a private configuration. Validate the resulting EFI with OpenCore 1.0.5 `ocvalidate`.

The only EFI change between the two observed Geekbench 7.1.0 Metal runs was the RadeonBoost enable flag. Both runs used 26B131 on XID 219510 with the same kernel collections. Metal rose from 54,600 to 66,929 (+22.6%). The OpenCL comparison against an earlier system build is a separate historical result. [Benchmark and hardware evidence](../evidence/november-26-radeon-results.json)

For the later [December 25 HDR result](../docs/DECEMBER-25-NATIVE-HDR.md),
RadeonBoost remains original and enabled; the successful change is disabling
the legacy LG EDID override. Removing its workload-policy property alone did
not restore HDR and was reverted. No new benchmark result is implied.
