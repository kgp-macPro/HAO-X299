# December 10, 2026: USB host IOData compatibility on physical HAO-X299

**Tested system:** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII, macOS Golden Gate 27.2.1 (`26B131`, Darwin 27.2.0), OpenCore 1.0.5. This is a result on one installation, not a general USB patch or a new EFI release. The patch source is [`tools/usb-host-buffer/make_candidate.py`](../tools/usb-host-buffer/make_candidate.py); the [image gallery](../screenshots/README.md#december-10-usb-audio-and-camera-on-physical-golden-gate-x299) shows the observed devices and apps.

## Symptom and isolation

On the existing physical USB connections, the HyperX QuadCast 2 appeared in the USB tree but was absent from macOS audio inputs. The Logitech MX Brio appeared as an audio input and as a camera device, but initially provided no video in FaceTime or Logi Tune. Both peripherals worked under Tahoe on this machine. Moving the QuadCast from the Intel XHCI path to the separate ASMedia `XHC1` controller did not change its failure, so an individual port or Intel-only controller fault did not explain the observation.

An isolated native probe opened otherwise unclaimed USB interfaces on each device. `IOUSBHostObject` buffer creation failed with `IOUSBHostErrorDomain -536870206` (`kIOReturnBadArgument`) for both. A diagnostic interposer traced macOS 27's `IOConnectCallScalarMethod` selector `10` call with **two** scalar inputs: buffer capacity and options. In this build, both relevant `IOUSBHostFamily` user-client dispatch tables declared **one** scalar input for that selector. When the isolated probe supplied only one scalar, buffer creation and mapping succeeded at both 8 and 4096 bytes. That result identified the dispatch-count mismatch; the probe alone did not establish live audio or video.

## Exact OpenCore change

The OpenCore `Kernel/Patch` entry targets `com.apple.iokit.IOUSBHostFamily`, `x86_64`, Darwin `27.0.0`–`27.99.99`. It changes the scalar-input count in the two matching method-table entries from `1` to `2`. The method-table match includes the preceding method's `0` inputs and `2` outputs and the target method's `1` input and `1` output; pointer fields are masked because kernel-collection relocation changes them. The 48-byte masked pattern must match **exactly twice**. In the verified on-disk executable, the match offsets were `0x7c528` and `0x81f38`; the changed byte is at `+32` in each match. The patch's `Count` is `2`, and its `ReplaceMask` writes only that one byte per match. No Apple binary is modified or distributed.

The [candidate generator](../tools/usb-host-buffer/make_candidate.py) refuses to run unless the installed `/System/Library/Extensions/IOUSBHostFamily.kext/Contents/MacOS/IOUSBHostFamily` has SHA-256 `2c4299b3f9b517e22ab0002f0fb274af36ef04f56f9e1f7156ee9c75431ec383`, the two expected offsets match, and an offline dry run changes exactly two bytes. It takes an existing OpenCore config as input, creates a **different output file**, and appends one `Kernel/Patch` entry. It does not write the mounted EFI. The hash and offsets are build-specific; a different driver needs a fresh analysis, not removal of these guards.

```sh
python3 tools/usb-host-buffer/make_candidate.py \
  --config /path/to/your/extracted/config.plist \
  --output /path/to/a/new/config-usb-candidate.plist
plutil -lint /path/to/a/new/config-usb-candidate.plist
/path/to/matching/OpenCore/Utilities/ocvalidate/ocvalidate \
  /path/to/a/new/config-usb-candidate.plist
```

On this machine, the candidate was built from the **current Samsung 970 PRO EFI config**, not from the repository's sample EFI. The input and output parsed plists differed only by the appended patch. `plutil -lint` and the matching OpenCore 1.0.5 `ocvalidate` passed before and after installing the candidate. A read-only raw copy of the active 970 PRO EFI and an offline rehearsal copy were made locally. The original config was retained on that EFI as `EFI/OC/config.bak`; its SHA-256 is `4f3b381080ca68fe2b4a4e08f72a4f417c2ef14684c9f4a075684b2a1856ac9e`. The tested patched `config.plist` hash is `d905a93211044973b293c6623e4fd8dbcd6bbd858f93fc0835851adbc47f747d`. The real EFI was not reformatted or repaired. Its previously observed FAT allocation warnings are separate from this USB result. The raw EFI and machine-specific configs remain private.

## Result after boot

Golden Gate booted through the patched 970 PRO EFI. The QuadCast 2 then appeared as a USB audio input, and the MX Brio microphone operated as an input. FaceTime subsequently displayed live video from the Brio **on its existing rear USB connection**; a short QuickTime movie also contains video and an audio track. No second USB kernel patch or physical port change was required. An earlier Logi Tune preview remained black, so this report does not claim that its preview works. An early USB tree read showed the Brio at 480 Mbit/s on `HS06`, with companion `SS06` empty; this did not prevent the later FaceTime video result. The reason for the earlier black preview is not established.

The first FaceTime call and local audio tests after the patch sounded distorted and choppy. Changing the QuadCast format to 44.1 kHz alone did not cure that result. After a later restart, the owner reported a clean short QuickTime video test; the exact QuickTime microphone selection was not recorded. A subsequent FaceTime call audio test has **not** been confirmed. A displayed Voice Memos recording was made before that restart and is excluded from the current success evidence. Loopback previously helped the owner's Tahoe audio routing, but a sample-rate mismatch has not been isolated as the cause of the Golden Gate distortion. The USB host patch establishes device enumeration and the observed live camera stream; it does not by itself certify every audio workflow.

## Reversal and publication boundary

If the patched 970 PRO EFI fails to boot, select the known Tahoe EFI on the Samsung 860 EVO, mount the 970 PRO EFI, and restore `EFI/OC/config.bak` to `EFI/OC/config.plist` after checking the original hash above. Keep a separate offline EFI backup before changing boot media. This document and generator do not include the owner's complete EFI, the raw EFI image, extracted config, Apple USB binary, or a turnkey patch for other macOS builds.
