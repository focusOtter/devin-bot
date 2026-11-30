"""Create normalized, print-oriented STL copies for slicing.

Assembly STLs keep their assembled Z positions. Files in print/print_oriented
are dropped to Z=0; the rear cover is flipped so its exterior face is down.
"""
from pathlib import Path
import trimesh
import numpy as np

root = Path(__file__).resolve().parent
out = root / 'print' / 'print_oriented'
out.mkdir(parents=True, exist_ok=True)
for src in sorted((root / 'stl').glob('0*.stl')):
    mesh = trimesh.load(src, force='mesh')
    if src.name.startswith('04-rear-cover'):
        # Rotate 180 degrees about Y: exterior/back face becomes the bed face.
        rot = trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
        mesh.apply_transform(rot)
    mesh.apply_translation([0, 0, -mesh.bounds[0, 2]])
    mesh.export(out / src.name)
    print(src.name, 'z range now', mesh.bounds[:,2].tolist())
