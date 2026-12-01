# devin-bot — Project Plan

A physical blue Devin bot: a poke-able pair of glowing eyes running as a web app,
first tested on Vercel, then running full screen on a Raspberry Pi 3 with the
official Pi touch display, inside a 3D-printed housing in blue glow PLA.

Project tag: `app-devin-bot`. Lead: Devin Bot Lead.

## Goals

- A web app that renders expressive LED-matrix-style eyes (per Michael's
  reference image) that react to touch/poke input.
- A poke changes the expression; repeated pokes escalate until the eyes turn
  red and upset.
- Runs full screen on a Raspberry Pi 3 + official touch display.
- A printed housing (blue glow PLA preferred, black PLA acceptable) that frames
  the display and mounting holes shown in the reference.
- No sound and no microphone in this iteration.

## Non-goals (this iteration)

- Audio output, microphone input, or voice interaction.
- Networking features beyond what the web app needs to load.
- Any companion mobile app or remote control.

## Scope

### Web app (`web`)

- Single-page web app rendering the two LED-dot-matrix eyes and the status
  "mouth" bar from the reference image.
- Expression state machine: idle/neutral → varied expressions on each poke →
  increasingly annoyed → red upset state after repeated pokes; cooldown back to
  neutral after no input for a while.
- Full-screen, kiosk-friendly: no chrome, dark background, touch-first
  (pointer events, no hover-only interactions).
- Deployed on Vercel for fast iteration and testing before hardware work;
  current production eyes URL for the physical kiosk:
  https://devin-bot-one.vercel.app/?housing=0 (`housing=0` hides the
  web-drawn housing because the printed shell supplies the exterior).

### Firmware / on-device (`firmware`)

- Raspberry Pi 3 setup: current Raspberry Pi OS (64-bit) with desktop, desktop
  autologin, screen blanking disabled, and labwc autostart launching Chromium
  in kiosk mode. Implementation lives in `firmware/pi-kiosk/`.
- Boot-to-eyes: device powers on without keyboard/mouse into the full-screen
  app; the kiosk can boot into a local black/cyan display/touch test pattern
  before Michael switches it to the production eyes URL.
- Display settings for the official Pi touch display: the panel is native
  720 × 1280 portrait, but the bot head mounts it horizontally. Rotate the
  desktop output to a 1280 × 720 landscape viewport with `wlr-randr` inside
  the labwc session (default transform 90, configurable to 270 if the final
  assembly is upside down) so touch mapping follows automatically.
- The eyes app URL is configurable in `~/.config/devin-bot-kiosk/eyes-url` via
  `firmware/pi-kiosk/install-devin-bot-kiosk.sh --url ...`.

### Hardware (`hardware`)

- 3D-printed housing matching the reference: faceted blue face plate with 38 mm corner cuts and 6 mm radii on all eight outer corners, a constant-distance 5.5 mm cavity inset, recessed 10 mm
  contour, horizontal black eye pill, separate status pill above it, and corner caps.
- Blue glow PLA for the front shell and rear cover; black PLA for the aperture,
  retention frame, and cosmetic caps.
- Interior mounting for the Pi 3 and display; access for power cable.

#### Housing fit and electronics-owned mechanical constraints

These constraints coordinate with the 3D-print housing and use Raspberry Pi's
Touch Display 2 documentation as the electrical authority. Final CAD uses the
official STEP model plus measurements of Michael's physical unit because
published dimensions are approximate.

- Touch Display 2 official dimensions used in landscape: 189.32 × 120.24 × 14.92 mm
  outer, 154.56 × 86.94 mm active area, rear frame about 168.55 × 99.71 mm.
