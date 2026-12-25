# December 25: native LG HDR with original RadeonBoost on X299/Radeon VII

<a href="../screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png"><img src="../screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png" alt="Physical X299 Radeon VII with LG 34WK95U-W: LG HDR 5K Displays settings at 60 Hz with High Dynamic Range switched on" width="420"></a>

*Physical X299/Radeon VII: LG 34WK95U-W (LG HDR 5K in macOS), 60 Hz, High Dynamic Range enabled. Original RadeonBoost and the disabled LG override were verified separately; artifact-free HDR/SDR switching is the owner's observed result.*

**The owner reports artifact-free HDR/SDR switching on Golden Gate 27.2.1
(`26B131`), with the original RadeonBoost enabled.** The successful change is
**EFI-only**: disable the `Kernel/Add` entry whose `BundlePath` is
`LGUltraWide.kext`. The kext file itself, RadeonBoost, corrected scoped
RenderBox and full-sync are unchanged. The system remains on **XID 972053**;
no new System snapshot was created.

This procedure applies to the tested **LG 34WK95U-W / X299 / Radeon VII** (macOS display name: **LG HDR 5K**) setup.
The exact retail model was confirmed by the owner.
It is not a general instruction to disable display injectors on every GPU
or monitor. [Machine-readable evidence](../evidence/radeonvii-lg-native-hdr-26b131.json).

## What the comparison established

| Check | Before: LG override enabled | After: LG override disabled |
| --- | --- | --- |
| Effective EDID | 256 bytes, byte-identical to the old injector | 384 bytes from the native display path; all three checksums valid |
| Preferred timing in the old override | 3440 x 1440 | Old override no longer used |
| HDR Static Metadata | Absent | Present, advertising PQ |
| Display identification | Overridden LG ULTRAWIDE identity | LG HDR 5K, vendor `1e6d`, product `7720` |
| HDR option | Not available to the owner | Restored; owner can switch HDR/SDR in Displays settings |
| Visible result | Earlier full-sync desktop result; no HDR comparison possible | Owner reports no flicker or other artifacts during switching |
| RadeonBoost | Enabled | Original bundle still enabled and byte-identical |
| System | Full-sync XID 972053 | Same XID 972053, scoped RenderBox and full-sync |

Live GPU properties after the successful boot retain
`Force_Load_FalconSMUFW = true`, `PP_WorkLoadPolicyMask = 1`,
`ATY,EFIVersionB = RadeonBoost` and `CFG_USE_AGDC = true`.
The earlier trial that removed only the workload-policy override booted
correctly but did not restore HDR; that change was fully reverted before
the LG test. The LG-only comparison demonstrates a blocker in the current
display path, without reconstructing the historical moment HDR disappeared.

**Evidence depth:** native HDR capability, the new boot session and unchanged
System snapshot are independently read. HDR/SDR switching and absence of
artifacts are the owner's visual observations. The API capture reported
potential EDR about 3.018 and current EDR 1.0; neither that capture nor 30-bit
color alone proves active HDR output at that exact instant. The later
**owner-provided screenshot visibly shows High Dynamic Range switched on**
for LG HDR 5K at 60 Hz. It supplies explicit UI-state evidence; the
artifact-free switching remains a separate owner observation. The scaled UI
was 3360 x 1417 at 60 Hz with a 6720 x 2834 render framebuffer; that framebuffer
is not a claim about the panel's native resolution. New benchmarks, longer
uptime and repeated boots remain separate checks.

## Fresh X299 build: apply before EFI registration

Build your complete private board EFI at `efi/test/EFI`, using the pinned
OpenCore 1.0.5 tools and your own platform identifiers. For this tested LG 34WK95U-W
display, disable the legacy override **before** the EFI is registered and
hashed by `configure-intel-x299-kit.py`:

```sh
# Run from your HAO-X299 kit root, after completing efi/test/EFI.
git apply --check efi/lg-native-hdr.patch
git apply efi/lg-native-hdr.patch
plutil -lint efi/test/EFI/OC/config.plist
cache/OpenCore-1.0.5/ocvalidate efi/test/EFI/OC/config.plist
python3.14 -B sources/configure-intel-x299-kit.py efi/test \
  --ocvalidate cache/OpenCore-1.0.5/ocvalidate
```

