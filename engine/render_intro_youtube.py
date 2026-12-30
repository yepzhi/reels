#!/usr/bin/env python3
"""
engine/render_intro_youtube.py — Renderiza el intro 3D REAL, minimalista y LIMPIO (16:9, 1920×1080)
para cualquier módulo de YouTube (`gold_standard_v2`).

Salida: engine/assets/intros/<mod_id>_youtube_intro3d_clean.mp4 (sin texto ni subtítulos).
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], label: str):
    print(f"==> {label}", flush=True)
    subprocess.run(cmd, check=True)


def render_part(tmp_dir: Path, mod_id: str, part: str, frame_count: int, fps: int, samples: int, res_scale: int) -> Path:
    name = f"yt_{mod_id}_p{part}"
    spec_path = tmp_dir / f"{name}_spec.json"
    out_png = tmp_dir / f"{name}.png"
    frames_dir = tmp_dir / name
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(json.dumps({"frame_count": frame_count}, indent=2), encoding="utf-8")

    run(
        [
            "blender", "-b", "--factory-startup",
            "--python", str(ROOT / "engine" / "scenes" / "yt_intro3d_generic.py"),
            "--",
            "--spec", str(spec_path),
            "--out", str(out_png),
            "--fps", str(fps),
            "--samples", str(samples),
            "--res-scale", str(res_scale),
            "--module", mod_id,
            "--part", part,
        ],
        f"Blender 3D YouTube 16:9 limpio: {mod_id} parte {part} ({frame_count} frames @ {fps}fps, {samples} TAA)"
    )

    part_mp4 = tmp_dir / f"{name}.mp4"
    vf = (
        "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,"
        "format=gbrp,split[v1][v2];"
        "[v2]curves=all='0/0 0.62/0 1/1',gblur=sigma=18[gl];"
        "[v1][gl]blend=all_mode=screen:all_opacity=0.22,"
        "format=yuv420p,vignette=angle=PI/6"
    )
    run(
        [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", str(frames_dir / "frame_%04d.png"),
            "-filter_complex", vf,
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-r", str(fps),
            str(part_mp4),
        ],
        f"Empaquetando clip limpio {part_mp4.name}"
    )
    return part_mp4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--module", required=True, help="ID del módulo, ej. 0.4")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--duration", type=float, default=14.5, help="Duración total deseada del intro 3D (s)")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    args = p.parse_args()

    mod_id = str(args.module).strip()
    fps = max(24, int(args.fps))
    xf = 0.30
    total_dur = max(10.0, float(args.duration))
    d_each = (total_dur + xf) / 2.0
    f_each = max(36, int(round(d_each * fps)))

    tmp_dir = ROOT / "engine" / f"_tmp_yt_intro_{mod_id.replace('.', '_')}"
    out_mp4 = ROOT / "engine" / "assets" / "intros" / f"{mod_id}_youtube_intro3d_clean.mp4"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    p1 = render_part(tmp_dir, mod_id, "1", f_each, fps, args.samples, args.res_scale)
    p2 = render_part(tmp_dir, mod_id, "2", f_each, fps, args.samples, args.res_scale)

    off = (f_each / float(fps)) - xf
    fc = f"[0:v][1:v]xfade=transition=fade:duration={xf:.2f}:offset={off:.3f},format=yuv420p[vout]"
    run(
        [
            "ffmpeg", "-y",
            "-i", str(p1),
            "-i", str(p2),
            "-filter_complex", fc,
            "-map", "[vout]",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-r", str(fps),
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        f"Uniendo intro 3D YouTube limpio -> {out_mp4.name}"
    )
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"YT_INTRO_CLEAN_OK: {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
