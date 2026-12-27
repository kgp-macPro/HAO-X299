# December 26: Logi Tune, OBS and Loopback device permissions

On the physical Intel X299/Radeon VII running **Golden Gate 27.2.1
(`26B131`)**, app-specific TCC grants restored the MX Brio preview in
**Logi Tune 3.16.46**, camera/microphone use in **OBS 33.0.3**, and audio
routing in **Loopback 2.5.1 / Audio Routing Kit 13.5.6**. The owner confirmed
that all three applications work. The six permission rows were verified
read-only in the database used by the running `tccd`, and the corresponding
Settings switches were on. All six saved grants were checked again after a
subsequent regular reboot and remained allowed. [Structured physical record](../evidence/device-permissions-x299-26b131.json)
and [six original screenshots](../screenshots/README.md#december-26-camera-and-audio-permissions).

## December 27 follow-up: telephone and FaceTime calls with Loopback

The owner completed a **successful telephone call and a FaceTime video call**
on the same physical X299 running Golden Gate **27.2.1 / `26B131`**. He
reports clear video and audio through **Loopback**, with **no audible audio
distortion**. This extends the earlier permission and routing checks to
actual calls. The earlier capture failures below are resolved in the tested
workflows.

This is an owner-confirmed live-use result. Call duration and the exact
camera/microphone selection were not recorded; the December 26 screenshots
remain evidence of that earlier test, rather than recordings of these calls.
The follow-up is included in the [physical record](../evidence/device-permissions-x299-26b131.json)
and [application compatibility list](APP-COMPATIBILITY.md).

## Historical permission failure and diagnosis — resolved in the tested workflows

The MX Brio already showed video in **QuickTime**, while Logi Tune showed a
black preview and did not activate camera capture. Starting Tune with
`--disable-gpu` did not restore its picture. OBS could not obtain camera
and microphone access either. TCC logged **`Policy disallows prompt`** for
`com.logitech.logitune` and `com.obsproject.obs-studio`, followed by camera
denials and, for OBS, a microphone denial. Both apps had the expected
privacy usage descriptions. These are direct observations of the access
failure, rather than a conclusion drawn from a black preview alone.

The active boot argument was **`amfi_get_out_of_my_way=1`**. Dortania documents
the association between this configuration and missing permission prompts
or entries in Privacy settings, including a TCCPlus workaround, in its
[permission troubleshooting guide](https://dortania.github.io/OpenCore-Legacy-Patcher/TROUBLESHOOT-NONMETAL.html#unable-to-grant-special-permissions-to-apps-ie-camera-access-to-zoom).
That upstream explanation concerns earlier systems; our `26B131` evidence
is the local denial log and successful scoped intervention. We did **not**
perform an AMFI-on/off boot comparison, and do not claim AMFI was the only
possible contributor. Read-only strict-signature checks also reported app
signature errors in the existing installation; their cause was not isolated
and no app was re-signed by this procedure.

Loopback was included at the owner's request. Its audio access is handled
by **ARK**, not by assigning camera access to the Loopback GUI. Rogue Amoeba
documents ARK's required microphone and system-audio permissions in the
[Loopback manual](https://rogueamoeba.com/support/manuals/loopback/?page=permissions).
A separate pre-grant ARK denial log was not captured; its result belongs to
the combined six-grant test.

## Exact change and source

The helper asks the existing TCC service to save these **six** grants:

| Application role | Fixed bundle identifier | Services |
| --- | --- | --- |
| Logi Tune | `com.logitech.logitune` | `Camera`, `Microphone` |
| OBS | `com.obsproject.obs-studio` | `Camera`, `Microphone` |
| Loopback's Audio Routing Kit | `com.rogueamoeba.arkaudiod` | `Microphone`, `AudioCapture` — system audio only |

The method is `TCCAccessSetForBundle(service, bundle, true)` from the
private **TCC.framework**, with `com.apple.private.tcc.manager` on the local
helper only for the operation. The helper is subsequently signed with an
**empty entitlement dictionary** and checked again. It does not record
camera/audio itself, edit SQLite, patch `tccd`, or grant ScreenCapture,
Accessibility or Full Disk Access. Existing unrelated permissions visible
in the screenshots were not added by this six-grant operation.

The operation retained the existing **AMFI, SIP, EFI, boot arguments,
scoped RenderBox and full-sync configuration**. It installed no driver,
changed no app bundle, and created no System snapshot. The earlier
[USB-host correction](DECEMBER-10-USB-HOST-BUFFER.md) is a separate hardware
compatibility prerequisite on this X299. This permission repair cannot add
support for a camera whose capture driver does not work.

| Source | Responsibility |
| --- | --- |
| [Exact physically executed source](../tools/tcc/reference/app-device-consent-physical.m) | Literal three-app/UID-501 reference, SHA-256 `dfd1aa9cba038a2135c8838ab661e93e70ecb6694a09d66dfc926077419b9554`; contains the actual service lists and framework setter call used in the test. |
| [Public app-scoped helper](../tools/tcc/consent.m) | Same framework method and six allowed pairs; validates only the selected app for a grant, requires explicit consent, checks the logged-in user and restricts this recipe to `26B131`. |
| [Build/apply runner](../tools/tcc/manage.py) | Builds locally for x86_64, records source/toolchain hashes, checks the selected scope, temporarily signs only the helper, and removes its manager entitlement in `finally`. |
| [Manager entitlement](../tools/tcc/manager.entitlements) and [empty entitlement file](../tools/tcc/empty.entitlements) | Exact temporary privilege and its removal; neither is applied to an installed application. |
| [Source/credit notice](../tools/tcc/NOTICE.md) | Jeremy Legendre/TCCPlus technique, Dortania reference, locally reviewed NullMoth implementation and independent HAO integration. |

The public helper adds the stated guard/portability changes to the exact
reference. Its read-only builds and refusal paths were exercised locally;
its grant operation was **not rerun** merely for publication.
[Public build and guard-check results](../evidence/device-permissions-public-validation.json)
record three role checks, six refusal checks and four byte-identical builds. The physical
grant result is attributed to the unchanged reference, not silently
relabelled as a new end-to-end test of the public wrapper.

## Build and inspect on an already installed system

Use this only for the matching `26B131` HAO environment with an established
permission-prompt failure and trusted installed apps. Keep the existing boot
configuration. On systems with normal permission dialogs, use those dialogs
and Settings. The procedure does not enable private entitlements on a
normally secured installation and does not change policy to make them work.

Run as the logged-in desktop user, **without sudo**. Install ARK through
Loopback's normal setup first if testing Loopback. Only the selected app
needs to be installed; the public helper does not require the other two.

Set these paths to the actual local checkout, Python and Xcode:

```sh
kit="$HOME/HAO-X299"
py=/usr/local/lib/hao/python/bin/python3.12
dev="/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer"
out="$HOME/hao-device-permissions-26b131"
```

The physical build used Xcode 26.5, SDK 26.5 and clang 21 on the Intel X299.
`--developer-dir` affects only child processes; global Xcode selection stays
as it is. The runner uses that Xcode’s clang and SDK directly, so an inherited
`SDKROOT` or stale `xcrun` SDK selection cannot replace those inputs.
Another installed Python 3 can be used by adjusting `py`.
Every command below needs a **new output directory**; keep each receipt.

For Logi Tune, build and run the read-only check:

```sh
"$py" -I -B "$kit/tools/tcc/manage.py" \
  --check --app logitune --out "$out/check-logitune" --developer-dir "$dev"
```

For OBS or Loopback, use the corresponding independent check:

```sh
"$py" -I -B "$kit/tools/tcc/manage.py" \
  --check --app obs --out "$out/check-obs" --developer-dir "$dev"

"$py" -I -B "$kit/tools/tcc/manage.py" \
  --check --app loopback --out "$out/check-loopback" --developer-dir "$dev"
```

Each `receipt.json` must show the intended `selected_scope`, its two
services, an available API, and an unprivileged helper. The check never
calls the setter. Note the existing permission switches before granting;
the tool is not an automatic backup of their previous values.

## Explicitly grant the selected application's access

These commands give the named application persistent device access.
Run only the commands for apps you trust and want to authorize. The
`--owner-consent` flag records that explicit decision; it is required in
addition to `--grant`. An assistant operating the machine needs the owner's
permission before running them.

```sh
"$py" -I -B "$kit/tools/tcc/manage.py" \
  --grant --owner-consent --app logitune \
  --out "$out/grant-logitune" --developer-dir "$dev"

"$py" -I -B "$kit/tools/tcc/manage.py" \
  --grant --owner-consent --app obs \
  --out "$out/grant-obs" --developer-dir "$dev"

"$py" -I -B "$kit/tools/tcc/manage.py" \
  --grant --owner-consent --app loopback \
  --out "$out/grant-loopback" --developer-dir "$dev"
```

For each application, inspect `grant_result.results`: both expected services
must report `setter_accepted: true`, and
`temporary_manager_entitlement_removed` must be **true**. A partially failed
request can leave one service granted; inspect its individual result before
any further action. API acceptance alone does not establish working capture.

## Verify the result

Open **System Settings → Privacy & Security**:

- **Camera:** Logi Tune and OBS on.
- **Microphone:** Logi Tune, OBS and Audio Routing Kit (ARK) on.
- **Screen & System Audio Recording → System Audio Recording Only:**
  Audio Routing Kit (ARK) on.

German UI: **Systemeinstellungen → Datenschutz & Sicherheit → Kamera /
Mikrofon / Bildschirm- & Systemaudioaufnahme**. ARK belongs under the
system-audio-only list; this procedure does not grant screen recording.

Quit and reopen the affected app after granting. A System reboot or snapshot
deployment was not needed for the observed repair. Test a moving Tune camera
preview, OBS camera video and microphone input, and Loopback audio routing.
The owner supplied all six screenshots and reported all three apps working.
The Loopback image shows active **Pass-Thru** output and monitor meters;
its two hardware microphone sources are switched off in that still image.
It therefore does not independently prove both hardware microphones there.
The OBS still shows camera video and an active Mic/Aux meter; the owner's
live test, rather than a still picture alone, establishes the reported use.

The physical record also distinguishes the earlier read-only inspection of
legacy database paths from the **active protected-container TCC database**
identified through `tccd`'s open files. The six allowed rows were verified in
that active database. Do not copy a container UUID or edit a guessed TCC.db.
Database inspection is not necessary to run this recipe; Settings and actual
capture are the user-facing checks.

## Revoke access or clean up an interrupted helper

To undo a selected grant, turn off that app's corresponding switches in the
same Settings panes, then quit/reopen the app. Restore only permissions you
intended to change, using your pre-test notes. This is a Data-volume
permission change; selecting an older System snapshot is not its rollback.
Do not delete or replace a TCC database.

The runner removes its helper's manager entitlement even when a normal
command fails. An uncatchable termination or power loss can interrupt
cleanup. If that happens, use the **specific local helper** from its receipt:

```sh
helper="$out/grant-obs/device-consent" # choose the affected run
if /usr/bin/codesign --force --sign - \
    --entitlements "$kit/tools/tcc/empty.entitlements" "$helper"; then
  /bin/chmod u+x "$helper"
  "$helper" --check
fi
```

The final check must report `manager_entitlement_present: false`.
The helper is not installed as a service or retained as a background agent.

## Test boundaries and credits

This is one physical `26B131` result, not a global repair of permission
dialogs or a qualification of every app, macOS update or GPU. No new GPU,
RenderBox, USB, AMFI or app binary patch belongs to this fix. This permission recipe does not modify Mail data or Spotlight search settings.

**Jeremy Legendre / [TCCPlus](https://github.com/jslegendre/tccplus)** supplied
the documented TCC.framework management technique (MIT).
**Dortania** documented the missing-prompt configuration and workaround.
**[NullMoth / Liberator](https://github.com/nullmoth/liberator)** supplied an
independently reviewed RuntimeCheck reference to the same API; the exact
revision and file hash are in [NOTICE](../tools/tcc/NOTICE.md).
**KGP** performed the physical tests and supplied the screenshots; **Codex**
assisted the diagnosis, app-specific source, verification and documentation.
No upstream or Apple binary is distributed in this source-only tool.
