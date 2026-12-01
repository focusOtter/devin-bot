#!/usr/bin/env python3
"""Add the Devin kiosk launcher to Raspberry Pi OS Wayfire autostart."""
from pathlib import Path
import re
import shutil
import time

config = Path.home() / ".config" / "wayfire.ini"
launcher = f"{Path.home()}/devin-bot-kiosk/start-devin-bot-kiosk.sh"
entry = f"devin-bot-kiosk = {launcher}"

templates = [
    Path("/etc/xdg/wayfire.ini"),
    Path("/etc/xdg/wayfire/wayfire.ini"),
    Path("/usr/share/wayfire/wayfire.ini"),
]

if config.exists():
    backup = config.with_suffix(config.suffix + f".backup-{time.strftime('%Y%m%d%H%M%S')}")
    shutil.copy2(config, backup)
    lines = config.read_text().splitlines()
else:
    template = next((path for path in templates if path.exists()), None)
    lines = template.read_text().splitlines() if template else []


def uncommented(line):
    for index, char in enumerate(line):
        if char == "#" and (index == 0 or line[index - 1] != "\\"):
            return line[:index]
    return line


def line_continues(line):
    content = uncommented(line).rstrip()
    trailing = len(content) - len(content.rstrip("\\"))
    return trailing % 2 == 1


out = []
in_autostart = False
inserted = False

continued = False

for line in lines:
    logical = uncommented(line).strip()
    section = None if continued else re.match(r"^\[\s*([^\]]+?)\s*\]\s*$", logical)
    if section:
        if in_autostart and not inserted:
            out.append(entry)
            inserted = True
        in_autostart = section.group(1) == "autostart"
        out.append(line)
        continued = line_continues(line)
        continue
    if in_autostart and logical.split("=", 1)[0].strip() == "devin-bot-kiosk":
        if not inserted:
            out.append(entry)
            inserted = True
        continue
    out.append(line)
    continued = line_continues(line)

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
