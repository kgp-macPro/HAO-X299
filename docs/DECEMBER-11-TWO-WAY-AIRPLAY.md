# December 11, 2026: AirPlay video and audio in both directions on physical X299

**Observed result:** On the physical ASUS WS X299 Sage/10G running macOS Golden Gate 27.2.1 (`26B131`), movie playback over AirPlay worked in both directions with a MacBook Pro M1. The owner confirmed **picture and sound at the receiving device** in each direction. The two [full-size photos](../screenshots/README.md#december-11-airplay-video-and-audio-in-both-directions) show the video portions of the tests; the audio result is the owner's direct observation.

| Source → receiver | Evidence | Owner's result |
| --- | --- | --- |
| X299 → MacBook Pro M1 | [Photo: video on the MacBook Pro](../screenshots/images/december-11-airplay/x299-to-macbook-pro.jpg) | Picture and sound on the MacBook Pro. |
| MacBook Pro M1 → X299 | [Photo: video on the X299 display](../screenshots/images/december-11-airplay/macbook-pro-to-x299.jpg); the MacBook Pro player says “This video is playing on ‘Mac Pro’.” | Picture and sound on the X299. |

Before the [two HAO runtime AirDrop ABI corrections](DECEMBER-11-AIRDROP-HAO.md), the MacBook Pro → X299 AirPlay video test failed; X299 → MacBook Pro had not been completed because local Apple TV movie playback on the X299 failed. With the corrected HAO runtime installed, both directions now work in the observed sessions. The live `/usr/lib/hao/libhao.dylib` still has SHA-256 `1aacf19d4d84120ed9a84224573754631d588ca9922ad497cca5dc2ba26c55c1`, matching the previously boot-verified AirDrop snapshot XID `630379`. The owner reported no separate AirPlay patch for these tests.

The two HAO changes correct `_SFProcessCanShareURL` argument order and an eight-byte Swift `Error??` outer-nil representation at the native-to-arm64e boundary. This before-and-after result supports the view that the corrected runtime restored the tested AirPlay workflow, but **does not isolate which of the two corrections AirPlay needs**. No A/B run reverted either fix while keeping all other state equal. The [AirDrop report](DECEMBER-11-AIRDROP-HAO.md) and [exact source patch](../patches/0003-hao-runtime-airdrop-26B131.patch) explain those changes; this AirPlay result required no additional source patch in the published record.

These are tests of **AirPlay movie playback with video and audio** between the X299 and this MacBook Pro. They do not establish longer-session reliability, audio-only AirPlay, other receivers or other macOS builds. A [separate later HAO identity-library correction enabled one physical Apple Watch unlock](DECEMBER-11-APPLE-WATCH-UNLOCK.md). Screen Mirroring had already been demonstrated separately with a FeatureUnlock test configuration; [wireless Continuity Camera video was demonstrated on December 12](DECEMBER-12-CONTINUITY-CAMERA.md) after enabling a separate macOS host setting. This is a physical result for the specified installation, not a new HAO-X299 release.

The two public JPEG copies preserve the originals' compressed image scans byte-for-byte but remove EXIF/XMP metadata, including GPS coordinates. Their [SHA-256 checksums](../screenshots/images/december-11-airplay/SHA256SUMS) identify the published copies.
