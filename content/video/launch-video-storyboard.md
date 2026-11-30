# Blue Devin bot launch video storyboard

Confirmed approval frame from Michael:

- Length: 3:30-4:00, confirmed.
- Format: horizontal YouTube, 16:9, confirmed.
- Opening: the eyes escalating to red, confirmed.
- Angle: show the finished bot first, then explain the touch reaction system and the build, confirmed.
- Tone: playful, hands-on, honest about the build, confirmed.
- Production timing: record once the housing is done.
- Goal: introduce the physical blue Devin bot and end with a comment prompt for the next expression.
- Voice: Michael on camera and Michael voiceover. No HeyGen. ElevenLabs only for a pickup line if Michael cannot re-record it, with the platform AI label if used.
- Publishing: nothing is posted, scheduled, or published.

## At a glance

| Time | Part | On screen | Who is talking |
|---:|---|---|---|
| 0:00-0:12 | Cold open | Hand pokes the finished bot until the eyes turn red | Michael voiceover |
| 0:12-0:28 | Intro | Michael on camera beside the bot | Michael on camera |
| 0:28-1:15 | Touch demo | Macro shots of each expression and the cooldown | Michael voiceover |
| 1:15-1:55 | How it works | Screen capture plus three crinkly-paper cards | Michael voiceover |
| 1:55-2:55 | Build story | Housing, display, Pi, wiring, and real print or assembly footage | Michael voiceover |
| 2:55-3:20 | Honest rough edge | The fixed kiosk-installer flaw, unless a better real build issue emerges | Michael voiceover |
| 3:20-3:45 | Design details | Closeups of rounded-square eyes, dot texture, glow, status bar | Michael voiceover |
| 3:45-4:00 | Conclusion | Michael on camera, then final red-to-blue reaction shot | Michael on camera |

## Before you hit record

- Do not schedule the final shoot yet. The housing is being redesigned around a landscape head, nothing has printed, and nothing is wired. The launch video needs the assembled physical bot, not only the browser prototype.
- Treat boot-to-face as unverified until Michael's bench test. The kiosk setup is written in PR #6 but has not run on the real Pi yet. Once verified, confirm Chromium kiosk has no browser chrome and no screen blanking. The cursor is not deliberately hidden, but it should not appear in a touch-only setup unless a mouse is plugged in and moved.
- Do not assume the final display rotation or touch mapping yet. The panel is natively 720x1280 portrait, but Michael wants a horizontal head. 3D Print and Electronics need to confirm how the landscape housing, eyes layout, rotation, and touch mapping work together.
- Use a dark room with controlled ambient light so the blue, amber, and red glow read on camera.
- Lock off the main horizontal camera. Frame the bot slightly off-center with space for captions.
- Record a second macro angle of the touchscreen and at least one wide shot showing the whole head.
- For the escalation take, poke once per beat with less than five seconds between pokes. The sequence is curious, happy, suspicious, annoyed, upset.
- Keep recording after the fifth poke. Hold long enough to show upset cooling back to annoyed after 4.5 seconds and neutral after 8 seconds idle.
- Clap or tap once before each take for a visible sync point.
- Record Michael's intro and conclusion on camera after the demo pass, using the exact lines below as the first draft.
- Pick the rough-edge beat only from something that really happened during the app, kiosk, or hardware build. Do not invent one.
- Fallback footage: the existing 21-second vertical prototype recording is now legacy portrait footage. Use it only to explain the prototype behavior or timing, never as a stand-in for the final landscape face.

## Full storyboard

### Scene 1 — Cold open: the result first

**0:00-0:12**

[Open close on the finished bot in the dark. The eyes are neutral blue. A hand enters frame and pokes the touchscreen once. Cut tighter on each reaction. Use real time for the final upset shake.]

Do not poke the blue robot.

[Poke one. Curious.]

It gets curious.

[Poke two. Happy.]

Then happy.

[Poke three. Suspicious.]

Then suspicious.

[Poke four. Amber.]

Then annoyed.

[Poke five. Red. Hold on the shake.]

And then it has had enough.

### Scene 2 — Intro

**0:12-0:28**

[Michael on camera beside the bot. The bot sits powered on in neutral blue.]

This is my blue Devin bot.

It is a physical desk robot built around a touchscreen face.

The face is a web app running on a Raspberry Pi 3.

The head is 3D printed.

And the whole interaction starts with one bad idea.

[Michael reaches toward the screen.]

Poking it.

### Scene 3 — Touch demo

