# Device-permission source and references

Original app-scoped HAO code and documentation in this directory are under
the [directory-scoped MIT licence](LICENSE), Copyright (c) 2026 KGP.

## Technique attribution

- **Jeremy Legendre:** [tccplus](https://github.com/jslegendre/tccplus), MIT,
  Copyright (c) 2020 Jeremy Legendre. Its TCC.framework approach is the
  primary technique reference. No tccplus binary is redistributed.
- **Dortania:** [permission troubleshooting](https://dortania.github.io/OpenCore-Legacy-Patcher/TROUBLESHOOT-NONMETAL.html#unable-to-grant-special-permissions-to-apps-ie-camera-access-to-zoom)
  documents the missing-prompt behavior with the relevant AMFI argument.
- **NullMoth Systems / Liberator:** locally reviewed
  [`mac/RuntimeCheck/tcc_grant.m` at `ea74e991b96bd915fe730466247b7d7c90d0534c`](https://github.com/nullmoth/liberator/blob/ea74e991b96bd915fe730466247b7d7c90d0534c/mac/RuntimeCheck/tcc_grant.m),
  SHA-256 `47d4eb066d3ec03d05385b3180ac72d001fd474c8438ca813beb8c083056aaa0`.
  It is an API/signing reference, not vendored source. Its upstream licence
  and notices remain applicable to that upstream implementation. This tool
  does not redistribute its source or binary, its installer or a screen
  recording grant. Our fixed targets, read-only checks and cleanup are
  independently implemented.
- **KGP:** physical X299/MX Brio tests, owner consent and screenshots.
  **Codex:** assisted the local source, diagnosis and verification.

## Literal physical reference and public version

`reference/app-device-consent-physical.m` is the exact source executed on
December 26, with SHA-256
`dfd1aa9cba038a2135c8838ab661e93e70ecb6694a09d66dfc926077419b9554`.
It requires UID 501 and all three installed bundles. The public `consent.m`
uses the logged-in user's UID, validates only the selected app for a grant,
requires `--owner-consent`, and restricts the private-API recipe to `26B131`.
The six app/service pairs and setter ABI are unchanged. Public-wrapper
build/check/refusal tests are not a second physical grant test.

Apple's TCC framework and SDK, and Logitech, OBS and Rogue Amoeba binaries,
are local inputs, retain their own terms and are not distributed here.
