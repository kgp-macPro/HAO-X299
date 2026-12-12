# Radeon VII AMD VA: source and physical probe

The [December 6 technical record](../../docs/DECEMBER-6-VIDEO-CODEC.md)
describes the missing `AMDRadeonVADriver2` loadable module and the physical
H.264/HEVC one-frame hardware-encoding result. This directory publishes the
exact local C probe sources and guarded Data-volume installation script used
for that test. The Apple-derived extracted module, its `Info.plist` and the
signed bundle are **not** included.

The input is the owner's own Tahoe `25G342` **x86_64h** dyld shared cache. Its
map contains `/System/Library/Extensions/AMDRadeonVADriver2.bundle/Contents/MacOS/AMDRadeonVADriver2`.
[HAO Patcher's `cache-dylib` extractor](https://github.com/lythka/hao-patcher/tree/b3367205d7244fb4289a186cb487fea3f3a40235/tools/cache-dylib)
reconstructs that image as a standalone Mach-O from the matching local cache:

```sh
python3.14 -I /path/to/hao-patcher/tools/cache-dylib/cache_dylib.py extract \
  /path/to/Tahoe-25G342-x86_64h-cache x86_64h \
  /System/Library/Extensions/AMDRadeonVADriver2.bundle/Contents/MacOS/AMDRadeonVADriver2 \
  /private/tmp/AMDRadeonVADriver2 \
  --install-name /System/Library/Extensions/AMDRadeonVADriver2.bundle/Contents/MacOS/AMDRadeonVADriver2 \
  --report /private/tmp/AMDRadeonVADriver2.json
codesign -f -s - /private/tmp/AMDRadeonVADriver2
```

Recreate a **local** `AMDRadeonVADriver2.bundle` using the matching Tahoe
bundle's `Info.plist`, put the extracted executable in `Contents/MacOS/`,
sign the bundle ad hoc, and verify it with `codesign --verify --strict` before
any physical test. The tested executable SHA-256 was
`4f7e2a3694f2d18449a99e2ae8acc3ac8017faee1fe1a7ede7ee7d0af2b66641`.
The hash guard in [`970-Radeon-VA-installieren.command`](970-Radeon-VA-installieren.command)
rejects a different binary and a non-`26B131` host. It expects the locally
prepared bundle at `gpu-bundle-candidate/AMDRadeonVADriver2.bundle` next to
the script and the compiled `videotoolbox-frame-probe` at the same level. It
has `--check`, `install` and `restore` modes. Read the script and the technical
record before adapting any path or hash. It is not a prebuilt installer.

The C sources [`videotoolbox-probe.c`](videotoolbox-probe.c),
[`videotoolbox-candidates.c`](videotoolbox-candidates.c),
[`videotoolbox-frame-probe.c`](videotoolbox-frame-probe.c) and
[`dlopen-probe.c`](dlopen-probe.c) are exact copies from the physical test
folder. With a matching Intel-capable SDK and toolchain, the frame probe can
be compiled locally with:

```sh
clang -arch x86_64 -mmacosx-version-min=26.0 \
  tools/video-codec-20261206/videotoolbox-frame-probe.c \
  -framework CoreFoundation -framework CoreMedia -framework CoreVideo \
  -framework VideoToolbox -o /private/tmp/videotoolbox-frame-probe
```

The physical A/B first failed hardware-only H.264 and HEVC sessions, then
created them and encoded one generated frame for each codec with the local
bundle installed. Hardware decoding, longer exports and persistence over
upgrades were not established by that one-frame test.
