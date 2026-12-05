#!/usr/bin/env bash
# Install the Devin-bot localhost face tracker on Raspberry Pi OS.
# Run as the kiosk desktop user, not with sudo; the script asks sudo for system changes.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: ./install-devin-face-tracker.sh [--skip-apt] [--no-service]

Options:
  --skip-apt    Skip package installation; only rewrite local service/policy files.
  --no-service  Install files but do not enable or start the systemd service.
  -h, --help    Show this help.
USAGE
}

skip_apt=0
no_service=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-apt)
      skip_apt=1
      shift
      ;;
    --no-service)
      no_service=1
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

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
install_dir="$HOME/devin-bot-face-tracker"
service_name="devin-face-tracker.service"
service_path="/etc/systemd/system/$service_name"
policy_dir="/etc/chromium/policies/managed"
policy_path="$policy_dir/devin-bot.json"
origin_url="${DEVIN_BOT_EYES_ORIGIN:-https://devin-bot-one.vercel.app}"

mkdir -p "$install_dir"
install -m 0755 "$script_dir/face_tracker.py" "$install_dir/face_tracker.py"
install -m 0755 "$script_dir/validate_face_tracker.py" "$install_dir/validate_face_tracker.py"
install -m 0644 "$script_dir/face_detection_yunet_2023mar.onnx" "$install_dir/face_detection_yunet_2023mar.onnx"

if [[ $skip_apt -eq 0 ]]; then
  echo "Installing/checking camera and Python packages..."
  sudo apt update
  sudo DEBIAN_FRONTEND=noninteractive apt install -y python3-opencv opencv-data python3-websockets v4l-utils
fi

if ! groups "$USER" | tr ' ' '\n' | grep -qx video; then
  echo "Adding $USER to the video group..."
  sudo usermod -aG video "$USER"
  echo "NOTE: log out/in or reboot before relying on group membership in the desktop session." >&2
fi

echo "Writing Chromium loopback-network policy for $origin_url..."
# Chromium 146+ treats localhost as the more-specific loopback network class.
# The loopback policy is separate from the policy for LAN targets.
policy_tmp="$(mktemp)"
cat >"$policy_tmp" <<EOF
{
  "LoopbackNetworkAllowedForUrls": ["$origin_url"]
}
EOF
sudo mkdir -p "$policy_dir"
sudo install -m 0644 "$policy_tmp" "$policy_path"
rm -f "$policy_tmp"

echo "Installing systemd service..."
unit_tmp="$(mktemp)"
cat >"$unit_tmp" <<EOF
[Unit]
Description=Devin bot localhost face tracker
Documentation=https://github.com/focusOtter/devin-bot
After=multi-user.target

[Service]
Type=simple
User=$USER
Group=$(id -gn)
SupplementaryGroups=video
ExecStart=/usr/bin/python3 $install_dir/face_tracker.py --device /dev/video0 --host localhost --port 8765 --width 640 --height 480 --fps 12
Restart=always
RestartSec=2
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF
sudo install -m 0644 "$unit_tmp" "$service_path"
rm -f "$unit_tmp"

if [[ $no_service -eq 0 ]]; then
  sudo systemctl daemon-reload
  sudo systemctl enable "$service_name"
  sudo systemctl restart "$service_name"
fi

cat <<EOF

Devin face tracker installed.

Endpoint:
  ws://localhost:8765/faces

Useful checks:
  systemctl status $service_name --no-pager
  journalctl -u $service_name -b --no-pager | tail -100
  python3 $install_dir/validate_face_tracker.py --seconds 3
  v4l2-ctl --list-formats-ext -d /dev/video0

The camera opens only while a client is connected and closes after the last
client disconnects. Connecting the validator therefore briefly opens it.

Chromium policy written:
  $policy_path
EOF

if [[ $no_service -eq 0 ]]; then
  echo "Policy usually applies without a browser restart, but restart Chromium or reboot if the kiosk had an old permission state."
fi
