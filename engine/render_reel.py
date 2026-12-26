#!/usr/bin/env python3
"""
Renderiza un reel vertical 1080×1920 a partir de exportar/<id>_reel<n>.json:
1) Voz con Edge TTS (requiere internet)
2) Subtítulos SRT con Whisper
3) Video vertical MP4 con HyperFrames (si existe proyecto) o FFmpeg + fondo aurora stemOS
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"


def run(cmd: list[str], label: str):
    print(f"==> {label}...")
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True, help="Ruta al JSON del guion, ej. exportar/0-1_reel1.json")
    parser.add_argument("--rate", default="+6%", help="Velocidad Edge TTS")
    args = parser.parse_args()

    script_path = Path(args.script)
    if not script_path.is_absolute():
        script_path = ROOT / script_path
    if not script_path.exists():
        print(f"No existe {script_path}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(script_path.read_text(encoding="utf-8"))
    stem = script_path.stem
    text = str(data.get("script") or "").strip()
    if not text:
        print("El JSON no contiene texto en 'script'.", file=sys.stderr)
        sys.exit(1)

    voice = data.get("voice") or "es-MX-DaliaNeural"
    audio_mp3 = EXPORT_DIR / f"{stem}.mp3"
    srt_file = EXPORT_DIR / f"{stem}.srt"
    out_mp4 = EXPORT_DIR / f"{stem}.mp4"

    # 1. Edge TTS
    run(
        ["edge-tts", "--voice", voice, f"--rate={args.rate}", "--text", text, "--write-media", str(audio_mp3)],
        f"Generando voz Edge TTS ({voice})"
    )

    # 2. Whisper subtitles
    run(
        [
            "whisper", str(audio_mp3),
            "--model", "base",
            "--language", "es",
            "--output_format", "srt",
            "--output_dir", str(EXPORT_DIR)
        ],
        "Transcribiendo subtítulos SRT con Whisper"
    )

    # 3. Render base vertical 1080×1920 con FFmpeg + subtítulos quemados (estilo daylight slate/sky)
    sub_filter = (
        f"subtitles={srt_file}:force_style="
        "'FontName=Inter,FontSize=15,PrimaryColour=&H000F172A,OutlineColour=&H00FFFFFF,"
        "BorderStyle=3,BackColour=&H66FFFFFF,Outline=2,Alignment=2,MarginV=180'"
    )
    run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=#f3f7fc:s=1080x1920:r=30",
            "-i", str(audio_mp3),
            "-vf", sub_filter,
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(out_mp4)
        ],
        "Renderizando MP4 vertical 1080×1920 con FFmpeg"
    )
    print(f"LISTO: {out_mp4}")


if __name__ == "__main__":
    main()
