# Golden Gate Brave hidden-start guard

These are byte-for-byte copies of the local per-user
[`brave-guard.zsh`](brave-guard.zsh) and
[`com.hao-x299.brave-guard.plist`](com.hao-x299.brave-guard.plist) that were
tested on the physical X299. The [app compatibility record](../../docs/APP-COMPATIBILITY.md)
describes the visible result. The guard handles a particular hidden Brave
startup on `26B131` that omitted `--disable-features=AperitifHelpers` after a
YouTube web-app launch. It only acts during the first five minutes of a GUI
login, and only on the Golden Gate profile's hidden
`--no-startup-window` process. It leaves visible/manual browser processes
alone. Controlled reproduction and later real replacements were observed;
this guard does not resolve every later Brave launch failure.

The source intentionally retains the owner's historical `/Users/kgp` paths
so that readers can audit the exact tested logic. On another account, change
the profile, log and LaunchAgent script paths **before** installing anything.
The source is an example of a per-user workaround, not a HAO Runtime or EFI
fix. Removing the LaunchAgent and script reverses it without changing Brave's
application bundle or the System snapshot.
