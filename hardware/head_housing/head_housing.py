"""Parametric CAD for the Devin bot head housing.

Dimensions are millimetres. Coordinate system for print parts: X horizontal,
Y vertical, Z backwards from the exterior front surface. The front shell is
modeled in its print orientation (exterior face at Z=0).

Official source dimensions verified 2026-11-30:
- Raspberry Pi Touch Display 2 7-inch product brief RP-010429-MM-3,
  rotated landscape for this housing: unit 189.32 x 120.24 mm, active area
  154.56 x 86.94 mm, depth 14.92 mm, rear frame 168.55 x 99.71 mm,
  enclosure mounting pitch 140 x 70.71 mm, Pi mounting pitch 58 x 49 mm.
- Raspberry Pi 3 Model B mechanical drawing RP-008335-DS-1: board 85 x 56 mm,
  holes 4 x M2.5 on 58 x 49 mm pitch, maximum z-height 16 mm.
"""
from pathlib import Path
import cadquery as cq

# Official dimensions / reference constraints
display_width = 189.32
display_height = 120.24
display_depth = 14.92
active_width = 154.56
active_height = 86.94
rear_frame_width = 168.55
rear_frame_height = 99.71
enclosure_mount_pitch_x = 140.0
enclosure_mount_pitch_y = 70.71
pi_mount_pitch_x = 58.0
pi_mount_pitch_y = 49.0
pi_board_width = 85.0
pi_board_height = 56.0
pi_max_component_height = 16.0

# Housing parameters
housing_width = 236.0
housing_height = 164.0
housing_depth = 60.0
housing_wall = 5.5
front_thickness = 5.0
corner_cut = 38.0
outer_corner_radius = 6.0
display_clearance = 0.6
# Faceplate openings are scaled from the active 154.56 × 86.94 mm display
# area and the merged web faceplate geometry, not from the larger shell outline.
# The eye pill matches the 53.1 × 26.55 unit visor; the status pill sits at
# 21.9% of the stage height, 24.43 mm above display center.
eye_aperture_width = 154.0
eye_aperture_height = 71.0
eye_aperture_radius = 30.0
eye_aperture_y = -7.0
status_aperture_width = 74.0
status_aperture_height = 12.0
status_aperture_radius = 5.5
status_aperture_y = 36.5
face_recess_depth = 1.3
eye_recess_width = 174.0
eye_recess_height = 91.0
eye_recess_radius = 40.0
status_recess_width = 94.0
status_recess_height = 32.0
status_recess_radius = 15.5
bezel_width = 192.0
bezel_height = 136.0
bezel_thickness = 2.4
bezel_window_width = eye_aperture_width + 1.0
bezel_window_height = eye_aperture_height + 1.0
bezel_window_radius = eye_aperture_radius + 0.5
frame_width = 186.0
frame_height = 140.0
frame_thickness = 5.0
# Official STEP RP-009154-DD-2 places the enclosure mounting surface 6.46 mm
# behind the front glass. Its 14.92 mm total display depth already includes the
# 8.5 mm Pi standoffs, so the Pi board mounts about 3.46 mm behind this frame.
display_mount_surface_depth = 6.46
assembly_frame_z = front_thickness + bezel_thickness + display_mount_surface_depth
# In the landscape rotation used here the Pi hole-pattern center is 8.79 mm left
# of the display center; the Pi outline is then shifted 10 mm right because its
# holes are not centered along the board's 85 mm length.
pi_pattern_center_x = -8.79
pi_board_center_x = pi_pattern_center_x + 10.0
cover_width = housing_width - 2 * housing_wall - 1.2
cover_height = housing_height - 2 * housing_wall - 1.2
cover_thickness = 3.2
assembly_screw = 3.0
insert_hole_diameter = 4.2
insert_hole_depth = 9.0
screw_clearance_diameter = 3.4
boss_diameter = 10.0
boss_x = 70.0
boss_y = 67.0
front_cap_x = 62.0
front_cap_y = 67.0
vent_slot_width = 26.0
vent_slot_height = 3.0
power_slot_width = 23.0
power_slot_height = 16.0
# Pi 5 USB-C center is 11.2 mm from the board's left edge in the normal
# landscape orientation; convert that board position into shell coordinates.
power_slot_center_x = pi_board_center_x - pi_board_width / 2 + 11.2

OUT = Path(__file__).resolve().parent


def faceted_points(width, height, cut):
    x = width / 2
    y = height / 2
    return [
        (-x + cut, y), (x - cut, y), (x, y - cut), (x, -y + cut),
        (x - cut, -y), (-x + cut, -y), (-x, -y + cut), (-x, y -cut),
    ]


