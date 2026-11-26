# Radeon VII MPSGraph heap compatibility for 26B131

In Geekbench 7, Background Blur aborted when MPSGraph requested a shared placement heap on the discrete Radeon VII. The helper selects private storage for the two affected operations. It checks the MPSGraph image UUID and call-site offsets, the Radeon VII device name, and the lack of unified memory. The second adjustment applies only to buffers allocated from a heap marked by the first adjustment.

## Build in a local staging directory

Use macOS signing tools, Python 3.12 or later, an Intel-capable Apple Clang and macOS SDK. Supply the unmodified Radeon Metal bundle used by the 26B131 X299 assembly. The builder checks the original driver UUID and load-command padding, and derives the UUID of the known patched driver before signing. The driver loads the helper through a weak bundle-relative dependency. [Hardware payload hashes and UUIDs](../../evidence/radeon-mpsgraph-26B131.json)

```sh
python3 -IB tools/mpsgraph-heap/prepare.py /path/to/new/mpsgraph-overlay \
  --bundle /path/to/original/AMDRadeonX5000MTLDriver.bundle \
  --clang "$(xcrun --find clang)" --sdk "$(xcrun --show-sdk-path)"
```

Use the manifest to identify the three changed files in the locally signed bundle. The helper and bundle are verified with `codesign`; the Apple driver and signed outputs are local build material. See the [build and snapshot workflow](../../docs/BUILD.md). The [OpenGL/OpenCL overlay](../radeon-opencl/README.md) has a separate manifest.

## Hardware acceptance

The included probe exercises a private placement heap and a small MPSGraph workload. Build and run it in the signed-in desktop session on the test installation.

```sh
clang -fobjc-arc tools/mpsgraph-heap/heap-probe.m \
  -framework Foundation -framework Metal -framework MetalPerformanceShadersGraph \
  -o /tmp/hao-heap-probe
/tmp/hao-heap-probe private
/tmp/hao-heap-probe graph
```

The `shared` argument is the negative reproducer. Metal may abort the isolated probe when asked for a shared placement heap on this device. The small graph and heap probe complement the [Metal render and compute readback](../metal-readback.swift) and the complete original Geekbench 7 Metal run.

The original Geekbench 7 app completed all eleven Metal workloads on XID 219510. The hardware verification also returned 256 correct RGBA pixels and 64 correct compute values. The release-preparation rerun passed the private-heap blit and graph tests on that existing installation. [Hardware results and release checks](../../evidence/november-26-radeon-results.json)
