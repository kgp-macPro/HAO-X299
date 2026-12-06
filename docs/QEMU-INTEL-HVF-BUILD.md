# Building QEMU 11.1.3 for Intel Tahoe and HVF

We **built QEMU ourselves** on the Intel Tahoe host. “Official QEMU 11.1.3
source release” means the source archive published by the QEMU project, **not**
a ready-to-run Intel macOS binary. The Homebrew formula metadata we captured
on 2026-11-21 listed macOS ARM bottles but no macOS x86_64 bottle for this
version. That is why our X299 VM used a local x86_64 build. [QEMU's 11.1.3
release announcement](https://www.mail-archive.com/qemu-devel@nongnu.org/msg1239659.html)
links the source archive; the [QEMU download index](https://download.qemu.org/)
also lists it.

This guide describes the version pinned in our X299 build. Our measured host
was Intel Tahoe 26.7.3 (25G342). Tahoe 26.7.4 (25G424) and QEMU 11.1.4 are
reasonable separate experiments, but we have not validated either combination
for this assembly. Keep the 25G342 Recovery guest and donors pinned while
comparing host or QEMU versions.

## Inputs and recorded build profile

| Component | Recorded value |
| --- | --- |
| Source | `qemu-11.1.3.tar.xz`, SHA-256 `5a8289c7940dc77d3873c81a6c29ba3afe1446fc9d36e77fa1658cdbecb84b22` |
| Host and target | macOS x86_64; `x86_64-softmmu` |
| Accelerator | Apple's Hypervisor.framework (`HVF`) enabled |
| Display dependency | `pixman 0.46.4` enabled; Cocoa disabled |
| Build tools observed | Apple clang 21, Python 3.14.3, Meson 1.12.1, Ninja 1.13.2, GLib 2.84.4, pkg-config 2.5.1, `iasl` |
| Guest firmware | OVMF/EDK II files compressed in the same QEMU source archive, extracted locally |

These are observed versions, not a requirement to install every package at
exactly that version. Use a working **x86_64** Xcode command-line toolchain,
Python, Meson, Ninja, GNU Make, GLib, pixman, pkg-config and the other
dependencies identified by QEMU's configure script. QEMU's [macOS build
environment guide](https://www.qemu.org/docs/master/devel/build-environment.html)
describes obtaining dependencies through Homebrew. Check the architecture of
the resulting compiler and libraries; an ARM-only Command Line Tools install
cannot build the x86_64 HVF binary.

Our first configure attempt stopped at `Dependency "pixman-1" not found`.
Installing/building pixman 0.46.4 for x86_64 and rerunning configure produced
`pixman: YES 0.46.4` and `HVF support: YES`. A QEMU binary built without the
required display dependency is not the binary used by the published Recovery
launcher.

## Build from the pinned source archive

Run from the HAO-X299 kit root. The commands below reconstruct the recorded
target and feature selection with QEMU's own configure/Make frontend. The
precise paths of system libraries will depend on your Tahoe host.

```sh
mkdir -p vm/qemu-intel-11.1.3/bin vm/qemu-intel-11.1.3/firmware
curl -fL https://download.qemu.org/qemu-11.1.3.tar.xz \
  -o vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz
shasum -a 256 vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz
```

Continue only if the printed SHA-256 is
`5a8289c7940dc77d3873c81a6c29ba3afe1446fc9d36e77fa1658cdbecb84b22`.

```sh
tar -xJf vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz \
  -C vm/qemu-intel-11.1.3
cd vm/qemu-intel-11.1.3/qemu-11.1.3
./configure --target-list=x86_64-softmmu \
  --without-default-features --enable-hvf --enable-pixman \
  --disable-cocoa --disable-docs
make -j4
cp build/qemu-system-x86_64 ../bin/qemu-system-x86_64-display
bzip2 -dc pc-bios/edk2-x86_64-code.fd.bz2 \
  > ../firmware/edk2-x86_64-code.fd
bzip2 -dc pc-bios/edk2-i386-vars.fd.bz2 \
  > ../firmware/edk2-i386-vars.fd
```

If the host has several Python installations, give `./configure` a supported
x86_64 interpreter with `--python=/path/to/python3`. QEMU's configure script
creates its own Python build environment and invokes Meson; `make` uses Ninja
for the emulator. [QEMU build-system documentation](https://www.qemu.org/docs/master/devel/build-system.html).

The build is complete only after the final `qemu-system-x86_64` target has
linked successfully. The public `intel-recovery-console.py` expects the copied
binary at `vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display` and QEMU's
`pc-bios` directory at `vm/qemu-intel-11.1.3/qemu-11.1.3/pc-bios`.

## Check the binary and firmware

From the kit root:

```sh
file vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display
vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display --version
vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display -accel help
codesign --verify --strict vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display
codesign -d --entitlements - vm/qemu-intel-11.1.3/bin/qemu-system-x86_64-display
shasum -a 256 vm/qemu-intel-11.1.3/firmware/edk2-x86_64-code.fd \
  vm/qemu-intel-11.1.3/firmware/edk2-i386-vars.fd
```

Expect an x86_64 Mach-O executable, QEMU 11.1.3, `hvf` in the accelerator
list, a valid signature with `com.apple.security.hypervisor`, and the firmware
hashes below:

| File | Tested SHA-256 |
| --- | --- |
| `edk2-x86_64-code.fd` | `33090cc07675baa5190d9f1e84bf5176b33bcbfa9bacac522961150cdb6dbb2a` |
| `edk2-i386-vars.fd` | `5d2ac383371b408398accee7ec27c8c09ea5b74a0de0ceea6513388b15be5d1e` |

QEMU packages these OVMF images in compressed form; we did **not** compile a
separate OVMF revision. The Recovery launcher uses the code image read-only and
copies the variables image for each disposable VM run.

If `--version` reports a missing GLib or pixman library, restore the matching
x86_64 runtime dependency on the **Tahoe host** before starting the VM. If
`codesign` reports an invalid signature after copying, inspect extended
attributes on your own built binary and confirm that the hypervisor entitlement
is retained. Do not copy a VM's firmware settings or boot arguments into a
physical EFI.

Finally, boot the disposable [25G342 Recovery VM](INTEL-RECOVERY-VM.md) and
check its guest build, security-probe output and negative AMFI control. A
successful `--version` or OVMF screen by itself does not validate the guest.
