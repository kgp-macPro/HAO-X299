# Intel-only build for 26B131

For the **separate experimental Iris Xe 8086:9a49 port**, use the
[central Graphics Stacks build/trial guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/IRIS-XE-9A49-BUILD.md).
It derives an owner-specific trial EFI/assembly; this X299 board recipe is
not a Surface recipe. Physical Xe qualification remains open.

**Intel GPU build reproducibility:** the companion [Xcode/SDK selection,
stock staging-permission and Kaby hash-recovery guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md)
now provides explicit toolchain/signing checks, read-only per-file comparisons,
guarded mode corrections, recovery of the exactly reproduced 18-path signing
reservation variant, and a GPU-role/final-full-sync resume route. All recovery
uses new offline copies and leaves existing reference hashes unchanged.
The GPU/scoped RenderBox signing mismatch was recovered locally; Mike's
Tahoe `25G5511c` completion report now confirms all four offline stages with
unchanged final role/Full-Sync hashes. New-image/KC compatibility and physical
ZBook testing remain pending. No target EFI or hardware success is inferred. Use that
GPU-specific route when adapting the workflow; this guide remains the X299
board recipe.

The [public ZBook UHD 630 continuation](ZBOOK-UHD630-BUILD.md) now includes
both source helpers locally, GPU-role registration and the complete native
scoped RenderBox/Full-Sync trial. It now selects the reviewed original X299
assembly that supplied Mike's working image, with the UHD 630 role and working
ZBook EFI retained. The unused custom target's `provided` EFI base is unsupported.
The X299-origin image assembled and was transferred, but the first ZBook
boot failed before Welcome. The current guide corrects the post-KDK Intel
files/compiler before KCs and checks the selected image snapshot before any
future transfer. Mike's existing image uses a narrow repair, without a rebuild
or working-EFI change; its repaired hardware boot remains open.

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](DECEMBER-25-NATIVE-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

**December 24 current graphics step:** the [flicker-free Radeon VII full-sync
record and installation route](DECEMBER-24-FLICKER-FREE-METAL.md) follows
the verified GPU/MPSGraph/scoped RenderBox base. It links the exact-input
builder and native snapshot checks for new and existing installations.
The earlier ring-only trial remains historical; its residual-flicker result
is superseded for the newly tested Radeon VII output.

**This guide builds the initial X299 image.** Start with [the build-path map](BUILD-PATHS.md)
to choose between that image, an individual later fix and the current
physical installation. The latter is not yet a verified single rebuild.
The current Radeon VII full-sync stage is part of the ordered
[post-boot sequence below](#final-radeon-vii-full-synchronization-fresh-builds-and-existing-systems);
it is not embedded in the initial image or a substitute for its BootKC/EFI build.

**First physical setup boot:** before starting the completed image, follow
the [first-boot preflight](FIRST-BOOT.md): check the *installed* OpenCore EFI
for `prev-lang:kbd` absent from `NVRAM/Add` and present once in
`NVRAM/Delete`; temporarily disconnect other Windows/Linux drives and
additional FAT16/FAT32/exFAT **data** volumes. Keep the target and its FAT
EFI connected. This is separate from build, BootKC and GPU verification.

For a new Z790 build, begin with the separate [downloads, prerequisites and
AI-assisted preparation](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/START-HERE.md).
It distinguishes a new machine's hardware review from the recorded ASUS recipe.

For dogansan's ASUS Z790 Dark Hero and RX 6800 XT, use the separate
[HAO / Navi 21 installation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md)
and [post-boot plan](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/POST-BOOT.md).
That physical build has reached the Golden Gate desktop with RX 6800 XT
DisplayPort output; its separate [RenderBox and icon-cache stages](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/RENDERBOX-TRIAL.md)
subsequently restored icons, menu bar graphics and Liquid Glass in dogansan's
physical report. Its board EFI, GPU overlay and transfer checks complement
the X299/Radeon VII procedure here; the two machine recipes are not
interchangeable. See the [reported result and limits](GRAPHICS-STACKS.md).

Already using experimental.3 with files or accounts to preserve? Start with
[Moving from experimental.3 toward experimental.4](UPGRADING-EXPERIMENTAL-3-TO-4.md).
The present .4 pre-release is not an in-place upgrade installer.

| Input | Tested pin |
| --- | --- |
| HAO Patcher | `b3367205d7244fb4289a186cb487fea3f3a40235` |
| HAO Runtime | `5a7d3fc49758f1555042a5a6f0fb6523a56b124b` |
| Golden Gate target | macOS `27.2.1`, `26B131`, Darwin `27.2.0` |
| Intel Tahoe host, recovery and donors | macOS `26.7.3`, `25G342` |
| Donor KDK | Matching Apple `25G342` KDK |
| QEMU | Locally built from [11.1.3 source](QEMU-INTEL-HVF-BUILD.md) for x86_64 with Apple's Hypervisor.framework and bundled OVMF |
| OpenCore | `1.0.5` |

These pins reproduce the **initial assembly recipe**. The later physical Freeform, AirDrop and Apple Watch corrections form a separate [ordered HAO Runtime source chain](../patches/README.md) against the audited December 3 runtime. The [December 12 upstream comparison](UPSTREAM-PR-READINESS-20261212.md) explains why that chain must be rebuilt and retested before it can become a current HAO pull request. Do not silently substitute the later source for the initial pin or treat the original assembly command as a recipe for the entire current installation.

## Set up the source

> [!IMPORTANT]
> **Pin the Runtime before running `make -j8`.** This initial `26B131` recipe
> requires HAO Runtime **`5a7d3fc49758f1555042a5a6f0fb6523a56b124b`**.
> `git clone` selects the repository's default branch. Opening a README URL
> at this commit does not select that commit in your local checkout.
> Run the explicit Runtime `fetch` and `checkout --detach` commands below,
> then verify `git rev-parse HEAD` before compiling. Patcher and Runtime are
> separate repositories with different pins.

Use this kit as the working directory. Keep the upstream pins separate from the patched build tree. The following commands clone both sources, verify the patch and print the X299 recipe and input plan. They require Git and Python 3.14.

```sh
kit="$(pwd -P)"
mkdir -p upstream build tmp
git clone https://github.com/lythka/hao-patcher.git upstream/hao-patcher
git -C upstream/hao-patcher fetch origin b3367205d7244fb4289a186cb487fea3f3a40235
git -C upstream/hao-patcher checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
git clone https://github.com/lythka/hao-runtime.git upstream/hao-runtime
git -C upstream/hao-runtime fetch origin 5a7d3fc49758f1555042a5a6f0fb6523a56b124b
git -C upstream/hao-runtime checkout --detach 5a7d3fc49758f1555042a5a6f0fb6523a56b124b
git -C upstream/hao-runtime rev-parse HEAD
git clone --no-hardlinks upstream/hao-patcher build/intel-stage-source
git -C build/intel-stage-source checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
git -C build/intel-stage-source apply --check "$kit/patches/0001-hao-patcher-x299-local.patch"
git -C build/intel-stage-source apply "$kit/patches/0001-hao-patcher-x299-local.patch"
(
  cd build/intel-stage-source
  python3.14 -I pipeline/patches.py plan pipeline/sets/x299.txt pipeline/targets/x299.json 26B131/25G342 \
    --locks pipeline/inputs/golden/26B131:pipeline/inputs/25G342:pipeline/inputs/common
)
```

Both historical pins are still available on GitHub, but a fresh clone of the current default branch no longer includes either commit. On 17 December 2026, we reproduced the resulting `fatal: unable to read tree` error for both repositories and verified that fetching each commit by its full hash before checkout resolves it. The two explicit `fetch` commands above are therefore required for a fresh clone; they do not change a system installation or EFI.

### Existing X299 source trees: language reason metadata

The current source patch explains the known `prev-lang:kbd` entry in
`NVRAM/Delete`. Earlier patched trees retained only the old `NVRAM/Add`
reason and could fail hao-opencore's config-reasons check despite the
intentional language fix. **Keep the language fix and the validator enabled.**
For an earlier source tree, before staging a future build, run from this kit:

```sh
python3.14 -I -B tools/zbook/fix_language_reason.py \
  --target build/intel-stage-source/pipeline/targets/x299.json --apply
```

Only one source JSON reason is added; no EFI, runtime, GPU role or image is
modified. Current fresh source preparation already includes it. **A completed
successful image, including Mike's December 28 X299-origin UHD 630 build,
does not need restaging or rebuilding for this metadata correction.**
[Assembly review](../evidence/zbook-x299-assembly-20261228.json).

### Check the Runtime pin before compiling

For a manual Runtime build, run this block **from the X299 kit root** after
the source setup above. It stops before `make` if the commit differs or
tracked source files have local changes. It preserves any existing `build`
directory as a dated backup so objects from another revision are not reused.
The subshell keeps your Terminal's working directory unchanged.

```sh
(
  set -e
  cd upstream/hao-runtime
  runtime_pin=5a7d3fc49758f1555042a5a6f0fb6523a56b124b

  if [ "$(git rev-parse HEAD)" != "$runtime_pin" ]; then
    echo "STOP: wrong Runtime commit; complete the fetch/checkout steps above."
    exit 1
  fi
  if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "STOP: local tracked Runtime changes; preserve and inspect them before building."
    exit 1
  fi

  if [ -e build ] || [ -L build ]; then
    runtime_backup="build-before-pin-$(date +%Y%m%d-%H%M%S)-$$"
    test ! -e "$runtime_backup"
    test ! -L "$runtime_backup"
    mv build "$runtime_backup"
  fi

  git rev-parse HEAD
  make -j8
)
```

An undeclared `O_CLOFORK` error in `src/spawn_pref.c` is a reason to check
the source revision first: that file is absent from the pinned `5a7d3fc...`
tree. The initial recipe's pin remains unchanged. Later Runtime source
patches use their separately documented base and validation chain.

The [pinned HAO build guide](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/building.md) describes the upstream maintainers' VM flow. Use its [input manifest and producers](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/inputs.md) to acquire the inputs for this Intel flow. Obtain the matching KDK from Apple Developer and verify its build identity. The retained `Kernel_Debug_Kit_26.7.3_build_25G342.dmg` has SHA-256 `219f27c7e039b6ab3426496e0d5852d55a31d00b3d3984d855cba04377c5dba0`. Use `tools/tahoe-donors` for the donor roles. The Tahoe installer used here has SHA-256 `3d9551b7a18c1fa2f86e7002a132ec3db34d7915fa842cb1e890480b51be4ef3`.

The retained OpenCore 1.0.5 archives also have exact pins: `OpenCore-1.0.5-RELEASE.zip` is `2608743afe81001114a85b6fba6555edbc43813b82538e1f70220aeb0662d8be`, `OpenCore-1.0.5-DEBUG.zip` is `db0720000455502b34ad5a0fc53114f7cd6d388bc6af7636e8a530276a6bf0a1`, and the local `ocvalidate` binary is `cf4e2fa53fee10f57a5bf8437b9b1f88ef0eb11f7604a44f54307ef6e8fe1d1b`. Verify the archive and validator actually used; the release and debug packages serve different roles in this kit.

## Produce and register the X299 inputs

1. Extract local Tahoe native, extensions, boot, DriverKit and Recovery donor roles. Register the matching x86_64 BaseSystem, KDK and rebuilt local KernelCollectionBuilder. The Tahoe extensions role includes the Vega 20 overlay. Build its userspace files using the Tahoe cache and preserve their paths and hashes. [Vega providers and collection fingerprints](../evidence/collection-binding.json)
2. Build the HAO Runtime bootstrap on Intel, its two mandatory platform stubs, and the complete stub and trust scans. Use a private APFS work volume with ownership enabled and parent permissions that satisfy the Runtime producer. Preserve the local payload manifest and use its actual SHA-256. The tested lock hash is `7ebd3912bf1ab7be68dd0277ddfceb21f794986425e71a65e14264085e1ef7df`. The payload contained 2,905 files and 963 verified stub identities. The canonical asset returned HTTP 404 during the build. The experiment used its own variant without the external interface units, prebuilt ABI thunks or Swift async provider. AOT cache generation was outside the tested assembly. Apps that need those components remain unverified.
3. Build HAO's CodeID carrier, display state, WindowServer and CoreSpotlight adapters with the local Intel SDK. Build the HAO CoreWiFi compatibility input through the pinned recipe. Wi-Fi device support is a separate test. Register local output hashes in the X299 lock rows. [Observed input variants](../evidence/input-variants.json)
4. Build the private board EFI with the files in the [EFI dependency list](../evidence/efi-template-dependencies.json). Use the [configuration template](../efi/README.md) and fill in your local values in the private copy. Place the completed tree in `efi/test/EFI`. Register it from the repository root with:

   For the X299 OS cryptex path, include the pinned **CryptexFixup 1.0.5** bundle in `EFI/OC/Kexts`, enable its `Kernel/Add` entry, and include `-crypt_force_avx` in `boot-args` on the AVX2 i9-7980XE. The pinned OCLP payload has SHA-256 `e386c05d7b41fefe2c9f9c6da2042ad1c95561adc1439b7f1c8a6ea0f987dc37` for `Contents/Info.plist` and `7d746c6a07f3afdd53235d7a7d5bb3a1f2ed94e8dd99eeeabb0e54c04e8444f7` for its executable. Check all three before registration: `ocvalidate` checks the config schema but cannot prove that the configured kext file exists or that the activation argument is present. The [experimental.4 EFI candidate](../efi/experimental4/README.md) includes the enabled bundle and argument; it is a credential-free template, not a physical boot regression result.

   **Current LG HDR step:** for the tested LG 34WK95U-W (macOS display name: LG HDR 5K) / Radeon VII, follow
   [native EDID and HDR setup](DECEMBER-25-NATIVE-HDR.md#fresh-x299-build-apply-before-efi-registration)
   in this completed private `efi/test/EFI` **before the registration command
   below**. Set only `Kernel/Add[LGUltraWide.kext]/Enabled = false`, validate
   with the matching OpenCore tool and then register/hash the final tree.
   Keep original RadeonBoost if using the tested optional configuration.
   This is an EFI display correction, not a new System snapshot; other
   monitors need their own EDID assessment.

   ```sh
   python3.14 -B sources/configure-intel-x299-kit.py efi/test \
     --ocvalidate cache/OpenCore-1.0.5/ocvalidate
   ```

The X299 patch records the hashes and lock layout of the measured build. Point each local row at your actual output and hash it with HAO's lock rules before staging. The supplied [input registrar](../sources/register-intel-x299-inputs.py) regenerates the donor, shim and runtime rows for the layout below. Rebuild the Tahoe KernelCollectionBuilder and firmlink tool using the pinned HAO producers and update their lock rows to match your files. Required source trees, including the patched Patcher and local EFI directories, are laid out relative to this kit.

### Check the three staging-support inputs

The registrar above handles the X299 donor, helper and repair variants; it does
**not** register three separate rows that HAO's `golden-first` staging also
requires. Before running `golden-run`, check all three in the patched
`build/intel-stage-source` checkout:

| HAO row | Initial X299 build | Source |
| --- | --- | --- |
| `kdk` | `219f27c7e039b6ab3426496e0d5852d55a31d00b3d3984d855cba04377c5dba0` | Apple `Kernel_Debug_Kit_26.7.3_build_25G342.dmg`, registered at `store/inputs/kdk-25G342/` |
| `fl` | `8c40ed1edb2d7adc5ecd3d23f25e1696100ae90b90f27cf78157aca5fd3277fd` | Local Xcode 26.5 build from the pinned HAO `pipeline/unpack/pristine-tools/fl.c` and `ent.plist`, registered at `store/artifacts/fl-x299-xcode26.5/fl` |
| `psp_2.0.5` | `1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3` | [Dortania PatcherSupportPkg 2.0.5 Universal-Binaries.dmg](https://github.com/dortania/PatcherSupportPkg/releases/download/2.0.5/Universal-Binaries.dmg), registered at `store/inputs/psp-2.0.5/` |

The `fl` pin is a measured **local variant**; upstream HAO's canonical release
row is `b4fb876f0d60f5f63c274fa9115be1196575b0f5f1037fa94b23f53ca8f7140e`.
The [X299 source patch](../patches/0001-hao-patcher-x299-local.patch)
records both hashes and the local store path. HAO's `build-fl` producer writes
the binary and a `build.json` source/toolchain record to a **new** output
directory. A different toolchain can produce a different binary; record and
review its real hash rather than assigning the measured X299 hash to it.
For a fresh X299 build on the Intel Tahoe host, use the patched HAO checkout
and a new output directory, then check the resulting binary and its HAO row
before staging:

```sh
(
  cd build/intel-stage-source
  python3.14 -I pipeline/unpack/pristine-tools/build-fl store/artifacts/fl-x299-xcode26.5
  shasum -a 256 store/artifacts/fl-x299-xcode26.5/fl
  python3.14 -I pipeline/lock.py path pipeline/inputs/common fl
)
```

The recorded X299 binary hash is `8c40ed1edb2d7adc5ecd3d23f25e1696100ae90b90f27cf78157aca5fd3277fd`.
If the producer reports another hash, stop and inspect its `build.json` and
toolchain; the local lock row must describe the actual, reviewed artifact.

```sh
(
  cd build/intel-stage-source
  python3.14 -I pipeline/lock.py path pipeline/inputs/25G342 kdk
  python3.14 -I pipeline/lock.py path pipeline/inputs/common fl
  python3.14 -I pipeline/lock.py path pipeline/inputs/common psp_2.0.5
)
```

Each `lock.py path` call verifies the file against its active row and stops
if it is absent or mismatched. These are **three additional staging checks**,
not replacements for the image's donor, OpenCore, EFI and kernel-repair checks.
For a **folder** row, also point the active lock at a real directory root:
HAO's `lock.py stage` uses macOS `cp -Rpc`, which preserves a root directory
symlink as a link and then rejects the copied link as “not a folder.” The
measured X299 `codeid_carrier` row in the source patch points directly at
its real output directory. This path-type rule applies to any locally
reconstructed donor or helper folder, even when its row hash passes.

**Protected Runtime inputs.** The pinned HAO `pipeline/make-on-mac` mounts the Golden Gate System image with ownership enabled and copies root-owned, setuid executables such as `usr/libexec/security_authtrampoline` into its temporary root view. Running that completion stage as an ordinary user can stop with `PermissionError`; run **HAO's `make-on-mac` stage through `sudo` from that user's Tahoe Terminal**. HAO then hands the verified working files to the invoking user and runs `tools/hao-runtime-on-mac` without root privileges, as its source requires. After an interrupted root-view copy, use a fresh `--work` directory for the retry so HAO does not reuse an incomplete view. Verify the completed payload manifest and row hash before registration. This requirement concerns source-image preparation on the Tahoe host, not the physical X299 EFI or System snapshot.

### The missing HAO Runtime release asset

HAO Patcher's pinned Runtime archive was unavailable during the initial X299 build; the release URL returned HTTP 404. We built a local Runtime from the pinned `hao-runtime` source and recorded its actual output instead of labeling it as HAO's canonical release asset.

On 16 December, we made a [public archive of the retained X299 variant](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/f4ad164d9cd7bdc21852b8bda6714e7773c63b4c/ports/z790-navi21/firstboot/assets/hao-runtime-26B131-5a7d3fc49758-public.tar.gz). This archive was published **after** the original X299 assembly; it is a reproducibility handoff of the retained output, not a file the November build downloaded. All 1,942 archived payload files byte-match the retained X299 payload. It contains HAO-owned binaries, generators and zeroed stub skeletons. The completed Apple-derived stubs and modified `dyld` are generated locally from the exact 26B131 System image, Rosetta x86_64 cache and OS/App cryptexes and are not in the archive. Its `GENERATE.md` describes those inputs and checks.

| Check | Initial X299 variant | HAO canonical pin |
| --- | --- | --- |
| Public source archive SHA-256 | `1f3b080664321981ed176d18ccdd152e3687c46943e0e127a2686c8d5d801935` | `a036e33c0d37abaf4a1f1afc8e07af46940cb8f0eb4a074022b54c7457153a3b` |
| Full payload manifest SHA-256 | `2df3305851df959fead720161053a57571dab529a1b8d3efa894724eb3683972` | `19efe61f1212314cfad0f4cc5b32a2b605d7ec4e7903791f5c9035c0535e51ee` |
| Complete `hao_runtime` input row | `7ebd3912bf1ab7be68dd0277ddfceb21f794986425e71a65e14264085e1ef7df` | `a9fff2dada2fde376028c86a11c66a406fa1fa42aafda5bc1e2b900e40896bdc` |
| Source-built `codeid_carrier` input row | `09790685b69650f494ab82c3b7d610b00354a121ac722e26a62ff71d31abe48e` | `16120d970182b199587ceb963fe718d907eca038826126097e18a30db7e7cb7d` |

From the X299 kit root, fetch and verify the immutable public archive. The expected archive hash is in the table above:

```sh
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git upstream/HAO-Graphics-Stacks
git -C upstream/HAO-Graphics-Stacks checkout --detach f4ad164d9cd7bdc21852b8bda6714e7773c63b4c
shasum -a 256 upstream/HAO-Graphics-Stacks/ports/z790-navi21/firstboot/assets/hao-runtime-26B131-5a7d3fc49758-public.tar.gz
```

The [exact variant ledger and guarded Tahoe-host producer](https://github.com/kgp-macPro/HAO-Graphics-Stacks/tree/b11b15e/ports/z790-navi21/firstboot) record the source hashes, archive inspection, local completion, HAO lock changes and output checks. That producer is **Z790-specific** and must not be run as an X299 installation command. For X299, complete the Runtime using HAO's pinned `tools/hao-runtime-on-mac` against the locally verified Apple images, then verify the retained full payload manifest and HAO row before registration. The CodeID carrier is built from the clean pinned Runtime source using `patches/golden-gate-userspace/src/codeid/make`; its retained `build.json` records the five source hashes and object hashes. The local X299 registrar above records the resulting hashes in the X299 lock rows. The X299 payload had 2,905 files, 963 embedded programs and 961 stub identities; it omitted the external interface units, prebuilt ABI thunks, Swift async provider and AOT. The later Control Center work supplied a separate, matching interface/thunk set; this original archive alone does not reproduce that later physical state.

**Runtime row permissions.** HAO's folder-row hash includes path names, file bytes, symlink targets **and permission bits**; the Runtime payload's own 2,905-file check does not check those bits. The [full initial X299 Runtime row ledger](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/firstboot/runtime-row-lines.txt) publishes the exact 2,923 HAO hash-input lines, excluding only post-boot AOT. The ledger itself hashes to the measured `7ebd3912...` row. In a local reconstruction, the public archive plus the retained Apple-derived outputs had identical paths and bytes, but 26 extracted entries had different permissions. Correcting only those modes reproduced the measured row hash exactly. The [guarded reconciler](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/firstboot/reconcile_runtime_and_native.py) checks all entries before changing modes on a separate Tahoe-host build. It is a Z790 handoff helper, not a command to run against the physical X299 installation.

The public handoff closes the **missing archive and provenance gap** for the initial Runtime variant. A complete fresh-machine X299 rebuild of the Runtime, Apple donor roles and later physical snapshot chain remains unverified; the published initial assembly recipe must not be described as a byte-for-byte reconstruction of the current installed system.

There is already public evidence that this guide helps on **other hardware**: [litemint09's HP ProDesk report](https://www.insanelymac.com/forum/topic/363527-macos-27-via-hao-patcher-on-hp-prodesk-400-g3-mini/) explicitly credits HAO-X299 for the generic VM profile, Golden Gate image and SSD installation. He reports first trying the approach on a Broadwell HD 5500 laptop before the HD 630 ProDesk; see his [HD 5500 walkthrough](https://github.com/Litemint09/HowTo-Hao-Patcher). Those community results support reuse of the workflow, while leaving the exact X299 Runtime, donor and later snapshot reproduction boundary above intact.

**Native donor hash clarification.** Our measured `tahoe_native_donors` row is
`17d2cd6e385d9b4bd887f58a2d5ba6e2adf3e7773034bd8c308d1fce477576a7`.
The upstream canonical row is
`b29646a7bd3ece9ae72213911848a7012f5eae72fa7e05b1c3454c74619b547b`.
The [variant ledger](../evidence/input-variants.json) records these as different;
the local lock deliberately names the local value. Do not replace one with the
other unless your actual tree verifies against that row. Both inventories can
contain CoreWiFi and still hash differently. HAO's folder-row hash covers
relative paths, file bytes, permission bits and symlink targets; the native
row excludes `build.json` but includes its other recorded files, such as
`manifest.json`. Ownership, timestamps and extended attributes are not hashed
directly, though metadata recorded *inside* a JSON file changes that file's
bytes. A matching filename list alone cannot identify the cause of a mismatch.
Compare file checksums, modes, symlinks and generated manifests before
attributing it to metadata. The donor recipe should produce no Finder
`.DS_Store`; if Finder adds one inside a registered donor tree later, HAO's
folder-row hash includes it. Removing only that file can restore the original
hash if no other entry changed. It cannot establish that the separate X299
native-donor variant equals the upstream canonical row.

| Local path | Contents |
| --- | --- |
| `build/intel-x299-donor-roles/` | `native`, `extensions`, `boot`, `driverkit`, `recovery` from Tahoe `25G342` |
| `build/vega20-overlay-25G342/` | `manifest.json` and `root/System/Library/Extensions/` with the [expected Vega bundle roles](../evidence/vega20-overlay-sha256.json) |
| `build/intel-local-shims/artifacts/` | Locally compiled CodeID, display-state, WindowServer and CoreSpotlight artifacts |
| `build/intel-commpage-x299/build/commpage_abi.hpp` | IntelCommpage ABI header from the HAO producer |
| `build/intel-kernel-repairs-x299/`, `build/intel-kernel-binding-x299/` | Locally compiled repair EFI and kernel binding |
| `build/intel-runtime-full-x299/` | Complete local Runtime variant with `payload-manifest.json` |
| `build/intel-x299-corewifi/artifacts/` | A single built `corewifi_compat.dylib` from the patched recipe |
| `build/intel-runtime-full-work/runtime-exit` | Runtime producer exit status, `0` for success |
| `cache/OpenCore-1.0.5/ocvalidate`, `downloads/OpenCore-1.0.5-DEBUG.zip` | OpenCore 1.0.5 validator and debug package, supplied locally |

The paths and producer identities in the [variant ledger](../evidence/input-variants.json) and [source patch](../patches/0001-hao-patcher-x299-local.patch) describe the observed layout. Use the [pinned Runtime build guide](https://github.com/lythka/hao-runtime/blob/5a7d3fc49758f1555042a5a6f0fb6523a56b124b/README.md) for the runtime, launcher, generator, stubs and payload build. Source preparation and output verification are supported by this kit. An independent full rebuild of the local Runtime variant and every donor on a fresh machine remains unverified.

**Before following the upstream README's `git clone` / `make` example, complete
our [Runtime pin check](#check-the-runtime-pin-before-compiling).** Its
commit-specific URL does not pin a local clone. Keep the Runtime source at
the required revision throughout this initial-image procedure.

### Bootstrap collection and repair inputs

The [measured X299 kernel-repair chain](KERNEL-REPAIRS-26B131.md) records the
reference BootKC, completed profile, IntelCommpage, repair EFI, binding and
initial-image checksums, with the HAO producer commands and the remaining
intermediate-tree reproduction gap.

The first BootKC is a bootstrap input, not a bootable result. The pinned HAO Patcher has an **alternate** [development bootstrap set](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/pipeline/sets/dev-golden-bootstrap.txt) and [assembly](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/pipeline/assemblies/dev-26B131-bootstrap.json) that link a collection before the kernel repairs exist and retain it as `guest-output/guest/BootKernelExtensions.kc`. This breaks the input cycle for HAO's `build-repairs` and `commpage-kext` producers; their output and the repair binding must match that collection and its IntelCommpage ABI. The upstream example targets `mbp92` and did not produce the measured X299 reference collection. It is not an X299 EFI recipe. Produce the bootstrap collection and matching repair inputs for your own target, then rebind the OpenCore patches and IntelCommpage address table and stamp HaoExec against the **final** BootKC after assembly. Do not copy offsets or repair binaries from a different collection.

### Recovery image and target scope

The `HAOBOOT` image is an input to this X299 VM experiment. The [Recovery launcher](../sources/intel-recovery-console.py) clones a locally supplied `vm/intel-maintenance/Tahoe-25G342-Recovery-VM.img`; the [media tool](../sources/prepare-intel-assembly-media.py) creates only the separate kit and work disks. [Reproducing the Intel Recovery VM inputs](INTEL-RECOVERY-VM.md) now documents the local image builder, the QEMU/HVF and bundled OVMF setup, and the three VM security probes. The repository does not distribute Apple's Recovery image, OpenCore binaries, private EFI values or generated probe executables. For HAO's supported release profiles, the pinned [upstream installer workflow](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/commands.md#hao-create-installer) writes OpenCore and Tahoe Recovery to `HAOBOOT`. That workflow requires the maintainer's prelinked collections from a prior builder-VM run, as explained in the [upstream build guide](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/building.md). It is not a substitute for validating the Intel Recovery guest used here.

The [X299 source patch](../patches/0001-hao-patcher-x299-local.patch) deliberately requires `MacPro7,1` and a checked X299 reference EFI whose `SystemProductName` matches the target. That guard belongs to this board-specific recipe, not to HAO in general. For another board or GPU, prepare and validate its own target, hardware inputs, EFI and per-entry reasons; the [sanitised X299 EFI template](../efi/README.md) is not a drop-in Z790 configuration. `UNTRACED` in the X299 reason ledger marks an inherited entry still awaiting verification, not proof that the entry is safe or necessary on another machine.

For other discrete AMD GPUs, the separate [HAO Graphics Stacks support library](GRAPHICS-STACKS.md) lists source and Apple-donor starting points. Its candidate entries do not replace this X299 recipe or establish that a different GPU boots Golden Gate. The Radeon VII package supplies HAO helper source and binaries, not the complete Apple-derived driver overlay.

For an **alternative AMD card or Intel HD/UHD target**, use the
following fresh-image route only when a new or changed GPU base is needed.
For an **existing Intel HAO installation**, begin with the
[central continuation guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-EXISTING-HAO.md);
an already matching accelerated base does not require another image build.
The detailed inventory and userspace-update procedure remain in Graphics Stacks.

For a new target-specific image, use the
[graphics fresh-build and snapshot map](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
at this point in the assembly: build and verify that GPU family's HAO
`extensions` role from its pinned Tahoe donor, register it in a *new*
target-specific image before the final KDK merge and collection link, then
inspect the final kexts, PCI personalities and BootKC before generating
image-specific EFI repairs. Only after a physical accelerated boot can its
scoped RenderBox and final Full-Sync userspace updates be evaluated. The X299's
i9-7980XE has no Intel iGPU, and this Radeon VII profile cannot serve as
an Intel GPU EFI or physical acceleration test. The family guides identify
the available offline roles and the still-open board integration checks.

### Preserve GPU precedence across the final KDK merge

A prebuilt GPU role passing its checks is not proof that its signed files
survive the KDK merge. The [GPU assembly-order comparison](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/GPU-ASSEMBLY-ORDER.md)
records the X299, Z790 and ZBook paths. The current X299 source patch includes
the self-contained Kaby post-KDK/pre-KC finalizer: it restores only a declared
Kaby role and finalizes its Intel compiler/LLVM variant. It performs **no AMD
change** on the Radeon VII recipe. Existing role/reference hashes stay fixed.

For an older X299 source tree used for a **future** image, before staging:

```sh
python3.14 -I -B tools/zbook/fix_kdk_gpu_order.py \
  --hao build/intel-stage-source --apply
```

This changes source only, not a finished image, Runtime or working EFI.
The staging wrapper also installs/checks the correction automatically for a
new stage. Completed images are not rebuilt for this documentation change.
Intel GPU derivatives must use the [ZBook selected-snapshot GPU audit](ZBOOK-UHD630-BUILD.md#mandatory-gpu-audit-before-transferring-a-fresh-image)
before transfer; the Radeon VII retains the separate X299 checks below.

## Assemble and verify

Prepare two file-backed APFS disks with the [media tool](../sources/prepare-intel-assembly-media.py). It targets newly created virtual files. The kit stays mounted until staging. Supply your validated Intel `HAOBOOT` Tahoe Recovery image, the x86_64 QEMU/HVF build with OVMF and the local VM security probes required by the [Recovery launcher](../sources/intel-recovery-console.py). The [VM input guide](INTEL-RECOVERY-VM.md) gives the build path and checks. You can also use your own QEMU frontend with the prepared kit and work images.

Plan host storage for both images and the other build inputs. The media tool creates sparse `kit.img` and `work.img` files with logical capacities of 160 GiB and 210 GiB respectively. On our completed X299 assembly, `du -sh vm/intel-assembly-media/kit.img vm/intel-assembly-media/work.img` reported approximately 30G and 43G of host disk use. These are observed allocations, not a bound on future growth. The two images can occupy up to 370 GiB together; a 373 GiB volume would then leave only 3 GiB before accounting for Recovery, staged inputs, outputs, temporary files and filesystem overhead. Allow substantially more headroom when sizing the build volume.

```sh
python3.14 -B sources/prepare-intel-assembly-media.py
sources/stage-and-boot.sh --stage-only
```

The staging script checks the kit volume UUID, runs the HAO `golden-run` staging entry point and generates `assemble.sh` with the exact kit and work volume UUIDs.

Before `golden-run` creates its kit, `stage-and-boot.sh` now runs the
[read-only X299 input preflight](../sources/check-intel-x299-stage-inputs.py).
It derives the active patch rows from HAO's plan, adds the fixed KDK, `fl`,
PatcherSupportPkg, Python, OpenCore and X299 reference rows, and checks every
row's hash, source ownership and root path type. A directory-symlink root
stops there, before HAO attempts to copy it. This preflight covers the
**initial X299 image**; later physical snapshot fixes follow their own
source and deployment records.

Attach the staged kit as read-only or snapshot-backed media and the work image as a writable virtual disk. In the Tahoe Recovery shell in that VM run:

```sh
/bin/sh /Volumes/HAOX299KIT/assemble.sh
cat /Volumes/HAOX299WORK/assembly.exit
```

The guest must be x86_64 Recovery `25G342`, have EUID 0, honor ownership on the work mount, and meet the filesystem SIP and AMFI preconditions of the pinned HAO assembly. The tested guest used `amfi=0x80`. A deliberately corrupted signature was rejected in the separate control. The Tahoe host kept its security settings.

Before linking, check that the staged kext tree is `root:wheel` and that bundle permissions and executable files match the staging record. The guest links the BootKC and SystemKC in order with Tahoe's `kmutil create -a x86_64`. Correcting ownership changed the diagnostic from one BootKC member to 203 BootKC and 173 SystemKC members. Adding the Tahoe `KextExcludeList` alone left the kernel-only case unchanged.

The end-link changes the offsets that the boot patches and IntelCommpage table depend on. Let the pinned HAO binder regenerate them against the BootKC in the new image, stamp HaoExec and validate the resulting EFI. Compare the two collections, their member lists, the System/Data group, Preboot, Recovery, root snapshot, three runtime binaries, the Vega overlay and the ESP to your recorded output. Build the release boot candidate using the matching Tahoe `apfs_aligned.efi` and APFS `GlobalConnect`. Keep `-crypt_force_avx` for the AVX2 CryptexFixup path. The MacPro7,1 X299 configuration retains its physical Booter quirks.

**Exact APFS boot driver source.** The X299 driver was not produced by padding or modifying `apfs.efi`. HAO's `25G342` installer unpack and native donor role retained Apple's separate `tree/usr/standalone/i386/apfs_aligned.efi`, then copied it to `build/intel-x299-donor-roles/native/payload/system/usr/standalone/i386/apfs_aligned.efi`. That file is **751,108 bytes**, SHA-256 `b671a487460b26bc5db0f7f3e7149d40f0c0c53a9e42930ba9081286d178162d`. The adjacent `apfs.efi` is **745,912 bytes**, SHA-256 `8b19b9d3aa27b008503ddb84e63171c1e23fc50297c248c02f6f3a765f413eee`; it is a different file and does not satisfy the driver pin. The native donor `manifest.json` identifies both paths, sizes, hashes and the exact `25G342` installer hash. [`prepare-x299-apfs-candidate.py`](../sources/prepare-x299-apfs-candidate.py) checks that manifest and the aligned file before copying the driver into a **new file-backed test image** and enabling `GlobalConnect`. Do not substitute an aligned driver from another Tahoe build or OCLP package merely because its name matches.

The QEMU test used a virtual NVMe without SATA, Standard VGA, a VM-only MCE reporter disabler and eight OVMF-specific Booter changes. Keep that test on its own copy. The published EFI template does not contain the VM-only settings or a Darwin-27 FileVault patch. The [release candidate record](../evidence/release-candidate.json) describes the three ESP changes after assembly. Reproduction from a second clean machine remains unverified.

The existing read-only X299 image audit is mandatory **before transfer**:

```sh
sudo python3.14 -I -B sources/verify-x299-test-image.py --filevault-candidate
```

Use the candidate option matching the image prepared in the preceding steps
(`--filevault-candidate`, `--avx2-candidate`, or neither for the base image).
It mounts the selected boot snapshot read-only and checks that X299 image's
Vega files, Runtime, collections, group and image ESP. It is not the Intel ZBook GPU checker. Do not copy the
Kaby LLVM correction into AMD bundles or relabel historical verified packages.

### Transfer the initial image to a dedicated X299 test disk

The physical X299 test used an **80 GiB raw, whole-disk image** derived from the
release candidate above, then wrote it to a dedicated Samsung 970 PRO 1 TB.
The image SHA-256 was
`d3748862c4d923d4dc0ef6852d4256909c820b2655bdcf7659a583dbe7e8d1c3`.
The [physical deployment record](../evidence/physical-deployment.json) reports
the image size, readback hash, resized APFS capacity, 701 checked EFI files,
both collection hashes and a native boot. This stage happened after the VM
assembly; booting the VM image alone did not install the physical SSD.

The local transfer first checked the complete source hash, GPT CRCs and the
expected EFI/APFS partition layout. It identified the target by its current
hardware model, serial number, capacity, physical bus, 512-byte logical
sector size and existing partition identities; the `diskN` value was resolved
again on that boot. The source and working files were on a different volume.
A sparse-file preflight checked the proposed backup-GPT relocation. Only then
did the transfer unmount the target, recheck its identity, write the raw image
through the exclusive whole-disk device, and hash the full 80 GiB readback.
It moved the backup GPT to the physical end of the larger SSD, updated the
protective MBR and primary GPT, checked both GPT tables and the APFS volume
group, ran `diskutil verifyDisk`, expanded the APFS container and verified the
disk again. The [first-boot guide](FIRST-BOOT.md) covers the subsequent
FileVault, display and Metal checks.

The historical transfer program is bound to the owner's private drive
identity, prior partitions and local image path; it is **not** a public,
general-purpose disk writer. This guide records the measured transfer and
verification sequence, but does not yet supply a second-machine-tested
physical write command for an X299 replacement disk. A new build needs its
own guarded target selection and a checked image/EFI before any whole-disk
write. The [separate Z790 build guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md)
records that board's own image, target checks and first physical boot result.
The X299 disk identifiers, collection hashes and graphics overlay do not
apply to Z790.

## Desktop overlays and rollback

### Physical first-boot progress bar

The initial X299 hardware boot showed Apple's `Installer Progress` bar even
after `-v debug=0x100` was added. Those arguments made the kernel's verbose
phase visible; the bar appeared later in userspace during `loginwindow Boot`.
The Language Chooser became visible when `prev-lang:kbd` was removed from
OpenCore `NVRAM/Add` and cleared through `NVRAM/Delete`. The published X299
config template and experimental.4 EFI candidate have that combination. Check
the **private EFI actually used for the first boot**: the Apple NVRAM GUID must
have no `prev-lang:kbd` in `Add` and exactly one in `Delete`. `ocvalidate`
checks the plist schema, not this first-boot condition.

After a language was selected, Setup Assistant waited on a filesystem
operation while another drive's exFAT data partition was present. The first
Finder boot used the same X299 installation with other physical drives
isolated. For a fresh physical setup, temporarily disconnect additional drives
with FAT16, FAT32 or exFAT **data** volumes before the first boot; keep the
X299 target and its FAT EFI partition connected. APFS/HFS+ data drives may
remain. Reconnect the other drives after setup. This is an isolation step
based on the observed X299 wait, not a finding that every FAT partition blocks
setup. The later [filesystem fixes](DECEMBER-9-FILESYSTEMS.md) were applied
after the desktop boot and are not required to rebuild the initial image.
Neither the language setting nor the drive isolation keeps kernel verbose
text on screen throughout the userspace setup phase.

Assemble a base 26B131 system first. Apply [the compressed-hardlink fix](../tools/apfs-livepatch/README.md) to the local pinned HAO Patcher checkout before using live patch on APFS. Keep the patched HAO tools and local overlays with the test image.

- Build the [four-module desktop profile](../tools/desktop-profile/README.md) with the pinned HAO Runtime and an Apple-signed Tahoe 25G422 Intel Finder agent. Keep this donor separate from the 25G342 base assembly.
- Build the [Radeon VII RenderBox overlay](../tools/renderbox/README.md) from the original 26B131 x86_64 OS Cryptex and matching installed Framework resources. The output includes an Apple system binary and must be stored locally.
- Build the [Radeon VII OpenGL and OpenCL overlay](../tools/radeon-opencl/README.md) from the original 26B131 X299 OpenGL input and the matching 25G342 compiler and cache inputs. The archived physical qualification used XID 211445.
- Build the [Radeon VII MPSGraph overlay](../tools/mpsgraph-heap/README.md) from the original Radeon Metal bundle used in the 26B131 X299 assembly. The archived XID 219510 hardware run carried forward the OpenGL and OpenCL overlay and used XID 211445 as the rollback point. [RadeonBoost](../efi/README.md#optional-radeonboost-comparison) is a separate EFI option.

For a **fresh X299 build**, first boot the base `26B131` image. Then build
the corrected scoped Radeon VII RenderBox helper and its four-file overlay
from your own matching Apple inputs; apply it as a separate first post-boot
snapshot using the dry-run commands below. The base image recipe does not
currently embed this later desktop fix. Use paths appropriate to your
installation and a new output directory for each build:

```sh
x299="$HOME/HAO-X299"
patcher="$HOME/hao-patcher" # pinned commit listed above
py=/usr/local/lib/hao/python/bin/python3.12
clang=/path/to/Intel-capable-Xcode/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang
sdk=/path/to/matching-Xcode/MacOSX.platform/Developer/SDKs/MacOSX.sdk
cache=/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld
resources=/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources
helper="$HOME/x299-scoped-renderbox-helper-1" # new directory
overlay="$HOME/x299-scoped-renderbox-first-1" # new directory

sh "$x299/tools/renderbox/profiles/build-scoped-fileprovider.sh" "$clang" "$sdk" "$helper"
"$py" -I -B "$x299/tools/renderbox/prepare.py" \
  "$patcher" "$cache" "$resources" "$overlay" \
  --scoped-helper "$helper/rbfix.dylib"
cat "$overlay/manifest.json"
```

The [source and physical trial](DECEMBER-20-SCOPED-RENDERBOX.md) also give a
**three-file snapshot update** for an X299 installation that already has a
signed RenderBox helper. Do not use the four-file first-install overlay as
that update: it would replace the installed shader resource.

Use the [native snapshot procedure](SNAPSHOT-ROLLBACK.md) on the backed-up
Golden Gate test system. Select a verified stable fallback from your own
`diskutil apfs listSnapshots /` output; the Snapshot UUID is not the suffix
of its `com.apple.bless.…` name. Use a new local state for this overlay:

```sh
patcher=/path/to/pinned-hao-patcher
overlay=/path/to/local/overlay
snapshot="$x299/tools/snapshots/snapshot.py"
state="${overlay}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$patcher" \
  --overlay "$overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
# Only after checking the exact file plan:
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
# After rebooting into the candidate:
"$py" -I -B "$snapshot" --verify --state "$state"
```

Rollback is `sudo "$py" -I -B "$snapshot" --rollback --state "$state"`:
it selects the recorded stable UUID without creating a replacement snapshot.
Keep the state accessible from the maintenance system. For a subsequent native
deployment, follow the guide's `--inherit-state` instructions to retain earlier
verified changes. After confirming fresh icon rendering,
[recover affected caches for the signed-in user](../tools/icon-cache/README.md)
if needed. Continue with [hardware acceptance](FIRST-BOOT.md).

<a id="optional-radeon-vii-metal-ring-sync-after-mpsgraph-and-scoped-renderbox"></a>

## Final Radeon VII full synchronization: fresh builds and existing systems

This is the **current December 24 full-sync installation step**, using
`--target radeonvii`. It supersedes the older ring-only installation commands.
The final helper combines the WindowServer shared queue, SDR/HDR ring tracking,
commit-time Managed-buffer correction and bounded completed waiting.
[Source, pinned hashes, licence and current test status](DECEMBER-24-FLICKER-FREE-METAL.md).

### 1. Choose the correct starting point

| Starting point | What to do |
| --- | --- |
| Newly assembled Golden Gate image | Finish the initial board-specific image/EFI/BootKC and reach an accelerated desktop. Install and verify the exact **11-file MPSGraph output** and the corrected **scoped RenderBox** first. Then use **Route A** below. |
| Existing accelerated installation with that exact 11-file MPSGraph bundle | Preserve the working installation and scoped RenderBox; use **Route A**. No Golden Gate reinstall is needed. |
| Existing exact 12-file MPSGraph + earlier ring-sync bundle | Use **Route B**. It replaces the existing helper rather than stacking a second one. No Golden Gate reinstall is needed. |
| Already running the December 24 full-sync output | Verify its complete output against your existing `source-record.json`; do not rebuild or deploy it again merely because it has twelve files. |
| Original driver, unknown/custom bundle, wrong build, or unverified GPU/RenderBox base | Complete the appropriate base/compute/RenderBox qualification first. Do not select a route by file count alone or bypass a hash mismatch. |

The initial image does **not** contain the later complete current desktop
state. This final userspace snapshot follows the base build; it does not
replace GPU kernel integration or relink BootKC. Existing OpenCL and the
MPSGraph helper must remain intact. The current physical X299 XID 972053 already has this output; its owner does not need another deployment.

### 2. Set paths and inspect the installed input

Run on the intended **Golden Gate 26B131** installation, after its accelerated
base is verified. For a fresh build, first finish the earlier sections and
its MPSGraph/scoped RenderBox steps. Use Xcode **26.5** x86_64 clang/SDK.
`basekit` is the [original Community Kit](https://github.com/user-attachments/files/36721146/Golden-Gate-27.3-Community-Kit-26C62.zip);
`kit` is the [v20 source package](https://github.com/user-attachments/files/36805730/Golden-Gate-RX6000-Graphics-Installer-v20.zip).
Extract both as data. Content pins are checked by the builders and listed
in the full-sync guide; a ZIP repackage does not replace those content checks.
Never run the upstream `install.sh`. Keep Apple/licensed outputs local.
The `base` and `out` directories below must be **new**:

```sh
x299=/path/to/HAO-X299
gfx=/path/to/HAO-Graphics-Stacks
hao="$x299/build/intel-stage-source"
py=/usr/local/lib/hao/python/bin/python3.12
basekit=/path/to/Golden-Gate-27.3-Community-Kit-26C62
kit=/path/to/Golden-Gate-RX6000-Graphics-Installer
developer=/path/to/Xcode26.5.app/Contents/Developer
clang="$developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
sdk="$developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
bundle=/System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle
base="$HOME/hao-ring-input-radeonvii-1"
out="$HOME/hao-full-sync-radeonvii-1"

sw_vers -buildVersion
/usr/bin/codesign --verify --deep --strict --verbose=2 "$bundle"
"$py" -I - "$bundle" <<'PYCOUNT'
from pathlib import Path
import sys
root = Path(sys.argv[1])
print("Installed bundle files:", sum(p.is_file() for p in root.rglob("*")))
PYCOUNT
diskutil apfs listSnapshots /
```

Require `26B131`, a valid signature and the expected base. The following
builders/checkers verify **all hash values**, not just the count. Record the
installed scoped RenderBox hashes and preserve the current compute manifests.
**Run one route, not both.**

The documented eleven-file-to-final route was [rebuilt and checked offline](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/christmas-main-guide-routes-26b131.json) for both Radeon VII and RX 6800 XT. Its final twelve-file payload and manifest equal the published full-sync reference. This is a build validation, not another hardware boot.

### 3. Route A: 11-file MPSGraph base, including a fresh build

Create the ring-input container **offline**, check the installed eleven-file
base, then build the final full-sync output from that local intermediate:

```sh
"$py" -I -B "$gfx/tools/stage_radeonvii_ringsync_trial.py" \
  --bundle "$bundle" --kit "$basekit" --hao "$hao" --x299 "$x299" \
  --clang "$clang" --sdk "$sdk" --out "$base"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$base/source-record.json" --bundle "$bundle" --which input
input="$base/complete-bundle/System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle"
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target radeonvii --input "$input" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

Require the installed input check to pass **11/11** with a strict signature.
**Do not install `"$base/overlay"`.** It is only an offline intermediate;
the final overlay to install is **`"$out/overlay"`**. Do not compare the
installed eleven-file bundle against the intermediate twelve-file input
inventory in the final record: Route A's installed-input check is the
`check_ringsync_bundle.py` command above. Continue at section 5.

### 4. Route B: existing 12-file MPSGraph + earlier ring-sync installation

Build directly from the installed exact twelve-file input and verify it:

```sh
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target radeonvii --input "$bundle" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$bundle" --which input
```

Require **12/12**, matching modes/symlinks and strict signature. A different
input must stop here. Reusing the earlier native snapshot state is not a
new deployment: create the new state below and retain its stable fallback.

### 5. Verify the final twelve-file container and exact three-file overlay

Both routes now use the same commands:

```sh
candidate="$out/complete-bundle/System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$candidate" --which output
cat "$out/overlay/manifest.json"
```

Require **12/12**, modes, symlinks and strict signature. Compare the exact
values with the published reference before proceeding:

```sh
"$py" -I - "$out/source-record.json" \
  "$gfx/evidence/christmas-metal-sync-offline-26b131.json" \
  "radeonvii" <<'PYLOCK'
import json, sys
local = json.load(open(sys.argv[1]))
expected = json.load(open(sys.argv[2]))["results"][sys.argv[3]]
for key in ("output_hashes", "output_inventory"):
    if local[key] != expected[key]:
        raise SystemExit("STOP: published reference differs: " + key)
if local["overlay_manifest_sha256"]["overlay"] != expected["overlays"]["overlay"]["manifest_sha256"]:
    raise SystemExit("STOP: published overlay manifest differs")
print("PASS: published 12/12 output, modes, symlinks and manifest")
PYLOCK
```

Rebuilding in a second new output directory must reproduce the same locks.
`libHAOMPSGraphHeap.dylib` is unchanged. The final overlay contains exactly:

```text
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/MacOS/AMDRadeonX5000MTLDriver
System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle/Contents/_CodeSignature/CodeResources
```

No RenderBox, shader-resource, OpenCL, kernel-extension or EFI path belongs
in this overlay. The helper is replaced at the same dependency path;
executable `__text` and the existing dependencies are retained for Route B.
Route A adds the checked weak dependency only in its local intermediate.

### 6. Prepare a native snapshot with a fixed working fallback

Use your **own actual Snapshot UUID and XID** from `diskutil`; the UUID is
not the suffix of the `com.apple.bless.…` name. The fallback must contain
the verified compute/scoped RenderBox base. Do not copy KGP's or another
tester's UUID/XID. Follow the [native snapshot guide](SNAPSHOT-ROLLBACK.md).
If this fallback is a previous native deployment, add
`--inherit-state /path/to/previous-state` **at the first check**.
Existing HAO security prerequisites must already be satisfied; do not relax
settings to force the command.

```sh
snapshot="$x299/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_ACTUAL_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --preserve-dir System/Library/Frameworks/OpenCL.framework \
  --preserve-dir System/Library/Frameworks/OpenGL.framework \
  --preserve-dir System/Library/LaunchAgents \
  --preserve-dir usr/lib/windowserver_filter.dylib \
  --preserve-dir System/Library/LaunchDaemons/com.apple.WindowServer.plist
```

Review all three manifest paths: each must be accounted for as a write,
attribute update or already current, with no deferred/unrelated path. Re-run
Route A's or Route B's installed-input check if anything changed during
building. Native checking preserves scoped RenderBox and the listed compute
components. Do not carry a diagnostic filter or activate a second queue hook.
Only after the complete input, signature, scope and fallback checks pass:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
```

Record the candidate UUID/name/XID and receipt. The helper verifies the new
snapshot, restores the backing System and selects the candidate by native
UUID. **Finish all assistant work before a normal reboot.**

### 7. After reboot: verify activation, graphics and retained compute

```sh
"$py" -I -B "$snapshot" --verify --state "$state"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$bundle" --which output
log show --last 20m --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Require **12/12**, strict signature and the matching
`GFX9_MtlDevice; queue=1 ring=1 dmfix=1` startup line,
with completed-wait cap 25000 microseconds. The inherited upstream internal
banner can still say `amd_onequeue_v14`; use the `hao-v20-metal` activation
line to identify this HAO adaptation.

With **System Settings → Accessibility → Display → Reduce Transparency = off**
and **Increase Contrast = off**, repeat Spotlight, Apps, AMC/MEP, Dock,
Finder, Control Center, menu panels and Appearance triggers. Include quiet
and moving mouse periods. Retest Metal render/compute, MPSGraph, OpenCL,
full Geekbench Metal/OpenCL, widgets, dynamic icons, iWork/iCloud and
responsiveness. Keep new uptime and restart results separate.

**Do not reapply the older MPSGraph overlay afterwards.** It would replace
the new driver/signature. Instead verify its retained helper and the existing
OpenCL manifest. Radeon VII XID 972053 has the separately documented initial flicker-free physical result; longer uptime and repeated boot remain separate.

### 8. Roll back to the same recorded stable snapshot

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

This selects the existing stable UUID, without creating a replacement
snapshot or restoring payload files. Finish assistant work before rebooting
back. After that boot:

```sh
"$py" -I -B "$snapshot" --verify --which fallback --state "$state"
```

Keep the state accessible from the compatible maintenance system if a test
cannot reach the desktop. HAO live `--revert` is not used. Historical
ring-only observations remain in the dated [December 23 records](DECEMBER-23-RINGSYNC-TRIAL.md).

## Post-login camera and audio permissions

After the first desktop login and normal app installation, use the
[December 26 app-specific permission guide](DECEMBER-26-DEVICE-PERMISSIONS.md)
if matching `26B131` apps fail with TCC's missing-prompt denial. It includes
local Intel source builds, explicit owner consent, exact Logi Tune/OBS/ARK
scopes, verification and revocation. These are per-user Data permissions,
not an image, GPU-role, BootKC or System-snapshot payload. Existing AMFI/EFI
settings remain the reference; the recipe does not relax policy further.
