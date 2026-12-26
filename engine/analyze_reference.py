#!/usr/bin/env python3
"""
Analiza reels virales en referencias/ usando FFmpeg + Whisper + Qwen (Mini PC yzai)
y genera/actualiza ESTILO.md con la hoja de estilo reutilizable.
"""
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "referencias"
STYLE_PATH = ROOT / "ESTILO.md"

QWEN_BASE = os.environ.get("YZAI_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
QWEN_MODEL = os.environ.get("YZAI_MODEL", "qwen3.6-35b-a3b")
QWEN_KEY = os.environ.get("YZAI_API_KEY", "local-yzai")


def detect_scenes(video_path: Path) -> list[float]:
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-filter:v", "select='gt(scene,0.32)',showinfo",
        "-f", "null", "-"
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    times = []
    for line in proc.stderr.splitlines():
        if "pts_time:" in line:
            try:
                t = float(line.split("pts_time:")[1].split()[0])
                times.append(round(t, 2))
            except ValueError:
                pass
    return times


def transcribe_video(video_path: Path) -> str:
    out_dir = REFS_DIR / "_tmp_whisper"
    out_dir.mkdir(exist_ok=True)
    cmd = [
        "whisper", str(video_path),
        "--model", "base",
        "--language", "es",
        "--output_format", "txt",
        "--output_dir", str(out_dir)
    ]
    subprocess.run(cmd, check=False, capture_output=True, text=True)
    txt = out_dir / f"{video_path.stem}.txt"
    return txt.read_text(encoding="utf-8").strip() if txt.exists() else ""


def call_qwen(prompt: str) -> str:
    payload = {
        "model": QWEN_MODEL,
        "temperature": 0.4,
        "max_tokens": 1200,
        "messages": [
            {"role": "system", "content": "Eres un director de edición de reels virales. Escribe una hoja de estilo clara en Markdown."},
            {"role": "user", "content": prompt}
        ]
    }
    req = request.Request(
        f"{QWEN_BASE}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {QWEN_KEY}"
        },
        method="POST"
    )
    with request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def main():
    videos = sorted([p for p in REFS_DIR.glob("*") if p.suffix.lower() in {".mp4", ".mov", ".webm", ".mkv"}])
    if not videos:
        print(f"No se encontraron videos en {REFS_DIR}. Suelta 2-3 reels virales allí y vuelve a ejecutar.")
        sys.exit(0)

    summaries = []
    for vid in videos:
        print(f"==> Analizando {vid.name}...")
        scenes = detect_scenes(vid)
        transcript = transcribe_video(vid)
        avg_cut = round(scenes[-1] / max(len(scenes), 1), 2) if scenes else 0
        summaries.append({
            "file": vid.name,
            "scene_cuts_sec": scenes[:30],
            "total_cuts": len(scenes),
            "avg_seconds_per_shot": avg_cut,
            "transcript_excerpt": transcript[:800]
        })

    prompt = (
        "Analiza estos reels virales de referencia y escribe un archivo ESTILO.md en español "
        "que sirva como regla fija para producir reels educativos STEM de 45-60s con HyperFrames, FFmpeg, Whisper y Edge TTS.\n\n"
        f"Datos extraídos:\n{json.dumps(summaries, ensure_ascii=False, indent=2)}\n\n"
        "Incluye: 1) Formato técnico 9:16, 2) Estructura de hook (0-3s), 3) Ritmo de cortes y transiciones, "
        "4) Tipografía y subtítulos dinámicos, 5) Mezcla de voz/audio y cierre CTA."
    )
    print("==> Pidiendo a Qwen (yzai) la síntesis de ESTILO.md...")
    style_md = call_qwen(prompt)
    STYLE_PATH.write_text(style_md + "\n", encoding="utf-8")
    print(f"OK: ESTILO.md actualizado en {STYLE_PATH}")


if __name__ == "__main__":
    main()
