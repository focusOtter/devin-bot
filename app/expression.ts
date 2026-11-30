export const ESCALATION_WINDOW_MS = 5_000;
export const UPSET_HOLD_MS = 4_500;
export const RESET_AFTER_MS = 8_000;

const reactions = ["curious", "happy", "suspicious", "annoyed", "upset"] as const;

type Expression = "neutral" | (typeof reactions)[number];

type Face = {
  expression: Expression;
  pokeCount: number;
  lastPoke: number | null;
};

type FaceAction = { type: "poke" | "cooldown"; now: number };

export const neutralFace: Face = {
  expression: "neutral",
  pokeCount: 0,
  lastPoke: null,
};

export function faceReducer(face: Face, action: FaceAction): Face {
  const elapsed = face.lastPoke === null ? Infinity : action.now - face.lastPoke;

  if (action.type === "cooldown") {
    if (elapsed >= RESET_AFTER_MS) return neutralFace;
    if (face.expression === "upset" && elapsed >= UPSET_HOLD_MS) {
      return { ...face, expression: "annoyed" };
    }
    return face;
  }

  const pokeCount = elapsed <= ESCALATION_WINDOW_MS
    ? Math.min(face.pokeCount + 1, reactions.length)
    : 1;
  return {
    expression: reactions[pokeCount - 1],
    pokeCount,
    lastPoke: action.now,
  };
}
