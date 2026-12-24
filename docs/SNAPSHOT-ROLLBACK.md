# Snapshot rollback: identity, selection and HAO restore behavior

**Correction, December 24, 2026:** the published HAO live-patch instructions
must not promise that `hao patch --revert --live` will always select the same
previous snapshot/XID. On the physical X299, `apfs_systemsnapshot -r` refused
that selection with `fs_snapshot_root: Operation not permitted`. HAO restored
the backed-up file and created and selected a **new snapshot of the restored
System volume** instead. The older snapshots remained listed. The precise
authorization cause of the refused selection has not been isolated.

This changes the rollback identity and verification requirements; it does
not establish loss of the older snapshots or failure of the previously
reported GPU/RenderBox patch installations. Presence of each user's fallback
must be checked on that machine. APFS retention is not a substitute for an
independent backup.

## Record the fallback before applying a trial

```sh
diskutil info /
diskutil apfs listSnapshots /
```

Save the working snapshot's **Snapshot UUID**, name and XID, its System/Data
volume group, the installed input manifest/hashes, and the HAO patch output.
The UUID listed for the snapshot is distinct from the UUID-shaped suffix in
its `com.apple.bless.…` name. Use the actual Snapshot UUID for UUID selection.
Do not use a diagnostic snapshot as a stable fallback merely because it boots.

For graphics trials, the fallback must contain the intended working GPU,
scoped RenderBox and any previously verified compute/ring-sync components.
Record the state directory used for the patch: normally `/private/var/db/hao`,
or the exact `--state` supplied by a separately staged trial. A real backup
and a tested maintenance/recovery boot remain prerequisites.

## Inspect a HAO rollback before executing it

Set `hao` and `py` to the same checkout and interpreter used for installation,
and `state` to that transaction's actual state directory:

```sh
state=/private/var/db/hao
"$py" -I "$hao/tools/hao/hao" patch --list --live --state "$state"
```

Read `"$state/patches/<recorded-patch-id>/record.json"`. Verify the intended
newest live transaction, its changed paths, `snapshot`, `snapshot_booted`,
original file hashes and backups. Match these against the installation
record and snapshot inventory. The current HAO implementation restricts
live revert to its newest eligible live transaction; it is not an arbitrary
snapshot chooser.

**Do not use `--revert --dry-run` with the HAO CLI inspected on this X299.**
Its command handler executes the revert branch before checking `--dry-run`;
that combination performed an actual restore and selected a new boot
snapshot in our local test. `--dry-run` on an overlay apply is a separate,
read-only code path. `--probe` is also read-only, but does not execute or
prove that a later snapshot-selection request will be authorized.

After the transaction and backup checks, a still-bootable system can use
the actual HAO restore operation, with its exact patch ID and state:

```sh
patch_id="REPLACE_WITH_THE_VERIFIED_NEWEST_PATCH_ID"
sudo "$py" -I "$hao/tools/hao/hao" patch --revert --id "$patch_id" \
  --live --i-have-a-backup --show --state "$state"
```

The automatically printed generic undo hint can omit a custom `--state`.
Do not copy that hint without restoring the transaction's actual state
argument. Using the wrong journal can target a different patch.

## Verify the result before rebooting

HAO attempts to select `snapshot_booted` or its pre-write snapshot. If that
request is refused, its fallback restores backed-up files and attributes,
removes files added by the reverted transaction, and creates a fresh boot
snapshot of the restored volume. A warning mentioning “gone, or root-to
refused” does not by itself establish that the earlier snapshot disappeared.
Check the inventory:

```sh
diskutil apfs listSnapshots /
```

Record the returned snapshot name, actual UUID/XID and `RootTo` selection,
and confirm the HAO record says `reverted` with the expected
`snapshot_reverted_to`. Require successful restore completion. If it differs
from the intended operation, investigate before rebooting or applying another
patch. Preserve the earlier working snapshot if it is still listed.

After reboot, use `diskutil info /` to identify what actually booted. Verify
the restored **input/baseline** file hashes and strict signatures, and the
graphics components that the reverted overlay was meant to preserve. A new
XID is not proof of changed GPU code; the restored file inventory determines
the payload. Conversely, an older familiar XID/name is not a substitute for
the content check.

Before another live patch, check the HAO journal against the booted root.
The inspected backend may reject a newly restored snapshot because the last
remaining applied record names an older snapshot. Do not edit records,
discard the journal or relax security settings to force that check through.
The new transaction needs a reviewed staging route for the verified baseline.

## Earlier X299 deploy/rollback mechanism

The owner's earlier local `snapshot.py --deploy` / `--rollback` helpers used
an explicitly mounted System volume and selected an existing snapshot with:

```sh
sudo /usr/sbin/bless --folder "$mountpoint/System/Library/CoreServices" \
  --bootefi --snapshot "$recorded_snapshot_uuid"
```

That is a **different selection mechanism** from the HAO live revert's
`apfs_systemsnapshot -r <snapshot-name>`. It must not be described as if the
two calls were interchangeable. The earlier helpers verified the target disk,
snapshot UUID/XID, inherited file hashes, backing-volume restoration and
Preboot hashes. They could stage a candidate while preserving a fixed stable
snapshot and then select the candidate by UUID.

The command above documents the mechanism, not a standalone copy/paste
recovery recipe: first identify and verify the correct System backing volume,
mount point and recorded snapshot on the target machine. The owner's archived
helpers have fixed historical snapshot and disk guards and must not be run
unchanged on another machine or a later baseline. A failed trial that cannot
boot requires the separately tested maintenance/recovery path and the
recorded known-good snapshot. No EFI, BootKC or security-setting relaxation
is part of this correction.
