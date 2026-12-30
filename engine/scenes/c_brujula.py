#!/usr/bin/env python3
"""
engine/scenes/c_brujula.py — Escenas C y D:
  C) Entra una mano con brújula náutica de latón (tapa con bisagra abre con Follow Through,
     Rack Focus del fondo a la brújula).
  D) Match Cut a vista cenital de carta náutica crema; destino oculto bajo niebla;
     aguja con oscilación amortiguada real a(t) = dest + A * exp(-k*t) * cos(w*t);
     ruta punteada que se dibuja (Curve bevel_factor_end 0 -> 1).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--test-frame", type=int, default=-1)
    p.add_argument("--part", choices=["C", "D"], default="C")
    return p.parse_args(argv)


def _add_uv_plane(name, w, h, loc, mat):
    import bmesh
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v1 = bm.verts.new((-w / 2, -h / 2, 0))
    v2 = bm.verts.new((w / 2, -h / 2, 0))
    v3 = bm.verts.new((w / 2, h / 2, 0))
    v4 = bm.verts.new((-w / 2, h / 2, 0))
    f = bm.faces.new((v1, v2, v3, v4))
    uvl = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uvl].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    bpy.context.collection.objects.link(o)
    cm.assign_mat(o, mat)
    return o


def build_c(scene, f_count, fps):
    cm.setup_world_night(bg_strength=0.36, refl_strength=0.38)
    hand_root, col = cm.load_blend_collection(cm.HERO_BLEND, "Prop_HandWithCompass", loc=(0, 0, 0), scale=1.35)

    # Entrada de mano (Match Move suave con Ease Out)
    cm.kf_loc(hand_root, 1, (-0.18, -1.65, -0.95))
    cm.kf_loc(hand_root, max(4, int(f_count * 0.42)), (0.0, 0.0, 0.0))
    cm.kf_loc(hand_root, f_count, (0.0, 0.12, 0.06))
    cm.kf_rot(hand_root, 1, (math.radians(28), -0.18, -0.25))
    cm.kf_rot(hand_root, max(4, int(f_count * 0.42)), (math.radians(10), 0.0, 0.0))
    cm.kf_rot(hand_root, f_count, (math.radians(6), 0.02, 0.04))
    cm.set_bezier_ease(hand_root, 'BEZIER', 'EASE_OUT')

    # Tapa con bisagra: abre con Follow Through (ligero sobre-giro + asentamiento)
    lid = cm.find_obj_by_prefix(col, "Hand_Compass_Lid")
    if lid:
        f_open = max(3, int(f_count * 0.24))
        cm.kf_rot(lid, 1, (0.0, 0.0, 0.0))
        cm.kf_rot(lid, f_open, (0.0, 0.0, 0.0))
        cm.kf_rot(lid, f_open + 14, (math.radians(-116), 0.0, 0.0))
        cm.kf_rot(lid, f_open + 22, (math.radians(-104), 0.0, 0.0))
        cm.kf_rot(lid, f_open + 28, (math.radians(-108), 0.0, 0.0))
        cm.set_bezier_ease(lid, 'BEZIER', 'EASE_IN_OUT')

    # Aguja empieza a oscilar
    needle = cm.find_obj_by_prefix(col, "Hand_Compass_Needle")
    if needle:
        for f in range(1, f_count + 1, 3):
            t = (f - 1) / float(fps)
            ang = math.radians(-16) + math.radians(62) * math.exp(-1.1 * t) * math.cos(5.8 * t)
            cm.kf_rot(needle, f, (0, 0, ang))

    # Luz cálida de conocimiento sobre el latón + fondo frío oceánico
    cm.setup_lighting_warm(center=(0, 0, 0.15), scale=0.82)
    cam, _ = cm.make_camera(lens=52.0, fstop=2.8, loc=(0.22, -2.55, 2.05), target=(0.0, 0.08, 0.18))
    # Rack Focus: del mar lejano (8.0m) -> brújula en la mano (3.1m)
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = 7.5
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=1)
    cam.data.dof.focus_distance = 3.1
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=max(4, int(f_count * 0.45)))
    cm.kf_loc(cam, 1, (0.22, -2.55, 2.05))
    cm.kf_loc(cam, f_count, (0.05, -2.05, 1.88))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')


def build_d(scene, f_count, fps):
    cm.setup_world_studio_warm(bg_color=(0.03, 0.04, 0.06, 1.0), refl_strength=0.35)
    chart_mat = cm.make_image_mat("NauticalChartMat", cm.GEN_DIR / "nautical_chart_2k.png", roughness=0.76)
    _add_uv_plane("NauticalChart", 4.2, 6.3, (0, 0, 0), chart_mat)

    # Brújula posada sobre la esquina inferior izquierda de la carta
    comp, col = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Compass", loc=(-0.72, -1.05, 0.08), scale=1.08)
    lid = cm.find_obj_by_prefix(col, "Solo_Compass_Lid")
    if lid:
        lid.rotation_euler = (math.radians(-110), 0.0, 0.0)

    # Aguja con oscilación amortiguada exacta: a(t) = dest + A * exp(-k*t) * cos(w*t)
    needle = cm.find_obj_by_prefix(col, "Solo_Compass_Needle")
    dest = math.radians(-28.0)  # apunta hacia el rumbo noreste
    if needle:
        for f in range(1, f_count + 1, 2):
            t = (f - 1) / float(fps)
            ang = dest + math.radians(78.0) * math.exp(-1.55 * t) * math.cos(7.2 * t)
            cm.kf_rot(needle, f, (0, 0, ang))

    # Ruta punteada / sólida draw-on hacia el destino en niebla (Curve bevel_factor_end 0 -> 1)
    curve_data = bpy.data.curves.new("RouteCurve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.026
    curve_data.bevel_resolution = 4
    spl = curve_data.splines.new('BEZIER')
    pts = [(-0.22, -0.62, 0.06), (0.08, -0.10, 0.06), (0.36, 0.58, 0.06), (0.76, 1.32, 0.06)]
    spl.bezier_points.add(len(pts) - 1)
    for bp, p in zip(spl.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    curve_data.bevel_factor_start = 0.0
    curve_data.bevel_factor_end = 0.02
    curve_data.keyframe_insert(data_path="bevel_factor_end", frame=max(1, int(f_count * 0.12)))
    curve_data.bevel_factor_end = 1.0
    curve_data.keyframe_insert(data_path="bevel_factor_end", frame=max(4, int(f_count * 0.80)))
    route_obj = bpy.data.objects.new("RouteDrawOn", curve_data)
    bpy.context.collection.objects.link(route_obj)
    cm.assign_mat(route_obj, cm.make_pbr_mat("RouteInk", (0.58, 0.08, 0.10, 1.0), roughness=0.45, emission=(0.68, 0.10, 0.12, 1.0), emission_strength=0.25))

    # Punta de flecha que aparece al final del trazado
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.14, depth=0.28, location=(0.76, 1.36, 0.07), rotation=(-math.pi / 2, 0, math.radians(-26)))
    arr = bpy.context.active_object
    cm.assign_mat(arr, cm.make_pbr_mat("RouteArrow", (0.96, 0.76, 0.16, 1.0), roughness=0.35, emission=(0.96, 0.76, 0.16, 1.0), emission_strength=0.55))
    cm.kf_scale(arr, 1, (0.001, 0.001, 0.001))
    cm.kf_scale(arr, max(2, int(f_count * 0.70)), (0.001, 0.001, 0.001))
    cm.kf_scale(arr, max(4, int(f_count * 0.82)), (1.0, 1.0, 1.0))

    # Iluminación cálida documental cenital
    cm.setup_lighting_warm(center=(0, 0.1, 0.0), scale=1.15)
    cam, tgt = cm.make_camera(lens=50.0, fstop=5.6, loc=(0.0, -0.85, 5.85), target=(0.0, 0.1, 0.0))
    cm.kf_loc(cam, 1, (-0.18, -1.05, 5.6))
    cm.kf_loc(cam, f_count, (0.12, -0.45, 6.15))
    cm.kf_loc(tgt, f_count, (0.08, 0.25, 0.0))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 88)))
    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)
    if args.part == "C":
        build_c(scene, f_count, args.fps)
    else:
        build_d(scene, f_count, args.fps)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
