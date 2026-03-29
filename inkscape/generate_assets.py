#!/usr/bin/env python3
"""
Inkscape Parametric SVG Portfolio Generator
============================================
Generates three SVG artworks demonstrating vector design scripting:
  1. Parametric spirograph / guilloche pattern (security-print style)
  2. Generative low-poly landscape with Delaunay-style triangulation
  3. Isometric icon set with consistent design language

Run standalone (no Inkscape needed for generation):
    python3 inkscape/generate_assets.py

Then optionally export to PNG via Inkscape CLI:
    inkscape --export-type=png --export-dpi=150 renders/inkscape_01_spirograph.svg
    inkscape --export-type=png --export-dpi=150 renders/inkscape_02_lowpoly.svg
    inkscape --export-type=png --export-dpi=150 renders/inkscape_03_isometric.svg

Or open any SVG directly in Inkscape for editing.
"""

import math, os, random

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders")
os.makedirs(OUTPUT_DIR, exist_ok=True)

W, H = 800, 600


def svg_header(w, h, title=""):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <title>{title}</title>
  <defs>
'''

SVG_FOOTER = "</svg>\n"


# ===== 1. Spirograph / Guilloche ============================================
def spirograph():
    """
    Multi-layer hypotrochoid curves with gradient strokes.
    Inspired by banknote security patterns (guilloche).
    """
    print("[1/3] Generating spirograph / guilloche pattern...")

    layers = [
        {"R": 200, "r": 75, "d": 130, "color": "#1a5276", "opacity": 0.6, "width": 0.5},
        {"R": 200, "r": 53, "d": 160, "color": "#7d3c98", "opacity": 0.5, "width": 0.4},
        {"R": 200, "r": 89, "d": 100, "color": "#c0392b", "opacity": 0.4, "width": 0.3},
        {"R": 200, "r": 67, "d": 180, "color": "#117864", "opacity": 0.5, "width": 0.35},
    ]

    cx, cy = W / 2, H / 2

    parts = [svg_header(W, H, "Spirograph Guilloche Pattern")]
    # Gradient background
    parts.append('''
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#fef9e7;stop-opacity:1"/>
      <stop offset="100%" style="stop-color:#eaecee;stop-opacity:1"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#bg)"/>
  <g inkscape:label="Guilloche Layers" inkscape:groupmode="layer">
