import { expect, it } from "vitest";
import { calibration, eyeOpening, isKioskPoke, kioskGeometryStyle, statusOpening } from "./kiosk-geometry";

it("projects the CAD eye opening and its rounded hit boundary to native pixels", () => {
  expect(eyeOpening.left).toBeCloseTo(-72.22);
  expect(eyeOpening.top).toBeCloseTo(70.145);
  expect(eyeOpening.width).toBeCloseTo(1424.43);
  expect(eyeOpening.height).toBeCloseTo(679.09);
  expect(eyeOpening.radiusX).toBeCloseTo(281.57);
  expect(eyeOpening.radiusY).toBeCloseTo(281.57);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-x"]) / 100 * eyeOpening.width).toBeCloseTo(eyeOpening.radiusX);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-y"]) / 100 * eyeOpening.height).toBeCloseTo(eyeOpening.radiusY);
});

it("insets the status light into the part of the slot that lands on active pixels", () => {
  const slotBottom = statusOpening.top + statusOpening.height;
  const lightCenter = statusOpening.top + parseFloat(kioskGeometryStyle["--status-top"]) / 100 * statusOpening.height;
  const lightHeight = parseFloat(kioskGeometryStyle["--status-height"]) / 100 * statusOpening.height;
  const inset = calibration.statusInset * calibration.pixels.height / calibration.screen.height;

  expect(statusOpening.left).toBeCloseTo(317.02);
  expect(statusOpening.top).toBeCloseTo(-54.08);
  expect(slotBottom).toBeCloseTo(28.74);
  expect(lightCenter - lightHeight / 2).toBeCloseTo(inset);
  expect(slotBottom - lightCenter - lightHeight / 2).toBeCloseTo(inset);
});

it("rejects raw touches just outside the rounded opening, even when the stage is scaled and offset", () => {
  const stage = { left: 20, top: 60, width: 640, height: 360 };
  const hit = (x: number, y: number) => isKioskPoke(stage.left + x / 2, stage.top + y / 2, stage);

  expect(hit(640, 69)).toBe(false);
  expect(hit(640, 72)).toBe(true);
  expect(hit(640, 14)).toBe(false);
  expect(hit(5, 75)).toBe(false);
  expect(hit(5, 400)).toBe(true);
  expect(hit(640, 719)).toBe(true);
  expect(hit(640, 720)).toBe(false);
});
