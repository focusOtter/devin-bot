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
- Deployed on Vercel for fast iteration and testing before hardware work.

### Firmware / on-device (`firmware`)

- Raspberry Pi 3 setup: OS image, kiosk-mode browser (full-screen Chromium or
  equivalent) loading the deployed web app.
- Boot-to-eyes: device powers on straight into the full-screen app.
- Display settings for the official Pi touch display (resolution, rotation,
  touch input mapping).

### Hardware (`hardware`)

- 3D-printed housing matching the reference: faceted blue face plate with 38 mm corner cuts, a constant-distance 5.5 mm cavity inset, recessed
  contour, horizontal black eye pill, separate status pill above it, and corner caps.
- Blue glow PLA for the front shell and rear cover; black PLA for the aperture,
  retention frame, and cosmetic caps.
- Interior mounting for the Pi 3 and display; access for power cable.

Current housing fit constraints (v1 CAD in `hardware/head_housing/`):

- Touch Display 2 official dimensions used in landscape: 189.32 × 120.24 × 14.92 mm
  outer, 154.56 × 86.94 mm active area, rear frame about 168.55 × 99.71 mm.
- Reference-matching faceplate: a stepped blue recessed contour, horizontal
  black eye pill 172 × 82 mm (R34, centered 6 mm below screen/shell center),
  and separate status pill 78 × 10 mm centered 45 mm above screen/shell
  center. The shell and screen centers are coincident; the active screen is
  154.56 × 86.94 mm, so the eye pill fills/clips against the active screen edges as in `?housing=0`;
  the status slot is intentionally centered 1.53 mm above the active-area top,
  leaving its lower strip touchscreen-backed. Poke input is hit-tested inside the
  rounded eye opening by the kiosk app.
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
  using the display kit's supplied M2.5 screws; no separate shell Pi mount.
  Pi orientation is normal landscape viewed from the rear: GPIO along the top,
  USB/Ethernet right, DSI left, micro-USB/HDMI bottom. The Pi board is 85 × 56 mm
  with up to 16 mm component height.
- Official-STEP rotation used in the CAD places Pi standoff centers at
  x = -37.79/+20.21 mm and y = ±24.5 mm relative to display center; because the
  Pi holes are offset along the board length, the board outline center is about
  1.21 mm right of display center. Verify on Michael's physical unit.
- Pi standoffs project 8.5 mm and have 5 mm diameter end pads. Nominal Pi board
  front plane is 22.32 mm behind the exterior shell face, leaving 3.46 mm clear
  behind the retention frame. With 16 mm maximum components, the tallest-component
  plane is 38.32 mm and the rear-cover inner face is 56.8 mm, leaving about
  18.5 mm service-loop/air clearance (satisfying the no-compression requirement).
- Cable requirement from Electronics: DSI FFC inside bend radius at least 10 mm;
  GPIO power cable bend radius at least 20 mm; reserve 12–15 mm rearward
  service-loop clearance behind the Pi tallest-component plane and never let the
  rear cover compress either cable. HDMI is unused.
- Power requirement from Electronics: Michael's straight micro-USB supply is
  baseline. Reserve about 25 mm of straight plug/boot projection from the Pi
  bottom edge plus gentle bend room; the 20 × 12 mm rear notch passes and
  strain-relieves the cable, not the whole plug. Use a right-angle plug only if
  Michael's physical fit test fails.
- Passive cooling only: optional heatsink with up to 8 mm local SoC clearance,
  lower/rear intake and upper/rear exhaust. Current rear banks are ten
  20 × 3 mm slots each (about 600 mm² nominal per bank before tolerance).
- Rear fastening positions are x = ±80 mm, y = ±61 mm so the retention columns
  and rear-cover screw seats clear the constant-distance diagonal cavity walls.
  Cosmetic front caps use the reference positions x = ±62 mm, y = ±67 mm.
- Still physically confirm before full print: Pi 3B vs 3B+ identity, enclosure
  pitch and standoff positions on the actual unit, supplied M2.5 screw length,
  micro-USB boot fit, final cable loop shape, and thermal soak result.

### QA (`qa`)

- Touch/poke interaction testing on the actual Pi 3 display, not just desktop.
- Expression escalation timing and reset behavior.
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

- **web → firmware**: the Pi kiosk only needs a URL and full-screen touch
  input; the web app must work with touch events and at the display's native
  resolution with no scrolling or zooming.
- **web → hardware**: eye shape, spacing, and the top bar must match the
  housing's openings so the printed face aligns with what's on screen; the web
  app should expose eye size/offset config if alignment needs tuning.
- **firmware → hardware**: housing must fit the Pi 3 + display stack and leave
  the touchscreen fully exposed and flush to the face plate. Electronics owns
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
- Blue glow PLA first choice, black PLA fallback.
