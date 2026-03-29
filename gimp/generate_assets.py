#!/usr/bin/env python
"""
GIMP Python-Fu Portfolio Script
================================
Generates three portfolio pieces demonstrating GIMP scripting proficiency:
  1. Procedural terrain heightmap with colorized elevation bands
  2. Glitch art composition using channel manipulation and displacement
  3. Batch halftone/duotone effect pipeline

Run with:
    gimp -idf --batch-interpreter=python-fu-eval -b - < gimp/generate_assets.py

Or from GIMP console (Filters > Python-Fu > Console):
    exec(open('/path/to/generate_assets.py').read())
"""

import os, math, struct

# ---------------------------------------------------------------------------
# If running inside GIMP, gimpfu is available; otherwise generate standalone
# PNM files that prove the algorithmic work (importable into GIMP later).
# ---------------------------------------------------------------------------
try:
    from gimpfu import *
    import gimp
    IN_GIMP = True
except ImportError:
    IN_GIMP = False
    print("Not running inside GIMP — generating standalone PNM output files.")
    print("To run inside GIMP:  gimp -idf --batch-interpreter=python-fu-eval -b - < generate_assets.py")

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders")
os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTH, HEIGHT = 800, 600


# ===== Utility: write a PPM (P6) image from pixel data =====================
def write_ppm(filename, w, h, pixels):
    """Write raw RGB pixels (list of (r,g,b) tuples) to a PPM file."""
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        for r, g, b in pixels:
            f.write(struct.pack("BBB", max(0, min(255, r)),
                                       max(0, min(255, g)),
                                       max(0, min(255, b))))
    print(f"  Wrote {path}")
    return path


# ===== 1. Procedural Terrain Heightmap ======================================
def terrain_heightmap():
    """
    Multi-octave Perlin-style noise heightmap with elevation-band colorization.
    Demonstrates: procedural generation, color mapping, noise algorithms.
    """
    print("[1/3] Generating procedural terrain heightmap...")
    import random
    random.seed(42)

    # Simple value noise with interpolation
    GRID = 8
    grid_vals = [[random.random() for _ in range(GRID + 1)] for _ in range(GRID + 1)]

    def lerp(a, b, t):
        t = t * t * (3 - 2 * t)  # smoothstep
        return a + (b - a) * t

    def noise2d(x, y):
        ix, iy = int(x) % GRID, int(y) % GRID
        fx, fy = x - int(x), y - int(y)
        v00 = grid_vals[iy][ix]
        v10 = grid_vals[iy][(ix + 1) % (GRID + 1)]
        v01 = grid_vals[(iy + 1) % (GRID + 1)][ix]
        v11 = grid_vals[(iy + 1) % (GRID + 1)][(ix + 1) % (GRID + 1)]
        return lerp(lerp(v00, v10, fx), lerp(v01, v11, fx), fy)

    def fbm(x, y, octaves=6):
        val, amp, freq = 0.0, 1.0, 1.0
        for _ in range(octaves):
            val += amp * noise2d(x * freq, y * freq)
            amp *= 0.5
            freq *= 2.0
        return val

    # Elevation color bands: deep water -> shallow -> sand -> grass -> rock -> snow
    COLOR_BANDS = [
        (0.00, (20, 40, 100)),    # deep water
        (0.30, (30, 80, 160)),    # shallow water
        (0.40, (60, 140, 200)),   # coast
        (0.45, (210, 190, 130)),  # sand
        (0.55, (40, 140, 40)),    # lowland grass
        (0.70, (30, 100, 30)),    # highland grass
        (0.82, (120, 100, 80)),   # rock
        (0.90, (180, 170, 160)),  # high rock
        (1.00, (240, 240, 250)),  # snow
    ]

    def colorize(h):
        h = max(0.0, min(1.0, h))
        for i in range(1, len(COLOR_BANDS)):
            if h <= COLOR_BANDS[i][0]:
                t = (h - COLOR_BANDS[i-1][0]) / (COLOR_BANDS[i][0] - COLOR_BANDS[i-1][0])
                c0, c1 = COLOR_BANDS[i-1][1], COLOR_BANDS[i][1]
                return tuple(int(c0[j] + (c1[j] - c0[j]) * t) for j in range(3))
        return COLOR_BANDS[-1][1]

    pixels = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            h = fbm(x / WIDTH * GRID, y / HEIGHT * GRID) / 2.2
            pixels.append(colorize(h))

    write_ppm("gimp_01_terrain_heightmap.ppm", WIDTH, HEIGHT, pixels)


