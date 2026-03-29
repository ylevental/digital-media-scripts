#!/usr/bin/env python3
"""
Krita Python Portfolio Generator
=================================
Generates three portfolio pieces demonstrating Krita scripting proficiency:
  1. Procedural watercolor wash with wet-edge simulation
  2. Mandala generator with symmetry and brush texture
  3. Comic panel layout with screentone fills

Run inside Krita (Tools > Scripts > Run Script):
    Select this file from the file browser.

Or run standalone to generate PPM files (no Krita needed):
    python3 krita/generate_assets.py

Then import the PPM files into Krita for further editing.
"""

import math, os, struct, random

# Try to import Krita API
try:
    from krita import Krita
    IN_KRITA = True
except ImportError:
    IN_KRITA = False
    print("Not inside Krita — generating standalone PPM files.")

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders")
os.makedirs(OUTPUT_DIR, exist_ok=True)

W, H = 800, 600


def write_ppm(filename, w, h, pixels):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        for r, g, b in pixels:
            f.write(struct.pack("BBB", clamp(r), clamp(g), clamp(b)))
    print(f"  Wrote {path}")
    return path


def clamp(v):
    return max(0, min(255, int(v)))


def blend(bg, fg, alpha):
    """Alpha blend fg over bg."""
    return tuple(int(bg[i] * (1 - alpha) + fg[i] * alpha) for i in range(3))


# ===== 1. Watercolor Wash Simulation ========================================
def watercolor_wash():
    """
    Simulates wet-on-wet watercolor with pigment diffusion and granulation.
    Demonstrates: procedural brush simulation, color blending, texture.
    """
    print("[1/3] Generating watercolor wash simulation...")
    random.seed(42)

    # Paper texture (slight noise)
    paper = []
    for y in range(H):
        for x in range(W):
            noise = random.gauss(0, 3)
            paper.append((245 + noise, 240 + noise, 230 + noise))

    canvas = list(paper)

    # Watercolor palette
    palette = [
        (40, 80, 140),    # ultramarine
        (180, 50, 30),    # burnt sienna
        (30, 120, 60),    # sap green
        (160, 120, 40),   # raw umber
        (60, 40, 100),    # dioxazine violet
    ]

    # Simulate brush strokes as series of wet blobs
    for stroke in range(25):
        color = random.choice(palette)
        # Random curved path
        start_x = random.uniform(50, W - 50)
        start_y = random.uniform(50, H - 50)
        angle = random.uniform(0, 2 * math.pi)
        curve = random.uniform(-0.02, 0.02)
        length = random.randint(80, 300)
        base_radius = random.uniform(15, 45)

        for step in range(length):
            t = step / length
            # Brush position along curved path
            angle += curve + random.gauss(0, 0.01)
            cx = start_x + step * math.cos(angle)
            cy = start_y + step * math.sin(angle)

            if cx < 0 or cx >= W or cy < 0 or cy >= H:
                break

            # Vary radius (pressure simulation)
            pressure = math.sin(t * math.pi)  # lift at start and end
            radius = base_radius * (0.3 + 0.7 * pressure)

            # Wet edge: stronger at edges, lighter in center
            for dy in range(int(-radius - 5), int(radius + 6)):
                for dx in range(int(-radius - 5), int(radius + 6)):
                    px, py = int(cx + dx), int(cy + dy)
                    if 0 <= px < W and 0 <= py < H:
                        dist = math.sqrt(dx*dx + dy*dy)
                        if dist <= radius:
                            # Edge darkening (wet edge effect)
                            edge_factor = dist / radius
                            # Core is lighter, edges accumulate pigment
                            alpha = 0.02 + 0.08 * (edge_factor ** 2)
                            # Granulation: random pigment deposit
                            if random.random() < 0.3:
                                alpha *= 1.5

                            # Slight color variation per stroke point
                            varied = tuple(max(0, min(255,
                                color[i] + random.randint(-15, 15))) for i in range(3))

                            idx = py * W + px
                            canvas[idx] = blend(canvas[idx], varied, min(alpha, 0.3))

    # Cauliflower bloom effects (backruns)
    for _ in range(8):
        bx = random.randint(100, W - 100)
        by = random.randint(100, H - 100)
        bloom_r = random.randint(20, 50)
        bloom_color = random.choice(palette)
        for dy in range(-bloom_r, bloom_r + 1):
            for dx in range(-bloom_r, bloom_r + 1):
                px, py = bx + dx, by + dy
                if 0 <= px < W and 0 <= py < H:
                    dist = math.sqrt(dx*dx + dy*dy)
                    if bloom_r * 0.6 < dist < bloom_r:
                        alpha = 0.15 * (1 - abs(dist - bloom_r * 0.8) / (bloom_r * 0.3))
                        idx = py * W + px
                        canvas[idx] = blend(canvas[idx], bloom_color, max(0, alpha))

    write_ppm("krita_01_watercolor.ppm", W, H, canvas)


