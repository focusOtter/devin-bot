import { expect, it } from "vitest";
import { calibration, eyeOpening, isKioskPoke, kioskGeometryStyle, statusOpening } from "./kiosk-geometry";

it("projects the CAD eye opening and its rounded hit boundary to native pixels", () => {
  expect(eyeOpening.left).toBeCloseTo(2.32);
  expect(eyeOpening.top).toBeCloseTo(123.98);
  expect(eyeOpening.width).toBeCloseTo(1275.36);
  expect(eyeOpening.height).toBeCloseTo(587.99);
  expect(eyeOpening.radiusX).toBeCloseTo(248.45);
  expect(eyeOpening.radiusY).toBeCloseTo(248.45);
  expect(eyeOpening.top + eyeOpening.height).toBeCloseTo(711.97);
  expect(eyeOpening.top + eyeOpening.height).toBeLessThan(calibration.pixels.height);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-x"]) / 100 * eyeOpening.width).toBeCloseTo(eyeOpening.radiusX);
  expect(parseFloat(kioskGeometryStyle["--visor-radius-y"]) / 100 * eyeOpening.height).toBeCloseTo(eyeOpening.radiusY);
});

it("projects the full status window and its smaller lit pill inside the display", () => {
  const slotBottom = statusOpening.top + statusOpening.height;
  const lightWidth = parseFloat(kioskGeometryStyle["--status-width"]) / 100 * statusOpening.width;
  const lightHeight = parseFloat(kioskGeometryStyle["--status-height"]) / 100 * statusOpening.height;

  expect(statusOpening.left).toBeCloseTo(333.58);
  expect(statusOpening.top).toBeCloseTo(8.03);
  expect(statusOpening.width).toBeCloseTo(612.84);
  expect(slotBottom).toBeCloseTo(107.41);
  expect(parseFloat(kioskGeometryStyle["--slot-radius-x"]) / 100 * statusOpening.width).toBeCloseTo(45.55);
  expect(parseFloat(kioskGeometryStyle["--slot-radius-y"]) / 100 * statusOpening.height).toBeCloseTo(45.55);
  expect(lightWidth).toBeCloseTo(563.15);
  expect(lightHeight).toBeCloseTo(82.82);
});

it("rejects raw touches just outside the rounded opening, even when the stage is scaled and offset", () => {
  const stage = { left: 20, top: 60, width: 640, height: 360 };
  const hit = (x: number, y: number) => isKioskPoke(stage.left + x / 2, stage.top + y / 2, stage);

  expect(hit(640, 123)).toBe(false);
  expect(hit(640, 125)).toBe(true);
  expect(hit(640, 14)).toBe(false);
  expect(hit(640, 62)).toBe(false);
  expect(hit(20, 137)).toBe(false);
  expect(hit(20, 426)).toBe(true);
  expect(hit(640, 711)).toBe(true);
  expect(hit(640, 713)).toBe(false);
  expect(hit(640, 720)).toBe(false);
});
