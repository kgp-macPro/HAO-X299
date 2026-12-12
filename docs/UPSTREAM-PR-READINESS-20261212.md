# X299 source compared with current HAO — December 12, 2026

This is a **read-only upstream source audit**, not a port, build or pull
request. `git ls-remote` and fresh shallow clones on December 12 resolved
[HAO Runtime](https://github.com/lythka/hao-runtime) `HEAD` to
`d25585f7d4ad1215953fc0ee2fe9876c339e5944` and
[HAO Patcher](https://github.com/lythka/hao-patcher) `HEAD` to
`67fa6c13335811babe6ae02511048e6d621dda5b`. These are moving branches;
the hashes fix the comparison in time. The physical installation remains
Golden Gate `26B131`, and no current-upstream binary was installed by this
audit.

| X299 source | Against audited/initial source | Check on current upstream `HEAD` | PR preparation |
| --- | --- | --- | --- |
| [Freeform guarded Swift borrow](../patches/hao-runtime-freeform-26B131.patch) | Exact delta from the audited December 3 Runtime `f3abab48` source | `git apply --check` passes on Runtime `d25585f7`; the patch also applies as first step of the three-patch chain | Separate runtime PR with a focused native/guest value-witness regression test and build evidence. |
| [AirDrop ABI corrections](../patches/0003-hao-runtime-airdrop-26B131.patch) | Follows Freeform on the audited runtime | `git apply --check` passes as second step on `d25585f7` | Separate `_SFProcessCanShareURL` and Swift `Error??` tests if upstream prefers independent units; retain the physical outgoing/incoming evidence. |
| [Apple Watch selector-57 interposer](../patches/0004-hao-applekeystore-selector57-26B131.patch) | Follows AirDrop on the audited runtime | `git apply --check` passes as third step on `d25585f7` | Separate identity-library PR with exact request guard, two-scalar passthrough test and repeated physical unlocks. |
| [Initial X299 Patcher target/assembly patch](../patches/0001-hao-patcher-x299-local.patch) | Applies to pinned Patcher `b3367205` | `git apply --check` fails: the current Patcher no longer has the old `pipeline/` tree and several `patches/golden-gate-userspace/` paths | Port the board target to the present `plan/`, `producers/`, `intel/` and release architecture; rebind all inputs and BootKC patches. |
| [Compressed APFS hardlink live-patch correction](../patches/0002-hao-livepatch-compressed-hardlinks.patch) | Applies to pinned Patcher's `tools/hao/src/livepatch.py` | `git apply --check` fails because that file moved; current `legacy/livepatch.py` has its own compressed-file handling | First reproduce the hardlink failure with the current livepatch code. Port only if the regression still exists; retain StefanAlMare attribution. |
| [Control Center interface-set generator](../tools/controlcenter/README.md), [RenderBox profiles](../tools/renderbox/profiles/README.md), [USB correction](DECEMBER-10-USB-HOST-BUFFER.md) and [system-app rebinder](../tools/system-information/README.md) | Tested on the physical X299 with specific Apple/BootKC inputs | No source-to-binary port or hardware run against either current HAO `HEAD` was performed | Offer narrowly scoped fixes after matching current builder inputs and private Apple framework boundaries; keep the physical snapshot evidence attached. |

For the Runtime comparison, the three patches were applied **sequentially to
a temporary copy** of `d25585f7`: Freeform → AirDrop → Apple Watch. Each
individual `git apply --check` passed in that order. The current unpatched
Runtime source still has the old `_SFProcessCanShareURL` signature, and the
Freeform-owned-borrow and selector-57 routines are absent by name. Clean
application proves source compatibility at these hunks; it does **not** prove
that the resulting runtime compiles with current HAO, works on hardware, or
is appropriate for all HAO users. The Patcher checks failed at the path and
architecture boundary, not because the board or APFS issue was disproved.

## Proposed handoff order

1. Make reproducible runtime unit probes for the three source patches, run
   them against both the audited physical baseline and a clean current HAO
   checkout, then build the current runtime and compare its output manifest.
2. Submit the narrowly guarded Runtime changes separately so lythka can
   review their ABI scope without an X299 board or private EFI dependency.
3. Reproduce the APFS hardlink case against current `legacy/livepatch.py`;
   submit only an applicable minimal correction, crediting StefanAlMare.
4. Port the X299 assembly to the current Patcher structure with per-input
   hashes, an EFI template and independent 26B131 boot evidence. Keep the
   original patch as historical source rather than pretending it applies to
   today's tree.
5. Keep the [SimpleBCM X299 profile](SIMPLEBCM-X299-26B131.md) attributed to
   laobamac's separate project. Its proper upstream review is with SimpleBCM,
   not an unrelated HAO Runtime PR. [FeatureUnlock-Tahoe](https://github.com/kgp-macPro/FeatureUnlock-Tahoe)
   likewise remains its own source project.

The [fix/source index](FIX-SOURCE-INDEX.md) lists the exact current public
source, physical evidence and remaining build gaps. This audit makes the
eventual PR work concrete without changing a tested X299 installation.
