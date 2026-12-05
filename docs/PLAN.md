# devin-bot — Project Plan

A physical blue Devin bot: a poke-able pair of glowing eyes running as a web app,
first tested on Vercel, then running full screen on a Raspberry Pi 5 with the
official Pi Touch Display 2, inside a 3D-printed housing in blue glow PLA.

Project tag: `app-devin-bot`. Lead: Devin Bot Lead.

## Goals

- A web app that renders expressive LED-matrix-style eyes (per Michael's
  reference image) that react to touch/poke input.
- A poke changes the expression; repeated pokes escalate until the eyes turn
  red and upset.
- Runs full screen on a Raspberry Pi 5 + official Touch Display 2.
- Touch-to-track face following: poking an eye activates ~20 seconds of pupil
  tracking against the nearest face seen by the Pi 5 USB camera (`/dev/video0`),
  then relaxes back to idle (#29, #30).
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
- Touch-to-track face following (#29): subscribes to the Pi face-tracker
  WebSocket (`ws://localhost:8765/faces`, overridable via `?faces=` or
  `?faces=mock`), picks the largest detected face box as nearest, tracks for
  ~20 seconds after a poke, and relaxes smoothly back to idle.

### Firmware / on-device (`firmware`)

- Raspberry Pi 5 (`focusotter5`) setup: current Raspberry Pi OS (64-bit) with desktop, desktop
  autologin, screen blanking disabled, and labwc autostart launching Chromium
  in kiosk mode. Implementation lives in `firmware/pi-kiosk/`.
- USB camera face-tracking service (#30): reads the Arkmicro USB2.0 PC Camera
  (`18ec:9186`, UVC, `/dev/video0`, 640×480) on `focusotter5` using OpenCV Haar
  face detection behind a swappable detector adapter, and broadcasts normalized
  face boxes over WebSocket at `ws://localhost:8765/faces` (~10–15 Hz, no
  handshake, allows any Origin, sends empty `faces: []` when no face is
  present). Camera opens only after a poke (on client connect), turns off ~10 s
  after losing the face / on client close, and never stores video. Installer
  configures Chromium 156 managed policy
  `/etc/chromium/policies/managed/devin-bot.json`
  (`LocalNetworkAccessAllowedForUrls`) so the HTTPS kiosk page opens
  `ws://localhost:8765/faces` without a prompt.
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
- Interior mounting for the Pi 5 and display; access for power cable.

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
  USB-C/HDMI bottom. The Pi 5 board is 85 × 56 mm with up to 16 mm component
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
- DSI FFC requirement from Electronics/Raspberry Pi: with the permanent Pi 5,
  this 7-inch Touch Display 2 uses the supplied 22-way-to-15-way Standard–Mini
  Display FFC. The 15-way-to-15-way cable is the Pi 3/4 legacy cable, and the
  22-way-to-22-way Mini–Mini cable belongs to the 10-inch Touch Display 2;
  neither is correct here.
- Pi 5 DSI routing requirement from Electronics: use the supplied 22-way-to-15-way
  Standard–Mini Display FFC. The wider 15-way end goes to the Touch Display 2 and
  the narrower 22-way end goes to the Pi 5; Raspberry Pi's reference cable is
  200 mm long, about 16 mm wide at the 15-way end and 11.5 mm wide at the 22-way
  end. At the display the contacts face upward/away from the display; at the Pi
  they face toward the Ethernet/USB-A ports. Route it from the display's central
  rear FFC connector in one broad, planar U-loop across the retention frame's
  open center to whichever Pi 5 CAM/DISP mini connector on the left edge gives
  an untwisted loop (Touch Display 2 is auto-detected). Do not fold,
  pinch, crease, twist, sharply strain, or tension the ribbon; minimum inside
  bend radius is 10 mm, so leave at least 20 mm across the loop. Reserve 12–15 mm
  of rearward service-loop clearance behind the Pi tallest-component plane and
  never let the rear cover compress either cable. Give the round GPIO power cable
  at least a 20 mm inside bend radius. Keep both cables clear of screw bosses,
  shell seams, and vents. HDMI is unused.
- Pi 5 power-port datum for the rear cover: in the fixed landscape orientation
  the USB-C power receptacle is on the Pi's bottom long edge, opposite the GPIO
  header, centered 11.2 mm from the board's left edge (Raspberry Pi mechanical
  drawing RP-008347-DS-1). With the official-STEP-derived mounted board center
  1.21 mm right of display/housing center, its nominal centerline is x = -30.09 mm
  on the y = -28 mm board-bottom edge relative to display/housing center
  (x positive right and y positive up as viewed from the rear). Align
  power-cable routing with x ≈ -30 mm, not the shell centerline. Raspberry Pi
  marks these dimensions approximate; verify the physical unit before final print.
  The fixed shell's flat inner bottom is nominally 48.5 mm below that board edge
  at this x position, so a 25–30 mm straight plug zone fits with room left for
  the later rearward turn and strain relief.
- Power requirement from Electronics: assume Michael uses the official Raspberry
  Pi 27 W USB-C supply with a straight plug unless he says otherwise. Its product
  brief gives a 24 mm long × 19 mm wide × 12 mm high plug body and 6.7 mm metal
  tongue. Reserve at least 25 mm of straight, unobstructed insertion-axis
  projection beyond the Pi bottom edge before the cable bends; use 30 mm as the
  design target so the boot is never bent or compressed at the connector. The
  revised 23 × 16 mm rear notch is sized so the nominally 19 × 12 mm straight
  boot can pass during cable service, while the enclosed cable-tie slots provide
  strain relief in normal use. For an
  unmeasured right-angle USB-C option, conservatively keep the same 30 mm
  insertion-axis envelope: the USB-C specification permits a 30 mm overall
  right-angle plug envelope, and the side-exiting cable must also have an
  unobstructed lateral path. The right-angle plug saves the extra cable-bend room
  beyond that envelope; it does not remove the plug-body envelope itself. Do not
  reduce the 30 mm reserve until Michael chooses and measures a specific cable.
  Use the official 27 W supply as baseline because Pi 5 can otherwise restrict
  USB power and the display adds a 2.4 W load; the one observed low-power report
  is consistent with an underrated supply or cable. Keep the GPIO power cable path
  clear between Pi header pin 2 (red, 5 V) and pin 6 (black, ground), with the
  cable's blank middle hole over pin 4, and display `J1`; no other power wiring
  is allowed.
- Cooling change from the Pi 3 notes: passive cooling remains the baseline and
  no fan/Active Cooler opening is required today, but Pi 5 runs hotter than the
  Pi 3, so a low-profile passive heatsink is now strongly recommended rather than
  a purely optional afterthought. Preserve up to 8 mm local height above the SoC
  for that heatsink. Keep lower/rear intake and upper/rear exhaust, do not reduce
  the prior roughly 600 mm² open area per bank. The revised cover uses 26 × 3 mm
  slots: about 780 mm² in each upper/lower bank and about 936 mm² in the added
  midline bank before tolerance. Do not expose
  conductive PCB areas to fingers. Raspberry Pi throttles progressively from
  80–85 °C, so run the 30-minute kiosk thermal soak with the production URL;
  if the Pi approaches 80 °C, enlarge vents/improve heatsinking before considering
  an Active Cooler, which would need separate height and fan-connector clearance
  validation at the upper-right of the Pi.
- Mechanical/electrical source documents for these constraints:
  [Raspberry Pi 5 mechanical drawing RP-008347-DS-1](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008347-DS-1-raspberry-pi-5-mechanical-drawing.pdf),
  [Touch Display 2 7-inch product brief RP-010429-MM-3](https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010429-MM-3-touch-display-2-7-inch-product-brief.pdf),
  [Standard–Mini Display cable reference drawing RP-008145-DS-1](https://pip-assets.raspberrypi.com/categories/903-flexible-printed-circuit-fpc-cable-for-display-and-camera/documents/RP-008145-DS-1-mini-display-cable-200mm-reference-drawing.pdf),
  [27 W USB-C Power Supply product brief RP-008245-DS-1](https://pip-assets.raspberrypi.com/categories/898-raspberry-pi-27w-usb-c-power-supply/documents/RP-008245-DS-1-27w-usb-c-power-supply-product-brief.pdf),
  [Raspberry Pi Touch Display 2 connection documentation](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html),
  and USB Type-C Cable and Connector Specification Release 2.4 Figure 3-4
  (linked from [USB-IF's specification library/conformity page](https://usb.org/euconformity)).
- Rear service access must allow microSD removal/imaging and cable service;
  USB/Ethernet and HDMI do not need exterior openings.
- Rear fastening positions are x = ±70 mm, y = ±67 mm so the retention columns
  and rear-cover screw seats clear the constant-distance diagonal cavity walls.
  Cosmetic front caps use the reference positions x = ±62 mm, y = ±67 mm.
- Still physically confirm before full print: enclosure pitch and standoff
  positions on the actual unit, supplied M2.5 screw length,
  USB-C boot fit and power-notch alignment at x ≈ -30 mm, final cable loop shape,
  heatsink fit, and thermal soak result.

### QA (`qa`)

- Touch/poke interaction testing on the actual Pi 5 display, not just desktop.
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
2. **Pi kiosk build** — app runs full screen on the Pi 5 touch display,
   boots straight into it.
3. **Housing v1** — printed face plate + body in blue glow PLA; display and Pi
   mounted inside.
4. **Assembled bot** — everything together, pokes register through the housing
   on the touch display, expressions escalate correctly.
5. **Touch-to-track camera following (#29, #30)** — Pi 5 USB camera tracker
   streams face boxes over `ws://localhost:8765/faces`; poking an eye tracks
   the nearest face for ~20 s and relaxes back to idle.

## Interfaces between parts

- **firmware → web (face stream, #29 / #30)**: local WebSocket at
  `ws://localhost:8765/faces` (overridable via `?faces=` in the eyes app URL;
  `?faces=mock` for off-Pi testing). One JSON text frame per processed camera
  frame (~10–15 Hz, sent even with no faces):
  `{"v":1,"t":<epoch ms>,"frame":{"w":640,"h":480},"faces":[{"x":0.52,"y":0.41,"w":0.18,"h":0.24,"score":0.93}]}`
  where `x, y` is box center and `w, h` is box size, all normalized `0..1` in
  raw (unmirrored) camera coordinates with `y = 0` at top. No handshake; allow
  any Origin; the web app selects the largest box as nearest and reconnects on
  drop.

- **web → firmware**: the Pi kiosk only needs an HTTPS URL and full-screen
  touch input; the production kiosk URL must include `?housing=0`, and the web
  app must work with pointer/touch events at the rotated 1280 × 720 landscape
  viewport with no scrolling or zooming. In that kiosk mode only touches inside
  the eye pill count; touches on the status slot or elsewhere do nothing.
  Keep the implementation lightweight: prefer CSS transforms/compositing over
  heavy blur/filter effects or WebGL.
- **web → hardware**: eye shape, spacing, and the top bar must match the
  housing's final openings listed above so the printed face aligns with what's
  on screen. In `housing=0` the eye-pill hit test and rendered clip must use
  the same 154 × 71 mm R30 opening centered 7 mm below screen center; the
  74 × 12 mm status window is display-only and never accepts pokes. Keep
  essential eye pixels inside the exposed opening rather than relying on glass
  hidden by the shell.
- **firmware → hardware**: housing must fit the Pi 5 + display stack and leave
  the touchscreen fully exposed and flush to the face plate; preserve gentle
  DSI/GPIO cable service loops, rear/bottom power-cable strain relief, rear
  service access, and passive intake/exhaust vents listed above. Electronics owns
  confirmation of cable routing, exact Pi orientation, USB-C plug geometry,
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
  cage image: Raspberry Pi documents this kiosk path, and desktop rotation keeps
  landscape/inverted touch mapping automatic for Michael's physical setup.
- Blue glow PLA first choice, black PLA fallback.
