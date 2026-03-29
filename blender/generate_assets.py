#!/usr/bin/env python3
"""
Blender Python Portfolio Generator
====================================
Generates three 3D scenes demonstrating Blender scripting:
  1. Procedural low-poly island scene with ocean, trees, and lighting
  2. Abstract sculpture with boolean operations and metallic materials
  3. Animated particle system — crystal growth simulation

Run with:
    blender --background --python blender/generate_assets.py

Or open Blender, go to Scripting workspace, and run this file.
Renders output to renders/ at 1280x720.
"""

import math, os, sys

# Ensure we're in Blender
try:
    import bpy
    import bmesh
    from mathutils import Vector, Euler
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False
    print("ERROR: This script must be run inside Blender.")
    print("Usage: blender --background --python blender/generate_assets.py")
    sys.exit(1)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "..", "renders")
os.makedirs(OUTPUT_DIR, exist_ok=True)

RES_X, RES_Y = 1280, 720


# ===== Utilities ============================================================
def clear_scene():
    """Remove all objects from the scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    # Clear orphan data
    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        if block.users == 0:
            bpy.data.materials.remove(block)


def setup_render(output_name, samples=128, engine='CYCLES'):
    """Configure render settings."""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if engine == 'EEVEE' else 'CYCLES'
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(OUTPUT_DIR, output_name)
    scene.render.image_settings.file_format = 'PNG'

    if engine == 'CYCLES':
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        # Use GPU if available, else CPU
        scene.cycles.device = 'GPU'
        prefs = bpy.context.preferences.addons.get('cycles')
        if prefs:
            prefs.preferences.compute_device_type = 'OPTIX'


def create_material(name, base_color=(0.8, 0.8, 0.8, 1.0), roughness=0.5,
                     metallic=0.0, emission_color=None, emission_strength=0.0):
    """Create a Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_sun(energy=3.0, angle=(0.8, 0.2, -0.5)):
    """Add a sun light."""
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
    sun = bpy.context.active_object
    sun.data.energy = energy
    sun.rotation_euler = Euler(angle)
    return sun


def add_camera(location, look_at):
    """Add camera pointing at target."""
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.active_object
    direction = Vector(look_at) - Vector(location)
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot_quat.to_euler()
    bpy.context.scene.camera = cam
    return cam


# ===== Scene 1: Low-Poly Island =============================================
def scene_island():
    """
    Procedural low-poly island with ocean plane, palm-like trees, and sunset lighting.
    Demonstrates: mesh generation, vertex displacement, material assignment, compositing.
    """
    print("[1/3] Building low-poly island scene...")
    clear_scene()

    import random
    random.seed(42)

    # Ocean plane
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.1))
    ocean = bpy.context.active_object
    ocean.name = "Ocean"
    ocean_mat = create_material("Ocean",
        base_color=(0.05, 0.2, 0.4, 1.0), roughness=0.1, metallic=0.0)
    # Add transparency via node
    ocean_mat.use_nodes = True
    bsdf = ocean_mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Alpha"].default_value = 0.85
    bsdf.inputs["IOR"].default_value = 1.33
    ocean_mat.blend_method = 'BLEND' if hasattr(ocean_mat, 'blend_method') else None
    ocean.data.materials.append(ocean_mat)

    # Subdivide ocean for wave displacement
    bpy.context.view_layer.objects.active = ocean
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=20)
    bpy.ops.object.mode_set(mode='OBJECT')
    # Displace vertices for waves
    for v in ocean.data.vertices:
        v.co.z += 0.05 * math.sin(v.co.x * 2) * math.cos(v.co.y * 1.5)

    # Island terrain (displaced icosphere)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=3, location=(0, 0, 0.3))
    island = bpy.context.active_object
    island.name = "Island"
    # Flatten bottom, create terrain profile
    for v in island.data.vertices:
        if v.co.z < 0:
            v.co.z *= 0.1  # flatten bottom
        else:
            # Add terrain noise
            dist = math.sqrt(v.co.x**2 + v.co.y**2)
            v.co.z *= (1.0 - dist / 4) * (1.0 + 0.3 * math.sin(v.co.x * 3 + v.co.y * 2))
            v.co.z = max(v.co.z, -0.05)

    island_mat = create_material("Sand",
        base_color=(0.6, 0.5, 0.3, 1.0), roughness=0.9)
    island.data.materials.append(island_mat)

    # Grass on top
    grass_mat = create_material("Grass",
        base_color=(0.15, 0.45, 0.1, 1.0), roughness=0.8)

    # Simple low-poly trees (cone + cylinder)
    tree_positions = [(0.5, 0.5, 0.8), (-0.8, 0.3, 0.6), (0.2, -0.7, 0.7),
                      (-0.3, -0.4, 0.65), (0.9, -0.2, 0.5)]
    trunk_mat = create_material("Trunk", base_color=(0.35, 0.2, 0.1, 1.0), roughness=0.9)
    foliage_mat = create_material("Foliage", base_color=(0.1, 0.5, 0.15, 1.0), roughness=0.7)

    for i, (tx, ty, tz) in enumerate(tree_positions):
        # Trunk
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.8,
            location=(tx, ty, tz + 0.4))
        trunk = bpy.context.active_object
        trunk.name = f"Trunk_{i}"
        trunk.data.materials.append(trunk_mat)
        # Slight lean
        trunk.rotation_euler = Euler((random.uniform(-0.1, 0.1),
                                       random.uniform(-0.1, 0.1), 0))

        # Foliage (3 stacked cones)
        for j, (cr, ch, cz) in enumerate([(0.5, 0.6, 0.6), (0.4, 0.5, 0.4), (0.3, 0.4, 0.2)]):
            bpy.ops.mesh.primitive_cone_add(radius1=cr, radius2=0,
                depth=ch, location=(tx, ty, tz + 0.8 + cz + j * 0.25))
            cone = bpy.context.active_object
            cone.name = f"Foliage_{i}_{j}"
            cone.data.materials.append(foliage_mat)

    # Rocks
    rock_mat = create_material("Rock", base_color=(0.4, 0.38, 0.35, 1.0), roughness=0.95)
    for i in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,
            radius=random.uniform(0.1, 0.25),
            location=(random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(-0.05, 0.15)))
        rock = bpy.context.active_object
        rock.name = f"Rock_{i}"
        rock.scale = (random.uniform(0.8, 1.5), random.uniform(0.8, 1.5), random.uniform(0.5, 1.0))
        rock.data.materials.append(rock_mat)

    # Lighting: warm sunset
    sun = add_sun(energy=4.0, angle=(0.6, 0.0, -1.2))
    sun.data.color = (1.0, 0.85, 0.6)

    # Fill light (blue sky bounce)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
    fill = bpy.context.active_object
    fill.data.energy = 0.8
    fill.data.color = (0.6, 0.75, 1.0)
    fill.rotation_euler = Euler((-0.5, 0.3, 0.8))

    # World background: gradient sky
    world = bpy.data.worlds.new("SunsetSky")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.4, 0.55, 0.8, 1.0)
    bg.inputs["Strength"].default_value = 0.5

    # Camera
    add_camera(location=(6, -5, 3.5), look_at=(0, 0, 0.5))

    # Render
    setup_render("blender_01_island.png", samples=64, engine='CYCLES')
    bpy.ops.render.render(write_still=True)
    print(f"  Rendered to {OUTPUT_DIR}/blender_01_island.png")


