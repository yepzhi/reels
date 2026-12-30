#!/usr/bin/env python3
"""
engine/scenes/h_instrumentos.py — Escena H:
  "No es un ritual aburrido para memorizar en clase; es la herramienta más confiable..."
  Pizarrón con los 4 pasos memorizados; las tarjetas se desprenden con caída keyframeada estable
  y revelan un Hero Shot con Dolly In de instrumentos reales: microscopio, telescopio y matraz.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy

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
    return p.parse_args(argv)


def _uv_plane(name, w, h, loc, rot, img_path):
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
    o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    cm.assign_mat(o, cm.make_image_mat(f"{name}_Mat", img_path, roughness=0.62))
    return o


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(16, int(spec.get("frame_count", 110)))
    f_drop = max(6, int(f_count * 0.22))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_studio_warm()
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    # Mesa escolar roble miel PBR + fondo real de salón STEM
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.15))
    table = bpy.context.active_object
    table.scale = (12.0, 7.0, 0.30)
    cm.assign_mat(table, cm.make_rich_oak_desk_mat("H_OakDesk"))
    cm.add_lab_backdrop(width=18.0, y_wall=3.4, z_base=-0.2)

    # Pizarrón de fondo que se retira / baja ligeramente al revelar instrumentos
    board = _uv_plane("Chalkboard", 3.6, 2.3, (0, 1.9, 1.35), (math.pi / 2, 0, 0), cm.GEN_DIR / "chalkboard_steps.png")
    cm.kf_loc(board, 1, (0, 1.05, 1.35))
    cm.kf_loc(board, f_drop + 10, (0, 1.05, 1.35))
    cm.kf_loc(board, min(f_count, f_drop + 32), (0, 1.85, 3.6))
    cm.set_bezier_ease(board, 'BEZIER', 'EASE_IN_OUT')

    # 4 tarjetas memorizadas que se desprenden y caen con gravedad keyframeada
    card_pos = [(-0.82, 0.96, 1.48), (0.82, 0.96, 1.48), (-0.82, 0.96, 0.90), (0.82, 0.96, 0.90)]
    for idx, (cx, cy, cz) in enumerate(card_pos, 1):
        card = _uv_plane(f"StepCard_{idx}", 1.38, 0.56, (cx, cy, cz), (math.pi / 2, 0, 0), cm.GEN_DIR / f"card_step_{idx}.png")
        fd = f_drop + (idx - 1) * 4
        cm.kf_loc(card, 1, (cx, cy, cz))
        cm.kf_rot(card, 1, (math.pi / 2, 0, 0))
        cm.kf_loc(card, fd, (cx, cy, cz))
        cm.kf_rot(card, fd, (math.pi / 2, 0, 0))
        cm.kf_loc(card, min(f_count, fd + 20), (cx * 1.45, cy - 1.25, -0.45))
        cm.kf_rot(card, min(f_count, fd + 20), (math.radians(15), 0.45 * (-1 if idx % 2 else 1), 0.65 * (1 if idx % 2 else -1)))
        cm.set_bezier_ease(card, 'BEZIER', 'EASE_IN')

    # Triple de instrumentos y props escolares (14+ high-poly) + MiniBot AI!
    insts = [
        ("Prop_Microscope", (-1.12, -0.12, 0.0), 0.78, (0, 0, 0.42)),
        ("Prop_Telescope", (0.04, 0.36, 0.0), 0.80, (0, 0, -0.25)),
        ("Prop_Erlenmeyer", (1.02, -0.22, 0.0), 0.82, (0, 0, 0.0)),
        ("Prop_TestTubeRack", (-0.52, -0.68, 0.0), 0.72, (0, 0, 0.20)),
        ("Prop_AtomModel", (0.62, -0.64, 0.0), 0.62, (0, 0, -0.15)),
        ("Prop_Globe", (-1.52, 0.56, 0.0), 0.72, (0, 0, 0.30)),
        ("Prop_BookStack", (1.42, 0.58, 0.0), 0.74, (0, 0, -0.28)),
        ("Prop_Pencil", (0.08, -0.96, 0.0), 0.68, (0, 0, 0.14)),
        ("Prop_DeskLamp", (1.82, -0.05, 0.0), 0.88, (0, 0, 0.22)),
        ("Prop_Beaker", (-0.02, -0.32, 0.0), 0.66, (0, 0, -0.15)),
        ("Prop_PetriDish", (-1.38, -0.82, 0.0), 0.72, (0, 0, 0.35)),
        ("Prop_PencilCup", (-1.78, 0.05, 0.0), 0.72, (0, 0, 0.18)),
        ("Prop_StickyCluster", (1.32, -0.92, 0.0), 0.68, (0, 0, -0.20)),
    ]
    for idx, (cn, loc, scl, rot) in enumerate(insts):
        o, _ = cm.load_blend_collection(cm.HERO_BLEND, cn, loc=loc, scale=scl)
        o.rotation_euler = rot
        fi = f_drop + 4 + idx * 3
        cm.kf_scale(o, 1, (0.001, 0.001, 0.001))
        cm.kf_scale(o, fi, (0.001, 0.001, 0.001))
        cm.kf_scale(o, min(f_count, fi + 12), (scl, scl, scl))
        cm.set_bezier_ease(o, 'BEZIER', 'EASE_OUT')

    bot, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", loc=(1.15, 0.12, 1.32), scale=0.66)
    for fi in range(1, f_count + 1, 14):
        cm.kf_loc(bot, fi, (1.15, 0.12, 1.32 + math.sin(fi / 7.0) * 0.10))

    # 3 burbujas turquesa subiendo dentro del matraz Erlenmeyer
    b_mat = cm.make_pbr_mat("FlaskBubble", (0.18, 0.94, 0.96, 1.0), emission=(0.18, 0.94, 0.96, 1.0), emission_strength=1.8, alpha=0.85)
    for bi in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.036 + bi * 0.006, location=(1.02 + (bi - 1) * 0.06, -0.22, 0.22))
        bb = bpy.context.active_object
        cm.assign_mat(bb, b_mat); cm.smooth(bb)
        cm.kf_loc(bb, f_drop + 16, (1.02 + (bi - 1) * 0.05, -0.22, 0.22))
        cm.kf_loc(bb, f_count, (1.02 + (bi - 1) * 0.04, -0.22, 0.78 + bi * 0.10))

    cm.setup_lighting_warm(center=(0, 0, 0.8), scale=1.2)
    cam, tgt = cm.make_camera(lens=35.0, fstop=4.2, loc=(0.0, -6.2, 2.0), target=(0, 0.2, 0.85))
    cm.kf_loc(cam, 1, (0.0, -6.2, 2.0))
    cm.kf_loc(cam, f_count, (0.08, -4.9, 1.65))
    cm.kf_loc(tgt, f_count, (0.0, 0.0, 0.72))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
