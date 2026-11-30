---
platform: X
piece: Launch thread
status: draft
publish: false
approval_required: Michael Liendo
launch_state: Written for the physical-bot launch cut in PR #8. The 21-second prototype recording is fallback or prototype context, not the hero asset.
verification_gate: Before posting, confirm the final video shows the assembled bot with its landscape display, eyes, and printed head.
media: Post 1 uses Video Producer's final launch video or cutdown; posts 2-4 are text-only.
sources:
  - https://devin-bot-one.vercel.app
  - https://github.com/focusOtter/devin-bot/pull/4
  - https://github.com/focusOtter/devin-bot/pull/8
  - https://github.com/focusOtter/devin-bot/blob/main/docs/PLAN.md
---

## Post 1/4

Do not poke the blue robot.

It gets curious. Then happy. Then suspicious. Then annoyed. Keep going and the eyes turn red.

I built a physical Devin bot with a touchscreen face. This is version one.

What expression should it learn next?

## Post 2/4

The face is a small Next.js web app.

A state machine tracks pokes inside a five-second window. Stop touching it and the face cools down: red to amber after 4.5 seconds, then neutral after 8 seconds idle.

## Post 3/4

The hardware is simple: a Raspberry Pi 3, the Raspberry Pi Touch Display 2, and a 3D printed head.

There is no microphone in version one. There is no sound. Touch is the whole interface.

## Post 4/4

Credit to @devindevelopers and @cognition: Devin helped me build the web app behind the face.

Try the browser face: https://devin-bot-one.vercel.app

Code and build notes are landing here: https://github.com/focusOtter/devin-bot