def inset_points(points, distance):
    # The polygon is convex and clockwise. Offset each edge inward, then
    # intersect neighboring offset lines so diagonal corner walls keep the
    # requested thickness instead of breaking through the shell.
    lines = []
    for i, p1 in enumerate(points):
        p2 = points[(i + 1) % len(points)]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        length = (dx * dx + dy * dy) ** 0.5
        nx, ny = dy / length, -dx / length
        lines.append((p1[0] + nx * distance, p1[1] + ny * distance, dx, dy))

    result = []
    for i, line in enumerate(lines):
        x1, y1, dx1, dy1 = lines[i - 1]
        x2, y2, dx2, dy2 = line
        det = dx1 * dy2 - dy1 * dx2
        if abs(det) < 1e-9:
            result.append((x2, y2))
            continue
        t = ((x2 - x1) * dy2 - (y2 - y1) * dx2) / det
        result.append((x1 + t * dx1, y1 + t * dy1))
    return result


def prism_from_points(points, depth, z=0.0):
    return cq.Workplane("XY").polyline(points).close().extrude(depth).translate((0, 0, z))


def faceted_prism(width, height, cut, depth, z=0.0):
    return (
        cq.Workplane("XY")
        .polyline(faceted_points(width, height, cut))
        .close()
        .extrude(depth)
        .translate((0, 0, z))
    )


def rounded_prism(width, height, radius, depth, z=0.0, x=0.0, y=0.0):
    return (
        cq.Workplane("XY")
        .center(x, y)
        .rect(width, height)
        .extrude(depth)
        .edges("|Z")
        .fillet(radius)
        .translate((0, 0, z))
    )


def cylinder(diameter, depth, x=0.0, y=0.0, z=0.0):
    return (
        cq.Workplane("XY")
        .center(x, y)
        .circle(diameter / 2)
        .extrude(depth)
        .translate((0, 0, z))
    )


def cut_each(base, features):
    for feature in features:
        base = base.cut(feature)
    return base


