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

See [touch phases](docs/TOUCH.md) for the input and expression rules.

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
CAD X right and Y up, the revised CAD measures both openings from the active
screen center. The app maps those coordinates as `x = 640 + X × 8.282` and
`y = 360 - Y × 8.282`, with no shell-to-screen offset. Smaller windows scale
the same 16:9 layout uniformly.

| Opening | CAD size and center | Projected bounds at native resolution |
| --- | --- | --- |
| Eye pill | 150 × 70 mm, R30, 8 mm below center | x 18.9…1261.1, y 136.4…716.1, radius 248.4 px |
| Status slot | 54 × 10 mm, R4.8, 36 mm above center | x 416.4…863.6, y 20.5…103.3, radius 39.8 px |

Both openings sit entirely over active pixels. The light fills the rounded
status slot, which does not respond to pokes. The two 59 mm eyes with a 4 mm
gap span 122 mm (81% of the pill width); the full rounded eye pill accepts
pokes. Check the aperture and touch alignment on the assembled unit.
