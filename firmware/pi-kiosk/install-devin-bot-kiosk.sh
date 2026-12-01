#!/usr/bin/env bash
# Install the Devin-bot eyes kiosk on Raspberry Pi OS with desktop.
# Run as the desktop user, not with sudo; the script asks sudo for system changes.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: ./install-devin-bot-kiosk.sh [--url https://eyes-app.example] [--test] [--skip-apt]

Options:
  --url URL   Save the eyes web-app URL and use it at boot (https://, or localhost http for testing).
  --test      Use the bundled local landscape/touch test pattern instead of a saved URL.
  --skip-apt  Skip package installation; only rewrite local kiosk configuration.
  -h, --help  Show this help.
USAGE
}

url=""
use_test=0
skip_apt=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --url)
      [[ $# -ge 2 ]] || { echo "ERROR: --url requires a value" >&2; exit 2; }
      url="$2"
      shift 2
      ;;
    --test)
      use_test=1
      shift
      ;;
    --skip-apt)
      skip_apt=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ $EUID -eq 0 ]]; then
  echo "ERROR: run this as the Pi desktop user, not with sudo." >&2
  exit 1
fi

if [[ -n "$url" ]]; then
  if [[ "$url" =~ ^https:// ]]; then
    :
  elif [[ "$url" =~ ^http://(localhost|127\.0\.0\.1|\[::1\])(:[0-9]+)?([/?#]|$) ]]; then
    :
  else
    echo "ERROR: eyes app URL must use https://, except localhost/127.0.0.1/[::1] for local testing" >&2
    exit 2
  fi
fi

if [[ $use_test -eq 1 && -n "$url" ]]; then
  echo "ERROR: choose either --url or --test, not both" >&2
  exit 2
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
install_dir="$HOME/devin-bot-kiosk"
config_dir="$HOME/.config/devin-bot-kiosk"
labwc_dir="$HOME/.config/labwc"
url_file="$config_dir/eyes-url"

mkdir -p "$install_dir" "$config_dir" "$labwc_dir"
install -m 0755 "$script_dir/start-devin-bot-kiosk.sh" "$install_dir/start-devin-bot-kiosk.sh"
install -m 0755 "$script_dir/configure-devin-bot-display.sh" "$install_dir/configure-devin-bot-display.sh"
install -m 0755 "$script_dir/configure-wayfire-autostart.py" "$install_dir/configure-wayfire-autostart.py"
install -m 0755 "$script_dir/validate-devin-bot-kiosk.sh" "$install_dir/validate-devin-bot-kiosk.sh"
install -m 0644 "$script_dir/test-pattern.html" "$install_dir/test-pattern.html"

if [[ $use_test -eq 1 ]]; then
  rm -f "$url_file"
elif [[ -n "$url" ]]; then
  printf '%s\n' "$url" > "$url_file"
  chmod 0600 "$url_file"
fi

if [[ $skip_apt -eq 0 ]]; then
  echo "Installing/checking Chromium package..."
  sudo apt update
  if ! command -v chromium >/dev/null 2>&1 && ! command -v chromium-browser >/dev/null 2>&1; then
    if apt-cache show chromium >/dev/null 2>&1; then
      sudo DEBIAN_FRONTEND=noninteractive apt install -y chromium
    else
      sudo DEBIAN_FRONTEND=noninteractive apt install -y chromium-browser
    fi
  fi
  if ! command -v wlr-randr >/dev/null 2>&1; then
    sudo DEBIAN_FRONTEND=noninteractive apt install -y wlr-randr
  fi
fi

echo "Configuring desktop autologin and disabling screen blanking..."
if command -v raspi-config >/dev/null 2>&1; then
  # raspi-config reads $USER when writing autologin configuration; force the
  # invoking desktop user because sudo normally resets USER to root.
  sudo env USER="$USER" raspi-config nonint do_boot_behaviour B4
  sudo raspi-config nonint do_blanking 1
else
  echo "WARNING: raspi-config was not found; configure desktop autologin and screen blanking manually." >&2
fi

autostart="$labwc_dir/autostart"
launcher_line="$install_dir/start-devin-bot-kiosk.sh &"
if [[ -f "$autostart" ]]; then
  backup="$autostart.backup-$(date +%Y%m%d%H%M%S)"
  cp "$autostart" "$backup"
  echo "Backed up existing labwc autostart to $backup"
  grep -vF "start-devin-bot-kiosk.sh" "$autostart" > "$autostart.tmp" || true
else
  : > "$autostart.tmp"
fi
printf '%s\n' "$launcher_line" >> "$autostart.tmp"
mv "$autostart.tmp" "$autostart"

# Pi 4/5 Bookworm installations that have not switched to labwc use Wayfire.
# Register the same launcher there too; the file is dormant on labwc systems.
if command -v python3 >/dev/null 2>&1; then
  python3 "$install_dir/configure-wayfire-autostart.py"
else
  echo "WARNING: python3 not found; Wayfire autostart was not configured" >&2
fi

cat <<EOF

Devin-bot kiosk installed.

Current launch target:
EOF
if [[ -s "$url_file" ]]; then
  printf '  %s\n' "$(cat "$url_file")"
else
  printf '  local test pattern: file://%s/test-pattern.html\n' "$install_dir"
fi

cat <<EOF

Next:
  1. Reboot: sudo reboot
  2. Confirm the display boots into the target fullscreen.
  3. Run: $install_dir/validate-devin-bot-kiosk.sh

To change the eyes app URL later:
  $0 --url 'https://your-live-eyes-url.example'

To return to the local test pattern:
  $0 --test --skip-apt
EOF
