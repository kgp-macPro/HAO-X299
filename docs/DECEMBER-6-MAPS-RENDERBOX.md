# December 6, 2026: Maps recovery on the physical Radeon VII X299

This is a result from one ASUS WS X299 Sage/10G with a Radeon VII running
macOS 27.2.1 Golden Gate (`26B131`). It records the physical A/B sequence;
experimental.4 has not been released.

## The failure and the comparison

Maps had previously displayed a 3D view of Berlin's Fernsehturm. On December
6 it developed intermittent startup failures at a SwiftUICore first-layout
site. The failure reproduced on the Liberator shader candidate and on the
earlier XID `465063` widget baseline without that shader. This ruled out the
shader variant as the sole trigger. Resetting and restoring the saved Maps
window state did not provide a repeatable correction.

The runtime log showed that the guarded global Radeon VII RenderBox adapter
was activating in the Maps process. We built a narrower variant that keeps
the adapter active for the other processes, but returns before installing its
RenderBox correction when the executable is
`/System/Applications/Maps.app/Contents/MacOS/Maps`.

## Physical candidate and result

The new candidate was built from the shader baseline XID `490063`. The
read-only file plan listed exactly three changed RenderBox framework files:
the framework executable, its code signature resource and `rbfix.dylib`.
The Liberator shader library was inherited unchanged; EFI, the Maps app and
user data were not altered for this snapshot.

The deployed System snapshot is XID `493596`, UUID
`67C571FF-0FBA-4858-8DFC-8A99339432B9`. The postboot check confirmed this
snapshot active and verified all 1,939 registered System files. The runtime
log then reported `HAO X299 global RenderBox skipped process=Maps`. The owner
confirmed that Maps searches, map movement and repeated openings work, while
the widgets remain functional. XID `490063` remains the direct snapshot
fallback; XID `465063` is the earlier verified widget baseline.

This is a process-specific compatibility result. Spotlight and
AppleMonitorCenter still flicker, including with the separate Liberator
shader variant. The physical result does not establish a general fix for
other GPUs or a completed experimental.4 release.

On December 7, a separate shaderless stability candidate, XID `507545`,
retained this exact Maps helper while restoring the original RenderBox shader
library. Its postboot file verification passed. A fresh Maps interaction test
on XID `507545` remains pending; the Maps results above were observed on XID
`493596`.
