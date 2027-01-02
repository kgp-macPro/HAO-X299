# December 11, 2026: two-way AirDrop on physical Golden Gate X299

**Later contributor result, documented January 2:** [Galisrule reports 3/3
wireless transfers in each direction](JANUARY-2-GALISRULE-CONTINUITY.md) on a
separate patched d25585f candidate with our SimpleBCM profile. That report
keeps wireless and earlier USB-connected transfers separate. The historical
X299 source chain and measurements below retain their original scope.

**Result:** On the ASUS WS X299 Sage/10G with Core i9-7980XE, Radeon VII and macOS Golden Gate 27.2.1 (`26B131`), AirDrop now sends and receives files between the X299, an iPhone 18 Pro and a MacBook Pro M1. The files reached their destinations and opened. This is a physical result for the tested installation and HAO runtime, not a universal macOS 27 patch or a new release. [Three screenshots](../screenshots/README.md#december-11-two-way-airdrop-on-physical-golden-gate-x299) show the completed transfers.

## The two failures were different

The Broadcom BCM943602CDP Wi-Fi device was already working through [laobamac's SimpleBCM](https://github.com/laobamac/SimpleBCM). The devices discovered each other, and **receiving** on the X299 worked: four iPhone → X299 transfers and five MacBook Pro → X299 transfers completed, with readable files. **Sending** from the X299 first lacked a usable Finder Share action. After the first HAO correction, Finder Share and the AirDrop recipient window appeared, but a send still failed when `sharingd` crashed. The second correction addressed that separate failure.

These are HAO runtime ABI changes. SimpleBCM supplies the tested Broadcom Wi-Fi path; the AirDrop failures below occurred after discovery and do not establish a defect in SimpleBCM.

## Fix 1: the `_SFProcessCanShareURL` argument order

Two `sharingd` crashes during the send path reached `SFProcessCanShareURL` and then `objc_retain`. The HAO signature in `src/aggspi_gen.inc` described a 32-byte `audit_token_t` before the URL object. The observed native call takes the URL object first, then the audit token. The exact source change is:

```diff
-    {"_SFProcessCanShareURL", "B" AUDIT_TOKEN "^v"},
+    {"_SFProcessCanShareURL", "B^v" AUDIT_TOKEN},
```

In this table, `B` is the Boolean result, `^v` the object pointer, and `AUDIT_TOKEN` expands to the token representation. The old encoded string was `B{?=[8I]}^v`; the corrected string is `B^v{?=[8I]}`. For the first physical test, the unique same-length signature string in a copy of the installed HAO library was changed at file offset `1175314` and that copy was signed again. Before the code-signature region, only the ten bytes of this string differed. The resulting library SHA-256 was `16238bdfe6c564cce4112329b8ac5d498cce883aea8affe7f47cdf27111d21de`.

An isolated translated call that had crashed before now returned `SFProcessCanShareURL=1`. The first test snapshot, XID `628028`, then booted: Finder Share and the AirDrop recipient window worked. **Sending still failed**, so this change alone was insufficient.

## Fix 2: Swift `Error??` outer nil across the HAO boundary

A trace of the next failed send in `sharingd` PID 2487 showed `EXC_BAD_ACCESS` at `objc_retain(0x2)`. Immediately before that call, the HAO trace identified a native Swift result of type `Swift.Optional<Swift.Optional<Swift.Error>>`, returned on an `AsyncStream.Iterator.next()` path. The native x86_64 representation of the **outer nil** in this eight-byte result was `2`. The translated arm64e caller expected `1`; it treated the unconverted `2` as an error reference and called `swift_errorRetain` on it. The **inner nil** is `0` in the measured case and is left alone.

The change in `src/swiftvalue.c`, within `hao_swift_native_result_to_guest`, recognizes only this exact type with size and stride eight. When the native value is `2`, it records the conversion with `guest_bits_note` and writes the guest value `1`. All other types and values continue through the existing witness path. [The complete two-file source patch](../patches/0003-hao-runtime-airdrop-26B131.patch) contains the actual code and context; it is more precise than a global optional conversion.

The small [representation probe](../tools/airdrop-hao/error_optional_bits.swift) measured the optional bits on native x86_64 and the configured arm64e environment. A separate [minimal async case](../tools/airdrop-hao/error_async_result.swift) reproduced the old `0x2` crash under the installed HAO runtime without AirDrop. With the candidate runtime it reached `outer-nil`. The [three-case probe](../tools/airdrop-hao/error_async_cases.swift) yielded `inner-nil`, `error: sample`, `outer-nil`, matching the native run. These probes test the ABI hypothesis; the physical transfers below establish the AirDrop result.

## Source, build and deployment boundary

The patch is a **delta against the audited December 4 X299-adapted HAO runtime source**, which already contained this project's earlier runtime work, including the Freeform Swift borrow change. It is not a patch that can be applied blindly to HAO Runtime's pinned upstream [`5a7d3fc4`](https://github.com/lythka/hao-runtime/commit/5a7d3fc49758f1555042a5a6f0fb6523a56b124b) or to a stock macOS installation. Against the matching adapted source tree, check the patch before applying it:

```sh
git apply --check /path/to/HAO-X299/patches/0003-hao-runtime-airdrop-26B131.patch
git apply /path/to/HAO-X299/patches/0003-hao-runtime-airdrop-26B131.patch
```

The candidate was built for x86_64 with `MACOS_MIN=27.2`; CLT 27.2 compiled it and Xcode 26.5 linked it because the CLT linker rejected its arm64e.x1 SDK stub. Before applying either AirDrop fix, a rebuild of the same adapted source matched all 12 loadable Mach-O sections of the previously installed library. That comparison checked preservation of the compiled baseline. The new candidate differed from the audited December 4 source in only `src/aggspi_gen.inc` and `src/swiftvalue.c`. Its ad-hoc-signed `/usr/lib/hao/libhao.dylib` has SHA-256 `1aacf19d4d84120ed9a84224573754631d588ca9922ad497cca5dc2ba26c55c1`.

The owner deployed the candidate to a **new APFS System test snapshot** without replacing the active root or editing EFI, Data or NVRAM. The transaction checked the 1,939 registered System-file hashes and the library signature; the new library was the sole changed file among that inventory. This final deployment used the hash inventory and transaction checks, **not** a fresh full 521,220-object tree comparison. XID `630379`, UUID `54586F1E-C325-439B-9A57-B66F27AA3506`, was selected and booted. The postboot check confirmed that snapshot active, the 1,939 hashes, and the installed library hash above. Earlier XID `628028` remains the direct rollback point and XID `573426` an older fallback. No private EFI, Apple System files or HAO binary payload are distributed in this report.

## Physical transfer result

| Direction | Observed result |
| --- | --- |
| iPhone 18 Pro → X299 | Four transfers completed before the send fix; files arrived and opened. A later screenshot shows `Gesendet`. |
| MacBook Pro M1 → X299 | Five transfers completed before the send fix; files arrived and opened. A later screenshot shows `Sent`. |
| X299 → iPhone 18 Pro | After both fixes, one tested transfer showed `Sent`; the owner confirmed arrival and opened the file. |
| X299 → MacBook Pro M1 | After both fixes, one tested transfer showed `Sent`; the owner confirmed arrival and opened the file. |

The [X299 screenshot](../screenshots/images/december-11-airdrop/x299-to-iphone-and-macbook.png) is the lead evidence for **outgoing** AirDrop to both peers. The [MacBook Pro screenshot](../screenshots/images/december-11-airdrop/macbook-to-x299.png) and [iPhone screenshot](../screenshots/images/december-11-airdrop/iphone-to-x299.png) show **incoming** transfers to the X299. The result is established for these observed transfers on this machine and build. Long-term reliability, other hardware and other macOS builds remain untested. [AirPlay movie playback later worked in both directions](DECEMBER-11-TWO-WAY-AIRPLAY.md) on the same corrected runtime. A [separate later HAO identity-library correction enabled one physical Apple Watch unlock](DECEMBER-11-APPLE-WATCH-UNLOCK.md). [Wireless Continuity Camera video was demonstrated on December 12](DECEMBER-12-CONTINUITY-CAMERA.md) after enabling a separate macOS host setting.

Screen Mirroring and Personal Hotspot had already been demonstrated to work flawlessly in their observed physical tests. The Screen Mirroring result used a separately tested FeatureUnlock configuration; it is not evidence that every combined EFI variant has been boot-qualified.

Credit: [lythka and HAO contributors](https://github.com/lythka/hao-runtime) provide the runtime and macOS 27 platform. [laobamac's SimpleBCM](https://github.com/laobamac/SimpleBCM) enables the tested Broadcom Wi-Fi setup. The two ABI corrections above are local X299 work and are offered here for inspection and adaptation.
