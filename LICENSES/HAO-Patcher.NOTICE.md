# Notices

The MIT license in [LICENSE](HAO-Patcher.LICENSE) covers the original code in this repository.
It does not relicense third-party source, Apple software, SDKs or any other input
you supply. Those keep their own terms.

## Third-party source

| Component | License | Location |
|---|---|---|
| OpenCore Legacy Patcher integration | BSD 4-Clause | [tools/oclp-integration/LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/oclp-integration/LICENSE.txt) |
| OCLP hardware support policy | BSD 4-Clause | [tools/oclp-hardware/LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/oclp-hardware/LICENSE.txt) |
| XNU `vm_shared_region.c` (Apple open source), kernel fixes | APSL 2.0 | [tools/kernel-fixes/vendor/XNU/APPLE_LICENSE](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/vendor/XNU/APPLE_LICENSE) |
| MacKernelSDK headers (Acidanthera; Apple kernel headers) | APSL 2.0 | [tools/kernel-fixes/vendor/MacKernelSDK/LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/vendor/MacKernelSDK/LICENSE.txt) |
| Lilu headers (Acidanthera) | BSD 3-Clause | [tools/kernel-fixes/vendor/Lilu/LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/vendor/Lilu/LICENSE.txt) |
| XNU headers used by kernel preparation | APSL 2.0 | [tools/kernel-foundation/licenses](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-foundation/licenses) |
| OpenCorePkg (Acidanthera), in the image's ESP and the exported `boot-efi.zip` | BSD 3-Clause | [pipeline/licenses/OpenCorePkg-LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/pipeline/licenses/OpenCorePkg-LICENSE.txt) |
| frida-gum `gumx86relocator.h` (17.25.0), shared-cache tools | wxWindows Library Licence 3.1 | [tools/shared-cache/vendor/frida-gum/COPYING](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/shared-cache/vendor/frida-gum/COPYING) |
| Swift remote-mirror headers (caab90f), shared-cache tools | Apache 2.0 with Runtime Library Exception | [tools/shared-cache/vendor/swift-remote-mirror/LICENSE.txt](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/shared-cache/vendor/swift-remote-mirror/LICENSE.txt) |
| Shared-cache toolchain headers (Apple open source) | APSL 2.0, Apache 2.0, BSD (see NOTICE) | [tools/shared-cache/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/shared-cache/NOTICE.md) |
| Rich 13.9.4 (Will McGugan), the `hao` console | MIT | [tools/hao/vendor/rich/LICENSE](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/hao/vendor/rich/LICENSE), [tools/hao/vendor/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/hao/vendor/NOTICE.md) |
| RFC 8032 section 6 Ed25519 reference code (S. Josefsson, I. Liusvaara; Copyright (c) 2017 IETF Trust and the persons identified as the document authors), the `hao` release signature check | Simplified BSD (IETF Trust Legal Provisions 4.e) | [tools/hao/src/signing.py](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/hao/src/signing.py), [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032) |
| Metal fix sources | See NOTICE | [tools/metal-fixes/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/metal-fixes/NOTICE.md) |
| Display fix sources | See NOTICE | [tools/display-fixes/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/display-fixes/NOTICE.md) |
| Audio fix sources | See NOTICE | [tools/audiomxd-fix/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/audiomxd-fix/NOTICE.md) |
| CoreSpotlight adapter sources | See NOTICE | [patches/golden-gate-corespotlight-compat/build/NOTICE.md](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/patches/golden-gate-corespotlight-compat/build/NOTICE.md) |

## Downloaded on your Mac

Fetched from their projects by `hao` while it makes the USB installer, checked against the sha256 in `release.json`,
and not redistributed by this project:

| Component | License |
|---|---|
| VirtualSMC 1.3.8 (Acidanthera), its kext in the QEMU reference EFI | BSD 3-Clause |
| Apple's HFS+ UEFI driver, as Acidanthera's OcBinaryData distributes it, in the QEMU reference EFI | Apple's terms |

This product includes software developed by Dortania and the OpenCore Legacy
Patcher contributors.

Upstream commits of the kernel-fix sources are in
[tools/kernel-fixes/vendor/provenance.json](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/tools/kernel-fixes/vendor/provenance.json). `boot-efi.zip` carries
the OpenCorePkg and OCLP license texts in `LICENSES/`.

Apple binaries, installers, disk images and generated caches are never part of this
repository. You supply them as build inputs, and the build writes its outputs to
your machine.
