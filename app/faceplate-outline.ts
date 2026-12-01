const SHELL_WIDTH_MM = 236;
const SHELL_HEIGHT_MM = 164;
const SHELL_CORNER_CUT_MM = 38;
const FACEPLATE_CORNER_RADIUS_MM = 6;

type Point = readonly [number, number];

function toward([x, y]: Point, [nextX, nextY]: Point, distance: number): Point {
  const length = Math.hypot(nextX - x, nextY - y);
  return [x + (nextX - x) * distance / length, y + (nextY - y) * distance / length];
}

function shellOutline() {
  const scale = 704 / SHELL_HEIGHT_MM;
  const halfWidth = SHELL_WIDTH_MM / 2;
  const halfHeight = SHELL_HEIGHT_MM / 2;
  const cut = SHELL_CORNER_CUT_MM;
  const radius = FACEPLATE_CORNER_RADIUS_MM * scale;
  const tangent = radius * Math.tan(Math.PI / 8);
  const vertices: Point[] = [
    [-halfWidth + cut, -halfHeight],
    [halfWidth - cut, -halfHeight],
    [halfWidth, -halfHeight + cut],
    [halfWidth, halfHeight - cut],
    [halfWidth - cut, halfHeight],
    [-halfWidth + cut, halfHeight],
    [-halfWidth, halfHeight - cut],
    [-halfWidth, -halfHeight + cut],
  ];
  const points = vertices.map(([x, y]): Point => [640 + x * scale, 360 + y * scale]);
  const format = ([x, y]: Point) => `${x.toFixed(3)} ${y.toFixed(3)}`;
  const arcRadius = radius.toFixed(3);
  return points.map((point, index) => {
    const start = toward(point, points[(index + points.length - 1) % points.length], tangent);
    const end = toward(point, points[(index + 1) % points.length], tangent);
    return `${index === 0 ? "M" : "L"} ${format(start)} A ${arcRadius} ${arcRadius} 0 0 1 ${format(end)}`;
  }).join(" ") + " Z";
}

export const faceplateOutline = shellOutline();