''')

    for li, layer in enumerate(layers):
        R, r, d = layer["R"], layer["r"], layer["d"]
        # Hypotrochoid: x = (R-r)*cos(t) + d*cos((R-r)/r * t)
        steps = 2000
        points = []
        for i in range(steps + 1):
            t = i * 2 * math.pi * r / math.gcd(int(R), int(r)) / steps * 3
            x = cx + (R - r) * math.cos(t) + d * math.cos((R - r) / r * t)
            y = cy + (R - r) * math.sin(t) + d * math.sin((R - r) / r * t)
            points.append(f"{x:.2f},{y:.2f}")

        path_d = "M " + " L ".join(points)
        parts.append(
            f'    <path d="{path_d}" fill="none" stroke="{layer["color"]}" '
            f'stroke-width="{layer["width"]}" opacity="{layer["opacity"]}" '
            f'inkscape:label="Layer {li+1}"/>\n'
        )

    # Center medallion
    parts.append(f'    <circle cx="{cx}" cy="{cy}" r="30" fill="none" stroke="#2c3e50" stroke-width="1.5"/>\n')
    parts.append(f'    <circle cx="{cx}" cy="{cy}" r="15" fill="none" stroke="#2c3e50" stroke-width="0.8"/>\n')

    # Fine radial lines in center
    for angle in range(0, 360, 10):
        rad = math.radians(angle)
        x1 = cx + 15 * math.cos(rad)
        y1 = cy + 15 * math.sin(rad)
        x2 = cx + 30 * math.cos(rad)
        y2 = cy + 30 * math.sin(rad)
        parts.append(f'    <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="#2c3e50" stroke-width="0.3"/>\n')

    parts.append("  </g>\n")
    parts.append(SVG_FOOTER)

    path = os.path.join(OUTPUT_DIR, "inkscape_01_spirograph.svg")
    with open(path, "w") as f:
        f.write("".join(parts))
    print(f"  Wrote {path}")


# ===== 2. Low-Poly Landscape ================================================
def lowpoly_landscape():
    """
    Generative triangulated landscape with elevation-based coloring.
    Demonstrates: Delaunay-style triangulation, gradient fills, SVG filters.
    """
    print("[2/3] Generating low-poly landscape...")
    random.seed(123)

    # Generate scattered points with higher density near horizon
    points = []
    # Edges
    for x in range(0, W + 1, 40):
        points.append((x, 0))
        points.append((x, H))
    for y in range(0, H + 1, 40):
        points.append((0, y))
        points.append((W, y))
    # Interior - more dense near horizon line (y ~ H*0.5)
    for _ in range(300):
        x = random.uniform(0, W)
        y = random.uniform(0, H)
        points.append((x, y))

    # Simple triangulation: sort by x, connect to nearby points
    # (Bowyer-Watson is ideal but we'll do a practical grid-based approach)
    from itertools import combinations

    # Grid-based triangulation
    GRID = 25
    cells = {}
    for i, (px, py) in enumerate(points):
        cx, cy = int(px // GRID), int(py // GRID)
        cells.setdefault((cx, cy), []).append(i)

    triangles = set()
    for (cx, cy), indices in cells.items():
        # Gather nearby points
        nearby = []
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nearby.extend(cells.get((cx + dx, cy + dy), []))
        nearby = list(set(nearby))

        if len(nearby) >= 3:
            # Connect closest triplets
            for i in range(min(len(nearby), 6)):
                for j in range(i + 1, min(len(nearby), 6)):
                    for k in range(j + 1, min(len(nearby), 6)):
                        a, b, c = nearby[i], nearby[j], nearby[k]
                        tri = tuple(sorted([a, b, c]))
                        # Check triangle isn't too skinny
                        ax, ay = points[a]
                        bx, by = points[b]
                        ccx, ccy = points[c]
                        area = abs((bx-ax)*(ccy-ay) - (ccx-ax)*(by-ay)) / 2
                        max_edge = max(
                            math.hypot(bx-ax, by-ay),
                            math.hypot(ccx-ax, ccy-ay),
                            math.hypot(ccx-bx, ccy-by)
                        )
                        if area > 50 and max_edge < 120:
                            triangles.add(tri)

    # Color function: sky above horizon, terrain below
    HORIZON = H * 0.45

    def tri_color(cy):
        if cy < HORIZON * 0.3:
            # Deep sky
            t = cy / (HORIZON * 0.3)
            r = int(30 + 70 * t)
            g = int(50 + 100 * t)
            b = int(120 + 80 * t)
        elif cy < HORIZON:
            # Light sky
            t = (cy - HORIZON * 0.3) / (HORIZON * 0.7)
            r = int(100 + 120 * t)
            g = int(150 + 80 * t)
            b = int(200 + 30 * t)
        elif cy < HORIZON + (H - HORIZON) * 0.3:
            # Mountains
            t = (cy - HORIZON) / ((H - HORIZON) * 0.3)
            r = int(60 + 40 * t)
            g = int(80 + 50 * t)
            b = int(60 + 10 * t)
        elif cy < HORIZON + (H - HORIZON) * 0.7:
            # Green fields
            t = (cy - HORIZON - (H - HORIZON) * 0.3) / ((H - HORIZON) * 0.4)
            r = int(40 + 30 * t)
            g = int(130 - 20 * t)
            b = int(40 + 20 * t)
        else:
            # Foreground dark
            r, g, b = 30, 90, 35

        # Add slight random variation
        r = max(0, min(255, r + random.randint(-10, 10)))
        g = max(0, min(255, g + random.randint(-10, 10)))
        b = max(0, min(255, b + random.randint(-10, 10)))
        return f"#{r:02x}{g:02x}{b:02x}"

    parts = [svg_header(W, H, "Low-Poly Landscape")]
    parts.append('  </defs>\n')
    parts.append('  <rect width="100%" height="100%" fill="#1a1a2e"/>\n')
    parts.append('  <g inkscape:label="Triangles" inkscape:groupmode="layer">\n')

    for tri in triangles:
        a, b, c = tri
        ax, ay = points[a]
        bx, by = points[b]
        cx, cy_pt = points[c]
        centroid_y = (ay + by + cy_pt) / 3
        color = tri_color(centroid_y)
        parts.append(
            f'    <polygon points="{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} {cx:.1f},{cy_pt:.1f}" '
            f'fill="{color}" stroke="{color}" stroke-width="0.5"/>\n'
        )

    parts.append("  </g>\n")
    parts.append(SVG_FOOTER)

    path = os.path.join(OUTPUT_DIR, "inkscape_02_lowpoly.svg")
    with open(path, "w") as f:
        f.write("".join(parts))
    print(f"  Wrote {path}")


# ===== 3. Isometric Icon Set ================================================
def isometric_icons():
    """
    Set of isometric 3D-style icons with consistent design language.
    Demonstrates: isometric projection math, reusable components, design systems.
    """
    print("[3/3] Generating isometric icon set...")

    # Isometric projection helpers
    ISO_ANGLE = math.radians(30)
    COS_A, SIN_A = math.cos(ISO_ANGLE), math.sin(ISO_ANGLE)

    def iso(x, y, z):
        """Convert 3D coords to 2D isometric."""
        px = (x - y) * COS_A
        py = (x + y) * SIN_A - z
        return px, py

    def iso_cube(cx, cy, size, top_color, left_color, right_color):
        """Generate SVG for an isometric cube centered at (cx, cy)."""
        s = size
        # 8 corners of unit cube, projected
        corners_3d = [
            (0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0),  # bottom
            (0, 0, s), (s, 0, s), (s, s, s), (0, s, s),    # top
        ]
        proj = [(cx + iso(x, y, z)[0], cy + iso(x, y, z)[1]) for x, y, z in corners_3d]

        def poly(indices, color):
            pts = " ".join(f"{proj[i][0]:.1f},{proj[i][1]:.1f}" for i in indices)
            return f'<polygon points="{pts}" fill="{color}" stroke="#2c3e50" stroke-width="1"/>'

        return "\n".join([
            poly([0, 1, 5, 4], right_color),  # right face
            poly([0, 3, 7, 4], left_color),    # left face
            poly([4, 5, 6, 7], top_color),     # top face
        ])

    parts = [svg_header(W, H, "Isometric Icon Set")]
    parts.append('''
    <linearGradient id="grid_bg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#2c3e50"/>
      <stop offset="100%" style="stop-color:#1a252f"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#grid_bg)"/>
  <g inkscape:label="Isometric Icons" inkscape:groupmode="layer">
