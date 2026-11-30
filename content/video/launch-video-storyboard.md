# Blue Devin bot launch video storyboard

Working approval frame for Michael:

- Format: horizontal YouTube, 16:9.
- Target length: 3:30-4:00.
- Angle: show the finished bot first, then explain the touch reaction system and the build.
- Tone: playful, hands-on, honest about the build.
- Goal: introduce the physical blue Devin bot and end with a comment prompt for the next expression.
- Voice: Michael on camera and Michael voiceover. No HeyGen. ElevenLabs only for a pickup line if Michael cannot re-record it, with the platform AI label if used.
- Publishing: nothing is posted, scheduled, or published until Michael approves the final cut.

## At a glance

| Time | Part | On screen | Who is talking |
|---:|---|---|---|
| 0:00-0:12 | Cold open | Hand pokes the finished bot until the eyes turn red | Michael voiceover |
| 0:12-0:28 | Intro | Michael on camera beside the bot | Michael on camera |
| 0:28-1:15 | Touch demo | Macro shots of each expression and the cooldown | Michael voiceover |
| 1:15-1:55 | How it works | Screen capture plus three crinkly-paper cards | Michael voiceover |
| 1:55-2:55 | Build story | Housing, display, Pi, wiring, print or assembly footage | Michael voiceover |
| 2:55-3:20 | Honest rough edge | One real problem and the fix, chosen after the build | Michael voiceover |
| 3:20-3:45 | Design details | Closeups of rounded-square eyes, dot texture, glow, status bar | Michael voiceover |
| 3:45-4:00 | Conclusion | Michael on camera, then final red-to-blue reaction shot | Michael on camera |

## Before you hit record

- Finish the housing and wiring first. The launch video needs the physical bot, not only the browser prototype.
- Boot the Pi 3 into the kiosk browser at the final deployed URL. Confirm there is no browser chrome, no cursor, no scrolling, and no display blanking.
- Confirm the Pi Touch Display 2 is in portrait at 720x1280 and that touch input still maps correctly after rotation.
- Use a dark room with controlled ambient light so the blue, amber, and red glow read on camera.
- Lock off the main horizontal camera. Frame the bot slightly off-center with space for captions.
- Record a second macro angle of the touchscreen and at least one wide shot showing the whole head.
- For the escalation take, poke once per beat with less than five seconds between pokes. The sequence is curious, happy, suspicious, annoyed, upset.
- Keep recording after the fifth poke. Hold long enough to show upset cooling back to annoyed after 4.5 seconds and neutral after 8 seconds idle.
- Clap or tap once before each take for a visible sync point.
- Record Michael's intro and conclusion on camera after the demo pass, using the exact lines below as the first draft.
- Pick the rough-edge beat only from something that really happened during the build. Do not invent one.
- Fallback footage: the existing 21-second vertical prototype recording can cover the expression sequence if a final take fails. Do not use it as the opening hero shot because it shows the web app before the housing.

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

[Use prototype screen capture here. Frame the vertical face inside the horizontal edit with a clean dark extension, not a heavy blur. Cut to the crinkly-paper cards for the state machine beat.]

This is not a looping video.

The face is a Next.js web app.

The eyes are rounded squares with a dotted LED texture.

A small state machine tracks each touch.

Pokes inside a five second window move the face through the reaction chain.

When the pokes stop, the same state machine handles the cooldown.

[Crinkly-paper beat, three cards max. Card one: "poke". Card two: "state machine". Card three: "expression". Cards slide in one at a time with the established paper texture, marker labels, and accent color.]

The build uses the browser as the interface during development.

Vercel makes it easy to test the face before it goes on the Pi.

On the finished bot, Chromium opens the same app full screen.

There is no microphone in this version.

There is no sound in this version.

Touch is the whole interface.

### Scene 5 — Build story

**1:55-2:55**

[Use real build footage only: printing, fit checks, wiring, mounting the display, mounting the Pi, closing the shell, powering it on. Choose the order after seeing what footage exists. Do not stage steps that did not happen.]

