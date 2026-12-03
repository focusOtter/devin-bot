# Devin bot head housing

Parametric CadQuery housing for a Raspberry Pi Touch Display 2 (7-inch landscape)
with a Raspberry Pi 5 mounted behind it. The design follows Michael's blue-bot
reference as a wide landscape object: faceted blue shell, stepped recessed
contour, horizontal black eye pill, separate status pill above it, and four
cosmetic corner caps, with 6 mm radii on the shell's eight outer corners.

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

- Raspberry Pi Touch Display 2, 7-inch landscape.
- Raspberry Pi 5, mounted to the display as Raspberry Pi documents.
- 4× M3 heat-set inserts for the rear-cover bosses, sized for the 4.2 mm
  diameter × 9 mm deep printed pilots.
- 4× M3×10 mm rear-cover/retention-frame screws.
- Display/Pi mounting uses the display kit's supplied M2.5 screws and the
  display's integral 8.5 mm standoffs; do not buy substitutes until Michael
  measures the physical screws/thread engagement.
- Thin cable tie or hook-and-loop strap for power-cable strain relief.

## Print order

1. Print `00-test-fit-coupon-black.3mf` first and check the M2.5 slot spacing, M3
   insert pilot, and M3 clearance hole.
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
| 00-test-fit-coupon-black | 35 min | 24.1 g |
| 01-front-shell-blue | 5 hr 2 min | 241.8 g |
| 02-blackout-bezel-black | 52 min | 34.3 g |
| 03-retention-frame-black | 1 hr 6 min | 37.4 g |
| 04-rear-cover-blue | 1 hr 44 min | 77.3 g |
| 05-screw-cap-black-x4 | 8 min | 0.7 g |

## Assembly order

1. Heat-set the four M3 inserts into the rear-facing bosses in the front shell.
2. Slide the black bezel into the front shell behind the blue face opening.
3. Bench-assemble the Pi 5 and Touch Display 2 according to Raspberry Pi's
   instructions; do not fold or sharply bend the DSI ribbon.
4. Lower the display/Pi assembly into the shell from the rear. The bezel is
   captured between the blue front shell and display glass; do not compress or
   clamp the display or the central touch/poke opening.
5. Align the retention frame with the display rear enclosure mounting positions
   and fasten with the appropriate supplied M2.5 screws. The slots intentionally
   allow small positional tolerance.
6. Route the DSI ribbon and GPIO power cable in gentle service loops, clear of
   screw bosses and shell seams.
7. Strain-relieve the incoming USB-C power cable through the rear notch and
   cable-tie slots before closing the cover.
8. Install the rear cover with four M3×10 screws; each screw passes through the
   cover and a retention-frame column before threading into a front-shell insert.
   Press the four black caps into the front recesses if desired.

## Electronics constraints now represented in the CAD

- Pi orientation is normal landscape viewed from the rear: GPIO top,
  USB/Ethernet right, USB-C/micro-HDMI/MIPI bottom; HDMI is unused.
- The Pi mounts directly to the display's integral 8.5 mm standoffs with the
  supplied M2.5 screws; there is no separate shell Pi mount.
- Official STEP geometry places the display enclosure mounting surface 6.46 mm
  behind the front glass and the Pi board front plane 14.92 mm behind it. The
  resulting frame-to-board gap is 3.46 mm, and rear service-loop air clearance
  is about 18.5 mm behind a 16 mm tallest-component plane.
- Keep DSI bends at 10 mm radius or greater, GPIO-power bends at 20 mm or
  greater, and never compress either cable with the rear cover.
- Michael's straight USB-C cable is the baseline. Reserve about 25 mm of
  plug/boot projection below the Pi plus gentle bend room; the 23 × 16 mm rear
  notch is centered at x = -30.1 mm under the Pi 5 USB-C port and is sized at
  23 × 16 mm so the official straight plug boot can pass during cable service.
- Cooling: passive only, with a low-profile heatsink within the existing 8 mm
  SoC allowance, lower/rear intake and upper/rear exhaust banks at about
  780 mm² each, plus a roughly 940 mm² midline vent bank behind the Pi 5.

## Physical checks still required

- Physical enclosure pitch/standoff positions, supplied M2.5 screw length/thread
  engagement, and USB-C plug/boot fit.
- Final DSI/GPIO cable loop shapes and a 30-minute thermal soak.
- Shell center and active-screen center are coincident. The eye opening is
  154 × 71 mm centered 7 mm below center; the status opening is 74 × 12 mm
  centered 36.5 mm above center. This matches `?housing=0`: the eye visor fills
  nearly all active pixels without extending past the active bottom and the status slot is fully touchscreen-backed near
  the top edge. With the kiosk app's 92% width and 1 mm vertical inset, the lit
  status pill is about 68 × 10 mm. Keep poke/status content inside those openings.
  The dimensioned render includes the active-screen overlay for the app team.
