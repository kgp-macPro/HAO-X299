# December 6, 2026: Radeon VII hardware video encoding on Golden Gate

This report covers one physical ASUS WS X299 Sage/10G with a Core i9-7980XE,
Radeon VII and macOS 27.2.1 Golden Gate (`26B131`). It records the hardware
video result in the current boot, not a general Golden Gate or AMD GPU fix.

## Failure before the correction

IORegistry advertised AMD H.264 and HEVC video capabilities. VideoToolbox
listed two hardware encoder candidates for each codec, but hardware-only
`VTCompressionSessionCreate` calls failed with `-12903` for both. The four
explicit GVA hardware encoder IDs also failed to create sessions, so the
problem was more than automatic encoder selection.

In the corresponding `VTEncoderXPCService` log, AppleGVA reported that
`dlopen()` failed for
`AMDRadeonVADriver2.bundle/Contents/MacOS/AMDRadeonVADriver2`, followed by GPU
library initialization errors. The bundle in this assembled Golden Gate image
had no executable, and its active x86_64 shared-cache map had no corresponding
module. The pinned Intel Tahoe `25G342` donor cache did contain it.

## Correction and physical result

Using the cache extraction method from [HAO Patcher](https://github.com/lythka/hao-patcher),
we reconstructed the Tahoe AMD VA module as a standalone x86_64 Mach-O,
placed it in the matching bundle, and signed the result. A reversible A/B test
installed the bundle under `/Library/GPUBundles` on the Data volume, measured
both codecs, and removed it. A later installation retained the same bundle
only after both hardware-encoding tests passed again. The EFI, System snapshot
and boot selection were unchanged; no reboot was needed for these tests.

| Physical test | H.264 | HEVC |
| --- | --- | --- |
| Hardware-only compression session | `0` | `0` |
| Hardware selected | Yes | Yes |
| Prepare and submit generated 1280 × 720 frame | `0` | `0` |
| Completion callback | `0` | `0` |
| Encoded output | 6,267 bytes | 6,832 bytes |

All four explicitly selected GVA hardware encoder IDs also opened hardware
sessions after the correction. VideoProc Converter AI subsequently reported
both codecs as **Available**, with its hardware decoder, video processing and
hardware encoder options enabled. Its display of 4K capability is an app
report, not the resolution of our direct encoding test.

[View the physical VideoProc screenshot](../screenshots/images/december-6-video-codec/videoproc-h264-hevc-available.png).

## Limits and distribution

The one-frame VideoToolbox tests verify actual hardware encoding in this boot.
A longer export, direct hardware decoding with a video sample, persistence
across reboot or an OS update, and other Radeon models have not been tested.
VideoProc's decoder and processing checkboxes are status reports, not a
substitute for those tests.

The AMD VA binary is Apple-derived from the owner's pinned Tahoe donor cache.
It remains a private build artifact and is **not** included in this repository
or a public release. HAO supplied the image assembly foundation and cache
extraction method; this Radeon VII video diagnosis and physical A/B result
are specific to our X299 build.