# ===== 2. Mandala Generator ================================================
def mandala_generator():
    """
    Procedural mandala with rotational symmetry and layered detail.
    Demonstrates: symmetry tools, procedural pattern generation, layering.
    """
    print("[2/3] Generating symmetry mandala...")
    random.seed(88)

    # Dark background
    canvas = [(20, 15, 30)] * (W * H)
    cx, cy = W // 2, H // 2

    def draw_circle(canvas, ox, oy, r, color, alpha=0.5, thickness=1.5):
        for dy in range(int(-r - 2), int(r + 3)):
            for dx in range(int(-r - 2), int(r + 3)):
                px, py = int(ox + dx), int(oy + dy)
                if 0 <= px < W and 0 <= py < H:
                    dist = abs(math.sqrt(dx*dx + dy*dy) - r)
                    if dist < thickness:
                        a = alpha * (1 - dist / thickness)
                        idx = py * W + px
                        canvas[idx] = blend(canvas[idx], color, a)

    def draw_dot(canvas, ox, oy, r, color, alpha=0.8):
        for dy in range(int(-r - 1), int(r + 2)):
            for dx in range(int(-r - 1), int(r + 2)):
                px, py = int(ox + dx), int(oy + dy)
                if 0 <= px < W and 0 <= py < H:
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist <= r:
                        a = alpha * (1 - (dist / r) ** 2)
                        idx = py * W + px
                        canvas[idx] = blend(canvas[idx], color, a)

    # Symmetry parameters
    FOLDS = 16
    fold_angle = 2 * math.pi / FOLDS

    # Layer 1: Concentric rings
    ring_colors = [(200, 160, 60), (60, 160, 200), (200, 80, 120), (120, 200, 100)]
    for ri, radius in enumerate([50, 90, 130, 170, 210, 240]):
        color = ring_colors[ri % len(ring_colors)]
        draw_circle(canvas, cx, cy, radius, color, alpha=0.3, thickness=1.0)

    # Layer 2: Petal shapes at each fold
    for fold in range(FOLDS):
        base_angle = fold * fold_angle

        # Outer petals
        for r in range(80, 230, 35):
            angle = base_angle + 0.1 * math.sin(r * 0.05)
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            dot_r = 3 + 4 * math.sin(r * 0.03)
            hue_shift = (fold * 20 + r) % 360
            # HSV-ish color
            cr = int(128 + 127 * math.sin(math.radians(hue_shift)))
            cg = int(128 + 127 * math.sin(math.radians(hue_shift + 120)))
            cb = int(128 + 127 * math.sin(math.radians(hue_shift + 240)))
            draw_dot(canvas, px, py, dot_r, (cr, cg, cb), alpha=0.7)

        # Connecting arcs (small circles between main dots)
        for r in range(95, 230, 35):
            angle = base_angle + fold_angle / 2
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            draw_dot(canvas, px, py, 2, (220, 200, 160), alpha=0.4)

    # Center ornament
    draw_dot(canvas, cx, cy, 20, (240, 200, 80), alpha=0.9)
    draw_circle(canvas, cx, cy, 25, (255, 220, 100), alpha=0.6, thickness=2)
    for i in range(FOLDS):
        angle = i * fold_angle
        for r in [10, 15, 20]:
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            draw_dot(canvas, px, py, 1.5, (255, 240, 200), alpha=0.8)

    write_ppm("krita_02_mandala.ppm", W, H, canvas)