def front_shell():
    outer = faceted_prism(housing_width, housing_height, corner_cut, housing_depth).edges("|Z").fillet(outer_corner_radius)
    inner = prism_from_points(
        inset_points(faceted_points(housing_width, housing_height, corner_cut), housing_wall),
        housing_depth - front_thickness,
        z=front_thickness,
    )
    part = outer.cut(inner)

    # Shallow stepped recess in the blue faceplate, then separate through
    # openings for the horizontal eye pill and the status pill above it. Build
    # the recess as one outer contour minus the union of both apertures expanded
    # by 1 mm. Treating the two openings independently lets their bands cut into
    # the narrow divider between them; the combined inner contour instead keeps
    # that divider at full face height so it is bed-supported when printed face-down.
    def aperture_lip(width, height, radius, y):
        return rounded_prism(width + 2, height + 2, radius + 1, face_recess_depth + 0.4, z=-0.2, y=y)

    recess_outer = rounded_prism(
        eye_recess_width,
        eye_recess_height,
        eye_recess_radius,
        face_recess_depth + 0.1,
        z=-0.1,
        y=eye_aperture_y,
    ).union(rounded_prism(
        status_recess_width,
        status_recess_height,
        status_recess_radius,
        face_recess_depth + 0.1,
        z=-0.1,
        y=status_aperture_y,
    ))
    recess_inner = aperture_lip(eye_aperture_width, eye_aperture_height, eye_aperture_radius, eye_aperture_y).union(
        aperture_lip(status_aperture_width, status_aperture_height, status_aperture_radius, status_aperture_y)
    )
    part = part.cut(recess_outer.cut(recess_inner))

    eye_opening = rounded_prism(
        eye_aperture_width,
        eye_aperture_height,
        eye_aperture_radius,
        front_thickness + 0.4,
        z=-0.2,
        y=eye_aperture_y,
    )
    status_opening = rounded_prism(
        status_aperture_width,
        status_aperture_height,
        status_aperture_radius,
        front_thickness + 0.4,
        z=-0.2,
        y=status_aperture_y,
    )
    part = part.cut(eye_opening.union(status_opening))

    # Front fastener/cap recesses. Caps are cosmetic; actual shell screws are rear-accessible.
    screw_xy = [(sx * front_cap_x, sy * front_cap_y) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in screw_xy:
        part = part.cut(cylinder(9.0, 1.8, x, y, -0.1))
        part = part.cut(cylinder(3.6, front_thickness + 0.3, x, y, -0.2))

    # Four rear-cover insert bosses, anchored into the front-shell floor.
    boss_positions = [(sx * boss_x, sy * boss_y) for sx in (-1, 1) for sy in (-1, 1)]
    boss_top = housing_depth - cover_thickness
    for x, y in boss_positions:
        boss = cylinder(boss_diameter, boss_top - front_thickness, x, y, front_thickness)
        part = part.union(boss)
        # M3 heat-set insert hole, opening toward the rear cover.
        insert = cylinder(insert_hole_diameter, insert_hole_depth, x, y, boss_top - insert_hole_depth)
        part = part.cut(insert)

    # Internal display side rails: shallow alignment ribs outside the glass outline.
    rail_x = display_width / 2 + 4.0
    for sx in (-1, 1):
        rib = cq.Workplane("XY").center(sx * rail_x, 0).box(2.5, display_height + 4, 8)
        rib = rib.translate((0, 0, front_thickness + 4))
        part = part.union(rib)

    return part


def blackout_bezel():
    outer = rounded_prism(bezel_width, bezel_height, 20.0, bezel_thickness)
    eye_window = rounded_prism(
        bezel_window_width,
        bezel_window_height,
        bezel_window_radius,
        bezel_thickness + 0.4,
        z=-0.2,
        y=eye_aperture_y,
    )
    status_window = rounded_prism(
        status_aperture_width + 1.0,
        status_aperture_height + 1.0,
        4.0,
        bezel_thickness + 0.4,
        z=-0.2,
        y=status_aperture_y,
    )
    part = outer.cut(eye_window.union(status_window))

    # Corner clearances keep the flat bezel from intersecting the shell insert bosses.
    for sx in (-1, 1):
        for sy in (-1, 1):
            part = part.cut(cylinder(boss_diameter + 0.6, bezel_thickness + 0.4, x=sx * boss_x, y=sy * boss_y, z=-0.2))

    return part


def retention_frame():
    # Lattice retention frame: the display screws to the inner lattice, while four
    # tall corner columns clamp to the front-shell insert bosses through the rear
    # cover. The open center clears the landscape-mounted Pi, DSI service loop,
    # and GPIO power leads.
    part = None

    def add(feature):
        nonlocal part
        part = feature if part is None else part.union(feature)

    # Four pads at the documented rear enclosure mounting pitch.
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * enclosure_mount_pitch_x / 2
            y = sy * enclosure_mount_pitch_y / 2
            add(rounded_prism(19, 19, 4, frame_thickness, x=x, y=y))

    # Rectangular inner lattice tying the display pads together.
    for sx in (-1, 1):
        add(rounded_prism(10, frame_height - 16, 3, frame_thickness, x=sx * enclosure_mount_pitch_x / 2, y=0))
    for sy in (-1, 1):
        add(rounded_prism(frame_width - 16, 8, 3, frame_thickness, x=0, y=sy * enclosure_mount_pitch_y / 2))

    # The columns sit directly over the ends of the inner vertical rails, so the
    # lattice is continuous without perimeter rails that would hit the diagonal walls.

    # Columns reach the rear ends of the front-shell insert bosses. Their bores
    # slip over those bosses, while M3x10 screws pass through the rear cover and
    # column bores before threading into the inserts. This positively clamps the
    # display/frame stack to the shell without the printed solids intersecting.
    column_height = housing_depth - cover_thickness - assembly_frame_z
    column_outer_diameter = 15.0
    column_bore_diameter = boss_diameter + 1.0
    column_positions = [(sx * boss_x, sy * boss_y) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in column_positions:
        add(cylinder(column_outer_diameter, column_height, x=x, y=y))

    # Boss clearance bores through the structural columns.
    for x, y in column_positions:
        part = part.cut(cylinder(column_bore_diameter, column_height + 0.4, x=x, y=y, z=-0.2))

    # Slotted M2.5 clearance holes absorb the approximate/tolerance nature of
    # the product-brief mounting dimensions.
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * enclosure_mount_pitch_x / 2
            y = sy * enclosure_mount_pitch_y / 2
            part = part.cut(rounded_prism(3.2, 7.0, 1.5, frame_thickness + 0.4, z=-0.2, x=x, y=y))
    return part

def rear_cover():
    # The cover follows a constant-distance inset of the shell outline so its
    # chamfered corners clear the diagonal shell walls by 0.6 mm.
    part = prism_from_points(
        inset_points(faceted_points(housing_width, housing_height, corner_cut), housing_wall + 0.6),
        cover_thickness,
    )

    # Rear-accessible M3 clearance holes aligned to the front-shell insert bosses.
    for sx in (-1, 1):
        for sy in (-1, 1):
            part = part.cut(cylinder(screw_clearance_diameter, cover_thickness + 0.4, sx * boss_x, sy * boss_y, -0.2))
            # shallow screw-head counterbore on the outside/back face
            part = part.cut(cylinder(6.4, 2.0, sx * boss_x, sy * boss_y, cover_thickness - 1.9))

    # Passive vent banks: 10 slots each, about 600 mm² nominal open area per bank.
    # They sit inboard of the cable-tie slots so the strain-relief anchor stays closed.
    x_positions = [-72, -36, 0, 36, 72]
    for bank_y in (-42, 42):
        for row_dy in (-3.8, 3.8):
            for x in x_positions:
                slot = rounded_prism(
                    vent_slot_width,
                    vent_slot_height,
                    1.35,
                    cover_thickness + 0.4,
                    z=-0.2,
                    x=x,
                    y=bank_y + row_dy,
                )
                part = part.cut(slot)

    # Pi 5 supplemental midline vents behind the board and low-profile heatsink.
    # Twelve narrow slots add about 940 mm² while staying finger-safe.
    center_x_positions = [-54, -18, 18, 54]
    for row_y in (-8, 0, 8):
        for x in center_x_positions:
            slot = rounded_prism(
                vent_slot_width,
                vent_slot_height,
                1.35,
                cover_thickness + 0.4,
                z=-0.2,
                x=x,
                y=row_y,
            )
            part = part.cut(slot)

    # Rear power exit notch aligned under the Pi 5 USB-C port. At 23 x 16 mm it
    # also lets the official straight plug boot pass during cable service.
    notch = rounded_prism(
        power_slot_width,
        power_slot_height,
        3.0,
        cover_thickness + 0.4,
        z=-0.2,
        x=power_slot_center_x,
        y=-cover_height / 2 + power_slot_height / 2 - 0.2,
    )
    part = part.cut(notch)

    # Cable-tie/strain-relief slots inside the power notch, enclosed by about 1.7 mm.
    for x in (power_slot_center_x - 9, power_slot_center_x + 9):
        part = part.cut(rounded_prism(3.2, 9.0, 1.4, cover_thickness + 0.4, z=-0.2, x=x, y=-cover_height / 2 + 22))
    return part


def screw_cap():
    # One printable platelet containing four cosmetic caps, spaced for easy separation.
    part = None
    for i in range(4):
        cap = cylinder(8.7, 1.5, x=i * 12.0)
        part = cap if part is None else part.union(cap)
    return part


def test_fit_coupon():
    """Small coupon for validating M2.5 display slots and M3 insert/screw fit."""
    part = rounded_prism(150, 50, 6, 5)
    # Two slotted display-mount holes at the documented X pitch.
    for sx in (-1, 1):
        part = part.cut(rounded_prism(3.2, 7.0, 1.5, 5.4, z=-0.2, x=sx * enclosure_mount_pitch_x / 2, y=-12))
    # M3 heat-set insert pilot hole and M3 clearance-hole pair.
    part = part.cut(cylinder(insert_hole_diameter, 5.4, x=-20, y=-12, z=-0.2))
    part = part.cut(cylinder(screw_clearance_diameter, 5.4, x=-8, y=-12, z=-0.2))
    return part


def export_part(name, part):
    stl_path = OUT / "stl" / f"{name}.stl"
    step_path = OUT / "step" / f"{name}.step"
    cq.exporters.export(part, str(stl_path))
    cq.exporters.export(part, str(step_path))
    return stl_path


def main():
    parts = {
        "01-front-shell-blue": front_shell(),
        "02-blackout-bezel-black": blackout_bezel().translate((0, 0, front_thickness)),
        "03-retention-frame-black": retention_frame().translate((0, 0, assembly_frame_z)),
        "04-rear-cover-blue": rear_cover().translate((0, 0, housing_depth - cover_thickness)),
        "05-screw-cap-black-x4": screw_cap(),
        "00-test-fit-coupon-black": test_fit_coupon(),
    }
    for name, part in parts.items():
        export_part(name, part)

    assembly = cq.Compound.makeCompound([p.val() for n, p in parts.items() if not n.startswith("00-")])
    cq.exporters.export(cq.Workplane(obj=assembly), str(OUT / "step" / "devin-bot-head-assembly.step"))
    cq.exporters.export(cq.Workplane(obj=assembly), str(OUT / "stl" / "devin-bot-head-assembly.stl"))
    print("exported", ", ".join(parts))


if __name__ == "__main__":
    main()
