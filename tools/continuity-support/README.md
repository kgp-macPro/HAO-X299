# Continuity support update 1.1

This separate support folder supersedes the **collector and maintenance
guidance** of the private Galisrule Continuity v1 pilot. It contains no driver,
Runtime, EFI or installer. The [combined hardware report](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/JANUARY-2-GALISRULE-CONTINUITY.md)
records the tested candidate and its limits.

## Existing successful tester

Keep the working candidate, original v1 package, state directory, test USB
and fallback. **Do not install again or replace files inside the original
package:** its manifest is bound to the existing transaction state.
No additional collection is required if the results have already been supplied.

If a new technical summary is useful, keep this entire support folder together
outside the original package and run its **05-collect.command** on Intel macOS.
Alternatively run `python3 -I -B collect.py`. No sudo, Xcode or new installation
is needed. The output folder defaults to Desktop.

The old v1 collector must not be used for further shared reports. It copied
unfiltered sharingd messages and crash reports. Keep any existing raw report
private. Review an already cleaned report before sharing it; do not send
pairing data or key material.

## What the replacement collects

The ZIP has exactly two files: a fixed-field `summary.json` and a blank manual
test-result form. Automatic fields are the build, the two Runtime hashes,
known component-presence checks, AWDL-interface presence and the current
CSR mask. The helper does not read unified logs, crash reports, EFI,
transaction state or pairing records. It does not collect host/device names,
addresses or serial numbers. Command stderr is never copied into the report.

This intentionally gives no automatic proof of transfers, Watch unlocks or
crash-free uptime. Add only the requested outcomes to the reply. A missing
query is reported as unknown rather than successful.

## Rollback clarification for the original v1 transaction

The original **04-rollback.command** selects the recorded fallback and requires
the unchanged original package and state. Its snapshot helper checks the
**currently booted** host: Intel macOS, administrator privileges and
`(csr & 0x802) == 0x802`. Sudo does not replace the CSR requirement. An ordinary
Tahoe boot with SIP fully enabled will be refused.

When Golden Gate remains bootable, the original helper can be used there
under the existing compatible boot configuration if rollback becomes necessary.
After selecting the fallback, restart with the original working EFI to restore
the original Runtime/SimpleBCM combination. A successful current-boot check
or an existing fallback is **not a completed rollback test**.

If Golden Gate cannot boot, use only a separately established maintenance
boot whose permissions and access to this exact transaction have already been
qualified. **The pilot did not qualify that offline recovery route.** The
earlier generic instruction to boot Tahoe and run rollback was incomplete.
Do not assume choosing another EFI qualifies it; do not weaken SIP/AMFI or
bypass a guard to force the operation. No new rollback test or security change
is requested from the successful tester. An independently usable recovery
route remains a prerequisite before another deployment is proposed.

The original v1 archive is retained as a reference, not a public installer.
This support update changes no Runtime payload, source patch, snapshot guard
or installed configuration.

## Checks and credits

Run `python3 -I -B -m unittest discover -s tests -v`. The tests use synthetic
command output and temporary reports; they do not query or change macOS.
The snapshot guard itself is not altered by this update.

HAO Runtime is by [lythka and contributors](https://github.com/lythka/hao-runtime),
SimpleBCM by [laobamac and contributors](https://github.com/laobamac/SimpleBCM).
Galisrule supplied the hardware result and identified the two pilot support
issues. KGP/Codex prepared this summary collector and the corrected guidance.
