# experimental.4 EFI candidate for the physical X299

This archive is part of the [experimental.4 pre-release](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.4).

For an existing experimental.3 installation, read the
[upgrade and data-preservation guide](../../docs/UPGRADING-EXPERIMENTAL-3-TO-4.md)
before changing any disk or EFI. This archive is not an in-place upgrade.

[Download the credential-free EFI candidate](HAO-X299-0.1.0-experimental.4-EFI-candidate.tar.gz) · [SHA-256 and audit receipt](HAO-X299-0.1.0-experimental.4-EFI-candidate.json)

This is the combined EFI **candidate** for the ASUS WS X299 Sage/10G,
Core i9-7980XE, Radeon VII and HAO-built Golden Gate 27.2.1 (`26B131`).
It is a fresh file archive assembled from the pinned private test image, not
a copy or byte-patch of the raw FAT32 image. The exact combined archive has
passed static checks but **has not had a physical regression boot**. The
physical desktop and widget results in the project documentation come from
the separately tested machine EFI and System snapshot XID `493596`.

The archive contains 701 EFI files plus its own README. Its `config.plist`
uses placeholders for `SystemSerialNumber`, `MLB`, `SystemUUID` and `ROM`.
The 701-file tree and the extracted archive were both scanned for the
private values; OpenCore 1.0.5 `ocvalidate` found no configuration errors.
The archive SHA-256 is
`ea46b75f67eb90cac1650d4e38842d3fa913692cbe7c234014e8731a9cb6b573`.

The enabled configuration contains FeatureUnlock-Tahoe **1.4.0** and
SMCRadeonSensors-RadeonVII **2.5.2**, with matching comments, bundle
versions and verified binary hashes. It also enables `SMCProcessor`,
`SMCSuperIO`, SimpleHDA, SimpleBCM and RadeonBoost. WhateverGreen is
disabled. The **only** AMFI boot argument is
`amfi_get_out_of_my_way=1`; `amfi_force_policy=8` is absent. The opt-in
`-cdfxscreen` Screen Mirroring argument is present exactly once.

The included `apfs_aligned.efi` matches the driver in the physical boot
path (SHA-256 `b671a487460b26bc5db0f7f3e7149d40f0c0c53a9e42930ba9081286d178162d`).
OpenCore loads this driver; our local build notes identify it as a matched
Tahoe APFS input. The archive is not a macOS System image or installer.

The archive also contains **CryptexFixup 1.0.5** (`EFI/OC/Kexts/CryptexFixup.kext`),
enabled once in `Kernel/Add`; `boot-args` includes `-crypt_force_avx` for the
AVX2 CPU. Both bundled files match the pinned OCLP release hashes recorded in
the [X299 build guide](../../docs/BUILD.md#produce-and-register-the-x299-inputs).

Before use, set your **own** SMBIOS identity, review the X299-specific ACPI
and device properties, and regenerate the BootKC-bound patches for your
assembled image as described in the [build guide](../../docs/BUILD.md).
The System snapshot, EFI and separate Data/per-user components must be
reconciled for a full experimental.4 installation. The current [physical
progress record](../../docs/EXPERIMENTAL-4-PROGRESS.md) distinguishes those
parts and the remaining tests.

[Watch the physical demonstration](https://youtu.be/HFIE5bFnNLw) ·
[Credits and upstream components](../../docs/PROVENANCE.md)
