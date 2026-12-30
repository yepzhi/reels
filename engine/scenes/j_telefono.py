#!/usr/bin/env python3
"""
engine/scenes/j_telefono.py — Escena J:
  "Escucha este módulo completo en YouTube."
  Teléfono 3D limpio mostrando la miniatura REAL del módulo 0.4 (0.4_youtube_thumb.png),
  con Scale-In Ease Out Back.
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
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 73)))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_studio_warm(bg_color=(0.02, 0.035, 0.072, 1.0), refl_strength=0.45)
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    phone, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Smartphone", loc=(-0.10, 0, 0.1), scale=1.08)
    # Scale-In Ease Out Back real en keyframes
    in_f = min(f_count - 4, 18)
    for fi in range(1, in_f + 1, 2):
        u = (fi - 1) / max(1, in_f - 1)
        s = max(0.05, 1.08 * cm.ease_out_back(u))
        cm.kf_scale(phone, fi, (s, s, s))
    cm.kf_rot(phone, 1, (0.04, 0.0, -0.32))
    cm.kf_rot(phone, in_f, (0.0, 0.0, -0.06))
    cm.kf_rot(phone, f_count, (0.02, 0.0, 0.08))
    cm.set_bezier_ease(phone, 'BEZIER', 'EASE_IN_OUT')

    # MiniBot saludando al teléfono + AtomModel y MusicalNote flotando (sin recorte lateral)
    bot, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", loc=(0.70, -0.20, 0.55), scale=0.64)
    bot.rotation_euler = (0, 0, math.radians(-22))
    for fi in range(1, f_count + 1, 14):
        cm.kf_loc(bot, fi, (0.70, -0.20, 0.55 + math.sin(fi / 6.0) * 0.10))
    at, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_AtomModel", loc=(-0.76, -0.15, 0.85), scale=0.46)
    cm.kf_rot(at, 1, (0, 0, 0)); cm.kf_rot(at, f_count, (0, 0, math.pi * 2.0))
    mn, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MusicalNote", loc=(-0.72, -0.12, -0.62), scale=0.52)
    for fi in range(1, f_count + 1, 12):
        cm.kf_loc(mn, fi, (-0.72, -0.12, -0.62 + math.sin(fi / 5.0) * 0.08))
    # Extra floating parallax props (pencil, beaker, bookstack) framing the phone
    px_o, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Pencil", loc=(0.76, 0.25, -0.82), scale=0.58)
    px_o.rotation_euler = (0.3, -0.45, 0.5)
    bk_o, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Beaker", loc=(-0.82, 0.35, 0.05), scale=0.48)
    bk_o.rotation_euler = (0.12, 0.20, -0.18)
    bs_o, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_BookStack", loc=(0.78, 0.45, -0.15), scale=0.50)
    bs_o.rotation_euler = (0.22, -0.20, 0.35)

    cm.setup_lighting_warm(center=(0, 0, 0.2), scale=0.95)
    cam, _ = cm.make_camera(lens=46.0, fstop=4.0, loc=(0, -5.65, 0.3), target=(0, 0, 0.15))
    cm.kf_loc(cam, 1, (0, -5.65, 0.3))
    cm.kf_loc(cam, f_count, (0, -5.10, 0.22))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
