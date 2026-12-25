# First boot on X299

**For the tested LG 34WK95U-W (macOS display name: LG HDR 5K) / Radeon VII:** apply the
[native EDID/HDR configuration](DECEMBER-25-NATIVE-HDR.md) to the private EFI
before its final validation/registration. The old LGUltraWide override is
disabled for this monitor. This is separate from the language chooser and
first-setup storage preflight below; RadeonBoost can remain original.

Use a confirmed local test image on a dedicated drive whose contents may be replaced. Match the physical model, serial and current partitions before imaging. Verify the source hash and the full written image prefix before adjusting the backup GPT. Verify the two GPT tables, then the APFS volume group and ESP, keeping the matched target identity throughout. If resizing APFS, check the group and both GPT copies again. For this experiment the owner reserved a Samsung 970 PRO. A separate Tahoe drive and its Broadcom production EFI are the rollback path.

Before the first setup boot, check the private OpenCore config: `prev-lang:kbd`
must be absent from `NVRAM/Add` and present once in `NVRAM/Delete` under Apple's
`7C436110-AB2A-4BBB-A880-FE41995C9F82` GUID. The published X299 template and
experimental.4 EFI candidate already have this setting. For the first setup
boot, temporarily disconnect other Windows/Linux drives where possible and
any additional drive with FAT16, FAT32 or exFAT **data** volumes. The initial
X299 setup waited while an extra exFAT data volume was present; it reached
Finder after the other drives were
isolated. Leave the Golden Gate target and its FAT EFI connected. APFS/HFS+
data drives may remain. Reconnect the other drives after setup. This changes
neither the image nor the data on those drives; the later
[filesystem work](DECEMBER-9-FILESYSTEMS.md) is a separate post-boot step.

1. Select the test drive’s UEFI entry from the ASUS one-time boot menu. Select Golden Gate in OpenCore and connect the display directly to Radeon VII.
2. Complete local setup. At FileVault choose **Later**, then continue without FileVault. Stop at that dialog if your build offers no opt-out.
3. At the desktop record the build and encryption state before gathering graphics results.

```sh
sw_vers
uname -r
fdesetup status
diskutil apfs list "$(diskutil info -plist /System/Volumes/Data |
  plutil -extract APFSContainerReference raw -o - -)"
system_profiler SPDisplaysDataType
```

Expect `26B131`, `FileVault is Off.`, System and Data unencrypted, and no conversion in progress. List the active monitor and the reported Radeon device. A picture of the attached physical display captures the display output.

Run the [Metal readback probe](../tools/metal-readback.swift) on Golden Gate with a compiler-built x86_64 executable. The tested compile target is x86_64 macOS 26.0 or newer.

```sh
swiftc -O -target x86_64-apple-macos26.0 tools/metal-readback.swift -o metal-readback
./metal-readback
```

The probe matches PCI `1002:66af` in IORegistry and tests a 16×16 off-screen render with 256 expected pixels and a compute dispatch with 64 expected output words. Save the complete output and note whether both comparisons passed. An account sign-in can follow through **System Settings → Sign In** once networking works. Recheck the FileVault and APFS state after signing in. [Apple sign-in steps](https://support.apple.com/en-ie/guide/mac-help/mchla99dc8da/mac)

If the new system stalls, save the visible last screen. Use the one-time firmware picker to boot back through the production Broadcom EFI and choose Tahoe. That EFI reapplies the recorded Tahoe NVRAM values. The current EFI template enables the locally supplied Lilu, AppleALC and SimpleHDA audio stack. SimpleBCM remains an opt-in third-party compatibility test. Confirm boot and Metal before evaluating audio or Wi-Fi. [EFI inputs and test steps](../efi/README.md)