**0:28-1:15**

[Macro footage of the touchscreen. Keep the hand in enough frame to show scale. Capture one clean continuous pass, then pick up individual reaction closeups.]

The face starts neutral.

The first poke makes one eye lift and the other squint.

That is the curious state.

The second poke squeezes both eyes into a happy shape.

The third poke turns them narrow and suspicious.

The fourth poke changes the color.

Now the eyes and the status bar are amber.

The fifth poke turns the whole face red.

The eyes tilt inward.

The face shakes.

[Hold on red without speaking for one beat.]

If you stop touching it, the angry red state does not stay forever.

After four and a half seconds it cools back down to amber.

After eight seconds without input it returns to neutral.

[Show the actual cooldown. If the full wait slows the cut too much, use a visible jump-cut or speed ramp while keeping the numbers accurate.]

### Scene 4 — How it works

**1:15-1:55**

[Use updated landscape screen capture here once the new eyes layout exists. Until then, the legacy portrait prototype can only demonstrate the state machine and must be labeled as prototype footage. Cut to the crinkly-paper cards for the state machine beat.]

This is not a looping video.

The face is a Next.js web app.

The eyes are rounded squares with a dotted LED texture.

A small state machine tracks each touch.

Pokes inside a five second window move the face through the reaction chain.

When the pokes stop, the same state machine handles the cooldown.

[Crinkly-paper beat, three cards max. Card one: "poke". Card two: "state machine". Card three: "expression". Cards slide in one at a time with the established paper texture, marker labels, and accent color.]

The build uses the browser as the interface during development.

Vercel makes it easy to test the face before it goes on the Pi.

[Do not record the next line until the real-Pi bench test proves boot-to-face.]

On the finished bot, Chromium opens the same app full screen.

There is no microphone in this version.

There is no sound in this version.

Touch is the whole interface.

### Scene 5 — Build story

**1:55-2:55**

[Use real build footage only: printing, fit checks, wiring, mounting the display, mounting the Pi, closing the shell, powering it on. No print, misprint, fit-check, or wiring footage exists yet because nothing has printed or been wired. Capture those moments when the build starts. Choose the order after seeing what footage exists. Do not stage steps that did not happen.]

The hardware is what makes the face feel physical.

The touchscreen sits inside a 3D printed head.

The head uses a landscape touchscreen face.

The Raspberry Pi 3 sits behind the display.

The eyes are drawn on the screen.

The printed shell frames the display.

