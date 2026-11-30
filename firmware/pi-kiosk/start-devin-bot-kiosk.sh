#!/usr/bin/env bash
# Runtime launcher copied into ~/devin-bot-kiosk by install-devin-bot-kiosk.sh.
set -u

config_file="$HOME/.config/devin-bot-kiosk/eyes-url"
install_dir="$HOME/devin-bot-kiosk"

if [[ -s "$config_file" ]]; then
  target_url="$(tr -d '\r\n' < "$config_file")"
else
  target_url="file://$install_dir/test-pattern.html"
fi

if [[ -x "$install_dir/configure-devin-bot-display.sh" ]]; then
  "$install_dir/configure-devin-bot-display.sh"
fi

if command -v chromium >/dev/null 2>&1; then
  chromium_bin="$(command -v chromium)"
elif command -v chromium-browser >/dev/null 2>&1; then
  chromium_bin="$(command -v chromium-browser)"
else
  echo "ERROR: Chromium is not installed" >&2
  exit 1
fi

# Give Wi-Fi a bounded chance to connect before first loading a remote app.
# If the network is still absent, Chromium opens anyway and the restart loop
# gives the device another chance after a process exit/reboot.
if [[ "$target_url" =~ ^https?:// ]]; then
  for _ in $(seq 1 30); do
    if ping -c 1 -W 1 1.1.1.1 >/dev/null 2>&1; then
      break
    fi
    sleep 2
  done
fi

profile_dir="$HOME/.cache/devin-bot-kiosk-chromium"
mkdir -p "$profile_dir"

while true; do
  "$chromium_bin" \
    --kiosk \
    --noerrdialogs \
    --disable-infobars \
    --no-first-run \
    --no-default-browser-check \
    --disable-session-crashed-bubble \
    --disable-restore-session-state \
    --password-store=basic \
    --enable-features=OverlayScrollbar \
    --force-device-scale-factor=1 \
    --start-maximized \
    --disable-pinch \
    --overscroll-history-navigation=0 \
    --user-data-dir="$profile_dir" \
    "$target_url"
  sleep 3
done
