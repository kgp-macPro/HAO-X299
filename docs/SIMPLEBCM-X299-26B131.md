# SimpleBCM 1.2.1: exact X299 26B131 source delta

This is the **local X299 Debug profile** used for the BCM943602CDP on the
physical Golden Gate 27.2.1 (`26B131`) system. The Wi-Fi driver and its
general Golden Gate, AWDL and Internet Sharing implementations are by
[laobamac and SimpleBCM contributors](https://github.com/laobamac/SimpleBCM).
Our [eight-file source patch](../patches/simplebcm-x299-26B131.patch) is the
exact delta between their [v1.2.1 source commit `ced5aa3`](https://github.com/laobamac/SimpleBCM/commit/ced5aa3795023e2a5698ed2e70fd95536377995e)
and the local X299 Debug source commit `74b43f647398505b5968b517019451a5548fe5b6`.
It adds a build-limited native ABI profile; it is **not** a replacement for
the upstream wireless implementation.

## Why a local profile was needed

The upstream v1.2.1 Golden Gate profile targeted `26B123`. On the X299
`26B131` BootKC, SimpleBCM reported `UnsupportedNativeSkywalk`. The measured
`IOSkywalkEthernetInterface` table has 353 slots rather than 358, and a
guarded method entry at offset `0xA50` differs. Our patch makes the native
reference generator use the exact X299 BootKC only when
`SIMPLEBCM_X299_BOOTKC` is set, adds the `GoldenGateX299` profile, and reports
the failed Skywalk guard more precisely. It refuses Release and packaging
actions in this mode. The upstream four profiles remain the default.

The input is the locally obtained `26B131` BootKC with SHA-256
`cd16f7f9b706916fddcfa22e560b5c8c2e33bb5dd717872a84492defd9b28d5d`.
The matching native IOSkywalkFamily UUID is
`A6EDB8DB-175B-3A49-8919-5769FCDB6BED`; IO80211Family is
`4C2B4969-2B92-3646-9512-C1769BE0F9A4`. A different BootKC is rejected.
The tested kext executable has SHA-256
`d6408ebbe6c3a0d2091fdb0b9aa12041ac98f24020f98cab4eeb4b2bb4a6fdbb`
and Mach-O UUID `0FC034C6-5BD3-37F1-A529-E18C4039C6C5`. It is not
distributed here.

## Rebuild and compare

Clone SimpleBCM, check out the upstream commit above, apply the exact patch,
and obtain the **matching BootKC from your own test installation**:

```sh
git clone https://github.com/laobamac/SimpleBCM.git simplebcm-x299
cd simplebcm-x299
git checkout --detach ced5aa3795023e2a5698ed2e70fd95536377995e
git apply --check /path/to/HAO-X299/patches/simplebcm-x299-26B131.patch
git apply /path/to/HAO-X299/patches/simplebcm-x299-26B131.patch
python3 -B Tools/bootstrap.py
python3 -B Tools/check.py
mkdir -p build/tmp
export TMPDIR="$PWD/build/tmp"
export SIMPLEBCM_X299_BOOTKC=/path/to/matching/BootKernelExtensions.kc
python3 -B Tools/native_abi.py verify --system GoldenGateX299
python3 -B Tools/build.py build --configuration Debug
```

The patch passed `git apply --check` against the retained clean v1.2.1
checkout. The build's `Validation-Debug.json` records its output digest,
Mach-O UUID and native ABI checks. Build output can differ with toolchain and
signing inputs; compare your manifest and the loaded UUID rather than assume
byte identity. The [EFI integration notes](../efi/README.md#optional-simplebcm-compatibility)
cover the single Darwin-27 entry, native IOSkywalkFamily/IO80211Family,
AppleVTD and competing legacy injectors. The private EFI, BootKC and Apple
drivers are not published as source.

## Physical scope

**Additional contributor report, documented January 2:** the same pinned
profile was selected for galisrule after his BootKC and native-family UUIDs
matched. He reports working Wi-Fi/AWDL, six wireless AirDrop transfers and
four Watch unlocks with the [combined patched d25585f candidate](JANUARY-2-GALISRULE-CONTINUITY.md).
This is an additional BCM4360 result. It does not isolate the driver from the
Runtime changes or establish that replacing his original 1.2.2 was necessary.

On this machine the kext bound the BCM943602CDP as `AirPort_BrcmNIC` on `en5`.
A WPA3-Personal Wi-Fi join and interface-bound HTTPS test passed separately
from Ethernet. The working wireless setup was used for AirDrop discovery,
Handoff, Personal Hotspot and wireless Continuity Camera. The iPhone also
joined a WPA2-Personal Ethernet-to-Wi-Fi Internet Sharing network hosted by
the X299 and loaded the public GitHub page with cellular data disabled.
Those are [distinct physical tests](../README.md#continuity-and-remaining-issues),
not evidence that the X299 profile alone fixed every Continuity service.
Outgoing AirDrop required two additional [HAO runtime ABI corrections](DECEMBER-11-AIRDROP-HAO.md);
Apple Watch Unlock required a later [HAO identity-library correction](DECEMBER-11-APPLE-WATCH-UNLOCK.md);
X299-to-MacBook Pro Screen Mirroring used a separate
[FeatureUnlock-Tahoe Screen build](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0);
and wireless Continuity Camera required a [macOS host preference](DECEMBER-12-CONTINUITY-CAMERA.md).
Two-way AirPlay worked on the corrected HAO runtime, but no isolated AirPlay
source change was established. See the [fix and source index](FIX-SOURCE-INDEX.md)
for the exact source and evidence boundary of every service.
