# Apple Watch Unlock on physical Golden Gate X299 — 11 December 2026

**Later contributor result, documented January 2:** [Galisrule reports 4/4
Watch unlocks](JANUARY-2-GALISRULE-CONTINUITY.md) on the separate combined
d25585f/BCM4360 candidate, alongside wireless AirDrop in both directions.
This does not replace the original X299 observation below or establish
long-term or explicit sleep/wake reliability on either system.

**Observed result:** After booting the guarded test snapshot and logging in once with a password, the owner locked the physical X299 and unlocked it with the paired, unlocked Apple Watch. The Watch displayed “Mac Pro – Mit dieser Apple Watch entsperrt.” This is one confirmed physical unlock on macOS Golden Gate 27.2.1 (`26B131`), not a reliability test or a universal patch.

[![Apple Watch showing that it unlocked the physical X299 Mac Pro](../screenshots/images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)](../screenshots/images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)

## The failure

Before the fix, the Watch was paired, unlocked, close to the X299, and could unlock the owner's MacBook Pro. The Apple Watch switch was enabled on the X299. `sharingd` discovered and connected to the Watch over BLE, but AutoUnlock returned `SFAutoUnlockErrorDomain Code=128`; the AppleKeyStore user client returned `e00002c2` (`kIOReturnBadArgument`) for selector **57**. Recreating the two local AutoUnlock cache plists did not resolve it; synchronized keychain entries were left alone.

The installed Intel `AppleKeyStore.kext` was byte-identical to the Tahoe 26.7.3 donor. Disassembly of that driver showed an exact **one-scalar-input** check for selector 57; any other count returns `kIOReturnBadArgument` before the remote peer key is inspected. Golden Gate 27.2's x86_64 `AppleKeyStore.framework` passes **two** scalar inputs even on its legacy `_aks_remote_peer_get_state` path. The second scalar on that path is zero. Its `_aks_remote_peer_get_state_v2` path uses a nonzero second scalar. This mismatch accounts for the observed kernel error; the successful physical unlock is separate evidence that the scoped translation completes the workflow on this installation.

## Exact HAO change

[Patch 0004](../patches/0004-hao-applekeystore-selector57-26B131.patch) is the unified source diff **against the HAO source after [the two AirDrop corrections in patch 0003](../patches/0003-hao-runtime-airdrop-26B131.patch)**. It changes only `Makefile` and `src/native_bundle_identity.c`. The identity library links IOKit and adds a native dyld interposer for `IOConnectCallMethod`. The wrapper forwards the call unchanged except when **all** of these conditions hold:

1. The process is `sharingd` and the immediate caller's image is `AppleKeyStore.framework`.
2. The selector is 57, with exactly two scalar inputs and a zero second scalar.
3. Both input and output structures are present.

For that legacy request, the wrapper changes only the scalar **count** from two to one; the first scalar and structures are forwarded untouched. The v2 path with a nonzero second scalar, and all other callers, selectors and requests, pass through unchanged. A fixed diagnostic log line contains no key material. The main HAO runtime library, which holds the AirDrop fixes associated with the AirPlay result, was preserved. This patch is source for auditing and adapting; it is **not** a ready-to-install binary or a system-wide install recipe.

The candidate was built as a signed x86_64 `libhao_identity.dylib` using Xcode 26.5 SDK with `MACOS_MIN=27.2`. Strict code-signature verification passed. A synthetic interposer routing probe activated the exact guard; the existing `test_identity` suite passed 12/12 ASan cases. The synthetic probe did not modify a real AppleKeyStore state.

## Physical validation and boundaries

The guarded APFS deployment derived the new System snapshot **XID 638277** from the working AirDrop/AirPlay snapshot **XID 630379**. In the 1,939 registered System paths, the only changed file was `/usr/lib/hao/libhao_identity.dylib`. An independent postboot check confirmed the active XID and all 1,939 recorded file hashes. The installed identity library matched the candidate SHA-256 `f2b015b42ebc5984fe25419fed01ca089781c14083a31ae2b8ad8e57f9cf2fb0`; the unchanged main HAO library matched `1aacf19d4d84120ed9a84224573754631d588ca9922ad497cca5dc2ba26c55c1`. The previously working extFS AuxKC was also preserved. A `sharingd` unified-log record at 22:02:17.872 confirms that the selector-57 legacy count translation actually ran.

The first login after reboot required a password, as expected. The subsequent Watch unlock succeeded. The owner supplied the [upright evidence photo](../screenshots/README.md#december-11-apple-watch-unlock-on-physical-golden-gate-x299); its public copy has orientation applied to the pixels and EXIF/XMP metadata removed. Repeated unlocks, different Watch models, other Macs and other macOS builds remain untested. XID 630379 remains the prior System snapshot for recovery on the test machine; no rollback has been needed.

## Credits

This X299 adaptation builds on [HAO Patcher](https://github.com/lythka/hao-patcher) and [HAO Runtime](https://github.com/lythka/hao-runtime) by lythka and contributors. [SimpleBCM by laobamac](https://github.com/laobamac/SimpleBCM) enables the Broadcom wireless setup used for the broader Continuity tests. The selector-57 correction above is specific to the HAO AppleKeyStore compatibility path; it does not change SimpleBCM.