[Insert the confirmed color split, face-plate shape, mounting detail, and any bezel or opening detail after 3D Print's landscape redesign lands. Do not reuse the portrait housing lines.]

[Show exterior details, then interior details. If wires or alignment are messy, keep them honest but frame them cleanly.]

The important part is alignment.

The printed face frame has to hold the screen without covering the touch area.

The touchscreen also has to stay exposed so a poke still reaches the app.

### Scene 6 — Honest rough edge

**2:55-3:20**

[No hardware rough edge exists yet because nothing is printed or wired. The verified rough edge so far is software: the first kiosk-installer draft could wipe other startup entries if run twice, and review caught and fixed it before the PR. If a more visual hardware problem really happens during the build, use that instead. Otherwise use the installer story with the installer diff or validation output. Cut the scene if it feels too internal for the launch video.]

The rough edge was in the kiosk installer.

The first draft could wipe other startup entries if it ran twice.

Review caught it before the setup shipped.

The fix preserves the entries that were already there.

[Show the fixed installer code, validation output, or the bench-test boot sequence once it exists.]

### Scene 7 — Design details

**3:20-3:45**

[Macro closeups: rounded-square eye shape, dotted texture, glow falloff, top status bar, blink, sideways glance. Use slow push-ins.]

The eyes are not circles.

They are rounded squares.

That shape makes the face feel closer to the reference render.

The dotted texture makes them read like an LED matrix instead of flat icons.

The neutral state blinks.

It also glances sideways while idle.

The upset state stops blinking.

That small change makes the red face feel more intense.

### Scene 8 — Conclusion

**3:45-4:00**

[Michael on camera beside the bot. End on a final close shot of the face returning to neutral blue.]

This is version one.

It does not listen.

It does not speak.

It reacts when you touch it.

The next job is more expressions.

What should the blue bot feel next?

[Final button: poke once, cut on the first expression change, then fade to neutral blue.]

## Shot list

Required final footage:

1. Hero poke pass on the assembled bot, wide enough to show the head and hand.
2. Continuous macro pass of neutral, curious, happy, suspicious, annoyed, upset.
3. Cooldown pass from red to amber to neutral.
4. Exterior front, left, right, top, and power-access details.
5. Interior Pi, display, mounting, and wiring details.
6. Michael intro and conclusion on camera.
7. Installer-fix evidence, or a better real rough edge and its fix if one emerges.

Useful optional footage once the build exists:

1. 3D print timelapse or printer closeups.
2. Real fit-check or assembly adjustment footage.
3. Pi booting directly into the full-screen face after the bench test proves it.
4. Desktop browser prototype beside the physical bot.
5. A hand size comparison shot.

Existing asset:

- `devin-bot-live-portrait.mp4`: 21-second legacy portrait prototype recording. Use only as prototype context for behavior or timing. It does not represent the final landscape layout or the finished physical bot.

## Edit notes

- Keep the first red reaction unbroken long enough for the viewer to feel the escalation.
- Use Vox-style captions for spoken lines: bold sans-serif, two to four words at a time, one key word boxed in the series accent color, word-by-word reveal.
- In horizontal footage, keep captions inside the lower safe area and away from the touchscreen reactions.
- Use arrows or circles sparingly on macro UI shots. The face itself is already simple.
- Use the crinkly-paper style only for the state-machine explainer. Keep it to one beat and three cards.
- If the legacy portrait prototype appears, label it as prototype footage and keep it inset inside the horizontal timeline with a clean dark extension. Do not stretch it or use it as final product imagery.
- No AI voice or avatar is planned. If ElevenLabs is used for a pickup line, enable the platform's AI-generated or altered-content label.

## Fact check before recording

| Claim or visual | Status | Source |
|---|---|---|
| Repeated pokes move through curious, happy, suspicious, annoyed, upset | Verified in the web app reducer and prototype recording | `app/expression.ts`, existing recording |
| Pokes within five seconds escalate the reaction chain | Verified | `app/expression.ts` |
| Upset cools to annoyed after 4.5 seconds idle | Verified | `app/expression.ts` |
| The face resets to neutral after 8 seconds idle | Verified | `app/expression.ts` |
| The app is a Next.js web app | Verified | PR #4 |
| The bot target is a Raspberry Pi 3 with the official Touch Display 2 | Verified by Electronics | Electronics correction |
| The panel is natively 720x1280 portrait | Verified by Electronics and PR #6 | Electronics correction, PR #6 |
| Michael wants the display, eyes, and housing to move to a landscape head | Verified by 3D Print and Devin Bot Lead | Landscape housing correction |
| Final display rotation, eyes layout, face-plate shape, and touch mapping for the landscape head | Not verified yet | 3D Print redesign plus Electronics confirmation |
| The kiosk setup is written but has not run on the real Pi yet | Verified by Electronics | PR #6 |
| Boot-to-face, no browser chrome, no screen blanking, and cursor behavior on the real Pi | Not verified yet | Michael's bench test |
| There is no microphone or speaker in this iteration | Verified by Electronics | Electronics correction |
| Nothing is wired yet, so there is no hardware rough edge yet | Verified by Electronics | Electronics correction |
| The first kiosk-installer draft could wipe other startup entries if run twice; review caught and fixed it before the PR | Verified by Electronics | Electronics correction, PR #6 |
| The earlier portrait housing design is being redesigned; nothing has printed yet | Verified by 3D Print | Landscape housing correction |
| The final color split, face-plate shape, bezel shape, and any separate openings | Not verified yet | 3D Print redesign |
| The touchscreen staying exposed enough for pokes to reach the app | Verified direction, final implementation unverified | 3D Print redesign plus bench test |
| The Pi 3 sitting behind the display | Verified direction, final mounting unverified | Hardware corrections |
| Michael's motivation, the final printed result, and any future hardware rough edge | Not verified yet | Confirm with Michael or the finished build before recording |

## Lines to adjust after the physical build

- When the landscape redesign lands, insert the confirmed color split, face-plate shape, mounting detail, and bezel or opening detail. Update every housing shot and caption that assumed portrait.
- Reconfirm display rotation and touch mapping with Electronics before recording any kiosk or poke demo.
- If the kiosk uses a production URL instead of the preview URL, say "the deployed app" rather than naming the preview.
- If boot-to-eyes works on the final device, consider adding one line in the build scene: "When it powers on, it boots straight into the face." Record it only after Michael's real-Pi bench test verifies it.
- If any expression timing changes before launch, update every number in the storyboard and captions before recording.
