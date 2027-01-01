#!/usr/bin/env python3
"""
engine/scenes/yt_0_6_intro3d.py — Intro 3D fotorrealista 16:9 (1920x1080) para `0.6_youtube`.

Reutiliza los builders fotorrealistas de `r06_1_intro3d.py` en encuadre panorámico 16:9:
nubes volumétricas 3D + `twilight_clouds.hdr` + océano `Ocean Modifier` res 16 con espuma +
cordillera costera esculpida + 3 aerogeneradores girando (Motion Blur) + 6 paneles solares.
"""
import argparse
import json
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


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(24, int(spec.get("frame_count", 360)))
    width = int(spec.get("width", 1920))
    height = int(spec.get("height", 1080))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count

    cm.configure_render(
        scene,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        out_path=args.out,
        test_frame=args.test_frame,
        motion_blur=True,
        width=width,
        height=height,
    )
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (
            ("taa_render_samples", max(8, args.samples)),
            ("use_raytracing", True),
            ("use_shadows", True),
            ("use_volumetric_shadows", True),
            ("volumetric_tile_size", "2"),
            ("volumetric_samples", 48),
            ("volumetric_end", 90.0),
        ):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = 0.18

    r061._build_part2_real_world(f_count)

    # Re-encuadre cinematográfico panorámico 16:9 (30mm)
    cam = bpy.context.scene.camera
    tgt = bpy.data.objects.get("DocCam_Target")
    if cam is not None and tgt is not None:
        cam.data.lens = 30.0
        cam.data.dof.aperture_fstop = 4.5
        cm.kf_loc(cam, 1, (-3.4, -5.6, 1.45))
        cm.kf_loc(cam, f_count, (-0.4, -1.8, 5.25))
        cm.kf_loc(tgt, 1, (1.6, 5.8, 1.85))
        cm.kf_loc(tgt, f_count, (2.4, 12.6, 5.05))
        cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
        cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