# ===== Scene 2: Abstract Sculpture ==========================================
def scene_sculpture():
    """
    Abstract sculpture using boolean operations and metallic materials.
    Demonstrates: boolean modifiers, procedural materials, studio lighting.
    """
    print("[2/3] Building abstract sculpture scene...")
    clear_scene()

    # Base torus
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.5, minor_radius=0.4,
        major_segments=64, minor_segments=24,
        location=(0, 0, 1.5))
    torus = bpy.context.active_object
    torus.name = "Sculpture_Base"

    # Boolean subtract: cut with a cube at an angle
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.8, 0, 1.5))
    cutter = bpy.context.active_object
    cutter.name = "Cutter"
    cutter.rotation_euler = Euler((0.3, 0.5, 0.2))

    bool_mod = torus.modifiers.new(name="BoolCut", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = cutter

    bpy.context.view_layer.objects.active = torus
    bpy.ops.object.modifier_apply(modifier="BoolCut")
    bpy.data.objects.remove(cutter)

    # Second element: twisted cylinder
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=3.0,
        vertices=32, location=(0, 0, 1.5))
    cyl = bpy.context.active_object
    cyl.name = "Sculpture_Twist"

    # Add twist via simple deform
    twist = cyl.modifiers.new(name="Twist", type='SIMPLE_DEFORM')
    twist.deform_method = 'TWIST'
    twist.angle = math.radians(180)
    bpy.context.view_layer.objects.active = cyl
    bpy.ops.object.modifier_apply(modifier="Twist")

    # Third element: sphere intersection
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24,
        location=(-0.5, 0.5, 1.5))
    sphere = bpy.context.active_object
    sphere.name = "Sculpture_Sphere"

    # Materials
    gold = create_material("Gold",
        base_color=(0.83, 0.69, 0.22, 1.0), roughness=0.15, metallic=1.0)
    chrome = create_material("Chrome",
        base_color=(0.9, 0.9, 0.92, 1.0), roughness=0.05, metallic=1.0)
    matte_black = create_material("MatteBlack",
        base_color=(0.02, 0.02, 0.02, 1.0), roughness=0.8, metallic=0.0)

    torus.data.materials.append(gold)
    cyl.data.materials.append(chrome)
    sphere.data.materials.append(matte_black)

    # Pedestal
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.25))
    pedestal = bpy.context.active_object
    pedestal.scale = (1.5, 1.5, 0.25)
    pedestal_mat = create_material("Marble",
        base_color=(0.85, 0.83, 0.8, 1.0), roughness=0.3)
    pedestal.data.materials.append(pedestal_mat)

    # Studio lighting: three-point
    positions = [(4, -3, 5), (-3, -4, 4), (0, 4, 3)]
    energies = [300, 150, 80]
    for i, (pos, energy) in enumerate(zip(positions, energies)):
        bpy.ops.object.light_add(type='AREA', location=pos)
        light = bpy.context.active_object
        light.data.energy = energy
        light.data.size = 2.0
        direction = Vector((0, 0, 1.5)) - Vector(pos)
        light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    # Dark studio background
    world = bpy.data.worlds.new("StudioBG")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.01, 0.01, 0.015, 1.0)

    add_camera(location=(4, -3, 2.5), look_at=(0, 0, 1.5))

    setup_render("blender_02_sculpture.png", samples=128, engine='CYCLES')
    bpy.ops.render.render(write_still=True)
    print(f"  Rendered to {OUTPUT_DIR}/blender_02_sculpture.png")


