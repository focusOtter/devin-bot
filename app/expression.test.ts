import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  ESCALATION_WINDOW_MS,
  RESET_AFTER_MS,
  UPSET_HOLD_MS,
  faceReducer,
  neutralFace,
} from "./expression";

function pokeAt(...times: number[]) {
  return times.reduce(
    (face, now) => faceReducer(face, { type: "poke", now }),
    neutralFace,
  );
}

describe("faceReducer", () => {
  it("cycles through curious, happy, suspicious, amber annoyed, and red upset", () => {
    const times = [0, 100, 200, 300, 400];
    const states = times.map((_, i) => pokeAt(...times.slice(0, i + 1)).expression);

    expect(neutralFace.expression).toBe("neutral");
    expect(states).toEqual(["curious", "happy", "suspicious", "annoyed", "upset"]);
  });

  it("counts from the immediately previous poke and starts over after the window", () => {
    expect(pokeAt(0, ESCALATION_WINDOW_MS, 2 * ESCALATION_WINDOW_MS).expression).toBe("suspicious");
    expect(pokeAt(0, ESCALATION_WINDOW_MS + 1).expression).toBe("curious");
  });

  it("restarts the upset hold on another poke", () => {
    const lastPoke = 400 + UPSET_HOLD_MS - 1;
    const upset = pokeAt(0, 100, 200, 300, 400, lastPoke);

    expect(upset.expression).toBe("upset");
    expect(faceReducer(upset, { type: "cooldown", now: lastPoke + UPSET_HOLD_MS - 1 })).toBe(upset);
  });

  it("softens to annoyed, then returns to neutral after eight seconds idle", () => {
    const upset = pokeAt(0, 100, 200, 300, 400);
    const annoyed = faceReducer(upset, { type: "cooldown", now: 400 + UPSET_HOLD_MS });

    expect(annoyed.expression).toBe("annoyed");
    expect(faceReducer(annoyed, { type: "cooldown", now: 400 + RESET_AFTER_MS - 1 })).toBe(annoyed);
    expect(faceReducer(annoyed, { type: "cooldown", now: 400 + RESET_AFTER_MS })).toBe(neutralFace);
  });

  it("starts over if a poke arrives after cooldown before the timer runs", () => {
    expect(pokeAt(0, 100, 200, 300, 400, 400 + RESET_AFTER_MS)).toEqual(
      pokeAt(400 + RESET_AFTER_MS),
    );
  });
});

it("documents the current touch timing constants", () => {
  const touchDoc = readFileSync(new URL("../docs/TOUCH.md", import.meta.url), "utf8");

  for (const [name, ms] of Object.entries({ ESCALATION_WINDOW_MS, UPSET_HOLD_MS, RESET_AFTER_MS })) {
    expect(touchDoc).toContain(`| \`${name}\` | ${ms.toLocaleString("en-US")} ms |`);
  }
});
