#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
source_file="$base/clt-python27/python3"
live='/Library/Developer/CommandLineTools/usr/bin/python3'
python='/Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python'
backup="$base/clt-python27-backup/python3"
original_link='../../Library/Frameworks/Python3.framework/Versions/3.9/bin/python3'
source_hash='5f8b89437ed58feb1dc910d7f09a4396c4a36bff15138ff2ea1d03a7cacf1ba9'
python_hash='496279d33a6f8645e561b07d20c5a28a32a768ba241f4e72d1bf3679c567efd1'

die() { print -u2 "Abbruch: $*"; exit 1; }
hash() { /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{ print $1 }'; }
check_hash() {
  [[ -f "$1" ]] || die "Datei fehlt: $1"
  [[ "$(hash "$1")" == "$2" ]] || die "Prüfsumme abweichend: $1"
}
check_source() {
  check_hash "$source_file" "$source_hash"
  check_hash "$python" "$python_hash"
  [[ -x /usr/local/bin/hao ]] || die 'HAO fehlt: /usr/local/bin/hao'
}
check_original() {
  [[ -L "$live" ]] || die "Ursprünglicher CLT-Link fehlt: $live"
  [[ "$(/usr/bin/readlink "$live")" == "$original_link" ]] || die 'CLT-Link zeigt auf ein anderes Ziel'
}
check_candidate() {
  check_hash "$live" "$source_hash"
  check_hash "$python" "$python_hash"
}
check_backup() {
  [[ -L "$backup" ]] || die 'Original-Link nicht gesichert'
  [[ "$(/usr/bin/readlink "$backup")" == "$original_link" ]] || die 'Gesicherter Link weicht ab'
}
restore_link() {
  local stage="${live}.hao-stage.$$"
  /bin/ln -s "$original_link" "$stage"
  /bin/mv -f "$stage" "$live"
}
require_root() { [[ $EUID -eq 0 ]] || die 'Bitte im eigenen Terminal mit sudo starten.'; }

case "${1:-}" in
  --inspect)
    check_source
    check_original
    [[ ! -e "$backup" ]] || die 'Sicherung existiert bereits'
    print 'Nur-Lese-Dateiplan: nur der CLT-Link usr/bin/python3 wird durch einen HAO-Starthelfer ersetzt.'
    print "  Originalziel: $original_link"
    print "  Starthelfer SHA-256: $source_hash"
    print 'Python.app, Framework, Xcode, EFI, Snapshot und Xcode-Auswahl bleiben unverändert.'
    ;;
  --deploy)
    require_root
    check_source
    check_original
    [[ ! -e "$backup" ]] || die 'Sicherung existiert bereits'
    /bin/mkdir -p "${backup:h}"
    /bin/ln -s "$original_link" "$backup"
    check_backup
    armed=1
    trap 'if [[ ${armed:-0} == 1 ]]; then print -u2 "Installation unvollständig; stelle CLT-Link zurück."; restore_link; fi' EXIT
    stage="${live}.hao-stage.$$"
    /usr/bin/install -o root -g wheel -m 755 "$source_file" "$stage"
    /bin/mv -f "$stage" "$live"
    check_candidate
    armed=0
    trap - EXIT
    print 'CLT-Python-Starthelfer installiert; ursprünglicher Link gesichert.'
    print 'Python.app und Python-Framework wurden nicht verändert.'
    ;;
  --verify)
    check_candidate
    check_backup
    print 'CLT-Python-Starthelfer und unveränderte Python.app geprüft.'
    ;;
  --restore)
    require_root
    check_candidate
    check_backup
    restore_link
    check_original
    print 'Ursprünglicher CLT-Python-Link wiederhergestellt.'
    ;;
  *)
    print -u2 'Nutzung: 970-CLT27-Python.command --inspect | --deploy | --verify | --restore'
    exit 64
    ;;
esac
