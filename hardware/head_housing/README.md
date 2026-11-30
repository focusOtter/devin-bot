# Devin bot head housing

Parametric CadQuery housing for a Raspberry Pi Touch Display 2 (7-inch portrait)
with a Raspberry Pi 3 mounted behind it. The design follows Michael's blue-bot
reference as a portrait object: faceted blue shell, recessed black mask,
glowing brow-bar shape, and four cosmetic corner caps.

## Files

- `head_housing.py` — editable parametric CAD source. All principal dimensions
  are named constants at the top of the file.
- `step/` — exported STEP solids for the parts and assembly.
- `stl/` — exported printable STL geometry in assembly coordinates.
- `print/print_oriented/` — STL copies normalized/oriented for slicing.
- `print/plates/` — Bambu Studio P1S `.3mf` plate projects, sliced with embedded G-code.
- `print_settings.json` — slicing baseline used for the supplied plates.
- `renders/` — assembled-head renders.

## Hardware intended by the CAD

- Raspberry Pi Touch Display 2, 7-inch portrait.
- Raspberry Pi 3 Model B/B+, mounted to the display as Raspberry Pi documents.
- 4× M3 heat-set inserts for the rear-cover bosses.
- 4× M3×35 mm rear-cover/retention-frame screws.
- Display/Pi mounting uses the display kit's supplied M2.5 screws.
- Thin cable tie or hook-and-loop strap for power-cable strain relief.

## Print order

1. Print `00-test-fit-coupon-black.3mf` first and check the M2.5 slot, M3
   insert pilot, M3 clearance hole, and window-corner fit.
2. Print `02-blackout-bezel-black.3mf`, `03-retention-frame-black.3mf`, and
   `05-screw-cap-black-x4.3mf`.
3. Print `04-rear-cover-blue.3mf`.
4. Print `01-front-shell-blue.3mf` last; it is the largest and longest part.

The `.3mf` plate files are already sliced for a Bambu Lab P1S with a 0.4 mm
nozzle, textured PEI plate, 0.2 mm layers, three walls, 20% grid infill, no
supports, and a 5 mm outer brim. See `print_settings.json` before changing any
setting. Use the actual filament manufacturer's temperatures if they differ.

Slicer estimates from the supplied plates:

| Plate | Time | Filament |
|---|---:|---:|
| 00-test-fit-coupon-black | 23 min | 11.4 g |
| 01-front-shell-blue | 4 hr 43 min | 232.4 g |
| 02-blackout-bezel-black | 33 min | 16.3 g |
| 03-retention-frame-black | 1 hr 29 min | 52.1 g |
| 04-rear-cover-blue | 1 hr 47 min | 81.0 g |
| 05-screw-cap-black-x4 | 8 min | 0.7 g |

## Assembly order

1. Heat-set the four M3 inserts into the rear-facing bosses in the front shell.
2. Slide the black bezel into the front shell behind the blue face opening.
3. Bench-assemble the Pi 3 and Touch Display 2 according to Raspberry Pi's
   instructions; do not fold or sharply bend the DSI ribbon.
4. Lower the display/Pi assembly into the shell from the rear. The bezel is
   captured between the blue front shell and display glass; do not compress or
   clamp the active display area.
5. Align the retention frame with the display rear enclosure mounting positions
   and fasten with the appropriate supplied M2.5 screws. The slots intentionally
   allow small positional tolerance.
6. Route the DSI ribbon and GPIO power cable in gentle service loops, clear of
   screw bosses and shell seams.
7. Strain-relieve the incoming micro-USB power cable through the rear notch and
   cable-tie slots before closing the cover.
8. Install the rear cover with four M3×35 screws; each screw passes through the
   cover and a retention-frame column before threading into a front-shell insert.
   Press the four black caps into the front recesses if desired.

## Fit constraints for Electronics to confirm

- Exact Pi variant (3B or 3B+) and its final orientation on the display rear.
- Whether the display rear enclosure mounting positions measure the documented
  nominal 70.71 × 140 mm pitch on the physical unit.
- Whether the micro-USB plug/cable boot fits the 20 × 12 mm rear notch; use a
  right-angle cable internally if the straight plug is too deep.
- Final DSI ribbon and GPIO power cable service-loop shapes.
- Actual assembled display + Pi + cable depth before final print. The CAD
  reserves a 60 mm total shell depth.
- Whether a heatsink is fitted and whether it changes rear clearance or vent
  placement.
- Vent banks are passive only: ten 20 × 3 mm slots per bank, about 600 mm²
  nominal open area per bank before print tolerance.
