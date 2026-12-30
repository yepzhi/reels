#!/usr/bin/env python3
"""
engine/render_intro_04_reel2.py — Renderiza el Acto 1 3D REAL, MINIMALISTA y LIMPIO (sin texto/ASS)
para 0.4_reel2:
  - Parte 1 (198 frames @ 30 fps = 6.60 s): Matraz único retrocediendo en niebla azulada.
  - Parte 2 (205 frames @ 30 fps = 6.83 s): Planta sobre pedestal de obsidiana + lupa enfocando.

Total con xfade de 0.25 s: 13.18 s (cubre t_split 12.65 + 0.24 = 12.89 s).
Salida: engine/assets/intros/0.4_reel2_intro3d_clean.mp4
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = ROOT / "engine" / "_tmp_intro_04_r2"
OUT_MP4 = ROOT / "engine" / "assets" / "intros" / "0.4_reel2_intro3d_clean.mp4"

FPS = 30
SAMPLES = 16
RES_SCALE = 67
XF = 0.25


def run(cmd: list[str], label: str):
    print(f"==> {label}", flush=True)
    subprocess.run(cmd, check=True)


def render_part(name: str, part: str, frame_count: int) -> Path:
    spec_path = TMP_DIR / f"{name}_spec.json"
    out_png = TMP_DIR / f"{name}.png"
    frames_dir = TMP_DIR / name
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(json.dumps({"frame_count": frame_count}, indent=2), encoding="utf-8")

    run(
        [
            "blender", "-b", "--factory-startup",
            "--python", str(ROOT / "engine" / "scenes" / "r04_2_intro3d.py"),
            "--",
            "--spec", str(spec_path),
            "--out", str(out_png),
            "--fps", str(FPS),
            "--samples", str(SAMPLES),
            "--res-scale", str(RES_SCALE),
            "--part", part,
        ],
        f"Blender 3D limpio: {name} ({frame_count} frames @ {FPS}fps, {SAMPLES} TAA)"
    )

    part_mp4 = TMP_DIR / f"{name}.mp4"
    vf = (
        "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4:5:5:0.0,"
        "format=gbrp,split[v1][v2];"
        "[v2]curves=all='0/0 0.62/0 1/1',gblur=sigma=18[gl];"
        "[v1][gl]blend=all_mode=screen:all_opacity=0.24,"
        "format=yuv420p,vignette=angle=PI/6"
    )
    run(
        [
            "ffmpeg", "-y",
            "-framerate", str(FPS),
            "-i", str(frames_dir / "frame_%04d.png"),
            "-filter_complex", vf,
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            str(part_mp4),
        ],
        f"Empaquetando clip limpio {part_mp4.name}"
    )
    return part_mp4


def main():
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

    p1 = render_part("p1_matraz", "1", 198)
    p2 = render_part("p2_observacion", "2", 205)

    off_1 = (198 / FPS) - XF
    fc = f"[0:v][1:v]xfade=transition=fade:duration={XF:.2f}:offset={off_1:.3f},format=yuv420p[vout]"
    run(
        [
            "ffmpeg", "-y",
            "-i", str(p1),
            "-i", str(p2),
            "-filter_complex", fc,
            "-map", "[vout]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            "-movflags", "+faststart",
            str(OUT_MP4),
        ],
        f"Uniendo 2 planos 3D minimalistas -> {OUT_MP4.name}"
    )
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print(f"INTRO_CLEAN_OK: {OUT_MP4}", flush=True)


if __name__ == "__main__":
    main()
