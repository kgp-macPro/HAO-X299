# Xcode 27.2 / CLT 27.2 source and probes

Read the [December 7 physical X299 build and installation record](../../docs/DECEMBER-7-XCODE27-INTEL.md) before using these files. The record pins Apple, HAO, Xxz and Swift Build inputs, explains the four staged CLT changes and their rollback order, and separates tested functions from open work.

This directory contains only KGP/Codex launcher and guard source, the tiny C and Swift test projects, and hash-checked CLT candidate/install/proof scripts. It contains **no** Apple executable, SDK, icon, XIP, CLT package or HAO binary. The original owner screenshots are in the [evidence gallery](../../screenshots/README.md#december-7-xcode-272-and-installed-intel-command-line-tools).

`prepare-clt27-candidates.command` creates candidates in a private `XCODE27_WORKDIR` from your own pinned Apple and HAO inputs. The `970-CLT27-*.command` scripts check exact original and candidate hashes before changing any installed CLT file and retain the original files or links for rollback. `970-CLT27-Gesamtnachweis.command` is the normal-Terminal proof shown in the screenshot.
