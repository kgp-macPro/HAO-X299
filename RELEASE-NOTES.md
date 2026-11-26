# HAO-X299 v0.1.0-experimental.3

**Geekbench 7 now completes Metal and OpenCL on the Radeon VII, and Cinebench 2024.1 completes a full Redshift GPU render over Metal.** On the same physical Intel X299 running macOS 27.2.1 Golden Gate (`26B131`), the Core i9-7980XE also completed both suites' single- and multi-core tests. These runs exercise the CPU, two GPU compute APIs, and GPU rendering.

## What changed

- **Metal on Radeon VII.** During Geekbench's Background Blur workload, MPSGraph requested a shared placement heap on the discrete Radeon VII, and Metal rejected the allocation. The Radeon Metal userspace helper uses private storage for the heap and its associated buffers at the two affected allocation sites. The original Geekbench app completed all eleven Metal workloads on XID 219510. Separate hardware checks matched 256 RGBA pixels and 64 compute values against the CPU reference.
- **OpenGL and OpenCL.** An x86_64 subtype adjustment to the Radeon OpenGL plug-in restored accelerated RGB8 and RGB10 contexts. The OpenCL overlay retains Golden Gate's native frontend and restores the AMD compiler chain and CVMS services from Tahoe `25G342`. A test kernel compiled and ran through those services on the Radeon VII, with all 256 output values matching the reference.
- **RadeonBoost.** Enabling RadeonBoost was the only EFI change between the two Geekbench 7.1.0 Metal runs on XID 219510. The score rose from **54,600 to 66,929 (+22.6%)**. Background Blur rose from 54.9 to 74.9 images/s. An OpenCL comparison with and without RadeonBoost on the same snapshot is pending.
- **Final Cut Pro Creator Studio 13.0 (460023).** In the hardware test on XID 211445, a separate Dock launcher with local administrator authorisation opened the Apple-signed Intel app. Import, timeline playback and H.264/AAC export passed. All 5,121 video frames in the export decoded successfully. The regular app launch still hits the `dyld` path-resolution error. Hardware encoding was unverified.

## Physical X299 results

ASUS WS X299 Sage/10G, Core i9-7980XE (18 cores, 36 threads), 128 GB DDR4 and AMD Radeon VII (16 GB). The benchmarks ran on Golden Gate 27.2.1 (`26B131`), snapshot XID 219510 on the Samsung 970 PRO, with RadeonBoost enabled.

| Benchmark | CPU single-core | CPU multi-core | Radeon VII Metal | Radeon VII OpenCL |
| --- | ---: | ---: | ---: | ---: |
| Geekbench 7.1.0 AVX2 | 1,419 | 14,776 | **66,929** | **54,120** |
| Cinebench 2024.1 | 69 | 1,482 | **4,658** (Redshift GPU render) | — |

[Hardware screenshots](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.3/screenshots/README.md#november-26-radeon-vii-benchmarks-and-final-cut-pro) · [Hardware results and release checks](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.3/evidence/november-26-radeon-results.json)

## Release verification

The OpenGL/OpenCL and MPSGraph builders were rerun on physical Golden Gate 26B131 using the pinned local inputs and the Intel toolchain. The rebuilt payloads were staged and signature-checked locally. On the existing XID 219510 installation, the release checks passed accelerated RGB8 and RGB10 contexts, the 256-word OpenCL readback, Metal render and compute readbacks, the private-heap blit and the small MPSGraph workload. The score table and the Final Cut results are from the archived November 26 runs.

## Next work

The next priority is the Liquid Glass rendering fault that causes intermittent toolbar flicker and dark patches in the Dock. The first failing pass in the live WindowServer remains open. Hardware video decoding and the regular Final Cut launch also remain open.

## Release assets

- `HAO-X299-0.1.0-experimental.3.tar.gz` contains the X299 sources and build tools, sanitised EFI template, documentation, approved screenshots and selected hardware evidence.
- `HAO-X299-0.1.0-experimental.3.tar.gz.sha256` contains the archive checksum.

Use local Apple inputs, your own SMBIOS values and the EFI patches bound to your BootKC. [Build guide](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.3/docs/BUILD.md) · [EFI guide](https://github.com/kgp-macPro/HAO-X299/blob/v0.1.0-experimental.3/efi/README.md)

This hardware update builds on lythka and the HAO contributors' build, boot and Intel runtime work and on StefanAlMare's desktop work adapted for X299. [Previous pre-release and credits](https://github.com/kgp-macPro/HAO-X299/releases/tag/v0.1.0-experimental.2)
