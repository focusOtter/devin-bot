#!/usr/bin/env bash
# Best-effort validation checks for the Devin-bot Pi kiosk. Run on the Pi.
set -u

failures=0
warnings=0

pass() { printf 'PASS: %s\n' "$*"; }
warn() { printf 'WARN: %s\n' "$*"; warnings=$((warnings + 1)); }
fail() { printf 'FAIL: %s\n' "$*"; failures=$((failures + 1)); }

model="unknown Raspberry Pi"
if [[ -r /proc/device-tree/model ]]; then
  model="$(tr -d '\0' < /proc/device-tree/model)"
fi
printf 'Pi model: %s\n' "$model"
printf 'Kernel: %s\n' "$(uname -srmo 2>/dev/null || uname -a)"

if command -v chromium >/dev/null 2>&1; then
  pass "Chromium binary: $(command -v chromium)"
elif command -v chromium-browser >/dev/null 2>&1; then
  pass "Chromium binary: $(command -v chromium-browser)"
else
  fail "Chromium is not installed"
fi

if [[ "$(systemctl get-default 2>/dev/null)" == "graphical.target" ]]; then
  pass "system boots to graphical target"
else
  warn "system default target is $(systemctl get-default 2>/dev/null || echo unknown), expected graphical.target"
fi

if grep -Eqs "^autologin-user=${USER}$" /etc/lightdm/lightdm.conf 2>/dev/null; then
  pass "desktop autologin is configured for $USER"
else
  warn "desktop autologin for $USER was not confirmed in /etc/lightdm/lightdm.conf"
fi

autostart="$HOME/.config/labwc/autostart"
if [[ -f "$autostart" ]] && grep -Fq 'start-devin-bot-kiosk.sh' "$autostart"; then
  pass "labwc autostart launches the kiosk"
else
  fail "labwc autostart does not launch the kiosk"
fi

if [[ -x "$HOME/devin-bot-kiosk/start-devin-bot-kiosk.sh" ]]; then
  pass "kiosk launcher is installed and executable"
else
  fail "kiosk launcher is missing or not executable"
fi

url_file="$HOME/.config/devin-bot-kiosk/eyes-url"
if [[ -s "$url_file" ]]; then
  pass "eyes app URL configured: $(cat "$url_file")"
else
  warn "no eyes app URL configured; kiosk will use the local test pattern"
fi

shopt -s nullglob
dsi_connectors=(/sys/class/drm/card*-DSI-*)
if [[ ${#dsi_connectors[@]} -eq 0 ]]; then
  fail "no DSI connector found under /sys/class/drm"
else
  dsi_ok=0
  for connector in "${dsi_connectors[@]}"; do
    status="$(cat "$connector/status" 2>/dev/null || echo unknown)"
    first_mode="$(head -n 1 "$connector/modes" 2>/dev/null || echo unknown)"
    printf 'DSI connector %s: status=%s first-mode=%s\n' "${connector##*/}" "$status" "$first_mode"
    if [[ "$status" == connected && "$first_mode" == 720x1280* ]]; then
      dsi_ok=1
    fi
  done
  if [[ $dsi_ok -eq 1 ]]; then
    pass "Touch Display 2 is connected at native 720x1280"
  else
    fail "no connected DSI display reports 720x1280 as its first mode"
  fi
fi

rotation_file="$HOME/.config/devin-bot-kiosk/display-transform"
configured_transform=""
if [[ -s "$rotation_file" ]]; then
  configured_transform="$(tr -d '[:space:]' < "$rotation_file")"
fi
if command -v wlr-randr >/dev/null 2>&1; then
  export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
  if [[ -z "${WAYLAND_DISPLAY:-}" ]]; then
    if [[ -S "$XDG_RUNTIME_DIR/wayland-0" ]]; then
      export WAYLAND_DISPLAY=wayland-0
    elif [[ -S "$XDG_RUNTIME_DIR/wayland-1" ]]; then
      export WAYLAND_DISPLAY=wayland-1
    fi
  fi
  output="$(cat "$HOME/.config/devin-bot-kiosk/display-output" 2>/dev/null || true)"
  if [[ -z "$output" ]]; then
    output="$(wlr-randr 2>/dev/null | awk '/^DSI-[0-9]+([[:space:]]|$)/ { print $1; exit }')"
  fi
  if [[ -z "$output" ]]; then
    warn "no DSI output was found by wlr-randr"
  else
    current_transform="$(wlr-randr 2>/dev/null | awk -v want="$output" '
      $1 == want { in_dsi=1; next }
      /^[^[:space:]]/ { in_dsi=0 }
      in_dsi && $1 == "Transform:" { print $2; exit }
    ')"
    if [[ -n "$configured_transform" && "$current_transform" == "$configured_transform" ]]; then
      pass "$output is rotated to configured landscape transform $configured_transform"
    elif [[ -z "$configured_transform" && "$current_transform" =~ ^(90|270)$ ]]; then
      pass "$output is rotated to landscape transform $current_transform"
    else
      warn "could not confirm $output landscape rotation with wlr-randr (current: ${current_transform:-unknown})"
    fi
  fi
else
  warn "wlr-randr is not installed; cannot confirm landscape rotation"
fi

if grep -qiE 'touch|ili9881|goodix|ft5|edt-ft' /proc/bus/input/devices 2>/dev/null; then
  pass "a touch input device is registered"
else
  warn "no obvious touch input device name found; check /proc/bus/input/devices manually"
fi

if pgrep -af 'chromium.*--kiosk' >/dev/null 2>&1; then
  pass "Chromium kiosk process is currently running"
else
  warn "Chromium kiosk process is not currently running"
fi

printf '\nManual checks still required:\n'
printf '  - Touch the screen and confirm the test pattern counter increments, or run the eyes touch acceptance table in firmware/pi-kiosk/README.md.\n'
printf '  - Power-cycle the Pi and confirm it returns to the fullscreen app without input.\n'
printf '  - During a 30-minute soak, watch for under-voltage warnings and high temperature.\n'
printf '\nResult: %d failure(s), %d warning(s)\n' "$failures" "$warnings"

if [[ $failures -gt 0 ]]; then
  exit 1
fi
