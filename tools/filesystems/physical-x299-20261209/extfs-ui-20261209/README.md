# extFS main-window follow-up: source delta

These are byte-identical copies of the two Objective-C source files compiled for the local XID `573426` candidate, with [SHA-256 checksums](SHA256SUMS). The earlier [XID `553329` filesystem A/B source](../README.md) already guarded the missing `DMManager checkUEFIWindowsBootSupport:` selector and excluded the extFS menu process. This follow-up adds the extFS main `FSApp` executable to **both** exact-path lists. The [technical result and limits](../../../../docs/DECEMBER-9-PARAGON-ESP-UPDATE.md) record the booted snapshot and app evidence.

| File | Change relative to the earlier source |
| --- | --- |
| [`DMManagerCompat-FSApp.m`](DMManagerCompat-FSApp.m) | Adds the exact `FSApp` executable path to the process-scoped selector guard. The guard adds a method only when Apple's method is absent, and reports Windows UEFI boot support unavailable. |
| [`StatusRenderBoxFix-FSApp.m`](StatusRenderBoxFix-FSApp.m) | Adds the exact `FSApp` executable path to the Radeon VII RenderBox adapter's exclusion list. |

The companion `DestinationRead.m`, `WeatherASTCEnable.m`, `astc-radeon-adapter.m` and `RenderBoxSpecialization.inc` sources remain in [`../renderbox/src`](../renderbox/src). The local build used those files with these two replacements, the owner's Xcode/SDK paths and a locally obtained matching Apple RenderBox framework. The compiled `rbfix.dylib`, Apple framework, signatures, Paragon software and deployment receipts are not distributed. This folder is audit source, not a standalone installer or a portable build recipe.

The new KGP/HAO-X299 source in this folder is offered under the parent [MIT license](../LICENSE). Apple and Paragon components keep their own terms.