''')

    # Icon 1: Stack of cubes (database / storage)
    gx, gy = 140, 250
    parts.append(f'    <g inkscape:label="Database Icon" transform="translate({gx},{gy})">\n')
    for z in range(3):
        parts.append("      " + iso_cube(0, 0, 50,
            ["#3498db", "#2ecc71", "#e74c3c"][z],
            ["#2980b9", "#27ae60", "#c0392b"][z],
            ["#21618c", "#1e8449", "#922b21"][z]).replace("\n", "\n      ") + "\n")
        gy_offset = -55 * (z + 1)
        parts.append(f'      <g transform="translate(0,{gy_offset})">\n')
        parts.append("        " + iso_cube(0, 0, 50,
            ["#3498db", "#2ecc71", "#e74c3c"][z],
            ["#2980b9", "#27ae60", "#c0392b"][z],
            ["#21618c", "#1e8449", "#922b21"][z]).replace("\n", "\n        ") + "\n")
        parts.append("      </g>\n")
    parts.append("    </g>\n")

    # Icon 2: Stepped pyramid (hierarchy / layers)
    gx2, gy2 = 380, 300
    parts.append(f'    <g inkscape:label="Pyramid Icon" transform="translate({gx2},{gy2})">\n')
    for level in range(4):
        size = 80 - level * 16
        ox = level * 8
        oy = -level * 22
        parts.append(f'      <g transform="translate({ox},{oy})">\n')
        shade = 140 + level * 30
        parts.append("        " + iso_cube(0, 0, size,
            f"#{shade:02x}{shade+20:02x}{80:02x}",
            f"#{shade-30:02x}{shade-10:02x}{60:02x}",
            f"#{shade-50:02x}{shade-30:02x}{50:02x}"
        ).replace("\n", "\n        ") + "\n")
        parts.append("      </g>\n")
    parts.append("    </g>\n")

    # Icon 3: Grid of small cubes (pixel art / voxel)
    gx3, gy3 = 620, 250
    parts.append(f'    <g inkscape:label="Voxel Grid Icon" transform="translate({gx3},{gy3})">\n')
    random.seed(777)
    colors_top = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6"]
    for ix in range(3):
        for iy in range(3):
            if random.random() < 0.8:
                ox = (ix - iy) * COS_A * 22
                oy = (ix + iy) * SIN_A * 22 - random.randint(0, 1) * 24
                ci = random.randint(0, len(colors_top) - 1)
                parts.append(f'      <g transform="translate({ox:.1f},{oy:.1f})">\n')
                parts.append("        " + iso_cube(0, 0, 20,
                    colors_top[ci], "#555", "#333"
                ).replace("\n", "\n        ") + "\n")
                parts.append("      </g>\n")
    parts.append("    </g>\n")

    # Labels
    labels = [("Storage", 130), ("Hierarchy", 370), ("Voxels", 610)]
    for text, x_pos in labels:
        parts.append(f'    <text x="{x_pos}" y="{H - 40}" fill="#ecf0f1" '
                     f'font-family="sans-serif" font-size="16" text-anchor="middle">{text}</text>\n')

    parts.append("  </g>\n")
    parts.append(SVG_FOOTER)

    path = os.path.join(OUTPUT_DIR, "inkscape_03_isometric.svg")
    with open(path, "w") as f:
        f.write("".join(parts))
    print(f"  Wrote {path}")


# ===== Main =================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("Inkscape SVG Portfolio Generator")
    print("=" * 60)
    spirograph()
    lowpoly_landscape()
    isometric_icons()
    print("\nDone! SVGs in renders/. Export to PNG via:")
    print("  for f in renders/inkscape_*.svg; do inkscape --export-type=png --export-dpi=150 \"$f\"; done")
