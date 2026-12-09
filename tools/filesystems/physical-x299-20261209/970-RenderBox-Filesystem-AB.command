#!/bin/zsh
set -euo pipefail
here=${0:A:h}
python='/usr/local/lib/hao/python/bin/python3.12'
fallback_python='/Volumes/Tahoe/Applications/Xcode.app/Contents/Developer/usr/bin/python3'

if (( $# != 1 )); then
  print -u2 'Verwendung: --check|--inspect|--deploy|--preboot|--postboot|--restore'
  exit 2
fi

case "$1" in
  --check)
    "$python" "$here/renderbox-mount-ab-snapshot.py" --check
    ;;
  --inspect)
    print 'Nur-Lese-Dateiplan; lokales Passwort bitte ausschließlich hier im Terminal eingeben:'
    sudo "$python" "$here/renderbox-mount-ab-snapshot.py" --inspect
    ;;
  --deploy)
    print 'Lokales Administratorpasswort bitte ausschließlich hier im Terminal eingeben:'
    sudo "$python" "$here/renderbox-mount-ab-snapshot.py" --deploy
    ;;
  --preboot)
    "$python" "$here/renderbox-mount-ab-snapshot.py" --preboot
    ;;
  --postboot)
    "$python" "$here/renderbox-mount-ab-snapshot.py" --postboot
    ;;
  --restore)
    if [[ ! -x "$fallback_python" ]]; then
      print -u2 'Tahoe-Xcode-Python fehlt; Rückfall nicht gestartet.'
      exit 1
    fi
    print 'Lokales Administratorpasswort bitte ausschließlich hier im Terminal eingeben:'
    sudo "$fallback_python" "$here/renderbox-mount-ab-rollback.py" --restore
    ;;
  *)
    print -u2 'Verwendung: --check|--inspect|--deploy|--preboot|--postboot|--restore'
    exit 2
    ;;
esac
