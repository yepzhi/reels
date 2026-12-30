#!/usr/bin/env python3
"""
engine/render_intro_04_reel1.py — Renderiza el Acto 1 3D REAL y LIMPIO (sin ASS ni texto)
para 0.4_reel1 ("Imagina pararte frente a un océano..." -> brújula -> carta náutica).

Reutiliza:
  - engine/scenes/a_oceano.py   (228 frames @ 30 fps = 7.60 s)
  - engine/scenes/c_brujula.py  (--part C: 104 frames = 3.47 s, --part D: 124 frames = 4.13 s)

Total con 2 xfade de 0.20 s: ~14.80 s (cubre t_split 14.28 + 0.24 = 14.52 s).
Salida: engine/assets/intros/0.4_reel1_intro3d_clean.mp4
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = ROOT / "engine" / "_tmp_intro_04_r1"
OUT_MP4 = ROOT / "engine" / "assets" / "intros" / "0.4_reel1_intro3d_clean.mp4"

FPS = 30
SAMPLES = 16
RES_SCALE = 67
XF = 0.20


def run(cmd: list[str], label: str):
    print(f"==> {label}", flush=True)
    subprocess.run(cmd, check=True)


def render_part(name: str, script: Path, frame_count: int, extra_args: list[str], spec_extra: dict | None = None) -> Path:
    spec_path = TMP_DIR / f"{name}_spec.json"
    out_png = TMP_DIR / f"{name}.png"
    frames_dir = TMP_DIR / name
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    payload = {"frame_count": frame_count, **(spec_extra or {})}
    spec_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    run(
        [
            "blender", "-b", "--factory-startup",
            "--python", str(script),
            "--",
            "--spec", str(spec_path),
            "--out", str(out_png),
            "--fps", str(FPS),
            "--samples", str(SAMPLES),
            "--res-scale", str(RES_SCALE),
            *extra_args,
        ],
        f"Blender 3D limpio: {name} ({frame_count} frames @ {FPS}fps, {SAMPLES} TAA)"
    )

    part_mp4 = TMP_DIR / f"{name}.mp4"
    vf = (
        "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4:5:5:0.0,"
        "format=gbrp,split[v1][v2];"
        "[v2]curves=all='0/0 0.62/0 1/1',gblur=sigma=18[gl];"
        "[v1][gl]blend=all_mode=screen:all_opacity=0.25,"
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

    p_ab = render_part("ab_oceano", ROOT / "engine" / "scenes" / "a_oceano.py", 228, [], {"split_local_frame": 114})
    p_c = render_part("c_brujula", ROOT / "engine" / "scenes" / "c_brujula.py", 104, ["--part", "C"])
    p_d = render_part("d_carta", ROOT / "engine" / "scenes" / "c_brujula.py", 124, ["--part", "D"])

    d_ab = 228 / FPS
    d_c = 104 / FPS
    off_1 = d_ab - XF
    off_2 = off_1 + d_c - XF
    fc = (
        f"[0:v][1:v]xfade=transition=fade:duration={XF:.2f}:offset={off_1:.3f}[v01];"
        f"[v01][2:v]xfade=transition=fade:duration={XF:.2f}:offset={off_2:.3f},format=yuv420p[vout]"
    )
    run(
        [
            "ffmpeg", "-y",
            "-i", str(p_ab),
            "-i", str(p_c),
            "-i", str(p_d),
            "-filter_complex", fc,
            "-map", "[vout]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            "-movflags", "+faststart",
            str(OUT_MP4),
        ],
        f"Uniendo 3 planos 3D limpios -> {OUT_MP4.name}"
    )
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print(f"INTRO_CLEAN_OK: {OUT_MP4}", flush=True)


if __name__ == "__main__":
    main()
