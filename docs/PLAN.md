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

- 3D-printed housing matching the reference: faceted blue face plate, recessed
  black landscape eye aperture, decorative brow-bar shape, and corner caps.
- Blue glow PLA for the front shell and rear cover; black PLA for the aperture,
  retention frame, and cosmetic caps.
- Interior mounting for the Pi 3 and display; access for power cable.

Current housing fit constraints (v1 CAD in `hardware/head_housing/`):

- Touch Display 2 official dimensions used in landscape: 189.32 × 120.24 × 14.92 mm
  outer, 154.56 × 86.94 mm active area, rear frame about 168.55 × 99.71 mm.
- Clear display window: 158.56 × 90.94 mm, leaving the full landscape active area
  reachable with nominal tolerance margin.
- Display nominal outline clearance: 0.6 mm; physical fit must be checked with
  the test coupon and Michael's actual display before committing to the full print.
- Display rear enclosure mounting pattern used after landscape rotation: 140 × 70.71 mm,
  four positions, with 3.2 × 7 mm slots because Raspberry Pi marks the product-brief
  dimensions approximate/reference-only.
- Pi mounting pattern on the display rear used after landscape rotation: 58 × 49 mm,
  M2.5; Pi board itself is 85 × 56 mm with up to 16 mm component height.
- Shell envelope: 236 × 164 × 60 mm, within the P1S 256 mm build volume.
- Assembly fastening: four M3 heat-set inserts in front-shell rear bosses,
  four M3×10 screws passing through the removable rear cover and retention-frame columns. Insert pilots are 4.2 mm diameter × 9 mm deep.
- Cable constraint left for Electronics: rear power notch is 20 × 12 mm with
  two cable-tie strain-relief slots; confirm the chosen micro-USB cable boot,
  whether a right-angle plug is needed, and which rear/side edge the cable exits
  in the final landscape Pi rotation.
- Mounting constraint left for Electronics: confirm the actual display standoff
  height, thread, screw length, DSI/HDMI/power connector positions after rotation,
  and safe ribbon bend radius/service-loop depth.
- Cable constraint left for Electronics: internal volume is open behind the
  retention frame for gentle DSI ribbon and GPIO-power service loops; confirm
  final loop shape and keep both clear of screw bosses and seams.
- Vent constraint left for Electronics: passive upper/lower rear banks, each
  ten 20 × 3 mm slots (about 600 mm² nominal per bank); confirm whether a
  heatsink or measured thermal test changes placement.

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
