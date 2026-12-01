"""Generate the dimensioned fit-constraints and screen-alignment overview."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent

fig, ax = plt.subplots(figsize=(13, 7))
ax.set_xlim(-132, 300)
ax.set_ylim(-105, 105)
ax.set_aspect("equal")
ax.axis("off")
ax.set_facecolor("#f8fafc")
fig.patch.set_facecolor("#f8fafc")

# Front shell outline.
w, h, cut = 236, 164, 38
pts = [
    (-w / 2 + cut, h / 2), (w / 2 - cut, h / 2), (w / 2, h / 2 - cut),
    (w / 2, -h / 2 + cut), (w / 2 - cut, -h / 2), (-w / 2 + cut, -h / 2),
    (-w / 2, -h / 2 + cut), (-w / 2, h / 2 - cut),
]
ax.fill([p[0] for p in pts], [p[1] for p in pts], color="#1f9fd8", alpha=0.92)

# Active screen area, centered in the shell. This is the coordinate frame the
# eyes app should use: shell center = screen center = (0, 0), +Y upward.
ax.add_patch(Rectangle((-77.28, -43.47), 154.56, 86.94, fill=False, ec="#f8fafc", lw=2, linestyle="--"))
ax.text(0, -39.5, "active screen 154.56 × 86.94 mm", ha="center", color="#f8fafc", fontsize=8, weight="bold")

# Recess rings and through openings.
def rr(width, height, radius, cy, color, fill):
    return FancyBboxPatch(
        (-width / 2, cy - height / 2), width, height,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        fc=color if fill else "none", ec="none" if fill else color,
        lw=0 if fill else 3,
    )

ax.add_patch(rr(174, 91, 40, -7.0, "#0b7490", False))
ax.add_patch(rr(154, 71, 30, -7.0, "#0b7490", False))
ax.add_patch(rr(94, 32, 15.5, 36.5, "#0b7490", False))
ax.add_patch(rr(74, 12, 5.5, 36.5, "#0b7490", False))
ax.add_patch(rr(154, 71, 30, -7.0, "#050508", True))
ax.add_patch(rr(74, 12, 5.5, 36.5, "#050508", True))
ax.text(0, -2.65, "eye pill opening\n154 × 71 mm · R30\ncenter 7 mm below screen center", ha="center", va="center", color="#a7f3ff", fontsize=8, weight="bold")
ax.text(0, 24.43, "status pill opening\n74 × 12 · R5.5\n+36.5 mm", ha="center", va="center", color="#a7f3ff", fontsize=6, weight="bold")
ax.text(0, 91, "Landscape shell envelope 236 × 164 mm · 38 mm cuts · R6 outer corners", ha="center", fontsize=10)
ax.text(0, -91, "10 mm wide × 1.3 mm deep recessed contour", ha="center", fontsize=9, color="#0f5470")
for x in (-62, 62):
    for y in (-67, 67):
        ax.add_patch(plt.Circle((x, y), 4.5, fc="#050508"))

# Rear constraint schematic.
ox = 200
ax.text(ox, 96, "Rear mounting constraints", ha="center", fontsize=12, weight="bold")
ax.add_patch(FancyBboxPatch((ox - 84.275, -49.855), 168.55, 99.71, boxstyle="round,pad=0,rounding_size=8", fill=False, ec="#334155", lw=2))
for x in (-70, 70):
    for y in (-35.355, 35.355):
        ax.add_patch(plt.Circle((ox + x, y), 3, fill=False, ec="#dc2626", lw=2))
ax.plot([ox - 70, ox + 70], [-58, -58], color="#dc2626")
ax.text(ox, -67, "140 mm enclosure pitch", ha="center", color="#dc2626", fontsize=9)
ax.plot([ox + 76, ox + 76], [-35.355, 35.355], color="#dc2626")
ax.text(ox + 82, 0, "70.71 mm", va="center", rotation=90, color="#dc2626", fontsize=9)

# Pi standoffs and board outline use the official-STEP-derived landscape positions.
for x in (-37.79, 20.21):
    for y in (-24.5, 24.5):
        ax.add_patch(plt.Circle((ox + x, y), 2.5, fill=False, ec="#2563eb", lw=2))
ax.add_patch(Rectangle((ox + 1.21 - 42.5, -28), 85, 56, fill=False, ec="#7c3aed", lw=2, linestyle="--"))
ax.text(ox, 31, "Pi standoffs 58 × 49 mm\nboard outline offset", ha="center", color="#2563eb", fontsize=8)
ax.text(ox, -91, "frame starts 6.46 mm behind display glass\n8.5 mm standoffs; rear air clearance ≈18.5 mm", ha="center", fontsize=9)

fig.tight_layout()
fig.savefig(OUT / "renders" / "dimensioned-fit-constraints.png", dpi=180)
print("rendered dimensioned fit constraints")
