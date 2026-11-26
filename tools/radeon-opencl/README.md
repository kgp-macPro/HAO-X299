# Radeon VII OpenGL and OpenCL overlay for 26B131

The overlay keeps the native Golden Gate OpenCL frontend. It adapts the Radeon OpenGL plug-in from the X299 assembly and restores the AMD compiler chain from Intel Tahoe 25G342. It targets Radeon VII on the tested X299 configuration.

## Build in a local staging directory

Use Python 3.12 or later, macOS signing tools, the original x86_64h Radeon OpenGL bundle from the 26B131 X299 assembly, and the mounted Intel 25G342 donor. The target root must also contain the 26B131 `SystemVersion.plist`. The Tahoe cache directory must contain the x86_64h dyld cache family and a matching `SystemVersion.plist`.

Obtain `tools/cache-dylib/cache_dylib.py` and its sibling `dsc.py` from the [pinned HAO Patcher revision](https://github.com/lythka/hao-patcher/tree/b3367205d7244fb4289a186cb487fea3f3a40235/tools/cache-dylib). The builder checks their hashes and the [qualified driver and compiler input hashes](../../evidence/radeon-opencl-26B131.json).

```sh
python3 -IB tools/radeon-opencl/prepare.py /path/to/new/opencl-overlay \
  --target /path/to/26B131-x299-system \
  --donor /path/to/25G342-system \
  --cache /path/to/25G342-cache-directory \
  --extractor /path/to/hao-patcher/tools/cache-dylib/cache_dylib.py
```

The builder stages 30 files under the new output directory. It checks the file inventory, verifies the donor CVMServer signature, validates both LaunchAgent plists and signs the modified copies locally. The output manifest records SHA-256 hashes. Locally signed outputs can differ from the archived hardware-build hashes. Files produced from the local systems remain local.

The OpenGL plug-in and three AMD compiler binaries use the x86_64 CPU subtype in the resulting overlay. The compiler path includes AMDIL, the CLVM AMDIL plug-in, AMD headers and runtime bitcode, the 3425AMD OpenCL/LLVM providers, CVMServer, CVMCompiler and both compiler LaunchAgents. See the [build and snapshot workflow](../../docs/BUILD.md).

## Hardware acceptance

Compile and run the probes in the signed-in desktop session on the test system booted with the overlay.

```sh
clang -Wno-deprecated-declarations tools/radeon-opencl/cgl-probe.c \
  -framework OpenGL -framework CoreGraphics -o /tmp/hao-cgl-probe
clang -Wno-deprecated-declarations tools/radeon-opencl/opencl-readback.c \
  -framework OpenCL -o /tmp/hao-opencl-readback
/tmp/hao-cgl-probe
/tmp/hao-opencl-readback
```

The archived hardware test on XID 211445 obtained accelerated RGB8 and RGB10 contexts on the Radeon VII. The default OpenCL probe selected the Radeon VII Compute Engine as a GPU, compiled a kernel through the normal system services and compared 256 words against the CPU result. All matched. The release-preparation rerun passed on the existing XID 219510 installation. [Hardware results and release checks](../../evidence/november-26-radeon-results.json)
