# Application compatibility on the physical X299

**Last updated:** December 3, 2026. **System:** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII, macOS 27.2.1 Golden Gate (`26B131`). The owner's current working reference is APFS snapshot XID 344135. This is a report from one physical system, not a general compatibility guarantee. “Works” means that the owner used the app successfully; it does not mean every feature was exercised. Earlier targeted results are identified separately below.

[Project overview](../README.md) · [Hardware results](../README.md#physical-hardware-results)

| Apps view | Other utilities |
| --- | --- |
| <a href="../screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png"><img src="../screenshots/images/december-3-app-compatibility/golden-gate-apps-main.png" alt="Golden Gate Apps view showing the main application grid on the physical X299" width="380"></a> | <a href="../screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png"><img src="../screenshots/images/december-3-app-compatibility/golden-gate-apps-utilities.png" alt="Golden Gate Apps view showing the Other utilities section on the physical X299" width="380"></a> |

*The original Apps-view captures show installed icons, including apps with known failures. The tables below describe what has actually been tested. [Screenshot gallery](../screenshots/README.md#december-3-application-status).*

## Used successfully

| Area | Applications and observations |
| --- | --- |
| Desktop and system tools | Activity Monitor, AirPort Utility, App Store, Audio MIDI Setup, Automator, Calculator, Clock, Console, Dictionary, Digital Color Meter, Disk Utility, Finder, Font Book, Grapher, Hackintool, Image Capture, Mission Control, Preview, Print Center, Screenshot, Script Editor, Shortcuts, Stickies, System Settings, Terminal, TextEdit, Tips and VoiceOver Utility. The owner describes System Settings as fully functional. |
| Personal and productivity | Calendar, Contacts, Find My, Home, Journal, Keynote, Mail with Microsoft, Google and iCloud accounts, Maps, Notes, Numbers, Pages, Passwords, Photos, Podcasts, Reminders, Stocks and Voice Memos. |
| Media, web and games | Music, Chess, Games, Photo Booth, QuickTime Player, Safari and Cinebench. |
| Communication and hardware reporting | Phone, Messages/iMessage and FaceTime run; the MX Brio camera is not working in FaceTime. The Intel ChatGPT app with Codex runs. About This Hack 5.3.0 reports the X299 hardware, including Network and native Bluetooth. |

## Works with a local fix or dedicated launcher

| Application | Observed result and limit |
| --- | --- |
| Brave | Opens and loads pages through the dedicated Dock launcher. |
| YouTube Dock app | Opens and loads YouTube through its corrected launch path. |
| WhatsApp | The original app now opens directly after removal of EFI boot argument `amfi_force_policy=8`; the owner confirmed that chats loaded. The earlier launcher remains a fallback. An app update has not been checked. |
| Final Cut Pro | The original app now opens directly under the same EFI test configuration. A prior targeted run opened the timeline, played a clip and exported H.264 with AAC; all 5,121 exported frames decoded on XID 211445. Hardware encoding was not verified. |
| GarageBand | The original app now opens directly under the same EFI test configuration. The owner downloaded its additional content and reports complete use. |
| System Information, isolated test copy | A corrected, rebound copy opens and displays hardware information, including a connected Thunderbolt device. The native system app has not yet been retested after booting the prepared snapshot. |
| Geekbench 7 | Prior targeted CPU, Metal and OpenCL runs completed with local graphics fixes. The published benchmark results were measured on XID 219510; they have not been repeated on XID 344135. |

An earlier Geekbench AI 1.8.0 **Core ML CPU** run completed on XID 219510. A GPU run did not return a result during the observation period. This is not a new qualification on XID 344135.

Removing `amfi_force_policy=8` also relaxes a dyld environment rule in an isolated non-hardened test process. A narrower replacement is being prepared; the current EFI remains an experimental compatibility configuration.

## Starts, but further use is unverified

| Application | Test limit |
| --- | --- |
| iMovie | Started; editing and export were not tested. |
| Bluetooth File Exchange | Started; file transfer was not tested. |
| Migration Assistant | Started; migration was not run. |
| Screen Sharing | Started without a visible error; no remote connection was tested. |
| Siri | The owner reported it as available, but has not activated or tested voice functions. |

## Limited or affected by artifacts

| Application or feature | Current observation |
| --- | --- |
| Apple TV | Video previews appear, but movie playback does not work. |
| Spotlight | Search works, but the small search field can flicker after repeated openings. |
| AppleMonitorCenter | Its menu bar panel is usable, but can flicker persistently. Other menu bar panels can flicker briefly when opened. |
| FaceTime and Logi Tune with MX Brio | FaceTime runs, and Logi Tune detects the camera, but its preview remains black and the camera LED stays off. |
| Magnifier | Does not find a camera. |

## Currently failing

| Application or feature | Observation |
| --- | --- |
| Freeform | Crashes. |
| Weather | Crashes. No confirmed local fix has been found yet. |
| Native System Information | The isolated copy above works; the system app still awaits a reboot test. |
| Native About This Mac | Has not opened so far; it will be retested after the prepared snapshot boots. About This Hack is a separate working app. |

We will update this page as a fix or a repeatable test changes a result. The remaining Liquid Glass behavior is being investigated; this application list alone does not establish its cause.
