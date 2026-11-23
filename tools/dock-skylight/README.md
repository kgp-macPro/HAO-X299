# SkyLight Dock button state on Golden Gate 26B131

The arm64 Dock checks the full return register for `CGSInputButtonState`. Native Intel SkyLight defines only its low byte on the relevant path. This interface unit makes HAO zero-extend the result for both `CGSInputButtonState` and its `SLSInputButtonState` alias. This is the byte-identical correction from StefanAlMare's pinned GoldenGate-MBP91 reference, generated with the X299 HAO Runtime tools. [Pinned reference](https://github.com/StefanAlMare/GoldenGate-MBP91/blob/551b6c20184b103486b51aa9af90e77a1c874e7e/golden-gate/diagnostics/golden_b_skylight_unit.py)

From the X299 kit root, use `hao_ifunit.py` from HAO Runtime commit `5a7d3fc49758f1555042a5a6f0fb6523a56b124b`. The overlay contains one UUID-bound interface description and no Apple binaries.

```sh
mkdir -p build/dock-skylight
python3 -B tools/dock-skylight/prepare.py /path/to/hao-runtime/tools/hao_ifunit.py build/dock-skylight/overlay
```

Confirm the loaded x86_64 SkyLight UUID is `21acabfab6cc3ec9a3cf6d4d6b637f5a` before applying on a 26B131 test copy. Plan one new unit. The standalone Dock and Option-key experiments address the same UUID path. A joint experiment needs one unit containing all four distinct symbol records. Keep the original snapshot available for rollback. [HAO livepatch backend](../apfs-livepatch/README.md)

In the isolated 26B131 Intel VM the translated call reported six false presses out of six released-button samples in the control. With the installed unit it reported zero. The Dock appeared at the screen edge and showed a magnified Calendar icon with its label. The X299 hardware, its Radeon output and any Safari flicker still require separate verification.
