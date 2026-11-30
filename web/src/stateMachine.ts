export type Expression =
  | 'neutral'
  | 'curious'
  | 'happy'
  | 'suspicious'
  | 'annoyed'
  | 'upset';

export interface EyesState {
  expression: Expression;
  pokeCount: number;
  lastPokeAt: number | null;
}

export const ESCALATION_WINDOW_MS = 5_000;
export const UPSET_HOLD_MS = 4_500;
export const RESET_AFTER_MS = 8_000;

const pokeSequence: readonly Exclude<Expression, 'neutral'>[] = [
  'curious',
  'happy',
  'suspicious',
  'annoyed',
  'upset',
];

export function createInitialState(): EyesState {
  return {
    expression: 'neutral',
    pokeCount: 0,
    lastPokeAt: null,
  };
}

export function poke(state: EyesState, now: number): EyesState {
  const continuedPokeRun =
    state.lastPokeAt !== null && now - state.lastPokeAt <= ESCALATION_WINDOW_MS;
  const pokeCount = continuedPokeRun ? state.pokeCount + 1 : 1;
  const expression = pokeSequence[Math.min(pokeCount - 1, pokeSequence.length - 1)];

  return {
    expression,
    pokeCount,
    lastPokeAt: now,
  };
}

export function advance(state: EyesState, now: number): EyesState {
  if (state.lastPokeAt === null) {
    return state;
  }

  const elapsed = now - state.lastPokeAt;

  if (elapsed >= RESET_AFTER_MS) {
    return createInitialState();
  }

  if (state.expression === 'upset' && elapsed >= UPSET_HOLD_MS) {
    return {
      ...state,
      expression: 'annoyed',
    };
  }

  return state;
}
