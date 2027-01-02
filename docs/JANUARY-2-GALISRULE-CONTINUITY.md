# Galisrule: wireless AirDrop and Apple Watch on the patched d25585f Runtime

**Documented January 2, 2027 · Physical tester report.**
Thank you, [galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/),
for testing the combined candidate and identifying two support-package issues.
He reports **3/3 wireless transfers in each direction, 4/4 Apple Watch unlocks
and about twelve hours without a new sharingd crash**, including restarts.

The written report was relayed privately to KGP. The cleaned results archive
has not yet been reviewed here. The wireless tests occurred after the captured
log window; these are tester observations, not a maintainer replay or an
independently reviewed wireless trace. The
[machine-readable record](../evidence/galisrule-continuity-d25585f-user-report.json)
separates package provenance from reported installed results.

## Configuration and candidate

| Item | Tested or reported scope |
| --- | --- |
| Platform | Gigabyte Z370 / Core i9-9900K / RX 6900 XT; Golden Gate 27.2.1, `26B131`, now on NVMe |
| Wireless baseline | Broadcom BCM4360, PCI `14e4:43a0`, Apple subsystem `106b:0111`; USB BCM20702B0 Bluetooth |
| Wi-Fi candidate | Our [SimpleBCM 1.2.1 GoldenGateX299 Debug profile](SIMPLEBCM-X299-26B131.md), adapted from laobamac's source; booted from the prepared USB EFI |
| Runtime base | Exact `d25585f7d4ad1215953fc0ee2fe9876c339e5944` |
| Runtime deltas | [AirDrop 0003](../patches/0003-hao-runtime-airdrop-26B131.patch), then [Watch 0004](../patches/0004-hao-applekeystore-selector57-26B131.patch); no separate Freeform delta |
| New functional System files | Only `/usr/lib/hao/libhao.dylib` and `/usr/lib/hao/libhao_identity.dylib` |
| Retained | Existing graphics, scoped RenderBox, Full-Sync and desktop configuration; original EFI preserved separately |

His supplied BootKC hash and native network-family UUIDs match the exact ABI
profile in the SimpleBCM source record. This establishes candidate input
selection, not support for other kernel collections. He reports prepare and
install completed without STOP, then postboot verification printed **Combined
candidate verified**, including the custom SimpleBCM check. The candidate
and recorded fallback remain present.

## Reported hardware results

| Check | Result |
| --- | --- |
| Wi-Fi / AWDL | Connected, `awdl0` active; no problems noticed during the day |
| iPhone → Mac, USB disconnected | **3/3**; tester reports traffic on `awdl0` |
| Mac → iPhone, USB disconnected | **3/3** |
| Apple Watch Unlock | **4/4**, after the initial password login |
| Two logged Watch attempts | Tester reports `errorCode 0`, approximately 1.7 seconds, including AWDL ranging |
| Selector-57 adaptation | Compatibility notice reported in sharingd |
| Stability | About twelve hours without a sharingd crash, including restarts; no regressions noticed |

Earlier transfers included 6/6 Mac → iPhone and 5/5 iPhone → Mac after one
initial failed attempt without a sharingd crash. At least the last earlier
transfer had USB connected and the log identified `directWired`. Those results
are **not** counted as wireless validation. He repeated the six transfers above
with the iPhone unplugged to resolve that ambiguity.

The preceding unpatched Runtime had repeated `swift_errorRetain` /
`objc_retain(0x2)` sharingd crashes. The new observation supports the combined
adaptation. It does not isolate each component: a comparison with the original
SimpleBCM 1.2.2 is not required to establish that the combination works and
has not been requested at this stage.

## Source and build boundary

This separate d25585f candidate applies 0003 and 0004 directly, retaining its
existing interface units and launcher. The historical
[Freeform → AirDrop → Watch chain](../patches/README.md) for the audited older
X299 source keeps its own inputs and physical results. This newer test does
not qualify Freeform, AirPlay, Continuity Camera or every ABI on d25585f.

| Candidate file | Expected retained build output SHA-256 |
| --- | --- |
| `libhao.dylib` | `b07fc5cde6e067898b1f2e347a666fa216ba112795234a1c98dba994b7d5f360` |
| `libhao_identity.dylib` | `5622a92127c47d9b3b3545a86d8bba7af137cf7cc0c6dbb508ffb96a098b8643` |
| SimpleBCM executable | `d6408ebbe6c3a0d2091fdb0b9aa12041ac98f24020f98cab4eeb4b2bb4a6fdbb` |

These are package/build identities, **not newly collected installed hashes**.
Postboot verification is reported by the tester. The private binary archive,
EFI, BootKC and raw diagnostics are not distributed here. The daily X299 and
published reference packages are unchanged.

## Support update: collector and rollback guidance

The v1 pilot collector copied sharingd messages and crash reports without
content filtering. Such messages may contain device identifiers and pairing
data. Its output must remain private; the tester prepared a cleaned copy.
No raw report is included here.

The separate [support update 1.1](../tools/continuity-support/README.md)
replaces collection with a fixed-field summary and no raw logs or crash files.
It corrects the maintenance instructions: the existing snapshot helper checks
the **current boot's** required CSR bits even under Tahoe. An ordinary
SIP-enabled Tahoe boot is refused. The guard is retained.

An existing fallback and successful deployment do not qualify an offline
maintenance rollback. No security change or rollback test is requested from
the successful tester. An independently usable recovery route remains a
prerequisite before any further deployment is proposed. Use the support update
outside the immutable original package and state; it has no driver, Runtime
payload or installer and requires no reinstall.

## Credits and remaining scope

[lythka and contributors](https://github.com/lythka/hao-runtime) provide HAO
Runtime. [laobamac and contributors](https://github.com/laobamac/SimpleBCM)
provide SimpleBCM and its wireless implementation. KGP/Codex prepared the ABI
profile, scoped Runtime adaptations and combined pilot. Galisrule provided
the additional hardware test and identified the support-package issues.

Longer reliability, explicit sleep/wake unlock cycles, an original-driver
comparison, full rollback and other builds/cards remain separate tests.
The [earlier Runtime performance report](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/GALISRULE-RUNTIME-PERFORMANCE.md)
describes the unpatched baseline; these results belong to the later patched
candidate and add no GPU benchmark or HDR qualification.
