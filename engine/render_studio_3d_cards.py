#!/usr/bin/env python3
"""
engine/render_studio_3d_cards.py — Renderiza 4 tarjetas 3D futuristas (1024×768 @ 48 TAA)
en Blender 5.0.1 headless para incrustar en el modelo de producción HyperFrames v4 Cinema.
CERO madera/piso escolar café: piso obsidiana reflectante, rejilla neón elevada, pedestales
de titanio holográfico y backdrop sci-fi azul zafiro + cian + violeta + dorado.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from scenes.common import (
    GEN_DIR,
    HERO_BLEND,
    TEX_DIR,
    add_light,
    add_starfield_sky,
    assign_mat,
    clear_scene,
    find_obj_by_prefix,
    load_blend_collection,
    make_camera,
    make_image_mat,
    make_pbr_mat,
    setup_lighting_cool,
    setup_lighting_warm,
    setup_world_night,
    setup_world_studio_warm,
    smooth,
)


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    mod = "0.4"
    samples = 48
    if "--mod" in argv:
        mod = argv[argv.index("--mod") + 1]
    if "--samples" in argv:
        samples = int(argv[argv.index("--samples") + 1])
    return mod, samples


def configure_card_render(scene, out_path: Path, samples: int = 48, exposure: float = 0.25):
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (
            ("taa_render_samples", max(16, int(samples))),
            ("use_raytracing", True),
            ("use_shadows", True),
            ("use_volumetric_shadows", False),
        ):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    scene.view_settings.exposure = exposure


def add_uv_plane_local(name: str, w: float, h: float, loc, rot, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v1 = bm.verts.new((-w / 2, -h / 2, 0))
    v2 = bm.verts.new((w / 2, -h / 2, 0))
    v3 = bm.verts.new((w / 2, h / 2, 0))
    v4 = bm.verts.new((-w / 2, h / 2, 0))
    face = bm.faces.new((v1, v2, v3, v4))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(face.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    assign_mat(obj, mat)
    return obj


def build_futuristic_stage(
    accent_rgb=(0.06, 0.78, 1.0, 1.0),
    secondary_rgb=(0.56, 0.28, 1.0, 1.0),
    bg_color=(0.012, 0.028, 0.082, 1.0),
):
    """Piso obsidiana-carbono reflectante + rejilla neón elevada (z=0.008) + backdrop sci-fi."""
    setup_world_studio_warm(bg_color=bg_color, refl_strength=0.45)

    # Reflective obsidian-carbon floor at z = 0.0
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.5, 0.0))
    floor = bpy.context.active_object
    floor.name = "SciFi_Floor"
    floor_mat = make_pbr_mat(
        "ObsidianCarbonFloor",
        color=(0.015, 0.025, 0.055, 1.0),
        metallic=0.45,
        roughness=0.14,
        coat=0.75,
    )
    assign_mat(floor, floor_mat)

    # Raised glowing holographic floor grid (zero coplanar contact with floor!)
    grid_mat_c = make_pbr_mat(
        "HoloGridCyan",
        color=accent_rgb,
        roughness=0.2,
        emission=accent_rgb,
        emission_strength=2.2,
    )
    grid_mat_s = make_pbr_mat(
        "HoloGridSec",
        color=secondary_rgb,
        roughness=0.2,
        emission=secondary_rgb,
        emission_strength=1.5,
    )
    for ix in range(-6, 7):
        x = ix * 0.90
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, 0.8, 0.008))
        bar = bpy.context.active_object
        bar.scale = (0.016, 10.5, 0.008)
        assign_mat(bar, grid_mat_c if ix % 2 == 0 else grid_mat_s)
    for iy in range(-3, 7):
        y = iy * 0.90
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y, 0.009))
        bar = bpy.context.active_object
        bar.scale = (11.6, 0.016, 0.008)
        assign_mat(bar, grid_mat_c if iy % 2 == 0 else grid_mat_s)

    # Curved/angled deep midnight sapphire backdrop panels at y ~ 4.5
    panel_mat = make_pbr_mat(
        "CyberBackdropPanel",
        color=(0.022, 0.048, 0.12, 1.0),
        metallic=0.65,
        roughness=0.28,
        coat=0.35,
    )
    panel_specs = [
        ((-4.2, 4.1, 2.2), (0, 0, math.radians(-22))),
        ((0.0, 4.65, 2.2), (0, 0, 0)),
        ((4.2, 4.1, 2.2), (0, 0, math.radians(22))),
    ]
    for idx, (loc, rot) in enumerate(panel_specs):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        pnl = bpy.context.active_object
        pnl.name = f"CyberPanel_{idx}"
        pnl.scale = (4.8, 0.12, 5.2)
        assign_mat(pnl, panel_mat)

    # Vertical glowing neon light bars in background
    gold_mat = make_pbr_mat(
        "CyberBarGold",
        color=(1.0, 0.80, 0.14, 1.0),
        emission=(1.0, 0.80, 0.14, 1.0),
        emission_strength=3.0,
    )
    for bx, by, mat in [
        (-4.6, 3.85, grid_mat_s),
        (-2.5, 4.48, grid_mat_c),
        (-1.1, 4.52, gold_mat),
        (1.1, 4.52, grid_mat_c),
        (2.5, 4.48, grid_mat_s),
        (4.6, 3.85, gold_mat),
    ]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.026, depth=4.4, location=(bx, by, 2.2))
        lb = bpy.context.active_object
        assign_mat(lb, mat)
        smooth(lb)

    # Floating background holographic bokeh orbs (DOF melts them into luxury sci-fi light)
    orb_specs = [
        (-3.2, 3.7, 2.4, 0.16, accent_rgb),
        (-1.8, 3.9, 1.7, 0.10, (1.0, 0.82, 0.18, 1.0)),
        (0.2, 4.1, 2.9, 0.18, secondary_rgb),
        (2.0, 3.8, 2.2, 0.12, accent_rgb),
        (3.4, 3.6, 1.5, 0.14, (1.0, 0.82, 0.18, 1.0)),
        (-0.8, 3.8, 3.3, 0.11, accent_rgb),
        (1.4, 4.0, 3.0, 0.09, secondary_rgb),
    ]
    for oi, (ox, oy, oz, rad, col_rgba) in enumerate(orb_specs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=rad, location=(ox, oy, oz))
        orb = bpy.context.active_object
        orb.name = f"BokehOrb_{oi}"
        assign_mat(orb, make_pbr_mat(f"BokehMat_{oi}", col_rgba, emission=col_rgba, emission_strength=3.2))
        smooth(orb)

    # Subtle ambient backlight onto curved panels
    add_light("BackdropCyanWash", 'AREA', (0.0, 2.2, 3.6), 340, accent_rgb[:3], size=5.5, target=(0, 4.5, 1.8), glossy=False)
    add_light("BackdropVioletWash", 'AREA', (-3.2, 2.4, 2.6), 210, secondary_rgb[:3], size=4.0, target=(-2.5, 4.2, 1.8), glossy=False)


def add_holo_pedestal(loc, radius=0.65, height=0.12, ring_rgb=(0.06, 0.82, 1.0, 1.0), name="Pedestal"):
    """Pedestal cilíndrico de titanio cepillado elevado (z=0.002..height) con aro neón exterior."""
    px, py, pz = loc
    ti_mat = bpy.data.materials.get("PedestalTitanium") or make_pbr_mat(
        "PedestalTitanium",
        color=(0.06, 0.085, 0.14, 1.0),
        metallic=0.92,
        roughness=0.22,
        coat=0.55,
    )
    ring_mat = make_pbr_mat(
        f"PedRing_{name}",
        color=ring_rgb,
        emission=ring_rgb,
        emission_strength=3.2,
    )
    z_center = pz + 0.002 + height / 2.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=height, location=(px, py, z_center))
    cyl = bpy.context.active_object
    cyl.name = f"HoloPed_{name}"
    bevel = cyl.modifiers.new("Bevel", type='BEVEL')
    bevel.width = 0.012
    bevel.segments = 2
    assign_mat(cyl, ti_mat)
    smooth(cyl)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius + 0.012,
        minor_radius=0.016,
        major_segments=56,
        minor_segments=12,
        location=(px, py, pz + height - 0.014),
    )
    tr = bpy.context.active_object
    tr.name = f"HoloRing_{name}"
    assign_mat(tr, ring_mat)
    smooth(tr)

    # Secondary lower trim ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius + 0.022,
        minor_radius=0.010,
        major_segments=56,
        minor_segments=10,
        location=(px, py, pz + 0.018),
    )
    tr2 = bpy.context.active_object
    assign_mat(tr2, ring_mat)
    smooth(tr2)

    return pz + 0.002 + height + 0.004  # exact safe top Z for props


def render_hero_01_compass(out_path: Path, samples: int):
    clear_scene()
    setup_world_night(bg_strength=0.60, refl_strength=0.35)
    add_starfield_sky(count=140, y_min=18.0, y_max=32.0, z_min=2.2, z_max=16.0)

    # Ocean plane (OceanModifier requires int spatial_size)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 9.5, -0.55))
    ocean = bpy.context.active_object
    ocean.name = "MidnightOcean"
    mod = ocean.modifiers.new(name="Ocean", type='OCEAN')
    mod.resolution = 10
    mod.viewport_resolution = 8
    mod.spatial_size = 34
    mod.wave_scale = 0.85
    mod.choppiness = 1.05
    mod.time = 2.4
    ocean_mat = make_pbr_mat(
        "DeepCobaltOcean",
        color=(0.018, 0.075, 0.20, 1.0),
        metallic=0.20,
        roughness=0.14,
        coat=0.80,
    )
    assign_mat(ocean, ocean_mat)
    smooth(ocean)

    # NASA cratered Moon high-right
    moon_path = TEX_DIR / "moon_nasa_2k.jpg"
    bpy.ops.mesh.primitive_uv_sphere_add(segments=42, ring_count=28, radius=1.95, location=(3.4, 21.0, 5.2))
    moon = bpy.context.active_object
    moon.name = "NASAMoon"
    if moon_path.exists():
        moon_mat = make_image_mat("MoonNASAMat", moon_path, roughness=0.85, emit_strength=1.15)
    else:
        moon_mat = make_pbr_mat("MoonFallback", (0.85, 0.88, 0.94, 1.0), emission=(0.82, 0.86, 0.96, 1.0), emission_strength=1.2)
    assign_mat(moon, moon_mat)
    smooth(moon)

    # Distant sailboat silhouette
    boat_root, _ = load_blend_collection(HERO_BLEND, "Prop_Sailboat", loc=(-2.6, 8.8, -0.52), scale=0.68)
    boat_root.rotation_euler = (0.04, -0.05, math.radians(-115))

    # Hero brass compass in foreground floating above dark ocean + cyan holo azimuth ring
    comp_root, comp_col = load_blend_collection(HERO_BLEND, "Prop_Compass", loc=(-0.10, -0.05, 0.92), scale=1.55)
    comp_root.rotation_euler = (math.radians(48), math.radians(-14), math.radians(16))

    # Open hinged lid cleanly so glowing compass rose is completely visible
    lid_piv = find_obj_by_prefix(comp_col, "Solo_Compass_Lid")
    if lid_piv is not None:
        lid_piv.rotation_euler = (math.radians(-105), 0.0, 0.0)

    # Glowing holographic cyan azimuth ring floating around the compass
    cyan_ring_mat = make_pbr_mat("HoloAzimuth", (0.08, 0.86, 1.0, 1.0), emission=(0.08, 0.88, 1.0, 1.0), emission_strength=3.0)
    gold_ring_mat = make_pbr_mat("HoloAzimuthGold", (1.0, 0.82, 0.16, 1.0), emission=(1.0, 0.82, 0.16, 1.0), emission_strength=2.5)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.98, minor_radius=0.015, major_segments=72, minor_segments=12,
        location=(-0.10, -0.05, 0.92),
        rotation=(math.radians(48), math.radians(-14), math.radians(16)),
    )
    h1 = bpy.context.active_object
    assign_mat(h1, cyan_ring_mat)
    smooth(h1)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.18, minor_radius=0.008, major_segments=72, minor_segments=10,
        location=(-0.10, -0.05, 0.92),
        rotation=(math.radians(62), math.radians(18), math.radians(-20)),
    )
    h2 = bpy.context.active_object
    assign_mat(h2, gold_ring_mat)
    smooth(h2)

    # Tick marks floating around azimuth ring
    for ti in range(12):
        ang = ti * (2 * math.pi / 12.0)
        tick_obj = bpy.data.objects.new(f"AzTick_{ti}", None)
        bpy.context.collection.objects.link(tick_obj)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang) * 1.08, math.sin(ang) * 1.08, 0.0), rotation=(0, 0, ang))
        tk = bpy.context.active_object
        tk.scale = (0.09, 0.018, 0.012)
        assign_mat(tk, gold_ring_mat if ti % 3 == 0 else cyan_ring_mat)
        tk.parent = h1

    # Lighting: balanced warm gold key off-axis (no glare wash on compass dial) + cool cyan rim
    add_light("CompassKeyGold", 'AREA', (-3.2, -1.6, 3.2), 250, (1.0, 0.86, 0.58), size=2.2, target=(-0.1, 0.0, 0.95))
    add_light("CompassFillCyan", 'AREA', (3.0, -2.0, 2.2), 180, (0.30, 0.78, 1.0), size=2.8, target=(-0.1, 0.0, 0.95), glossy=False)
    add_light("CompassRimMoon", 'AREA', (2.6, 3.2, 3.4), 340, (0.58, 0.84, 1.0), size=2.6, target=(-0.1, 0.0, 0.95), glossy=False)

    cam, _ = make_camera("CardCam1", lens=46.0, fstop=4.0, focus_obj=comp_root, loc=(0.08, -4.55, 1.72), target=(-0.02, 0.0, 1.06))
    scene = bpy.context.scene
    scene.camera = cam
    configure_card_render(scene, out_path, samples=samples, exposure=-0.10)
    bpy.ops.render.render(write_still=True)
    print(f"CARD_OK: {out_path}", flush=True)


def render_hero_02_method(out_path: Path, samples: int):
    clear_scene()
    build_futuristic_stage(accent_rgb=(0.06, 0.82, 1.0, 1.0), secondary_rgb=(0.56, 0.28, 1.0, 1.0))

    # 4 titanium holo-pedestals in a crisp cinematic arc
    z1 = add_holo_pedestal((-1.62, 0.15, 0.0), radius=0.56, height=0.14, ring_rgb=(0.06, 0.84, 1.0, 1.0), name="Obs")
    z2 = add_holo_pedestal((-0.52, -0.32, 0.0), radius=0.58, height=0.20, ring_rgb=(1.0, 0.80, 0.12, 1.0), name="Hyp")
    z3 = add_holo_pedestal((0.62, -0.26, 0.0), radius=0.60, height=0.16, ring_rgb=(0.66, 0.36, 1.0, 1.0), name="Exp")
    z4 = add_holo_pedestal((1.68, 0.22, 0.0), radius=0.58, height=0.24, ring_rgb=(0.08, 0.90, 0.56, 1.0), name="Val")

    # Station 1: Observación — PottedPlant + Magnifier
    p1, _ = load_blend_collection(HERO_BLEND, "Prop_PottedPlant", loc=(-1.74, 0.22, z1), scale=1.08)
    p1.rotation_euler = (0, 0, math.radians(15))
    mag, _ = load_blend_collection(HERO_BLEND, "Prop_Magnifier", loc=(-1.32, -0.06, z1 + 0.56), scale=0.68)
    mag.rotation_euler = (math.radians(68), math.radians(-18), math.radians(-26))

    # Station 2: Hipótesis — Notebook + Pencil
    nb, _ = load_blend_collection(HERO_BLEND, "Prop_Notebook", loc=(-0.54, -0.30, z2 + 0.08), scale=0.80)
    nb.rotation_euler = (math.radians(32), 0.0, math.radians(-12))
    pen, _ = load_blend_collection(HERO_BLEND, "Prop_Pencil", loc=(-0.22, -0.58, z2 + 0.03), scale=0.72)
    pen.rotation_euler = (0, 0, math.radians(38))

    # Station 3: Experimentación — Speaker + MusicalNote + second PottedPlant
    spk, _ = load_blend_collection(HERO_BLEND, "Prop_Speaker", loc=(0.40, -0.18, z3), scale=0.92)
    spk.rotation_euler = (0, 0, math.radians(-22))
    note, _ = load_blend_collection(HERO_BLEND, "Prop_MusicalNote", loc=(0.64, -0.22, z3 + 0.52), scale=0.58)
    note.rotation_euler = (math.radians(8), 0, math.radians(-16))
    p2, _ = load_blend_collection(HERO_BLEND, "Prop_PottedPlant", loc=(0.90, -0.30, z3), scale=0.98)
    p2.rotation_euler = (0, 0, math.radians(-35))

    # Station 4: Validación — Ruler + AtomModel + hovering MiniBot
    rul, _ = load_blend_collection(HERO_BLEND, "Prop_Ruler", loc=(1.55, -0.12, z4 + 0.02), scale=0.72)
    rul.rotation_euler = (math.radians(18), 0, math.radians(24))
    atom, _ = load_blend_collection(HERO_BLEND, "Prop_AtomModel", loc=(1.62, 0.28, z4 + 0.14), scale=0.88)
    atom.rotation_euler = (0, 0, math.radians(-25))
    bot, _ = load_blend_collection(HERO_BLEND, "Prop_MiniBot", loc=(2.05, 0.55, z4 + 0.72), scale=0.92)
    bot.rotation_euler = (math.radians(6), math.radians(-8), math.radians(-32))

    # Subtle glowing data-link beams connecting the 4 pedestals
    link_mat = make_pbr_mat("StationLinkGlow", (0.20, 0.86, 1.0, 1.0), emission=(0.20, 0.86, 1.0, 1.0), emission_strength=2.4)
    pts = [(-1.62, 0.15, 0.12), (-0.52, -0.32, 0.16), (0.62, -0.26, 0.13), (1.68, 0.22, 0.18)]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.012, depth=dist, location=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2))
        ln = bpy.context.active_object
        from mathutils import Vector
        ln.rotation_euler = Vector((dx, dy, dz)).to_track_quat('Z', 'Y').to_euler()
        assign_mat(ln, link_mat)

    setup_lighting_warm(center=(0.0, 0.0, 0.55), scale=1.0)
    add_light("MethodCyanKey", 'AREA', (0.0, -3.5, 3.2), 200, (0.44, 0.84, 1.0), size=4.2, target=(0, 0, 0.6), glossy=False)

    cam, _ = make_camera("CardCam2", lens=44.0, fstop=4.0, loc=(0.08, -5.75, 2.42), target=(0.08, 0.0, 0.62))
    scene = bpy.context.scene
    scene.camera = cam
    configure_card_render(scene, out_path, samples=samples, exposure=-0.02)
    bpy.ops.render.render(write_still=True)
    print(f"CARD_OK: {out_path}", flush=True)


def render_hero_03_vs(out_path: Path, samples: int):
    clear_scene()
    build_futuristic_stage(
        accent_rgb=(0.06, 0.86, 0.96, 1.0),
        secondary_rgb=(0.96, 0.25, 0.45, 1.0),
        bg_color=(0.010, 0.020, 0.062, 1.0),
    )

    # Central glowing holographic divider beam
    div_mat = make_pbr_mat("CenterEnergyBeam", (0.98, 0.82, 0.16, 1.0), emission=(0.98, 0.82, 0.16, 1.0), emission_strength=3.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.026, depth=4.4, location=(0.0, 0.25, 2.2))
    div = bpy.context.active_object
    assign_mat(div, div_mat)
    smooth(div)

    # LEFT ZONE: Floating coral/violet rumor question bubbles (well-separated depths, cleanly framed)
    bubble_img = GEN_DIR / "rumor_bubble_q.png"
    bubble_mat = make_image_mat("RumorBubbleHolo", bubble_img, roughness=0.28, emit_strength=0.65, alpha_blend=True)
    for bi, (bx, by, bz, bw, bh, rz) in enumerate([
        (-1.26, 0.08, 1.18, 0.98, 0.98, -0.14),
        (-0.68, 0.55, 1.56, 0.78, 0.78, 0.16),
        (-1.55, 0.88, 0.64, 0.68, 0.68, 0.08),
        (-0.76, -0.25, 0.56, 0.74, 0.74, -0.20),
    ]):
        add_uv_plane_local(f"RumorBubble_{bi}", bw, bh, (bx, by, bz), (math.pi / 2, rz, 0), bubble_mat)
    add_light("RumorCrimsonRim", 'AREA', (-2.4, -2.0, 2.0), 260, (0.96, 0.30, 0.52), size=2.6, target=(-1.2, 0.2, 1.0), glossy=False)

    # RIGHT ZONE: Verified Science holo-pedestal + lab glass + floating holographic data chart
    zr = add_holo_pedestal((1.18, 0.05, 0.0), radius=1.08, height=0.18, ring_rgb=(0.06, 0.88, 1.0, 1.0), name="Science")
    load_blend_collection(HERO_BLEND, "Prop_TestTubeRack", loc=(1.12, 0.35, zr), scale=1.08)
    load_blend_collection(HERO_BLEND, "Prop_Beaker", loc=(0.68, -0.28, zr), scale=0.95)
    load_blend_collection(HERO_BLEND, "Prop_Erlenmeyer", loc=(1.58, -0.26, zr), scale=0.88)
    mag, _ = load_blend_collection(HERO_BLEND, "Prop_Magnifier", loc=(1.12, -0.44, zr + 0.38), scale=0.58)
    mag.rotation_euler = (math.radians(74), math.radians(-12), math.radians(16))

    # Floating holographic data chart screen framed in glowing cyan bezel
    chart_mat = make_image_mat("PlantChartHolo", GEN_DIR / "plant_chart_2k.png", roughness=0.22, emit_strength=0.40)
    add_uv_plane_local("HoloChartScreen", 1.38, 0.92, (1.26, 0.72, 1.48), (math.pi / 2, 0, math.radians(-12)), chart_mat)
    bezel_mat = make_pbr_mat("ChartCyanBezel", (0.06, 0.86, 1.0, 1.0), emission=(0.06, 0.86, 1.0, 1.0), emission_strength=2.4)
    for b_nm, b_loc, b_sc in [
        ("Top", (1.26, 0.73, 1.96), (1.44, 0.03, 0.03)),
        ("Bot", (1.26, 0.73, 1.00), (1.44, 0.03, 0.03)),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=b_loc, rotation=(0, 0, math.radians(-12)))
        bz = bpy.context.active_object
        bz.name = f"HoloBezel_{b_nm}"
        bz.scale = b_sc
        assign_mat(bz, bezel_mat)

    add_light("ScienceKeyGold", 'AREA', (2.6, -2.6, 2.8), 250, (1.0, 0.90, 0.68), size=2.8, target=(1.18, 0.1, 0.85))
    add_light("ScienceFillCyan", 'AREA', (0.8, -2.8, 1.8), 180, (0.24, 0.84, 1.0), size=2.5, target=(1.18, 0.1, 0.85), glossy=False)

    cam, _ = make_camera("CardCam3", lens=44.0, fstop=4.0, loc=(0.0, -5.55, 1.78), target=(0.0, 0.15, 0.96))
    scene = bpy.context.scene
    scene.camera = cam
    configure_card_render(scene, out_path, samples=samples, exposure=-0.04)
    bpy.ops.render.render(write_still=True)
    print(f"CARD_OK: {out_path}", flush=True)


def render_hero_04_instruments(out_path: Path, samples: int):
    clear_scene()
    build_futuristic_stage(
        accent_rgb=(1.0, 0.80, 0.14, 1.0),
        secondary_rgb=(0.06, 0.82, 1.0, 1.0),
        bg_color=(0.012, 0.028, 0.088, 1.0),
    )

    # Tiered central titanium holo-pedestal with concentric gold & cyan rings
    z_base = add_holo_pedestal((0.0, 0.10, 0.0), radius=1.42, height=0.12, ring_rgb=(0.06, 0.82, 1.0, 1.0), name="MainBase")
    z_top = add_holo_pedestal((0.0, 0.15, 0.12), radius=0.98, height=0.14, ring_rgb=(1.0, 0.80, 0.14, 1.0), name="MainTop")

    # Side mini-pedestals for mascots
    z_l = add_holo_pedestal((-1.62, 0.35, 0.0), radius=0.46, height=0.18, ring_rgb=(0.58, 0.30, 1.0, 1.0), name="LeftSide")
    z_r = add_holo_pedestal((1.62, 0.32, 0.0), radius=0.46, height=0.22, ring_rgb=(0.08, 0.90, 0.56, 1.0), name="RightSide")

    # Center Hero Trio
    mic, _ = load_blend_collection(HERO_BLEND, "Prop_Microscope", loc=(-0.44, 0.16, z_top), scale=1.18)
    mic.rotation_euler = (0, 0, math.radians(-18))

    tel, _ = load_blend_collection(HERO_BLEND, "Prop_Telescope", loc=(0.48, 0.24, z_top), scale=1.12)
    tel.rotation_euler = (0, 0, math.radians(-38))

    erl, _ = load_blend_collection(HERO_BLEND, "Prop_Erlenmeyer", loc=(0.12, -0.52, z_base), scale=0.88)
    atom, _ = load_blend_collection(HERO_BLEND, "Prop_AtomModel", loc=(-0.82, -0.58, z_base + 0.06), scale=0.72)
    atom.rotation_euler = (0, 0, math.radians(20))

    # Flanking mascots + globe
    kid, _ = load_blend_collection(HERO_BLEND, "Prop_StemKid", loc=(-1.62, 0.35, z_l), scale=1.08)
    kid.rotation_euler = (0, 0, math.radians(22))
    bot, _ = load_blend_collection(HERO_BLEND, "Prop_MiniBot", loc=(1.62, 0.32, z_r + 0.42), scale=1.06)
    bot.rotation_euler = (math.radians(5), 0, math.radians(-26))
    load_blend_collection(HERO_BLEND, "Prop_Globe", loc=(1.12, -0.25, z_base), scale=0.86)

    # Floating luminous data halo behind the hero trio
    halo_mat = make_pbr_mat("ObsHaloRing", (0.08, 0.86, 1.0, 1.0), emission=(0.08, 0.86, 1.0, 1.0), emission_strength=2.2)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.85, minor_radius=0.014, major_segments=80, minor_segments=12,
        location=(0.0, 1.15, 1.48),
        rotation=(math.radians(88), 0, 0),
    )
    hr = bpy.context.active_object
    assign_mat(hr, halo_mat)
    smooth(hr)

    setup_lighting_warm(center=(0.0, 0.1, 0.85), scale=1.05)
    add_light("HeroRimCyan", 'AREA', (2.6, 2.5, 2.8), 260, (0.28, 0.86, 1.0), size=3.4, target=(0, 0.1, 0.9), glossy=False)

    cam, _ = make_camera("CardCam4", lens=45.0, fstop=4.0, loc=(0.0, -5.60, 1.98), target=(0.0, 0.12, 0.92))
    scene = bpy.context.scene
    scene.camera = cam
    configure_card_render(scene, out_path, samples=samples, exposure=0.02)
    bpy.ops.render.render(write_still=True)
    print(f"CARD_OK: {out_path}", flush=True)


def main():
    mod, samples = parse_args()
    out_dir = ROOT / "engine" / "assets" / "studio_3d" / mod
    out_dir.mkdir(parents=True, exist_ok=True)
    render_hero_01_compass(out_dir / "hero_01_compass.png", samples)
    render_hero_02_method(out_dir / "hero_02_method.png", samples)
    render_hero_03_vs(out_dir / "hero_03_vs.png", samples)
    render_hero_04_instruments(out_dir / "hero_04_instruments.png", samples)
    print(f"ALL_CARDS_OK: {out_dir}", flush=True)


if __name__ == "__main__":
    main()
