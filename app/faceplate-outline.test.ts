import { expect, it } from "vitest";
import { faceplateOutline } from "./faceplate-outline";

it("draws eight R6 shell corners, with a 236:164 aspect ratio and 38 mm cuts", () => {
  const corners = [...faceplateOutline.matchAll(/[ML] ([\d.]+) ([\d.]+) A ([\d.]+) ([\d.]+) 0 0 1 ([\d.]+) ([\d.]+)/g)]
    .map(match => match.slice(1).map(Number));
  expect(corners).toHaveLength(8);

  const xs = corners.flatMap(([x, , , , endX]) => [x, endX]);
  const ys = corners.flatMap(([, y, , , , endY]) => [y, endY]);
  const left = Math.min(...xs);
  const scale = (Math.max(...ys) - Math.min(...ys)) / 164;
  expect((Math.max(...xs) - left) / scale).toBeCloseTo(236);
  for (const [, , rx, ry] of corners) {
    expect(rx / scale).toBeCloseTo(6);
    expect(ry / scale).toBeCloseTo(6);
  }
  const topLeftTangentX = corners[0][4];
  expect((topLeftTangentX - left) / scale - 6 * Math.tan(Math.PI / 8)).toBeCloseTo(38);
});
