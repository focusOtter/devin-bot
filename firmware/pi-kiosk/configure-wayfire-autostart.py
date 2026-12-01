#!/usr/bin/env python3
"""Add the Devin kiosk launcher to Raspberry Pi OS Wayfire autostart."""
from pathlib import Path
import shutil
import time

config = Path.home() / ".config" / "wayfire.ini"
launcher = f"{Path.home()}/devin-bot-kiosk/start-devin-bot-kiosk.sh"
entry = f"devin-bot-kiosk = {launcher}"

if config.exists():
    backup = config.with_suffix(config.suffix + f".backup-{time.strftime('%Y%m%d%H%M%S')}")
    shutil.copy2(config, backup)
    lines = config.read_text().splitlines()
else:
    lines = []

out = []
in_autostart = False
inserted = False

for line in lines:
    stripped = line.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        if in_autostart and not inserted:
            out.append(entry)
            inserted = True
        in_autostart = stripped == "[autostart]"
        out.append(line)
        continue
    if in_autostart and stripped.startswith("devin-bot-kiosk"):
        if not inserted:
            out.append(entry)
            inserted = True
        continue
    out.append(line)

if in_autostart and not inserted:
    out.append(entry)
    inserted = True

if not inserted:
    if out and out[-1].strip():
        out.append("")
    out.extend(["[autostart]", entry])

config.parent.mkdir(parents=True, exist_ok=True)
config.write_text("\n".join(out) + "\n")
print(f"configured Wayfire autostart in {config}")
