from pathlib import Path
import cadquery as cq
import pyvista as pv

OUT = Path(__file__).resolve().parent
pv.OFF_SCREEN = True


def cad_to_mesh(shape):
    tmp = OUT / 'renders' / '_tmp_shape.stl'
    cq.exporters.export(shape, str(tmp))
    return pv.read(str(tmp))


def eye_mesh(x):
    shape = (
        cq.Workplane('XY')
        .center(x, -2.65)
        .rect(28, 28)
        .extrude(0.8)
        .edges('|Z')
        .fillet(10.5)
        .translate((0, 0, 7.55))
    )
    return cad_to_mesh(shape)


def brow_mesh():
    shape = (
        cq.Workplane('XY')
        .center(0, 24.43)
        .rect(36.3, 5.5)
        .extrude(0.35)
        .edges('|Z')
        .fillet(2.4)
        .translate((0, 0, 7.55))
    )
    return cad_to_mesh(shape)


def add_scene(plotter, include_internal_reference=True):
    part_specs = [
        ('01-front-shell-blue.stl', '#1f9fd8'),
        ('02-blackout-bezel-black.stl', '#050508'),
        ('03-retention-frame-black.stl', '#151515'),
        ('04-rear-cover-blue.stl', '#167bb4'),
    ]
    for name, color in part_specs:
        mesh = pv.read(str(OUT / 'stl' / name))
        plotter.add_mesh(mesh, color=color, smooth_shading=False, ambient=0.32, diffuse=0.72, specular=0.18, specular_power=30)

    cap = pv.Cylinder(center=(0, 0, 0.75), direction=(0, 0, 1), radius=4.35, height=1.5, resolution=48)
    for x in (-68, 68):
        for y in (-66, 66):
            c = cap.copy()
            c.translate((x, y, 0.05), inplace=True)
            plotter.add_mesh(c, color='#050508', smooth_shading=False)

    if include_internal_reference:
        # Reference-only display backlight/black background, placed just behind the bezel window.
        glass = pv.Cube(center=(0, 0, 9.0), x_length=189.32, y_length=120.24, z_length=0.7)
        plotter.add_mesh(glass, color='#020207', smooth_shading=False, ambient=0.5)
        for x in (-15.2, 15.2):
            plotter.add_mesh(eye_mesh(x), color='#55eaff', smooth_shading=False, ambient=0.9, diffuse=0.35)
        plotter.add_mesh(brow_mesh(), color='#8befff', smooth_shading=False, ambient=0.8)

    plotter.set_background('#101018')
    plotter.add_light(pv.Light(position=(-150, 140, -170), focal_point=(0, 0, 24), intensity=0.85))
    plotter.add_light(pv.Light(position=(150, -90, -100), focal_point=(0, 0, 24), intensity=0.42, color='#5aaaff'))
    plotter.add_light(pv.Light(position=(90, 80, 180), focal_point=(0, 0, 32), intensity=0.35))


def render(name, camera, zoom=1.0):
    plotter = pv.Plotter(off_screen=True, window_size=(1200, 900))
    add_scene(plotter)
    plotter.camera_position = camera
    plotter.camera.zoom(zoom)
    plotter.screenshot(str(OUT / 'renders' / name), transparent_background=False)
    plotter.close()


# Exterior front is at z=0; positive z is inside/backwards.
render('assembled-front.png', [(0, -4, -430), (0, 0, 24), (0, 1, 0)], 0.86)
render('assembled-three-quarter.png', [(315, -205, -330), (0, 0, 25), (0, 1, 0)], 0.9)
render('assembled-rear.png', [(285, -165, 340), (0, 0, 30), (0, 1, 0)], 0.9)
print('rendered')
