# December 24: flicker-free transparent Glass on the physical Radeon VII/X299

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](DECEMBER-25-NATIVE-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

**A Christmas present from [proshkin2019](https://github.com/proshkin2019) to
all of us:** our HAO adaptation of his
[v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
has produced the first owner-reported flicker-free Spotlight, Apps,
AppleMonitorCenter and Magic EFI Plus result on this physical Radeon VII/X299.
[Watch the demonstration](https://youtu.be/85fCpgX5zas).

The system is Golden Gate **27.2.1 / 26B131**, Radeon VII **1002:66af**.
**Reduce Transparency and Increase Contrast are both off**, independently
confirmed by reading the current settings. The inspected video sequences
retain transparent panels, widgets and Dock. Spotlight appears only briefly
in the recording; the owner also reports separate successful Spotlight tests.
This is the initial success on one configuration, not a long-uptime or all-GPU
qualification.

## The successful change

The earlier ring-only snapshot improved some surfaces but left persistent
Spotlight/Apps flicker. The new WindowServer-only helper combines:

- a shared Metal queue per device;
- separate SDR/HDR `CoreDisplay Scanout` / `CoreDisplay Assembly` ring tracking;
- Managed-buffer notifications at command-buffer commit;
- bounded completed waiting, capped at 25 ms.

This is the successful HAO synchronization combination adapted from
proshkin2019's v20 package. Its Metal source is byte-identical to the earlier
Community Kit, so we do not attribute success to a newly invented v20 ring
algorithm. The combined test does not identify a sole internal cause.
The package's rbdest, signal/VectorKit and A2X runtime patches are not imported.
GFX10-only memory-layout repairs are not used on the GFX9 Radeon VII.

The new helper replaces the old `libHAORingSync.dylib` at its existing weak
dependency. It does not stack a second ring engine. **Scoped RenderBox and
the MPSGraph helper are unchanged.** The original WindowServer filter is
retained without the experimental diagnostic extension; its old independent
queue hook remains disabled by the unchanged launch configuration.

## Exact physical result

| Check | Result |
| --- | --- |
| New native snapshot | XID **972053**, UUID `469AB6D9-6AD9-4D10-AB55-1AF42C8D56B9` |
| Fixed stable fallback | XID **925717**, UUID `BC00B3E1-5908-46F7-ABC1-383F3F921977` |
| Protected inventory / signatures | PASS; candidate and fallback verified |
| Installed Metal bundle | **12/12**, strict signature |
| WindowServer activation | `GFX9_MtlDevice; queue=1 ring=1 dmfix=1`, completed wait 25 ms |
| Metal render/compute | PASS: 256 RGBA pixels and 64 compute words |
| Private placement heap | PASS: 64/64 words |
| MPSGraph | PASS: 64/64 floats |
| OpenCL | PASS: 256/256 words |
| Raw shared-heap negative reproducer | Expected Metal rejection, as described in the existing heap-probe guide |
| Visual result | Owner reports all tested views flicker-free, including Spotlight, Apps, AMC and MEP |

The new snapshot does not inherit the earlier **48 hours 15 minutes** of
scoped RenderBox uptime. New Geekbench reruns, longer uptime and repeated
boot are still separate validation. The video was reviewed through overview
samples and a focused Apps comparison; it is not an exhaustive 60-fps analysis.
[Hash-only physical evidence](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/radeonvii-christmas-metal-sync-physical-26b131.json).

## Rebuild or update an existing installation

The [complete Graphics Stacks guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CHRISTMAS-METAL-SYNC.md)
contains the pinned upstream inputs, exact build commands, full output locks,
input/output checks and native snapshot deployment/rollback. It covers both
new builds and already installed accelerated systems. Apple files and the
licensed derived helper remain in local build storage.

For a fresh X299 build, follow [BUILD](BUILD.md) through the accelerated
desktop, the exact Radeon VII MPSGraph output and corrected scoped RenderBox.
The final synchronization overlay is then built from that pinned source route;
its ring-only intermediate is **never installed**. For an existing exact
12-file Radeon VII ring baseline, the new builder can read that complete
bundle directly. Select **`--target radeonvii`**, not a generic Vega 10 role.

The final overlay contains exactly:

```text
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/MacOS/AMDRadeonX5000MTLDriver
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/_CodeSignature/CodeResources
```

Its executable code and load dependencies remain unchanged; the driver and
resource signatures seal the new helper. No RenderBox, OpenCL, kernel or EFI
path belongs in this overlay. Do not reinstall the older eleven-file MPSGraph
overlay afterwards; verify its retained helper and the existing OpenCL manifest.

Use the [native snapshot helper](SNAPSHOT-ROLLBACK.md), with your own actual
stable Snapshot UUID/XID. The tested author's identifiers above are evidence,
not identifiers for another machine. The sequence is:

1. Verify the exact staged output and installed input, signatures and build.
2. `snapshot.py --check` with the final overlay, a new state directory and
   the fixed stable fallback. Preserve scoped RenderBox, the current filter,
   launch configuration and existing compute components.
3. Review all three paths, then `--deploy --state …`. It verifies the new
   snapshot and restores the backing System before selecting the candidate.
4. Finish assistant work before rebooting; after boot, use `--verify`, the
   complete 12-file output check and WindowServer startup log.
5. Test the same UI triggers with both accessibility switches off, then GPU
   render/compute, MPSGraph/OpenCL and benchmarks. Keep new uptime separate.
6. `--rollback --state …` selects the same existing stable UUID, without a
   replacement snapshot. Finish work before rebooting back.

The complete copyable commands are in the linked Graphics Stacks guide.
Existing HAO security settings are not changed to force a trial.

## All supported graphics candidates

The companion library now carries the same full synchronization combination
in **13/13 independently rebuilt outputs**: six Intel HD/UHD/Iris families,
selected Polaris, Vega 10, shared Navi 21 and Navi 23, plus the separate
Radeon VII, RX 6800 XT MPSGraph and RX 6900 XT MPSGraph configurations.
The latter two retain their exact compute inputs. Intel/Polaris use their
scoped RenderBox carrier; their Metal drivers stay byte-identical. All ten
family role-to-final build routes were also exercised successfully.

Radeon VII has the verified installed-output physical result. Dogansan
now [reports flicker-free SDR on Z790/Gigabyte RX 6800 XT](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-24-RX6800XT-SDR.md)
(XID `62987`, `26B131`, Reduce Transparency off, Metal `133,000`). HDR cursor-
following black boxes remain open. His follow-up supplies all 12 installed
SHA-256 values and the manifest matching the published output, passing
native/fallback and strict-signature checks, and active WindowServer
synchronization output. Fresh OpenCL/RenderBox lists, benchmark files and
sustained stability remain separate evidence. Galisrule separately
[reports full-sync SDR success on RX 6900 XT/Z370](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/RX6900XT-FULL-SYNC-RESULT.md), XID
`280278`, Metal **138,539** / OpenCL **119,209**, all 11 workloads valid each.
His Metal/render/heap/MPSGraph/OpenCL readbacks and 12/12/native/signature
checks passed in supplied output; manifest/helper hashes match, with a
complete new installed Metal hash list pending. Existing scoped RenderBox
and 24/24 OpenCL are retained. **HDR is untested and reported sluggishness
remains open.** The other ten outputs await their own full-sync hardware
tests; neither contributor result qualifies the generic shared carrier or
another card/ID.
Excluded GT1/G1 Intel models, UHD 770/Core Ultra 200S research targets and
unsupported AMD cards are not newly supported by this userspace correction.
[Current target matrix and build locks](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/CHRISTMAS-METAL-SYNC.md#targets-and-carriers).

## Credits

[proshkin2019](https://github.com/proshkin2019) developed and published the
upstream synchronization work in the [NullMoth/Liberator](https://github.com/nullmoth/liberator)
context. Its PolyForm Noncommercial license and notices remain applicable.
KGP performed the physical X299 testing; the HAO adaptation, build integration
and verification were developed with Codex. Lythka and the HAO contributors
provided the translation foundation. Earlier StefanAlMare-derived desktop
adaptations and dogansan's separate compute contribution remain credited in
the [project provenance](PROVENANCE.md) and repository README.
