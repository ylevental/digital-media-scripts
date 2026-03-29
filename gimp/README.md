# GIMP — Scripted Image Processing Portfolio

Three portfolio pieces generated via Python-Fu scripting.

## Pieces

1. **Procedural Terrain Heightmap** — Multi-octave value noise with elevation-band colorization (deep water → snow)
2. **Glitch Art Composition** — RGB channel displacement, scan-line corruption, and block artifacts
3. **Halftone / Duotone Effect** — CMYK-style dot screening with dual-tone color mapping

## Run

```bash
# Standalone (no GIMP needed — outputs PPM files):
python3 gimp/generate_assets.py

# Convert PPM → PNG (requires ImageMagick):
for f in renders/gimp_*.ppm; do convert "$f" "${f%.ppm}.png"; done

# Inside GIMP (uses native filters for higher quality):
gimp -idf --batch-interpreter=python-fu-eval -b - < gimp/generate_assets.py
```

## Techniques

- Script-Fu / Python-Fu automation
- Procedural noise (value noise, fBm)
- Color space manipulation
- Batch image processing pipeline
- Filter chains (plasma, emboss, gradmap, newsprint)
