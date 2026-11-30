import { expect, it } from "vitest";
import { showsHousing } from "./housing";

it.each([
  ["", true],
  ["?housing=1", true],
  ["?housing=0", false],
  ["?other=1&housing=0", false],
])("selects the faceplate for %j: %s", (search, visible) => {
  expect(showsHousing(search)).toBe(visible);
});
