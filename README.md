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

### Raspberry Pi kiosk

Set the Pi Touch Display 2 to landscape (1280×720) and verify that the touch
mapping follows the rotation in Raspberry Pi OS. From the desktop session run
Chromium with the preview or stable deployment URL:

```sh
chromium --kiosk 'https://YOUR-DEVIN-BOT-URL/?housing=0'
```

Use `chromium-browser` if that is the binary name on the installed OS. Disable
display blanking if the face should stay on, and use a URL that does not require
Vercel sign-in for an unattended kiosk. The default URL shows the rendered cyan
faceplate; `?housing=0` shows only the visor, eyes, and status light on black for
the physical housing. For alignment, tune `--eye-size`, `--eye-gap`, `--face-x`,
and `--face-y` in `app/globals.css`.
