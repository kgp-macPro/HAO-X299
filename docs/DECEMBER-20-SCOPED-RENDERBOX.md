# December 20 scoped RenderBox trial on Radeon VII

**Status:** X299 physical boot, UI recovery and 48 hours 15 minutes of reported
fluid operation on Golden Gate `26B131` as of December 22. The
[GT Uptime screenshot](../screenshots/images/december-22-uptime/gt-uptime-48h15m.png)
shows `2d 00:15` uptime and `2d 00:23` awake time. It records elapsed time;
the responsiveness assessment is the owner's observation. This is one machine
and one observation, not a permanent-stability guarantee. No Apple framework binary
or owner-specific snapshot installer is distributed.

## Why the activation changed

The owner reports that this X299 ran for substantially longer periods
**before RenderBox was introduced**, without the later systemwide lag. The
lag first appeared after the globally activated RenderBox helper was added.
That before/after history makes RenderBox the leading suspect, while other
changes between those installations prevent it from proving a single cause.

On the earlier globally activated helper, Mail, System Settings, About This
Hack and other apps became slow before the 20-hour mark; the problems became
severe after roughly 14 hours, and the owner rebooted once after about 20
hours. The Radeon VII accelerator exposed roughly 970–972 device clients
from 482 distinct creator
processes, while a fresh Metal probe sometimes could not obtain a device or
command queue. WindowServer recorded 1,098 detach-stall messages and 77
CoreAnimation timeout messages in the captured interval. These observations
made broad Metal device creation in the RenderBox constructor a concrete
candidate cause; they do not prove a fixed GPU-client limit or establish
that RenderBox caused every client.

The [scoped source](../tools/renderbox/profiles/ScopedRenderBoxFix-FileProvider-20261220.m)
keeps the existing destination-copy, ASTC and filesystem compatibility work.
It activates the adapter in the known UI hosts for status graphics, widgets,
Dock icons and the first-login clock, including `SecurityAgent`. It avoids
requesting a Metal device in unrelated processes. The X299 owner's ATH glass
app is included for its Network graph. Other apps can load `rbfix.dylib`
without activating its GPU work; a loaded-library count is therefore not a
GPU-client count. The first scoped boot reduced the early count to 112 device
clients from 56 creator PIDs, but the prior comparison was made after many
hours, so the count alone cannot show long-term improvement.

## Why the first scoped source was corrected

The initial XID `853427` source drew the first-login clock and dynamic icons,
but it queried `+[NSBundle mainBundle]` in every process during a library
constructor. `fileproviderd` starts with
`OBJC_DEBUG_MISSING_POOLS=halt` and repeatedly aborted there because no
autorelease pool existed yet. A Numbers hang report showed its opening file
panel waiting on iCloud `bird`, which in turn waited for FileProvider. Pages,
Keynote and Numbers remained open without windows; iCloud Settings stalled.
ATH's Network values appeared without its graph curve.

The current source checks bundle metadata only for ExtensionKit and `.appex`
executables, inside an autorelease pool. It also enables the exact ATH glass
executable. In a local early-load test with
`OBJC_DEBUG_MISSING_POOLS=halt`, the former helper aborted with exit 134
and the revised one exited 0. The source SHA-256 is
`d7ae907b2e1f17e2a7312f106f48a2dd47e3f72330c59eac81c71c9825ee239b`;
the signed x86_64 helper SHA-256 is
`5cc11bf5a0fd3907535e42e7cd82e7e94c9041e4ae08fffcf09c0d65e63bb20f`.
The [builder](../tools/renderbox/profiles/build-scoped-fileprovider.sh)
reproduced that helper with the pinned Tahoe Xcode clang and SDK.

HAO's read-only plan for the owner's existing framework named exactly three
paths: `RenderBox`, `rbfix.dylib` and `_CodeSignature/CodeResources`. HAO live
patch then selected snapshot XID `856185`, keeping XID `853427` available.
After boot, the installed helper hash matched, and the owner reported that
the three iWork windows, iCloud Settings and ATH graph work. Six minutes
after boot, `fileproviderd` and `bird` each had one launch and no exit.
This verifies the immediate regression repair on one X299. The owner first
reported 21 hours of fluid operation on this corrected snapshot, with the
login clock, dynamic icons, widgets, iWork windows, iCloud Settings and ATH
Network graph working. On December 22, the owner reported continued fluid
operation at 48 hours 15 minutes of uptime. The screenshot confirms the
elapsed time; it does not independently retest each app or identify the
snapshot. The sustained observation exceeds the earlier severe-lag interval
on this machine. The owner now uses this Golden Gate X299 as his primary
production system. Other machines and longer runs remain untested.

## Post-install trial on an existing Radeon VII/X299 build

Run this **on the booted `26B131` Golden Gate test system** with a known
bootable fallback snapshot and its existing signed HAO RenderBox framework.
Use the Xcode clang/SDK from your local Intel-capable Tahoe installation;
the paths below are examples to replace. The HAO checkout must be the one
used for that system's live patches. Choose new output paths for each trial.

```sh
x299="$HOME/HAO-X299"
hao="$HOME/hao-patcher"
python=/usr/local/lib/hao/python/bin/python3.12
clang=/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang
sdk=/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk
helper="$HOME/renderbox-scoped-helper-1"
overlay="$HOME/renderbox-scoped-live-1"

sw_vers -buildVersion
git -C "$x299" status --short
diskutil apfs listSnapshots /
sh "$x299/tools/renderbox/profiles/build-scoped-fileprovider.sh" "$clang" "$sdk" "$helper"
python3 "$x299/tools/renderbox/stage-scoped-live-update.py" "$helper/rbfix.dylib" "$overlay"
cat "$overlay/manifest.json"
snapshot="$x299/tools/snapshots/snapshot.py"
state="${overlay}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$python" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

The staging tool verifies `26B131`, the exact physically tested helper hash,
the current framework signature and its `@loader_path/rbfix.dylib` load
command. It copies the **current** framework to a local work directory,
re-signs it with the new helper and rejects changes outside those three
paths. It never writes the running System or changes a boot snapshot. The
dry run must show exactly those three paths. Stop if a hash/signature check,
snapshot check, or the dry run differs; do not copy the dylib into a sealed
System by hand.

After reviewing the plan and confirming the fallback, the live trial is:

```sh
sudo "$python" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
```

Reboot once. Check first-login clock, dynamic Dock icons, widgets, the ATH
Network graph, iCloud Settings, iWork file windows, Metal device/queue
creation and `fileproviderd` launch count. Record GPU-client count and UI
responsiveness across and beyond the earlier roughly 14-hour severe-lag point.
After boot, run `"$python" -I -B "$snapshot" --verify --state "$state"`.
For rollback, run `sudo "$python" -I -B "$snapshot" --rollback --state "$state"`.
This selects the same recorded stable UUID. Follow the
[native snapshot guide](SNAPSHOT-ROLLBACK.md), including `--inherit-state`
when retaining a previous native deployment. The older HAO patch IDs above
remain historical physical-test records.

This route is **Radeon VII-specific**. Other AMD candidates stage distinct
GPU-guarded helpers in [HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks),
and need their own physical tests. The older XID `853427` source is retained
for diagnosis, not recommended for installation.