- Reference-matching faceplate: a stepped blue 10 mm visual recessed contour (9 mm sunken band plus a 1 mm supported lip), horizontal
  black eye pill 154 × 71 mm (R30, centered 7 mm below screen/shell center),
  and touchscreen-backed status pill opening 74 × 12 mm centered 36.5 mm above screen/shell
  center. The shell and screen centers are coincident; the active screen is
  154.56 × 86.94 mm, so the eye pill is about the reference 2:1 proportion and nearly fills the
  active screen width; the status slot spans y = +30.5 to +42.5 mm, fully inside the active-area top at +43.47 mm with 0.97 mm clearance. Poke input is hit-tested inside the rounded
  eye opening by the kiosk app; no touch phase requires an area covered by the
  shell, and the behavioral touch contract lives in `docs/TOUCH.md`. The eye opening spans y = -42.5 to +28.5 mm, keeping a
  0.97 mm inactive margin above the active-screen bottom at -43.47 mm while
  preserving the approved top edge, width, and dominant reference look.
- Display nominal outline clearance: 0.6 mm; physical fit must be checked with
  the test coupon and Michael's actual display before committing to the full print.
- Display rear enclosure mounting pattern used after landscape rotation: 140 × 70.71 mm,
  four positions, with 3.2 × 7 mm slots because Raspberry Pi marks the product-brief
  dimensions approximate/reference-only.
- Official STEP-derived stack: the enclosure mounting surface is 6.46 mm behind
  the front glass, while the published 14.92 mm display depth already includes
  the 8.5 mm Pi standoffs. The retention frame starts 13.86 mm behind the
  exterior shell face (5 mm front + 2.4 mm bezel + 6.46 mm display offset).
- Pi mounting pattern on the display rear used after landscape rotation: 58 × 49 mm,
  using the display kit's supplied M2.5 screws; no separate shell Pi mount and no
  support by connectors or solder joints. Pi orientation is normal landscape
  viewed from the rear: GPIO along the top, USB/Ethernet right, DSI left,
  micro-USB/HDMI bottom. The Pi board is 85 × 56 mm with up to 16 mm component
  height.
- Official-STEP rotation used in the CAD places Pi standoff centers at
  x = -37.79/+20.21 mm and y = ±24.5 mm relative to display center; because the
  Pi holes are offset along the board length, the board outline center is about
  1.21 mm right of display center. Verify on Michael's physical unit. Raspberry
  Pi does not publish screw length or thread depth, so use only the supplied
  screws and measure Michael's physical unit before considering any substitute.
- Pi standoffs project 8.5 mm and have 5 mm diameter end pads. Nominal Pi board
  front plane is 22.32 mm behind the exterior shell face, leaving 3.46 mm clear
  behind the retention frame. With 16 mm maximum components, the tallest-component
  plane is 38.32 mm and the rear-cover inner face is 56.8 mm, leaving about
  18.5 mm service-loop/air clearance (satisfying the no-compression requirement).
- DSI FFC requirement from Electronics/Raspberry Pi: this is the 7-inch
  Touch Display 2, so Pi 3 uses the supplied 15-way-to-15-way FFC and Pi 5
  uses the supplied 22-way-to-15-way Standard–Mini Display FFC. The 22-way-to-22-way
  Mini–Mini cable belongs to the 10-inch Touch Display 2 and is not correct here.
- Cable requirement from Electronics: do not fold, pinch, crease, twist, or
  sharply strain the DSI ribbon. Use a single broad U-loop with inside bend
  radius at least 10 mm for the DSI ribbon and at least 20 mm for the GPIO power
  cable, with no tension at connectors. Reserve 12–15 mm of rearward service-loop
  clearance behind the Pi tallest-component plane and never let the rear cover
  compress either cable. Keep both cables clear of screw bosses, shell seams,
  and vents. HDMI is unused.
- Power requirement from Electronics: Michael's straight micro-USB supply is
  baseline, a quality 5 V / 2.5 A-class supply feeding the Pi. Reserve about
  25 mm of straight plug/boot projection from the Pi bottom edge plus gentle
  bend room; the 20 × 12 mm rear notch passes and strain-relieves the cable,
  not the whole plug. Use a right-angle plug only if Michael's physical fit test
  fails. On both Pi 3 and Pi 5, keep the GPIO power cable path clear between
  Pi header pin 2 (red, 5 V) and pin 6 (black, ground), with the cable's
  blank middle hole over pin 4, and display `J1`; no other power wiring is allowed.
