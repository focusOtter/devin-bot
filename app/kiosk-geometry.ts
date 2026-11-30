export const calibration = {
  screen: { width: 154.56, height: 86.94, centerX: 0, centerY: 0 },
  pixels: { width: 1280, height: 720 },
  eyeAperture: { width: 154, height: 75, radius: 30, centerX: 0, centerY: -9 },
  statusAperture: { width: 74, height: 12, radius: 5.5, centerX: 0, centerY: 36.5 },
  eyeSize: 68,
  eyeGap: 4,
  statusInset: 1,
};

export function projectAperture(aperture: typeof calibration.eyeAperture) {
  const { screen, pixels } = calibration;
  const xScale = pixels.width / screen.width;
  const yScale = pixels.height / screen.height;
  return {
    left: pixels.width / 2 + (aperture.centerX - screen.centerX - aperture.width / 2) * xScale,
    top: pixels.height / 2 + (screen.centerY - aperture.centerY - aperture.height / 2) * yScale,
    width: aperture.width * xScale,
    height: aperture.height * yScale,
    radiusX: aperture.radius * xScale,
    radiusY: aperture.radius * yScale,
  };
}

export const eyeOpening = projectAperture(calibration.eyeAperture);
export const statusOpening = projectAperture(calibration.statusAperture);

const { screen, pixels, eyeSize, eyeGap, statusInset } = calibration;

export function isKioskPoke(clientX: number, clientY: number, stage: Pick<DOMRect, "left" | "top" | "width" | "height">) {
  const x = (clientX - stage.left) * pixels.width / stage.width;
  const y = (clientY - stage.top) * pixels.height / stage.height;
  if (x < 0 || x >= pixels.width || y < 0 || y >= pixels.height) return false;

  const { left, top, width, height, radiusX, radiusY } = eyeOpening;
  const dx = Math.max(0, Math.abs(x - (left + width / 2)) - (width / 2 - radiusX));
  const dy = Math.max(0, Math.abs(y - (top + height / 2)) - (height / 2 - radiusY));
  return (dx / radiusX) ** 2 + (dy / radiusY) ** 2 <= 1;
}

const percent = (part: number, whole: number) => `${100 * part / whole}%`;
const xMm = (mm: number) => `${100 * mm / screen.width}`;

function apertureStyle(prefix: string, opening: typeof eyeOpening) {
  return {
    [`--${prefix}-left`]: percent(opening.left, pixels.width),
    [`--${prefix}-top`]: percent(opening.top, pixels.height),
    [`--${prefix}-width`]: percent(opening.width, pixels.width),
    [`--${prefix}-height`]: percent(opening.height, pixels.height),
    [`--${prefix}-radius-x`]: percent(opening.radiusX, opening.width),
    [`--${prefix}-radius-y`]: percent(opening.radiusY, opening.height),
  };
}

const slotVisibleTop = Math.max(0, statusOpening.top);
const slotVisibleBottom = Math.min(pixels.height, statusOpening.top + statusOpening.height);
const slotVisibleHeight = Math.max(0, slotVisibleBottom - slotVisibleTop);
const slotCenterY = slotVisibleTop + slotVisibleHeight / 2;
const statusHeight = Math.max(0, slotVisibleHeight - 2 * statusInset * pixels.height / screen.height);

export const kioskGeometryStyle: Record<`--${string}`, string> = {
  ...apertureStyle("visor", eyeOpening),
  ...apertureStyle("slot", statusOpening),
  "--eye-size": `calc(${xMm(eyeSize)} * var(--unit))`,
  "--eye-gap": `calc(${xMm(eyeGap)} * var(--unit))`,
  "--status-top": percent(slotCenterY - statusOpening.top, statusOpening.height),
  "--status-height": percent(statusHeight, statusOpening.height),
};
