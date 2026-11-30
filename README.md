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

[`app/kiosk-geometry.ts`](app/kiosk-geometry.ts) owns the kiosk calibration and uses the 7-inch active area from
[housing PR #14](https://github.com/focusOtter/devin-bot/pull/14): 154.56 × 86.94 mm
at 1280 × 720 pixels, or 0.12075 mm per pixel (8.282 px/mm) on both axes. With
CAD X right and Y up, the revised CAD measures both openings from the active
screen center. The app maps those coordinates as `x = 640 + X × 8.282` and
`y = 360 - Y × 8.282`, with no shell-to-screen offset. Smaller windows scale
the same 16:9 layout uniformly.

| Opening or light | Size and center | Projected bounds at 1280 × 720, before screen clipping |
| --- | --- | --- |
| Eye pill | 154 × 75 mm, R30, 9 mm below center | x 2.3…1277.7, y 124.0…745.1, radius 248.4 px |
| Status window | 74 × 12 mm, R5.5, 36.5 mm above center | x 333.6…946.4, y 8.0…107.4, radius 45.5 px |
| Lit status pill | 68 × 10 mm, centered in the status window | x 358.4…921.6, y 16.3…99.1, radius 41.4 px |

The status window sits entirely over active pixels, with a 3 mm horizontal
and 1 mm vertical margin per side around the light. Neither the window nor
the light responds to pokes. The eye opening extends 3.03 mm (25.1 px) below
the active area: only its on-screen portion can display the visor or receive
pokes. The two 61 mm eyes and 4 mm gap span 126 mm (82% of the pill width)
and fit on screen. Check the aperture and touch alignment on the assembled unit.
