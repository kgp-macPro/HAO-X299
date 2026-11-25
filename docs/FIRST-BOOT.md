# First boot on X299

Use a confirmed local test image on a dedicated drive whose contents may be replaced. Match the physical model, serial and current partitions before imaging. Verify the source hash and the full written image prefix before adjusting the backup GPT. Verify the two GPT tables, then the APFS volume group and ESP, keeping the matched target identity throughout. If resizing APFS, check the group and both GPT copies again. For this experiment the owner reserved a Samsung 970 PRO. A separate Tahoe drive and its Broadcom production EFI are the rollback path.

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

The probe matches PCI `1002:66af` in IORegistry and tests a 16×16 off-screen render with 256 expected pixels and a compute dispatch with 64 expected output words. Save the complete output and note whether both comparisons passed. An account sign-in can follow through **System Settings → Sign In** once networking works. Recheck the FileVault and APFS state after signing in. [Apple sign-in steps](https://support.apple.com/guide/mac-help/sign-in-to-your-apple-account-mchla99dc8da/mac)

If the new system stalls, save the visible last screen. Use the one-time firmware picker to boot back through the production Broadcom EFI and choose Tahoe. That EFI reapplies the recorded Tahoe NVRAM values. The current EFI template enables the locally supplied Lilu, AppleALC and SimpleHDA audio stack. SimpleBCM remains an opt-in third-party compatibility test. Confirm boot and Metal before evaluating audio or Wi-Fi. [EFI inputs and test steps](../efi/README.md)
