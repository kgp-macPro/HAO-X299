# Recover existing user icons on Golden Gate 26B131

The X299 RenderBox adapter corrects fresh renders in IconServices. Previously cached placeholders can still appear in Finder or Dock. First confirm that a fresh test account or a fresh bundle identity shows correct icons and that the signed-in agent has loaded the [RenderBox overlay](../renderbox/README.md). If new renders are still wrong, investigate the renderer first.

From Terminal in the affected logged-in Golden Gate account, without `sudo`:

```sh
python3.14 -B tools/icon-cache/rebuild.py
python3.14 -B tools/icon-cache/rebuild.py --apply
```

The tool moves that user's `com.apple.iconservices` directory and `com.apple.dock.iconcache` file into a dated same-volume folder under `~/Library/Application Support/HAO-X299/IconServices Backups`. It does this in two steps, with IconServices and Finder restarted first, then Dock. It checks that the services create new files and that persistent Dock pins remain the same. System-wide icon data, other accounts and Dock preferences receive no edits.

Keep the backup until both views work. If recovery is needed, log out of the affected desktop first. From a maintenance session, move any newly created versions aside and put the two original entries back at the matching locations under the affected user's original Darwin cache directory. Preserve owner and permissions. Log back into that account and verify the restored state. The script prints the dated backup directory before moving anything.

The equivalent two-step procedure recovered original App Store, Games, Preview, iPhone Mirroring and Calendar icons in Finder and restored the affected Dock icons on X299. Calendar's live date tile remains a separate issue. The public tool removes test-account and disk identifiers from the procedure. Its command-line interface and Tahoe refusal were checked during packaging. The historical hardware result applies to the measured repair sequence on Golden Gate.
