#!/bin/zsh
set -eu
cd -- "${0:A:h}"
for continuity_python in /usr/local/lib/hao/python/bin/python3.12 /usr/local/lib/hao/Python/bin/python3.12 /usr/local/bin/python3.12 /usr/local/bin/python3 /usr/bin/python3; do
  if [[ -x "$continuity_python" ]]; then
    set +e
    "$continuity_python" -I -B collect.py "$@"
    continuity_exit=$?
    read -r '?Press Return to close.'
    exit "$continuity_exit"
  fi
done
print "Python 3 is required. No installation was attempted."
read -r '?Press Return to close.'
