# Native System Information: signed HAO Intel/ARM binding

The physical `26B131` System Information app stopped at HAO's ARM cdhash
binding. Its already modified live executable had SHA-256
`f409474a65d13e9e5ea3f8f896db60c18410c5607d715f45c554d1590a6232e9`:
`MacPro7,1` had become `HacPro7,1` in each ARM slice, invalidating the old
CodeDirectory pages. Re-signing the app preserved its entitlements but changed
the ARM cdhash, while the HAO Intel stub still expected the old one. The
[source-only generator](prepare.py) copies the **locally obtained** app,
performs that first signing pass, rebinds the single `__TEXT,__hao_slice`
cdhash record, signs again and refuses any unexpected hash or slice layout.
It does not install an app or select an APFS snapshot.

The tested source and result hashes are:

| Stage | Executable SHA-256 |
| --- | --- |
| Live, invalid signature | `f409474a65d13e9e5ea3f8f896db60c18410c5607d715f45c554d1590a6232e9` |
| First re-sign, ARM cdhash `63ca20e3c66794dbb3d75d6fc46d47d585c66acf` | `90898431d4d139f79cede324043b8f5c82ed10c13b9184e92fbca72b142e2ae6` |
| HAO rebinding and second sign | `e1a12723e9e01aa6720a29e23cc7351fbf488cc8d0378ba1d02167ac879f8e6b` |

The final `_CodeSignature/CodeResources` SHA-256 is
`91249074d69882e501583bd3fca89f39db8b5033cc22d480c3cb652505b28d24`.
All three Mach-O slices and the bundle passed local signature checks. Starting
from the retained first-signature probe, `prepare.py --resigned-input` created
an **exact byte-for-byte match** for both the final executable and
`CodeResources` in a temporary directory. The full mode is guarded by the
original live executable hash and uses HAO's own `hao_codesig.py` and
`hao_fat.py`; it has not been separately rerun from the old active snapshot
since that snapshot is no longer booted.

From a matching local app copy and the audited HAO Runtime `f3abab48` tools:

```sh
python3 -B tools/system-information/prepare.py \
  '/path/to/local/System Information.app' \
  '/path/to/hao-runtime/tools' \
  '/private/tmp/HAO-System-Information-candidate.app'
```

The original guarded physical deployment also depended on exact 970 PRO APFS
volume identities and previous snapshots; it is not a portable installation
step. The [December 3 test record](../../docs/EXPERIMENTAL-4-PROGRESS.md)
and [physical gallery](../../screenshots/README.md#december-3-system-information-and-titan-ridge)
show the result. About This Mac opened after the same candidate boot, but its
precise dependency on this app change was not independently isolated. Apple
system app files must be obtained locally and are not redistributed here.
