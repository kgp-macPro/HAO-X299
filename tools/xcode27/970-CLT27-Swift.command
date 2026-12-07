#!/bin/zsh
set -euo pipefail

base="${XCODE27_WORKDIR:?Set XCODE27_WORKDIR to the private candidate directory}"
clt='/Library/Developer/CommandLineTools'
source_swiftc="$base/clt-swift27/swiftc"
source_swift="$base/clt-swift27/swift"
source_manifest='/Applications/Xcode-27.2.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm/ManifestAPI/libPackageDescription.dylib'
prebuilt='/Applications/Xcode-27.2.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/macosx/prebuilt-modules/27.2/Swift.swiftmodule/x86_64-apple-macos.swiftmodule'
manifest="$clt/usr/lib/swift/pm/ManifestAPI/libPackageDescription.dylib"
guard="$clt/usr/libexec/hao-swift"
backup="$base/clt-swift27-backup"
swiftc_hash='8fce256fed4c87f7fded98ede3b8653b04def346c70508e54e3f4c639bab8676'
swift_hash='9f0f4cbff969256533344c19755c6c67b18381ac1197fdf8a740840465a779bb'
original_manifest='ef956747c48c9c401b278b10259ef91f05b651e370e1d7bddd641d066ee88eb7'
new_manifest='8f890c1ad2d37ffefb367855e80aa7bc5656966594ee980a0647d868fea64535'
frontend_hash='448457da9a8a56741f2c8c4b8931e85b7377fc009c16918cd8ac1a8a3210ea1f'

die() { print -u2 "Abbruch: $*"; exit 1; }
hash() { /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{ print $1 }'; }
check_hash() {
  [[ -f "$1" ]] || die "Datei fehlt: $1"
  [[ "$(hash "$1")" == "$2" ]] || die "Prüfsumme abweichend: $1"
}
check_link() {
  [[ -L "$1" ]] || die "Link fehlt: $1"
  [[ "$(/usr/bin/readlink "$1")" == "$2" ]] || die "Linkziel abweichend: $1"
}
check_source() {
  check_hash "$source_swiftc" "$swiftc_hash"
  check_hash "$source_swift" "$swift_hash"
  check_hash "$source_manifest" "$new_manifest"
  check_hash "$clt/usr/bin/swift-frontend" "$frontend_hash"
  [[ -f "$prebuilt" ]] || die "Intel-Swift-Modul fehlt: $prebuilt"
}
check_original() {
  check_link "$clt/usr/bin/swiftc" swift-frontend
  check_link "$clt/usr/bin/swift" swift-frontend
  check_hash "$manifest" "$original_manifest"
  [[ ! -e "$guard" ]] || die "Guard-Pfad existiert bereits: $guard"
}
check_candidate() {
  check_hash "$clt/usr/bin/swiftc" "$swiftc_hash"
  check_hash "$clt/usr/bin/swift" "$swift_hash"
  check_hash "$manifest" "$new_manifest"
  check_link "$guard/swiftc" "$clt/usr/bin/swift-frontend"
  check_link "$guard/swift" "$clt/usr/bin/swift-frontend"
  check_hash "$clt/usr/bin/swift-frontend" "$frontend_hash"
  [[ -f "$prebuilt" ]] || die "Intel-Swift-Modul fehlt: $prebuilt"
}
check_backup() {
  check_link "$backup/swiftc" swift-frontend
  check_link "$backup/swift" swift-frontend
  check_hash "$backup/libPackageDescription.dylib" "$original_manifest"
}
replace() {
  local from="$1" to="$2" mode="$3" stage="${2}.hao-stage.$$"
  /usr/bin/install -o root -g wheel -m "$mode" "$from" "$stage"
  /bin/mv -f "$stage" "$to"
}
restore_files() {
  local name stage
  check_backup
  replace "$backup/libPackageDescription.dylib" "$manifest" 755
  for name in swift swiftc; do
    stage="$clt/usr/bin/${name}.hao-stage.$$"
    /bin/ln -s swift-frontend "$stage"
    /bin/mv -f "$stage" "$clt/usr/bin/$name"
  done
  /bin/rm -f "$guard/swift" "$guard/swiftc"
  /bin/rmdir "$guard"
}
require_root() { [[ $EUID -eq 0 ]] || die 'Bitte im eigenen Terminal mit sudo starten.'; }

case "${1:-}" in
  --inspect)
    check_source
    check_original
    [[ ! -e "$backup" ]] || die "Sicherung existiert bereits: $backup"
    print 'Nur-Lese-Dateiplan für Intel Swift 6.4.2 aus CLT 27.2:'
    print "  usr/bin/swiftc: Link -> geprüfter Intel-Starthelfer $swiftc_hash"
    print "  usr/bin/swift: Link -> geprüfter Intel-Starthelfer $swift_hash"
    print "  ManifestAPI/libPackageDescription.dylib: $original_manifest -> $new_manifest"
    print '  Zwei neue lokale Treiberlinks auf das unveränderte CLT swift-frontend.'
    print 'Xcode-App, EFI, Snapshot und globale Xcode-Auswahl bleiben unverändert.'
    ;;
  --deploy)
    require_root
    check_source
    check_original
    [[ ! -e "$backup" ]] || die "Sicherung existiert bereits: $backup"
    /bin/mkdir -p "$backup" "$guard"
    /bin/ln -s swift-frontend "$backup/swift"
    /bin/ln -s swift-frontend "$backup/swiftc"
    /bin/cp -p "$manifest" "$backup/libPackageDescription.dylib"
    check_backup
    armed=1
    trap 'if [[ ${armed:-0} == 1 ]]; then print -u2 "Swift-Installation unvollständig; stelle Originale zurück."; restore_files; fi' EXIT
    /bin/ln -s "$clt/usr/bin/swift-frontend" "$guard/swift"
    /bin/ln -s "$clt/usr/bin/swift-frontend" "$guard/swiftc"
    replace "$source_manifest" "$manifest" 755
    replace "$source_swiftc" "$clt/usr/bin/swiftc" 755
    replace "$source_swift" "$clt/usr/bin/swift" 755
    check_candidate
    armed=0
    trap - EXIT
    print 'Intel Swift 6.4.2 und SwiftPM-Manifestbibliothek in CLT 27.2 installiert.'
    print 'Originale gesichert. Swift-REPL bleibt wegen HAOs ARM-JIT-Grenze nicht verfügbar.'
    ;;
  --verify)
    check_candidate
    check_backup
    print 'Installierte Swift-Starthelfer, Manifestbibliothek und Rückfallpunkte geprüft.'
    ;;
  --restore)
    require_root
    check_candidate
    restore_files
    check_original
    print 'Ursprüngliche Swift-Links und Manifestbibliothek wiederhergestellt.'
    ;;
  *)
    print -u2 'Nutzung: 970-CLT27-Swift.command --inspect | --deploy | --verify | --restore'
    exit 64
    ;;
esac
