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

- 3D-printed housing matching the reference: faceted blue face plate, recessed
  black landscape eye aperture, decorative brow-bar shape, and corner caps.
- Blue glow PLA for the front shell and rear cover; black PLA for the aperture,
  retention frame, and cosmetic caps.
- Interior mounting for the Pi 3 and display; access for power cable.

#### Housing fit and electronics-owned mechanical constraints

These constraints coordinate with the 3D-print housing and use Raspberry Pi's
Touch Display 2 documentation as the electrical authority. Final CAD should use
the official STEP model plus measurements of Michael's physical unit because
published dimensions are approximate.

- Display: official Raspberry Pi Touch Display 2, 7-inch; the panel is native
  portrait but physically mounted landscape in the horizontal head. In final
  landscape orientation, approximate documented dimensions are 189.32 ×
  120.24 mm outer, 154.56 × 86.94 mm active area, and 14.92 mm depth. Use a
  nominal 140 × 70.71 mm rear-enclosure mounting pitch and a 58 × 49 mm Pi
  mounting pitch in landscape, then verify both against Michael's physical unit
  before the full print because Raspberry Pi marks these dimensions
  reference-only.
- Final shell openings are measured from the center of the 154.56 × 86.94 mm
  active screen in landscape: eye pill window 154 × 75 mm with R30 corners,
  centered 9 mm below screen center; status window 74 × 12 mm, centered 36.5 mm
  above screen center. The eye opening is the physical poke boundary; no touch
  phase requires an area covered by the shell. Its lower edge extends about
  3 mm beyond the active screen, so the web hit test must accept the whole
  on-screen part of the exposed eye pill including its reachable edges and
  corners; the off-screen strip cannot generate browser input.
- Current v1 CAD uses a clear display window of 164.56 × 96.94 mm, leaving the
  full landscape active area reachable with nominal tolerance margin, and a
  display nominal outline clearance of 0.6 mm. Physical fit must be checked
  with the test coupon and Michael's actual display before committing to the
  full print.
- Display rear enclosure mounting pattern used after landscape rotation:
  140 × 70.71 mm, four positions, with 3.2 × 7 mm slots because Raspberry Pi
  marks the product-brief dimensions approximate/reference-only.
- Pi mounting pattern on the display rear used after landscape rotation:
  58 × 49 mm, M2.5; Pi board itself is 85 × 56 mm with up to 16 mm component
  height.
- The Pi 3 mounts directly to the four display rear standoffs with the supplied
  M2.5 screws. Do not support the Pi by its connectors or solder joints and do
  not create a separate Pi mount. In the final landscape head, viewed from the
  rear, the Pi sits in its normal landscape orientation: GPIO along the upper
  edge, USB/Ethernet toward the right, DSI toward the left, and micro-USB/HDMI
  along the bottom. The Pi hole rectangle is not centered along the board's
  85 mm length, so CAD must not center the board outline on the hole-pattern
  center. Official STEP nominal geometry shows the four Pi standoffs projecting
  8.5 mm from the rear frame with 5 mm diameter end pads and M2.5 screw
  interfaces; Raspberry Pi does not publish screw length or thread depth, so
  use only the supplied screws and measure Michael's physical unit before
  considering any substitute.
- Shell envelope: 236 × 164 × 60 mm, within the P1S 256 mm build volume.
- Assembly fastening: four M3 heat-set inserts in front-shell rear bosses,
  four M3×10 screws passing through the removable rear cover and retention-frame
  columns. Insert pilots are 4.2 mm diameter × 9 mm deep.
- Keep enough internal depth for the display/Pi stack plus gentle bends in the
  15-way DSI ribbon and the supplied GPIO power cable. Do not fold, pinch,
  crease, twist, or sharply strain the DSI ribbon. Use a single broad U-loop
  with at least a 10 mm inside bend radius for the DSI ribbon and at least a
  20 mm bend radius for the GPIO power cable, with no tension at connectors.
  Reserve 12–15 mm of rearward service-loop/air clearance behind the Pi's
  tallest-component plane, never compressed by the rear cover, and keep both
  cables clear of screw bosses, shell seams, and vents.
- Only external power leaves the housing: a quality 5 V / 2.5 A-class
  micro-USB supply feeding the Pi. In final landscape orientation the inlet is
  on the Pi's downward bottom edge, adjacent to HDMI, so route and strain-relieve
  the cable downward through a bottom/rear opening. The rear power notch is
  20 × 12 mm with two cable-tie strain-relief slots. Reserve about 25 mm of
  straight plug/boot projection inside the shell plus room for a gentle bend to
  the exit; use a right-angle plug only if Michael's physical fit test shows his
  cable boot is too stiff or long.
- Keep the GPIO power cable path clear between the Pi header top-right pins
  (red 5 V at pin 2 and black ground at pin 6) and display `J1`; no other
  power wiring is allowed.
- Passive cooling only in this iteration. Provide lower/rear intake and
  upper/rear exhaust slots, starting around 500–800 mm² open area per bank,
  without exposing conductive PCB areas to fingers. Current v1 CAD has passive
  upper/lower rear banks, each ten 20 × 3 mm slots (about 600 mm² nominal per
  bank). Keep the nominal 60 mm shell depth until Michael measures the
  assembled stack, reserve the Pi's documented 16 mm maximum component height
  plus up to 8 mm local SoC clearance for a possible low-profile heatsink, and
  decide heatsink use only after the 30-minute kiosk thermal soak.
- Rear service access must allow microSD removal/imaging and cable service;
  USB/Ethernet and HDMI do not need exterior openings.

### QA (`qa`)

- Touch/poke interaction testing on the actual Pi 3 display, not just desktop.
- Hardware acceptance must reproduce the eyes app's touch phases exactly:
  primary-finger poke on touch down inside the eye pill only in `housing=0`
  kiosk mode; no extra poke from additional fingers, long-press menus, or held
  key repeats; 185 ms touched-eye squash; five sub-5-second pokes step curious →
  happy → suspicious → amber annoyed → red shaking upset; a gap over 5 seconds
  restarts at curious; upset holds 4.5 seconds then drops to annoyed; 8 seconds
  idle returns to neutral cyan; eyes blink except while upset.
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
  the same 154 × 75 mm R30 opening centered 9 mm below screen center, clipped
  to the active screen; the 74 × 12 mm status window is display-only and never
  accepts pokes. Keep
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
