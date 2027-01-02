#!/usr/bin/env python3
"""
engine/scenes/yt_intro3d_generic.py — Intro 3D REAL y minimalista 16:9 (1920×1080) para YouTube (`gold_standard_v2`).

Reglas inmutables:
- Máximo 1 a 2 objetos 3D protagonistas por plano.
- Atmósfera oscura/nocturna/espacial o pedestal circular de obsidiana mate con aro cian fino.
- CERO piso/escritorio de madera, CERO clutter, CERO texto ni subtítulos quemados.
- Cámara Bezier Ease In-Out (`Dolly In` en Parte 1, `Orbit` / `Rack Focus` en Parte 2).

Uso:
  blender -b --factory-startup --python engine/scenes/yt_intro3d_generic.py -- \
    --spec spec.json --out frame.png --fps 30 --samples 16 --res-scale 67 --module 0.4 --part 1
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm

ROOT = Path(__file__).resolve().parent.parent.parent
GUIDES_JSON = ROOT / "engine" / "gold_guides_cap0_cap1.json"

VALID_PROPS = {
    "Prop_Compass", "Prop_Erlenmeyer", "Prop_Magnifier", "Prop_PottedPlant",
    "Prop_Microscope", "Prop_Telescope", "Prop_AtomModel", "Prop_Globe",
    "Prop_BookStack", "Prop_Notebook", "Prop_Lighthouse", "Prop_Sailboat",
    "Prop_Beaker", "Prop_PetriDish", "Prop_MiniBot", "Prop_Smartphone",
    "Prop_YouthSilhouette", "Prop_Speaker", "Prop_Ruler",
}

DEFAULT_PLAN_BY_CHAPTER = {
    "0": ("Prop_AtomModel", "Prop_Compass", "cyan"),
    "1": ("PLANET_RING", "Prop_Telescope", "cosmic"),
    "2": ("Prop_AtomModel", "Prop_Microscope", "emerald"),
    "3": ("Prop_Globe", "Prop_MiniBot", "cyan"),
    "4": ("Prop_Beaker", "Prop_Magnifier", "gold"),
    "5": ("Prop_MiniBot", "Prop_Smartphone", "violet"),
    "6": ("Prop_Globe", "Prop_AtomModel", "gold"),
}

ACCENT_RGB = {
    "cyan": (0.22, 0.74, 0.97, 1.0),
    "gold": (0.98, 0.80, 0.16, 1.0),
    "cosmic": (0.56, 0.42, 0.98, 1.0),
    "emerald": (0.20, 0.83, 0.60, 1.0),
    "violet": (0.68, 0.48, 0.98, 1.0),
    "amber": (0.98, 0.62, 0.22, 1.0),
    "crimson": (0.96, 0.36, 0.36, 1.0),
}


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--test-frame", type=int, default=-1)
    p.add_argument("--module", default="0.4")
    p.add_argument("--part", choices=["1", "2"], default="1")
    return p.parse_args(argv)


def _load_guide_visual(mod_id: str) -> tuple[str, str, str]:
    """Lee el plan minimalista de `engine/gold_guides_cap0_cap1.json` si existe."""
    ch = str(mod_id).split(".", 1)[0]
    default = DEFAULT_PLAN_BY_CHAPTER.get(ch, DEFAULT_PLAN_BY_CHAPTER["0"])
    if not GUIDES_JSON.exists():
        return default
    try:
        raw = json.loads(GUIDES_JSON.read_text(encoding="utf-8"))
        mod = (raw.get("modules") or {}).get(str(mod_id)) or {}
        yt3d = mod.get("youtube_intro_3d") or {}
        p1 = str(yt3d.get("part1_asset") or default[0])
        p2 = str(yt3d.get("part2_asset") or default[1])
        accent = str(yt3d.get("accent") or default[2])
        if p1 not in VALID_PROPS and not p1.startswith(("PLANET_", "STAR_", "BLACKHOLE", "WAVE_")):
            p1 = default[0]
        if p2 not in VALID_PROPS and not p2.startswith(("PLANET_", "STAR_", "BLACKHOLE", "WAVE_")):
            p2 = default[1]
        if accent not in ACCENT_RGB:
            accent = default[2]
        return p1, p2, accent
    except Exception:
        return default


def _add_obsidian_pedestal(radius: float = 1.65, z: float = 0.0, accent_rgba=(0.22, 0.74, 0.97, 1.0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=radius, depth=0.10, location=(0.0, 0.0, z))
    ped = bpy.context.active_object
    ped.name = "ObsidianPedestal"
    cm.smooth(ped)
    cm.assign_mat(ped, cm.make_pbr_mat("ObsPedMat", (0.024, 0.038, 0.068, 1.0), metallic=0.18, roughness=0.22, coat=0.48))

    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=12,
        major_radius=radius + 0.008, minor_radius=0.012,
        location=(0.0, 0.0, z + 0.048),
    )
    edge = bpy.context.active_object
    edge.name = "ObsidianRim"
    cm.smooth(edge)
    cm.assign_mat(edge, cm.make_pbr_mat(
        "ObsRimMat", color=accent_rgba, roughness=0.2,
        emission=accent_rgba, emission_strength=2.0,
    ))
    return ped


def _add_minimal_ring(radius: float, loc=(0.0, 0.65, 0.78), accent_rgba=(0.22, 0.74, 0.97, 1.0), f_count: int = 215):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=84, minor_segments=16,
        major_radius=radius, minor_radius=0.018,
        location=loc,
        rotation=(math.pi / 2, 0.0, 0.0),
    )
    ring = bpy.context.active_object
    ring.name = "MinimalAccentRing"
    cm.smooth(ring)
    cm.assign_mat(ring, cm.make_pbr_mat(
        "RingEmMat", color=accent_rgba, roughness=0.2,
        emission=accent_rgba, emission_strength=2.2,
    ))
    cm.kf_rot(ring, 1, (math.pi / 2, 0.0, 0.0))
    cm.kf_rot(ring, f_count, (math.pi / 2, math.radians(24.0), math.radians(10.0)))
    cm.set_bezier_ease(ring, 'BEZIER', 'EASE_IN_OUT')
    return ring


def _add_cosmic_hero(kind: str, accent_rgba, f_count: int):
    """Genera 1 objeto astrofísico procedural PBR limpio (cero clutter)."""
    if kind == "BLACKHOLE":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.92, location=(0.0, 0.0, 0.72))
        bh = bpy.context.active_object
        cm.smooth(bh)
        cm.assign_mat(bh, cm.make_pbr_mat("EventHorizon", (0.002, 0.002, 0.004, 1.0), metallic=0.0, roughness=0.05))
        bpy.ops.mesh.primitive_torus_add(
            major_segments=96, minor_segments=24, major_radius=1.55, minor_radius=0.22,
            location=(0.0, 0.0, 0.72), rotation=(math.radians(78), math.radians(-12), 0.0),
        )
        disk = bpy.context.active_object
        disk.scale = (1.0, 1.0, 0.16)
        cm.smooth(disk)
        cm.assign_mat(disk, cm.make_pbr_mat(
            "AccretionDisk", (1.0, 0.56, 0.14, 1.0), roughness=0.35,
            emission=(1.0, 0.58, 0.16, 1.0), emission_strength=3.6,
        ))
        cm.kf_rot(disk, 1, (math.radians(78), math.radians(-12), 0.0))
        cm.kf_rot(disk, f_count, (math.radians(78), math.radians(-12), math.radians(110.0)))
        cm.set_bezier_ease(disk, 'BEZIER', 'EASE_IN_OUT')
        return bh

    if kind == "STAR_CORE":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.05, location=(0.0, 0.0, 0.72))
        st = bpy.context.active_object
        cm.smooth(st)
        cm.assign_mat(st, cm.make_pbr_mat(
            "StarSurface", accent_rgba, roughness=0.45,
            emission=accent_rgba, emission_strength=3.2,
        ))
        cm.kf_scale(st, 1, (0.98, 0.98, 0.98))
        cm.kf_scale(st, f_count // 2, (1.05, 1.05, 1.05))
        cm.kf_scale(st, f_count, (1.00, 1.00, 1.00))
        cm.set_bezier_ease(st, 'BEZIER', 'EASE_IN_OUT')
        return st

    if kind == "WAVE_FIELD":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=84, minor_segments=14, major_radius=1.35, minor_radius=0.045,
            location=(0.0, 0.0, 0.72), rotation=(math.radians(66), 0.0, 0.0),
        )
        w1 = bpy.context.active_object
        cm.smooth(w1)
        cm.assign_mat(w1, cm.make_pbr_mat("WaveOuter", accent_rgba, emission=accent_rgba, emission_strength=2.6))
        bpy.ops.mesh.primitive_torus_add(
            major_segments=72, minor_segments=14, major_radius=0.78, minor_radius=0.036,
            location=(0.0, 0.0, 0.72), rotation=(math.radians(66), math.radians(24), 0.0),
        )
        w2 = bpy.context.active_object
        cm.smooth(w2)
        cm.assign_mat(w2, cm.make_pbr_mat("WaveInner", (0.98, 0.80, 0.16, 1.0), emission=(0.98, 0.80, 0.16, 1.0), emission_strength=2.4))
        cm.kf_rot(w1, 1, (math.radians(66), 0.0, 0.0))
        cm.kf_rot(w1, f_count, (math.radians(66), math.radians(18), math.radians(140)))
        cm.kf_rot(w2, 1, (math.radians(66), math.radians(24), 0.0))
        cm.kf_rot(w2, f_count, (math.radians(66), math.radians(-12), math.radians(-160)))
        return w1

    # PLANET_RING (default cosmic hero)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.92, location=(0.0, 0.0, 0.72))
    planet = bpy.context.active_object
    cm.smooth(planet)
    mat = cm.make_pbr_mat("HeroPlanetMat", color=(0.14, 0.34, 0.72, 1.0), roughness=0.42, coat=0.35)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.6
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.04, 0.12, 0.32, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = accent_rgba
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    cm.assign_mat(planet, mat)

    bpy.ops.mesh.primitive_torus_add(
        major_segments=84, minor_segments=14, major_radius=1.52, minor_radius=0.032,
        location=(0.0, 0.0, 0.72), rotation=(math.radians(74), math.radians(-18), 0.0),
    )
    pring = bpy.context.active_object
    pring.scale = (1.0, 1.0, 0.28)
    cm.smooth(pring)
    cm.assign_mat(pring, cm.make_pbr_mat(
        "PlanetRingMat", color=(0.98, 0.84, 0.42, 1.0), roughness=0.3,
        emission=(0.98, 0.84, 0.42, 1.0), emission_strength=1.45,
    ))
    cm.kf_rot(planet, 1, (0.0, 0.0, 0.0))
    cm.kf_rot(planet, f_count, (0.0, 0.0, math.radians(62.0)))
    cm.set_bezier_ease(planet, 'BEZIER', 'EASE_IN_OUT')
    return planet


def _load_prop_or_cosmic(asset_name: str, accent_rgba, f_count: int, loc=(0.0, 0.0, 0.05), scale: float = 1.25):
    if asset_name.startswith(("PLANET_", "STAR_", "BLACKHOLE", "WAVE_")):
        return _add_cosmic_hero(asset_name, accent_rgba, f_count), None
    obj, col = cm.load_blend_collection(cm.HERO_BLEND, asset_name, loc=loc, scale=scale)
    return obj, col


def build_04_youtube_part1(f_count: int, fps: int):
    """Módulo 0.4 widescreen Parte 1: Océano nocturno + luna NASA + explorador + MiniBot."""
    cm.setup_world_night(bg_strength=0.45, refl_strength=0.26)
    cm.add_starfield_sky(130, y_min=20.0, y_max=36.0, z_min=2.5, z_max=17.0)

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 12.0, 0.0))
    ocean = bpy.context.active_object
    om = ocean.modifiers.new("Ocean", type='OCEAN')
    om.geometry_mode = 'GENERATE'
    om.resolution = 12
    om.viewport_resolution = 6
    om.spatial_size = 44
    om.choppiness = 1.20
    om.wave_scale = 0.85
    om.wind_velocity = 10.5
    om.use_foam = True
    om.foam_layer_name = "foam"
    om.foam_coverage = 0.24
    om.time = 1.0
    om.keyframe_insert(data_path="time", frame=1)
    om.time = 5.0
    om.keyframe_insert(data_path="time", frame=f_count)

    mat = bpy.data.materials.new("YtOceanFoamMat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    cm.set_bsdf_input(bsdf, ["Metallic"], 0.14)
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.10)
    cm.set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], 0.28)
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "foam"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.004, 0.018, 0.048, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.62, 0.74, 0.86, 1.0)
    nt.links.new(attr.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    cm.assign_mat(ocean, mat)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=24, radius=2.3, location=(0.0, 29.0, 6.2))
    moon = bpy.context.active_object
    cm.smooth(moon)
    moon_mat = cm.make_pbr_mat("YtMoonMat", color=(0.90, 0.86, 0.76, 1.0), roughness=0.9,
                               emission=(0.94, 0.88, 0.76, 1.0), emission_strength=1.55)
    nasa = cm.TEX_DIR / "moon_nasa_2k.jpg"
    if nasa.exists():
        mnt = moon_mat.node_tree
        mbsdf = mnt.nodes.get("Principled BSDF")
        img = mnt.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(str(nasa), check_existing=True)
        mnt.links.new(img.outputs["Color"], mbsdf.inputs["Base Color"])
        mnt.links.new(img.outputs["Color"], mbsdf.inputs["Emission Color"])
    cm.assign_mat(moon, moon_mat)

    youth, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_YouthSilhouette", loc=(-0.55, -2.5, 0.14), scale=0.98)
    bot, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", loc=(0.82, -2.2, 1.32), scale=0.72)
    bot.rotation_euler = (0, 0, math.radians(-22))
    for fi in range(1, f_count + 1, 18):
        cm.kf_loc(bot, fi, (0.82, -2.2, 1.32 + math.sin((fi / float(fps)) * 2.1) * 0.10))

    cm.setup_lighting_cool(center=(0, 2, 1.2), scale=1.15)
    cm.add_light("MoonWaterSpec", 'SPOT', (0.0, 26.0, 7.2), 5200, (0.94, 0.90, 0.80), size=5.5, target=(0, 2.5, 0.0), spot_deg=56, glossy=False)

    cam, tgt = cm.make_camera(lens=35.0, fstop=3.8, focus_obj=youth, loc=(0.65, -7.8, 1.85), target=(0.0, 2.5, 1.65))
    cm.kf_loc(cam, 1, (0.65, -7.8, 1.85))
    cm.kf_loc(cam, f_count, (0.12, -5.85, 1.55))
    cm.kf_loc(tgt, 1, (0.0, 2.5, 1.65))
    cm.kf_loc(tgt, f_count, (0.0, 8.0, 2.55))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def build_04_youtube_part2(f_count: int, fps: int):
    """Módulo 0.4 widescreen Parte 2: Brújula de latón sobre pedestal obsidiana + tapa y aguja amortiguada."""
    cm.setup_world_night(bg_strength=0.28, refl_strength=0.45)
    cm.add_starfield_sky(56, y_min=16.0, y_max=28.0, z_min=0.0, z_max=10.0)
    _add_obsidian_pedestal(radius=1.52, z=0.0, accent_rgba=ACCENT_RGB["gold"])

    comp, col = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Compass", loc=(0.0, 0.0, 0.08), scale=1.65)
    lid = cm.find_obj_by_prefix(col, "Solo_Compass_Lid")
    if lid:
        f_open = max(4, int(f_count * 0.18))
        cm.kf_rot(lid, 1, (0.0, 0.0, 0.0))
        cm.kf_rot(lid, f_open, (0.0, 0.0, 0.0))
        cm.kf_rot(lid, f_open + 20, (math.radians(-116), 0.0, 0.0))
        cm.kf_rot(lid, f_open + 30, (math.radians(-106), 0.0, 0.0))
        cm.kf_rot(lid, f_open + 38, (math.radians(-110), 0.0, 0.0))
        cm.set_bezier_ease(lid, 'BEZIER', 'EASE_IN_OUT')

    needle = cm.find_obj_by_prefix(col, "Solo_Compass_Needle")
    if needle:
        dest = math.radians(-26.0)
        for f in range(1, f_count + 1, 3):
            t = (f - 1) / float(fps)
            ang = dest + math.radians(74.0) * math.exp(-1.2 * t) * math.cos(6.0 * t)
            cm.kf_rot(needle, f, (0.0, 0.0, ang))

    cm.setup_lighting_warm(center=(0.0, 0.0, 0.35), scale=0.88)
    cm.add_light("CyanRimBack", 'AREA', (-2.8, 2.8, 2.0), 340, (0.22, 0.74, 0.97), size=2.4, target=(0, 0, 0.25), glossy=False)

    cam, tgt = cm.make_camera(lens=50.0, fstop=2.8, loc=(1.15, -3.55, 2.35), target=(0.0, 0.0, 0.28))
    cm.kf_loc(cam, 1, (1.15, -3.55, 2.35))
    cm.kf_loc(cam, f_count, (-0.72, -2.95, 2.08))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def build_generic_part(mod_id: str, part: str, f_count: int, fps: int):
    p1_asset, p2_asset, accent_name = _load_guide_visual(mod_id)
    accent_rgba = ACCENT_RGB.get(accent_name, ACCENT_RGB["cyan"])

    cm.setup_world_night(bg_strength=0.28, refl_strength=0.42)
    cm.add_starfield_sky(68 if str(mod_id).startswith("1.") else 46, y_min=16.0, y_max=28.0, z_min=-1.0, z_max=11.0)

    if part == "1":
        obj, _ = _load_prop_or_cosmic(p1_asset, accent_rgba, f_count, loc=(0.0, 0.0, 0.08), scale=1.35)
        if not p1_asset.startswith(("PLANET_", "STAR_", "BLACKHOLE", "WAVE_")):
            _add_minimal_ring(1.38, loc=(0.0, 0.65, 0.62), accent_rgba=accent_rgba, f_count=f_count)
            for f in range(1, f_count + 1, 10):
                u = (f - 1) / max(1, f_count - 1)
                cm.kf_rot(obj, f, (0.04 * math.sin(u * 3.0), 0.0, math.radians(48.0 * u)))
            cm.set_bezier_ease(obj, 'BEZIER', 'EASE_IN_OUT')
        cm.setup_lighting_cool(center=(0.0, 0.0, 0.62), scale=0.92)
        cm.add_light("AccentRim", 'AREA', (2.8, 2.2, 2.0), 480, accent_rgba[:3], size=2.6, target=(0, 0, 0.62), glossy=True)
        cam, tgt = cm.make_camera(lens=44.0, fstop=3.2, loc=(0.35, -5.65, 1.05), target=(0.0, 0.0, 0.62))
        cm.kf_loc(cam, 1, (0.35, -5.65, 1.05))
        cm.kf_loc(cam, f_count, (-0.18, -4.65, 0.88))
        cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
        cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')
    else:
        is_cosmic = p2_asset.startswith(("PLANET_", "STAR_", "BLACKHOLE", "WAVE_"))
        if not is_cosmic:
            _add_obsidian_pedestal(radius=1.50, z=0.0, accent_rgba=accent_rgba)
        obj, _ = _load_prop_or_cosmic(p2_asset, accent_rgba, f_count, loc=(0.0, 0.0, 0.06), scale=1.30)
        if not is_cosmic:
            for f in range(1, f_count + 1, 12):
                u = (f - 1) / max(1, f_count - 1)
                cm.kf_rot(obj, f, (0.0, 0.0, math.radians(-18.0 + 44.0 * u)))
            cm.set_bezier_ease(obj, 'BEZIER', 'EASE_IN_OUT')
        cm.setup_lighting_warm(center=(0.0, 0.0, 0.65), scale=0.88)
        cm.add_light("AccentBackRim", 'AREA', (-2.6, 2.6, 1.9), 340, accent_rgba[:3], size=2.4, target=(0, 0, 0.62), glossy=False)
        cam, tgt = cm.make_camera(lens=48.0, fstop=2.8, loc=(-0.95, -4.95, 1.52), target=(0.0, 0.0, 0.62))
        cm.kf_loc(cam, 1, (-0.95, -4.95, 1.52))
        cm.kf_loc(cam, f_count, (0.85, -4.35, 1.32))
        cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
        cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 360)))
    mod_id = str(spec.get("module_id") or args.module).strip()
    if mod_id == "0.4":
        cm.clear_scene()
        scene = bpy.context.scene
        scene.frame_start = 1
        scene.frame_end = f_count
        cm.configure_render(
            scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
            out_path=args.out, test_frame=args.test_frame, width=1920, height=1080,
        )
        if args.part == "1":
            build_04_youtube_part1(f_count, args.fps)
        else:
            build_04_youtube_part2(f_count, args.fps)
        cm.finish_render(scene, args.test_frame, args.out)
        return

    import cinema_archetypes_3d as arch3d
    spec.setdefault("width", 1920)
    spec.setdefault("height", 1080)
    arch3d.render_archetype_scene(
        mod_id=mod_id,
        slot=1,
        mode="youtube",
        spec=spec,
        out_path=args.out,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        test_frame=args.test_frame,
    )


if __name__ == "__main__":
    main()
