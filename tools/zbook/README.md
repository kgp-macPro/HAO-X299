# ZBook UHD 630 handoff helpers

Use the [complete ZBook guide](../../docs/ZBOOK-UHD630-BUILD.md).
The same scripts and guide are mirrored in HAO-X299 and HAO Graphics Stacks.

- `prepare_assembly.py` reads the pinned HAO source, exact Kaby extensions
  role, original ZBook assembly/target/set, working EFI reference and matching
  `ocvalidate`. It emits a new review directory only. It refuses overlapping
  outputs and generic/other-board targets and records the whole EFI inventory
  before/after. It does not register a role, build an image/KC or modify EFI.
- `check_installed_gpu.py` reads a `26B131` System root and compares the
  selected GPU extensions with the exact installed-mode role manifest and
  strict signatures. It changes no file and makes no loaded-KC/GPU claim.

These are the source helpers from the earlier private ZBook handoff. The
public preparation helper adds disjoint-output guards and full-EFI
before/after inventory checks; the installed checker reports controlled
failures as `STOP`. Existing role/manifest reference hashes are unchanged.
Use the public versions for the documented continuation; no private ZIP is
needed. Mike's actual recipe files and working EFI have not been supplied
for a real board/BootKC review.

The [validation record](../../evidence/zbook-public-handoff-validation.json)
identifies source hashes, controlled positive/negative checks and unperformed
hardware steps. No Apple binaries or private EFI are included here.