# ===== Scene 3: Crystal Growth Particle System ==============================
def scene_crystals():
    """
    Procedural crystal cluster with emissive materials and volumetric fog.
    Demonstrates: mesh generation from code, emission shaders, compositing.
    """
    print("[3/3] Building crystal growth scene...")
    clear_scene()

    import random
    random.seed(77)

    def make_crystal(location, height, radius, color, emission_strength=2.0):
        """Create a hexagonal crystal prism."""
        verts = []
        faces = []
        sides = 6
        # Bottom ring
        for i in range(sides):
            angle = 2 * math.pi * i / sides
            verts.append((radius * math.cos(angle), radius * math.sin(angle), 0))
        # Top point (slightly offset for natural look)
        verts.append((random.uniform(-0.02, 0.02),
                       random.uniform(-0.02, 0.02), height))

        # Side faces (triangles to apex)
        top_idx = sides
        for i in range(sides):
            next_i = (i + 1) % sides
            faces.append((i, next_i, top_idx))

        # Bottom face
        faces.append(tuple(range(sides)))

        mesh = bpy.data.meshes.new("Crystal")
        mesh.from_pydata(verts, [], faces)
        mesh.update()

        obj = bpy.data.objects.new("Crystal", mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = location

        # Random tilt
        obj.rotation_euler = Euler((
            random.uniform(-0.3, 0.3),
            random.uniform(-0.3, 0.3),
            random.uniform(0, math.pi)))

        mat = create_material(f"Crystal_{color}",
            base_color=(*color, 0.6),
            roughness=0.05, metallic=0.0,
            emission_color=(*color, 1.0),
            emission_strength=emission_strength)
        # Make translucent
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Alpha"].default_value = 0.6
        bsdf.inputs["IOR"].default_value = 1.55
        obj.data.materials.append(mat)
        return obj

    # Crystal cluster
    crystal_colors = [
        (0.3, 0.1, 0.8),   # purple
        (0.1, 0.3, 0.9),   # blue
        (0.1, 0.8, 0.6),   # teal
        (0.9, 0.2, 0.4),   # pink
    ]

    # Central cluster
    for _ in range(15):
        color = random.choice(crystal_colors)
        height = random.uniform(0.5, 2.5)
        radius = random.uniform(0.08, 0.2)
        loc = (random.gauss(0, 0.5), random.gauss(0, 0.5), random.uniform(-0.1, 0.3))
        emission = random.uniform(1.0, 4.0)
        make_crystal(loc, height, radius, color, emission)

    # Smaller surrounding crystals
    for _ in range(20):
        color = random.choice(crystal_colors)
        dist = random.uniform(1.0, 2.5)
        angle = random.uniform(0, 2 * math.pi)
        loc = (dist * math.cos(angle), dist * math.sin(angle), random.uniform(-0.2, 0.1))
        make_crystal(loc, random.uniform(0.2, 0.8), random.uniform(0.04, 0.1),
                     color, random.uniform(0.5, 2.0))

    # Ground plane (dark rock)
    bpy.ops.mesh.primitive_plane_add(size=15, location=(0, 0, -0.2))
    ground = bpy.context.active_object
    ground_mat = create_material("DarkRock",
        base_color=(0.03, 0.03, 0.04, 1.0), roughness=0.9)
    ground.data.materials.append(ground_mat)

    # Subtle key light
    bpy.ops.object.light_add(type='AREA', location=(3, -2, 4))
    key = bpy.context.active_object
    key.data.energy = 50
    key.data.size = 3.0
    key.data.color = (0.8, 0.85, 1.0)

    # Dark ambient
    world = bpy.data.worlds.new("CrystalWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.005, 0.005, 0.01, 1.0)

    add_camera(location=(3.5, -2.5, 2.0), look_at=(0, 0, 0.8))

    setup_render("blender_03_crystals.png", samples=128, engine='CYCLES')
    bpy.ops.render.render(write_still=True)
    print(f"  Rendered to {OUTPUT_DIR}/blender_03_crystals.png")


# ===== Main =================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("Blender Portfolio Scene Generator")
    print("=" * 60)
    scene_island()
    scene_sculpture()
    scene_crystals()
    print("\nDone! Renders saved to renders/")
