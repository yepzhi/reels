#!/usr/bin/env python3
"""
engine/scenes/r06_1_intro3d.py — Intro SUPER-3D PBR para `0.6_reel1` (Blender 5.0.1).
Inspirado en la cinematografía de `0.4` (océano real + faro + luz volumétrica):
  --part 1 (0.00 -> 8.85 s): Globo terráqueo (`Prop_Globe`) flotando sobre mar nocturno
                             oscuro con aro ecuatorial cian/dorado y campo estelar (Dolly In).
  --part 2 (8.60 -> 17.90 s): Barco (`Prop_Sailboat` + `Prop_StemKid`) en oleaje real
                             (`Ocean Modifier`) + faro (`Prop_Lighthouse`) barriendo haz
                             dorado volumétrico + 3 esferas orbitales (clima, agua, energía).
CERO madera, CERO texto quemado.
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


def _add_dark_ocean(f_count: int, y_loc: float = 6.0, res: int = 8, size: int = 34):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, y_loc, 0.0))
    sea = bpy.context.active_object
    om = sea.modifiers.new("Ocean", type='OCEAN')
    om.geometry_mode = 'GENERATE'
    om.resolution = res
    om.spatial_size = size
    om.choppiness = 0.92
    om.wave_scale = 0.62
    om.time = 1.5
    om.keyframe_insert(data_path="time", frame=1)
    om.time = 4.6
    om.keyframe_insert(data_path="time", frame=f_count)
    cm.assign_mat(sea, cm.make_pbr_mat("R06_DarkSea", (0.004, 0.016, 0.044, 1.0), metallic=0.14, roughness=0.11))
    return sea


def build_part1(f_count: int):
    cm.setup_world_night(bg_strength=0.32, refl_strength=0.42)
    cm.add_starfield_sky(82, y_min=16.0, y_max=30.0, z_min=2.0, z_max=15.0)
    _add_dark_ocean(f_count, y_loc=6.5, res=8, size=34)

    # Globo terráqueo real flotando sobre el mar oscuro
    globe, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Globe", loc=(0.0, 0.4, 1.62), scale=1.52)
    for fi in range(1, f_count + 1, 10):
        u = (fi - 1) / max(1, f_count - 1)
        cm.kf_loc(globe, fi, (0.0, 0.4, 1.62 + math.sin(u * math.pi * 2.0) * 0.09))
        cm.kf_rot(globe, fi, (math.radians(10.0), 0.0, math.radians(78.0 * u)))
    cm.set_bezier_ease(globe, 'BEZIER', 'EASE_IN_OUT')

    # Dos aros orbitales finos (cian + dorado)
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=14, major_radius=1.42, minor_radius=0.016,
        location=(0.0, 0.4, 1.65), rotation=(math.radians(76), math.radians(12), 0.0),
    )
    ring1 = bpy.context.active_object
    cm.smooth(ring1)
    cm.assign_mat(ring1, cm.make_pbr_mat("OrbCyan06", (0.22, 0.74, 0.97, 1.0), emission=(0.22, 0.74, 0.97, 1.0), emission_strength=2.2))
    cm.kf_rot(ring1, 1, (math.radians(76), math.radians(12), 0.0))
    cm.kf_rot(ring1, f_count, (math.radians(76), math.radians(12), math.radians(55)))

    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=14, major_radius=1.74, minor_radius=0.013,
        location=(0.0, 0.4, 1.65), rotation=(math.radians(66), math.radians(-18), 0.0),
    )
    ring2 = bpy.context.active_object
    cm.smooth(ring2)
    cm.assign_mat(ring2, cm.make_pbr_mat("OrbGold06", (0.98, 0.80, 0.16, 1.0), emission=(0.98, 0.80, 0.16, 1.0), emission_strength=1.9))
    cm.kf_rot(ring2, 1, (math.radians(66), math.radians(-18), 0.0))
    cm.kf_rot(ring2, f_count, (math.radians(66), math.radians(-18), math.radians(-48)))

    cm.add_light("KeyWarm06", 'AREA', (-3.2, -3.2, 3.2), 620, (1.0, 0.86, 0.62), size=3.2, target=(0.0, 0.4, 1.65))
    cm.add_light("RimCyan06", 'AREA', (3.0, 2.8, 3.0), 460, (0.28, 0.78, 1.0), size=3.0, target=(0.0, 0.4, 1.65))
    cm.add_light("WaterBounce06", 'AREA', (0.0, -2.5, 0.4), 180, (0.20, 0.62, 0.96), size=3.5, target=(0.0, 0.4, 1.65))

    cam, tgt = cm.make_camera(lens=38.0, fstop=3.4, loc=(0.35, -6.2, 2.15), target=(0.0, 0.4, 1.55))
    cm.kf_loc(cam, 1, (0.45, -6.65, 2.25))
    cm.kf_loc(cam, f_count, (-0.30, -5.05, 1.85))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def build_part2(f_count: int):
    cm.setup_world_night(bg_strength=0.36, refl_strength=0.28)
    cm.add_starfield_sky(95, y_min=18.0, y_max=34.0, z_min=2.5, z_max=16.0)
    _add_dark_ocean(f_count, y_loc=8.0, res=8, size=36)

    # Islotes costeros con luces cálidas de comunidad
    rk_mat = cm.make_pbr_mat("R06_IsletRock", (0.10, 0.13, 0.18, 1.0), roughness=0.88)
    cb_glow = cm.make_pbr_mat("R06_CabinLight", (1.0, 0.82, 0.40, 1.0), emission=(1.0, 0.82, 0.40, 1.0), emission_strength=2.8)
    for ix, iy, isz in [(-5.4, 13.8, 1.4), (5.8, 13.2, 1.25)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=isz, location=(ix, iy, -0.4))
        il = bpy.context.active_object
        il.scale = (1.6, 1.1, 0.72)
        cm.assign_mat(il, rk_mat)
        bpy.ops.mesh.primitive_cube_add(size=0.24, location=(ix, iy - 0.2, 0.58))
        cb = bpy.context.active_object
        cm.assign_mat(cb, cb_glow)

    # Barco de vela + STEMKid mecido suavemente en el oleaje
    boat, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Sailboat", loc=(-0.75, 0.0, 0.0), scale=1.02)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_StemKid", parent=boat, loc=(0.0, -0.45, 0.36), scale=0.64)
    for fi in range(1, f_count + 1, 14):
        t = fi / 30.0
        cm.kf_rot(boat, fi, (math.sin(t * 1.4) * 0.05, math.cos(t * 1.1) * 0.07, 0.34))

    # Faro real con haz dorado volumétrico girando sobre el océano
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_Lighthouse", loc=(3.0, 7.6, 0.0), scale=1.08)
    beam_piv = bpy.data.objects.new("LighthouseSweep06", None)
    bpy.context.collection.objects.link(beam_piv)
    beam_piv.location = (3.0, 7.6, 4.65)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.10, radius2=1.95, depth=13.5, location=(-6.75, 0, 0), rotation=(0, -math.pi / 2, 0))
    bm = bpy.context.active_object
    bm.parent = beam_piv
    cm.assign_mat(bm, cm.make_pbr_mat("R06_LHVolCone", (1.0, 0.88, 0.48, 1.0), alpha=0.16, emission=(1.0, 0.86, 0.44, 1.0), emission_strength=2.3))
    cm.kf_rot(beam_piv, 1, (0, 0, math.radians(-14)))
    cm.kf_rot(beam_piv, f_count // 2, (0, 0, math.radians(32)))
    cm.kf_rot(beam_piv, f_count, (0, 0, math.radians(16)))
    cm.set_bezier_ease(beam_piv, 'BEZIER', 'EASE_IN_OUT')

    cm.add_light("R06_LHSpot", 'SPOT', (3.0, 7.6, 4.65), 14500, (1.0, 0.88, 0.56), size=0.6, target=(-0.75, 0.0, 1.2), spot_deg=36)

    # 3 esferas orbitales sutiles: calentamiento (ámbar), agua limpia (cian), energía sostenible (esmeralda)
    orb_specs = [
        ("OrbClimate", (-2.1, 2.2, 2.65), (1.0, 0.56, 0.18, 1.0)),
        ("OrbWater", (0.15, 2.9, 3.35), (0.22, 0.78, 1.0, 1.0)),
        ("OrbEnergy", (1.85, 2.0, 2.35), (0.20, 0.88, 0.58, 1.0)),
    ]
    for oname, oloc, ocol in orb_specs:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.22, location=oloc)
        ob = bpy.context.active_object
        ob.name = oname
        cm.smooth(ob)
        cm.assign_mat(ob, cm.make_pbr_mat(f"{oname}Mat", ocol, emission=ocol, emission_strength=2.2))
        cm.kf_loc(ob, 1, (oloc[0], oloc[1], oloc[2] - 0.18))
        cm.kf_loc(ob, f_count // 2, (oloc[0], oloc[1], oloc[2] + 0.18))
        cm.kf_loc(ob, f_count, (oloc[0], oloc[1], oloc[2] - 0.06))
        cm.set_bezier_ease(ob, 'BEZIER', 'EASE_IN_OUT')

    cm.setup_lighting_cool(center=(0.2, 2.0, 1.4), scale=1.2)
    cam, tgt = cm.make_camera(lens=35.0, fstop=3.6, loc=(-1.3, -7.6, 1.85), target=(0.3, 2.0, 1.55))
    cm.kf_loc(cam, 1, (-1.3, -7.6, 1.85))
    cm.kf_loc(cam, f_count, (-0.35, -8.5, 4.95))
    cm.kf_loc(tgt, f_count, (0.75, 4.2, 2.15))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 266)))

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
