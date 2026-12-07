#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
source_dir="$base/clt-shadow"
live='/Library/Developer/CommandLineTools'
backup="$base/clt-live-backup"
proof="$base/970-CLT27-Nachweis.command"

rel=(
  usr/lib/libxcrun.dylib
  usr/bin/clang
  usr/bin/ld
  usr/bin/clang.cfg
  usr/bin/clang++.cfg
)
original_hash=(
  a820d7e878cdccc93dfebf387ef70a7095dac024cec38798f7badd220e611b14
  fc5e3cbba6ad54059295cad716aacb05ace8235f5f7a6031f1d8c15d24bd6d66
  7f7041b1bb30e5e6a815a55edf374065d5c82e1ab93f84d5b6ed5656ded24bcf
)
candidate_hash=(
  4ac1c853dd1f73ecd928d46d87e15cda3846781f7f3b1c26539633bd3e19f08f
  2d9f90ba7f3d1e8fc27e67ed30b7493a50e81dc94f6332646e3aca7702cd933c
  d8f32bec8726db6945111b6951dabaa07f70f6f52222dfd2888bce9cc04cc986
  b81512c46409580bc02a223d30106ddaf0a3b0ee039fb07c422f8109fc4fa634
  b81512c46409580bc02a223d30106ddaf0a3b0ee039fb07c422f8109fc4fa634
)

die() { print -u2 "Abbruch: $*"; exit 1; }
hash() { /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{ print $1 }'; }
require_hash() {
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
  local i
  for i in {1..5}; do
    require_hash "$source_dir/${rel[i]}" "${candidate_hash[i]}"
  done
}
check_live_original() {
  local i
  for i in {1..3}; do
    require_hash "$live/${rel[i]}" "${original_hash[i]}"
  done
  for i in 4 5; do
    [[ ! -e "$live/${rel[i]}" ]] || die "Schon vorhanden: $live/${rel[i]}"
  done
}
check_live_candidate() {
  local i
  for i in {1..5}; do
    require_hash "$live/${rel[i]}" "${candidate_hash[i]}"
  done
}
check_backup() {
  local i
  for i in {1..3}; do
    require_hash "$backup/${rel[i]}" "${original_hash[i]}"
  done
}
restore_files() {
  local i
  check_backup
  for i in {1..3}; do
    replace "$backup/${rel[i]}" "$live/${rel[i]}" 755
  done
  for i in 4 5; do
    /bin/rm -f "$live/${rel[i]}"
  done
}

case "${1:-}" in
  --inspect)
    check_source
    check_live_original
    [[ ! -e "$backup" ]] || die "Sicherungsverzeichnis existiert bereits: $backup"
    print 'Geprüfter Nur-Lese-Dateiplan für Intel CLT 27.2:'
    for i in {1..5}; do
      if (( i <= 3 )); then
        print "  ${rel[i]}: ${original_hash[i]} -> ${candidate_hash[i]}"
      else
        print "  ${rel[i]}: neu -> ${candidate_hash[i]}"
      fi
    done
    print 'Keine EFI, kein Snapshot und keine xcode-select-Auswahl wird geändert.'
    ;;
  --deploy)
    require_root
    check_source
    check_live_original
    [[ ! -e "$backup" ]] || die "Sicherungsverzeichnis existiert bereits: $backup"
    /bin/mkdir -p "$backup/usr/lib" "$backup/usr/bin"
    for i in {1..3}; do
      /bin/cp -p "$live/${rel[i]}" "$backup/${rel[i]}"
    done
    check_backup
    armed=1
    trap 'if [[ ${armed:-0} == 1 ]]; then print -u2 "Installation unvollständig; stelle Originaldateien zurück."; restore_files; fi' EXIT
    for i in {1..3}; do
      replace "$source_dir/${rel[i]}" "$live/${rel[i]}" 755
    done
    for i in 4 5; do
      replace "$source_dir/${rel[i]}" "$live/${rel[i]}" 644
    done
    check_live_candidate
    armed=0
    trap - EXIT
    print 'Intel CLT 27.2 installiert; Originaldateien separat gesichert.'
    print 'Die globale Xcode-Auswahl und Xcode 26.5 sind unverändert.'
    print "Nachweis im eigenen Terminal: /bin/zsh '$proof' --installed"
    ;;
  --verify)
    if [[ -e "$live/usr/libexec/hao-linker-guard" ]]; then
      for i in {1..3}; do
        require_hash "$live/${rel[i]}" "${candidate_hash[i]}"
      done
      /bin/zsh "$base/970-CLT27-Linker-Guard.command" --verify
    else
      check_live_candidate
    fi
    print 'Installierte Intel CLT 27.2 geprüft.'
    ;;
  --restore)
    require_root
    if [[ -e "$live/usr/libexec/hao-linker-guard" ]]; then
      /bin/zsh "$base/970-CLT27-Linker-Guard.command" --restore
    fi
    check_live_candidate
    restore_files
    check_live_original
    print 'Die drei ursprünglichen CLT-Dateien sind wiederhergestellt; die zwei Konfigurationsdateien wurden entfernt.'
    print 'Xcode-Auswahl, EFI und Snapshot unverändert.'
    ;;
  *)
    print -u2 'Nutzung: 970-CLT27-Installation.command --inspect | --deploy | --verify | --restore'
    exit 64
    ;;
esac
