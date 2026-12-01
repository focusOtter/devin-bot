#!/usr/bin/env bash
set -u

rotation_file="$HOME/.config/devin-bot-kiosk/display-transform"
state_file="$HOME/.config/devin-bot-kiosk/display-output"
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

export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
if [[ -z "${WAYLAND_DISPLAY:-}" ]]; then
  if [[ -S "$XDG_RUNTIME_DIR/wayland-0" ]]; then
    export WAYLAND_DISPLAY=wayland-0
  elif [[ -S "$XDG_RUNTIME_DIR/wayland-1" ]]; then
    export WAYLAND_DISPLAY=wayland-1
  else
    export WAYLAND_DISPLAY=wayland-0
  fi
fi

dsi_output() {
  wlr-randr 2>/dev/null | awk '/^DSI-[0-9]+([[:space:]]|$)/ { print $1; exit }'
}

current_transform() {
  local output="$1"
  wlr-randr 2>/dev/null | awk -v want="$output" '
    $1 == want { in_dsi=1; next }
    /^[^[:space:]]/ { in_dsi=0 }
    in_dsi && $1 == "Transform:" { print $2; exit }
  '
}

output=""
for _ in $(seq 1 20); do
  output="$(dsi_output)"
  if [[ -n "$output" ]]; then
    break
  fi
  sleep 1
done

if [[ -z "$output" ]]; then
  echo "WARNING: no DSI output was found by wlr-randr" >&2
  exit 0
fi
printf '%s\n' "$output" > "$state_file"

for _ in $(seq 1 20); do
  transform="90"
  current="$(current_transform "$output")"
  if [[ -n "$configured" ]]; then
    transform="$configured"
  elif [[ "$current" =~ ^(90|270)$ ]]; then
    transform="$current"
  fi

  if wlr-randr --output "$output" --transform "$transform" >/dev/null 2>&1; then
    exit 0
  fi
  sleep 1
done

echo "WARNING: could not rotate $output to landscape" >&2
exit 0
