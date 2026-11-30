# Devin Bot touch phases

## What counts as a poke

| Input | Behavior | Source |
| --- | --- | --- |
| Touch, pen, or mouse | A primary pointer's main-button press counts on `pointerdown`, without waiting for release. Secondary contacts and non-primary buttons are ignored. Holding or dragging does not repeat a poke, and the follow-up pointer click is not counted again. | [`Eyes` in eyes.tsx](../app/eyes.tsx) |
| Keyboard | With the face button focused, Enter or Space triggers its native activation. Repeating either key while held is prevented. The click handler accepts `detail === 0` for activation without a pointer, including assistive activation. | [`Eyes` in eyes.tsx](../app/eyes.tsx) |
| Default faceplate | The entire on-screen face button accepts pokes, even outside the visor. | [`Eyes` in eyes.tsx](../app/eyes.tsx), [`.screen` in globals.css](../app/globals.css) |
| Kiosk (`?housing=0`) | Pokes count anywhere inside the rounded eye pill, including the gap between the eyes. Pokes on the separate status slot or anywhere outside the pill are ignored. The visor is clipped to the opening, and the raw pointer coordinates are checked against the same rounded bounds, even if the browser retargets a near-edge touch to the visor. Keyboard activation still works. | [`showsHousing` in housing.ts](../app/housing.ts), [`isKioskPoke` in kiosk-geometry.ts](../app/kiosk-geometry.ts), [`Eyes` in eyes.tsx](../app/eyes.tsx), [`.kiosk` in globals.css](../app/globals.css) |
| Browser gestures | The face button suppresses its context menu. CSS disables scrolling, overscroll, selection, and native touch gestures; the viewport requests no user scaling. | [`Eyes` in eyes.tsx](../app/eyes.tsx), [globals.css](../app/globals.css), [`viewport` in layout.tsx](../app/layout.tsx) |

If the pointer lands on an eye, that eye briefly widens to 106% and squashes to
72% height at 20% of a 185 ms ease-out animation, then returns to its expression
shape. A new press on the same eye cancels its previous squash. A poke elsewhere
or a keyboard activation changes the expression without a press squash. The
squash is skipped under reduced motion. Source:
[`squashPressedEye` in eyes.tsx](../app/eyes.tsx).

## Escalation and cooldown

The face starts neutral. Each poke advances the sequence below when it arrives
no more than **5,000 ms** after the previous poke. This is a rolling interval,
not a five-second deadline for the entire sequence.

| Poke count | Expression | On-screen reaction |
| --- | --- | --- |
| 0 | Neutral | Two open cyan eyes with a pale status light. |
| 1 | Curious | The left eye lifts and grows; the right drops and squashes. |
| 2 | Happy | Both eyes flatten into low, rounded arcs. |
| 3 | Suspicious | Both eyes narrow into oppositely slanted squints. |
| 4 | Annoyed | The eyes and status light turn amber; the eyes tilt inward. |
| 5+ | Upset | The eyes and status light turn red; the eyes tilt more sharply. On entry, the eye pair shakes horizontally for four 100 ms cycles (400 ms total). Pokes while already red extend the hold, not the shake. |

| Constant in [expression.ts](../app/expression.ts) | Value | Rule |
| --- | ---: | --- |
| `ESCALATION_WINDOW_MS` | 5,000 ms | A gap longer than this restarts the next poke at curious. |
| `UPSET_HOLD_MS` | 4,500 ms | With no new poke, upset softens to amber annoyed without clearing the poke count. A poke in the remaining escalation window can make it red again. |
| `RESET_AFTER_MS` | 8,000 ms | After this much idle time, any expression returns to neutral and clears the count. Both cooldowns are measured from the most recent accepted poke. |

Sources: [`faceReducer` in expression.ts](../app/expression.ts),
[`Eyes` cooldown effect in eyes.tsx](../app/eyes.tsx), and the expression
selectors and `@keyframes shake` in [globals.css](../app/globals.css).

## Idle motion

Both eyes blink in neutral, curious, and happy. The 11.2 s CSS cycle briefly
squashes the pair to 12% height twice (at 30.1% and 82.8% of that cycle). It does
not run in suspicious, annoyed, or upset. Neutral also glances left and right
on a 16 s cycle after an 8 s delay. Reduced motion disables blinking, glancing,
shaking, and eye transitions, but still shows each expression. Source:
`@keyframes blink`, `@keyframes glance`, and `prefers-reduced-motion` in
[globals.css](../app/globals.css).

The reference is the [live face](https://devin-bot-one.vercel.app/). The revised
kiosk geometry in [`kiosk-geometry.ts`](../app/kiosk-geometry.ts) projects the
rounded eye opening onto the active display and centers the 68 × 10 mm lit
pill inside the separate 74 × 12 mm status window. Only the on-screen part
of the eye opening accepts pokes. The expression sequence, timings, and
input rules are unchanged.