The [source-only delta](../efi/lg-native-hdr.patch) changes precisely that
one enable flag. It does not enable RadeonBoost, edit boot/security settings,
alter a kext binary or change BootKC. If the LG entry is already disabled,
verify that state and skip the patch. If the patch does not match your config,
locate the entry by `BundlePath` and set only its `Enabled` value to `false`;
do not force the patch or rely on a fixed array index. Validate and register
the resulting private tree before continuing the [build](BUILD.md).

The checked-in configuration template and experimental.3/.4 archives retain
their historical identities. Apply this current display delta to the private
EFI used for your build. A GPU/full-sync overlay alone does not remove an
EFI EDID override.

## Existing installation: EFI only, preserve the current System

1. Mount the EFI actually used to start this installation. Confirm the
   physical disk and partition with `diskutil info`; disk numbers can change
   after a restart. A mounted EFI on another macOS drive is not evidence that
   it is the active boot EFI.
2. Save a complete copy of that EFI on your Data/work volume or another
   accessible disk. Preserve your private platform identifiers. A System
   snapshot does **not** back up EFI files.
3. Make the same one-flag change in a separate working copy. Keep the
   original RadeonBoost, cable/input, monitor settings and current System
   snapshot fixed for this comparison. With the source-kit patch, arrange
   the working copy at the expected relative path:

```sh
repo="$HOME/HAO-X299"                 # adjust to your public checkout
esp="/Volumes/EFI"                    # confirm this is your actual boot EFI
work="$HOME/hao-lg-native-hdr-trial"   # must not already exist
diskutil info "$esp"
test ! -e "$work" || exit 1
mkdir -p "$work/original" "$work/efi/test"
ditto "$esp/EFI" "$work/original/EFI"
ditto "$work/original/EFI" "$work/efi/test/EFI"
(
  cd "$work"
  git apply --check "$repo/efi/lg-native-hdr.patch"
  git apply "$repo/efi/lg-native-hdr.patch"
)
cfg="$work/efi/test/EFI/OC/config.plist"
plutil -lint "$cfg"
"$repo/cache/OpenCore-1.0.5/ocvalidate" "$cfg"
```

The same already-disabled/no-forced-patch rule applies here. Before installing
the copy, compare its parsed configuration with the original: only
`Kernel/Add[LGUltraWide.kext]/Enabled` should differ. Use the validator matching
your actual OpenCore version. Copy back only the validated `config.plist` to
the confirmed boot EFI, preserving its metadata, then validate the installed
file and compare its SHA-256 with the working copy:

```sh
plutil -lint "$esp/EFI/OC/config.plist"
"$repo/cache/OpenCore-1.0.5/ocvalidate" "$esp/EFI/OC/config.plist"
shasum -a 256 "$cfg" "$esp/EFI/OC/config.plist"
```

The two hashes must match. Verify that every other EFI payload file is
unchanged, including the original RadeonBoost plist. If an existing `._config.plist` metadata sidecar is present, preserve it
when replacing the configuration. The physical test verified its unchanged
bytes alongside the complete EFI payload inventory.
**No HAO live patch, new System snapshot or snapshot rollback is needed.**

4. Restart through the verified test EFI into the same Golden Gate System.
   Before changing monitor settings, check **System Settings > Displays >
   High Dynamic Range**. Test HDR on/off, Spotlight, Apps, AppleMonitorCenter,
   Magic EFI Plus, Dock, Finder and other Glass panels. Record resolution,
   refresh rate and any artifacts separately for SDR and HDR. Collect the
   effective EDID and confirm that the original RadeonBoost properties remain
   active. Then repeat benchmarks and stability checks as separate tests.
5. To undo this isolated EFI change, restore the saved original config to the
   same boot EFI, validate it and restart. During this comparison, preserve
   the complete EFI backup. If unrelated config changes were made afterwards,
   reconcile those edits instead of overwriting them with an older config.
   A System-snapshot selection does not undo this EFI flag.

## Boundaries and attribution

Dogansan's RX 6800 XT/Z790 HDR cursor artifacts remain open; galisrule's
RX 6900 XT HDR remains untested. This monitor-specific result does not
qualify those setups, other display overrides, Tahoe or another GPU family.

The legacy LG injector remains credited to **AnV Software / Andy Vandijck**;
the result here is its deactivation for native monitor reporting. RadeonBoost
is credited to **CMMChris / ChinaMobileMag**. Existing HAO, scoped RenderBox
and proshkin2019/NullMoth full-sync provenance is unchanged. No Apple binary,
private EFI configuration, monitor serial or raw EDID is distributed here.
