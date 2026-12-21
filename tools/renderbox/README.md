# Radeon VII RenderBox adapter for Golden Gate 26B131

This adapter preserves the native Golden Gate RenderBox custom-blend shader. Radeon VII reports framebuffer reads as unsupported. An explicit copy of the destination or coverage texture supplies the same input for audited shader specializations. The adapter uses Metal reflection to validate texture bindings. It keeps the actual driver encoder as the message receiver, preserves attachment and encoder state, and replays supported destination-dependent draws in order. Unconfirmed draw geometry uses the original pipeline. The original builder below restricts automatic activation to the system IconServices user agent with Radeon VII.

Build from the pinned HAO Patcher checkout and your own matched Golden Gate installation or build inputs. Use the native x86_64 OS cache directory from the 26B131 OS Cryptex, including every x86_64 subcache. Supply the matching on-disk RenderBox `Resources` directory. The extractor checks the OS cache UUID, native image digest, shader resources and thread-local descriptors. Use Python 3.14 and an Intel-capable Xcode toolchain. The reference compile uses the macOS 26.5 SDK with a 26.0 minimum target.

```sh
patcher=/path/to/pinned-hao-patcher
cache=/path/to/mounted/26B131-OS/System/Library/dyld
resources=/path/to/mounted/26B131-System/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources
mkdir -p build/desktop
python3.14 -B tools/renderbox/prepare.py "$patcher" "$cache" "$resources" build/desktop/renderbox
```

The builder extracts only RenderBox, reconstructs its three standalone thread-local descriptors, adds the relative `rbfix.dylib` load entry, compiles and signs the adapter, signs the framework, and generates a manifest for the resulting four files. Build tools or signing output can change binary hashes. Compare with your own generated manifest and keep the tested reference hashes as evidence. Do not share the extracted framework, its Metal library or the generated overlay. [Reference files and runtime results](../../evidence/desktop-follow-up.json)

Apply this separately from the desktop profile on a backed-up Golden Gate test installation. Confirm that the patched HAO dyld supports on-disk cache roots and that the dry run lists the four expected paths. After restart, confirm that the active user agent maps both RenderBox and `rbfix.dylib`. The hardware build logged successful installation on AMD Radeon VII, and all 14 App Store, Brave, Games, Preview, iPhone Mirroring, Mail and Calendar renderings matched the isolated ordered comparison. If previously cached placeholders remain, use the [per-user cache recovery](../icon-cache/README.md).

`fallback-readback.m` is an isolated regression probe for an unsupported indexed geometry. It records whether the live-mode fallback uses the native pipeline without taking destination copies. The WindowServer capture, other private graphics experiments and Calendar plug-in probes are separate diagnostics from the published adapter. [HAO patch commands](../../docs/BUILD.md#desktop-overlays-and-rollback)

Compile and run the fallback probe on a Radeon VII without a system overlay.

```sh
mkdir -p build/desktop
xcrun --sdk macosx clang -arch x86_64 -mmacosx-version-min=26.0 -fobjc-arc \
  -framework Foundation -framework Metal tools/renderbox/fallback-readback.m \
  tools/renderbox/DestinationRead.m -o build/desktop/renderbox-fallback
build/desktop/renderbox-fallback
```

The expected result is `mismatch=0/256 destination_copies=0`. Build `framebuffer-readback.m` with the same flags and encoder source to compare framebuffer input with the explicit texture path.

## Scoped post-install trial

The [December 20 Radeon VII source and result](../../docs/DECEMBER-20-SCOPED-RENDERBOX.md)
record why a broader later helper was narrowed to known UI hosts. Its first
revision caused `fileproviderd` to abort before an autorelease pool existed;
the corrected revision passed the early-load test and restored iWork windows,
iCloud Settings and the About This Hack Network graph on XID `856185`.
The owner reports 21 hours of fluid operation on the corrected X299 snapshot;
other hardware and longer runs remain untested. The [builder](profiles/build-scoped-fileprovider.sh)
reproduces the corrected helper, and the [post-install stager](stage-scoped-live-update.py)
copies the **currently installed** signed framework into a local three-file
overlay so a test preserves its existing shader resource. The original
IconServices builder above remains a separate historical stage.

For a new X299 base installation, the same corrected helper is accepted by
`prepare.py --scoped-helper` to create a four-file first-install overlay from
matching `26B131` inputs. This complete source build was reproduced locally
with the pinned HAO Patcher and HAO Python 3.12. The
[X299 build guide](../../docs/BUILD.md#desktop-overlays-and-rollback)
has the command. Existing patched installations use the three-file route
so their current shader resource is preserved.

## Later status items and widgets

The `prepare.py` command above is the original **IconServices** profile. It is
not the builder for the December 5 Wi-Fi/Bluetooth status images or the
December 6 global-widget snapshot. Their
[exact historical activation sources and helper hashes](profiles/README.md)
are preserved here, including Weather ASTC and the later Maps exclusion. The
[December 9 case-study builder](../filesystems/physical-x299-20261209/renderbox/build-local.sh)
illustrates a later variant and requires adaptation to a matching local SDK;
it was not the exact source build for the earlier snapshots. See the
[status-item test](../../docs/DECEMBER-5-BREAKTHROUGH.md),
[widget test](../../docs/DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md) and
[fix/source index](../../docs/FIX-SOURCE-INDEX.md) for source and deployment limits.
