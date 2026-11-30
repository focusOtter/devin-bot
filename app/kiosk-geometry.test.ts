import { expect, it } from "vitest";
import { calibration, eyeOpening, isKioskPoke, kioskGeometryStyle, statusOpening } from "./kiosk-geometry";

it("projects the CAD eye opening and its rounded hit boundary to native pixels", () => {
  expect(eyeOpening.left).toBeCloseTo(18.88);
  expect(eyeOpening.top).toBeCloseTo(136.40);
  expect(eyeOpening.width).toBeCloseTo(1242.24);
  expect(eyeOpening.height).toBeCloseTo(579.71);
  expect(eyeOpening.radiusX).toBeCloseTo(248.45);
  expect(eyeOpening.radiusY).toBeCloseTo(248.45);
  expect(eyeOpening.top + eyeOpening.height).toBeLessThan(calibration.pixels.height);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-x"]) / 100 * eyeOpening.width).toBeCloseTo(eyeOpening.radiusX);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-y"]) / 100 * eyeOpening.height).toBeCloseTo(eyeOpening.radiusY);
});

it("projects the full rounded status slot inside the display", () => {
  const slotBottom = statusOpening.top + statusOpening.height;

  expect(statusOpening.left).toBeCloseTo(416.40);
  expect(statusOpening.top).toBeCloseTo(20.46);
  expect(statusOpening.width).toBeCloseTo(447.20);
  expect(slotBottom).toBeCloseTo(103.27);
  expect(parseFloat(kioskGeometryStyle["--slot-radius-x"]) / 100 * statusOpening.width).toBeCloseTo(39.75);
  expect(parseFloat(kioskGeometryStyle["--slot-radius-y"]) / 100 * statusOpening.height).toBeCloseTo(39.75);
});

it("rejects raw touches just outside the rounded opening, even when the stage is scaled and offset", () => {
  const stage = { left: 20, top: 60, width: 640, height: 360 };
  const hit = (x: number, y: number) => isKioskPoke(stage.left + x / 2, stage.top + y / 2, stage);

  expect(hit(640, 135)).toBe(false);
  expect(hit(640, 137)).toBe(true);
  expect(hit(640, 14)).toBe(false);
  expect(hit(640, 62)).toBe(false);
  expect(hit(20, 137)).toBe(false);
  expect(hit(20, 426)).toBe(true);
  expect(hit(640, 715)).toBe(true);
  expect(hit(640, 717)).toBe(false);
  expect(hit(640, 720)).toBe(false);
});
