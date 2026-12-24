# December 23 Radeon VII Metal ring-sync trial

**December 24 current graphics step:** the [flicker-free Radeon VII full-sync
record and installation route](DECEMBER-24-FLICKER-FREE-METAL.md) follows
the verified GPU/MPSGraph/scoped RenderBox base. It links the exact-input
builder and native snapshot checks for new and existing installations.
The earlier ring-only trial remains historical; its residual-flicker result
is superseded for the newly tested Radeon VII output.

**Physical result on the owner's X299, Golden Gate `26B131`, Radeon VII
`1002:66af`: a substantial but incomplete reduction in Glass flicker.**
The [source builder, exact offline hashes and test procedure](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/AMD-RINGSYNC-TRIAL.md)
are maintained in HAO Graphics Stacks. The upstream CoreDisplay Scanout and
Assembly frame-tracking idea comes from the [Liberator Community Kit in issue
88](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840),
whose source is PolyForm Noncommercial 1.0.0. Its source, embedded shader and
derived binary stay in the local build area, not these MIT repositories.

## Exact snapshot and installed scope

The owner applied the local three-file `--installer --live` overlay as HAO
patch `hao-20261223-024120` and rebooted into
`com.apple.bless.96E50264-9C64-44B3-8AF6-44DDA362E298`, XID `925717`.
The previously stable scoped-RenderBox snapshot
`com.apple.bless.EA7E5B6E-9D56-490F-9996-BAA7E02F5F22`, XID `856185`,
remains the fallback. The installer reported exactly three writes under
`AMDRadeonX5000MTLDriver.bundle`:

| File in `Contents/` | Installed SHA-256 |
| --- | --- |
| `MacOS/AMDRadeonX5000MTLDriver` | `34374c2b031e48c3a27c6084678df10dfabb48d3b90c7fe4d82fccd087e9ab29` |
| `Frameworks/libHAORingSync.dylib` | `cf8a7749d65289b0ad186bcb1d39000d80c7904f8d759e67d3af2b1d1e4c3b0e` |
| `_CodeSignature/CodeResources` | `e3096cc07f4e0d20b303f8f70994e51b6d8bb12090ab0fb83208933e34eb4ac8` |

The installed full bundle matched the generated **12/12** file inventory and
passed `codesign --verify --deep --strict`. The WindowServer log contained
`hao-ringsync: scoped GFX9 WindowServer hooks installed (encoder 1 commit 1)`.
The three scoped RenderBox hashes remained unchanged:

| RenderBox file | SHA-256 |
| --- | --- |
| `RenderBox` | `5069067b4d75ba1c4abb4f159ea4b7dd3369bf0a07bd0e6d1837c8403791a9bb` |
| `rbfix.dylib` | `5cc11bf5a0fd3907535e42e7cd82e7e94c9041e4ae08fffcf09c0d65e63bb20f` |
| `_CodeSignature/CodeResources` | `9b931fe2061e87107f2e91f72be486501ac0c35c3ec7c4f0061099c601b59d1f` |

HAO reported that creating an extra named snapshot *before* writing was not
permitted. It still created and selected the new boot snapshot. The fallback
boot snapshot and HAO patch backup must be checked before any revert.

## What changed in use

With transparency enabled, the owner reports that apps and Dock stay stable,
with no visible flicker or shimmer. System Settings > Appearance now runs
stably and no longer starts the flicker. Spotlight still triggers flicker,
mainly within Spotlight, and occasionally in AppleMonitorCenter and Magic
EFI Plus at a lower frequency. Other menu bar windows may switch
transparency three or four times after opening and then settle. All tested
apps work. These are direct user observations after the first boot; the new
Metal snapshot has no extended-uptime or full GPU regression result yet.

## Reduce Transparency accessibility workaround

For a flicker-free view in the tested UI on this **Radeon VII/X299**, open
**System Settings → Accessibility → Display → Reduce Transparency** and turn
the switch **on**. In a German-language interface, the path is
**Systemeinstellungen → Bedienungshilfen → Anzeige → Transparenz reduzieren**.
The owner toggled the switch on and off three times on the same boot of
ring-sync XID `925717`. With it on, no visible flicker remained in the
tested UI, including Spotlight and Apps. With it off, the flicker returned.
The change took effect immediately without a restart or System snapshot
change. With the switch on, the Dock, menu bar and affected window
backgrounds appeared dark and opaque instead of transparent. To restore
the Glass appearance, turn the same switch off.

This is a **reversible display workaround**, not a repair of the live
transparency path. On the same X299, **Increase Contrast** at that same
Settings location reduced the intensity of the Apps background changes but
did not eliminate them. Neither observation qualifies another GPU or
establishes a fix for every application or future macOS build.

The [December 20 scoped RenderBox correction](DECEMBER-20-SCOPED-RENDERBOX.md)
was preserved byte for byte. Its earlier long-uptime stability result belongs
to XID `856185`; this new trial does not inherit that duration. The [Graphics
Stacks card index](https://github.com/kgp-macPro/HAO-Graphics-Stacks#graphics-cards-and-test-status)
keeps other AMD and Intel candidates at their own offline or hardware test
depth. Dogansan has separately [reported booting the RX 6800 XT ring-sync
trial](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/navi21-z790-ringsync-physical-26b131.json),
with HDR active and Geekbench 7 Metal `132,877`; flicker still occurs and its
degree of change is not yet known.
