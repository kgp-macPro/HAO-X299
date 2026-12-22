# December 16 physical X299 UI responsiveness A/B

**Later result (December 20):** lag developed before 20 hours on XID `739358` and became severe after roughly 14 hours across multiple apps, including Mail and System Settings. The
December 16 four-hour improvement did not persist. The subsequent
[scoped RenderBox trial](DECEMBER-20-SCOPED-RENDERBOX.md) records the long-uptime
evidence, the FileProvider regression in its first source revision and the
corrected XID `856185` result. The owner subsequently reported 21 hours of
fluid operation on that new snapshot, extended to 48 hours 15 minutes on
December 22; the [latest elapsed-time screenshot](../screenshots/README.md#december-22-48-hour-x299-uptime)
does not independently measure responsiveness.

This is a **physical Golden Gate 27.2.1 (`26B131`) result on the Radeon VII X299**, not a change to the published experimental.4 EFI or a general HAO release. Two separate, recoverable APFS System snapshots were tested. They address two observed symptoms and should not be treated as one proven root cause.

## Symptoms and isolation

After long uptime, switching System Settings panes was delayed and About This Hack could also feel sluggish. WindowServer logged CoreAnimation fence and synchronization timeouts; a 15-second sample overlapped 37 synchronization timeouts. The later Settings trace showed a 3.286-second first Wi-Fi pane activation, while revisiting an already loaded pane took roughly 0.06 seconds. RenderBox's global `rbfix.dylib` constructor was active in System Settings and its UI extensions. Brave was not running when the lag and WindowServer timeouts had already appeared, so it was not a necessary trigger.

Separately, removing an iPhone Handoff tile sometimes left the **entire Dock background black** until mouse entry or the screenshot shortcut forced a redraw. This was the owner's clarification of the earlier “flicker” description.

## A/B 1: disable the experimental WindowServer queue hook

The installed experimental `windowserver_filter.dylib` (SHA-256 `e9ac8d03e550df6b07089540ea34db6a263f96bb87f0a839a15e1cac20ea751d`) already contains the `HAO_ONEQUEUE_OFF` guard in its [source](../tools/windowserver/vega-onequeue-late-20261206.m). The A/B added `EnvironmentVariables/HAO_ONEQUEUE_OFF = 1` only to `System/Library/LaunchDaemons/com.apple.WindowServer.plist`; the filter binary, RenderBox, EFI and user Data were unchanged. The plist SHA-256 changed from `4ce9863c38fd342407691908c2f0f0b9e17fe878e31c181bd79906855d681093` to `33abe19b8a02d1c9e14863b09ce65c0b2959938ef0e75428e07674793cc20c60`.

The guarded local deploy selected snapshot **XID 733292** (UUID `54FE70DD-78F8-4FD9-A813-CBF983AFA243`) and retained XID 715559 as the direct fallback. Postboot checks verified the active XID, 1,939 registered System files and the live WindowServer environment variable. Display, Finder and Dock appeared normally. In the first Handoff insertion/removal check, the Dock background stayed normal. This single check supports the queue-hook hypothesis for the Dock symptom, but does not establish a general fix or explain the Settings lag. Settings' first-pane delay was still reproducible on this snapshot.

## A/B 2: skip the global RenderBox adapter in Settings UI hosts

Against XID 733292, the next candidate kept the native RenderBox executable code, shader resources and the existing Radeon VII adapter in other hosts. Its [exact activation source](../tools/renderbox/profiles/StatusRenderBoxFix-SettingsSkip-20261216.m) returns before global activation in the System Settings executable and extensions declaring `com.apple.Settings.extension.ui`. Widget extensions use a different extension point and remain eligible. The previous Maps, Brave, YouTube and extFS process exclusions remain. Only the helper, the RenderBox executable's code signature and framework `CodeResources` differ from the preceding snapshot.

| RenderBox file | Before SHA-256 | Candidate SHA-256 |
| --- | --- | --- |
| `Versions/A/rbfix.dylib` | `ade8e1745f9b8a9a168bc19dca563d49f2382362ff5977a87f0db9e556d53153` | `5cfec4588a1929569662934c0f73812954e9d20c869851412f605a7d39e0c4e5` |
| `Versions/A/RenderBox` | `a8d8704d1881698640c4294379b48104525cf151eacd336b12bd7d339dd85821` | `e231c9ecf26b2c9389d86e5b3bc978e99a05414cbf317995a134f1c9778b697a` |
| `Versions/A/_CodeSignature/CodeResources` | `e3e47880a6febe4697e1beacddb93fbdd1ae30ed0c4ad8456d234437c2d42935` | `7e18809acbfed1cfcddde635de1df921eee9002253b01c165a37824f86ad25f3` |

The changed `RenderBox` hash reflects re-signing. The local deployment check compared its executable bytes before the code-signature region and found them identical. The unmodified builder reproduced the prior `rbfix.dylib` byte for byte; the [published builder](../tools/renderbox/profiles/build-settings-skip.sh), using the same Tahoe Xcode clang and SDK, reproduced the candidate helper hash `5cfec458…` from public source. The build command is:

```sh
sh tools/renderbox/profiles/build-settings-skip.sh CLANG_PATH SDK_PATH NEW_OUTPUT_DIRECTORY
```

The guarded local deploy selected snapshot **XID 739358** (UUID `63E5717A-A98A-4054-BDAD-7DC52F7BD831`), with XID 733292 retained as its direct fallback. After reboot, the owner reported that System Settings opened and switched between panes smoothly. About This Hack and the other previously tested desktop features also worked. After more than two hours, System Settings was still smooth. Brave was then started and left running. At more than four hours on this candidate, the owner reported that both System Settings and About This Hack remained smooth with Brave running. A read-only check of the three live RenderBox files in the table above and the WindowServer plist matched all candidate hashes. **This was an interim result:** the later systemwide deterioration is documented above. This A/B does not identify which internal RenderBox call caused the delay or qualify another GPU.

## Reproduction boundary and rollback

The source and build command are public. The exact sealed-System deployment command is a local, machine-bound guard: it checked the `26B131` build, the active and fallback snapshot UUIDs, all 1,939 registered System file hashes, the three candidate hashes, file ownership and the framework signature before creating the next snapshot. It is not a portable installer. Anyone reproducing the A/B needs their own matching Apple RenderBox framework and SDK, a backup and test volume, an independently verified file plan, re-signing, and a recoverable APFS snapshot. The user Data volume was not changed by either A/B. The direct rollback for the Settings candidate is XID 733292; XID 715559 precedes the queue-hook change.

Neither A/B changes HAO Runtime, SimpleBCM or the private EFI. Do not copy the candidate framework or the machine-bound plist to a different build.
