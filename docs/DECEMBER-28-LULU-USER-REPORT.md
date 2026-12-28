# LuLu 4.6.0 on Golden Gate: bliss95's Tahoe-migration report

**December 28, 2026 — contributor user report, with activation screenshot.**
**Thank you, [bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/), for sharing the workaround and evidence.**
This is a report from his HAO/x86_64 installation, not an independent test on
the maintainer's physical X299. Application credit belongs to
[Objective-See / LuLu](https://github.com/objective-see/LuLu).

[Original forum report](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858427) ·
[Application-list entry](APP-COMPATIBILITY.md#december-28-community-report-lulu-460-after-tahoe-migration) ·
[Machine-readable record](../evidence/lulu-bliss95-tahoe-migration-user-report-26b131.json) ·
[Original screenshot checksum](../screenshots/images/december-28-bliss95-lulu/SHA256SUMS)

## Reported result and migration route

bliss95 reports **LuLu 4.6.0 working on macOS Golden Gate 27.2.1 / 26B131**
after migrating an installation already approved under **macOS Tahoe 26.x**.
He reports that the native approval prompt did not appear on his patched
Golden Gate setup. That observation does not establish a universal HAO or
Golden Gate approval failure or its cause.

His described route was to install and approve LuLu on Tahoe, transfer the app
and SystemExtensions/NetworkExtension state to the Golden Gate Data volume,
then boot Golden Gate, complete LuLu's setup and check its Network Filters
entry. This is a contributor-reported migration workaround, not a new HAO
source patch or an independently reproduced installation recipe.

The [official LuLu installation guide](https://objective-see.org/products/lulu.html)
describes approval of the System Extension and Network Filter. It is the
reference for the app's normal setup; it does not validate this HAO migration.

## What the supplied screenshot establishes

| Visible item | Observation |
| --- | --- |
| Operating system | `sw_vers` shows macOS `27.2.1`, build `26B131`. |
| Extension | `systemextensionsctl list` shows `com.objective-see.lulu.extension`, version `4.6.0/4.6.0`, named LuLu, with state `[activated enabled]`. |
| Application | LuLu Settings is open and the menu reports LuLu enabled with the Default profile. |
| Evidence level | Contributor screenshot and written success report; not a maintainer rerun or a recorded network allow/block experiment. |

<a href="../screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg"><img src="../screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg" alt="bliss95's LuLu 4.6.0 activation screenshot on Golden Gate 27.2.1 build 26B131, showing activated enabled in systemextensionsctl and the LuLu menu" width="760"></a>

*Unmodified image supplied with the user report. The SHA-256 checksum preserves
its identity; it does not independently establish firewall enforcement.*

## Scope and remaining qualification

The activation result is recorded as **user-reported success after Tahoe
migration**. A controlled connection allow/block test, behavior over repeated
reboots and longer sessions, and portability to other HAO systems are not
documented in the supplied report. No claim is made that every LuLu feature
or this migration method is qualified on the X299.

The contributor's commands copy the **whole `/Library/SystemExtensions`
directory and matching `com.apple.networkextension*.plist` files**, rather than
only a LuLu-specific subset. These can contain other extensions and filter
configuration. They are therefore not republished here as a general installation
command, and the report is not an instruction to overwrite another machine's
extension/network state. No migration helper or automatic install is supplied.

The [December 26 camera/audio TCC repair](DECEMBER-26-DEVICE-PERMISSIONS.md)
is a separate result and is not evidence that the same cause or fix applies
to LuLu's System Extension approval.
