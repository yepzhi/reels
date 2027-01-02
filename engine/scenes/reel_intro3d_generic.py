#!/usr/bin/env python3
"""
engine/scenes/reel_intro3d_generic.py — Intro 3D PBR vertical universal (1080×1920 @ 24 spp)
para CUALQUIER Reel del catálogo usando `gold_standard_v4_final` (Blender 5.0.1 EEVEE Next).

Lee `engine/gold_guides_cap0_cap1.json` para obtener `part1_asset`, `part2_asset` y `accent`
del módulo, y renderiza una escena cinematográfica real con:
  - Raytracing EEVEE Next + Motion Blur + `AgX - Punchy`
  - Fondo nocturno HDRI/estelar + niebla volumétrica sutil + partículas de luz
  - Props PBR reales desde `hero_props.blend` o cuerpos cósmicos procedurales (`PLANET_RING`, `STAR_CORE`, `WAVE_FIELD`, `BLACKHOLE`)
  - Transición suave entre Plano 1 (`Dolly In`) y Plano 2 (`Orbit` + `Rack Focus`)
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
import yt_intro3d_generic as ytg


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
    p.add_argument("--module", default="0.7")
    p.add_argument("--slot", default="1")
    return p.parse_args(argv)


def _add_ambient_dust(accent_rgba, f_count: int, count: int = 34):
    """Partículas flotantes sutiles con leve emisión para dar profundidad cinematográfica."""
    rng = random.Random(hash((f_count, count)) & 0xFFFF)
    dust_mat = cm.make_pbr_mat(
        "ReelGenDust", color=accent_rgba, roughness=0.25,
        emission=accent_rgba, emission_strength=3.4,
    )
    root = bpy.data.objects.new("AmbientDustRoot", None)
    bpy.context.collection.objects.link(root)
    for _ in range(count):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=8, ring_count=6,
            radius=rng.uniform(0.014, 0.036),
            location=(rng.uniform(-2.6, 2.6), rng.uniform(-1.2, 3.8), rng.uniform(0.2, 3.4)),
        )
        sp = bpy.context.active_object
        sp.parent = root
        cm.assign_mat(sp, dust_mat)
    cm.kf_loc(root, 1, (0.0, 0.0, -0.25))
    cm.kf_loc(root, f_count, (0.18, 0.0, 0.55))
    cm.set_bezier_ease(root, "BEZIER", "EASE_IN_OUT")


def _add_volumetric_atmosphere(accent_rgba):
    """Niebla volumétrica ligera para profundidad y halos alrededor de los objetos PBR."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 4.0, 2.6))
    fog = bpy.context.active_object
    fog.name = "VolumetricMist"
    fog.scale = (14.0, 14.0, 8.0)
    mat = bpy.data.materials.new("ReelGenVolFog")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (
        0.18 + accent_rgba[0] * 0.28,
        0.24 + accent_rgba[1] * 0.28,
        0.42 + accent_rgba[2] * 0.30,
        1.0,
    )
    pv.inputs["Density"].default_value = 0.014
    pv.inputs["Anisotropy"].default_value = 0.45
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    cm.assign_mat(fog, mat)


def _animate_swap(obj, show_start: int, show_end: int, f_count: int):
    """Controla la visibilidad y escala suave de un objeto (o raíz de colección) entre frames."""
    if obj is None:
        return
    base_s = tuple(obj.scale)
    if show_start <= 1:
        cm.kf_scale(obj, 1, base_s)
    else:
        cm.kf_scale(obj, 1, (0.001, 0.001, 0.001))
        cm.kf_scale(obj, max(1, show_start - 10), (0.001, 0.001, 0.001))
        cm.kf_scale(obj, min(f_count, show_start + 8), base_s)
    if show_end < f_count:
        cm.kf_scale(obj, max(1, show_end - 8), base_s)
        cm.kf_scale(obj, min(f_count, show_end + 6), (0.001, 0.001, 0.001))
    cm.set_bezier_ease(obj, "BEZIER", "EASE_IN_OUT")


