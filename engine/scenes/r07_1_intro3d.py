#!/usr/bin/env python3
"""
engine/scenes/r07_1_intro3d.py — Intro SUPER-3D fotorrealista para `0.7_reel1` (Blender 5.0.1).

Fiel al guion de `0.7_reel1` (*Neosys Aeon*):
  "Vivimos rodeados de datos masivos, algoritmos acelerados y modelos predictivos.
   Pero tener más información no produce automáticamente claridad mental ni sabiduría colectiva."

Escena cinematográfica 1080×1920 @ 24 spp + Motion Blur + niebla volumétrica:
  - Smartphone oscuro PBR en el plano inferior emitiendo una corriente ascendente de tarjetas
    de notificación luminosas (cian, carmesí, violeta) hacia un embudo/lente de cristal refractivo PBR
  - Niebla azul-violeta densa que representa sobrecarga informativa
  - Haz de luz dorado volumétrico que corta la niebla y despeja el ruido
  - Esfera de cristal limpio + brújula de latón PBR calibrándose con Dolly In + Orbit suave
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm
import r06_1_intro3d as r061


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--res-scale", type=int, default=100)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def _build_volumetric_haze(f_count: int):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.5, 2.4))
    fog = bpy.context.active_object
    fog.name = "InfoNoiseFog"
    fog.scale = (14.0, 14.0, 9.0)
    mat = bpy.data.materials.new("R071_VolHaze")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.20, 0.24, 0.56, 1.0)
    pv.inputs["Density"].default_value = 0.042
    pv.inputs["Anisotropy"].default_value = 0.58
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=1)
    pv.inputs["Density"].default_value = 0.036
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=max(2, f_count // 2))
    pv.inputs["Density"].default_value = 0.011
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=f_count)
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    cm.assign_mat(fog, mat)


def _build_notification_stream(f_count: int):
    """Lluvia ascendente de tarjetas/notificaciones luminosas saliendo del smartphone hacia el embudo."""
    rng = random.Random(710)
    card_mats = [
        cm.make_pbr_mat("R071_NotifCyan", (0.18, 0.78, 1.0, 1.0), emission=(0.18, 0.78, 1.0, 1.0), emission_strength=3.6, roughness=0.25),
        cm.make_pbr_mat("R071_NotifCoral", (1.0, 0.28, 0.36, 1.0), emission=(1.0, 0.26, 0.34, 1.0), emission_strength=3.8, roughness=0.25),
        cm.make_pbr_mat("R071_NotifViolet", (0.68, 0.44, 1.0, 1.0), emission=(0.68, 0.44, 1.0, 1.0), emission_strength=3.4, roughness=0.25),
    ]
    mid = max(20, int(f_count * 0.52))
    for i in range(42):
        sx = rng.uniform(-0.42, 0.42)
        sy = rng.uniform(-0.18, 0.24)
        sz = rng.uniform(0.15, 0.65)
        tx = rng.uniform(-1.95, 1.95)
        ty = rng.uniform(-0.65, 1.10)
        tz = rng.uniform(2.05, 4.15)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, sz))
        card = bpy.context.active_object
        card.scale = (rng.uniform(0.24, 0.46), 0.024, rng.uniform(0.08, 0.16))
        card.rotation_euler = (rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(-0.45, 0.45))
        cm.assign_mat(card, card_mats[i % len(card_mats)])

        st_f = max(1, int(rng.uniform(1, mid * 0.45)))
        en_f = min(f_count, st_f + int(rng.uniform(f_count * 0.45, f_count * 0.72)))
        cm.kf_loc(card, 1, (sx, sy, sz))
        cm.kf_loc(card, st_f, (sx, sy, sz))
        cm.kf_loc(card, en_f, (tx, ty, tz))
        cm.kf_scale(card, 1, (0.01, 0.01, 0.01))
        cm.kf_scale(card, st_f + 10, (rng.uniform(0.24, 0.46), 0.024, rng.uniform(0.08, 0.16)))
        cm.kf_scale(card, max(st_f + 14, int(f_count * 0.72)), (rng.uniform(0.18, 0.34), 0.022, rng.uniform(0.07, 0.13)))
        cm.kf_scale(card, f_count, (0.004, 0.004, 0.004))
        cm.set_bezier_ease(card, "BEZIER", "EASE_IN_OUT")


def _build_crystal_funnel_and_compass(f_count: int):
    """Embudo refractivo de cristal + esfera limpia + brújula de latón PBR revelada por luz dorada."""
    glass_mat = cm.make_pbr_mat(
        "R071_CrystalGlass", (0.78, 0.92, 1.0, 1.0),
        metallic=0.0, roughness=0.06, transmission=0.92, ior=1.52, coat=0.65,
    )
    brass_mat = cm.make_pbr_mat(
        "R071_RingBrass", (0.94, 0.74, 0.24, 1.0),
        metallic=0.92, roughness=0.22, coat=0.35,
    )
    mid = max(24, int(f_count * 0.48))

    # Embudo superior translúcido (cono truncado abierto)
    bpy.ops.mesh.primitive_cone_add(
        vertices=64, radius1=0.44, radius2=1.45, depth=1.25,
        location=(0.0, 0.0, 2.32), end_fill_type='NOTHING',
    )
    funnel = bpy.context.active_object
    cm.smooth(funnel)
    cm.assign_mat(funnel, glass_mat)
    cm.kf_rot(funnel, 1, (0.0, 0.0, 0.0))
    cm.kf_rot(funnel, f_count, (0.0, 0.0, math.radians(110)))
    cm.set_bezier_ease(funnel, "BEZIER", "EASE_IN_OUT")

    # Aros de precisión en el embudo
    for rz, rr in ((2.94, 1.45), (1.70, 0.44)):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=72, minor_segments=14, major_radius=rr, minor_radius=0.022,
            location=(0.0, 0.0, rz),
        )
        ring = bpy.context.active_object
        cm.smooth(ring)
        cm.assign_mat(ring, brass_mat)

    # Esfera de cristal limpio en el centro (claridad mental)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.46, location=(0.0, 0.0, 1.38))
    orb = bpy.context.active_object
    cm.smooth(orb)
    orb_mat = cm.make_pbr_mat(
        "R071_ClarityOrb", (0.98, 0.88, 0.56, 1.0),
        metallic=0.05, roughness=0.05, transmission=0.88, ior=1.48,
        emission=(0.98, 0.80, 0.28, 1.0), emission_strength=0.45,
    )
    cm.assign_mat(orb, orb_mat)
    cm.kf_scale(orb, 1, (0.72, 0.72, 0.72))
    cm.kf_scale(orb, mid, (0.95, 0.95, 0.95))
    cm.kf_scale(orb, f_count, (1.12, 1.12, 1.12))
    cm.set_bezier_ease(orb, "BEZIER", "EASE_IN_OUT")

    # Smartphone PBR abajo
    phone, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Smartphone", loc=(0.0, 0.0, 0.06), scale=1.22)
    if phone is not None:
        phone.rotation_euler = (math.radians(-68), 0.0, math.radians(12))

    # Brújula de latón PBR revelándose en la segunda mitad
    comp, col = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Compass", loc=(0.0, 0.0, 0.82), scale=1.18)
    if comp is not None:
        cm.kf_scale(comp, 1, (0.001, 0.001, 0.001))
        cm.kf_scale(comp, max(1, mid - 8), (0.001, 0.001, 0.001))
        cm.kf_scale(comp, min(f_count, mid + 18), (1.18, 1.18, 1.18))
        cm.kf_rot(comp, mid, (math.radians(58), 0.0, math.radians(-28)))
        cm.kf_rot(comp, f_count, (math.radians(46), 0.0, math.radians(18)))
        cm.set_bezier_ease(comp, "BEZIER", "EASE_IN_OUT")
    needle = cm.find_obj_by_prefix(col, "Solo_Compass_Needle")
    if needle:
        dest = math.radians(-18.0)
        for f in range(mid, f_count + 1, 3):
            t = (f - mid) / 30.0
            ang = dest + math.radians(68.0) * math.exp(-1.3 * t) * math.cos(5.8 * t)
            cm.kf_rot(needle, f, (0.0, 0.0, ang))


def _build_scene(f_count: int):
    cm.setup_world_night(bg_strength=0.30, refl_strength=0.45)
    cm.add_starfield_sky(100, y_min=16.0, y_max=34.0, z_min=0.5, z_max=15.0)
    _build_volumetric_haze(f_count)

    # Suelo oscuro reflectivo
    bpy.ops.mesh.primitive_plane_add(size=42.0, location=(0.0, 2.0, -0.02))
    floor = bpy.context.active_object
    cm.assign_mat(floor, cm.make_pbr_mat(
        "R071_ObsFloor", (0.012, 0.016, 0.034, 1.0), metallic=0.32, roughness=0.20, coat=0.52
    ))

    _build_notification_stream(f_count)
    _build_crystal_funnel_and_compass(f_count)

    # Luces frías de incertidumbre + haz dorado volumétrico que despeja la niebla
    cm.add_light("CoolNoiseFill", "AREA", (-3.8, -1.5, 3.0), 420, (0.34, 0.56, 1.0),
                 size=3.6, target=(0.0, 0.0, 1.6), glossy=False)
    cm.add_light("VioletBack", "AREA", (3.6, 2.8, 3.2), 380, (0.64, 0.36, 1.0),
                 size=2.8, target=(0.0, 0.0, 1.8), glossy=True)

    beam_d = bpy.data.lights.new("GoldenClarityBeam", type="SPOT")
    beam_d.color = (1.0, 0.80, 0.34)
    beam_d.spot_size = math.radians(34.0)
    beam_d.spot_blend = 0.55
    beam_d.energy = 120.0
    beam = bpy.data.objects.new("GoldenClarityBeam", beam_d)
    bpy.context.collection.objects.link(beam)
    beam.location = (1.8, -1.6, 6.2)
    direction = (0.0 - 1.8, 0.0 - (-1.6), 1.3 - 6.2)
    from mathutils import Vector
    beam.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    beam_d.keyframe_insert(data_path="energy", frame=1)
    beam_d.energy = 900.0
    beam_d.keyframe_insert(data_path="energy", frame=max(2, int(f_count * 0.45)))
    beam_d.energy = 3800.0
    beam_d.keyframe_insert(data_path="energy", frame=f_count)

    # Cámara 38mm f/2.8: Dolly In hacia la esfera + Orbit suave revelando la brújula
    cam, tgt = cm.make_camera(lens=38.0, fstop=2.8, loc=(0.55, -5.8, 2.35), target=(0.0, 0.0, 1.55))
    cm.kf_loc(cam, 1, (0.65, -6.15, 2.48))
    cm.kf_loc(cam, f_count // 2, (0.15, -4.65, 1.88))
    cm.kf_loc(cam, f_count, (-1.15, -4.15, 1.72))
    cm.kf_loc(tgt, 1, (0.0, 0.0, 1.68))
    cm.kf_loc(tgt, f_count, (0.0, 0.0, 1.15))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 480)))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    r061._configure_cinema_eevee(
        scene,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        out_path=args.out,
        test_frame=args.test_frame,
    )
    _build_scene(f_count)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
