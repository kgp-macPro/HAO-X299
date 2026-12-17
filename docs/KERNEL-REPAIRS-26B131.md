# X299 26B131 kernel repairs: measured source chain

This is the **initial** HAO-X299 Golden Gate 27.2.1 image, built from HAO Patcher [`b3367205`](https://github.com/lythka/hao-patcher/tree/b3367205d7244fb4289a186cb487fea3f3a40235), HAO Runtime [`5a7d3fc`](https://github.com/lythka/hao-runtime/tree/5a7d3fc49758f1555042a5a6f0fb6523a56b124b), Apple's Tahoe `25G342` KDK and a `26B131` kernel. The local KDK DMG was SHA-256 `219f27c7e039b6ab3426496e0d5852d55a31d00b3d3984d855cba04377c5dba0`; the target kernel was `3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83`. The [fingerprint JSON](../evidence/kernel-repair-chain-26B131.json) and [input-variant ledger](../evidence/input-variants.json) distinguish local source-built outputs from HAO's canonical release-asset pins. No Apple binaries or private EFI values are redistributed.

| Stage | Measured SHA-256 | Source and role |
| --- | --- | --- |
| Reference BootKC | `6f870457dba57f9f9a0972ed4710f9d63385b730e00b3e27b8bbf82b3b13e22f` | Locally linked with Tahoe `kmutil` after correcting ownership and bundle permissions on a file-backed APFS test root; [probe source](../sources/probe-intel-kc-owners.py). Input to repairs, not a bootable result. |
| Completed profile | `5dac2208600d3fccdc2d510287d77a7cf6029022ae9ac44206a832d93f25b308` | HAO `complete-profile` for this kernel, BootKC, x86_64 cache, Sandbox and IOSurface. |
| IntelCommpage ABI header | `9e389c17303fd438746e5e15b5c2853292f704b0c10f3cca3775cc9427f54d15` | HAO `commpage-kext`; matches the upstream pinned ABI hash. |
| IntelCommpage executable | `7e0dc7bcd21c3248197785a920e0bf39a5a2e8f5a13270962529af35ba2b771c` | Source build with Apple `25G342` KDK donors. |
| Kernel repair EFI folder row | `11bf65cd71c5cee22ccaeac77f5e3b8a4f047a582693e3e9d9224836a399b1a4` | HAO `build-repairs`; included config SHA-256 `699066dc801af104a4173546bdfe1fd7ebe4607db2f131422893452b717c91d2`. |
| Binding folder row | `b1b29b414c0c6bc3e1950c0c471caf4505cd69511f9b8277683bb84f8f9756f6` | HAO `repair-binding profile`; profile SHA-256 `344f5cde3510d7b43c828556f8edd29185353511fc8216fbf053a9b08ef78dd9`. |
| Initial assembled image BootKC | `cd16f7f9b706916fddcfa22e560b5c8c2e33bb5dd717872a84492defd9b28d5d` | [Collection record](../evidence/collection-binding.json) reports final `binder-only` mode. |

The local `build.json` records for IntelCommpage, repairs and binding name the pinned Patcher commit and `dirty: false`; the binding record pins the reference BootKC and ABI header. The repairs record embeds an early VM capture, whose JSON hash is `2aa12ab01b2d72e9a26de3e2721b1401357942c62665dc4fd07d6b2bb526e6f3`. These hashes describe the *initial image*, not every later physical snapshot.

## Rebuild from matching local inputs

The [pinned HAO kernel-fixes guide](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/README.md) defines the full CLI. In a checkout of that exact commit, substitute your verified 26B131 kernel, *your* staged BootKC, the matching x86_64 shared cache and Apple `25G342` KDK donor paths. These path labels are placeholders, not files included here.

```sh
python3 -I tools/kernel-fixes/kernel-fixes kdk-donors KDK_MOUNT DONORS --build 25G342
python3.14 -I tools/kernel-fixes/kernel-fixes complete-profile \
  --profile tools/kernel-fixes/profiles/26B131 --kernel KERNEL \
  --boot-kc BOOT_KC --dyld-cache X86_CACHE \
  --donor-sandbox SANDBOX --donor-iosurface IOSURFACE --out NEW_PROFILE
python3 -I tools/kernel-fixes/kernel-fixes commpage-kext \
  --kernel KERNEL --boot-kc BOOT_KC --dyld-cache X86_CACHE \
  --profile NEW_PROFILE --donor-amfi AMFI --donor-sandbox SANDBOX \
  --donor-endpoint ENDPOINT --out COMMPAGE
python3 -I tools/kernel-fixes/kernel-fixes build-repairs \
  --capture NEW_PROFILE/early-vm.json --boot-kc BOOT_KC \
  --commpage-artifact COMMPAGE --output REPAIRS
python3 -I tools/kernel-fixes/kernel-fixes repair-binding profile \
  --artifact REPAIRS --boot-kc BOOT_KC --metadata-kc BOOT_KC \
  --abi-header COMMPAGE/build/commpage_abi.hpp --output BINDING
```

The first BootKC breaks the repair-input cycle. HAO's [`repair-binding bind`](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/README.md#per-image-collection-binding) then validates and rebinds the repairs against the *final image's* BootKC. It accepts matching executable fileset members and limited prelink-metadata differences; changed code layout stops the bind. OpenCore patches, the IntelCommpage address table and HaoExec must also be stamped for that final collection. The [X299 build guide](BUILD.md) covers the other input producers, lock rows, image assembly and verification. A Z790 or other board requires its own reference collection, repair profile and final-image binding; X299 offsets and repair EFI must not be transplanted.

## Exact reproducibility boundary

The measured reference KC above came from the local [ownership probe](../sources/probe-intel-kc-owners.py) with its `build/kc-byte-probe/root` staged tree. The [rebuild script](../sources/rebuild-x299-reference-root.py) reconstructs that staging tree from the pinned 25G342 KDK, the HAO Tahoe extensions donor role and its mode manifest, and the 26B131 kernel. It omits the KDK's 209 `.dSYM` debug files and overlays the 3,699 donor regular files and one symlink. Against our historical tree, **5,333 regular files matched byte for byte**, the one symlink target and all modes matched, and the kernel and generated `SystemVersion.plist` matched byte for byte. The only exception is described below. The source-builder test wrote a new folder only; it did not build a new KC or change an installed system.

```sh
python3 sources/rebuild-x299-reference-root.py \
  --kdk-extensions /path/to/25G342-KDK/System/Library/Extensions \
  --donor-extensions /path/to/tahoe_extensions_donors/payload/extensions/System/Library/Extensions \
  --donor-manifest /path/to/tahoe_extensions_donors/manifest.json \
  --kernel /path/to/26B131/kernel \
  --output /path/to/new/reference-root
```

The remaining `AMDRadeonX5400HWLibs` executable has the same size as the KDK copy but 14 different bytes in its Mach-O `__DATA,__data` section. Its alteration and purpose have not been attributed to a source operation. The collection probe lists this kext in the **SystemKC only**, not the reference BootKC used for the repair addresses. These are kernel-extension inputs, unrelated to the Control Center app and its later fix. A secondary comparison to the currently mounted Tahoe-beta 25G422 volume is in the [fingerprint JSON](../evidence/kernel-repair-chain-26B131.json); 25G422 is not the pinned donor.

The probe and root-builder sources are public, but the early VM capture and generated Apple-derived binaries are not repository assets. The [upstream development bootstrap set](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/pipeline/sets/dev-golden-bootstrap.txt) illustrates an alternate source route for an MBP9,2; it did **not** produce the measured X299 reference hash. The reconstructed root has not yet been run through a second independent BootKC link. The 14-byte SystemKC-only exception and byte-for-byte reconstruction of the entire later physical System/Data installation remain open. Generate and record your own hashes instead of forcing local variants into canonical pins.
