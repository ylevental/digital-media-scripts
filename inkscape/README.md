# Inkscape — Parametric SVG Generation

Three vector artworks generated programmatically as SVG, editable in Inkscape.

## Pieces

1. **Spirograph / Guilloche** — Multi-layer hypotrochoid curves inspired by banknote security patterns
2. **Low-Poly Landscape** — Grid-based triangulation with elevation-band coloring
3. **Isometric Icon Set** — 3D-projected cube compositions with consistent design language

## Run

```bash
# Generate SVGs (no Inkscape needed):
python3 inkscape/generate_assets.py

# Export to PNG via Inkscape CLI:
for f in renders/inkscape_*.svg; do
  inkscape --export-type=png --export-dpi=150 "$f"
done

# Or open any SVG in Inkscape for interactive editing.
```

## Techniques

- SVG DOM construction with proper namespacing
- Parametric curve generation (hypotrochoids)
- Triangulation algorithms for generative art
- Isometric projection mathematics
- Inkscape layer grouping (`inkscape:groupmode`)
