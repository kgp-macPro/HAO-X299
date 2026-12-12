# Wireless Continuity Camera on the physical Golden Gate X299

**December 12, 2026 · macOS Golden Gate 27.2.1 (`26B131`) · ASUS WS X299 Sage/10G · iPhone 18 Pro**

The iPhone now provides live camera video to **QuickTime and FaceTime without a USB cable** on the physical X299. QuickTime also displayed the iPhone camera and microphone while connected by USB. The four approved, full-resolution [test screenshots](../screenshots/README.md#december-12-wireless-continuity-camera-in-quicktime-and-facetime) are linked below and appear as visible previews in the [README breakthrough](../README.md#december-12-2026--breakthrough-wireless-continuity-camera-completes-the-core-x299-integration-).

## The observed blocker

Initially, neither QuickTime nor FaceTime offered the iPhone as a camera on Golden Gate. The same iPhone worked as a Continuity Camera on this X299 under Tahoe. On Golden Gate, the iPhone was visible to the USB hardware tree and to Rapport; AirDrop, AirPlay and Handoff already worked over the SimpleBCM-based Broadcom setup. A targeted restart and trace of `ContinuityCaptureAgent` exposed this explicit host-side gate:

```text
-[CMContinuityCaptureDiscoverySession activate]_block_invoke, skipping because Continuity Camera is disabled on the host side
```

The private macOS Boolean preference `global/continuitycapture/enabled-on-mac` read **`0`** on this host. We also checked two plausible HAO-related alternatives: the active Golden Gate x86_64 cache did not list `MacPro7,1` in the Continuity Camera unsupported-model list, and `-[VCHardwareSettingsMac canDoHEVC]` already returned `1`. Neither explained the observed gate. The checked-in HAO Golden Gate source handles the model list but contains no match for this host-preference key. **The disabled host preference is the immediate cause shown by the trace. The evidence does not establish whether HAO or macOS originally set it to `0`.**

## Exact local correction

We wrote a narrow [source-only diagnostic and setter](../tools/continuity-camera-host-flag.m) using macOS's private `AVCaptureProprietaryDefaultsSingleton`. It reads only `global/continuitycapture/enabled-on-mac`, accepts only an existing Boolean value, changes it only on an explicit `--enable` or `--restore-disabled`, and verifies the result. The API and key were identified by [quantumaks/macos-continuity-camera-fix](https://github.com/quantumaks/macos-continuity-camera-fix); credit for that discovery belongs to its author. This is a private macOS setting, not a new HAO runtime, EFI, kext or System snapshot patch.

For inspection or reproduction on a matching test installation, build the published source with Xcode's macOS SDK and run it as the logged-in user in a normal Terminal session:

```sh
xcrun --sdk macosx clang -Wall -Wextra -Werror -x objective-c \
  -o /private/tmp/hao-continuity-camera-host-flag \
  tools/continuity-camera-host-flag.m \
  -framework CoreFoundation -lobjc
/private/tmp/hao-continuity-camera-host-flag --inspect
/private/tmp/hao-continuity-camera-host-flag --enable
launchctl kickstart -k gui/$(id -u)/com.apple.cmio.ContinuityCaptureAgent
```

On our host, `--inspect` reported `host flag: 0`; `--enable` changed it to `1`, and a fresh process read `host flag: 1`. After restarting the agent, its startup log no longer said Continuity Camera was disabled on the host. The helper is deliberately fail-closed when the private API, key or expected Boolean type is absent. On this host the previous value was `0`, so the local reversal is `--restore-disabled` followed by the same agent restart. Record the original value before changing any other installation. We have **not** verified this private setting across a reboot or on another Golden Gate build.

## Physical evidence

1. We tested QuickTime first. With USB connected, it listed `iPhone 18 Pro Camera` and `iPhone 18 Pro Microphone`, and the owner showed a live iPhone camera view.
2. The owner disconnected the USB cable and reconnected the camera in QuickTime over Wi-Fi. The agent trace reported `Wired:0` at **02:23:47**. At **02:24:46**, with `Wired:0`, the agent dispatched 31 iPhone video frames in one second. The owner captured the new wireless QuickTime live view at that time; the 02:24:54 menu showed `iPhone 18 Pro Camera` selected. This was a new wireless camera connection, not uninterrupted playback from the USB session.
3. Only after the QuickTime tests did the owner test FaceTime. The 02:28:44 FaceTime screenshot shows the iPhone's live view. The 02:29:36 Video menu shows `iPhone 18 Pro Camera` selected without USB.

| QuickTime: wireless camera selected | QuickTime: wireless live view |
| --- | --- |
| <a href="../screenshots/images/december-12-continuity-camera/quicktime-wireless-camera-selected.png"><img src="../screenshots/images/december-12-continuity-camera/quicktime-wireless-camera-selected.png" alt="QuickTime camera menu after reconnecting iPhone 18 Pro Camera over Wi-Fi" width="310"></a> | <a href="../screenshots/images/december-12-continuity-camera/quicktime-wireless-live-video.png"><img src="../screenshots/images/december-12-continuity-camera/quicktime-wireless-live-video.png" alt="QuickTime live video from the reconnected iPhone camera over Wi-Fi" width="390"></a> |

| FaceTime: wireless live view | FaceTime: wireless camera selected |
| --- | --- |
| <a href="../screenshots/images/december-12-continuity-camera/facetime-wireless-live-video.png"><img src="../screenshots/images/december-12-continuity-camera/facetime-wireless-live-video.png" alt="FaceTime displaying the iPhone camera live view without USB" width="390"></a> | <a href="../screenshots/images/december-12-continuity-camera/facetime-wireless-camera-selected.png"><img src="../screenshots/images/december-12-continuity-camera/facetime-wireless-camera-selected.png" alt="FaceTime Video menu showing iPhone 18 Pro Camera selected without USB" width="250"></a> |

The [gallery](../screenshots/README.md#december-12-wireless-continuity-camera-in-quicktime-and-facetime) provides the original-resolution PNGs and SHA-256 checksums. The iPhone microphone appeared in both apps' menus, but an audio recording was not separately checked. Reboot persistence, long sessions, other iPhones and other builds remain untested. The core X299 integration is working in the observed Golden Gate 27.2.1 tests; residual Liquid Glass flicker, Games and the remaining validation list are tracked in the [current README status](../README.md#continuity-and-remaining-issues). A safe path to macOS 27.3 that preserves this known-good build is the next open integration question.

## Credits

[lythka](https://github.com/lythka) and HAO contributors supply the Intel macOS 27 foundation. [laobamac's SimpleBCM](https://github.com/laobamac/SimpleBCM) supplies the working Broadcom wireless setup used in the Continuity tests. [quantumaks](https://github.com/quantumaks/macos-continuity-camera-fix) identified the private macOS host-preference API and key. This record distinguishes their work from our local diagnosis, guarded helper and physical X299 test.
