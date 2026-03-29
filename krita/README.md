# Krita — Procedural Digital Painting

Three portfolio pieces demonstrating Krita Python scripting and digital painting techniques.

## Pieces

1. **Watercolor Wash Simulation** — Wet-on-wet brush strokes with pigment diffusion, granulation, and cauliflower blooms
2. **Symmetry Mandala** — 16-fold rotational symmetry with layered dot patterns and HSV color cycling
3. **Comic Panel Layout** — Auto-generated manga-style page with screentone fills, hatching, and gutter spacing

## Run

```bash
# Standalone (outputs PPM files):
python3 krita/generate_assets.py

# Convert PPM → PNG:
for f in renders/krita_*.ppm; do convert "$f" "${f%.ppm}.png"; done

# Inside Krita (Tools > Scripts > Run Script):
# Select krita/generate_assets.py — uses Krita's real brush engine.
```

## Techniques

- Brush physics simulation (pressure, flow, wet edges)
- Radial symmetry and rotational pattern generation
- Screentone / halftone pattern algorithms
- Comic panel layout composition
- Krita Python API (brush presets, layers, blend modes)
