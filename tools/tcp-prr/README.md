# TCP PRR divide-fault mitigation: exact local source

Repeated physical kernel panics on `26B131` trapped at `_tcp_prr_update + 0xb2`
on a zero divisor. The reversible mitigation disables `net.inet.tcp.prr`
for the exact `26B131` / Darwin `27.2.0` kernel. These three files are
byte-for-byte copies of the local December 4 launchd source:

- [`org.hao-x299.tcp-prr-guard`](org.hao-x299.tcp-prr-guard): checks the build,
  reads the current value and sets `net.inet.tcp.prr=0` only from `1`.
- [`org.hao-x299.tcp-prr-guard.plist`](org.hao-x299.tcp-prr-guard.plist): root
  LaunchDaemon that runs the guard at load.
- [`970-TCP-PRR-Startschutz.command`](970-TCP-PRR-Startschutz.command): guarded
  installer and `remove` rollback for those two files. It requires the runtime
  probe to have `prr=0` already before installation.

The physical log and trial boundaries are in the
[experimental.4 progress record](../../docs/EXPERIMENTAL-4-PROGRESS.md#physical-progress-after-experimental3).
The separate three-entry EFI/kernel byte-patch candidate was booted in a
limited A/B, but its rare branch was not proven and it is **not** the runtime
mitigation here. Games/`gamed` remains limited. A future macOS kernel may
change this path; the helper intentionally does nothing on a different build.
The launchd script is machine-state-dependent and should be inspected and
adapted before use on another installation.