# ===== 3. Comic Panel Layout with Screentone ================================
def comic_panels():
    """
    Auto-generated comic page layout with screentone/halftone fills.
    Demonstrates: layout algorithms, pattern fills, panel composition.
    """
    print("[3/3] Generating comic panel layout...")
    random.seed(55)

    canvas = [(255, 255, 255)] * (W * H)
    MARGIN = 20
    GUTTER = 10
    BORDER = 3

    def fill_rect(canvas, x1, y1, x2, y2, color):
        for y in range(max(0, int(y1)), min(H, int(y2))):
            for x in range(max(0, int(x1)), min(W, int(x2))):
                canvas[y * W + x] = color

    def draw_rect_border(canvas, x1, y1, x2, y2, color, width):
        for y in range(max(0, int(y1)), min(H, int(y2))):
            for x in range(max(0, int(x1)), min(W, int(x2))):
                if (x < x1 + width or x >= x2 - width or
                    y < y1 + width or y >= y2 - width):
                    canvas[y * W + x] = color

    def screentone(canvas, x1, y1, x2, y2, dot_spacing, dot_size, color):
        """Apply dot-matrix screentone pattern."""
        for y in range(max(0, int(y1)), min(H, int(y2))):
            for x in range(max(0, int(x1)), min(W, int(x2))):
                gx = (x - x1) % dot_spacing - dot_spacing / 2
                gy = (y - y1) % dot_spacing - dot_spacing / 2
                dist = math.sqrt(gx*gx + gy*gy)
                if dist < dot_size:
                    alpha = 0.6 * (1 - dist / dot_size)
                    canvas[y * W + x] = blend(canvas[y * W + x], color, alpha)

    def hatching(canvas, x1, y1, x2, y2, spacing, angle, color):
        """Diagonal line hatching."""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        for y in range(max(0, int(y1)), min(H, int(y2))):
            for x in range(max(0, int(x1)), min(W, int(x2))):
                proj = (x * cos_a + y * sin_a) % spacing
                if proj < 1.5:
                    canvas[y * W + x] = blend(canvas[y * W + x], color, 0.5)

    # Generate panel layout (3 rows with varying columns)
    panels = []
    row_heights = [0.35, 0.30, 0.35]
    row_configs = [
        [0.6, 0.4],       # row 1: wide + narrow
        [0.33, 0.33, 0.34], # row 2: three equal
        [0.4, 0.6],       # row 3: narrow + wide
    ]

    usable_w = W - 2 * MARGIN
    usable_h = H - 2 * MARGIN - (len(row_heights) - 1) * GUTTER
    y_offset = MARGIN

    for row_idx, (row_h_frac, col_fracs) in enumerate(zip(row_heights, row_configs)):
        row_h = usable_h * row_h_frac
        x_offset = MARGIN
        row_usable_w = usable_w - (len(col_fracs) - 1) * GUTTER

        for col_idx, col_frac in enumerate(col_fracs):
            col_w = row_usable_w * col_frac
            panels.append((x_offset, y_offset, x_offset + col_w, y_offset + row_h))
            x_offset += col_w + GUTTER
        y_offset += row_h + GUTTER

    # Fill panels with various tones and effects
    fills = [
        ("screentone", (0, 0, 0), 8, 2),
        ("hatching", (0, 0, 0), 6, 0.5),
        ("screentone", (0, 0, 0), 5, 1.5),
        ("solid_gradient", None, None, None),
        ("screentone", (0, 0, 0), 10, 3),
        ("hatching", (0, 0, 0), 4, -0.7),
        ("screentone", (0, 0, 0), 6, 2),
    ]

    for i, (x1, y1, x2, y2) in enumerate(panels):
        # White fill base
        fill_rect(canvas, x1, y1, x2, y2, (255, 255, 255))

        fill_type = fills[i % len(fills)]
        if fill_type[0] == "screentone":
            # Add some light gray shapes first
            mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
            panel_w, panel_h = x2 - x1, y2 - y1
            # Dark region (simulating a shadow/figure)
            shadow_x1 = mid_x - panel_w * 0.3
            shadow_y1 = mid_y - panel_h * 0.2
            shadow_x2 = mid_x + panel_w * 0.2
            shadow_y2 = y2
            fill_rect(canvas, shadow_x1, shadow_y1, shadow_x2, shadow_y2, (230, 230, 230))
            screentone(canvas, shadow_x1, shadow_y1, shadow_x2, shadow_y2,
                       fill_type[2], fill_type[3], fill_type[1])
        elif fill_type[0] == "hatching":
            hatch_x1 = x1 + (x2 - x1) * 0.1
            hatch_y1 = y1 + (y2 - y1) * 0.3
            hatching(canvas, hatch_x1, hatch_y1, x2, y2,
                     fill_type[2], fill_type[3], fill_type[1])
        elif fill_type[0] == "solid_gradient":
            for y in range(int(y1), int(y2)):
                t = (y - y1) / (y2 - y1)
                gray = int(255 - 60 * t)
                for x in range(int(x1), int(x2)):
                    canvas[y * W + x] = (gray, gray, gray)

        # Panel border
        draw_rect_border(canvas, x1, y1, x2, y2, (0, 0, 0), BORDER)

    write_ppm("krita_03_comic_panels.ppm", W, H, canvas)


# ===== Krita-native versions =================================================
def krita_watercolor():
    """Use Krita API for watercolor effect with real brush presets."""
    app = Krita.instance()
    doc = app.createDocument(W, H, "Watercolor", "RGBA", "U8", "", 150.0)
    app.activeWindow().addView(doc)

    root = doc.rootNode()
    layer = doc.createNode("wash", "paintlayer")
    root.addChildNode(layer, None)

    # Use a watercolor brush preset if available
    presets = app.resources("preset")
    brush_name = "a) Wet Bristles" if "a) Wet Bristles" in presets else list(presets.keys())[0]

    # Would use doc.setActiveNode + scripted strokes here
    # For now, save template
    out = os.path.join(OUTPUT_DIR, "krita_01_watercolor.kra")
    doc.saveAs(out)
    print(f"  Wrote {out}")


# ===== Main =================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("Krita Portfolio Asset Generator")
    print("=" * 60)

    if IN_KRITA:
        krita_watercolor()
    else:
        watercolor_wash()
        mandala_generator()
        comic_panels()
        print("\nDone! PPM files in renders/. Convert to PNG:")
        print("  for f in renders/krita_*.ppm; do convert \"$f\" \"${f%.ppm}.png\"; done")
        print("Or import into Krita for further editing.")