# ===== 2. Glitch Art via Channel Displacement ===============================
def glitch_art():
    """
    Simulates RGB channel displacement + scan-line corruption.
    Demonstrates: channel manipulation, displacement mapping, noise injection.
    """
    print("[2/3] Generating glitch art composition...")
    import random
    random.seed(99)

    # Start with a gradient + geometric pattern base
    base = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            # Diagonal gradient base
            r = int(128 + 127 * math.sin(x * 0.02 + y * 0.01))
            g = int(128 + 127 * math.sin(x * 0.015 - y * 0.02 + 1.5))
            b = int(128 + 127 * math.cos(x * 0.01 + y * 0.025 + 3.0))
            # Concentric rings
            cx, cy = WIDTH // 2, HEIGHT // 2
            dist = math.sqrt((x - cx)**2 + (y - cy)**2)
            ring = int(80 * math.sin(dist * 0.05))
            base.append((r + ring, g, b + ring))

    # Channel displacement: shift R channel right, B channel left
    result = [None] * (WIDTH * HEIGHT)
    for y in range(HEIGHT):
        # Random per-scanline displacement for glitch bands
        if random.random() < 0.15:
            shift_r = random.randint(10, 60)
            shift_b = random.randint(-50, -5)
        else:
            shift_r = 3
            shift_b = -3

        for x in range(WIDTH):
            idx = y * WIDTH + x
            r_idx = y * WIDTH + max(0, min(WIDTH - 1, x + shift_r))
            b_idx = y * WIDTH + max(0, min(WIDTH - 1, x + shift_b))

            r = base[r_idx][0]
            g = base[idx][1]
            b = base[b_idx][2]

            # Scan-line darkening on even lines
            if y % 3 == 0:
                r, g, b = int(r * 0.7), int(g * 0.7), int(b * 0.7)

            # Random block corruption
            if random.random() < 0.002:
                block_w = random.randint(20, 80)
                # Just add noise for this pixel
                r = random.randint(0, 255)
                g = random.randint(200, 255)
                b = random.randint(0, 100)

            result[idx] = (r, g, b)

    write_ppm("gimp_02_glitch_art.ppm", WIDTH, HEIGHT, result)


# ===== 3. Halftone / Duotone Effect ========================================
def halftone_duotone():
    """
    Converts a procedural image to a CMYK-style halftone pattern.
    Demonstrates: color space conversion, screening algorithms, print simulation.
    """
    print("[3/3] Generating halftone/duotone effect...")
    import random
    random.seed(7)

    DOT_SPACING = 6
    # Duotone palette: deep navy + warm gold
    COLOR_DARK = (15, 25, 60)
    COLOR_LIGHT = (240, 200, 80)

    # Generate source image: portrait-like oval gradient with texture
    source_lum = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            cx, cy = WIDTH * 0.5, HEIGHT * 0.45
            dx, dy = (x - cx) / (WIDTH * 0.3), (y - cy) / (HEIGHT * 0.4)
            ellipse = dx*dx + dy*dy
            lum = max(0.0, 1.0 - ellipse)
            # Add some texture
            tex = 0.1 * math.sin(x * 0.1) * math.cos(y * 0.15)
            lum = max(0.0, min(1.0, lum + tex))
            source_lum.append(lum)

    # Halftone: vary dot size based on luminance
    pixels = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            lum = source_lum[y * WIDTH + x]

            # Distance to nearest halftone grid center
            gx = (x % DOT_SPACING) - DOT_SPACING / 2
            gy = (y % DOT_SPACING) - DOT_SPACING / 2
            dist = math.sqrt(gx*gx + gy*gy)

            # Dot radius proportional to luminance
            max_radius = DOT_SPACING * 0.55
            dot_radius = lum * max_radius

            if dist < dot_radius:
                # Inside dot — light color
                t = dist / max(dot_radius, 0.001)
                pixels.append(tuple(
                    int(COLOR_LIGHT[c] * (1 - 0.3 * t) + COLOR_DARK[c] * 0.3 * t)
                    for c in range(3)
                ))
            else:
                pixels.append(COLOR_DARK)

    write_ppm("gimp_03_halftone_duotone.ppm", WIDTH, HEIGHT, pixels)


# ===== GIMP-native versions (run when inside GIMP) ==========================
def gimp_terrain():
    """GIMP-native terrain using built-in plasma + gradient map."""
    img = gimp.Image(WIDTH, HEIGHT, RGB)
    layer = gimp.Layer(img, "terrain", WIDTH, HEIGHT, RGB_IMAGE, 100, LAYER_MODE_NORMAL)
    img.add_layer(layer, 0)

    # Plasma noise base
    pdb.gimp_image_set_active_layer(img, layer)
    pdb.plug_in_plasma(img, layer, 42, 1.5)

    # Apply gradient map for elevation coloring
    pdb.gimp_context_set_gradient("Horizon 1")
    pdb.plug_in_gradmap(img, layer)

    # Bump map for 3D relief feel
    bump = layer.copy()
    img.add_layer(bump, -1)
    pdb.gimp_layer_set_mode(bump, LAYER_MODE_MULTIPLY)
    pdb.gimp_layer_set_opacity(bump, 50)
    pdb.plug_in_emboss(img, bump, 315, 45, 3, True)

    img.flatten()
    out = os.path.join(OUTPUT_DIR, "gimp_01_terrain_heightmap.png")
    pdb.file_png_save(img, img.active_layer, out, out, 0, 9, 1, 1, 1, 1, 1)
    gimp.delete(img)
    print(f"  Wrote {out}")


