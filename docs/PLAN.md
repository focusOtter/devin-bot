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

- 3D-printed housing matching the reference: faceted face plate, two eye
  openings, mounting holes top and bottom.
- Blue glow PLA preferred; black PLA is the fallback if glow filament doesn't
  read well.
- Interior mounting for the Pi 3 and display; access for power cable.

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
  the touchscreen fully exposed and flush to the face plate.

## Assets

- Google Drive asset folder: _TBD — link goes here once created._
- Reference image (Michael's render of the blue bot face): stored in Drive
  alongside this doc's folder.

## Decisions log

- Vercel first, Pi second: iterate on expressions in the browser before
  touching hardware.
- Web app on the Pi (not a native/pygame build): one codebase, kiosk browser.
- Blue glow PLA first choice, black PLA fallback.
