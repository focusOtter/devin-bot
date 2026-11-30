# devin-bot
Blue Devin bot: poke-able eyes web app for a Pi 3 touch display, plus its printed housing.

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

Run `npm test`, `npm run lint`, and `npm run build` to check the app locally.

### Deploy a preview

Import `focusOtter/devin-bot` in Vercel and leave the root directory at the repo
root with the Next.js framework preset. The app needs no environment variables.
Push a feature branch to generate a Preview Deployment, then use its URL for
touch testing before moving to the Pi.

For housing alignment, tune `--eye-size`, `--eye-gap`, `--face-x`, and `--face-y`
in `app/globals.css`.

## Pi 3 kiosk hardware

Set the Pi Touch Display 2 to landscape (1280×720) and verify that the touch
mapping follows the rotation in Raspberry Pi OS. From the desktop session run
Chromium with the preview or stable deployment URL:

```sh
chromium --kiosk 'https://YOUR-DEVIN-BOT-URL/?housing=0'
```

Use `chromium-browser` if that is the binary name on the installed OS. Disable
display blanking if the face should stay on, and use a URL that does not require
Vercel sign-in for an unattended kiosk. The default URL shows the rendered cyan
faceplate; `?housing=0` shows only the visor, eyes, and status light on black and
limits pokes to the exposed eye opening.

- [End-to-end kiosk software setup](firmware/pi-kiosk/README.md)
- [Touch Display 2 wiring and power](hardware/pi3-touch-display-wiring.md)
- [BOM and parts status](hardware/bom.md)
- [Integration plan](docs/PLAN.md)

#### Printed-faceplate calibration

[`app/kiosk-geometry.ts`](app/kiosk-geometry.ts) uses the 7-inch active area from
[housing PR #14](https://github.com/focusOtter/devin-bot/pull/14): 154.56 × 86.94 mm
at 1280 × 720 pixels, or 0.12075 mm per pixel (8.282 px/mm) on both axes. With
CAD X right and Y up, the app maps coordinates relative to the active area's
center as `x = 640 + (X - centerX) × 8.282` and
`y = 360 - (Y - centerY) × 8.282`. We assume the screen's active area is centered
on the shell; set `screen.centerX` / `screen.centerY` to the measured offset after
assembly if needed. Smaller windows scale the same 16:9 layout uniformly.

| Opening | CAD size and center | Projected bounds at native resolution, before clipping |
| --- | --- | --- |
| Eye pill | 172 × 82 mm, R34, 6 mm below center | x −72.2…1352.2, y 70.1…749.2, radius 281.6 px |
| Status slot | 78 × 10 mm, R4.8, 45 mm above center | x 317.0…963.0, y −54.1…28.7, radius 39.8 px |

The panel clips the outer sides and bottom of the eye pill, and only the lower
3.47 mm (28.7 px) of the status slot has active pixels. The kiosk centers the
light in that visible strip with a 1 mm vertical inset, and clips both the visor
and its touch region to the actual opening. The two 68 mm eyes with a 4 mm gap
span 140 mm inside the active display. Check the status slot, display offsets,
and touch alignment on the assembled unit before finalizing calibration.
