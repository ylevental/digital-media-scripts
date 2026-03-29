# 2D & 3D Digital Media Portfolio

Scripted portfolio demonstrating proficiency in open-source creative tools: **GIMP**, **Inkscape**, **Krita**, **Blender**, and **Godot**.

Each subdirectory contains Python/GDScript automation that programmatically generates digital assets, showcasing both tool mastery and scripting fluency.

## Quick Start

```bash
# Clone the repo
git clone https://github.com/ylevental/digital-media-portfolio.git
cd digital-media-portfolio

# Run any individual tool script (see per-tool READMEs for details)
# GIMP:     gimp -idf --batch-interpreter=python-fu-eval -b - < gimp/generate_assets.py
# Inkscape: python3 inkscape/generate_assets.py && inkscape --export-type=png inkscape/output/*.svg
# Krita:    krita --canvasonly --nosplash krita/generate_assets.py  (or run standalone)
# Blender:  blender --background --python blender/generate_assets.py
# Godot:    See https://github.com/ylevental/godot-portfolio
```

## Portfolio Structure

| Tool | Script | Output | Techniques Demonstrated |
|------|--------|--------|------------------------|
| **GIMP** | `gimp/generate_assets.py` | Layered compositions, batch effects | Script-Fu/Python-Fu, filters, layer modes, batch processing |
| **Inkscape** | `inkscape/generate_assets.py` | Parametric SVG artwork | SVG DOM manipulation, path generation, parametric design |
| **Krita** | `krita/generate_assets.py` | Procedural brush paintings | Krita Python API, brush presets, procedural generation |
| **Blender** | `blender/generate_assets.py` | 3D rendered scenes | Modeling, materials, lighting, compositing, Python API |
| **Godot** | [ylevental/godot-portfolio](https://github.com/ylevental/godot-portfolio) | Playable game demos | GDScript, scene tree, physics, particles, UI |

## Output Gallery

### GIMP — Scripted Image Processing

| Procedural Terrain Heightmap | Glitch Art (Channel Displacement) | Halftone / Duotone |
|:---:|:---:|:---:|
| ![Terrain](renders/gimp_01_terrain_heightmap.png) | ![Glitch](renders/gimp_02_glitch_art.png) | ![Halftone](renders/gimp_03_halftone_duotone.png) |
| Multi-octave value noise with elevation-band colorization | RGB channel displacement, scan-line corruption | CMYK-style dot screening with dual-tone mapping |

### Inkscape — Parametric SVG Generation

| Spirograph / Guilloche | Low-Poly Landscape | Isometric Icon Set |
|:---:|:---:|:---:|
| ![Spirograph](renders/inkscape_01_spirograph.svg) | ![LowPoly](renders/inkscape_02_lowpoly.svg) | ![Isometric](renders/inkscape_03_isometric.svg) |
| Multi-layer hypotrochoid curves | Grid-based triangulation with elevation coloring | Isometric projection with consistent design language |

### Krita — Procedural Digital Painting

| Watercolor Wash Simulation | Symmetry Mandala | Comic Panel Layout |
|:---:|:---:|:---:|
| ![Watercolor](renders/krita_01_watercolor.png) | ![Mandala](renders/krita_02_mandala.png) | ![Comic](renders/krita_03_comic_panels.png) |
| Wet-on-wet brush strokes with pigment diffusion | 16-fold rotational symmetry with HSV color cycling | Auto-generated page with screentone and hatching fills |

### Blender — Scripted 3D Scenes

| Low-Poly Island | Abstract Sculpture | Crystal Growth |
|:---:|:---:|:---:|
| ![Island](renders/blender_01_island.png) | ![Sculpture](renders/blender_02_sculpture.png) | ![Crystals](renders/blender_03_crystals.png) |
| Displaced icosphere, procedural trees, sunset lighting | Boolean operations, metallic BSDF, studio lighting | Hex-prism meshes from code, emissive translucent materials |

> **Note:** Blender renders are not pre-built — run `blender --background --python blender/generate_assets.py` to generate them.

### Godot — Game Development

See the dedicated Godot portfolio repo: **[ylevental/godot-portfolio](https://github.com/ylevental/godot-portfolio)**

## Author

**Yuval Levental**
M.S. Imaging Science, RIT | B.S. Electrical Engineering, Michigan State