The hardware is what makes the face feel physical.

The touchscreen sits inside a 3D printed head.

The face plate leaves the touch area exposed.

The Raspberry Pi and display mount inside.

Blue glow PLA is the first choice for the shell.

Black PLA is the fallback if the glow material does not read well.

[If the final shell uses blue glow PLA, keep the next line. If it uses black PLA, replace it with the black-PLA line in the notes.]

The final shell uses blue glow PLA.

[Show exterior details, then interior details. If wires or alignment are messy, keep them honest but frame them cleanly.]

The important part is alignment.

The printed openings have to line up with the glowing eyes.

The touchscreen also has to stay exposed so a poke still reaches the app.

### Scene 6 — Honest rough edge

**2:55-3:20**

[Pick one real rough edge after the build is complete. Good candidates: print fit, cable routing, touchscreen rotation, boot-to-kiosk setup, eye alignment, or power access. Cut this scene if none of them produced useful footage.]

[Use this structure, replacing the bracketed line with the verified event.]

The part that fought me was [verified problem].

[Show the failure or awkward state.]

The fix was [verified fix].

[Show the fixed state.]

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
7. One real rough edge and its fix, if one exists.

Useful optional footage:

1. 3D print timelapse or printer closeups.
2. Fit-test failure or assembly adjustment.
3. Pi booting directly into the full-screen face.
4. Desktop browser prototype beside the physical bot.
5. A hand size comparison shot.

Existing asset:

- `devin-bot-live-portrait.mp4`: 21-second vertical prototype recording. Use only as fallback or prototype context. It shows the state chain clearly, but it is not the finished physical bot.

## Edit notes

- Keep the first red reaction unbroken long enough for the viewer to feel the escalation.
- Use Vox-style captions for spoken lines: bold sans-serif, two to four words at a time, one key word boxed in the series accent color, word-by-word reveal.
- In horizontal footage, keep captions inside the lower safe area and away from the touchscreen reactions.
- Use arrows or circles sparingly on macro UI shots. The face itself is already simple.
- Use the crinkly-paper style only for the state-machine explainer. Keep it to one beat and three cards.
- Keep the vertical prototype recording centered inside the horizontal timeline with a clean dark extension. Do not stretch it.
- No AI voice or avatar is planned. If ElevenLabs is used for a pickup line, enable the platform's AI-generated or altered-content label.

## Fact check before recording

| Claim or visual | Status | Source |
|---|---|---|
| Repeated pokes move through curious, happy, suspicious, annoyed, upset | Verified in the web app reducer and prototype recording | `app/expression.ts`, existing recording |
| Pokes within five seconds escalate the reaction chain | Verified | `app/expression.ts` |
| Upset cools to annoyed after 4.5 seconds idle | Verified | `app/expression.ts` |
| The face resets to neutral after 8 seconds idle | Verified | `app/expression.ts` |
| The app is a Next.js web app | Verified | PR #4 |
| The bot target is a Raspberry Pi 3 with the official Pi touch display | Verified project plan | `docs/PLAN.md` |
| The shell is 3D printed and still in progress during planning | Verified by the launch request | Ticket context |
| Blue glow PLA is preferred and black PLA is fallback | Verified project plan | `docs/PLAN.md` |
| There is no microphone or sound in this iteration | Verified project plan | `docs/PLAN.md`, `README.md` |
| Michael's motivation, the rough edge, and the final shell material | Not verified yet | Confirm with Michael or the finished build before recording |

## Lines to adjust after the physical build

- If the final shell is black PLA, replace "The final shell uses blue glow PLA." with "The final shell uses black PLA because the glow material did not read well enough." Use this only if that is what happened.
- If the kiosk uses a production URL instead of the preview URL, say "the deployed app" rather than naming the preview.
- If boot-to-eyes works on the final device, consider adding one line in the build scene: "When it powers on, it boots straight into the face." Record it only after verifying it on the Pi.
- If any expression timing changes before launch, update every number in the storyboard and captions before recording.
