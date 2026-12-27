#!/usr/bin/env python3
"""
Renderizador YouTube 1080p (1920×1080, 16:9) de la LECTURA COMPLETA de un módulo JSweb.
- Lee el texto íntegro (fullText + keyPoints) desde ~/reels/data/modules_full.json
  (fallback local: /Users/yepz/yepzDev/JSweb/data/modules.json)
- Limpia markdown/símbolos para una narración fluida con Edge TTS (--write-subtitles exacto, cero errores Whisper)
- Divide en párrafos si la lectura es muy larga para evitar timeouts de Edge TTS
- Construye overlay .ass 1920×1080:
    * Pill amarillo superior JÓVENESSTEM · MÓDULO <id> + Capítulo
    * Título del módulo
    * 5 tarjetas rotativas de Puntos Clave a lo largo de toda la clase
    * Subtítulos de 2 líneas blanco + palabra clave en amarillo #facc15
    * Pie visual: jovenesstem.com · creado por yepzhi.com (nunca hablado)
- Renderiza exportar/<id>_youtube.mp4 + exportar/<id>_youtube_meta.json (título, descripción SEO, tags)
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
DATA_CANDIDATES = [
    ROOT / "data" / "modules_full.json",
    Path("/Users/yepz/yepzDev/JSweb/data/modules.json"),
]


def load_module(mod_id: str) -> tuple[dict, str]:
    data_path = next((p for p in DATA_CANDIDATES if p.exists()), None)
    if not data_path:
        raise FileNotFoundError("No se encontró data/modules_full.json en la Mini PC.")
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    for ch in raw.get("chapters", []):
        ch_title = str(ch.get("title") or "").strip()
        for m in ch.get("modules", []):
            if str(m.get("id")) == str(mod_id):
                return m, ch_title
    raise KeyError(f"Módulo '{mod_id}' no encontrado en {data_path}")


def clean_for_tts(text: str) -> str:
    t = str(text or "")
    # Remove markdown links keeping label
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    # Remove bold/italic/code markers
    t = re.sub(r"[*_`#>]+", " ", t)
    # Remove forbidden brand references if any appear
    t = re.sub(r"\b(stemos\.org|stemos|yepzhi\.com)\b", "", t, flags=re.IGNORECASE)
    # Clean bullets and excessive whitespace
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.MULTILINE)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def split_chunks_for_tts(text: str, max_chars: int = 2400) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, cur = [], ""
    for s in sentences:
        if not s.strip():
            continue
        if len(cur) + len(s) + 1 <= max_chars:
            cur = f"{cur} {s}".strip()
        else:
            if cur:
                chunks.append(cur)
            cur = s.strip()
    if cur:
        chunks.append(cur)
    return chunks


def get_duration(media_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(media_path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def parse_vtt_entries(vtt_path: Path, offset_sec: float = 0.0) -> list[tuple[float, float, str]]:
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())
    entries = []

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        idx = lines.index(tline)
        txt = " ".join(lines[idx + 1:]).strip()
        if not txt:
            continue
        m = re.match(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", tline)
        if not m:
            continue
        entries.append((to_sec(m.group(1)) + offset_sec, to_sec(m.group(2)) + offset_sec, txt))
    return entries


def fmt_srt_time(t: float) -> str:
    hh = int(t // 3600)
    mm = int((t % 3600) // 60)
    ss = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms >= 1000:
        ms = 999
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def fmt_ass_time(t: float) -> str:
    hh = int(t // 3600)
    mm = int((t % 3600) // 60)
    ss = int(t % 60)
    cs = int(round((t - int(t)) * 100))
    if cs >= 100:
        cs = 99
    return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"


def esc_ass(s: str) -> str:
    return str(s or "").replace("{", "(").replace("}", ")").replace("\n", " ")


def highlight_line(words: list[str]) -> str:
    if not words:
        return ""
    best_i = len(words) - 1
    best_len = 0
    for i, w in enumerate(words):
        clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
        if len(clean) >= best_len and len(clean) >= 5:
            best_len = len(clean)
            best_i = i
    out = []
    for i, w in enumerate(words):
        ew = esc_ass(w)
        out.append(r"{\c&H0015CCFA&\b1}" + ew + r"{\c&H00FFFFFF&}" if i == best_i else ew)
    return " ".join(out)


def wrap_ass_text(text: str, max_chars: int = 58) -> str:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return r"\N".join(esc_ass(ln) for ln in lines[:3])


def build_srt_and_ass(
    entries: list[tuple[float, float, str]],
    srt_path: Path,
    ass_path: Path,
    mod: dict,
    chapter_title: str,
    total_dur: float,
):
    # SRT
    srt_lines = []
    for i, (s, e, txt) in enumerate(entries, 1):
        srt_lines.append(f"{i}\n{fmt_srt_time(s)} --> {fmt_srt_time(e)}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Break long entries into readable ~9-word subtitle beats
    chunks = []
    for s, e, txt in entries:
        words = txt.split()
        if len(words) <= 10:
            chunks.append((s, e, words))
        else:
            dur = max(0.4, e - s)
            groups = [words[i:i + 9] for i in range(0, len(words), 9)]
            cur = s
            for g in groups:
                gd = dur * (len(g) / len(words))
                chunks.append((cur, min(e, cur + gd), g))
                cur += gd

    mod_id = esc_ass(mod.get("id", ""))
    title = esc_ass(mod.get("title", "JóvenesSTEM"))
    clean_ch = esc_ass(re.sub(r"\s+", " ", chapter_title)[:68])
    key_points = [clean_for_tts(k) for k in (mod.get("keyPoints") or []) if str(k).strip()][:5]
    end_ass = fmt_ass_time(total_dur)

    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Pill,Noto Sans,28,&H00090D16,&H00090D16,&H0015CCFA,&H0015CCFA,-1,0,0,0,100,100,1.5,0,3,14,0,7,96,96,62,1",
        "Style: Chapter,Noto Sans,24,&H00F8BD38,&H00F8BD38,&H00090D16,&H00000000,-1,0,0,0,100,100,0.8,0,1,2,0,9,96,96,72,1",
        "Style: Title,Noto Sans,56,&H00FFFFFF,&H00FFFFFF,&H00090D16,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,8,100,100,136,1",
        "Style: CardLabel,Noto Sans,26,&H0015CCFA,&H0015CCFA,&H00090D16,&H00000000,-1,0,0,0,100,100,1.5,0,1,2,0,8,120,120,310,1",
        "Style: Card,Noto Sans,40,&H00F1F5F9,&H00F1F5F9,&H001E293B,&HD80F172A,-1,0,0,0,100,100,0,0,3,26,0,5,180,180,0,1",
        "Style: Caption,Noto Sans,44,&H00FFFFFF,&H00FFFFFF,&H00090D16,&H99000000,-1,0,0,0,100,100,0,0,1,4,2,2,120,120,115,1",
        "Style: Brand,Noto Sans,24,&H00CBD5E1,&H00CBD5E1,&H00090D16,&H00000000,0,0,0,0,100,100,1.2,0,1,2,0,1,96,96,42,1",
        "Style: CTA,Noto Sans,24,&H00F8BD38,&H00F8BD38,&H00090D16,&H00000000,-1,0,0,0,100,100,0.8,0,1,2,0,3,96,96,42,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,0:00:00.00,{end_ass},Pill,,0,0,0,,  JÓVENESSTEM · MÓDULO {mod_id}  ",
        f"Dialogue: 2,0:00:00.00,{end_ass},Chapter,,0,0,0,,{clean_ch}",
        f"Dialogue: 2,0:00:00.00,{end_ass},Title,,0,0,0,,{wrap_ass_text(title, 52)}",
        f"Dialogue: 1,0:00:00.00,{end_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com",
        f"Dialogue: 1,0:00:00.00,{end_ass},CTA,,0,0,0,,Regístrate gratis · @jovenesstem",
    ]

    # Rotating 5 Key-Point cards evenly distributed across full lecture
    if key_points:
        seg = total_dur / len(key_points)
        for idx, kp in enumerate(key_points):
            st = idx * seg
            en = min(total_dur, (idx + 1) * seg)
            ass.append(
                f"Dialogue: 2,{fmt_ass_time(st)},{fmt_ass_time(en)},CardLabel,,0,0,0,,{{\\fad(250,250)}}IDEA CLAVE {idx + 1} DE {len(key_points)}"
            )
            ass.append(
                f"Dialogue: 1,{fmt_ass_time(st)},{fmt_ass_time(en)},Card,,0,0,0,,{{\\fad(250,250)}}{wrap_ass_text(kp, 54)}"
            )

    # Synchronized captions
    for st, en, words in chunks:
        if en <= st:
            en = st + 0.35
        ass.append(
            f"Dialogue: 3,{fmt_ass_time(st)},{fmt_ass_time(en)},Caption,,0,0,0,,{{\\fad(50,50)}}{highlight_line(words)}"
        )

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="ID del módulo JSweb, ej. 0.1")
    parser.add_argument("--voice", default="es-MX-DaliaNeural", help="Voz Edge TTS")
    parser.add_argument("--rate", default="+6%", help="Velocidad Edge TTS")
    parser.add_argument("--fps", type=int, default=30, help="FPS de salida (30 default)")
    args = parser.parse_args()

    mod, ch_title = load_module(args.module)
    mod_id = str(mod.get("id"))
    title = str(mod.get("title") or "").strip()
    full_text = clean_for_tts(mod.get("fullText") or mod.get("content") or "")
    if not full_text:
        print(f"El módulo {mod_id} no tiene contenido.", file=sys.stderr)
        sys.exit(1)

    intro = f"Bienvenido a JóvenesSTEM. Módulo {mod_id}: {title}."
    outro = (
        "Gracias por escuchar este módulo completo de JóvenesSTEM. "
        "Regístrate gratis en jovenesstem.com para practicar con tu tutor con inteligencia artificial "
        "y seguir tu camino de aprendizaje."
    )
    narration = f"{intro} {full_text} {outro}"
    chunks = split_chunks_for_tts(narration, max_chars=2400)
    print(f"==> Módulo {mod_id} ({title}): {len(narration.split())} palabras en {len(chunks)} segmento(s) TTS", flush=True)

    EXPORT_DIR.mkdir(exist_ok=True)
    venv_edge = ROOT / ".venv" / "bin" / "edge-tts"
    edge_bin = str(venv_edge) if venv_edge.exists() else "edge-tts"

    audio_mp3 = EXPORT_DIR / f"{mod_id}_youtube.mp3"
    srt_file = EXPORT_DIR / f"{mod_id}_youtube.srt"
    ass_file = EXPORT_DIR / f"{mod_id}_youtube.ass"
    out_mp4 = EXPORT_DIR / f"{mod_id}_youtube.mp4"
    meta_file = EXPORT_DIR / f"{mod_id}_youtube_meta.json"

    all_entries = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mp3_parts = []
        offset = 0.0
        for i, ch_text in enumerate(chunks):
            p_mp3 = tmp / f"part_{i}.mp3"
            p_vtt = tmp / f"part_{i}.vtt"
            print(f"==> Edge TTS segmento {i + 1}/{len(chunks)} ({len(ch_text)} chars)...", flush=True)
            subprocess.run(
                [
                    edge_bin, "--voice", args.voice, f"--rate={args.rate}",
                    "--text", ch_text,
                    "--write-media", str(p_mp3),
                    "--write-subtitles", str(p_vtt),
                ],
                check=True,
            )
            mp3_parts.append(p_mp3)
            all_entries.extend(parse_vtt_entries(p_vtt, offset_sec=offset))
            offset += get_duration(p_mp3)

        if len(mp3_parts) == 1:
            audio_mp3.write_bytes(mp3_parts[0].read_bytes())
        else:
            concat_txt = tmp / "concat.txt"
            concat_txt.write_text("\n".join(f"file '{p}'" for p in mp3_parts), encoding="utf-8")
            subprocess.run(
                ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(audio_mp3)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )

    total_dur = get_duration(audio_mp3)
    print(f"==> Audio completo: {total_dur:.2f}s ({total_dur/60:.1f} min)", flush=True)

    build_srt_and_ass(all_entries, srt_file, ass_file, mod, ch_title, total_dur)

    # Render 1920×1080 dark tech-grid + animated yellow progress bar + glowing accent bars + ASS overlay
    dur_safe = max(1.0, total_dur)
    vf = (
        "drawgrid=w=80:h=80:t=1:c=0x1e293b@0.55,"
        "drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.9:t=fill,"
        f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
        f"drawbox=x='160+120*sin(t*0.35)':y=275:w=1600:h=4:color=0x38bdf8@0.35:t=fill,"
        f"drawbox=x='160-120*sin(t*0.35)':y=805:w=1600:h=4:color=0x6366f1@0.35:t=fill,"
        "vignette=angle=PI/4,"
        f"ass={ass_file}"
    )

    print(f"==> Renderizando YouTube 1080p (1920×1080 @ {args.fps}fps) con FFmpeg...", flush=True)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=#090d16:s=1920x1080:r={args.fps}:d={dur_safe:.2f}",
            "-i", str(audio_mp3),
            "-vf", vf,
            "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(out_mp4),
        ],
        check=True,
    )

    # Save YouTube SEO metadata
    clean_ch = re.sub(r"\s+", " ", ch_title)
    kp_bullets = "\n".join(f"• {clean_for_tts(k)}" for k in (mod.get("keyPoints") or [])[:5])
    meta = {
        "module_id": mod_id,
        "slot": "youtube",
        "title": f"{title} | Módulo {mod_id} — Clase Completa JóvenesSTEM",
        "description": (
            f"Escucha la lectura completa del Módulo {mod_id}: {title} ({clean_ch}).\n\n"
            f"Puntos clave que aprenderás:\n{kp_bullets}\n\n"
            f"🚀 Regístrate 100% gratis y sigue tu camino de aprendizaje con tutor IA en:\n"
            f"https://jovenesstem.com\n\n"
            f"📸 Síguenos en Instagram: https://www.instagram.com/jovenesstem/\n\n"
            f"#JóvenesSTEM #STEM #Ciencia #Tecnología #Educación #Ingeniería"
        ),
        "tags": ["JóvenesSTEM", "STEM", "Educación", "Ciencia", "Tecnología", f"Módulo {mod_id}", title],
        "voice": args.voice,
        "durationSec": round(total_dur, 1),
        "words": len(narration.split()),
        "resolution": "1920x1080",
        "fps": args.fps,
    }
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"LISTO (YouTube 1080p): {out_mp4} ({meta_file.name})", flush=True)


if __name__ == "__main__":
    main()
