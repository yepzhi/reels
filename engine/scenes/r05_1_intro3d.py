#!/usr/bin/env python3
"""
engine/scenes/r05_1_intro3d.py — Intro 3D REAL y minimalista para 0.5_reel1 (Blender 5.0.1).
1–2 objetos focales por plano, CERO madera, CERO clutter, CERO texto quemado.

  --part 1: Matraz Erlenmeyer único cuyo líquido cambia suavemente de verde esmeralda (vida)
            a rojo carmesí (riesgo) dentro de un aro cian/ámbar minimalista.
  --part 2: Balanza ética minimalista en equilibrio delicado sobre pedestal obsidiana.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm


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
    p.add_argument("--part", choices=["1", "2"], default="1")
    return p.parse_args(argv)


def build_part1(f_count: int):
    cm.setup_world_night(bg_strength=0.28, refl_strength=0.45)
    cm.add_starfield_sky(54, y_min=16.0, y_max=28.0, z_min=-1.5, z_max=10.5)

    flask, col = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Erlenmeyer", loc=(0.0, 0.0, -0.15), scale=1.26)
    for f in range(1, f_count + 1, 8):
        u = (f - 1) / max(1, f_count - 1)
        cm.kf_loc(flask, f, (0.0, 0.0, -0.15 + math.sin(u * math.pi * 2.0) * 0.08))
        cm.kf_rot(flask, f, (0.04 * math.sin(u * 2.5), 0.0, math.radians(52.0 * u)))
    cm.set_bezier_ease(flask, 'BEZIER', 'EASE_IN_OUT')

    # Aro minimalista que cambia de esmeralda a carmesí
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=16, major_radius=1.10, minor_radius=0.017,
        location=(0.0, 0.55, 0.42), rotation=(math.pi / 2, 0.0, 0.0),
    )
    ring = bpy.context.active_object
    cm.smooth(ring)
    r_mat = cm.make_pbr_mat("DualRingMat", (0.20, 0.83, 0.60, 1.0), emission=(0.20, 0.83, 0.60, 1.0), emission_strength=2.3)
    bsdf = r_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.20, 0.83, 0.60, 1.0)
        bsdf.inputs["Emission Color"].keyframe_insert("default_value", frame=1)
        bsdf.inputs["Emission Color"].default_value = (0.20, 0.83, 0.60, 1.0)
        bsdf.inputs["Emission Color"].keyframe_insert("default_value", frame=int(f_count * 0.40))
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.28, 0.34, 1.0)
        bsdf.inputs["Emission Color"].keyframe_insert("default_value", frame=int(f_count * 0.72))
        bsdf.inputs["Emission Color"].default_value = (0.98, 0.80, 0.16, 1.0)
        bsdf.inputs["Emission Color"].keyframe_insert("default_value", frame=f_count)
    cm.assign_mat(ring, r_mat)

    # Split lighting: emerald left vs crimson right
    cm.add_light("KeyGreen", 'AREA', (-3.2, -3.0, 2.2), 480, (0.22, 0.90, 0.64), size=2.8, target=(0, 0, 0.45))
    cm.add_light("KeyRed", 'AREA', (3.2, -2.8, 2.2), 480, (1.0, 0.30, 0.36), size=2.8, target=(0, 0, 0.45))
    cm.add_light("RimSoft", 'AREA', (0.0, 3.0, 2.4), 300, (0.88, 0.92, 1.0), size=3.0, target=(0, 0, 0.45), glossy=False)

    cam, tgt = cm.make_camera(lens=42.0, fstop=3.2, loc=(0.15, -5.45, 0.75), target=(0.0, 0.0, 0.42))
    cm.kf_loc(cam, 1, (0.20, -5.65, 0.80))
    cm.kf_loc(cam, f_count, (-0.18, -5.15, 0.68))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def build_part2(f_count: int):
    cm.setup_world_night(bg_strength=0.26, refl_strength=0.45)
    cm.add_starfield_sky(44, y_min=16.0, y_max=28.0, z_min=0.0, z_max=10.0)

    # Pedestal obsidiana mate (CERO madera)
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=1.28, depth=0.10, location=(0.0, 0.0, 0.0))
    ped = bpy.context.active_object
    cm.smooth(ped)
    cm.assign_mat(ped, cm.make_pbr_mat("ObsPed05", (0.024, 0.036, 0.064, 1.0), metallic=0.16, roughness=0.24, coat=0.45))
    bpy.ops.mesh.primitive_torus_add(major_segments=72, minor_segments=12, major_radius=1.288, minor_radius=0.010, location=(0.0, 0.0, 0.048))
    cm.assign_mat(bpy.context.active_object, cm.make_pbr_mat("ObsRim05", (0.98, 0.80, 0.16, 1.0), emission=(0.98, 0.80, 0.16, 1.0), emission_strength=2.0))

    brass = cm.make_pbr_mat("BrushedBrass05", (0.92, 0.72, 0.28, 1.0), metallic=0.92, roughness=0.26)
    emerald_m = cm.make_pbr_mat("OrbEmerald05", (0.20, 0.83, 0.60, 1.0), roughness=0.18, emission=(0.20, 0.83, 0.60, 1.0), emission_strength=1.5)
    crimson_m = cm.make_pbr_mat("OrbCrimson05", (1.0, 0.30, 0.36, 1.0), roughness=0.18, emission=(1.0, 0.30, 0.36, 1.0), emission_strength=1.5)

    # Columna y pivote de la balanza ética
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.045, depth=1.18, location=(0.0, 0.0, 0.64))
    cm.assign_mat(bpy.context.active_object, brass)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.09, location=(0.0, 0.0, 1.24))
    pivot = bpy.context.active_object
    cm.assign_mat(pivot, brass)

    # Barra con 2 esferas opuestas (emparentadas a empty pivote)
    arm_empty = bpy.data.objects.new("BalancePivot", None)
    arm_empty.location = (0.0, 0.0, 1.24)
    bpy.context.collection.objects.link(arm_empty)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.028, depth=1.78, location=(0.0, 0.0, 0.0), rotation=(0.0, math.pi / 2, 0.0))
    bar = bpy.context.active_object
    cm.assign_mat(bar, brass)
    bar.parent = arm_empty

    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.22, location=(-0.82, 0.0, -0.34))
    s_l = bpy.context.active_object
    cm.smooth(s_l)
    cm.assign_mat(s_l, emerald_m)
    s_l.parent = arm_empty

    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.22, location=(0.82, 0.0, -0.34))
    s_r = bpy.context.active_object
    cm.smooth(s_r)
    cm.assign_mat(s_r, crimson_m)
    s_r.parent = arm_empty

    for sx in (-0.82, 0.82):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.010, depth=0.34, location=(sx, 0.0, -0.17))
        cm.assign_mat(bpy.context.active_object, brass)
        bpy.context.active_object.parent = arm_empty

    # Oscilación amortiguada hasta equilibrio ético perfecto (0°)
    for f in range(1, f_count + 1, 4):
        t = (f - 1) / max(1, f_count - 1)
        ang = math.radians(22.0) * math.exp(-2.8 * t) * math.cos(t * math.pi * 4.5)
        cm.kf_rot(arm_empty, f, (0.0, ang, 0.0))
    cm.set_bezier_ease(arm_empty, 'BEZIER', 'EASE_IN_OUT')

    cm.setup_lighting_warm(center=(0.0, 0.0, 0.82), scale=0.88)
    cm.add_light("CoolBack05", 'AREA', (-2.4, 2.8, 2.0), 300, (0.28, 0.78, 1.0), size=2.4, target=(0, 0, 0.75), glossy=False)

    cam, tgt = cm.make_camera(lens=44.0, fstop=3.0, loc=(0.52, -4.65, 1.38), target=(0.0, 0.0, 0.84))
    cm.kf_loc(cam, 1, (0.58, -4.75, 1.44))
    cm.kf_loc(cam, f_count, (-0.36, -4.25, 1.24))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 215)))
    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)
    if args.part == "1":
        build_part1(f_count)
    else:
        build_part2(f_count)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
