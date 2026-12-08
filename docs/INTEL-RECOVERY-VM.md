# Reproducing the Intel Recovery VM inputs

This is the local preparation path used for the X299 assembly, now expressed as
source and checks rather than a Recovery image or private EFI download. The VM
image, OpenCore binaries, Apple BaseSystem and generated probe binaries are not
distributed here. The documented physical build remains X299/Radeon VII;
another board such as an HP ZBook needs its own target, EFI, drivers and tested
patch reasons before the resulting image can be installed on that hardware.

## 1. Build the disposable 25G342 HAOBOOT image

Start with the exact x86_64 `BaseSystem-x86_64.dmg` extracted from the Tahoe
25G342 Recovery input. Its tested SHA-256 is
`a50b68cc5e3880a598dccc0dec09d2adc9ba00e2934acff85d8d380faf1b035b`.
You also need the pinned HAO Patcher checkout from [BUILD.md](BUILD.md), a
private and locally validated OpenCore EFI tree, and OpenCore 1.0.5
`ocvalidate`. The builder reads only `BOOTx64.efi`, `OpenCore.efi`,
`OpenRuntime.efi`, `HfsPlus.efi`, `Lilu.kext` and `VirtualSMC.kext` from that
tree; it creates a separate VM-only configuration from HAO's pinned
`qemu-reference.plist`. Do not give this VM configuration to a physical Mac.

From the kit root on an Intel Tahoe host, use paths to your own inputs:

```sh
python3.14 -B sources/prepare-intel-recovery-vm.py \
  --base-dmg /path/to/25G342/BaseSystem-x86_64.dmg \
  --efi-tree /path/to/private-validated/EFI \
  --ocvalidate /path/to/OpenCore-1.0.5/ocvalidate
```

The script refuses a different BaseSystem hash or an existing
`vm/intel-maintenance` directory. It creates a new 3 GiB file-backed GPT image,
puts the EFI on its ESP and the Recovery DMG on `HAOBOOT`, validates the VM
OpenCore configuration, records `result.json`, and detaches its virtual disk.
It does not select a physical boot disk. The resulting path matches
`sources/intel-recovery-console.py`:
`vm/intel-maintenance/Tahoe-25G342-Recovery-VM.img`. Boot and check the
Recovery guest before staging the assembly disks; image creation alone does
not prove that it works on another Intel host.

## 2. QEMU and OVMF

We compiled QEMU ourselves from the official upstream **source archive**;
there was no suitable prebuilt macOS x86_64 binary in the Homebrew formula
metadata captured for our test. The complete [Intel QEMU/HVF build guide](QEMU-INTEL-HVF-BUILD.md)
records our build profile, the pixman dependency, verification commands and
the bundled OVMF files. The source archive was available; “source release”
does not mean a prebuilt Intel application.

The measured build used the official QEMU **11.1.3** source tarball at
`https://download.qemu.org/qemu-11.1.3.tar.xz`, SHA-256
`5a8289c7940dc77d3873c81a6c29ba3afe1446fc9d36e77fa1658cdbecb84b22`.
It was compiled natively for x86_64 with Hypervisor.framework/HVF and pixman.
The build requires a working x86_64 compiler and the QEMU build dependencies;
our completed build used Meson and Ninja with pixman 0.46.4. This is the
relevant configure profile, not a claim that every optional library must match:

```sh
mkdir -p vm/qemu-intel-11.1.3/bin vm/qemu-intel-11.1.3/firmware
curl -fL https://download.qemu.org/qemu-11.1.3.tar.xz \
  -o vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz
shasum -a 256 vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz
tar -xJf vm/qemu-intel-11.1.3/qemu-11.1.3.tar.xz \
  -C vm/qemu-intel-11.1.3
cd vm/qemu-intel-11.1.3/qemu-11.1.3
./configure --target-list=x86_64-softmmu --without-default-features --enable-hvf \
  --enable-pixman --disable-cocoa --disable-docs
make -j4
cp build/qemu-system-x86_64 ../bin/qemu-system-x86_64-display
bzip2 -dc pc-bios/edk2-x86_64-code.fd.bz2 \
  > ../firmware/edk2-x86_64-code.fd
bzip2 -dc pc-bios/edk2-i386-vars.fd.bz2 \
  > ../firmware/edk2-i386-vars.fd
```

QEMU 11.1.3 already carries the EDK II/OVMF firmware files in `pc-bios` as
compressed assets, so this path did **not** separately compile OVMF. The
firmware hashes observed in our run were `33090cc07675baa5190d9f1e84bf5176b33bcbfa9bacac522961150cdb6db2a`
for `edk2-x86_64-code.fd` and `5d2ac383371b408398accee7ec27c8c09ea5b74a0de0ceea6513388b15be5d1e`
for `edk2-i386-vars.fd`. The launcher copies the variables file for each run.
Check that your QEMU binary reports x86_64 and offers HVF before using it.

QEMU 11.1.4 may be suitable, but it has not been used for the recorded X299
assembly. Rebuild and validate the VM with that version before treating it as
equivalent; update the launcher's versioned paths accordingly. The current
latest or development branch is not an interchangeable pin.

## 3. Generate the three local VM probes

The source for `probe-recovery.sh` and `amfi-probe.s` is in
`tools/intel-recovery/`. Generate the two x86_64 executables locally:

```sh
python3 tools/intel-recovery/build-probes.py
```

`amfi-valid` is an ad hoc signed program that exits successfully.
`amfi-tampered` is a copy with exactly one byte of signed code changed; the
builder requires its signature verification to fail. The shell probe records
the guest build, privileges, SIP and boot settings, then checks that the valid
program runs and the tampered program is rejected. Run them **inside the
disposable VM only**. Never use the VM's `amfi=0x80` or other VM-only boot
settings on the Tahoe host or in a physical EFI.

## 4. Host version and acceptance

The verified combination was a Tahoe 26.7.3 (25G342) Intel host, 25G342
Recovery guest and 25G342 donor inputs. `intel-recovery-console.py` does not
hard-code the host's Tahoe build, so Tahoe 26.7.4 (25G424) can be tried as the
host while keeping guest and donors pinned to 25G342. That combination has
**not** been validated by us. Confirm x86_64 QEMU/HVF, the guest's `sw_vers`
build, successful probe output, the AMFI negative control and the assembly
result before drawing conclusions. A successful X299 VM assembly alone still
does not validate an HP ZBook's physical EFI or graphics stack.

Community observation from a Z790/i5-14600K tester: the same 25G342 Recovery
guest stalled immediately after `HANDOFF TO XNU` with QEMU/HVF `-cpu host`
(one vCPU at 100%). With `-cpu Skylake-Client`, it reached the Recovery menu.
This is a host-specific diagnostic, not a completed X299 assembly or a
validated Z790 installation.
The launcher defaults to `host`; for a fresh VM run, it accepts
`--cpu-model Skylake-Client`. Keep the guest image and donor build unchanged
when comparing CPU models, and record the selected model with the probe result.

```sh
python3.14 -B sources/intel-recovery-console.py normal --cpu-model Skylake-Client
```
