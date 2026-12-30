# X299 Golden Gate: build paths and reproducibility

**December 24 current graphics step:** the [flicker-free Radeon VII full-sync
record and installation route](DECEMBER-24-FLICKER-FREE-METAL.md) follows
the verified GPU/MPSGraph/scoped RenderBox base. It links the exact-input
builder and native snapshot checks for new and existing installations.
The earlier ring-only trial remains historical; its residual-flicker result
is superseded for the newly tested Radeon VII output.

This page is the entry point for rebuilding the **ASUS WS X299 Sage/10G,
Core i9-7980XE, Radeon VII** configuration. It distinguishes the original
HAO `26B131` image from the later physical System/Data installation. The
[build guide](BUILD.md) contains the original image commands and pinned
inputs; the [fix and source index](FIX-SOURCE-INDEX.md) identifies every later
change and its evidence. Neither document by itself is a one-command rebuild
of today's installed snapshot.

## Choose the result you intend to reproduce

| Goal | Start here | What is established |
| --- | --- | --- |
| Rebuild the **initial** X299 Golden Gate image from local Apple inputs | Follow [the pinned Intel build guide](BUILD.md) in order, then [first-boot checks](FIRST-BOOT.md). | The original physical X299 installation and its input, collection, image and EFI records are documented. A second independent clean-machine rebuild has **not** completed. |
| Rebuild a **specific later fix** on a backed-up X299 test installation | Select the row in the [fix/source index](FIX-SOURCE-INDEX.md), follow that row's source and build link, and compare its named physical evidence. For HAO Runtime source deltas, apply the [ordered patch chain](../patches/README.md) to its stated December 3 base. | Some rows are reproducible recipes; others publish source or an observation but still lack a complete source-to-binary/deployment chain. The index labels them separately. |
| Add the **Radeon VII ring-sync** trial to a verified X299 desktop | Follow the [last stage of the X299 build guide](BUILD.md#optional-radeon-vii-metal-ring-sync-after-mpsgraph-and-scoped-renderbox) after the exact MPSGraph and scoped RenderBox checks. | One physical X299 snapshot showed substantial but incomplete flicker improvement; this is a separate three-file Metal update, not an initial-image or 48-hour result. |
| Rebuild the **entire current** physical installation from a blank disk | There is no verified single path yet. Use the initial image guide and the source index as separate records. | The later Runtime, RenderBox, WindowServer, Control Center and System/Data snapshot changes have not been independently replayed together and signed off as one image. |
| Port HAO to a different board or GPU | Use [HAO Graphics Stacks](GRAPHICS-STACKS.md) for a board-specific path; new Z790 users begin with [downloads, prerequisites and AI-assisted preparation](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/START-HERE.md). | The X299 EFI, Vega donor overlay and BootKC repair offsets are not a transferable Z790 or Navi 21 build. |
| Continue mnfesq's **ZBook Fury 17 G7 / UHD 630** graphics build | Use the [public ZBook handoff](ZBOOK-UHD630-BUILD.md) and its two local source helpers. | Exact GPU-role registration and installed-file checks, plus the final scoped RenderBox/Full-Sync native snapshot route. Tahoe-host offline completion is confirmed; use the reviewed original X299 assembly with the completed UHD 630 role. New-image/KC compatibility and physical target tests remain pending; retain the working ZBook EFI. |

For other GPUs, the [Graphics Stacks fresh-build and existing-snapshot
map](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
locates the family GPU role, BootKC/EFI gate and current final scoped
RenderBox/Full-Sync stage. The X299's Core i9-7980XE has no Intel iGPU;
its Radeon VII image recipe cannot install an Intel HD/UHD role by changing
a graphics name or copying an EFI.

## Ordered path for the initial X299 image

1. **Pin source and Apple inputs.** [Set up the source](BUILD.md#set-up-the-source)
   at HAO Patcher `b3367205`, HAO Runtime `5a7d3fc`, Golden Gate `26B131`
   and Tahoe `25G342`. Fetch the historical Git commits by their full hashes
   before checkout, as the guide now shows. Verify the IPSW, installer, KDK,
   OpenCore and recovery inputs against the recorded pins.
   **Before `make -j8`, run the [Runtime pin check](BUILD.md#check-the-runtime-pin-before-compiling).**
   Cloning the Runtime or opening its pinned README does not select the
   required local checkout.
2. **Produce board-specific inputs.** Follow [input production and EFI
   staging](BUILD.md#produce-and-register-the-x299-inputs). Keep the Tahoe
   Vega 20 donors, locally built HAO helpers and private X299 EFI together
   with their actual HAO lock-row hashes. The missing upstream Runtime
   archive is handled as a named local variant with a public HAO-owned
   [source archive and ledger](BUILD.md#the-missing-hao-runtime-release-asset),
   not as the unavailable canonical release asset. Check the separate
   [KDK, firmlink and PatcherSupportPkg staging rows](BUILD.md#check-the-three-staging-support-inputs)
   before `golden-run`.
3. **Link and bind the kernel collection.** Use the [measured kernel repair
   chain](KERNEL-REPAIRS-26B131.md) and its matching IntelCommpage ABI. The
   bootstrap BootKC is an input to repairs, not a bootable result. Bind the
   OpenCore repairs to the **final image's own** BootKC.
4. **Assemble the image and EFI.** Follow [file-backed assembly and checks](BUILD.md#assemble-and-verify)
   in the Tahoe Recovery VM, then inspect the [release-candidate record](../evidence/release-candidate.json).
   The QEMU EFI and physical MacPro7,1 EFI have different roles.
5. **Transfer and boot on the dedicated SSD.** Follow the [measured physical
   transfer sequence and its stated reproduction boundary](BUILD.md#transfer-the-initial-image-to-a-dedicated-x299-test-disk),
   then the [physical first-boot checks](FIRST-BOOT.md). The repository does
   not yet provide a general whole-disk write command for a new X299 machine.
   The Z790 / ADATA-specific transfer is documented separately in
   [HAO Graphics Stacks](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD-PATH.md).

This is the most coherent published path for the **initial** build. The
[input variant ledger](../evidence/input-variants.json) and
[kernel repair record](../evidence/kernel-repair-chain-26B131.json) make its
local differences explicit. A complete independent replay of every input
and exact final byte on another X299 remains an open verification task.

## How later fixes relate to that image

The physical machine advanced by separate, reversible tests after the
initial assembly. For each change, the [fix/source index](FIX-SOURCE-INDEX.md)
gives its source, build procedure or known source gap, and the precise
hardware result. The [HAO Runtime patch order](../patches/README.md) applies
to the audited **December 3** Runtime source, which is not the original
`5a7d3fc` source tree. RenderBox and WindowServer corrections have their own
input and snapshot records. A successful individual test does not certify
the combined current installation as a new from-scratch image recipe.

The remaining work for a single reproducible **current** build is concrete:
rebuild the later Runtime source chain and each source-only helper from
published inputs, assemble them into one declared System/Data image, bind
its BootKC and EFI, and compare that result with a fresh physical boot. The
[source index status column](FIX-SOURCE-INDEX.md) tracks which of those
components have an executable recipe and which still have only source or
an observed record. Until that replay succeeds, use the initial image
instructions for the initial image and the individual fix guides for their
own tested snapshots.