def gimp_glitch():
    """GIMP-native glitch art using channel offsets and noise."""
    img = gimp.Image(WIDTH, HEIGHT, RGB)
    layer = gimp.Layer(img, "base", WIDTH, HEIGHT, RGB_IMAGE, 100, LAYER_MODE_NORMAL)
    img.add_layer(layer, 0)

    # Checkerboard base
    pdb.gimp_context_set_foreground((120, 40, 160))
    pdb.gimp_context_set_background((20, 200, 180))
    pdb.plug_in_checkerboard(img, layer, 0, 40)

    # Decompose to RGB channels, offset R and B
    r, g, b = pdb.plug_in_decompose(img, layer, "Red", True), \
              pdb.plug_in_decompose(img, layer, "Green", True), \
              pdb.plug_in_decompose(img, layer, "Blue", True)

    pdb.gimp_layer_resize(r[0].active_layer, WIDTH + 40, HEIGHT, 40, 0)
    pdb.gimp_layer_flatten(r[0])
    pdb.gimp_layer_resize(b[0].active_layer, WIDTH + 30, HEIGHT, -30, 0)
    pdb.gimp_layer_flatten(b[0])

    composed = pdb.plug_in_compose(r[0], r[0].active_layer,
                                    g[0].active_layer, b[0].active_layer,
                                    None, "RGB")

    # Add scan lines
    scan = gimp.Layer(composed, "scanlines", WIDTH, HEIGHT, RGBA_IMAGE, 40, LAYER_MODE_MULTIPLY)
    composed.add_layer(scan, -1)
    pdb.gimp_context_set_pattern("Stripes")
    pdb.gimp_edit_fill(scan, FILL_PATTERN)

    composed.flatten()
    out = os.path.join(OUTPUT_DIR, "gimp_02_glitch_art.png")
    pdb.file_png_save(composed, composed.active_layer, out, out, 0, 9, 1, 1, 1, 1, 1)
    # cleanup
    for i in [r[0], g[0], b[0], composed]:
        gimp.delete(i)
    print(f"  Wrote {out}")


def gimp_halftone():
    """GIMP-native halftone using newsprint filter + duotone."""
    img = gimp.Image(WIDTH, HEIGHT, RGB)
    layer = gimp.Layer(img, "base", WIDTH, HEIGHT, RGB_IMAGE, 100, LAYER_MODE_NORMAL)
    img.add_layer(layer, 0)

    # Soft radial gradient as source
    pdb.gimp_context_set_foreground((255, 255, 255))
    pdb.gimp_context_set_background((0, 0, 0))
    pdb.gimp_edit_blend(layer, BLEND_FG_BG_RGB, LAYER_MODE_NORMAL,
                         GRADIENT_RADIAL, 100, 0, REPEAT_NONE, False, False, 0, 0,
                         True, WIDTH//2, HEIGHT//2, WIDTH*0.8, HEIGHT*0.8)

    # Desaturate and apply newsprint
    pdb.gimp_drawable_desaturate(layer, DESATURATE_LUMINOSITY)
    pdb.plug_in_newsprint(img, layer, 5, 0, 0, 45.0, 2, 45.0, 2, 75.0, 2, 105.0, 2, 15.0)

    # Duotone via gradient map
    pdb.gimp_context_set_foreground((15, 25, 60))
    pdb.gimp_context_set_background((240, 200, 80))
    pdb.gimp_image_set_active_layer(img, img.active_layer)
    pdb.plug_in_gradmap(img, img.active_layer)

    img.flatten()
    out = os.path.join(OUTPUT_DIR, "gimp_03_halftone_duotone.png")
    pdb.file_png_save(img, img.active_layer, out, out, 0, 9, 1, 1, 1, 1, 1)
    gimp.delete(img)
    print(f"  Wrote {out}")


# ===== Main =================================================================
if __name__ == "__main__" or not IN_GIMP:
    print("=" * 60)
    print("GIMP Portfolio Asset Generator")
    print("=" * 60)

    if IN_GIMP:
        gimp_terrain()
        gimp_glitch()
        gimp_halftone()
        pdb.gimp_quit(0)
    else:
        terrain_heightmap()
        glitch_art()
        halftone_duotone()
        print("\nDone! PPM files in renders/. Convert to PNG with:")
        print("  for f in renders/gimp_*.ppm; do convert \"$f\" \"${f%.ppm}.png\"; done")
        print("Or import into GIMP for further editing.")
