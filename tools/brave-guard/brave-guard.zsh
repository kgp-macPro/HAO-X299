#!/bin/zsh
# Repair only the hidden, flagless Brave startup observed after Golden Gate login.
# This job runs once per GUI login and then exits; it does not monitor the session forever.
set -u

[[ "$(/usr/bin/sw_vers -buildVersion 2>/dev/null)" == "26B131" ]] || exit 0

brave_binary='/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'
brave_app='/Applications/Brave Browser.app'
brave_profile='/Users/kgp/Library/Application Support/BraveSoftware/Brave-Golden-Gate'
guard_log='/Users/kgp/Library/Logs/HAO-X299-BraveGuard.log'

log_event() {
  /bin/date '+%Y-%m-%d %H:%M:%S %z' | /usr/bin/tr -d '\n' >> "$guard_log"
  print -r -- " $*" >> "$guard_log"
}

[[ -x "$brave_binary" && -d "$brave_profile" ]] || {
  log_event 'Brave application or profile is missing; no action taken.'
  exit 0
}

for (( poll = 0; poll < 150; poll++ )); do
  for brave_pid in ${(@f)$(/usr/bin/pgrep -x 'Brave Browser' 2>/dev/null)}; do
    brave_args="$(/bin/ps -p "$brave_pid" -o command= 2>/dev/null)"
    [[ "$brave_args" == "$brave_binary"* ]] || continue
    [[ "$brave_args" == *"Brave-Golden-Gate"* ]] || continue

    # The user-owned Dock launcher already supplies this flag. Leave it alone.
    [[ "$brave_args" == *'--disable-features=AperitifHelpers'* ]] && exit 0

    # A visible browser opened by the user may have unsaved work. Only repair
    # the background launch with no startup window seen in the boot traces.
    [[ "$brave_args" == *'--no-startup-window'* ]] || exit 0

    log_event "Replacing hidden Brave process $brave_pid, started without AperitifHelpers disabled."
    /bin/kill -TERM "$brave_pid" 2>/dev/null || {
      log_event "Could not terminate process $brave_pid; no replacement launched."
      exit 1
    }

    for (( wait_step = 0; wait_step < 40; wait_step++ )); do
      /bin/kill -0 "$brave_pid" 2>/dev/null || break
      /bin/sleep 0.25
    done
    if /bin/kill -0 "$brave_pid" 2>/dev/null; then
      log_event "Process $brave_pid did not exit; no replacement launched."
      exit 1
    fi

    /bin/sleep 1
    /usr/bin/open -na "$brave_app" --args \
      "--user-data-dir=$brave_profile" \
      --no-first-run \
      --disable-features=AperitifHelpers || {
      log_event 'LaunchServices did not open the replacement Brave instance.'
      exit 1
    }

    /bin/sleep 2
    for replacement_pid in ${(@f)$(/usr/bin/pgrep -x 'Brave Browser' 2>/dev/null)}; do
      replacement_args="$(/bin/ps -p "$replacement_pid" -o command= 2>/dev/null)"
      if [[ "$replacement_args" == "$brave_binary"* &&
            "$replacement_args" == *"Brave-Golden-Gate"* &&
            "$replacement_args" == *'--disable-features=AperitifHelpers'* ]]; then
        log_event "Replacement Brave process $replacement_pid has the required flag."
        exit 0
      fi
    done
    log_event 'Replacement was not verified; no further processes were changed.'
    exit 1
  done
  /bin/sleep 2
done
exit 0
