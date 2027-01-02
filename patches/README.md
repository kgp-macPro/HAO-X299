# X299 source patch order

**Separate newer-Runtime hardware report:** [Galisrule's combined candidate](../docs/JANUARY-2-GALISRULE-CONTINUITY.md)
uses exact d25585f source with 0003 and 0004 directly, without the Freeform
delta. It has tester-reported wireless AirDrop and Watch results. That
candidate keeps its own source/build and ABI boundary; it does not change
the historical ordered chain below or qualify every feature on d25585f.

The initial assembly in [the build guide](../docs/BUILD.md) uses HAO Runtime
`5a7d3fc49758f1555042a5a6f0fb6523a56b124b`. The later physical Freeform,
AirDrop and Apple Watch tests were developed against the **December 3 audited
HAO Runtime source** `f3abab48c2a6022c2bd1a24aede6ba42fdb7076e`. Those
two revisions have no common ancestor in the recorded upstream comparison;
do not apply these patches to the original assembly's `5a7d3fc4` tree and
assume equivalent output. [Upstream source](https://github.com/lythka/hao-runtime/tree/f3abab48c2a6022c2bd1a24aede6ba42fdb7076e).

Apply the later runtime source deltas in this order to the audited `f3abab48`
tree:

1. [`hao-runtime-freeform-26B131.patch`](hao-runtime-freeform-26B131.patch):
   guarded value-witness copy and release for Freeform's 120-byte
   `CRLBoardEntity`. This is the exact three-file local source delta before
   the AirDrop work.
2. [`0003-hao-runtime-airdrop-26B131.patch`](0003-hao-runtime-airdrop-26B131.patch):
   `_SFProcessCanShareURL` aggregate ABI signature and native-to-guest outer
   `Error??` optional translation. This is the AirDrop test source; the same
   candidate also passed two-way AirPlay tests, without isolating which
   change AirPlay needed.
3. [`0004-hao-applekeystore-selector57-26B131.patch`](0004-hao-applekeystore-selector57-26B131.patch):
   narrow AppleKeyStore selector-57 scalar-count interposer for the observed
   Apple Watch Unlock path.

From a clean checkout of that exact upstream source:

```sh
kit=/path/to/HAO-X299
runtime=/path/to/hao-runtime-at-f3abab48
cd "$runtime"
for patch in \
  "$kit/patches/hao-runtime-freeform-26B131.patch" \
  "$kit/patches/0003-hao-runtime-airdrop-26B131.patch" \
  "$kit/patches/0004-hao-applekeystore-selector57-26B131.patch"
do
  git apply --check "$patch" || exit 1
  git apply "$patch" || exit 1
done
```

All three `git apply --check` steps passed in this order against the retained
December 3 upstream source archive. Applying the first patch reproduced the
three corresponding Freeform candidate source files byte for byte. This is a
**source-chain check**, not an independent full-runtime build or hardware
regression. The historical binaries depended on the locally prepared 26B131
interface units, signing, input sets and a guarded APFS System snapshot. See
the [Control Center interface producer](../tools/controlcenter/README.md),
[AirDrop report](../docs/DECEMBER-11-AIRDROP-HAO.md) and
[Apple Watch report](../docs/DECEMBER-11-APPLE-WATCH-UNLOCK.md) for the
different physical test boundaries. No Apple binaries or machine EFI values
are contained in these patches.
