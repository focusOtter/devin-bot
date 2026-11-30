import { describe, expect, it } from 'vitest';

import {
  advance,
  createInitialState,
  ESCALATION_WINDOW_MS,
  poke,
  RESET_AFTER_MS,
  UPSET_HOLD_MS,
} from './stateMachine';

describe('eyes state machine', () => {
  it('starts neutral', () => {
    expect(createInitialState().expression).toBe('neutral');
  });

  it('changes expression on each rapid poke', () => {
    let state = createInitialState();
    state = poke(state, 1_000);
    expect(state.expression).toBe('curious');
    state = poke(state, 2_000);
    expect(state.expression).toBe('happy');
    state = poke(state, 3_000);
    expect(state.expression).toBe('suspicious');
    state = poke(state, 4_000);
    expect(state.expression).toBe('annoyed');
    state = poke(state, 5_000);
    expect(state.expression).toBe('upset');
  });

  it('keeps repeated pokes red and upset', () => {
    let state = createInitialState();
    for (const now of [1_000, 2_000, 3_000, 4_000, 5_000, 6_000]) {
      state = poke(state, now);
    }

    expect(state.expression).toBe('upset');
    expect(state.pokeCount).toBe(6);
  });

  it('starts a new poke run after the escalation window', () => {
    let state = createInitialState();
    state = poke(state, 1_000);
    state = poke(state, 1_000 + ESCALATION_WINDOW_MS + 1);

    expect(state.expression).toBe('curious');
    expect(state.pokeCount).toBe(1);
  });

  it('leaves upset before cooling back to neutral', () => {
    let state = createInitialState();
    for (const now of [1_000, 2_000, 3_000, 4_000, 5_000]) {
      state = poke(state, now);
    }

    state = advance(state, 5_000 + UPSET_HOLD_MS);
    expect(state.expression).toBe('annoyed');

    state = advance(state, 5_000 + RESET_AFTER_MS);
    expect(state.expression).toBe('neutral');
    expect(state.pokeCount).toBe(0);
  });
});
