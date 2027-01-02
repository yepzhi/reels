#!/usr/bin/env python3
"""
engine/scenes/reel_intro3d_generic.py — Intro 3D PBR vertical universal (1080×1920 @ 24 spp)
para CUALQUIER Reel del catálogo (`gold_standard_v4_final`, Blender 5.0.1 EEVEE Next).

Usa los 8 Arquetipos Cinematográficos 3D de `cinema_archetypes_3d.py` con:
  - Texturas holográficas 2K dinámicas generadas con Pillow a partir del guion/título real
  - Sincronía exacta al timestamp pivote (`pivot_u`) extraído del VTT del audio
  - Variación automática entre Reel 1 y Reel 2 (nunca repiten la misma escena 3D)
  - Raytracing EEVEE Next + Motion Blur + niebla volumétrica + `AgX - Punchy`
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cinema_archetypes_3d as arch3d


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


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    mod_id = str(spec.get("module_id") or args.module).strip()
    slot = int(spec.get("slot") or args.slot or 1)
    arch3d.render_archetype_scene(
        mod_id=mod_id,
        slot=slot,
        mode="reel",
        spec=spec,
        out_path=args.out,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        test_frame=args.test_frame,
    )


if __name__ == "__main__":
    main()
