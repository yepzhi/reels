#!/usr/bin/env python3
"""
Renderiza un reel vertical 1080×1920 estilo viral (inspirado en tus 3 referencias):
- Fondo oscuro tech-grid con aurora/spotlight animado (azul/índigo/cian)
- Pill amarillo superior + título principal + tarjeta de concepto animada
- Barra de progreso superior animada en vivo
- Cero errores de ortografía: usa subtítulos EXACTOS del guion via Edge TTS --write-subtitles
  (evita los errores fonéticos de Whisper base como 'inata'/'Tienza'/'ya')
- Captions de alto contraste: blanco + palabra clave en amarillo #facc15
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from hyperframes_builder import build_hyperframes_project
from sfx_engine import mix_audio_with_sfx
from tts_utils import normalize_subtitle_text, prepare_tts_text

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"


def run(cmd: list[str], label: str):
    print(f"==> {label}...", flush=True)
    subprocess.run(cmd, check=True)


def vtt_to_srt_and_ass(vtt_path: Path, srt_path: Path, ass_path: Path, data: dict, total_dur: float):
    """Convierte VTT exacto de Edge TTS a SRT limpio + ASS estilo viral (blanco + amarillo #facc15)."""
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())
    entries = []
    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        idx = lines.index(tline)
        txt = normalize_subtitle_text(" ".join(lines[idx + 1:]).strip())
        if not txt:
            continue
        m = re.match(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", tline)
        if not m:
            continue
        s, e = m.group(1).replace(".", ","), m.group(2).replace(".", ",")
        entries.append((s, e, txt))

    # Write clean SRT
    srt_lines = []
    for i, (s, e, txt) in enumerate(entries, 1):
        srt_lines.append(f"{i}\n{s} --> {e}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Convert timestamp to ASS H:MM:SS.cs
    def to_ass_time(ts: str) -> str:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        cs = int(round(int(ms) / 10))
        if cs == 100:
            cs = 99
        return f"{int(hh)}:{mm}:{ss}.{cs:02d}"

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    def esc_ass(text: str) -> str:
        return text.replace("{", "(").replace("}", ")")

    mod_id = str(data.get("module_id") or "")
    title = esc_ass(str(data.get("title") or "JóvenesSTEM").strip())
    hook = esc_ass(str(data.get("hook") or "").strip())
    end_ass = to_ass_time(f"00:{int(total_dur//60):02d}:{int(total_dur%60):02d},{int((total_dur%1)*1000):03d}")

    # Split long sentences into punchy 4-6 word viral chunks
    chunks = []
    for s, e, txt in entries:
        words = txt.split()
        if len(words) <= 6:
            chunks.append((to_sec(s), to_sec(e), words))
        else:
            s_sec, e_sec = to_sec(s), to_sec(e)
            dur = max(0.3, e_sec - s_sec)
            group_size = 5
            groups = [words[i:i + group_size] for i in range(0, len(words), group_size)]
            total_w = len(words)
            cur = s_sec
            for g in groups:
                g_dur = dur * (len(g) / total_w)
                chunks.append((cur, min(e_sec, cur + g_dur), g))
                cur += g_dur

    def sec_to_ass(t: float) -> str:
        hh = int(t // 3600)
        mm = int((t % 3600) // 60)
        ss = int(t % 60)
        cs = int(round((t - int(t)) * 100))
        if cs >= 100:
            cs = 99
        return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"

    def highlight_chunk(words: list[str]) -> str:
        if not words:
            return ""
        # Highlight key word (longest >= 4 chars or last word) in bright yellow #facc15 (ASS &H0015CCFA&)
        best_i = len(words) - 1
        best_len = 0
        for i, w in enumerate(words):
            clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
            if len(clean) >= best_len and len(clean) >= 4:
                best_len = len(clean)
                best_i = i
        out = []
        for i, w in enumerate(words):
            ew = esc_ass(w)
            if i == best_i:
                out.append(r"{\c&H0015CCFA&\b1}" + ew + r"{\c&H00FFFFFF&}")
            else:
                out.append(ew)
        return " ".join(out)

    # Extract 3 short concept labels for rotating middle card
    raw_sentences = [s.strip() for s in re.split(r"[.!?]+", str(data.get("script") or "")) if len(s.strip()) > 12]
    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Pill,Noto Sans,32,&H000F172A,&H000F172A,&H0015CCFA,&H0015CCFA,-1,0,0,0,100,100,1.5,0,3,16,0,8,80,80,150,1",
        "Style: Title,Noto Sans,62,&H00FFFFFF,&H00FFFFFF,&H000A0F1F,&H80000000,-1,0,0,0,100,100,0,0,1,3,3,8,70,70,255,1",
        "Style: SubHook,Noto Sans,34,&H0038BDF8,&H0038BDF8,&H000A0F1F,&H80000000,0,-1,0,0,100,100,0,0,1,2,2,8,90,90,460,1",
        "Style: Card,Noto Sans,42,&H00E2E8F0,&H00E2E8F0,&H001E293B,&HCC0F172A,-1,0,0,0,100,100,0,0,3,26,0,5,110,110,0,1",
        "Style: Caption,Noto Sans,56,&H00FFFFFF,&H00FFFFFF,&H00090D16,&H99000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,360,1",
        "Style: Brand,Noto Sans,28,&H0094A3B8,&H0094A3B8,&H00090D16,&H00000000,0,0,0,0,100,100,2,0,1,2,0,2,70,70,120,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,0:00:00.00,{end_ass},Pill,,0,0,0,,  JÓVENESSTEM · MÓDULO {esc_ass(mod_id)}  ",
        f"Dialogue: 2,0:00:00.00,{end_ass},Title,,0,0,0,,{title}",
        f"Dialogue: 1,0:00:00.00,{end_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com",
    ]

    if hook:
        ass.append(f"Dialogue: 2,0:00:00.00,0:00:04.20,SubHook,,0,0,0,,{{\\fad(180,300)}}{hook[:95]}")

    # Rotating glass-style concept card in center (every ~8s)
    if raw_sentences:
        seg_dur = total_dur / len(raw_sentences)
        for idx, sent in enumerate(raw_sentences):
            st = idx * seg_dur
            en = min(total_dur, (idx + 1) * seg_dur)
            short = esc_ass(" ".join(sent.split()[:10]))
            if len(sent.split()) > 10:
                short += "…"
            ass.append(
                f"Dialogue: 1,{sec_to_ass(st)},{sec_to_ass(en)},Card,,0,0,0,,{{\\fad(220,220)}}{short}"
            )

    # Kinetic word-highlighted captions
    for st, en, words in chunks:
        if en <= st:
            en = st + 0.4
        ass.append(
            f"Dialogue: 3,{sec_to_ass(st)},{sec_to_ass(en)},Caption,,0,0,0,,{{\\fad(60,60)}}{highlight_chunk(words)}"
        )

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def get_audio_duration(audio_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio_path)],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True, help="Ruta al JSON del guion, ej. exportar/0.1_reel1.json")
    parser.add_argument("--rate", default="+0%", help="Velocidad Edge TTS (fija: +0%% Normal)")
    parser.add_argument("--fps", type=int, default=60, help="FPS de salida (fijo: 60 fps)")
    parser.add_argument("--engine", choices=["hyperframes", "ffmpeg"], default="hyperframes", help="Motor de render (fijo: hyperframes)")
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

    voice = "es-MX-DaliaNeural"
    audio_mp3 = EXPORT_DIR / f"{stem}.mp3"
    vtt_file = EXPORT_DIR / f"{stem}.vtt"
    srt_file = EXPORT_DIR / f"{stem}.srt"
    ass_file = EXPORT_DIR / f"{stem}.ass"
    out_mp4 = EXPORT_DIR / f"{stem}.mp4"

    # Resolver edge-tts dentro de .venv/bin (funciona incluso desde systemd sin PATH de venv)
    venv_edge = ROOT / ".venv" / "bin" / "edge-tts"
    edge_tts_bin = str(venv_edge) if venv_edge.exists() else "edge-tts"

    tts_text = prepare_tts_text(text)

    # 1. Edge TTS con subtítulos EXACTOS del guion (cero errores fonéticos de Whisper base)
    run(
        [
            edge_tts_bin,
            "--voice", voice,
            f"--rate={args.rate}",
            "--text", tts_text,
            "--write-media", str(audio_mp3),
            "--write-subtitles", str(vtt_file),
        ],
        f"Generando voz + subtítulos exactos con Edge TTS ({voice})"
    )

    total_dur = get_audio_duration(audio_mp3)
    print(f"==> Duración de audio: {total_dur:.2f}s", flush=True)

    # 2. Construir SRT limpio + ASS estilo viral (respaldo FFmpeg)
    vtt_to_srt_and_ass(vtt_file, srt_file, ass_file, data, total_dur)

    # 3. Intentar render con HyperFrames (motion graphics + 4 escenas + mascota SVG)
    rendered_ok = False
    if args.engine == "hyperframes":
        hf_dir = EXPORT_DIR / f"_hf_{stem}"
        print(f"==> Construyendo composición HyperFrames en {hf_dir}...", flush=True)
        build_hyperframes_project(hf_dir, data, audio_mp3, vtt_file, total_dur, fps=args.fps)
        hf_env = os.environ.copy()
        hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
        hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
        hf_cmd = [
            "npx", "--yes", "hyperframes", "render", str(hf_dir),
            "-o", str(out_mp4),
            "-f", str(args.fps),
            "-q", "standard",
        ]
        print(f"==> Ejecutando HyperFrames: {' '.join(hf_cmd)}", flush=True)
        hf_proc = subprocess.run(hf_cmd, env=hf_env)
        if hf_proc.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 10000:
            # Mezcla broadcast v3 Pro: Voz procesada + cama STEM con sidechain + SFX sincronizados
            events_path = hf_dir / "scene_events.json"
            sfx_events = []
            if events_path.exists():
                try:
                    sfx_events = json.loads(events_path.read_text(encoding="utf-8")).get("events") or []
                except Exception:
                    sfx_events = []
            mixed_m4a = EXPORT_DIR / f"{stem}_mix.m4a"
            final_audio = mix_audio_with_sfx(audio_mp3, sfx_events, mixed_m4a, total_dur)
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(out_mp4)],
                capture_output=True, text=True
            )
            if final_audio != audio_mp3 and final_audio.exists():
                print("==> Muxing video HyperFrames + audio broadcast SFX...", flush=True)
                tmp_mux = EXPORT_DIR / f"{stem}_mux.mp4"
                run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(out_mp4),
                        "-i", str(final_audio),
                        "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "copy",
                        "-shortest",
                        str(tmp_mux),
                    ],
                    "Mezclando audio broadcast final"
                )
                tmp_mux.replace(out_mp4)
                final_audio.unlink(missing_ok=True)
            elif not probe.stdout.strip():
                print("==> HyperFrames MP4 sin audio; mezclando voz Edge TTS con FFmpeg...", flush=True)
                tmp_mux = EXPORT_DIR / f"{stem}_mux.mp4"
                run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(out_mp4),
                        "-i", str(audio_mp3),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest",
                        str(tmp_mux),
                    ],
                    "Mezclando audio final"
                )
                tmp_mux.replace(out_mp4)
            rendered_ok = True
            shutil.rmtree(hf_dir, ignore_errors=True)
            print(f"LISTO (HyperFrames v3 Pro): {out_mp4}", flush=True)
        else:
            print(f"==> AVISO: HyperFrames salió con código {hf_proc.returncode}; usando fallback FFmpeg.", flush=True)

    if not rendered_ok:
        dur_safe = max(1.0, total_dur)
        filter_complex = (
            f"color=c=#090d16:s=1080x1920:r={args.fps}:d={dur_safe:.2f},"
            "drawgrid=w=64:h=64:t=1:c=0x1e293b@0.55,"
            "drawbox=x=0:y=0:w=1080:h=10:color=0x0f172a@0.9:t=fill,"
            f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
            f"drawbox=x='120+80*sin(t*0.7)':y=620:w=840:h=4:color=0x38bdf8@0.35:t=fill,"
            f"drawbox=x='120-80*sin(t*0.7)':y=1300:w=840:h=4:color=0x6366f1@0.35:t=fill,"
            "vignette=angle=PI/4,"
            f"ass={ass_file}"
        )

        run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"color=c=#090d16:s=1080x1920:r={args.fps}:d={dur_safe:.2f}",
                "-i", str(audio_mp3),
                "-vf", filter_complex.split(",", 1)[1],
                "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-shortest",
                str(out_mp4),
            ],
            f"Renderizando reel viral 1080×1920 @ {args.fps}fps con FFmpeg (fallback)"
        )
        print(f"LISTO (FFmpeg): {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
