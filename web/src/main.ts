import './styles.css';

import { advance, createInitialState, poke, type Expression, type EyesState } from './stateMachine';

type Side = 'left' | 'right';

const columns = 13;
const rows = 13;
const svgWidth = 130;
const svgHeight = 130;

const app = document.querySelector<HTMLDivElement>('#app');

if (!app) {
  throw new Error('Missing #app root');
}

app.innerHTML = `
  <main class="stage" data-expression="neutral" aria-label="Devin bot eyes">
    <div class="status-wrap" aria-hidden="true">
      <div class="status-light"></div>
    </div>
    <section class="face" aria-label="Poke the eyes">
      <button class="eye eye-left" type="button" aria-label="Poke left eye">
        <span class="eye-aura" aria-hidden="true"></span>
        <svg class="eye-matrix" viewBox="0 0 ${svgWidth} ${svgHeight}" role="img" aria-hidden="true">
          <defs>
            <radialGradient id="dot-gradient-left" cx="42%" cy="36%" r="72%">
              <stop class="dot-core" offset="0%" />
              <stop class="dot-mid" offset="58%" />
              <stop class="dot-edge" offset="100%" />
            </radialGradient>
          </defs>
          <g class="dots" data-side="left"></g>
        </svg>
      </button>
      <button class="eye eye-right" type="button" aria-label="Poke right eye">
        <span class="eye-aura" aria-hidden="true"></span>
        <svg class="eye-matrix" viewBox="0 0 ${svgWidth} ${svgHeight}" role="img" aria-hidden="true">
          <defs>
            <radialGradient id="dot-gradient-right" cx="42%" cy="36%" r="72%">
              <stop class="dot-core" offset="0%" />
              <stop class="dot-mid" offset="58%" />
              <stop class="dot-edge" offset="100%" />
            </radialGradient>
          </defs>
          <g class="dots" data-side="right"></g>
        </svg>
      </button>
    </section>
    <p class="hint">poke the eyes</p>
  </main>
`;

interface Dot {
  circle: SVGCircleElement;
  x: number;
  y: number;
}

function roundedBox(
  x: number,
  y: number,
  centerX: number,
  centerY: number,
  width: number,
  height: number,
  roundness = 4,
): boolean {
  const normalizedX = Math.abs((x - centerX) / (width / 2));
  const normalizedY = Math.abs((y - centerY) / (height / 2));

  return normalizedX ** roundness + normalizedY ** roundness <= 1;
}

function angryMask(x: number, y: number, side: Side, height: number, slope: number): boolean {
  const inwardness = side === 'left' ? x : 1 - x;
  const lidLine = 0.18 + inwardness * slope;

  return roundedBox(x, y, 0.5, 0.55, 0.88, height) && y >= lidLine;
}

export function isDotLit(expression: Expression, side: Side, x: number, y: number): boolean {
  switch (expression) {
    case 'neutral':
      return roundedBox(x, y, 0.5, 0.53, 0.86, 0.76);
    case 'curious':
      return side === 'left'
        ? roundedBox(x, y, 0.5, 0.48, 0.88, 0.84)
        : roundedBox(x, y, 0.5, 0.58, 0.86, 0.48);
    case 'happy': {
      const horizontal = (x - 0.5) * 2;
      const archTop = 0.3 + horizontal * horizontal * 0.18;
      const archBottom = archTop + 0.26;

      return y >= archTop && y <= archBottom && x > 0.08 && x < 0.92;
    }
    case 'suspicious': {
      const inwardness = side === 'left' ? x : 1 - x;
      const lidLine = 0.3 + inwardness * 0.12;

      return roundedBox(x, y, 0.5, 0.57, 0.88, 0.42) && y >= lidLine;
    }
    case 'annoyed':
      return angryMask(x, y, side, 0.64, 0.28);
    case 'upset':
      return angryMask(x, y, side, 0.52, 0.38);
  }
}

function buildDots(group: SVGGElement, side: Side): Dot[] {
  const dots: Dot[] = [];
  const namespace = 'http://www.w3.org/2000/svg';

  for (let row = 0; row < rows; row += 1) {
    for (let column = 0; column < columns; column += 1) {
      const circle = document.createElementNS(namespace, 'circle');
      const x = (column + 0.5) / columns;
      const y = (row + 0.5) / rows;

      circle.setAttribute('cx', String((column + 0.5) * (svgWidth / columns)));
      circle.setAttribute('cy', String((row + 0.5) * (svgHeight / rows)));
      circle.setAttribute('r', '3.35');
      circle.setAttribute('fill', `url(#dot-gradient-${side})`);
      circle.classList.add('dot');
      group.appendChild(circle);
      dots.push({ circle, x, y });
    }
  }

  return dots;
}

const stage = app.querySelector<HTMLElement>('.stage');
const eyeElements = {
  left: app.querySelector<HTMLButtonElement>('.eye-left'),
  right: app.querySelector<HTMLButtonElement>('.eye-right'),
} as const;

if (!stage || !eyeElements.left || !eyeElements.right) {
  throw new Error('Eyes failed to mount');
}

const dots = {
  left: buildDots(app.querySelector<SVGGElement>('[data-side="left"]')!, 'left'),
  right: buildDots(app.querySelector<SVGGElement>('[data-side="right"]')!, 'right'),
};

let state: EyesState = createInitialState();

function render(): void {
  stage.dataset.expression = state.expression;

  for (const side of ['left', 'right'] as const) {
    for (const dot of dots[side]) {
      dot.circle.classList.toggle('is-lit', isDotLit(state.expression, side, dot.x, dot.y));
    }
  }
}

function handlePoke(side: Side): void {
  state = poke(state, Date.now());
  render();

  const eye = eyeElements[side];
  eye.classList.remove('is-poked');
  void eye.offsetWidth;
  eye.classList.add('is-poked');
  window.setTimeout(() => eye.classList.remove('is-poked'), 210);
}

for (const side of ['left', 'right'] as const) {
  const eye = eyeElements[side];

  eye.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    handlePoke(side);
  });

  eye.addEventListener('keydown', (event) => {
    if ((event.key === 'Enter' || event.key === ' ') && !event.repeat) {
      event.preventDefault();
      handlePoke(side);
    }
  });
}

window.setInterval(() => {
  const nextState = advance(state, Date.now());

  if (nextState !== state) {
    state = nextState;
    render();
  }
}, 250);

function scheduleBlink(): void {
  const delay = 2_400 + Math.random() * 3_800;

  window.setTimeout(() => {
    if (state.expression !== 'upset') {
      stage.classList.add('is-blinking');
      window.setTimeout(() => stage.classList.remove('is-blinking'), 150);
    }

    scheduleBlink();
  }, delay);
}

window.addEventListener('contextmenu', (event) => event.preventDefault());

render();
scheduleBlink();