- Passive cooling only: optional heatsink with up to 8 mm local SoC clearance,
  lower/rear intake and upper/rear exhaust, starting around 500–800 mm² open
  area per bank without exposing conductive PCB areas to fingers. Current rear
  banks are ten 20 × 3 mm slots each (about 600 mm² nominal per bank before
  tolerance). Decide heatsink use only after the 30-minute kiosk thermal soak.
- Rear service access must allow microSD removal/imaging and cable service;
  USB/Ethernet and HDMI do not need exterior openings.
- Rear fastening positions are x = ±70 mm, y = ±67 mm so the retention columns
  and rear-cover screw seats clear the constant-distance diagonal cavity walls.
  Cosmetic front caps use the reference positions x = ±62 mm, y = ±67 mm.
- Still physically confirm before full print: Pi 3B vs 3B+ identity, enclosure
  pitch and standoff positions on the actual unit, supplied M2.5 screw length,
  micro-USB boot fit, final cable loop shape, and thermal soak result.

### QA (`qa`)

- Touch/poke interaction testing on the actual Pi 3 display, not just desktop.
- Hardware acceptance must reproduce `docs/TOUCH.md` exactly. The shell's
  touch constraint is the exposed eye pill in `housing=0` kiosk mode: taps on
  the eyes and center gap count; the status bar and screen edges outside the
  pill are not touch targets.
- Cold-boot-to-app time and recovery after power loss.

### Content (`content`)

- Reference renders/photos of expressions and the printed housing.
- Build notes Michael can share.

## Milestones

1. **Vercel prototype** — eyes render in the browser, poke changes expression,
   red upset state on repeated pokes. Tested at a Vercel preview URL.
2. **Pi kiosk build** — app runs full screen on the Pi 3 touch display,
   boots straight into it.
3. **Housing v1** — printed face plate + body in blue glow PLA; display and Pi
   mounted inside.
4. **Assembled bot** — everything together, pokes register through the housing
   on the touch display, expressions escalate correctly.

## Interfaces between parts

- **web → firmware**: the Pi kiosk only needs an HTTPS URL and full-screen
  touch input; the production kiosk URL must include `?housing=0`, and the web
  app must work with pointer/touch events at the rotated 1280 × 720 landscape
  viewport with no scrolling or zooming. In that kiosk mode only touches inside
  the eye pill count; touches on the status slot or elsewhere do nothing.
  Because Pi 3 is the minimum kiosk platform, prefer CSS transforms/compositing
  over heavy blur/filter effects or WebGL.
- **web → hardware**: eye shape, spacing, and the top bar must match the
  housing's final openings listed above so the printed face aligns with what's
  on screen. In `housing=0` the eye-pill hit test and rendered clip must use
  the same 154 × 71 mm R30 opening centered 7 mm below screen center; the
  74 × 12 mm status window is display-only and never accepts pokes. Keep
  essential eye pixels inside the exposed opening rather than relying on glass
  hidden by the shell.
- **firmware → hardware**: housing must fit the Pi 3 + display stack and leave
  the touchscreen fully exposed and flush to the face plate; preserve gentle
  DSI/GPIO cable service loops, rear/bottom power-cable strain relief, rear
  service access, and passive intake/exhaust vents listed above. Electronics owns
  confirmation of cable routing, exact Pi orientation, micro-USB plug geometry,
  heatsink use, and thermal validation against the openings listed above.

## Assets

- Google Drive asset folder: _TBD — link goes here once created._
- Reference image (Michael's render of the blue bot face): stored in Drive
  alongside this doc's folder.

## Decisions log

- Vercel first, Pi second: iterate on expressions in the browser before
  touching hardware.
- Web app on the Pi (not a native/pygame build): one codebase, kiosk browser.
- Raspberry Pi OS with desktop + labwc autostart, rather than a custom Lite /
  cage image: Raspberry Pi documents this kiosk path, Pi 3 meets its minimum,
  and desktop rotation keeps landscape/inverted touch mapping automatic for
  Michael's physical setup.
- Blue glow PLA first choice, black PLA fallback.