def _build_scene(mod_id: str, f_count: int):
    p1_asset, p2_asset, accent_name = ytg._load_guide_visual(mod_id)
    accent_rgba = ytg.ACCENT_RGB.get(accent_name, ytg.ACCENT_RGB["cyan"])
    gold_rgba = ytg.ACCENT_RGB["gold"]
    mid = max(24, int(f_count * 0.50))

    cm.setup_world_night(bg_strength=0.34, refl_strength=0.42)
    cm.add_starfield_sky(95, y_min=16.0, y_max=34.0, z_min=0.5, z_max=14.0)
    _add_volumetric_atmosphere(accent_rgba)
    _add_ambient_dust(accent_rgba, f_count, count=36)

    # Plano suelo reflectivo oscuro sutil (sin madera, puro estudio PBR espacial)
    bpy.ops.mesh.primitive_plane_add(size=42.0, location=(0.0, 2.0, -0.02))
    floor = bpy.context.active_object
    cm.assign_mat(floor, cm.make_pbr_mat(
        "ReelGenFloor", (0.012, 0.018, 0.036, 1.0), metallic=0.35, roughness=0.22, coat=0.45
    ))

    # Aro orbital decorativo fino ligado al acento del módulo
    ytg._add_minimal_ring(radius=1.78, loc=(0.0, 0.0, 1.05), accent_rgba=accent_rgba, f_count=f_count)

    # Plano 1 hero PBR
    hero1, _ = ytg._load_prop_or_cosmic(p1_asset, accent_rgba, f_count, loc=(0.0, 0.0, 0.14), scale=1.42)
    if hero1 is not None:
        cm.kf_rot(hero1, 1, (0.0, 0.0, math.radians(-18)))
        cm.kf_rot(hero1, mid, (0.0, 0.0, math.radians(32)))
        cm.set_bezier_ease(hero1, "BEZIER", "EASE_IN_OUT")
        _animate_swap(hero1, 1, mid, f_count)

    # Plano 2 hero PBR (si es distinto o para dar cambio de plano claro)
    if p2_asset and p2_asset != p1_asset:
        hero2, _ = ytg._load_prop_or_cosmic(p2_asset, gold_rgba, f_count, loc=(0.0, 0.0, 0.16), scale=1.38)
        if hero2 is not None:
            cm.kf_rot(hero2, mid, (0.0, 0.0, math.radians(24)))
            cm.kf_rot(hero2, f_count, (0.0, 0.0, math.radians(-22)))
            cm.set_bezier_ease(hero2, "BEZIER", "EASE_IN_OUT")
            _animate_swap(hero2, mid, f_count, f_count)

    # Iluminación Three-Point cinematográfica
    cm.add_light("KeyWarm", "AREA", (3.2, -3.2, 3.6), 540, (1.0, 0.88, 0.72),
                 size=2.6, target=(0.0, 0.0, 0.9), glossy=True)
    cm.add_light("FillAccent", "AREA", (-3.4, -1.8, 2.2), 360, accent_rgba[:3],
                 size=3.0, target=(0.0, 0.0, 0.9), glossy=False)
    cm.add_light("RimBack", "SPOT", (0.2, 4.4, 3.8), 1150, (0.72, 0.88, 1.0),
                 size=1.8, target=(0.0, 0.0, 0.9), spot_deg=48, glossy=True)

    # Cámara vertical 42mm f/2.8: Dolly In → Orbit suave
    cam, tgt = cm.make_camera(lens=42.0, fstop=2.8, loc=(0.45, -5.6, 2.15), target=(0.0, 0.0, 1.02))
    cm.kf_loc(cam, 1, (0.55, -5.85, 2.25))
    cm.kf_loc(cam, mid, (-0.18, -4.35, 1.78))
    cm.kf_loc(cam, f_count, (-1.15, -4.65, 2.18))
    cm.kf_loc(tgt, 1, (0.0, 0.0, 1.02))
    cm.kf_loc(tgt, f_count, (0.0, 0.0, 0.98))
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
    _build_scene(str(args.module), f_count)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
