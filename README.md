# devin-bot

Blue Devin bot: a glowing, poke-able eyes web app on Vercel, running full screen on a Raspberry Pi 5 (`focusotter5`) with a 7-inch Touch Display 2 and USB camera face tracking, inside a parametric 3D-printed Bambu P1S housing.

- **Live eyes app:** <https://devin-bot-one.vercel.app> (kiosk mode: [`?housing=0`](https://devin-bot-one.vercel.app/?housing=0))
- **Project plan:** [`docs/PLAN.md`](docs/PLAN.md)
- **Project board:** [GitHub Project #5](https://github.com/users/mtliendo/projects/5) (Todo · Doing · Review · Done)
- **Active tracking:** [Issues](https://github.com/focusOtter/devin-bot/issues) (touch-to-track: [#29](https://github.com/focusOtter/devin-bot/issues/29) web app · [#30](https://github.com/focusOtter/devin-bot/issues/30) Pi camera service)

## Architecture

![Devin Bot System Architecture](docs/architecture.svg)

## Repository map

| Path | What lives here |
| --- | --- |
| [`app/`](app/) | Next.js 16 + React 19 eyes web app, poke state machine, kiosk geometry, and Vitest suite |
| [`firmware/pi-kiosk/`](firmware/pi-kiosk/) | Raspberry Pi 5 kiosk installer, labwc autostart, display rotation, and validation scripts |
| [`hardware/head_housing/`](hardware/head_housing/) | Parametric CadQuery source (`head_housing.py`), STEP/STL exports, 6 sliced Bambu P1S `.3mf` plates, and renders |
| [`hardware/bom.md`](hardware/bom.md) | Bill of materials and wiring docs ([`pi3-touch-display-wiring.md`](hardware/pi3-touch-display-wiring.md)) |
| [`docs/`](docs/) | [`PLAN.md`](docs/PLAN.md), [`TOUCH.md`](docs/TOUCH.md), and [`architecture.svg`](docs/architecture.svg) |

## Eyes web app

Use Node.js 24 and npm:

```sh
npm ci
npm run dev
```

Open <http://localhost:3000> and tap or click anywhere on the face. With no more
than five seconds between pokes, the fourth poke turns the face amber and the
fifth turns it red. After 4.5 seconds idle the red face softens to amber; after
eight seconds idle it returns to neutral. Enter and Space also work when the face
has keyboard focus. There is no sound or microphone access.

See [touch phases](docs/TOUCH.md) for the input and expression rules.

Run `npm test`, `npm run lint`, and `npm run build` to check the app locally.

### Touch-to-track

A poke starts or extends 20 seconds of face following, alongside the usual
expressions. The eyes move toward the nearest face, center when no face is
visible, and return to their idle glances when the window ends.

- Default: connect to the Pi's `ws://localhost:8765/faces` while tracking.
- `?faces=<ws-url>`: override with a URL-encoded `ws://` or `wss://` endpoint. Use
  `wss://` for remote services when the page is served over HTTPS.
- `?faces=mock`: use a moving mock face with short gaps. To test the physical
  layout without a Pi, open <http://localhost:3000/?housing=0&faces=mock>.
- `?faces=off`: disable face following; pokes still change expression.
- `?faces-debug=1`: add a readout (in the kiosk status opening or the faceplate
  view's corner) for the resolved stream, socket state
  and last close code, tracking time remaining, received frame count, last
  frame age and face count, and the applied gaze offset. Off by default; no video.

The socket sends JSON text messages, one per frame:

```json
{"v":1,"t":1796443200000,"frame":{"w":640,"h":480},"faces":[{"x":0.52,"y":0.41,"w":0.18,"h":0.24,"score":0.93}]}
```

`t` is Unix time in milliseconds. Box centers (`x`, `y`) and sizes (`w`, `h`)
are normalized to 0–1 in the raw, unmirrored camera image, with the origin at
the top left. `score` is confidence from 0–1. The app mirrors X, ignores
detections below 0.45 by default, and uses the largest eligible box by area
when acquiring a face. It sticks to that face while detected unless another
is clearly closer. It ignores malformed frames and data at least 500 ms old,
holds gaze for up to 1 second after the last eligible face, and backs off on
reconnects.

Deploy the tracker with [acquisition and continuation gating](https://github.com/focusOtter/devin-bot/pull/40)
before deploying this app threshold. The tracker requires a score of at least
0.78 to acquire a new face, rejecting the known lamp reflection, and can emit
lower raw scores for detections that continue the same track.

For the production HTTPS kiosk, allow the eyes origin to reach the local
tracker without a Chromium Local Network Access prompt. The tracker installer
writes the managed policy to `/etc/chromium/policies/managed/devin-bot.json`.
Check that it is active at `chrome://policy` before testing a poke:

```json
{"LoopbackNetworkAllowedForUrls":["https://devin-bot-one.vercel.app"]}
```

On Chromium 156 on `focusotter5`, this policy was confirmed to let the
production page connect to `ws://localhost:8765/faces` without a prompt.
This allowlist is for the kiosk origin only. Add your own trusted origin if
you deploy to a different URL; don't grant access to every site.

Tune `gazeCalibration` in [`app/face-tracking.ts`](app/face-tracking.ts) during
on-device testing. The provisional field of view is 55° × 42°, based on a
low-confidence estimate of 50–60° horizontal and 38–45° vertical. The
forward-facing camera is 3 cm to the viewer's right and 9.5 cm above the eye
center line, with an assumed viewing distance of 46 cm (about 1.5 feet).
Gain, eye travel limits, smoothing, deadband, minimum face confidence, face
hold time, and selection hysteresis are set there too.

### Deploy a preview

Import `focusOtter/devin-bot` in Vercel and leave the root directory at the repo
root with the Next.js framework preset. The app needs no environment variables.
Push a feature branch to generate a Preview Deployment, then use its URL for
touch testing before moving to the Pi.

For housing alignment, tune `--eye-size`, `--eye-gap`, `--face-x`, and `--face-y`
in `app/globals.css` for the default drawn face. The drawn shell uses the
236 × 164 mm outline, 38 mm corner cuts, and 6 mm corner radius from the
printed-shell design; see [`app/faceplate-outline.ts`](app/faceplate-outline.ts).

## Raspberry Pi 5 kiosk & camera face tracking

The physical bot runs on Raspberry Pi 5 (`focusotter5`) with the official 7-inch
Touch Display 2 rotated to landscape (1280 × 720) in Raspberry Pi OS desktop
(`labwc`) so touch mapping follows automatically. From the desktop session,
Chromium launches fullscreen against the production URL:

```sh
chromium --kiosk 'https://devin-bot-one.vercel.app/?housing=0'
```

The default URL renders the cyan faceplate; `?housing=0` shows only the visor,
eyes, and status light on black and restricts pokes to the exposed eye opening.

### Touch-to-track camera contract ([#29](https://github.com/focusOtter/devin-bot/issues/29), [#30](https://github.com/focusOtter/devin-bot/issues/30))

Poking an eye starts ~20 seconds of face tracking, then relaxes back to idle:

- **Pi camera:** Arkmicro USB2.0 PC Camera (`18ec:9186`, UVC) at `/dev/video0` on `focusotter5` (640×480 YUYV/MJPG, ~50–60° horizontal / 38–45° vertical provisional FOV, propped on the top edge of the shell ~9.5 cm above the eyes center).
- **Pi face tracker service:** OpenCV Haar cascade face detection behind a swappable detector adapter. The camera opens only after a poke (when the eyes app connects), turns off ~10 seconds after losing a face / when the client closes, and never stores video (frames are discarded in memory after detection).
- **WebSocket stream:** `ws://localhost:8765/faces` (overridable via `?faces=ws://host:port/path` or `?faces=mock`). On Chromium 156 (Debian 13), the installer adds `/etc/chromium/policies/managed/devin-bot.json` (`LoopbackNetworkAllowedForUrls` for `https://devin-bot-one.vercel.app`) so the HTTPS kiosk page connects to localhost without prompting.
- **Frame payload (~10–15 Hz, sent even with no faces):**
  ```json
  {"v":1,"t":1796443322000,"frame":{"w":640,"h":480},"faces":[{"x":0.52,"y":0.41,"w":0.18,"h":0.24,"score":0.93}]}
  ```
- Coordinates are normalized `0..1` in raw (unmirrored) camera space (`x, y` box center, `y = 0` at top); the eyes app acquires the largest face, opens the socket only while tracking (~20 s from last poke), and closes it when idle.

Hardware and kiosk guides:

- [End-to-end kiosk software setup](firmware/pi-kiosk/README.md)
- [Touch Display 2 wiring and power](hardware/pi3-touch-display-wiring.md)
- [BOM and parts status](hardware/bom.md)
- [Integration plan](docs/PLAN.md)

### Printed-faceplate calibration

[`app/kiosk-geometry.ts`](app/kiosk-geometry.ts) owns the kiosk calibration and uses the 7-inch active area from
[housing PR #14](https://github.com/focusOtter/devin-bot/pull/14): 154.56 × 86.94 mm
at 1280 × 720 pixels, or 0.12075 mm per pixel (8.282 px/mm) on both axes. With
CAD X right and Y up, the revised CAD measures both openings from the active
screen center. The app maps those coordinates as `x = 640 + X × 8.282` and
`y = 360 - Y × 8.282`, with no shell-to-screen offset. Smaller windows scale
the same 16:9 layout uniformly.

| Opening or light | Size and center | Projected bounds at 1280 × 720 |
| --- | --- | --- |
| Eye pill | 154 × 71 mm, R30, 7 mm below center | x 2.3…1277.7, y 124.0…712.0, radius 248.4 px |
| Status window | 74 × 12 mm, R5.5, 36.5 mm above center | x 333.6…946.4, y 8.0…107.4, radius 45.5 px |
| Lit status pill | 68 × 10 mm, centered in the status window | x 358.4…921.6, y 16.3…99.1, radius 41.4 px |

Both openings sit entirely over active pixels. The status window leaves
a 3 mm horizontal and 1 mm vertical margin per side around the light.
Neither the window nor the light responds to pokes. The two 55.2 mm eyes
and 3.68 mm gap span 114.08 mm (74.1% of the pill width). Eye size and gap
are independent of the pill's touch boundary.

## 3D-printed housing & Bambu P1S plates

![Assembled Devin Bot Housing Render](hardware/head_housing/renders/assembled-three-quarter.png)

All parametric CAD, STEP/STL exports, and ready-to-print Bambu Studio P1S plates live under [`hardware/head_housing/`](hardware/head_housing/README.md):

- **Parametric CAD:** [`hardware/head_housing/head_housing.py`](hardware/head_housing/head_housing.py) (CadQuery)
- **Sliced Bambu P1S `.3mf` plates (6 plates):** [`hardware/head_housing/print/plates/`](hardware/head_housing/print/plates/)
  - `00-test-fit-coupon-black.3mf` · `01-front-shell-blue.3mf` · `02-blackout-bezel-black.3mf`
  - `03-retention-frame-black.3mf` · `04-rear-cover-blue.3mf` (Pi 5 USB-C notch + vents) · `05-screw-cap-black-x4.3mf`
- **Print-oriented STLs & STEP solids:** [`print/print_oriented/`](hardware/head_housing/print/print_oriented/) and [`step/`](hardware/head_housing/step/)
- **Slicer profiles & settings:** [`print_settings.json`](hardware/head_housing/print_settings.json) and [`print/profiles/`](hardware/head_housing/print/profiles/)
