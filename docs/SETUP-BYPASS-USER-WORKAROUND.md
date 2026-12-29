# Setup Assistant bypass: bliss95's separate user workaround

**Status: contributor-reported workaround; code reviewed, not independently
executed or qualified by this project.** This is separate from the standard
first-boot route, GPU qualification and Mike's existing-image repair.

Thank you to **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)**
for sharing the [original forum tip and commands](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858452).
He describes preparing an account on Golden Gate's Data volume from a working
Tahoe/Sequoia installation, then reaching login and completing the remaining
native configuration/Welcome flow with the source account's password.

The report appears in the context of his B360 / RX 6600 XT / `26B131` work.
This particular tip supplies no new build-specific logs, before/after crash
comparison or target-volume audit. Tahoe and Sequoia are proposed source
systems in the post; separate successful tests on both are not documented.
[Machine-readable report and review boundaries](../evidence/bliss95-setup-bypass-user-report.json).

## What the posted script does

| Action in the post | Actual scope |
| --- | --- |
| Set `GG_DATA`; derive a name, full name and UID using `SUDO_USER` or `USER` | Uses the shell's account context. It does not independently validate the console user or the identity of the target APFS Data volume. |
| Create `Users/<name>` from the target's `Library/User Template/Non_localized` and apply recursive ownership | Creates or merges a template-based home. It does not copy the source user's existing documents, app data or personal keychain. |
| Copy the source user's `dslocal` plist and set name, full name, home and UID | Copies the local account record. An existing same-name target record is overwritten; source UID compatibility with existing target accounts is not checked. |
| Edit the target `admin` and `wheel` group plists | Edits both group membership records. The report supplies no independent privilege check. |
| Create `private/var/db/.AppleSetupDone` | Marks the initial setup as done. This can change the login/setup path; it does not repair the code or service that originally stalled. |
| Remove `AvatarRepresentation`; lint the plist and list selected records | Changes account-profile metadata. Successful plist syntax does not establish a fix for an AvatarKit/VFX or Swift-ABI crash. |

This is **account-record copying plus home-template preparation**, not a full
migration of the existing user environment. Apple's Migration Assistant
separately handles user data, applications and settings; that broader scope
is described in [Apple's migration documentation](https://support.apple.com/guide/mac-help/transfer-information-mac-computer-device-mh27921/mac).
That documentation is background, not a qualification of Migration Assistant
on this HAO installation.

## Qualification and boundaries

- **Reported outcome:** the author says he reaches the login screen, can use
  the source account's password and then reaches Welcome/the desktop. The
  maintainer has not repeated that sequence on his hardware.
- **Data writes:** the original commands modify the destination home, account
  and group records and setup marker. They are not read-only. The block has
  no target-identity gate, existing-account/UID collision protection, backup,
  transactional rollback or explicit fail-fast handling. Template copy and
  recursive ownership changes can also affect an already existing home.
  A later marker command can run despite an earlier failed command.
- **No complete migration guarantee:** preservation of existing target
  accounts, personal files, keychains, encrypted-volume login and account
  privileges is not established by this report. Keep actual account records
  private; this repository contains no real user plist or authentication data.
- **No root-cause attribution:** the post lists Windows/NTFS/exFAT automount,
  FSKit and OpenCore/TCC issues as possible contexts. It supplies no causal
  comparison isolating one of those. The script does not change EFI,
  filesystem mount policy or the general TCC prompt implementation.
- **AvatarKit/VFX remains separate:** removing `AvatarRepresentation` is not
  evidence that it fixes the `AVTStickerGenerator` / VFX `0x8` crash in
  [HAO-X299 issue 2](https://github.com/kgp-macPro/HAO-X299/issues/2). No successful
  application of this workaround to that issue has been reported here.
- **No GPU qualification:** reaching a login session does not itself verify
  acceleration, RenderBox, Full-Sync or display/media workloads. The author's
  [Navi 23 graphics result](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
  retains its own evidence and scope.

The original commands remain in the linked forum post. This page records
the method and its limits; it does not add an executable account-migration
helper or present the unguarded block as a general installation command.
Any future supported helper would need its own target/account validation,
backup/restore design and independent test result before being recommended.

## Standard workflow and Mike's repair stay unchanged

Continue to use [the existing first-boot procedure](FIRST-BOOT.md), including
its language policy and additional-drive isolation, and the board's normal
image/GPU/EFI checks. This report does not replace that procedure or the later
[filesystem corrections](DECEMBER-9-FILESYSTEMS.md).

**Mike continues with the already prepared narrow repair of his transferred
image.** No rebuild, account copying, setup-marker change, EFI change or
alternate installation path is added to his instructions by this report.
The [ZBook build guide](ZBOOK-UHD630-BUILD.md) and its separate repair continuation
retain their existing sequence. Runtime, graphics packages, Full-Sync code
and reference hashes are unchanged.

Credit: **bliss95** for the reported workaround and original commands;
**lythka/HAO** for the installation/runtime foundation. This documentation
adds no claim of a new general Setup Assistant, account-migration or ABI fix.
