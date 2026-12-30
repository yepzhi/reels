#!/usr/bin/env python3
"""
engine/scenes/k_cierre.py — Escena K:
  "Valida lo que aprendiste hoy y certifícate como Joven STEM con el tutor de IA en JóvenesSTEM.com."
  1) Captura real del tutor / jovenesstem.com con zoom suave de enfoque
  2) Card Flip 3D de 180° -> Certificado real marcado "MUESTRA"
  3) Limpio, cero texto legal diminuto y una sola URL grande al final (en overlay ASS).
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


def _uv_plane(name, w, h, loc, rot, img_path, emit=0.65):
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
    cm.assign_mat(o, cm.make_image_mat(f"{name}_Mat", img_path, roughness=0.35, emit_strength=emit))
    return o


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(24, int(spec.get("frame_count", 162)))
    f_flip0 = max(10, int(f_count * 0.44))
    f_flip1 = min(f_count - 12, f_flip0 + 20)

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_studio_warm(bg_color=(0.02, 0.036, 0.074, 1.0), refl_strength=0.35)
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    # Pivote de tarjeta doble cara (frente: tutor_ia_real.png | reverso: certificado_muestra.png)
    piv = bpy.data.objects.new("FlipCardPivot", None)
    bpy.context.collection.objects.link(piv)
    piv.location = (0, 0, 0.30)

    front = _uv_plane("TutorFront", 1.72, 3.05, (0, -0.02, 0), (math.pi / 2, 0, 0), cm.GEN_DIR / "tutor_ia_real.png", emit=0.72)
    front.parent = piv
    back = _uv_plane("CertBack", 2.15, 1.52, (0, 0.02, 0), (math.pi / 2, 0, math.pi), cm.GEN_DIR / "certificado_muestra.png", emit=0.72)
    back.parent = piv

    # Oculta el frente vertical a la mitad del giro (90°) para que no sobresalga tras el certificado horizontal
    f_mid = (f_flip0 + f_flip1) // 2
    cm.kf_scale(front, 1, (1, 1, 1))
    cm.kf_scale(front, f_mid - 1, (1, 1, 1))
    cm.kf_scale(front, f_mid, (0.001, 0.001, 0.001))
    cm.kf_scale(front, f_count, (0.001, 0.001, 0.001))
    cm.kf_scale(back, 1, (0.001, 0.001, 0.001))
    cm.kf_scale(back, f_mid - 1, (0.001, 0.001, 0.001))
    cm.kf_scale(back, f_mid, (1, 1, 1))
    cm.kf_scale(back, f_count, (1, 1, 1))

    # Animación 180° Card Flip
    cm.kf_rot(piv, 1, (0, 0, 0))
    cm.kf_rot(piv, f_flip0, (0, 0, 0))
    cm.kf_rot(piv, f_flip1, (0, 0, math.pi))
    cm.kf_rot(piv, f_count, (0, 0, math.pi))
    cm.set_bezier_ease(piv, 'BEZIER', 'EASE_IN_OUT')

    cm.setup_lighting_warm(center=(0, 0, 0.3), scale=1.05)
    cam, _ = cm.make_camera(lens=50.0, fstop=5.0, loc=(0, -6.2, 0.45), target=(0, 0, 0.25))
    # Zoom suave de enfoque en Tutor -> plano cómodo para Certificado + URL única
    cm.kf_loc(cam, 1, (0, -6.4, 0.55))
    cm.kf_loc(cam, f_flip0, (0, -5.2, 0.42))
    cm.kf_loc(cam, f_flip1, (0, -5.6, 0.25))
    cm.kf_loc(cam, f_count, (0, -5.4, 0.22))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
