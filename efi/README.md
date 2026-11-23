# X299 OpenCore configuration template

The template retains `MacPro7,1` and the tested physical boot settings. Replace these OpenCore placeholders in a private working copy before use.

| Field in `PlatformInfo → Generic` | Published placeholder | Local replacement |
| --- | --- | --- |
| `SystemSerialNumber` | `SERIAL000000` | Your own MacPro7,1 system serial |
| `MLB` | `00000000000000000` | Your own board serial |
| `SystemUUID` | `00000000-0000-0000-0000-000000000000` | Your own system UUID |
| `ROM` | `000000000000` | Your own six-byte Data value, shown here in hex |

Keep a single copy of each placeholder field. Supply the ACPI tables, port map, OpenCore 1.0.5 drivers and kexts from your local build inputs. The [dependency inventory](../evidence/efi-template-dependencies.json) lists their paths. The template directory contains the configuration and picker visibility setting.

The kernel patch entries represent the tested BootKC. Regenerate them with HAO's binder for each newly linked collection and validate with matching OpenCore 1.0.5 `ocvalidate`. Keep the existing Tahoe FileVault guard limited to Darwin 21–25. Select **Later** in the Golden Gate FileVault prompt. The tested boot path used Tahoe's `apfs_aligned.efi`, APFS `GlobalConnect` and `-crypt_force_avx`. The desktop baseline had WhateverGreen and RadeonBoost disabled.
