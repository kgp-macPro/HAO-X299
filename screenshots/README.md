# X299 evidence gallery

## December 29: first user-reported Ryzen desktop milestone

**Thank you, [artefvck](https://github.com/artefvck), for the first successful
Ryzen build reaching the desktop reported to our project.** He reports Navi 23
and Picasso boots after a Zen+-related AvatarKit/VFX workaround. This is a
contributor result, not a physical X299 test. The Zen+ patch is unreviewed;
post-installation remains open, with placeholder icons and black widgets
visible. The screenshot does not identify which GPU drives this session.
[Full report and limits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md)
· [Source comment](https://github.com/kgp-macPro/HAO-X299/issues/2#issuecomment-8199589353)
· [Original-image SHA-256](images/december-29-artefvck-ryzen/SHA256SUMS).

<a href="images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png"><img src="images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png" alt="artefvck's supplied Ryzen desktop screenshot, with post-installation icons and widgets still incomplete" width="760"></a>

<a href="images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png"><img src="images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png" alt="artefvck's second screenshot displays Ryzen 5 3400G, 16 GB RAM and Golden Gate 27.2.1" width="760"></a>

*The second unmodified screenshot displays the reported CPU, memory and OS
version. It does not show the build number or identify the active GPU.*

## December 28 community report: LuLu 4.6.0 after Tahoe migration

**Thank you, [bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/), for the activation report and screenshot.**
The terminal shows Golden Gate `27.2.1 / 26B131` and LuLu `4.6.0` at
`[activated enabled]`; the app menu reports enabled. This is his contributor
result after migration of a Tahoe-approved installation, not an X299 rerun or
a documented connection-blocking test.

<a href="images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg"><img src="images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg" alt="LuLu 4.6.0 activated enabled on bliss95's Golden Gate 26B131 installation" width="760"></a>

[Full report](../docs/DECEMBER-28-LULU-USER-REPORT.md) · [App-list entry](../docs/APP-COMPATIBILITY.md#december-28-community-report-lulu-460-after-tahoe-migration)
· [Original-image SHA-256](images/december-28-bliss95-lulu/SHA256SUMS).


## December 27 community report: bliss95's B360 / RX 6600 XT

**Thank you, [bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/),
for the first user-reported accelerated Navi 23 desktop in this project.**
This is his ASUS TUF B360 Pro Gaming / Core i5-8400 / RX 6600 XT 8 GB
(`1002:73ff`) on Golden Gate 27.2.1 / `26B131`, not the X299 reference host.
The original unmodified screenshot accompanies his validation summary.
[Full report and evidence boundaries](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
· [SHA-256 checksum](images/december-27-bliss95-navi23/SHA256SUMS).

<a href="images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg"><img src="images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg" alt="bliss95's user-reported ASUS B360, i5-8400 and RX 6600 XT Golden Gate 26B131 desktop" width="760"></a>

*User report and screenshot; complete installed hashes, exact reference-package
correspondence, HDR and sustained-uptime qualification remain unestablished.*

## December 26 camera and audio permissions

Six unchanged owner-provided screenshots are published at the owner's
explicit request. [Complete source and test record](../docs/DECEMBER-26-DEVICE-PERMISSIONS.md)
· [SHA-256 checksums](images/december-26-device-permissions/SHA256SUMS).

| Camera access | Microphone access |
| --- | --- |
| <a href="images/december-26-device-permissions/camera.png"><img src="images/december-26-device-permissions/camera.png" alt="Camera permissions: Logi Tune and OBS on" width="360"></a> | <a href="images/december-26-device-permissions/microphone.png"><img src="images/december-26-device-permissions/microphone.png" alt="Microphone permissions: ARK, Logi Tune and OBS on" width="360"></a> |

| System-audio access | Loopback routing |
| --- | --- |
| <a href="images/december-26-device-permissions/screen-and-system-audio.png"><img src="images/december-26-device-permissions/screen-and-system-audio.png" alt="Screen and system audio settings; ARK system-audio-only grant" width="360"></a> | <a href="images/december-26-device-permissions/loopback-routing.png"><img src="images/december-26-device-permissions/loopback-routing.png" alt="Loopback with active Pass-Thru routing and output meters" width="360"></a> |

| OBS camera preview | Logi Tune camera preview |
| --- | --- |
| <a href="images/december-26-device-permissions/obs-mx-brio.png"><img src="images/december-26-device-permissions/obs-mx-brio.png" alt="OBS 33.0.3 showing MX Brio video and an active Mic/Aux meter" width="360"></a> | <a href="images/december-26-device-permissions/logi-tune-mx-brio.png"><img src="images/december-26-device-permissions/logi-tune-mx-brio.png" alt="Logi Tune showing MX Brio camera preview" width="360"></a> |

*The six new grants are Camera/Microphone for Logi Tune and OBS and
Microphone/System Audio Only for ARK. Other existing switches in these
images were not added by this operation. Loopback's still shows active
Pass-Thru while its hardware microphone sources are off; actual app use
was separately confirmed by the owner.*

Open a section to see the evidence and its test conditions. Each image links to its full-resolution public copy.

## December 25 native LG HDR enabled

The owner-provided, unmodified screenshot shows **LG HDR 5K**, **60 Hertz**
and the **High Dynamic Range switch on**. The tested host is the physical
X299/Radeon VII on Golden Gate `26B131`, System XID `972053`, with original
RadeonBoost active and the legacy LG EDID injector disabled in EFI. The
owner confirmed the exact monitor model as **LG 34WK95U-W**.
Those configuration checks are recorded separately; the owner reports
artifact-free HDR/SDR switching. A still image records the UI state,
not the behavior throughout switching or extended uptime.
[Exact test and build instructions](../docs/DECEMBER-25-NATIVE-HDR.md) ·
[SHA-256 checksum](images/december-25-native-hdr/SHA256SUMS).

<a href="images/december-25-native-hdr/hdr-enabled-lg-5k.png"><img src="images/december-25-native-hdr/hdr-enabled-lg-5k.png" alt="Physical X299 Radeon VII with LG 34WK95U-W: LG HDR 5K Displays settings at 60 Hz with High Dynamic Range switched on" width="420"></a>

*Physical X299/Radeon VII: LG 34WK95U-W (LG HDR 5K in macOS), 60 Hz, High Dynamic Range enabled. Original RadeonBoost and the disabled LG override were verified separately; artifact-free HDR/SDR switching is the owner's observed result.*

## December 22 48-hour X299 uptime

The owner approved this unmodified GT Uptime screenshot for publication. It
shows `2d 00:15` uptime and `2d 00:23` awake time on the physical Radeon VII
X299. The owner reports that the corrected scoped RenderBox installation
remained fluid at this point. The image verifies the elapsed time, not the
running snapshot or the responsiveness of individual apps. [Trial and test
limits](../docs/DECEMBER-20-SCOPED-RENDERBOX.md) · [SHA-256
checksum](images/december-22-uptime/SHA256SUMS).

[![GT Uptime showing 2 days and 15 minutes on the X299](images/december-22-uptime/gt-uptime-48h15m.png)](images/december-22-uptime/gt-uptime-48h15m.png)

## December 12 wireless Continuity Camera in QuickTime and FaceTime

The owner approved these four screenshots for publication. They are byte-for-byte copies of the original PNGs. QuickTime was tested first: after showing the iPhone camera over USB, the owner disconnected the cable and reconnected the camera in QuickTime over Wi-Fi. The QuickTime images show that new wireless live view and camera selection. The agent trace reported `Wired:0` at 02:23:47 and dispatched video frames at the 02:24:46 screenshot. Only afterward did the owner test FaceTime; its images show the iPhone's live view and selected camera without USB. The microphone appeared in the menus but was not separately recorded. [SHA-256 checksums](images/december-12-continuity-camera/SHA256SUMS) · [Exact host-setting correction and limits](../docs/DECEMBER-12-CONTINUITY-CAMERA.md).

**Four test screenshots — click a preview to open the full-size image:**

| QuickTime camera selection | QuickTime wireless live view |
| --- | --- |
| <a href="images/december-12-continuity-camera/quicktime-wireless-camera-selected.png"><img src="images/december-12-continuity-camera/quicktime-wireless-camera-selected.png" alt="QuickTime menu showing iPhone 18 Pro Camera reconnected over Wi-Fi" width="310"></a> | <a href="images/december-12-continuity-camera/quicktime-wireless-live-video.png"><img src="images/december-12-continuity-camera/quicktime-wireless-live-video.png" alt="QuickTime displaying the reconnected iPhone camera's live video over Wi-Fi" width="390"></a> |

| FaceTime wireless live view | FaceTime camera selection |
| --- | --- |
| <a href="images/december-12-continuity-camera/facetime-wireless-live-video.png"><img src="images/december-12-continuity-camera/facetime-wireless-live-video.png" alt="FaceTime displaying the iPhone camera live view without USB" width="390"></a> | <a href="images/december-12-continuity-camera/facetime-wireless-camera-selected.png"><img src="images/december-12-continuity-camera/facetime-wireless-camera-selected.png" alt="FaceTime Video menu showing iPhone 18 Pro Camera selected" width="250"></a> |

## December 12 Ethernet-to-Wi-Fi Internet Sharing

The owner approved all four screenshots for publication. They document macOS Internet Sharing from `Ethernet 1` to **Wi-Fi only**, the “Mac Pro” WPA2-Personal network, the iPhone 18 Pro joining it, and Safari loading the public GitHub repository. The owner confirmed cellular data was disabled during the Safari test; that condition is not visible in the screenshots. These are byte-for-byte PNG copies. The Wi-Fi password is obscured in the configuration image. [SHA-256 checksums](images/december-12-internet-sharing/SHA256SUMS) · [Configuration and test limits](../docs/DECEMBER-12-ETHERNET-WIFI-INTERNET-SHARING.md).

**Four test screenshots — click a preview to open the full-size image:**

| Wi-Fi Options: “Mac Pro”, WPA2-Personal | Sharing on: Ethernet 1 → Wi-Fi |
| --- | --- |
| <a href="images/december-12-internet-sharing/wifi-options-ssid.png"><img src="images/december-12-internet-sharing/wifi-options-ssid.png" alt="Wi-Fi Options for the Mac Pro Internet Sharing network" width="310"></a> | <a href="images/december-12-internet-sharing/ethernet-to-wifi-sharing-on.png"><img src="images/december-12-internet-sharing/ethernet-to-wifi-sharing-on.png" alt="Internet Sharing enabled from Ethernet 1 to Wi-Fi only" width="310"></a> |

| iPhone joined “Mac Pro” | Safari loaded GitHub over the shared Wi-Fi |
| --- | --- |
| <a href="images/december-12-internet-sharing/iphone-joined-mac-pro.png"><img src="images/december-12-internet-sharing/iphone-joined-mac-pro.png" alt="iPhone Wi-Fi settings with Mac Pro joined" width="210"></a> | <a href="images/december-12-internet-sharing/iphone-safari-over-shared-wifi.png"><img src="images/december-12-internet-sharing/iphone-safari-over-shared-wifi.png" alt="iPhone Safari showing the HAO-X299 GitHub page" width="210"></a> |

## December 11 Apple Watch Unlock on physical Golden Gate X299

The owner's photo shows the paired Watch reporting “Mac Pro – Mit dieser Apple Watch entsperrt” after it unlocked the physical X299. The owner confirmed the unlock after the first password login following reboot. This documents one successful unlock, not long-term reliability. The public JPEG is upright in its pixels, independent of EXIF orientation, and has EXIF/XMP metadata removed. [SHA-256 checksum](images/december-11-apple-watch-unlock/SHA256SUMS) · [Exact HAO fix and test boundaries](../docs/DECEMBER-11-APPLE-WATCH-UNLOCK.md).

[![Watch showing that it unlocked the physical Golden Gate X299 Mac Pro](images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)](images/december-11-apple-watch-unlock/apple-watch-unlocked-x299.jpg)

## December 11 AirPlay video and audio in both directions

These two photos document video playback between the physical Golden Gate X299 and a MacBook Pro M1. The owner confirmed sound at the receiver in both directions. The photos show video; they do not themselves prove the audio observation. The public JPEG copies preserve the compressed image scans while removing EXIF/XMP metadata, including GPS coordinates. [SHA-256 checksums](images/december-11-airplay/SHA256SUMS) · [Test record and limits](../docs/DECEMBER-11-TWO-WAY-AIRPLAY.md).

| X299 → MacBook Pro M1 | MacBook Pro M1 → X299 |
| --- | --- |
| <a href="images/december-11-airplay/x299-to-macbook-pro.jpg"><img src="images/december-11-airplay/x299-to-macbook-pro.jpg" alt="AirPlay movie from X299 playing on the MacBook Pro" width="390"></a> | <a href="images/december-11-airplay/macbook-pro-to-x299.jpg"><img src="images/december-11-airplay/macbook-pro-to-x299.jpg" alt="AirPlay movie from MacBook Pro playing on the X299 display" width="390"></a> |

## December 11 two-way AirDrop on physical Golden Gate X299

These are byte-for-byte copies of the owner's three screenshots, approved for publication. The [technical report](../docs/DECEMBER-11-AIRDROP-HAO.md) identifies the two HAO runtime corrections and the exact physical test scope. The X299 send shown below completed to both recipients; the owner confirmed that the files arrived and opened on the iPhone and MacBook Pro. Before this correction, incoming AirDrop had already passed four times from the iPhone and five times from the MacBook Pro.

**X299 → iPhone 18 Pro and MacBook Pro M1, both Sent:**

[![AirDrop on physical X299 shows Sent to both iPhone 18 Pro and MacBook Pro M1](images/december-11-airdrop/x299-to-iphone-and-macbook.png)](images/december-11-airdrop/x299-to-iphone-and-macbook.png)

| MacBook Pro M1 → X299, Sent | iPhone 18 Pro → X299, Gesendet |
| --- | --- |
| <a href="images/december-11-airdrop/macbook-to-x299.png"><img src="images/december-11-airdrop/macbook-to-x299.png" alt="MacBook Pro shows Sent to the physical X299" width="390"></a> | <a href="images/december-11-airdrop/iphone-to-x299.png"><img src="images/december-11-airdrop/iphone-to-x299.png" alt="iPhone shows Gesendet to the physical X299" width="230"></a> |

[Original file SHA-256 checksums](images/december-11-airdrop/SHA256SUMS) · [Exact HAO patch](../patches/0003-hao-runtime-airdrop-26B131.patch) · [Back to Breaking News](../README.md#breaking-news)

## December 10 microphone and camera on physical Golden Gate X299

These nine images document the December 10 USB host result on the physical X299: the HyperX QuadCast 2 microphone and the Logitech MX Brio webcam and microphone. The QuadCast photo is stored upright in its image pixels so that it does not depend on orientation metadata; camera metadata is removed from both device photos. The seven PNG screenshots are copies of the owner's files. [SHA-256 checksums](images/december-10-usb-host/SHA256SUMS). The owner explicitly approved the FaceTime screenshot with its visible contact names and portraits for publication. The [technical report](../docs/DECEMBER-10-USB-HOST-BUFFER.md) gives the exact patch, validation and observed results.

**HyperX QuadCast 2:**

[![HyperX QuadCast 2 microphone in the physical HAO-X299 setup](images/december-10-usb-host/hyperx-quadcast-2.jpeg)](images/december-10-usb-host/hyperx-quadcast-2.jpeg)

| Logitech MX Brio | HyperX input in Sound | MX Brio input in Sound |
| --- | --- | --- |
| [![Logitech MX Brio on the physical X299](images/december-10-usb-host/mx-brio.jpg)](images/december-10-usb-host/mx-brio.jpg) | [![QuadCast 2 appears in Sound inputs](images/december-10-usb-host/sound-hyperx-quadcast-2.png)](images/december-10-usb-host/sound-hyperx-quadcast-2.png) | [![MX Brio appears in Sound inputs](images/december-10-usb-host/sound-mx-brio.png)](images/december-10-usb-host/sound-mx-brio.png) |

| Audio MIDI Setup: HyperX | Audio MIDI Setup: Brio | System Information: audio devices |
| --- | --- | --- |
| [![QuadCast 2 in Audio MIDI Setup](images/december-10-usb-host/audio-midi-hyperx-quadcast-2.png)](images/december-10-usb-host/audio-midi-hyperx-quadcast-2.png) | [![MX Brio in Audio MIDI Setup](images/december-10-usb-host/audio-midi-mx-brio.png)](images/december-10-usb-host/audio-midi-mx-brio.png) | [![System Information lists QuadCast 2 and MX Brio](images/december-10-usb-host/system-information-usb-audio.png)](images/december-10-usb-host/system-information-usb-audio.png) |

| Live FaceTime video | Short QuickTime video playback |
| --- | --- |
| [![FaceTime shows a live image from the MX Brio](images/december-10-usb-host/facetime-mx-brio-live-video.png)](images/december-10-usb-host/facetime-mx-brio-live-video.png) | [![QuickTime plays a short MX Brio test recording](images/december-10-usb-host/quicktime-mx-brio-video.png)](images/december-10-usb-host/quicktime-mx-brio-video.png) |

[Exact USB patch and its test boundaries](../docs/DECEMBER-10-USB-HOST-BUFFER.md) · [Back to the Breaking News entry](../README.md#breaking-news)

## December 10 A day at the Office

These seven files are byte-for-byte copies of the owner's screenshots, with [SHA-256 checksums](images/december-10-office/SHA256SUMS). They document office apps, the ProXpress C2680FX setup, a VueScan scan and an iPhone AirPrint job on the physical Golden Gate X299. The owner separately retested editing in Pages, Numbers and Keynote, reported that Microsoft Word, Excel, PowerPoint and Adobe Acrobat worked well after a system restart, and confirmed successful printing from an iPhone running iOS 27. The pictures show the visible workflows; they are not a test of every feature in those apps or of every printer function.

| Microsoft Word and Excel | PowerPoint and Adobe Acrobat |
| --- | --- |
| [![Word calendar and Excel budget open on Golden Gate](images/december-10-office/office-word-excel.png)](images/december-10-office/office-word-excel.png) | [![PowerPoint presentation and Acrobat PDF open on Golden Gate](images/december-10-office/office-powerpoint-acrobat.png)](images/december-10-office/office-powerpoint-acrobat.png) |

**Pages, Numbers and Keynote:**

[![Pages, Numbers and Keynote open together on Golden Gate](images/december-10-office/iwork-pages-numbers-keynote.png)](images/december-10-office/iwork-pages-numbers-keynote.png)

| macOS printer sharing and Generic PostScript driver | VueScan 9.8.60.06 network duplex scan to a two-page PDF |
| --- | --- |
| [![ProXpress C2680FX shared on macOS with Generic PostScript Printer driver](images/december-10-office/printer-sharing-postscript.png)](images/december-10-office/printer-sharing-postscript.png) | [![VueScan 9.8.60 showing a two-page PDF scan from the Samsung duplex feeder](images/december-10-office/vuescan-duplex-pdf.png)](images/december-10-office/vuescan-duplex-pdf.png) |

| iPhone printer selection | iPhone print job |
| --- | --- |
| [![iPhone print dialog selecting ProXpress C2680FX through AirPrint](images/december-10-office/iphone-airprint-selection.png)](images/december-10-office/iphone-airprint-selection.png) | [![iPhone print job sent to ProXpress C2680FX through AirPrint](images/december-10-office/iphone-airprint-print-job.jpeg)](images/december-10-office/iphone-airprint-print-job.jpeg) |

The C2680FX is connected via IPP with macOS's Generic PostScript driver. macOS Printer Sharing and [sapireli's AirPrint Bridge](https://github.com/sapireli/AirPrint_Bridge) provide iPhone discovery and printing; the printer is not claimed to have native AirPrint support. VueScan supplies scanning. [Owner's updated setup guide](https://www.insanelymac.com/forum/topic/361618-samsung-proxpress-c2680fx-fully-functional-on-macos-26-tahoe-airprint-on-iphoneipad-ios-1826/) · [Back to the README](../README.md#breaking-news).

## December 9 Paragon apps and ESP Mounter update

These are byte-for-byte copies of the owner's two later screenshots, with [SHA-256 checksums](images/december-9-paragon-esp-update/SHA256SUMS). The first shows the licensed Paragon NTFS for Mac and extFS for Mac windows open with Windows and Ubuntu mounted. The second shows [ESP Mounter](https://www.insanelymac.com/forum/files/file/1077-esp-mounter-ultimate-espefi-mounter/) by [Cyberdevs](https://www.insanelymac.com/forum/topic/361492-esp-mounter/) and the mounted EFI icons. The owner confirmed that Scratch ExFAT auto-mounted after reboot. The Samsung 840 EVO's Windows EFI remains unmounted after read-only sector I/O errors; its separate NTFS data volume works. FAT16TEST is MBR and has no EFI partition.

**Paragon NTFS and extFS applications, 16:01:**

[![Paragon NTFS for Mac and extFS for Mac open side by side, showing mounted Windows NTFS and Ubuntu extFS 4 volumes](images/december-9-paragon-esp-update/paragon-ntfs-extfs-apps.png)](images/december-9-paragon-esp-update/paragon-ntfs-extfs-apps.png)

**ESP Mounter and EFI desktop icons, 16:48:**

[![ESP Mounter displays mounted EFI partitions beside Golden Gate desktop icons, with the Windows EFI mount exception visible](images/december-9-paragon-esp-update/esp-mounter-mounted-efi.png)](images/december-9-paragon-esp-update/esp-mounter-mounted-efi.png)

[Exact extFS UI fix, ESP test boundaries and credits](../docs/DECEMBER-9-PARAGON-ESP-UPDATE.md) · [Back to the README update](../README.md#december-9-2026--update-paragon-apps-and-esp-mounter-on-golden-gate)

## December 9 filesystems on physical Golden Gate X299

These twelve PNGs are byte-for-byte copies of the owner's specifically named Desktop files, with [SHA-256 checksums](images/december-9-filesystems/SHA256SUMS). They show one physical Golden Gate 27.2.1 (`26B131`) session. A mounted volume is visible in the screenshots; the owner separately confirmed a small file copy **to and from** Ubuntu, Windows, Scratch, FAT16TEST, FAT32TEST and HFS+TEST. Paragon extFS for Mac and NTFS for Mac supply the proprietary extFS 4 and NTFS drivers. The two Disk Utility menus show available choices, not successful tests of every listed format or partition scheme. No About This Hack image or Paragon account screenshot is part of this set.

**Mounted volumes on the desktop:**

![Desktop with Golden Gate, Tahoe, Ubuntu, Windows, Scratch, FAT16TEST, FAT32TEST and HFS+TEST volumes in a three by three grid](images/december-9-filesystems/Breakthrough.png)

| APFS: Golden Gate Data | APFS: Tahoe Data | APFS: Tahoe-beta Data |
| --- | --- | --- |
| [![Golden Gate APFS Data volume in Disk Utility](images/december-9-filesystems/APFS-1.png)](images/december-9-filesystems/APFS-1.png) | [![Tahoe APFS Data volume in Disk Utility](images/december-9-filesystems/APFS-2.png)](images/december-9-filesystems/APFS-2.png) | [![Tahoe-beta APFS Data volume in Disk Utility](images/december-9-filesystems/APFS-3.png)](images/december-9-filesystems/APFS-3.png) |

| Ubuntu: Paragon extFS 4 | Windows: Paragon NTFS | Scratch: ExFAT |
| --- | --- | --- |
| [![Mounted Ubuntu extFS 4 volume](images/december-9-filesystems/extFS.png)](images/december-9-filesystems/extFS.png) | [![Mounted Windows NTFS volume](images/december-9-filesystems/NTFS.png)](images/december-9-filesystems/NTFS.png) | [![Mounted Scratch ExFAT volume](images/december-9-filesystems/exFAT.png)](images/december-9-filesystems/exFAT.png) |

| USB: FAT16 | USB: FAT32 | USB: HFS+ Journaled |
| --- | --- | --- |
| [![Mounted FAT16TEST USB volume](images/december-9-filesystems/FAT16.png)](images/december-9-filesystems/FAT16.png) | [![Mounted FAT32TEST USB volume](images/december-9-filesystems/FAT32.png)](images/december-9-filesystems/FAT32.png) | [![Mounted HFS+TEST journaled USB volume](images/december-9-filesystems/HFS+.png)](images/december-9-filesystems/HFS+.png) |

| Disk Utility format choices | Disk Utility partition map choices |
| --- | --- |
| [![Format menu showing APFS, HFS+, extFS, ExFAT, FAT and NTFS choices](images/december-9-filesystems/System-File-Format.png)](images/december-9-filesystems/System-File-Format.png) | [![Partition map menu showing GUID, Master Boot Record and Apple Partition Map choices](images/december-9-filesystems/GUID.png)](images/december-9-filesystems/GUID.png) |

[Exact change sequence, test limits, source and credits](../docs/DECEMBER-9-FILESYSTEMS.md) · [Breaking News](../README.md#breaking-news)

## December 7 Xcode 27.2 and installed Intel Command Line Tools

These are the **three original PNG files** supplied by the owner, copied byte for byte. They show the physical X299 running Golden Gate 27.2.1 (`26B131`). The Terminal capture is the complete installed CLT 27.2 proof: C, C++, Swift, CLT Python and SwiftPM ran; the compiled outputs were x86_64. Its SwiftPM test used the native engine with the build sandbox disabled. The Xcode chooser confirms version 27.2 opening from the Dock. The `Build Succeeded / No Issues` image was captured after an **incremental** CProbe build; an earlier clean compile showed a serialized-diagnostics warning, so this is not evidence that clean builds are warning-free. A genuine Swift REPL and LLDB debugging remain open.

**Installed CLT 27.2 proof, 23:18:**

[![Installed Intel CLT 27.2 proof in Terminal with successful C, C++, Swift, Python and SwiftPM samples](images/december-7-xcode27-intel/installed-clt27-c-cpp-swift-python-swiftpm.png)](images/december-7-xcode27-intel/installed-clt27-c-cpp-swift-python-swiftpm.png)

**Xcode 27.2 app from the Dock, 23:12:**

[![Xcode 27.2 welcome window with CProbe project and Xcode Dock icon](images/december-7-xcode27-intel/xcode-27.2-welcome-from-dock.png)](images/december-7-xcode27-intel/xcode-27.2-welcome-from-dock.png)

**CProbe incremental `Build Succeeded / No Issues`, 21:12:**

[![Xcode 27.2 CProbe project with Build Succeeded and No Issues after an incremental build](images/december-7-xcode27-intel/xcode-27.2-cprobe-build-succeeded-no-issues.png)](images/december-7-xcode27-intel/xcode-27.2-cprobe-build-succeeded-no-issues.png)

[Exact build and installation record](../docs/DECEMBER-7-XCODE27-INTEL.md) · [Back to the Breaking News entry](../README.md#december-7-2026--xcode-272-and-intel-command-line-tools-on-golden-gate)

## December 6 Giant Breakthrough: widgets and dynamic app icons

These four owner-supplied captures come from the physical Radeon VII X299 running Golden Gate 27.2.1 (`26B131`) on System snapshot XID `465063`. The owner confirms that all widgets available under “Widgets” and all dynamic app icons work. The global RenderBox adapter was active in Dock, `chronod`, the widget extensions and `loginwindow`. The 18:35 full desktop image shows the Calendar Dock tile displaying the current **Sun 6** date; the 18:30 close-up shows populated desktop widgets; the clearer 18:44 gallery image shows populated previews; and the 17:48 capture shows the login screen. The earlier per-user Calendar `dock-extra` setting was restored to `true` for the Dock result; the Calendar app bundle and EFI were unchanged. The separate Liberator shader variant had not yet been installed when these screenshots were taken; it was boot-tested later on XID `482918`. The public copies preserve the screenshot pixels and omit EXIF/XMP text metadata.

**Widget gallery, 18:44:**

[![Golden Gate widget picker displaying populated available widget previews on the physical Radeon VII X299](images/december-6-widgets-calendar/widget-gallery.png)](images/december-6-widgets-calendar/widget-gallery.png)

**Desktop widgets, 18:30:**

[![Close-up of populated Golden Gate desktop widgets on the physical Radeon VII X299](images/december-6-widgets-calendar/desktop-widgets-closeup.png)](images/december-6-widgets-calendar/desktop-widgets-closeup.png)

**Full desktop and Calendar Dock date, 18:35:**

[![Physical X299 desktop with populated widgets and the Calendar Dock tile showing Sun 6](images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)](images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)

**Login screen, 17:48:**

[![Golden Gate login screen rendered on the physical X299 Radeon VII](images/december-6-widgets-calendar/login-screen.png)](images/december-6-widgets-calendar/login-screen.png)

[Technical record and credits](../docs/DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md) · [Back to the Breaking News entry](../README.md#december-6-2026--giant-breakthrough-all-widgets-and-dynamic-app-icons)

## December 6 Radeon VII hardware video encoding

This capture is from the physical X299 running macOS 27.2.1 Golden Gate (`26B131`) after the AMD VA module was restored on the Data volume. VideoProc Converter AI reports H.264 and HEVC as available and shows hardware decoder, processing and encoder options enabled. A separate VideoToolbox test hardware-encoded one 1280 × 720 frame with each codec; the app's 4K capability display is not a measured 4K export. Direct decoding, a longer export and reboot persistence remain open. The public copy retains the original image data but has its EXIF and text metadata removed.

[![VideoProc reports H.264 and HEVC available with hardware acceleration options enabled on the Golden Gate Radeon VII X299](images/december-6-video-codec/videoproc-h264-hevc-available.png)](images/december-6-video-codec/videoproc-h264-hevc-available.png)

[Technical record](../docs/DECEMBER-6-VIDEO-CODEC.md) · [Back to the Breaking News entry](../README.md#december-6-2026--breakthrough-radeon-vii-h264-and-hevc-hardware-encoding)

## December 3 System Information and Titan Ridge

The 14 System Information screenshots below were captured on the physical X299 before the same correction was installed as the native app. After booting XID 380024, the owner confirmed that native System Information and Apple-menu About This Mac both open. The new About This Mac screenshot was captured after that reboot. The owner concealed serial numbers, MAC addresses and machine or device UIDs before publication.

[![Native About This Mac on the physical X299 after the XID 380024 reboot](images/december-3-system-information/about-this-mac.png)](images/december-3-system-information/about-this-mac.png)

The PCI pane lists the Intel JHL7540 Titan Ridge Thunderbolt 3 controller with its driver installed. The Thunderbolt pane shows a connected LaCie Rugged through a TB2-to-TB3 adapter at 10 Gb/s, and Storage lists the mounted LaCie APFS volume. This establishes controller detection and a live connection. The owner subsequently confirmed that the LaCie works after cold boot, warm restart and hotplugging. Sustained transfer and repeated reconnect cycles remain unmeasured. The Camera pane establishes USB detection of the MX Brio, not successful video capture.

<details>
<summary>Open all 14 System Information previews</summary>

| Hardware overview | Radeon VII and display |
| --- | --- |
| <a href="images/december-3-system-information/hardware-overview.png"><img src="images/december-3-system-information/hardware-overview.png" alt="Hardware overview" width="420"></a> | <a href="images/december-3-system-information/graphics.png"><img src="images/december-3-system-information/graphics.png" alt="Radeon VII and LG UltraWide" width="420"></a> |

| Memory | PCI devices and Titan Ridge |
| --- | --- |
| <a href="images/december-3-system-information/memory.png"><img src="images/december-3-system-information/memory.png" alt="Memory slots" width="420"></a> | <a href="images/december-3-system-information/pci.png"><img src="images/december-3-system-information/pci.png" alt="PCI controllers including Intel JHL7540 Titan Ridge" width="420"></a> |

| Thunderbolt connection | Mounted volumes |
| --- | --- |
| <a href="images/december-3-system-information/thunderbolt.png"><img src="images/december-3-system-information/thunderbolt.png" alt="Connected LaCie Thunderbolt drive" width="420"></a> | <a href="images/december-3-system-information/storage.png"><img src="images/december-3-system-information/storage.png" alt="Mounted LaCie APFS volume" width="420"></a> |

| NVMe drives | SATA drives |
| --- | --- |
| <a href="images/december-3-system-information/nvme.png"><img src="images/december-3-system-information/nvme.png" alt="NVMe drives" width="420"></a> | <a href="images/december-3-system-information/sata.png"><img src="images/december-3-system-information/sata.png" alt="SATA drives" width="420"></a> |

| Ethernet | Wi-Fi |
| --- | --- |
| <a href="images/december-3-system-information/ethernet.png"><img src="images/december-3-system-information/ethernet.png" alt="Intel X550-AT2 Ethernet with IntelLucy" width="420"></a> | <a href="images/december-3-system-information/wifi.png"><img src="images/december-3-system-information/wifi.png" alt="Connected Wi-Fi interface" width="420"></a> |

| Bluetooth | Audio |
| --- | --- |
| <a href="images/december-3-system-information/bluetooth.png"><img src="images/december-3-system-information/bluetooth.png" alt="Bluetooth controller and devices" width="420"></a> | <a href="images/december-3-system-information/audio.png"><img src="images/december-3-system-information/audio.png" alt="Audio devices" width="420"></a> |

| MX Brio detection | Power settings |
| --- | --- |
| <a href="images/december-3-system-information/camera.png"><img src="images/december-3-system-information/camera.png" alt="MX Brio detected as a USB camera" width="420"></a> | <a href="images/december-3-system-information/power.png"><img src="images/december-3-system-information/power.png" alt="Power settings" width="420"></a> |

</details>

[Back to the December 3 Breaking News entry](../README.md#december-3-2026--breakthrough-system-information-and-titan-ridge-thunderbolt)

## December 3 application status

These two original, unmodified Apps-view captures were taken on the physical X299 running macOS 27.2.1 Golden Gate (`26B131`). Together they show the main app grid and the Other utilities section. The presence of an icon does not confirm that its app runs or that every feature works.

| Apps view | Other utilities |
| --- | --- |
| <a href="images/december-3-app-compatibility/golden-gate-apps-main.png"><img src="images/december-3-app-compatibility/golden-gate-apps-main.png" alt="Golden Gate Apps view showing the main application grid on the physical X299" width="420"></a> | <a href="images/december-3-app-compatibility/golden-gate-apps-utilities.png"><img src="images/december-3-app-compatibility/golden-gate-apps-utilities.png" alt="Golden Gate Apps view showing the Other utilities section on the physical X299" width="420"></a> |

[Application compatibility results](../docs/APP-COMPATIBILITY.md) · [Back to the December 3 Breaking News entry](../README.md#december-3-2026--application-status-on-the-physical-x299)

## About This Hack 5.5.5 hardware report

These ten original, unmodified captures show **About This Hack 5.5.5** on the physical X299 running macOS 27.2.1 Golden Gate (`26B131`). They cover Overview, Displays, Storage, Audio, Network, Bluetooth and the dedicated Thunderbolt pane with the connected LaCie drive. The Mac serial number and network MAC addresses are masked in the captures. [SHA-256 checksums](images/december-15-about-this-hack-5.5.5/SHA256SUMS).

<details open>
<summary>Open all ten hardware screenshots</summary>

| Overview: Radeon VII with Metal 3 | Displays: LG UltraWide via DisplayPort |
| --- | --- |
| [![About This Hack 5.5.5 Overview shows Golden Gate 27.2.1, Intel Core i9-7980XE and Radeon VII Metal 3](images/december-15-about-this-hack-5.5.5/overview.png)](images/december-15-about-this-hack-5.5.5/overview.png) | [![About This Hack 5.5.5 Displays shows the LG UltraWide at 3440 by 1440, 60 Hz, connected via DisplayPort](images/december-15-about-this-hack-5.5.5/displays.png)](images/december-15-about-this-hack-5.5.5/displays.png) |

| macOS system volume | Audio: Realtek ALC S1220A via SimpleHDA |
| --- | --- |
| [![About This Hack 5.5.5 Storage shows the macOS 1 TB volume](images/december-15-about-this-hack-5.5.5/system-disk.png)](images/december-15-about-this-hack-5.5.5/system-disk.png) | [![About This Hack 5.5.5 Audio shows SimpleHDA driving the Realtek ALC S1220A codec](images/december-15-about-this-hack-5.5.5/audio.png)](images/december-15-about-this-hack-5.5.5/audio.png) |

| Network: X550-AT2 Ethernet via IntelLucy | Network: BCM943602CDP Wi-Fi via SimpleBCM |
| --- | --- |
| [![About This Hack 5.5.5 Network shows IntelLucy on X550-AT2 Ethernet 1 at 10GBASE-T](images/december-15-about-this-hack-5.5.5/ethernet.png)](images/december-15-about-this-hack-5.5.5/ethernet.png) | [![About This Hack 5.5.5 Network shows the connected AirPort_BrcmNIC Wi-Fi interface en5](images/december-15-about-this-hack-5.5.5/wifi.png)](images/december-15-about-this-hack-5.5.5/wifi.png) |

| Bluetooth: BCM_20703A1 | Thunderbolt: GIGABYTE/Titan Ridge bus |
| --- | --- |
| [![About This Hack 5.5.5 Bluetooth shows the BCM_20703A1 controller on USB](images/december-15-about-this-hack-5.5.5/bluetooth.png)](images/december-15-about-this-hack-5.5.5/bluetooth.png) | [![About This Hack 5.5.5 dedicated Thunderbolt pane shows the GIGABYTE bus and connected Rugged THB USB-C](images/december-15-about-this-hack-5.5.5/thunderbolt-bus.png)](images/december-15-about-this-hack-5.5.5/thunderbolt-bus.png) |

| Thunderbolt: LaCie device at 10 Gb/s | Storage: mounted 4 TB LaCie APFS volume |
| --- | --- |
| [![About This Hack 5.5.5 Thunderbolt device card shows the LaCie Rugged THB USB-C on bus 0 port 2 at 10 Gb/s](images/december-15-about-this-hack-5.5.5/thunderbolt-device.png)](images/december-15-about-this-hack-5.5.5/thunderbolt-device.png) | [![About This Hack 5.5.5 Storage shows the mounted 4 TB LaCie APFS volume on the external Thunderbolt disk](images/december-15-about-this-hack-5.5.5/lacie-volume.png)](images/december-15-about-this-hack-5.5.5/lacie-volume.png) |

</details>

The Thunderbolt pane identifies the **LaCie Rugged THB USB-C** on the GIGABYTE/Titan Ridge bus at **10 Gb/s**; this is the negotiated link rate, not measured disk throughput. The current Storage capture shows its mounted **4 TB** APFS volume. An [earlier capture](images/december-13-about-this-hack-5.5.3/lacie-share-volume.png) also shows the **1 TB LaCie Share** APFS volume on the same 5 TB HDD.

[Back to the December 1 Breaking News entry](../README.md#december-1-2026--about-this-hack-adds-network-reporting-on-golden-gate)

## November 26 Radeon VII benchmarks and Final Cut Pro

The main benchmark results are from macOS 27.2.1 Golden Gate (`26B131`) on the physical X299, snapshot XID 219510 on the Samsung 970 PRO with RadeonBoost enabled. The Metal control and the earlier Geekbench captures are labelled below.

<details open>
<summary>Geekbench 7.1.0 results and Cinebench 2024.1 GPU render</summary>

| Geekbench 7.1.0 AVX2 CPU | Geekbench 7.1.0 AVX2 Metal |
| --- | --- |
| [![Geekbench CPU result of 1,419 single-core and 14,776 multi-core](images/november-26-hardware/geekbench-7-cpu-result.png)](images/november-26-hardware/geekbench-7-cpu-result.png) | [![Radeon VII Geekbench Metal result of 66,929 with Background Blur completed](images/november-26-hardware/geekbench-7-metal-result.png)](images/november-26-hardware/geekbench-7-metal-result.png) |

| Geekbench 7.1.0 AVX2 OpenCL | Cinebench 2024.1 Redshift GPU |
| --- | --- |
| [![Radeon VII Compute Engine Geekbench OpenCL result of 54,120](images/november-26-hardware/geekbench-7-opencl-result.png)](images/november-26-hardware/geekbench-7-opencl-result.png) | [![Cinebench 2024 GPU view showing a Radeon VII Metal render score of 4,658 and both CPU scores](images/november-26-hardware/cinebench-2024-gpu-result.png)](images/november-26-hardware/cinebench-2024-gpu-result.png) |

Cinebench 2024.1 completed the Redshift scene over Metal and reported a CPU MP Ratio of 21.48×. The app was launched from the Tahoe volume while Golden Gate was running.

[![Geekbench 7.1.0 Metal control result of 54,600 on XID 219510 before RadeonBoost was enabled](images/november-26-hardware/geekbench-7-metal-without-radeonboost.png)](images/november-26-hardware/geekbench-7-metal-without-radeonboost.png)

The control ran on XID 219510. Enabling RadeonBoost was the only EFI change for the subsequent result of 66,929.

</details>

<details>
<summary>Geekbench 7 device selection and earlier results</summary>

| Metal device selection | OpenCL device selection |
| --- | --- |
| [![Geekbench set to Metal on AMD Radeon VII](images/november-26-hardware/geekbench-7-metal-device.png)](images/november-26-hardware/geekbench-7-metal-device.png) | [![Geekbench set to OpenCL on AMD Radeon VII Compute Engine](images/november-26-hardware/geekbench-7-opencl-device.png)](images/november-26-hardware/geekbench-7-opencl-device.png) |

The device selections were captured before the XID 219510 benchmark runs.

| Earlier CPU result | Earlier OpenCL result |
| --- | --- |
| [![Earlier Geekbench CPU result of 1,423 single-core and 14,831 multi-core](images/november-26-hardware/geekbench-7-earlier-cpu.png)](images/november-26-hardware/geekbench-7-earlier-cpu.png) | [![Earlier Geekbench OpenCL result of 46,354 on the Radeon VII Compute Engine](images/november-26-hardware/geekbench-7-earlier-opencl.png)](images/november-26-hardware/geekbench-7-earlier-opencl.png) |

The earlier OpenCL capture is from a different system state. A RadeonBoost OpenCL A/B test on the same snapshot is pending.

</details>

<details>
<summary>Final Cut Pro 13.0 on XID 211445</summary>

The separate Dock launcher with local administrator authorisation opened Final Cut Pro 13.0 (460023). A clip was imported and played in the timeline, then exported as H.264 with AAC at 910 × 512 and 30 fps. The exported file lasted 170.7 seconds and decoded through all 5,121 video frames. The encoder path remains unverified. [Export verification record](../evidence/november-26-radeon-results.json)

[![Final Cut Pro editor showing the imported IMG_4405 clip in the timeline on Golden Gate 27.2.1 with Radeon VII](images/november-26-hardware/final-cut-editor-timeline.png)](images/november-26-hardware/final-cut-editor-timeline.png)

The editor shows the `IMG_4405 Hardwaretest` timeline paused at `00:00:43:08`. About This Hack identifies Golden Gate build `26B131` and the Radeon VII.

[![macOS error dialog for the regular Final Cut Pro launch](images/november-26-hardware/final-cut-direct-launch-error.png)](images/november-26-hardware/final-cut-direct-launch-error.png)

The screenshot records the regular launch error, which remains reproducible. The tested editor and export workflow used the separate Dock launcher.

</details>

## November 25 hardware follow-up

These four images are the original full-resolution captures.

These are physical X299 captures from Golden Gate 27.2.1 (`26B131`). The desktop image is from November 24. The audio and Wi-Fi captures are from November 25.

<details>
<summary>Restored app icons, SimpleHDA and Broadcom Wi-Fi</summary>

[![Distinct application icons in Finder and Dock after the X299 desktop fixes](images/breaking-news/finder-dock-restored.png)](images/breaking-news/finder-dock-restored.png)

At the time of this earlier capture, the app icons were visible in Finder and Dock after loading the Radeon VII RenderBox adapter and rebuilding the affected per-user caches; Calendar still displayed a static app icon. The later [December 6 Giant Breakthrough](#december-6-giant-breakthrough-widgets-and-dynamic-app-icons) restored the dynamic tile. [Desktop video](https://youtu.be/PfnWvd7GKYI)

[![Hackintool showing AppleHDA and the Realtek codec, with Digital Out in the Sound menu](images/breaking-news/simplehda-digital-out.png)](images/breaking-news/simplehda-digital-out.png)

The screenshot shows AppleHDA binding to the Realtek ALC S1220A and the **Digital Out** entry. The user later confirmed optical S/PDIF playback on the Edifier 361S after selecting that output.

[![Golden Gate build information and Wi-Fi settings showing a connected network](images/breaking-news/simplebcm-wifi-connected.png)](images/breaking-news/simplebcm-wifi-connected.png)

The Wi-Fi pane shows the network connected. The separate interface-bound HTTPS test verified traffic over Wi-Fi interface `en5` while Ethernet was also available.

[![iPhone 18 Pro Personal Hotspot selected in the Wi-Fi menu](images/breaking-news/iphone-personal-hotspot.png)](images/breaking-news/iphone-personal-hotspot.png)

The Wi-Fi menu shows the iPhone 18 Pro Personal Hotspot selected. The user confirmed the connection worked.

</details>

<details>
<summary>Physical X299 boot and Radeon VII</summary>

**Environment** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII and macOS Golden Gate 27.2.1 (`26B131`), booted from the dedicated 970 PRO.

[![About This Hack on physical X299, showing Golden Gate 27.2.1 and Radeon VII Metal 3](images/physical-x299/about-this-hack-metal-3.png)](images/physical-x299/about-this-hack-metal-3.png)

About This Hack (Glass) shows the physical desktop, the Golden Gate build and the Radeon VII with 16 GB and Metal 3. The app masks the serial in this capture. The independent Metal test compared 256 rendered RGBA pixels and 64 compute words. [Metal readback excerpt](../evidence/physical-x299-metal-readback.txt)

[![Hackintool lists PCI, Ethernet, Bluetooth and Radeon devices](images/physical-x299/hackintool-peripherals.png)](images/physical-x299/hackintool-peripherals.png)

Hackintool lists the X550 Ethernet ports, Bluetooth controller and Radeon VII graphics driver on the same physical build. This is device inventory. Ethernet activity was verified separately in the host test described in the [README](../README.md#physical-hardware-results).

[![Golden Gate display settings for the LG HDR 5K monitor](images/physical-x299/lg-hdr-display.png)](images/physical-x299/lg-hdr-display.png)

Golden Gate's Displays pane lists the connected LG HDR 5K monitor on the physical X299. The HDR toggle is shown enabled. HDR output quality and video decoder support were outside this display check.

</details>

## Intel build and installation in QEMU

<details>
<summary>Intel Recovery assembly, FileVault choice and post-restart desktop</summary>

[![Intel Tahoe Recovery terminal reporting assembly result zero](images/intel-recovery-shell-build/assembly-completed.png)](images/intel-recovery-shell-build/assembly-completed.png)

Intel Tahoe Recovery 26.7.3 (`25G342`), QEMU/HVF on the X299. The terminal reports `RESULT rc=0` after assembling the Golden Gate `26B131` image. Identifying volume fields are masked in the public copy. [Assembly log excerpt](../evidence/intel-assembly.txt)

| Milestone | Verified English evidence |
| --- | --- |
| Setup Assistant FileVault choice | The operator selected **Later** in the offline `26B131` guest. The [test record](../evidence/vm-filevault-status.json) records that setup completed with an opt-out. The [post-restart terminal excerpt](../evidence/vm-filevault-terminal-excerpt.txt) reports `FileVault is Off.` and `FileVault: No` for both APFS roles. |
| Post-restart desktop | The restarted `26B131` guest reached Finder using QEMU/HVF Standard VGA. The [serial trace excerpt](../evidence/vm-restart-finder.txt) records Finder in the GUI session. The guest terminal confirmed FileVault remained off. |

</details>

<details>
<summary>Additional physical hardware checks</summary>

**Environment** Physical X299, Golden Gate 27.2.1 (`26B131`) on the 970 PRO.

[![Bluetooth settings shows both Magic Keyboard and Magic Mouse connected](images/physical-x299/bluetooth-connected.png)](images/physical-x299/bluetooth-connected.png)

Bluetooth settings reports both peripherals connected. This public crop omits the computer name and the nearby-device list.

[![Golden Gate About pane in System Settings](images/physical-x299/system-settings-about.png)](images/physical-x299/system-settings-about.png)

The **About** pane within System Settings shows the Golden Gate version, Radeon VII and LG display. At the time of this older capture, the separate Apple-menu **About This Mac** command failed; it now opens after the December 3 fix.

[![Hackintool System view reports decoder failure](images/physical-x299/hackintool-video-decoder.png)](images/physical-x299/hackintool-video-decoder.png)

Hackintool shows `Decoder Failed`. This check concerns hardware video decoding. The separate Radeon VII render and compute readback passed.

</details>
