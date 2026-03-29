# Blender — Scripted 3D Scene Generation

Three rendered scenes generated entirely via Blender Python API.

## Scenes

1. **Low-Poly Island** — Displaced icosphere terrain, procedural palm trees, ocean with wave vertices, sunset lighting
2. **Abstract Sculpture** — Boolean operations on torus/cylinder/sphere, metallic Principled BSDF materials, three-point studio lighting
3. **Crystal Growth** — Hexagonal prism meshes generated from code, emissive translucent materials, volumetric atmosphere

## Run

```bash
# Headless render (no GUI):
blender --background --python blender/generate_assets.py

# Interactive (opens Blender, runs script, keeps scene):
blender --python blender/generate_assets.py

# Renders output to renders/ at 1280x720, Cycles engine.
```

## Techniques

- `bpy.data.meshes.from_pydata()` — mesh generation from vertex/face lists
- Principled BSDF materials (metallic, emissive, translucent, IOR)
- Boolean modifiers (`DIFFERENCE`) and Simple Deform (`TWIST`)
- Vertex displacement for terrain and ocean waves
- Three-point area lighting for studio setup
- Headless Cycles rendering with denoising
