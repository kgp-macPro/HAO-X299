#!/bin/zsh -f
set -euo pipefail

here=${0:A:h}
helper_src="$here/org.hao-x299.tcp-prr-guard"
plist_src="$here/org.hao-x299.tcp-prr-guard.plist"
helper_dst=/Library/PrivilegedHelperTools/org.hao-x299.tcp-prr-guard
plist_dst=/Library/LaunchDaemons/org.hao-x299.tcp-prr-guard.plist

if [[ "${1:-}" == remove ]]; then
  print 'Entfernt nur den kuenftigen TCP-Startschutz. Der aktuelle Wert bleibt bis zum Neustart unveraendert.'
  print 'Lokales Administratorpasswort nur hier im Terminal eingeben:'
  /usr/bin/sudo -v
  /usr/bin/sudo /bin/launchctl bootout system "$plist_dst" 2>/dev/null || true
  /usr/bin/sudo /bin/rm -f "$plist_dst" "$helper_dst"
  print 'Startschutz entfernt. Aktueller PRR-Wert:'
  /usr/sbin/sysctl net.inet.tcp.prr
  exit 0
fi
[[ "$#" == 0 ]] || {
  print -u2 'Verwendung: ohne Argument installieren; remove entfernt den Startschutz.'
  exit 1
}

[[ "$(/usr/sbin/sysctl -n kern.osversion)" == 26B131 && "$(/usr/sbin/sysctl -n kern.osrelease)" == 27.2.0 ]] || {
  print -u2 'Unbekannter Kernelstand; nichts installiert.'
  exit 1
}
[[ "$(/usr/sbin/sysctl -n net.inet.tcp.prr)" == 0 ]] || {
  print -u2 'Die heutige Laufzeitprobe ist nicht aktiv; nichts installiert.'
  exit 1
}
/usr/bin/plutil -lint "$plist_src" >/dev/null
[[ ! -e "$helper_dst" && ! -e "$plist_dst" ]] || {
  print -u2 'Ein TCP-Startschutz ist bereits vorhanden; nichts ueberschrieben.'
  exit 1
}

print 'Installiert einen auf Golden Gate 26B131 begrenzten TCP-Startschutz.'
print 'Dieser setzt beim Start nur net.inet.tcp.prr=0; Snapshot und EFI bleiben unberuehrt.'
print 'Lokales Administratorpasswort nur hier im Terminal eingeben:'
/usr/bin/sudo -v
/usr/bin/sudo /bin/mkdir -p -m 755 /Library/PrivilegedHelperTools
/usr/bin/sudo /usr/bin/install -o root -g wheel -m 755 "$helper_src" "$helper_dst"
if ! /usr/bin/sudo /usr/bin/install -o root -g wheel -m 644 "$plist_src" "$plist_dst"; then
  /usr/bin/sudo /bin/rm -f "$helper_dst"
  exit 1
fi
if ! /usr/bin/sudo /bin/launchctl bootstrap system "$plist_dst"; then
  /usr/bin/sudo /bin/rm -f "$plist_dst" "$helper_dst"
  print -u2 'launchd lehnte den Startschutz ab; die neuen Dateien wurden entfernt.'
  exit 1
fi

[[ "$(/usr/sbin/sysctl -n net.inet.tcp.prr)" == 0 ]] || {
  print -u2 'Startschutz gestartet, aber PRR nicht deaktiviert.'
  exit 1
}
print 'Startschutz installiert; PRR ist weiterhin 0. Nach dem naechsten Boot erneut kontrollieren.'
print -- "Rueckfall: /bin/zsh '$0' remove"
