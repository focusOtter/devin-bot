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
corner_cut = 32.0
display_clearance = 0.6
front_aperture_width = 184.0
front_aperture_height = 104.0
front_aperture_radius = 24.0
bezel_width = 192.0
bezel_height = 136.0
bezel_thickness = 2.4
bezel_window_width = active_width + 10.0
bezel_window_height = active_height + 10.0
bezel_window_radius = 14.0
frame_width = 186.0
frame_height = 140.0
frame_thickness = 5.0
assembly_frame_z = 28.0
frame_pi_window_width = 60.0
frame_pi_window_height = 92.0
cover_width = housing_width - 2 * housing_wall - 1.2
cover_height = housing_height - 2 * housing_wall - 1.2
cover_thickness = 3.2
assembly_screw = 3.0
insert_hole_diameter = 4.2
insert_hole_depth = 9.0
screw_clearance_diameter = 3.4
boss_diameter = 10.0
boss_x = 86.0
boss_y = 67.0
front_cap_x = 68.0
front_cap_y = 66.0
vent_slot_width = 20.0
vent_slot_height = 3.0
power_slot_width = 20.0
power_slot_height = 12.0

OUT = Path(__file__).resolve().parent


def faceted_points(width, height, cut):
    x = width / 2
    y = height / 2
    return [
        (-x + cut, y), (x - cut, y), (x, y - cut), (x, -y + cut),
        (x - cut, -y), (-x + cut, -y), (-x, -y + cut), (-x, y -cut),
    ]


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
    outer = faceted_prism(housing_width, housing_height, corner_cut, housing_depth)
    inner_cut = corner_cut * 0.72
    inner = faceted_prism(
        housing_width - 2 * housing_wall,
        housing_height - 2 * housing_wall,
        inner_cut,
        housing_depth - front_thickness,
        z=front_thickness,
    )
    part = outer.cut(inner)

    # Large mask opening: black bezel is visible through this blue frame. The
    # upper central lobe echoes the reference faceplate's brow recess while the
    # main rounded rectangle keeps the complete active display area reachable.
    aperture = rounded_prism(
        front_aperture_width,
        front_aperture_height,
        front_aperture_radius,
        front_thickness + 0.4,
        z=-0.2,
        y=-4,
    )
    brow_lobe = rounded_prism(84, 30, 14, front_thickness + 0.4, z=-0.2, y=48)
    part = part.cut(aperture.union(brow_lobe))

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
    window = rounded_prism(
        bezel_window_width,
        bezel_window_height,
        bezel_window_radius,
        bezel_thickness + 0.4,
        z=-0.2,
    )
    part = outer.cut(window)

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

    # Perimeter rails tie the inner lattice to the four structural corner columns.
    for sx in (-1, 1):
        add(rounded_prism(8, frame_height - 16, 3, frame_thickness, x=sx * (frame_width / 2 - 5), y=0))
    for sy in (-1, 1):
        add(rounded_prism(frame_width - 18, 8, 3, frame_thickness, x=0, y=sy * (frame_height / 2 - 5)))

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
    cut = corner_cut * 0.72
    part = faceted_prism(cover_width, cover_height, cut, cover_thickness)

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

    # Rear power exit notch, with enough room for a straight micro-USB plug boot.
    notch = rounded_prism(
        power_slot_width,
        power_slot_height,
        3.0,
        cover_thickness + 0.4,
        z=-0.2,
        x=0,
        y=-cover_height / 2 + power_slot_height / 2 - 0.2,
    )
    part = part.cut(notch)

    # Cable-tie/strain-relief slots just inside the power notch.
    for x in (-9, 9):
        part = part.cut(rounded_prism(3.2, 9.0, 1.4, cover_thickness + 0.4, z=-0.2, x=x, y=-cover_height / 2 + 18))
    return part


def screw_cap():
    # One printable platelet containing four cosmetic caps, spaced for easy separation.
    part = None
    for i in range(4):
        cap = cylinder(8.7, 1.5, x=i * 12.0)
        part = cap if part is None else part.union(cap)
    return part


def test_fit_coupon():
    """Small coupon for validating aperture radius, M2.5 display slots, and M3 insert fit."""
    part = rounded_prism(176, 66, 6, 5)
    # Window-edge sample using the same corner radius as the bezel clear window.
    part = part.cut(rounded_prism(bezel_window_width, 30, bezel_window_radius, 5.4, z=-0.2, y=13))
    # Two slotted display-mount holes at the documented X pitch.
    for sx in (-1, 1):
        part = part.cut(rounded_prism(3.2, 7.0, 1.5, 5.4, z=-0.2, x=sx * enclosure_mount_pitch_x / 2, y=-17))
    # M3 heat-set insert pilot hole and M3 clearance-hole pair.
    part = part.cut(cylinder(insert_hole_diameter, 5.4, x=-20, y=-17, z=-0.2))
    part = part.cut(cylinder(screw_clearance_diameter, 5.4, x=-8, y=-17, z=-0.2))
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
