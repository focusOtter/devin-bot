---
platform: X
piece: Launch thread
status: draft
publish: false
approval_required: Michael Liendo
media: Post 1 uses the 21-second portrait screen recording or Video Producer's final cut; posts 2-4 are text-only.
assumption: The browser prototype is current. The Raspberry Pi and printed housing are still upcoming.
sources:
  - https://devin-bot-one.vercel.app
  - https://github.com/focusOtter/devin-bot/pull/4
  - https://github.com/focusOtter/devin-bot/blob/main/docs/PLAN.md
---

## Post 1/4

I’m building a physical blue Devin bot.

@devindevelopers helped me put the first piece in the browser: glowing eyes you can poke. One poke makes it curious. Keep going and it turns red.

Poke it: https://devin-bot-one.vercel.app

## Post 2/4

The face is simple on purpose.

Two glowing rounded-square eyes. One status bar. No microphone. No speaker. Pokes move it from curious to happy to suspicious to annoyed. Keep going and it turns red.

## Post 3/4

The prototype is a small Next.js app running on Vercel.

For the Pi 3, the rendering avoids per-dot DOM nodes and keeps motion to transforms and opacity. It still needs real hardware testing.

## Post 4/4

Next up is the hardware: Raspberry Pi 3, the official 7-inch touchscreen, and a 3D printed head in blue glow PLA.

Code and build notes: https://github.com/focusOtter/devin-bot
