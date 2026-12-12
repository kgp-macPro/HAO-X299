# Recreate the Control Center interface set for Golden Gate 26B131

Control Center's Swift key-path crash persisted after replacing the two HAO runtime libraries in System snapshot XID `402935`. In XID `408224`, adding a **matched set of 1,895 HAO interface-unit and thunk files** let the panel open with working Wi-Fi and Bluetooth controls. The separate Wi-Fi/Bluetooth **menu bar images were still blank** and required the later [Radeon VII RenderBox status profile](../renderbox/profiles/README.md). [Physical A/B record](../../docs/DECEMBER-5-BREAKTHROUGH.md).

The source of 1,893 files is the public [HAO Runtime `v0.0.1-beta.1` release](https://github.com/lythka/hao-runtime/releases/tag/v0.0.1-beta.1), asset `hao-runtime-26B131-497f12609b76-fold-witness-public.tar.gz`, SHA-256 `bbf6d6674ec20895a9fa7253973e9fd327b558d39ff16320f3b9a7f0fdd69070`. It contains 1,892 UUID-named interface units and three signed `.thunks` libraries. Its 26B131 unit UUIDs were compared with the running x86_64 shared cache `262FA161F25B34F2B18BC7ED4369D620`. The X299 retained the existing locally corrected **SkyLight** and **Foundation** units in place of the release versions at the same two UUIDs. Those corrections are related to the [published desktop interface work](../desktop-profile/README.md), but the full merged units retain the other records from the HAO release.

Only **five records** differ between the public release units and the final two local units:

| UUID | Record changes in the tested merged unit |
| --- | --- |
| `21acabfab6cc3ec9a3cf6d4d6b637f5a` (SkyLight) | `_CGSInputButtonState`, `_SLSInputButtonState`, `_CGSInputModifierKeyState` and `_SLSInputModifierKeyState` are `TYPED C` instead of the release's `TYPED B`. |
| `5119c02feccd3c209858a2d9e725c718` (Foundation) | The `DateComponents` initializer uses the documented `TYPED K` stack layout in place of the release thunk row. |

The [source-only generator](prepare_interfaces.py) extracts the exact release archive into a **new output directory**, makes only those five record substitutions with HAO's own `hao_ifunit.py`, and checks every output file against the [1,895-entry SHA-256 manifest](../../evidence/controlcenter-if-merged-26B131-sha256.json). It does not install a library, modify the EFI or select an APFS snapshot. Obtain the asset yourself from the release page and use the pinned HAO Runtime source from [the build guide](../../docs/BUILD.md#set-up-the-source):

```sh
python3 -B tools/controlcenter/prepare_interfaces.py \
  /path/to/hao-runtime-26B131-497f12609b76-fold-witness-public.tar.gz \
  /path/to/pinned-hao-runtime/tools/hao_ifunit.py \
  /path/to/new-output-if
```

For read-only verification of the release archive and an already prepared directory:

```sh
python3 -B tools/controlcenter/verify_payload.py \
  /path/to/hao-runtime-26B131-497f12609b76-fold-witness-public.tar.gz \
  --merged-dir /path/to/new-output-if
```

Both commands were run against the retained release archive and the original local merged directory; all 1,895 output hashes matched the XID `408224` manifest. The manifest's own SHA-256 is `053f457cad3eeac0654cffab130f2cedb01c7c3baa83cb395dbba50c079bebc1`. The tested location in the System image was `/usr/lib/hao/if/`. These tools deliberately stop at local preparation/verification: a general deployment recipe for a new sealed System snapshot and a full source-to-binary rebuild of the two HAO runtime libraries are separate tasks. Do not copy the files over a live sealed system. For this X299 test, the active runtime libraries had SHA-256 `269505b8583877b784347288776014479c8a860712478f2596c3c24227ffd752` (`libhao.dylib`) and `0b650c17828761c7096b182429020b15e0f49b56d2bc75b96f2af7e01183b284` (`libhao_identity.dylib`). A different runtime or shared-cache UUID needs its own audit and test.

The release payload and HAO interface writer are by [lythka and the HAO contributors](https://github.com/lythka/hao-runtime). The two local X299 record corrections, generator, hash manifest and physical test are documented here for review; no Apple system files or HAO release binaries are copied into this repository.
