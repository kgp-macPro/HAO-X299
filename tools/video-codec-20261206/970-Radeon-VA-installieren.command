#!/bin/zsh
set -u

here=${0:A:h}
source_bundle="$here/gpu-bundle-candidate/AMDRadeonVADriver2.bundle"
source_binary="$source_bundle/Contents/MacOS/AMDRadeonVADriver2"
target=/Library/GPUBundles/AMDRadeonVADriver2.bundle
staging="/Library/GPUBundles/.hao-radeon-va-install-$$.bundle"
expected=4f7e2a3694f2d18449a99e2ae8acc3ac8017faee1fe1a7ede7ee7d0af2b66641
installed=0
keep=0

hash_file() {
    /usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{print $1}'
}

candidate_check() {
    [[ -d /Library/GPUBundles && -f "$source_binary" ]] || {
        print -u2 'Abbruch: Zielordner oder vorbereitetes AMD-Modul fehlt.'
        return 1
    }
    [[ "$(hash_file "$source_binary")" == "$expected" ]] || {
        print -u2 'Abbruch: SHA-256 des vorbereiteten AMD-Moduls stimmt nicht.'
        return 1
    }
    /usr/bin/codesign --verify --strict "$source_bundle" || return 1
    print "Vorbereiteter Kandidat geprüft: SHA-256 $expected"
}

target_check() {
    [[ -d "$target" && ! -L "$target" ]] || return 1
    [[ "$(hash_file "$target/Contents/MacOS/AMDRadeonVADriver2" 2>/dev/null)" == "$expected" ]]
}

physical_check() {
    [[ "$(/usr/bin/sw_vers -buildVersion)" == 26B131 ]] || {
        print -u2 'Abbruch: Nur für den getesteten Golden-Gate-Build 26B131 freigegeben.'
        return 1
    }
    /usr/sbin/ioreg -r -c AMDRadeonX5000_AMDVega20GraphicsAccelerator -l -w0 \
        | /usr/bin/grep -q '"IOGVACodec" = "AMDU7V4"' || {
        print -u2 'Abbruch: Die getestete Radeon VII wurde nicht gefunden.'
        return 1
    }
}

cleanup() {
    if (( installed && ! keep )) && [[ -e "$target" ]]; then
        if target_check; then
            /usr/bin/sudo /bin/rm -rf -- "$target" || print -u2 "Rücknahme fehlgeschlagen: $target"
        else
            print -u2 "Rücknahme gestoppt: $target hat einen unerwarteten Inhalt."
        fi
    fi
    if [[ -e "$staging" ]]; then
        /usr/bin/sudo /bin/rm -rf -- "$staging" || print -u2 "Temporäre Kopie verblieben: $staging"
    fi
}

case "${1:-}" in
    --check)
        candidate_check || exit 1
        if [[ -e "$target" || -L "$target" ]]; then
            if target_check; then
                print 'Radeon-VA-Modul ist bereits unter /Library/GPUBundles installiert.'
            else
                print -u2 'Zielname ist belegt, aber entspricht nicht dem geprüften Modul.'
                exit 1
            fi
        else
            print 'Zielname ist frei. Keine EFI-, Snapshot- oder Systemeinstellungsänderung.'
        fi
        exit 0
        ;;
    install)
        candidate_check || exit 1
        physical_check || exit 1
        [[ ! -e "$target" && ! -L "$target" ]] || {
            print -u2 'Abbruch: Zielname bereits belegt. Erst --check ausführen.'
            exit 1
        }
        ;;
    restore)
        target_check || {
            print -u2 'Abbruch: Kein von diesem Skript geprüftes Radeon-VA-Modul installiert.'
            exit 1
        }
        print 'Das lokale Administratorpasswort bitte ausschließlich hier im Terminal eingeben:'
        /usr/bin/sudo -v || exit 1
        /usr/bin/sudo /bin/rm -rf -- "$target" || exit 1
        [[ ! -e "$target" ]] || exit 1
        print 'Radeon-VA-Modul entfernt. EFI und System-Snapshot unverändert.'
        exit 0
        ;;
    *)
        print -u2 'Aufruf: ... --check | install | restore'
        exit 2
        ;;
esac

print 'Das lokale Administratorpasswort bitte ausschließlich hier im Terminal eingeben:'
/usr/bin/sudo -v || exit 1
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

/usr/bin/sudo /usr/bin/ditto "$source_bundle" "$staging" || exit 1
/usr/bin/sudo /usr/sbin/chown -R root:wheel "$staging" || exit 1
[[ "$(hash_file "$staging/Contents/MacOS/AMDRadeonVADriver2")" == "$expected" ]] || exit 1
/usr/bin/codesign --verify --strict "$staging" || exit 1
/usr/bin/sudo /bin/mv -- "$staging" "$target" || exit 1
installed=1

print 'Modul installiert; prüfe H.264 und HEVC mit je einem Testbild.'
result=$("$here/videotoolbox-frame-probe" 2>&1)
print -r -- "$result"
if ! (print -r -- "$result" | /usr/bin/grep -Eq 'H\.264 complete: 0; frames: [1-9][0-9]*; bytes: [1-9][0-9]*; callback: 0' &&
      print -r -- "$result" | /usr/bin/grep -Eq 'HEVC complete: 0; frames: [1-9][0-9]*; bytes: [1-9][0-9]*; callback: 0' &&
      print -r -- "$result" | /usr/bin/grep -q 'H.264 hardware selected: yes' &&
      print -r -- "$result" | /usr/bin/grep -q 'HEVC hardware selected: yes'); then
    print -u2 'Hardware-Test fehlgeschlagen; das Modul wird automatisch wieder entfernt.'
    exit 1
fi

keep=1
print 'H.264 und HEVC hardwarecodiert. Modul bleibt auf dem Data-Volume installiert.'
print "Rücknahme: /bin/zsh '$here/970-Radeon-VA-installieren.command' restore"
print 'EFI, System-Snapshot und Bootauswahl unverändert; kein Neustart erforderlich.'
