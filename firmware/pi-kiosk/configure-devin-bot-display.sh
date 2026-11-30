#!/usr/bin/env bash
# Rotate the Touch Display 2 to the landscape orientation used by the head.
# Runs inside the labwc session before Chromium starts.
set -u

rotation_file="$HOME/.config/devin-bot-kiosk/display-transform"
configured=""
if [[ -s "$rotation_file" ]]; then
  configured="$(tr -d '[:space:]' < "$rotation_file")"
  if [[ ! "$configured" =~ ^(90|270)$ ]]; then
    echo "WARNING: ignoring invalid display transform '$configured' (expected 90 or 270)" >&2
    configured=""
  fi
fi

if ! command -v wlr-randr >/dev/null 2>&1; then
  echo "WARNING: wlr-randr is not installed; display rotation was not applied" >&2
  exit 0
fi

export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"

current_transform() {
  wlr-randr 2>/dev/null | awk '
    $1 == "DSI-1" { in_dsi=1; next }
    /^[^[:space:]]/ { in_dsi=0 }
    in_dsi && $1 == "Transform:" { print $2; exit }
  '
}

for _ in $(seq 1 20); do
  transform="90"
  current="$(current_transform)"
  if [[ -n "$configured" ]]; then
    transform="$configured"
  elif [[ "$current" =~ ^(90|270)$ ]]; then
    transform="$current"
  fi

  if wlr-randr --output DSI-1 --transform "$transform" >/dev/null 2>&1; then
    exit 0
  fi
  sleep 1
done

echo "WARNING: could not rotate DSI-1 to landscape" >&2
exit 0
