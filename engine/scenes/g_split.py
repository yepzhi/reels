#!/usr/bin/env python3
"""
engine/scenes/g_split.py — Escena G:
  "separa lo que solo parece cierto de lo que realmente podemos comprobar"
  Split Screen limpio hecho con Pillow + FFmpeg (wipe lateral + highlight sweep)
  sobre los dos PNG 1080×1920: split_parece.png vs split_comprueba.png.
"""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
GEN_DIR = ROOT / "engine" / "assets" / "generated"


def render_split(dur: float, out_path: Path, fps: int = 24, test_frame: int = -1):
    p_left = GEN_DIR / "split_parece.png"
    p_right = GEN_DIR / "split_comprueba.png"
    if not p_left.exists() or not p_right.exists():
        raise FileNotFoundError("Faltan split_parece.png / split_comprueba.png en engine/assets/generated/")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dur = max(1.0, float(dur))
    wipe_off = round(min(1.4, dur * 0.28), 2)
    wipe_dur = round(min(0.65, dur * 0.22), 2)
    sweep_t = round(wipe_off + wipe_dur + 0.15, 2)

    if test_frame >= 0:
        # Animatic frame: both full cards scaled cleanly side-by-side (zero cropped text)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(p_left), "-i", str(p_right),
                "-filter_complex",
                "[0:v]scale=540:960,pad=540:1920:0:480:#18121c[l];"
                "[1:v]scale=540:960,pad=540:1920:0:480:#0e1830[r];"
                "[l][r]hstack,drawbox=x=536:y=0:w=8:h=1920:color=#f5c22a@1:t=fill",
                "-frames:v", "1", str(out_path),
            ],
            check=True,
        )
        print(f"TEST_FRAME_OK: {out_path}")
        return

    # Full video: wipe transition PARECE -> SE COMPRUEBA + highlight sweep suave (overlay)
    fc = (
        f"[0:v]scale=1080:1920,format=yuv420p[a];"
        f"[1:v]scale=1080:1920,format=yuv420p[b];"
        f"[a][b]xfade=transition=wiperight:duration={wipe_dur}:offset={wipe_off}[base];"
        f"color=c=#facc15@0.22:s=160x1070:d={dur:.3f},format=rgba[hl];"
        f"[base][hl]overlay=x='min(1250,max(-260,(t-{sweep_t})*1450-240))':y=290:format=auto,"
        f"fps={fps}[vout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p_left),
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(p_right),
            "-filter_complex", fc,
            "-map", "[vout]", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
            str(out_path),
        ],
        check=True,
    )
    print(f"SPLIT_VIDEO_OK: {out_path}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--test-frame", type=int, default=-1)
    a = p.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    render_split(float(spec.get("duration_sec", 4.8)), Path(a.out), fps=a.fps, test_frame=a.test_frame)
