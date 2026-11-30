#!/bin/bash
set -e
part="$1"; filament="$2"; outname="$3"
if [ "$filament" = blue ]; then filament_file=filament-blue-glow-pla.json; else filament_file=filament-black-pla.json; fi
work="$(mktemp -d /tmp/bambu-slices-$outname.XXXXXX)"
trap 'rm -rf "$work"' EXIT
xvfb-run -a /home/ubuntu/tools/BambuStudio.AppImage \
  --datadir "/tmp/bambu-data-$outname" \
  --debug 1 --arrange 1 --orient 0 --ensure-on-bed \
  --curr-bed-type='Textured PEI Plate' \
  --load-settings 'hardware/head_housing/print/profiles/machine-p1s.json;hardware/head_housing/print/profiles/process-devin-bot-0.20mm.json' \
  --load-filaments "hardware/head_housing/print/profiles/$filament_file" \
  --slice 0 --outputdir "$work" --export-3mf "$outname.3mf" \
  "hardware/head_housing/print/print_oriented/$part" >"$work/cli.log" 2>&1
cp "$work/$outname.3mf" "hardware/head_housing/print/plates/$outname.3mf"
[ -f "$work/plate_1.gcode" ] && cp "$work/plate_1.gcode" "hardware/head_housing/print/plates/$outname.gcode"
cp "$work/result.json" "hardware/head_housing/print/plates/$outname.result.json"
