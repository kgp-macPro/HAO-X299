# December 10, 2026: USB host IOData compatibility on physical HAO-X299

**Tested system:** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII, macOS Golden Gate 27.2.1 (`26B131`, Darwin 27.2.0), OpenCore 1.0.5. This is a result on one installation, not a general USB patch or a new EFI release. The patch source is [`tools/usb-host-buffer/make_candidate.py`](../tools/usb-host-buffer/make_candidate.py); the [image gallery](../screenshots/README.md#december-10-microphone-and-camera-on-physical-golden-gate-x299) shows the observed devices and apps.

## Symptom and isolation

On this physical HAO-X299, the HyperX QuadCast 2 appeared in the USB tree but was unavailable as a microphone input. macOS listed the Logitech MX Brio as an audio input and camera, but neither microphone capture nor camera video worked. Both devices worked under Tahoe on the same hardware and connections. The Behringer USB Audio CODEC also worked under Golden Gate without this patch. Moving the QuadCast 2 from the Intel XHCI path to the separate ASMedia `XHC1` controller did not resolve its failure.

An isolated native probe opened otherwise unclaimed USB interfaces on each device. `IOUSBHostObject` buffer creation failed with `IOUSBHostErrorDomain -536870206` (`kIOReturnBadArgument`) for both. A diagnostic interposer traced macOS 27's `IOConnectCallScalarMethod` selector `10` call with **two** scalar inputs: buffer capacity and options. In this build, both relevant `IOUSBHostFamily` user-client dispatch tables declared **one** scalar input for that selector. When the isolated probe supplied only one scalar, buffer creation and mapping succeeded at both 8 and 4096 bytes. That result identified the dispatch-count mismatch; the probe alone did not establish live audio or video.

## Exact OpenCore change

The OpenCore `Kernel/Patch` entry targets `com.apple.iokit.IOUSBHostFamily`, `x86_64`, Darwin `27.0.0`–`27.99.99`. It changes the scalar-input count in the two matching method-table entries from `1` to `2`. The method-table match includes the preceding method's `0` inputs and `2` outputs and the target method's `1` input and `1` output; pointer fields are masked because kernel-collection relocation changes them. The 48-byte masked pattern must match **exactly twice**. In the verified on-disk executable, the match offsets were `0x7c528` and `0x81f38`; the changed byte is at `+32` in each match. The patch's `Count` is `2`, and its `ReplaceMask` writes only that one byte per match. No Apple binary is modified or distributed.

The exact OpenCore entry is below. `Find`, `Mask`, `Replace` and `ReplaceMask` are shown as hexadecimal bytes; they are `Data` values in `config.plist`, not strings. `Mask` ignores the relocated pointer fields, while `ReplaceMask` changes only the scalar-input count byte at offset `+32` in each of the two matches.

```text
Arch:        x86_64
Base:        ""
Comment:     HAO Golden Gate IOUSBHost IOData: accept capacity plus options
Count:       2
Enabled:     true
Identifier:  com.apple.iokit.IOUSBHostFamily
Limit:       0
MinKernel:   27.0.0
MaxKernel:   27.99.99
Skip:        0

Find:
000000000000000000000000000000000200000000000000000000000000000001000000000000000100000000000000

Mask:
0000000000000000ffffffffffffffffffffffffffffffff0000000000000000ffffffffffffffffffffffffffffffff

Replace:
000000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000

ReplaceMask:
0000000000000000000000000000000000000000000000000000000000000000ff000000000000000000000000000000
```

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

Golden Gate booted through the patched 970 PRO EFI. The QuadCast 2 became available as a microphone input, and microphone capture from the MX Brio worked. FaceTime displayed live video from the Brio on its existing rear USB connection; a short QuickTime video recording also succeeded. No second USB kernel patch or physical port change was required.

An earlier USB tree read showed the Brio connected at 480 Mbit/s on `HS06`, with companion `SS06` empty. This did not prevent the later FaceTime video capture.

## Reversal and publication boundary

If the patched 970 PRO EFI fails to boot, select the known Tahoe EFI on the Samsung 860 EVO, mount the 970 PRO EFI, and restore `EFI/OC/config.bak` to `EFI/OC/config.plist` after checking the original hash above. Keep a separate offline EFI backup before changing boot media. This document and generator do not include the owner's complete EFI, the raw EFI image, extracted config, Apple USB binary, or a turnkey patch for other macOS builds.
