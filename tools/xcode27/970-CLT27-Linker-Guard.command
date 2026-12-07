#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
source_dir="$base/clt-linkguard"
live='/Library/Developer/CommandLineTools'
guard_dir="$live/usr/libexec/hao-linker-guard"
backup="$base/clt-linkguard-backup"
old_cfg='b81512c46409580bc02a223d30106ddaf0a3b0ee039fb07c422f8109fc4fa634'
new_cfg='61d6a3a56d10bcc368a82bc5ac5ae38b1592bcd997e40b95eefaf2afa347dd43'
guard_hash='26807d55314a61ce0b66f9c19235a750fa182cd128a7e99164311395c584a427'
linker_hash='d8f32bec8726db6945111b6951dabaa07f70f6f52222dfd2888bce9cc04cc986'

die() { print -u2 "Abbruch: $*"; exit 1; }
hash() { /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{ print $1 }'; }
check_hash() {
  [[ -f "$1" ]] || die "Datei fehlt: $1"
  [[ "$(hash "$1")" == "$2" ]] || die "Prüfsumme abweichend: $1"
}
require_root() { [[ $EUID -eq 0 ]] || die 'Bitte im eigenen Terminal mit sudo starten.'; }
replace() {
  local from="$1" to="$2" mode="$3" stage="${2}.hao-stage.$$"
  /usr/bin/install -o root -g wheel -m "$mode" "$from" "$stage"
  /bin/mv -f "$stage" "$to"
}
check_source() {
  check_hash "$source_dir/clang.cfg" "$new_cfg"
  check_hash "$source_dir/clang++.cfg" "$new_cfg"
  check_hash "$source_dir/ld" "$guard_hash"
}
check_base() {
  check_hash "$live/usr/bin/ld" "$linker_hash"
  check_hash "$live/usr/bin/clang.cfg" "$old_cfg"
  check_hash "$live/usr/bin/clang++.cfg" "$old_cfg"
  [[ ! -e "$guard_dir" ]] || die "Guard-Pfad existiert bereits: $guard_dir"
}
check_guarded() {
  check_hash "$live/usr/bin/ld" "$linker_hash"
  check_hash "$live/usr/bin/clang.cfg" "$new_cfg"
  check_hash "$live/usr/bin/clang++.cfg" "$new_cfg"
  check_hash "$guard_dir/ld" "$guard_hash"
}
check_backup() {
  check_hash "$backup/clang.cfg" "$old_cfg"
  check_hash "$backup/clang++.cfg" "$old_cfg"
}
restore_files() {
  check_backup
  replace "$backup/clang.cfg" "$live/usr/bin/clang.cfg" 644
  replace "$backup/clang++.cfg" "$live/usr/bin/clang++.cfg" 644
  /bin/rm -f "$guard_dir/ld"
  /bin/rmdir "$guard_dir"
}

case "${1:-}" in
  --inspect)
    check_source
    check_base
    [[ ! -e "$backup" ]] || die "Sicherungsverzeichnis existiert bereits: $backup"
    print 'Nur-Lese-Dateiplan: zwei Clang-Konfigurationen erhalten einen Intel-Linker-Guard.'
    print "  clang.cfg und clang++.cfg: $old_cfg -> $new_cfg"
    print "  usr/libexec/hao-linker-guard/ld: neu -> $guard_hash"
    print 'Der Guard startet nur den 27.2-Linker im HAO-Interpretermodus.'
    print 'EFI, Snapshot, Xcode-Auswahl und Xcode-App bleiben unverändert.'
    ;;
  --deploy)
    require_root
    check_source
    check_base
    [[ ! -e "$backup" ]] || die "Sicherungsverzeichnis existiert bereits: $backup"
    /bin/mkdir -p "$backup" "$guard_dir"
    /bin/cp -p "$live/usr/bin/clang.cfg" "$backup/clang.cfg"
    /bin/cp -p "$live/usr/bin/clang++.cfg" "$backup/clang++.cfg"
    check_backup
    armed=1
    trap 'if [[ ${armed:-0} == 1 ]]; then print -u2 "Guard unvollständig; stelle Konfiguration zurück."; restore_files; fi' EXIT
    replace "$source_dir/ld" "$guard_dir/ld" 755
    replace "$source_dir/clang.cfg" "$live/usr/bin/clang.cfg" 644
    replace "$source_dir/clang++.cfg" "$live/usr/bin/clang++.cfg" 644
    check_guarded
    armed=0
    trap - EXIT
    print 'Linker-Guard für Intel CLT 27.2 installiert und geprüft.'
    print 'HAO übersetzt nur den Linker im Interpretermodus; Compiler und SDK bleiben 27.2.'
    ;;
  --verify)
    check_guarded
    print 'Installierter Linker-Guard und beide Clang-Konfigurationen stimmen mit dem geprüften Plan überein.'
    ;;
  --restore)
    require_root
    check_guarded
    restore_files
    check_base
    print 'Linker-Guard entfernt; CLT 27.2 bleibt installiert.'
    ;;
  *)
    print -u2 'Nutzung: 970-CLT27-Linker-Guard.command --inspect | --deploy | --verify | --restore'
    exit 64
    ;;
esac
