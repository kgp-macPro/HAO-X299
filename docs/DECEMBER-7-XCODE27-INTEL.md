# Xcode 27.2 and Command Line Tools 27.2 on the physical Intel X299

**December 7, 2026; local result, not a new HAO-X299 release.** The host was macOS 27.2.1 Golden Gate (`26B131`) on an i9-7980XE/X299 with Radeon VII and the installed HAO runtime. Xcode 27.2 (`27B52`) opened from `/Applications/Xcode.app` and the Dock. A small Intel C project built and ran. The installed Apple CLT 27.2 compiled and ran C, C++, Swift 6.4.2, Python and a SwiftPM package on x86_64. The [three original owner screenshots](../screenshots/README.md#december-7-xcode-272-and-installed-intel-command-line-tools) show the project window, an incremental `Build Succeeded / No Issues` state, and the complete CLT proof.

This is a **pinned reconstruction of our tested X299 path**, not a universal installer. It depends on Apple's own Xcode and CLT downloads, a working Golden Gate HAO installation, and an Intel Xcode 26.5 build toolchain. Our repository contains source and test recipes only: no Apple app, SDK, CLT binary, patched Apple executable or HAO payload. Keep an untouched Apple XIP and a separate untouched expansion. Review Apple's license yourself; the recipe never accepts it automatically.

## Origin and division of work

| Source | Used here |
| --- | --- |
| [lythka and HAO contributors](https://github.com/lythka/hao-runtime/tree/5a7d3fc49758f1555042a5a6f0fb6523a56b124b) | Runtime translation, `hao`, and locally built `hao-stub`. The [HAO-X299 build guide](BUILD.md#produce-and-register-the-x299-inputs) pins the runtime source. |
| [StefanAlMare](https://github.com/StefanAlMare/GoldenGate-HAO) | His published MacBookPro9,1 R3 checkpoint demonstrated `xcrun`, genuine ARM64 LTO via HAO and CLT Python. Its screenshot shows Xcode 27.2 reaching the license screen. R3 still lists Xcode project builds and SwiftPM as open. We used his development-tool progress as a reference, but did **not** copy adapted binaries or claim his machine's results as X299 results. |
| [Xxz / Intel-Hao-Xcode27](https://github.com/tarekwasfy01/Intel-Hao-Xcode27---Xcode-27-on-Intel-MacOS-26/tree/122ca7f6534ef1331bfaa6e449352b8bf8705284) | Its patched `hao-embed` source added the HAO Intel launcher slice to our local Xcode, CLT Clang and CLT linker copies. Its application/launcher experiment informed our GUI test. We did **not** run its Tahoe `25G424`-pinned PKG or prebuilt HAO payload on Golden Gate. |
| KGP with Codex | X299-specific source pinning, independent Swift Build compilation, local native launcher, guarded CLT adaptation and rollback scripts, X299 linker handoff, Python/Swift/SwiftPM launchers, physical tests and evidence. KGP supplied and operated the machine and personally accepted Apple's Xcode license. |

## Exact input ledger

| Input | Tested identity |
| --- | --- |
| Golden Gate host | `27.2.1 (26B131)`, physical Intel X299/Radeon VII |
| Xcode XIP, obtained by owner from Apple | `Xcode_27.2.xip`, 2,045,843,072 bytes, SHA-256 `c28b05526225394fa4017d7f9919c1c898822713edca68872cb4701599f01978` |
| Xcode app | `Contents/version.plist` and `xcodebuild -version`: `27.2 (27B52)`; `Info.plist` still contains an older `DTXcodeBuild=27B51` |
| Official CLT executable receipt | `com.apple.pkg.CLTools_Executables` version `27.2.0.0.1792721180` |
| Intel bootstrap toolchain | Xcode 26.5 (`17F42`) on the separate Tahoe volume, with macOS 26.5 SDK |
| HAO runtime source | `5a7d3fc49758f1555042a5a6f0fb6523a56b124b`; locally built x86_64 `hao-stub` SHA-256 `6e5f3b37fe08d9930b78b3904f74044a15f69b8010bb3a0464186f3f75c38f82` |
| Xxz source | `122ca7f6534ef1331bfaa6e449352b8bf8705284`; `source/hao-runtime/tools/hao-embed` SHA-256 `1747d2802382a3271b23f866c7ce878dff8540f6fc015c982610de57681c2870` |
| [Swift Build source](https://github.com/swiftlang/swift-build/tree/2d847030c63961cb1cf8cbb6ad2bc7245fdfeb09) | `2d847030c63961cb1cf8cbb6ad2bc7245fdfeb09`, compiled locally for x86_64 |

The original CLT files checked before adaptation had these SHA-256 values: `clang` `fc5e3cbba6ad54059295cad716aacb05ace8235f5f7a6031f1d8c15d24bd6d66`; `ld` `7f7041b1bb30e5e6a815a55edf374065d5c82e1ab93f84d5b6ed5656ded24bcf`; `libxcrun.dylib` `a820d7e878cdccc93dfebf387ef70a7095dac024cec38798f7badd220e611b14`. The adapted candidates have hashes `2d9f90ba7f3d1e8fc27e67ed30b7493a50e81dc94f6332646e3aca7702cd933c`, `d8f32bec8726db6945111b6951dabaa07f70f6f52222dfd2888bce9cc04cc986` and `4ac1c853dd1f73ecd928d46d87e15cda3846781f7f3b1c26539633bd3e19f08f`, respectively. The [candidate builder](../tools/xcode27/prepare-clt27-candidates.command) rejects any other input or output hashes. We reran it against the saved original CLT files; all three outputs matched the physical installation byte for byte.

## 1. Prepare private source and Apple inputs

Use a private working directory **outside the Git checkout**. The commands below use illustrative paths; set them to your actual Apple downloads and Intel Xcode 26.5. All commands are intended for a normal Terminal on the target machine. Never place the resulting Apple binaries under this repository.

```sh
export XCODE27_REPO="$HOME/HAO-X299"
export XCODE27_WORKDIR="$HOME/Xcode27-GoldenGate-private"
export INTEL_XCODE_DEV="/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer"
mkdir -p "$XCODE27_WORKDIR/pristine"
shasum -a 256 "$HOME/Downloads/Xcode_27.2.xip"
cd "$XCODE27_WORKDIR/pristine"
xip --expand "$HOME/Downloads/Xcode_27.2.xip"
export XCODE27_APP="$XCODE27_WORKDIR/pristine/Xcode.app"
plutil -extract ProductBuildVersion raw "$XCODE27_APP/Contents/version.plist"
```

Build and install the pinned HAO runtime for this Golden Gate host using [the existing HAO-X299 instructions](BUILD.md#produce-and-register-the-x299-inputs). The `hao-stub` must be built locally from that runtime source. Obtain the [Xxz source](https://github.com/tarekwasfy01/Intel-Hao-Xcode27---Xcode-27-on-Intel-MacOS-26) separately:

```sh
git clone https://github.com/tarekwasfy01/Intel-Hao-Xcode27---Xcode-27-on-Intel-MacOS-26.git "$XCODE27_WORKDIR/xxz-source"
git -C "$XCODE27_WORKDIR/xxz-source" checkout --detach 122ca7f6534ef1331bfaa6e449352b8bf8705284
export HAO_EMBED="$XCODE27_WORKDIR/xxz-source/source/hao-runtime/tools/hao-embed"
export HAO_STUB="/path/to/your/pinned/hao-runtime/build/hao-stub"
shasum -a 256 "$HAO_EMBED" "$HAO_STUB"
```

Install Apple's **official** CLT 27.2 package through its own installer before attempting the source adaptation. Verify `pkgutil --pkg-info com.apple.pkg.CLTools_Executables` and check that `/Library/Developer/CommandLineTools/SDKs/MacOSX27.2.sdk` exists. The four hash-checked installation scripts below intentionally refuse a different CLT build. Do not select the unadapted ARM-only CLT globally on an Intel system.

## 2. Build the native Swift Build service and Xcode app copy

Fetch Swift Build at the exact source commit and build the native service with Intel Xcode 26.5. The tested output was x86_64 and was installed as `/Applications/Xcode-27.2-Support/SWBBuildServiceBundle`. A clean rebuild on another host may resolve different Swift dependencies; inspect the result with `file` before installing.

```sh
git clone https://github.com/swiftlang/swift-build.git "$XCODE27_WORKDIR/swift-build-source"
git -C "$XCODE27_WORKDIR/swift-build-source" checkout --detach 2d847030c63961cb1cf8cbb6ad2bc7245fdfeb09
DEVELOPER_DIR="$INTEL_XCODE_DEV" xcrun swift build --package-path "$XCODE27_WORKDIR/swift-build-source" --scratch-path "$XCODE27_WORKDIR/swift-build-scratch" --product SWBBuildServiceBundle --disable-sandbox -j 2
DEVELOPER_DIR="$INTEL_XCODE_DEV" xcrun swift build --package-path "$XCODE27_WORKDIR/swift-build-source" --scratch-path "$XCODE27_WORKDIR/swift-build-scratch" --show-bin-path
```

Use the printed bin path to locate `SWBBuildServiceBundle`, then confirm its executable is x86_64. The service was compiled independently here from Swift Build source; it is not Stefan's binary. Keep this output in the private work directory until the Xcode app is ready.

Clone Apple's app, then embed the locally built HAO stub in **only the clone's main executable**. The `--keep-library-validation` flag is part of the tested result; omitting it changed the hash. The input XIP and pristine expansion remain untouched.

```sh
mkdir -p "$XCODE27_WORKDIR/staged"
ditto --clone "$XCODE27_APP" "$XCODE27_WORKDIR/staged/Xcode-27.2.app"
DEVELOPER_DIR="$INTEL_XCODE_DEV" SDKROOT="$INTEL_XCODE_DEV/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk" \
  python3 "$HAO_EMBED" --stub "$HAO_STUB" --translate --keep-library-validation \
  --out "$XCODE27_WORKDIR/staged/Xcode-main-hao" "$XCODE27_APP/Contents/MacOS/Xcode"
shasum -a 256 "$XCODE27_WORKDIR/staged/Xcode-main-hao"
install -m 755 "$XCODE27_WORKDIR/staged/Xcode-main-hao" "$XCODE27_WORKDIR/staged/Xcode-27.2.app/Contents/MacOS/Xcode"
```

The locally reproduced embedded main executable has SHA-256 `e70b635c7177ca5a69f165eb171706f4588ac8664ae6b3055618dba15fb32d17`. `otool -L` should show the HAO runtime libraries at `/usr/lib/hao/`; the system HAO installation must supply them. Do not install the staged app if this check fails.

The [native launcher source](../tools/xcode27/launcher.c) sets `DEVELOPER_DIR`, `XCBBUILDSERVICE_PATH`, `MallocNanoZone` and the two locally problematic IDE plug-in exclusions before starting that app. Build a small launcher app using the [Info.plist template](../tools/xcode27/launcher-Info.plist). Copy `Xcode.icns` **from your own Xcode app**, not from this repository. On the tested machine, `/Applications/Xcode.app` is this launcher, while the actual modified Apple app is `/Applications/Xcode-27.2.app`. Check and back up any existing `/Applications/Xcode.app` before choosing that path.

```sh
mkdir -p "$XCODE27_WORKDIR/staged/Xcode-launcher.app/Contents/MacOS" "$XCODE27_WORKDIR/staged/Xcode-launcher.app/Contents/Resources"
cp "$XCODE27_REPO/tools/xcode27/launcher-Info.plist" "$XCODE27_WORKDIR/staged/Xcode-launcher.app/Contents/Info.plist"
cp "$XCODE27_APP/Contents/Resources/Xcode.icns" "$XCODE27_WORKDIR/staged/Xcode-launcher.app/Contents/Resources/Xcode.icns"
DEVELOPER_DIR="$INTEL_XCODE_DEV" xcrun clang -arch x86_64 "$XCODE27_REPO/tools/xcode27/launcher.c" -o "$XCODE27_WORKDIR/staged/Xcode-launcher.app/Contents/MacOS/XcodeIntelLauncher"
codesign --force --sign - "$XCODE27_WORKDIR/staged/Xcode-launcher.app"
```

After confirming that the three destination paths are free or separately backed up, copy the staged app, native service and launcher into their versioned locations. The `SWBBuildServiceBundle` source is the output identified above. The owner performed Xcode's first-launch system-component installation in the app, entered the administrator password in Apple's prompt, and reviewed/accepted the Xcode license separately in Terminal. We never automate acceptance. `xcodebuild -checkFirstLaunchStatus` then returned zero. Keep the global `xcode-select` path on the working Intel Xcode 26.5 until your own tests justify changing it.

```sh
sudo ditto --clone "$XCODE27_WORKDIR/staged/Xcode-27.2.app" /Applications/Xcode-27.2.app
sudo mkdir -p /Applications/Xcode-27.2-Support
sudo ditto --clone /path/to/your/built/SWBBuildServiceBundle /Applications/Xcode-27.2-Support/SWBBuildServiceBundle
sudo ditto --clone "$XCODE27_WORKDIR/staged/Xcode-launcher.app" /Applications/Xcode.app
sudo chflags hidden /Applications/Xcode-27.2.app /Applications/Xcode-27.2-Support
open /Applications/Xcode.app
```

If Xcode prompts to install system components, let Apple's installer finish and authenticate in its dialog. For license review in Terminal, use `sudo env DEVELOPER_DIR=/Applications/Xcode-27.2.app/Contents/Developer /usr/local/bin/hao run /Applications/Xcode-27.2.app/Contents/Developer/usr/bin/xcodebuild -license`; read the agreement and decide yourself. The version check is `env DEVELOPER_DIR=/Applications/Xcode-27.2.app/Contents/Developer /usr/local/bin/hao run /Applications/Xcode-27.2.app/Contents/Developer/usr/bin/xcodebuild -version`.

## 3. Reproduce the limited Xcode project build

The [CProbe source and project](../tools/xcode27/) are deliberately small: `answer()` returns `54`, the resulting x86_64 executable prints `Xcode 27.2 Intel test: 54`. Our native service allowed Xcode 27 to compile the C source. The direct translated linker path stalled, so an Intel Xcode 26.5 Clang was used **only as the link driver**, handing its link to Xcode 27 `ld` through the [non-LTO wrapper](../tools/xcode27/ld-nonlto/ld). The wrapper removes `-lto_library`; it is unsuitable as proof of LTO. Set `LD` to that Intel driver and `OTHER_LDFLAGS` to `-B` plus the absolute wrapper directory when reproducing the GUI build. For a CLI build the same settings are explicit:

```sh
HAO_XCODE27_NO_LTO=1 \
XCBBUILDSERVICE_PATH=/Applications/Xcode-27.2-Support/SWBBuildServiceBundle \
DEVELOPER_DIR=/Applications/Xcode-27.2.app/Contents/Developer \
/usr/local/bin/hao run /Applications/Xcode-27.2.app/Contents/Developer/usr/bin/xcodebuild \
  -project "$XCODE27_REPO/tools/xcode27/CProbe.xcodeproj" -scheme CProbe \
  -configuration Debug -destination 'platform=macOS,arch=x86_64' \
  -derivedDataPath "$XCODE27_WORKDIR/CProbe-DerivedData" -jobs 1 \
  CODE_SIGNING_ALLOWED=NO \
  "LD=$INTEL_XCODE_DEV/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang" \
  "OTHER_LDFLAGS=-B$XCODE27_REPO/tools/xcode27/ld-nonlto" build
```

The observed physical GUI screenshot shows an **incremental** `Build Succeeded` and `No Issues` after earlier serialized-diagnostics warnings were cleared. A clean GUI compile previously warned because Xcode 27's `libclang.dylib` had no x86_64 slice. We do not present that image as proof of a warning-free clean build.

## 4. Adapt and install the official CLT 27.2

The [candidate builder](../tools/xcode27/prepare-clt27-candidates.command) takes the official original ARM-only CLT `clang`, `ld` and `libxcrun.dylib`, Xxz's pinned `hao-embed`, our locally built HAO stub, and the universal `libxcrun.dylib` from **your own** Xcode 27.2. It creates five hash-checked candidate files in `XCODE27_WORKDIR/clt-shadow`, without changing the installed CLT. It also stages the local config, linker guard, Python and Swift launchers. Copy the checked source scripts and tiny SwiftPM proof project into the private work area before installation:

```sh
cp "$XCODE27_REPO"/tools/xcode27/*.command "$XCODE27_WORKDIR/"
cp "$XCODE27_REPO/tools/xcode27/swift-clt-probe.swift" "$XCODE27_WORKDIR/"
ditto "$XCODE27_REPO/tools/xcode27/SwiftPMProbe" "$XCODE27_WORKDIR/SwiftPMProbe"
export CLT_ORIGINAL_DIR=/Library/Developer/CommandLineTools
/bin/zsh "$XCODE27_REPO/tools/xcode27/prepare-clt27-candidates.command"
```

The CLT install changes the installed `clang`, `ld`, `libxcrun.dylib`, two Clang configuration files, a linker-only interpreter guard, the `python3`, `swift` and `swiftc` entry points, and the SwiftPM ManifestAPI library. Each stage checks original and candidate hashes and saves the prior files or links under `XCODE27_WORKDIR`. The manifest replacement is copied from the **same Apple Xcode 27.2 app**, not supplied by this repository. Inspect each stage first and run it only when its file plan matches your system:

```sh
/bin/zsh "$XCODE27_WORKDIR/970-CLT27-Installation.command" --inspect
sudo env XCODE27_WORKDIR="$XCODE27_WORKDIR" /bin/zsh "$XCODE27_WORKDIR/970-CLT27-Installation.command" --deploy
/bin/zsh "$XCODE27_WORKDIR/970-CLT27-Linker-Guard.command" --inspect
sudo env XCODE27_WORKDIR="$XCODE27_WORKDIR" /bin/zsh "$XCODE27_WORKDIR/970-CLT27-Linker-Guard.command" --deploy
/bin/zsh "$XCODE27_WORKDIR/970-CLT27-Python.command" --inspect
sudo env XCODE27_WORKDIR="$XCODE27_WORKDIR" /bin/zsh "$XCODE27_WORKDIR/970-CLT27-Python.command" --deploy
/bin/zsh "$XCODE27_WORKDIR/970-CLT27-Swift.command" --inspect
sudo env XCODE27_WORKDIR="$XCODE27_WORKDIR" /bin/zsh "$XCODE27_WORKDIR/970-CLT27-Swift.command" --deploy
```

The config sets `-target x86_64-apple-macos27.0` and the installed CLT `MacOSX27.2.sdk`. The `-B` linker guard uses `HAO_INTERP=1` for the adapted CLT linker because ordinary HAO translation intermittently exhausted its W^X write window. The Swift launchers use the Apple CLT 27.2 ARM `swift-frontend` through HAO, Xcode 27.2's prebuilt Intel Swift modules, and an x86 target. `swift -e` compiles and runs a temporary executable; it is **not** the interactive REPL. SwiftPM `build`, `run` and `test` use the working native engine with two jobs by default; the default Swift Build engine timed out in this experiment.

Rollback is staged in reverse order: `970-CLT27-Swift.command --restore`, `970-CLT27-Python.command --restore`, `970-CLT27-Linker-Guard.command --restore`, then `970-CLT27-Installation.command --restore`, each under `sudo env XCODE27_WORKDIR=... /bin/zsh ...`. The scripts check the installed candidate and saved original before replacing it. The Xcode app, EFI, System snapshot, and global `xcode-select` selection are outside this CLT transaction.

## 5. Verify the installed tools

Run the combined proof **without sudo** in a normal Terminal. It checks the installed candidates and builds fresh C, C++, Swift and SwiftPM outputs; it also runs the CLT Python path. For this test SwiftPM uses its native engine with `--disable-sandbox`, and the script labels that fact in the output. The captured run printed `54` for every sample and identified the C/C++/Swift/SwiftPM outputs as x86_64:

```sh
export XCODE27_WORKDIR="$HOME/Xcode27-GoldenGate-private"
/bin/zsh "$XCODE27_WORKDIR/970-CLT27-Gesamtnachweis.command"
```

This is the scope of the result. A genuine persistent Swift REPL and LLDB debugging did not work; the tested CLT 27.2 `lldb`, `repl_swift` and `debugserver` were ARM-only, and HAO rejected the interpreter's ARM JIT path. iOS Simulator, full IDE use, LTO, a warning-free clean GUI build, and long-term stability have **not** been established. The active `xcode-select` path on our X299 remains Intel Xcode 26.5; the CLT proof selects `/Library/Developer/CommandLineTools` for its own process.
