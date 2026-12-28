# Application compatibility on the physical X299

**Last updated:** December 28, 2026. Earlier dated inventory and tests retain their original scope. **System:** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII, macOS 27.2.1 Golden Gate (`26B131`). At the original December 6 checkpoint, the working snapshot was XID 493596; XID 490063 was its direct fallback, while XID 465063 was the verified widget baseline. A later XID 553329 snapshot is documented in the [December 9 filesystem report](DECEMBER-9-FILESYSTEMS.md). This is a report from one physical system, not a general compatibility guarantee. “Works” means that the owner used the app successfully; it does not mean every feature was exercised. Earlier targeted results are identified separately below. [Complete progress toward experimental.4](EXPERIMENTAL-4-PROGRESS.md).

Separate contributor results are explicitly labeled below and do not extend the X299 owner's physical test claims.

[Project overview](../README.md) · [Hardware results](../README.md#physical-hardware-results)

| Apps view | Other utilities |
| --- | --- |
| <a href="../screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png"><img src="../screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png" alt="Golden Gate Apps view showing the main application grid on the physical X299" width="380"></a> | <a href="../screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png"><img src="../screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png" alt="Golden Gate Apps view showing the Other utilities section on the physical X299" width="380"></a> |

*The original Apps-view captures show installed icons, including apps with known failures. The tables below describe what has actually been tested. [Screenshot gallery](../screenshots/README.md#december-3-application-status).*

## December 28 community report: LuLu 4.6.0 after Tahoe migration

| Application | Contributor result and evidence boundary |
| --- | --- |
| [LuLu 4.6.0](https://github.com/objective-see/LuLu) | **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/) reports success on Golden Gate 27.2.1 / 26B131 after migrating a Tahoe-approved installation.** His screenshot shows the LuLu extension `[activated enabled]` and the app enabled. Activation is documented; a controlled allow/block test, repeated reboot persistence and maintainer/X299 reproduction remain unqualified. [Full report and screenshot](DECEMBER-28-LULU-USER-REPORT.md). |

This is a **user-reported migration result**, not a universal System Extension
approval fix. The supplied broad SystemExtensions/NetworkExtension copy commands
are not adopted as a general installation recipe. Thank you, bliss95, and
credit to Objective-See for LuLu.

## December 26 camera and audio workflows

**Logi Tune 3.16.46, OBS 33.0.3 and Loopback 2.5.1 / ARK 13.5.6 now work**
on the physical X299 after the [six app-specific TCC grants](DECEMBER-26-DEVICE-PERMISSIONS.md).
TCC had refused the Tune/OBS permission prompts; the MX Brio already worked
in QuickTime. The repair retained AMFI, EFI, scoped RenderBox and full-sync.
Camera/microphone/system-audio switches and stored grant rows were checked;
the owner confirmed all three applications working. [Exact source and tests](../tools/tcc/README.md)
· [Six original screenshots](../screenshots/README.md#december-26-camera-and-audio-permissions).

**December 27 live-call follow-up:** the owner completed a telephone call and
a FaceTime video call with clear video and audio through Loopback, reporting
**no audible audio distortion**. These are successful real calls in addition
to the earlier preview/routing checks. [Call result and scope](DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback).

## December 10 office workflows

After a restart following their initial installation, the owner reports that Microsoft Word, Excel and PowerPoint and Adobe Acrobat are working well. Word and Excel displayed built-in templates, PowerPoint displayed a nonblank presentation template, and Acrobat opened a PDF. PowerPoint had previously crashed on built-in templates; the later post-restart result is the current observation, without an isolated software-fix attribution. Pages, Numbers and Keynote had already been installed for some time; the owner retested editing in all three on December 10 and found no problems. [Original office screenshots](../screenshots/README.md#december-10-a-day-at-the-office).

The owner also confirmed network printing from an iPhone running iOS 27 to a Samsung ProXpress C2680FX shared by macOS, with [sapireli's AirPrint Bridge](https://github.com/sapireli/AirPrint_Bridge), and a two-page network scan using VueScan 9.8.60.06 and the duplex document feeder. The printer uses IPP and macOS's Generic PostScript driver. [Setup guide](https://www.insanelymac.com/forum/topic/361618-samsung-proxpress-c2680fx-fully-functional-on-macos-26-tahoe-airprint-on-iphoneipad-ios-1826/).

## December 10 QuadCast 2 microphone and MX Brio webcam

Before the build-specific [IOUSBHostFamily compatibility patch](DECEMBER-10-USB-HOST-BUFFER.md), the HyperX QuadCast 2 was unavailable as a microphone input, and the MX Brio provided neither microphone capture nor camera video despite appearing in macOS device lists. The Behringer USB Audio CODEC already worked. After installing the patch on the 970 PRO EFI, the QuadCast 2 and Brio microphones worked, FaceTime showed live MX Brio video, and QuickTime recorded a short video. [Image gallery](../screenshots/README.md#december-10-microphone-and-camera-on-physical-golden-gate-x299).

**Current owner report, December 6:** the installed standard and third-party
apps used on this X299 are running, while Games/`gamed` remains limited. A
read-only inventory of the current Golden Gate application directories found
**91 visible app entries**: 22 in `/Applications` (including Safari's Cryptex
symlink), 47 Apple apps, 18 Apple utilities and four user apps. This owner
report is broader than the individually documented tests below. It does not
establish that every feature of every installed app passed; prior camera,
video-playback limitations remain listed until specifically retested. On XID
465063, the owner confirmed that all widgets available under “Widgets” and all
dynamic app icons work; XID 493596 retained that result at the December 6 checkpoint.
[Physical evidence](DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md).

### Exact installed app names in the December 6 owner report

The owner reports these installed apps run on the current system, with
**Games/`gamed` still limited**. The inventory establishes their presence;
the owner report establishes day-to-day operation. The detailed tables below
preserve the narrower individually tested workflows and feature limits.

- **`/Applications` (22):** About This Hack-glass, About This Hack,
  AppleMonitorCenter, Brave Browser, ChatGPT, Cinebench, ESP Mounter, Final
  Cut Pro Creator Studio, GT Uptime, GarageBand, Geekbench 6, Geekbench 7,
  Geekbench AI, Hackintool, Keynote Creator Studio, Logi Tune, Numbers Creator
  Studio, Pages Creator Studio, Safari, VideoProc Converter AI, WhatsApp and
  iMovie. Safari is a symlink to Apple's App Cryptex app and is counted once.
- **`/System/Applications` (47):** App Store, Apps, Automator, Books,
  Calculator, Calendar, Chess, Clock, Contacts, Dictionary, FaceTime, FindMy,
  Font Book, Freeform, **Games (limited)**, Home, Image Capture, Image
  Playground, Journal, Mail, Maps, Messages, Mission Control, Music, News,
  Notes, Passwords, Phone, Photo Booth, Photos, Podcasts, Preview, QuickTime
  Player, Reminders, Shortcuts, Siri AI, Siri, Stickies, Stocks, System
  Settings, TV, TextEdit, Time Machine, Tips, VoiceMemos, Weather and iPhone
  Mirroring.
- **`/System/Applications/Utilities` (18):** Activity Monitor, AirPort
  Utility, Audio MIDI Setup, Bluetooth File Exchange, ColorSync Utility,
  Console, Digital Color Meter, Disk Utility, Grapher, Magnifier, Migration
  Assistant, Print Center, Screen Sharing, Screenshot, Script Editor, System
  Information, Terminal and VoiceOver Utility.
- **`~/Applications` (4):** Brave Golden Gate, InsanelyMac, tonymacx86.com
  and YouTube (inside `Brave Browser Apps.localized`).

## Used successfully

| Area | Applications and observations |
| --- | --- |
| Desktop and system tools | Activity Monitor, AirPort Utility, App Store, Audio MIDI Setup, Automator, Calculator, Clock, Console, Dictionary, Digital Color Meter, Disk Utility, Finder, Font Book, Grapher, Hackintool, Image Capture, Mission Control, Preview, Print Center, Screenshot, Script Editor, Shortcuts, Stickies, System Settings, Terminal, TextEdit, Tips and VoiceOver Utility. The owner describes System Settings as fully functional. |
| Personal and productivity | Calendar, Contacts, Find My, Home, Journal, Keynote, Mail with Microsoft, Google and iCloud accounts, Maps, Notes, Numbers, Pages, Passwords, Photos, Podcasts, Reminders, Stocks and Voice Memos. |
| Media and web | Music, Chess, Photo Booth, QuickTime Player, Safari and Cinebench. |
| Camera and audio applications | Logi Tune, OBS and Loopback/ARK work in the [December 26 scoped permission test](DECEMBER-26-DEVICE-PERMISSIONS.md); this is app/device access qualification, not a test of every feature. |
| Communication and hardware reporting | Phone, Messages/iMessage and FaceTime run. On December 27, the owner completed a telephone call and a FaceTime video call with clear video and Loopback audio, with no audible distortion. [Live-call result](DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback). The Intel ChatGPT app with Codex runs. [About This Hack 5.5.5](../screenshots/README.md#about-this-hack-555-hardware-report) reports the X299 hardware, including Network, Bluetooth and the connected LaCie Thunderbolt drive in its own Thunderbolt pane. |

## Works with a local fix or dedicated launcher

| Application | Observed result and limit |
| --- | --- |
| Logi Tune 3.16.46 | Moving MX Brio preview restored after the scoped Camera/Microphone grants; owner-confirmed use and supplied preview screenshot. The earlier GPU-disabled launch did not fix the picture. [Source and test scope](DECEMBER-26-DEVICE-PERMISSIONS.md). |
| OBS 33.0.3 | Camera/microphone use works after the scoped grants; screenshot shows MX Brio video and active Mic/Aux meter. Streaming, long sessions and every OBS feature were not separately qualified. [Source and evidence](DECEMBER-26-DEVICE-PERMISSIONS.md). |
| Loopback 2.5.1 / ARK 13.5.6 | Owner-confirmed audio routing after ARK Microphone/System Audio grants, followed on December 27 by successful telephone and FaceTime video calls with no audible audio distortion. The older screenshot shows Pass-Thru/output meters with its hardware microphone sources off; the call result is a separate live-use report. [Source and evidence](DECEMBER-26-DEVICE-PERMISSIONS.md). |
| Brave | Opens and loads pages through the dedicated Dock launcher. |
| YouTube Dock app | Opens and loads YouTube through its corrected launch path. |
| WhatsApp | The original app now opens directly after removal of EFI boot argument `amfi_force_policy=8`; the owner confirmed that chats loaded. The earlier launcher remains a fallback. An app update has not been checked. |
| Final Cut Pro | The original app now opens directly under the same EFI test configuration. A prior targeted run opened the timeline, played a clip and exported H.264 with AAC; all 5,121 exported frames decoded on XID 211445. Hardware encoding was not verified. |
| GarageBand | The original app now opens directly under the same EFI test configuration. The owner downloaded its additional content and reports complete use. |
| Native System Information | The corrected system app opens after booting XID 380024 and displays hardware information, including the connected Titan Ridge Thunderbolt device. |
| Native About This Mac | The Apple-menu window opens after the same fix and displays Mac Pro (2019), 128 GB RAM and macOS Golden Gate 27.2.1. |
| Geekbench 7 | Prior targeted CPU, Metal and OpenCL runs completed with local graphics fixes. The published benchmark results were measured on XID 219510; they have not been repeated on the current XID 421804. |
| Weather | A Radeon VII ASTC texture adapter restored the native app. Forecasts, alerts, air quality and the interactive precipitation map were seen; the owner now reports full use. The later global RenderBox correction restored the Weather widget along with the other widgets. |
| Freeform | A narrow HAO Swift-value correction stopped the crash shortly after opening a board. It passed a one-minute physical regression check on XID 421804, and the owner now reports full use. |
| Screen Mirroring from X299 to MacBook Pro M1 | After the earlier black receiver test, [FeatureUnlock-Tahoe 1.4.0 Screen-only](https://github.com/kgp-macPro/FeatureUnlock-Tahoe/releases/tag/screen-t2-tahoe-golden-gate-1.4.0) physically loaded with `-cdfxscreen` applied and post-write verified. New photographs show visible images in both directions. The combined experimental.4 EFI still requires a separate regression boot. |

An earlier Geekbench AI 1.8.0 **Core ML CPU** run completed on XID 219510. A GPU run did not return a result during the observation period. This is not a new qualification on XID 380024.

Removing `amfi_force_policy=8` also relaxes a dyld environment rule in an isolated non-hardened test process. A narrower replacement is being prepared; the current EFI remains an experimental compatibility configuration.

## Starts, but further use is unverified

| Application | Test limit |
| --- | --- |
| iMovie | Started; editing and export were not tested. |
| Bluetooth File Exchange | Started; file transfer was not tested. |
| Migration Assistant | Started; migration was not run. |
| Screen Sharing | Started without a visible error; no remote connection was tested. |
| Siri | The owner reported it as available, but has not activated or tested voice functions. |

## December 24: previously flickering interfaces

| Application or feature | Current observation |
| --- | --- |
| Spotlight and Apps | The owner reports flicker-free transparent backgrounds on full-sync XID 972053, including repeated Spotlight checks. Reduce Transparency and Increase Contrast are off. [Result, source and video](DECEMBER-24-FLICKER-FREE-METAL.md). |
| AppleMonitorCenter and Magic EFI Plus | Both panels are reported flicker-free on the same snapshot; inspected recording samples retain transparent backgrounds. AMC telemetry retains its previously documented sensor/EFI scope. This is an initial visual result, with longer uptime and repeated boot still open. [Full-sync record](DECEMBER-24-FLICKER-FREE-METAL.md) · [sensor results](../README.md#december-5-2026--breakthrough-applemonitorcenter-and-radeon-vii-power-telemetry). |

## Limited or affected by artifacts

| Application or feature | Current observation |
| --- | --- |
| Apple TV | An earlier test showed video previews but no movie playback. The December 6 owner report confirms broad app operation, but a specific new movie-playback result has not yet been recorded. |
| Games | The owner still reports limited Games/`gamed` operation. Earlier tests showed intermittent loading, connection failures and slow content; a reliable fix is not yet confirmed. |
| Magnifier | Does not find a camera. |

## Desktop controls and Maps

The December 5 test made the separate Wi-Fi and Bluetooth **menu bar symbols** visible for the first time on this installation. Their menus already worked through clickable blank positions. Control Center now opens and remains usable with connected Wi-Fi and Bluetooth shown. The owner also retested Maps extensively, including a 3D view of Berlin's Fernsehturm. [Breakthrough report and screenshots](DECEMBER-5-BREAKTHROUGH.md)

A later December 6 Maps launch failure reproduced both with and without the
Liberator shader variant. On the active XID `493596`, the guarded global
RenderBox adapter skips Maps. The runtime log confirmed the exception, and
the owner reports working searches, map movement and repeated openings with
widgets still functional. [Maps A/B and exact scope](DECEMBER-6-MAPS-RENDERBOX.md).

We will update this page as a fix or a repeatable test changes a result. The remaining Liquid Glass behavior is being investigated; this application list alone does not establish its cause.
