---
platform: LinkedIn
piece: Launch post
status: draft
publish: false
approval_required: Michael Liendo
launch_state: Written for the physical-bot launch cut in PR #8. The 21-second prototype recording is fallback or prototype context, not the hero asset.
verification_gate: Before posting, confirm the final video shows the assembled bot with its landscape display, eyes, and printed head.
media: Video Producer's final launch video or cutdown.
sources:
  - https://devin-bot-one.vercel.app
  - https://github.com/focusOtter/devin-bot/pull/4
  - https://github.com/focusOtter/devin-bot/pull/8
  - https://github.com/focusOtter/devin-bot/blob/main/docs/PLAN.md
---

## Post copy

Do not poke the blue robot. It gets curious. Then happy. Then suspicious. Then annoyed. Keep going and the eyes turn red.

I built a physical Devin bot with a touchscreen face. Version one is simple on purpose. There is no microphone. There is no sound. Touch is the whole interface.

The face is a small Next.js web app running on a Raspberry Pi 3 behind the Raspberry Pi Touch Display 2 inside a 3D printed head. A state machine tracks pokes inside a five-second window. When the pokes stop, the face cools down instead of staying angry forever. [Devin](https://devin.ai/) helped me build the web app behind the face.

This is still version one. The next job is more expressions. I know better than to keep poking it. I also know I absolutely will.

Follow the build: https://github.com/focusOtter/devin-bot

Happy Coding 🦦
