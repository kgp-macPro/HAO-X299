# December 5, 2026: Control Center, menu bar status symbols, Weather and Freeform

This report covers one physical ASUS WS X299 Sage/10G with a Core i9-7980XE,
Radeon VII and macOS 27.2.1 Golden Gate (`26B131`, Darwin 27.2.0) on a dedicated
970 PRO. It records the tested sequence after the earlier System Information
breakthrough. It is not a general HAO compatibility claim or an experimental.4
release announcement.

**Later result:** the [December 6 global RenderBox breakthrough](DECEMBER-6-WIDGET-CALENDAR-BREAKTHROUGH.md)
restored all widgets available under “Widgets” and the dynamic app icons.
The December 5 open items below remain the historical status of that test day.

## What changed and what was observed

| APFS snapshot | Isolated change | Physical result |
| --- | --- | --- |
| 380024 | Corrected native System Information signing and HAO Intel/ARM binding | System Information and Apple-menu About This Mac open. This was reported on December 3. |
| 402935 | Updated the two HAO runtime libraries to the audited current upstream build | Control Center still crashed; the Wi-Fi and Bluetooth menu bar positions remained blank. This was a useful negative A/B result. |
| 408224 | Installed the matching HAO interface units and thunk libraries, retaining the already working local records | Control Center opened and showed the connected Wi-Fi and active Bluetooth controls. The two separate menu bar symbols were still blank. The installed interface set contains 1,895 verified files. |
| 412036 | Added a Radeon VII specific ASTC texture path to the existing RenderBox helper for the native Weather process | Weather opened with live forecasts, alerts, air quality and the interactive precipitation map. The owner subsequently reported full use. |
| 416177 | Added a narrowly guarded HAO Swift value-borrow path for Freeform's `CRLBoardEntity` | A board remained open beyond the earlier roughly ten-second crash. The owner subsequently reported full use. |
| **421804** | Extended the Radeon VII RenderBox destination-read correction to the exact `ControlCenter` and `MenuBarAgent` processes | **First visible Wi-Fi and Bluetooth menu bar symbols on this Golden Gate X299.** Control Center still opens; Weather and Freeform each remained open for at least one minute. |

Each change was introduced in a separate, read-back APFS test snapshot. The
previous snapshots remain available as fallbacks. The last status-symbol change
replaced only three RenderBox framework files: the helper `rbfix.dylib`, its
signature manifest and the framework executable's signature. Its unsigned
executable code, Metal libraries, Radeon driver, OpenCore EFI and user data
were unchanged by that snapshot.

## Why the fixes are distinct

The original Control Center failure was a Swift key-path crash. Updating only
the HAO runtime did not fix it; the later interface-unit snapshot was followed
by a working panel. Its Wi-Fi and Bluetooth tiles already reported real radio
state. The separate menu bar items were present as **clickable empty spaces**:
their Wi-Fi and Bluetooth menus opened even before the status-symbol fix. The
December 5 change restored their visible images, not the underlying wireless
connections or the menu commands. The Wi-Fi item currently appears as a
network/connection glyph rather than the familiar Wi-Fi arcs; clicking it
opens the correct Wi-Fi menu.

The Radeon VII could not use HAO's Intel HD 4000 framebuffer driver patch
directly. The X299 variant instead uses our guarded RenderBox destination-read
adapter for the status-item processes. A separate Radeon VII probe exercised
the signed helper and produced a visible App Store icon with 12,484
nontransparent pixels and 163 corrected destination reads before the physical
snapshot trial. The actual system test, not the probe alone, establishes that
the native status items now appear.

Weather's earlier crash reached Metal texture descriptor validation for ASTC
8×8. The Radeon VII rejected that texture format in a local probe. The
Weather-scoped adapter decodes ASTC to an RGBA8 backing texture and covers both
observed texture upload forms. A 512×512 tile readback matched all 262,144
texels in the isolated test. The native Weather screenshot and owner use provide
the physical confirmation; they do not prove every Weather feature or widget.

Freeform's later crash was separate: HAO refused a native borrow of its
120-byte `CRLBoardEntity` Swift value. The candidate uses Swift's value-witness
copy and destruction operations under an exact type/size/flags guard rather
than a raw byte copy. Its isolated ARM test completed 1,000 round trips. The
physical board launch and the later one-minute regression test passed. The
owner also reports Freeform working fully in regular use. The guarded HAO
change remains experimental until broader testing and release qualification.

## Screen Mirroring boundary

With Control Center working, the owner started Screen Mirroring **from the X299
to a MacBook Pro**. The connection is established, but the MacBook Pro displays
a black image. The same symptom occurred on Tahoe without the owner's
[FeatureUnlock-Tahoe](https://github.com/kgp-macPro/FeatureUnlock-Tahoe) fix.
The currently available FeatureUnlock-Tahoe 2.3.1 Screen/Sidecar extension is
documented for Darwin 25 and has not been ported or validated on Darwin 27.
Porting and separately testing it is the next step for this direction of
mirroring; we do **not** claim working video transmission yet.

## Visual evidence

All six images are shown directly in the [README Breaking News entry](../README.md#december-5-2026--breakthrough-control-center-weather-freeform-and-menu-bar-symbols):

1. [Control Center with visible status symbols](../screenshots/images/december-5-breakthrough/control-center-wifi-bluetooth.png)
2. [Bluetooth menu and connected devices](../screenshots/images/december-5-breakthrough/bluetooth-menu.png)
3. [Wi-Fi menu and connected test network](../screenshots/images/december-5-breakthrough/wifi-menu.png)
4. [Weather and the precipitation map](../screenshots/images/december-5-breakthrough/weather-precipitation-map.png)
5. [Freeform board](../screenshots/images/december-5-breakthrough/freeform-board.png)
6. [Maps 3D view of Berlin](../screenshots/images/december-5-breakthrough/maps-3d-berlin.png)

The owner retested Maps extensively and captured the 3D view of Berlin's
Fernsehturm. Maps 3D was already working before the latest status-symbol
snapshot; its image illustrates the broader state of the desktop and is not
evidence that the new RenderBox change fixed Maps. The screenshots are from the physical X299. PNG
EXIF and text metadata were removed from the repository copies without changing
their image data.

## Remaining work

- Port and qualify the relevant FeatureUnlock-Tahoe route for Golden Gate before
  claiming usable X299-to-MacBook Pro mirroring video.
- Investigate Calendar's static Dock icon and the incomplete Calendar, Weather
  and Photos desktop widgets. A working Weather app does not settle the widget
  pipeline.
- Continue the separate Games/`gamed`, Apple TV playback and remaining display
  artifact investigations. The new status-symbol result does not resolve them.
- Test the SMC sensor EFI variants separately. They were **not** enabled for
  this breakthrough.

The underlying HAO pipeline and runtime are by
[lythka and the HAO contributors](https://github.com/lythka/hao-patcher).
The X299-specific RenderBox, Weather and guarded Freeform adaptations were
tested on the owner's physical Radeon VII system. See the repository's
[provenance and credits](PROVENANCE.md) for the other upstream components.
