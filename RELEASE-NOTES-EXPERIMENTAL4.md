[![Golden Gate 27.2.1 on the physical X299 with Radeon VII, populated widgets and the dynamic Calendar Dock date](https://raw.githubusercontent.com/kgp-macPro/HAO-X299/main/screenshots/images/december-6-widgets-calendar/desktop-widgets-calendar-dock.png)](https://youtu.be/HFIE5bFnNLw)

*Our physical ASUS WS X299 Sage/10G, Core i9-7980XE and Radeon VII. Click the
desktop image for the [18:39 boot-to-desktop demonstration](https://youtu.be/HFIE5bFnNLw).*

**This experimental.4 pre-release publishes the credential-free EFI candidate, its verification receipt and the current X299 documentation. The full System/Data assembly recipe is still in progress; the exact combined EFI archive has not had a physical boot regression.**

Already on experimental.3 and want to keep your files? Read the [upgrade and data-preservation guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/UPGRADING-EXPERIMENTAL-3-TO-4.md) before changing any disk or EFI. There is no supported in-place merge yet.

experimental.3 established the physical Intel X299 boot and Radeon VII Metal,
OpenCL and Redshift baseline. experimental.4 brings together the much broader
desktop progress made since then. On our physical macOS 27.2.1 Golden Gate
(`26B131`) system, all widgets available in the picker and all dynamic app
icons now work. Calendar shows the current date in the Dock; Clock shows its
live hands. The owner reports day-to-day use of the installed standard and
third-party apps, with Games/`gamed` still limited. The current graphics
imperfections are mainly flicker in Spotlight and AppleMonitorCenter and a
brief background change in some menu bar popovers. These are results for this
Radeon VII configuration, not a general compatibility claim.

## December 7 shader stability update

**For this X299/Radeon VII build, we recommend leaving out Liberator Beta 8's
separate RenderBox `default.metallib` shader patch for now.** It did not
eliminate Spotlight or AppleMonitorCenter flicker. With that shader installed,
the owner experienced **system-wide lag**, including Internet use, System
Settings and other UI, and reported an overnight WindowServer crash. We then
booted System snapshot XID `507545`, restoring only the original shader
library and its signatures while keeping the Maps-specific RenderBox helper.
The postboot check verified all 1,939 registered System files and fallback
XID `493596`; the owner reports that the system immediately became responsive
and stable again. This controlled comparison strongly implicates the separate
shader variant on our Radeon VII configuration. Longer observation is underway,
and the exact cause of the WindowServer crash has not been independently
established.

The widget and dynamic-icon breakthrough was already present on XID `465063`
without this shader patch. The published experimental.4 EFI archive does not
contain the Apple-derived shader library or install this System change.

## The experimental.3 baseline we carried forward

The [experimental.3 release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.3)
already documented the HAO-based Golden Gate assembly and physical 970 PRO
boot; Radeon VII accelerated Metal render/compute, OpenGL and OpenCL; the
MPSGraph heap and OpenCL compiler corrections; Geekbench 7 Metal/OpenCL and
Cinebench Redshift runs; the optional RadeonBoost comparison; usable Finder,
Dock and icons; IntelLucy Ethernet, native Bluetooth keyboard/mouse and a
physical sleep/wake test; and a Final Cut timeline and H.264/AAC export
through the earlier dedicated launcher. Those benchmark and export results
were measured on earlier snapshots, not freshly on XID `507545`.

SimpleHDA optical S/PDIF on the Realtek ALC S1220A and SimpleBCM WPA3
Wi-Fi/iPhone hotspot were **also physically tested by experimental.3**. Its
public archive was a source kit with a sanitised EFI template, not a complete
kext-filled EFI: SimpleHDA was enabled in the template; SimpleBCM was
disabled and required the matched local build. The combined .4 EFI candidate
enables the correct local SimpleHDA and SimpleBCM components alongside the
additional kexts below, but that combined candidate still needs its own
physical boot qualification.

## What changed since experimental.3

- **Widgets and dynamic icons:** Our guarded Radeon VII RenderBox adapter now
  reaches the Dock, `chronod`, widget extensions, `loginwindow` and other
  RenderBox users.
  The global process activation, informed by comparison with nullmoth's
  Liberator, produced the widget breakthrough. Restoring Calendar's earlier
  per-user `dock-extra=true` setting exposed its live date tile. The separate
  Liberator Beta 8 shader variant was tested later and preserved these
  results, but did **not** solve Spotlight or AppleMonitorCenter flicker. The
  stability update above explains why we now advise omitting that separate
  shader variant on this Radeon VII build.
- **Maps compatibility:** The current global adapter skips the Maps executable
  while remaining active for the other processes. On System snapshot XID
  `493596`, the postboot check verified all 1,939 registered System files;
  the owner confirmed searches, map movement and repeated launches with
  widgets still working. A previous 3D Maps view was also documented; the
  later 3D interaction that froze input is not represented as a passed
  regression.
- **Native system UI:** About This Mac and System Information now open after
  app-signature and HAO Intel/ARM binding corrections. Control Center works
  with the matching HAO runtime and 1,895 interface/thunk files. Wi-Fi and
  Bluetooth status symbols are visible in the menu bar. System Information
  reports the Titan Ridge controller and connected LaCie Thunderbolt drive.
- **Weather and Freeform:** A Radeon VII ASTC texture correction restored
  forecasts and the interactive precipitation map. A guarded HAO Swift-value
  correction stopped Freeform's board crash.
- **Direct app launch:** Removing the single problematic
  `amfi_force_policy=8` argument from the test EFI let the original WhatsApp,
  Final Cut Pro and GarageBand apps start directly. The separate
  `amfi_get_out_of_my_way=1` argument remains. WhatsApp chats and GarageBand
  use were checked; Final Cut timeline and H.264 export were verified earlier
  on another snapshot.
- **Hardware monitoring:** VirtualSMC's `SMCProcessor` and `SMCSuperIO` add
  CPU temperature and system-fan readings. SMCRadeonSensors-RadeonVII adds
  Radeon VII load, clocks, temperature and power. Together they make
  AppleMonitorCenter useful for CPU, GPU, RAM, network, SSD and fan telemetry.
- **Screen Mirroring:** FeatureUnlock-Tahoe 1.4.0 with the opt-in
  `-cdfxscreen` switch produced visible X299 ↔ MacBook Pro M1 mirroring in
  separate physical tests. This is not a Sidecar claim.
- **Hardware video encoding:** We recovered the missing Radeon VII VA module
  from our own pinned Tahoe donor cache. VideoToolbox hardware-encoded one
  actual H.264 and one HEVC frame, and VideoProc now reports both codecs
  available. The Apple-derived binary is private and is not distributed.
- **Other additions:** About This Hack 5.3.0 reports the Radeon VII, display,
  disks, SimpleHDA audio, IntelLucy Ethernet, SimpleBCM Wi-Fi and native
  Bluetooth. A per-user Brave startup guard and a build-limited TCP PRR panic
  mitigation were added. The PRR change is not a proven Games fix.

## Exactly what works on our physical X299

- **Desktop and graphics:** boot and login, Finder, Dock, the full available
  widget gallery and desktop widgets, dynamic Calendar and Clock icons,
  Control Center, visible Wi-Fi/Bluetooth menu bar items, Radeon VII Metal,
  OpenCL and OpenGL, and substantially improved Liquid Glass. Residual
  flicker is described below.
- **Networking and peripherals:** IntelLucy X550 Ethernet, SimpleBCM Wi-Fi
  including WPA3 and iPhone hotspot, native Bluetooth keyboard/mouse,
  SimpleHDA optical audio, Titan Ridge Thunderbolt with a connected LaCie
  drive, and the previously checked sleep/wake path.
- **Apps and workflows:** native About This Mac and System Information;
  Weather forecasts and interactive precipitation map; Freeform boards; Maps
  search, movement and repeated launches; WhatsApp chats; GarageBand use;
  Final Cut timeline/export on an earlier snapshot; Screen Mirroring in both
  directions in separate FeatureUnlock tests; and H.264/HEVC one-frame
  hardware encoding through the locally installed VA module.
- **Monitoring:** AppleMonitorCenter shows CPU, Radeon VII, memory, network,
  SSD and fan data, including Radeon VII power and clocks.

The December 6 inventory found **91 visible app entries**: 22 main apps,
47 Apple apps, 18 Apple utilities and four user web apps. The owner reports
that the installed standard and third-party apps used on this machine run,
with Games/`gamed` still limited. This describes app operation, **not a
feature-by-feature certification of every entry**. The exact installed
entries are:

**Main Applications (22):** About This Hack-glass; About This Hack;
AppleMonitorCenter; Brave Browser; ChatGPT; Cinebench; ESP Mounter; Final Cut
Pro Creator Studio; GT Uptime; GarageBand; Geekbench 6; Geekbench 7;
Geekbench AI; Hackintool; Keynote Creator Studio; Logi Tune; Numbers Creator
Studio; Pages Creator Studio; Safari; VideoProc Converter AI; WhatsApp; iMovie.

**Apple Applications (47):** App Store; Apps; Automator; Books; Calculator;
Calendar; Chess; Clock; Contacts; Dictionary; FaceTime; FindMy; Font Book;
Freeform; Games; Home; Image Capture; Image Playground; Journal; Mail; Maps;
Messages; Mission Control; Music; News; Notes; Passwords; Phone; Photo Booth;
Photos; Podcasts; Preview; QuickTime Player; Reminders; Shortcuts; Siri AI;
Siri; Stickies; Stocks; System Settings; TV; TextEdit; Time Machine; Tips;
VoiceMemos; Weather; iPhone Mirroring. **Games is installed but limited.**

**Apple Utilities (18):** Activity Monitor; AirPort Utility; Audio MIDI
Setup; Bluetooth File Exchange; ColorSync Utility; Console; Digital Color
Meter; Disk Utility; Grapher; Magnifier; Migration Assistant; Print Center;
Screen Sharing; Screenshot; Script Editor; System Information; Terminal;
VoiceOver Utility.

**User Applications (4):** Brave Golden Gate; InsanelyMac; tonymacx86.com;
YouTube.

See the [application status page](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/APP-COMPATIBILITY.md)
and [complete physical progress record](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/EXPERIMENTAL-4-PROGRESS.md)
for per-feature evidence and historical tests.

## Boundaries

Games/`gamed` remains limited. Spotlight and the AppleMonitorCenter menu
window can still flicker, and some menu bar popovers briefly change
background. AirDrop transfers, Continuity Camera and MX Brio capture have
not passed the earlier physical tests. A long hardware video export, direct
hardware decoding and VA persistence after reboot remain to be checked.
VideoProc's reported decoder availability is not a direct decode test;
launching TV does not establish successful movie playback.
The combined EFI and the packaged Radeon sensor need their final physical
regression boot before being presented as tested together.

## Package and installation

The [credential-free EFI candidate](https://github.com/kgp-macPro/HAO-X299/tree/v0.1.0-experimental.4/efi/experimental4) is part of this pre-release. Its archive, `HAO-X299-0.1.0-experimental.4-EFI-candidate.tar.gz`, contains 701 EFI files plus a README. SHA-256: `ea46b75f67eb90cac1650d4e38842d3fa913692cbe7c234014e8731a9cb6b573`. The archive was extracted and audited again; OpenCore 1.0.5 `ocvalidate` passed. The exact combined EFI has not been physically booted.

The published `config.plist` uses placeholders for `SystemSerialNumber`, `MLB`, `SystemUUID` and `ROM`. Set your own identity before use. FeatureUnlock-Tahoe 1.4.0 and SMCRadeonSensors-RadeonVII 2.5.2 are present with matching bundle versions, comments and binary hashes. The only AMFI boot argument is `amfi_get_out_of_my_way=1`; `amfi_force_policy=8` is absent. The physical build also depends on the matching System snapshot and separate Data/per-user components. This pre-release is not a turnkey Golden Gate installer or an Apple System image; the full assembly receipt remains to be completed. The private Radeon VII VA module is not distributed.

## Credits

This work builds on [HAO Patcher by lythka and contributors](https://github.com/lythka/hao-patcher),
[StefanAlMare's Golden Gate Intel work](https://github.com/StefanAlMare/GoldenGate-HAO),
and comparison with [nullmoth's Liberator](https://github.com/nullmoth/liberator).
[SimpleHDA and SimpleBCM by laobamac](https://github.com/laobamac),
[IntelLucy by Mieze](https://github.com/Mieze) and
[AppleMonitorCenter by LorysMay](https://github.com/LorysMay/AppleMonitorCenter)
are also credited. The [project provenance](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/PROVENANCE.md)
credits the other component authors. KGP provided the X299 hardware, physical
testing and footage; the X299 adaptation and verification were carried out
with Codex.

[Project and Intel build guide](https://github.com/kgp-macPro/HAO-X299) ·
[Physical demo video](https://youtu.be/HFIE5bFnNLw) ·
[InsanelyMac discussion](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/) ·
[tonymacx86 discussion](https://www.tonymacx86.com/threads/the-final-cut-x299-support-for-all-macos-versions-including-tahoe-last-macos-release-for-intel.332738/)
