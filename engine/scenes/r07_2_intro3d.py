#!/usr/bin/env python3
"""
engine/scenes/r07_2_intro3d.py — Intro SUPER-3D dedicada para 0.7_reel2 (Neosys Aeon: antivirus mental contra el ruido).
Renderiza con `cinema_archetypes_3d` (Blender 5.0.1 PBR, 1080×1920 @ 24 spp, Motion Blur, VTT pivot sync).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cinema_archetypes_3d as arch3d

PRESET = {
    "archetype": "01_data_ai_corridor",
    "variant": "clarity",
    "accent": "violet",
    "screen_title": "NEOSYS AEON · ANTIVIRUS MENTAL",
    "screen_title2": "3 MOTORES DE EVIDENCIA",
    "screen_bullets": [
        "01 Verdad > Comodidad",
        "02 Rigor empírico real",
        "03 Mentalidad constructora"
    ],
    "screen_bullets2": [
        "Sin dogmas ni sesgos",
        "Comprueba cada fuente",
        "Construye herramientas"
    ]
}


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
    merged = {**PRESET, **spec}
    arch3d.render_archetype_scene(
        mod_id="0.7",
        slot=2,
        mode="reel",
        spec=merged,
        out_path=args.out,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        test_frame=args.test_frame,
    )


if __name__ == "__main__":
    main()
