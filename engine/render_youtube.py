#!/usr/bin/env python3
"""
Renderizador YouTube 1080p (1920×1080, 16:9) de la LECTURA COMPLETA de un módulo JSweb (v3).
- Lee el texto íntegro (fullText + keyPoints) desde ~/reels/data/modules_full.json
  (fallback local: /Users/yepz/yepzDev/JSweb/data/modules.json)
- Pronunciación limpia: usa prepare_tts_text() para separar 'Jóvenes STEM.com'
  y normalize_subtitle_text() para mostrar 'jovenesstem.com' exacto en pantalla.
- Fondo animado HyperFrames 1920×1080 en loop infinito (30s sin costura):
    * 2 monitos SVG expresivos (Profe STEM izquierda + Bot Tutor IA derecha)
    * 4 objetos STEM SVG animados (Átomo orbital, </>, Cohete, Molécula)
    * Ventana glassmorphic estilo macOS al centro con tarjetas de Puntos Clave limpias
    * Ecualizador animado de 16 barras + barra amarilla superior de progreso 0%→100%
    * Pie visual: jovenesstem.com · creado por yepzhi.com (nunca hablado)
- Renderiza exportar/<id>_youtube.mp4 + exportar/<id>_youtube_meta.json (título, descripción SEO, tags)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from hyperframes_builder import _pick_palette
from topic_themes import get_chapter_theme
from tts_utils import normalize_subtitle_text, prepare_tts_text
from visual_scene_matcher import build_synced_visual_stream
from youtube_hyperframes_builder import build_youtube_studio_project

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
CACHE_DIR = EXPORT_DIR / "_cache"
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


def strip_standards_footer(raw_text: str) -> str:
    """Elimina el pie técnico Bluebook/NGSS/CONOCER detallado antes de narrar."""
    t = str(raw_text or "")
    t = re.split(r"\r?\n\s*---+\s*\r?\n", t, maxsplit=1)[0]
    cleaned_lines = []
    for ln in t.splitlines():
        s = ln.strip()
        if re.match(r"^(?:[🔖📐📋💡]\s*\*{0,2})?(?:Bluebook|NGSS|Competencia\s*:|Est[aá]ndares\s+Evaluados\s*:)", s, re.IGNORECASE):
            continue
        cleaned_lines.append(ln)
    return "\n".join(cleaned_lines).strip()


def clean_for_tts(text: str) -> str:
    t = str(text or "")
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"[*_`#>]+", " ", t)
    t = re.sub(r"[\U00010000-\U0010FFFF]", "", t)
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.MULTILINE)
    return prepare_tts_text(t)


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
        txt = normalize_subtitle_text(" ".join(lines[idx + 1:]).strip())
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


def highlight_two_lines(words: list[str]) -> str:
    if not words:
        return ""
    best_i = len(words) - 1
    best_len = 0
    for i, w in enumerate(words):
        clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
        if len(clean) >= best_len and len(clean) >= 5:
            best_len = len(clean)
            best_i = i
    styled = []
    for i, w in enumerate(words):
        ew = esc_ass(w)
        styled.append(r"{\c&H0015CCFA&\b1}" + ew + r"{\c&H00FFFFFF&}" if i == best_i else ew)
    if len(styled) <= 2:
        return " ".join(styled)
    mid = (len(styled) + 1) // 2
    return " ".join(styled[:mid]) + r"\N" + " ".join(styled[mid:])


def _wrap_lines(text: str, max_chars: int, max_lines: int) -> list[str]:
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
    return lines[:max_lines]


def wrap_ass_text(text: str, max_chars: int = 50, max_lines: int = 6) -> str:
    return r"\N".join(esc_ass(ln) for ln in _wrap_lines(text, max_chars, max_lines))


def format_key_point_ass(kp: str) -> str:
    """Formatea el concepto clave en NEGRITAS más grande (42px) blanco puro arriba del cuerpo."""
    txt = str(kp or "").strip()
    title_part = ""
    body_part = ""
    # Pattern B: "Big Bang (Big Bang: modelo cosmológico...)"
    m_b = re.match(r"^([^(]+?)\s*\([^:]+:\s*(.+?)\)\.?$", txt)
    # Pattern A: "Innovación: capacidad humana universal..."
    m_a = re.match(r"^([^:]{2,70}):\s*(.+)$", txt)
    if m_b:
        title_part = m_b.group(1).strip()
        body_part = m_b.group(2).strip()
    elif m_a:
        title_part = m_a.group(1).strip()
        body_part = m_a.group(2).strip()
    else:
        words = txt.split()
        title_part = " ".join(words[:3])
        body_part = " ".join(words[3:])

    t_wrapped = r"\N".join(esc_ass(ln) for ln in _wrap_lines(title_part, 26, 2))
    if not body_part:
        return r"{\b1\fs42\c&H00FFFFFF&}" + t_wrapped
    b_wrapped = r"\N".join(esc_ass(ln) for ln in _wrap_lines(body_part, 38, 5))
    return (
        r"{\b1\fs42\c&H00FFFFFF&}" + t_wrapped
        + r"\N{\b0\fs29\c&H00E1D5CB&}" + b_wrapped
    )


def _short_module_title(title: str) -> str:
    s = str(title or "JóvenesSTEM").strip()
    if ":" in s:
        s = s.split(":", 1)[0].strip()
    if len(s) > 36:
        s = s[:35].rsplit(" ", 1)[0].rstrip(",;:-·") + "…"
    return s


def _pick_yt_intro_split(entries: list[tuple[float, float, str]], total_dur: float) -> float:
    """Elige una pausa natural de frase en [12.0, 16.0] s para cortar de la intro 3D a las cartas."""
    if total_dur < 28.0:
        return round(min(10.0, total_dur * 0.30), 2)
    candidates = [e for _s, e, _t in entries if 12.0 <= e <= 16.0]
    if candidates:
        return round(min(candidates, key=lambda x: abs(x - 14.0)), 2)
    return 14.0


def build_youtube_3d_intro(mod_id: str, title: str, intro_out: Path, fps: int = 30, dur_sec: float = 14.5) -> Path | None:
    """
    Gold Standard v2 YouTube: retorna un intro 3D REAL, minimalista y LIMPIO (1920×1080, sin texto).
    1) Usa `engine/assets/intros/{mod_id}_youtube_intro3d_clean.mp4` si ya existe.
    2) Si existe Blender, invoca `engine/render_intro_youtube.py` para renderizarlo nativo 16:9 limpio.
    3) Fallback solo sin Blender: reencuadra `{mod_id}_reel1_intro3d_clean.mp4` en 16:9 oscuro desenfocado.
    """
    assets_dir = ROOT / "engine" / "assets"
    intros_dir = assets_dir / "intros"
    clean_clip = intros_dir / f"{mod_id}_youtube_intro3d_clean.mp4"
    if clean_clip.exists() and clean_clip.stat().st_size > 50_000:
        print(f"==> Reutilizando intro 3D YouTube limpio: {clean_clip.name}", flush=True)
        return clean_clip

    if shutil.which("blender"):
        render_script = ROOT / "engine" / "render_intro_youtube.py"
        if render_script.exists():
            print(f"==> Renderizando intro 3D YouTube 16:9 limpio ({dur_sec:.1f}s @ {fps}fps)...", flush=True)
            proc = subprocess.run([
                sys.executable, str(render_script),
                "--module", mod_id,
                "--fps", str(fps),
                "--duration", f"{dur_sec:.2f}",
            ])
            if proc.returncode == 0 and clean_clip.exists() and clean_clip.stat().st_size > 50_000:
                return clean_clip
            print(f"==> AVISO: render_intro_youtube.py salió con código {proc.returncode}.", flush=True)

    reel_clean = intros_dir / f"{mod_id}_reel1_intro3d_clean.mp4"
    if reel_clean.exists() and reel_clean.stat().st_size > 50_000:
        fc = (
            "[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            "gblur=sigma=32,eq=brightness=-0.26:saturation=1.10[bg];"
            "[0:v]scale=-2:1080[fg];"
            "[bg][fg]overlay=(W-w)/2:0,format=yuv420p[vout]"
        )
        intro_out.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            [
                "ffmpeg", "-y", "-t", f"{dur_sec:.2f}", "-i", str(reel_clean),
                "-filter_complex", fc, "-map", "[vout]",
                "-r", str(fps), "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                str(intro_out),
            ],
            capture_output=True, text=True,
        )
        if proc.returncode == 0 and intro_out.exists() and intro_out.stat().st_size > 50_000:
            print(f"==> Intro 3D YouTube adaptado desde clip limpio de Reel: {intro_out.name}", flush=True)
            return intro_out
    return None


def ensure_studio_loop(pal: dict, theme: dict, fps: int = 60) -> Path | None:
    """Renderiza (y cachea en SSD) el studio loop animado Gold Standard de 15s en HyperFrames 1920×1080."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    loop_mp4 = CACHE_DIR / f"yt_studio_v9_gold_{theme['key']}_{pal['name']}_{fps}fps.mp4"
    if loop_mp4.exists() and loop_mp4.stat().st_size > 150_000:
        print(f"==> Usando studio loop animado en caché: {loop_mp4.name}", flush=True)
        return loop_mp4

    proj_dir = CACHE_DIR / f"_hf_yt_studio_v9_gold_{theme['key']}_{pal['name']}"
    print(f"==> Construyendo studio HyperFrames Gold Standard ({theme['key']} · {pal['name']} @ {fps}fps) en {proj_dir}...", flush=True)
    build_youtube_studio_project(proj_dir, pal, theme=theme, loop_dur=15.0)

    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    hf_cmd = [
        "npx", "--yes", "hyperframes", "render", str(proj_dir),
        "-o", str(loop_mp4),
        "-f", str(fps),
        "-q", "standard",
    ]
    print(f"==> Ejecutando HyperFrames studio loop: {' '.join(hf_cmd)}", flush=True)
    proc = subprocess.run(hf_cmd, env=hf_env)
    if proc.returncode == 0 and loop_mp4.exists() and loop_mp4.stat().st_size > 100_000:
        print(f"==> Studio loop listo: {loop_mp4} ({loop_mp4.stat().st_size // 1024} KB)", flush=True)
        return loop_mp4

    print(f"==> AVISO: HyperFrames studio loop salió con código {proc.returncode}; usando fondo FFmpeg.", flush=True)
    return None


def build_srt_and_ass(
    entries: list[tuple[float, float, str]],
    srt_path: Path,
    ass_path: Path,
    mod: dict,
    chapter_title: str,
    total_dur: float,
    use_studio_bg: bool = True,
    t_intro: float = 0.0,
):
    # SRT
    srt_lines = []
    for i, (s, e, txt) in enumerate(entries, 1):
        srt_lines.append(f"{i}\n{fmt_srt_time(s)} --> {fmt_srt_time(e)}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Uniform Gold Standard v2 subtitle chunks (max 6 words, 54px balanced across 1-2 lines)
    chunks = []
    for s, e, txt in entries:
        words = txt.split()
        if len(words) <= 6:
            chunks.append((s, e, words))
        else:
            dur = max(0.4, e - s)
            groups = [words[i:i + 5] for i in range(0, len(words), 5)]
            cur = s
            for g in groups:
                gd = dur * (len(g) / len(words))
                chunks.append((cur, min(e, cur + gd), g))
                cur += gd

    mod_id = esc_ass(mod.get("id", ""))
    short_title = esc_ass(_short_module_title(mod.get("title", "JóvenesSTEM")))
    title = esc_ass(mod.get("title", "JóvenesSTEM"))
    clean_ch = esc_ass(re.sub(r"\s+", " ", chapter_title)[:64])
    key_points = [normalize_subtitle_text(clean_for_tts(k)) for k in (mod.get("keyPoints") or []) if str(k).strip()][:5]
    end_ass = fmt_ass_time(total_dur)
    t_body = max(0.0, min(total_dur - 1.0, float(t_intro)))
    body_start_ass = fmt_ass_time(t_body)

    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Pill,Noto Sans,26,&H00090D16,&H00090D16,&H0015CCFA,&H0015CCFA,-1,0,0,0,100,100,1.4,0,3,13,0,7,96,96,42,1",
        "Style: Chapter,Noto Sans,23,&H00F8BD38,&H00F8BD38,&H00090D16,&H00000000,-1,0,0,0,100,100,0.8,0,1,2,0,9,96,96,48,1",
        "Style: Title,Noto Sans,44,&H00FFFFFF,&H00FFFFFF,&H00090D16,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,8,120,120,74,1",
        "Style: CardLabel,Noto Sans,22,&H0015CCFA,&H0015CCFA,&H00090D16,&H00000000,-1,0,0,0,100,100,2.2,0,1,2,0,5,100,100,0,1",
        "Style: Card,Noto Sans,29,&H00F8FAFC,&H00F8FAFC,&H00090D16,&H80000000,0,0,0,0,100,100,0,0,1,3,2,5,100,100,0,1",
        "Style: Caption,Noto Sans,54,&H00FFFFFF,&H00FFFFFF,&H00090D16,&HC0000000,-1,0,0,0,100,100,0,0,1,4,2,2,240,240,148,1",
        "Style: Brand,Noto Sans,24,&H00CBD5E1,&H00CBD5E1,&H00090D16,&H00000000,0,0,0,0,100,100,1.2,0,1,2,0,1,96,96,34,1",
        "Style: CTA,Noto Sans,24,&H00F8BD38,&H00F8BD38,&H00090D16,&H00000000,-1,0,0,0,100,100,0.8,0,1,2,0,3,96,96,34,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,0:00:00.00,{end_ass},Pill,,0,0,0,,  MÓDULO {mod_id} · {short_title}  ",
        f"Dialogue: 2,0:00:00.00,{end_ass},Chapter,,0,0,0,,{clean_ch}",
        f"Dialogue: 2,{body_start_ass},{end_ass},Title,,0,0,0,,{wrap_ass_text(title, 54)}",
    ]

    if t_body > 0.2:
        # Footer legible durante la intro 3D (desde t_body el studio HyperFrames ya dibuja la barra inferior)
        ass.append(f"Dialogue: 1,0:00:00.00,{body_start_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com")
        ass.append(f"Dialogue: 1,0:00:00.00,{body_start_ass},CTA,,0,0,0,,Certifícate gratis · @jovenesstem")
    if not use_studio_bg:
        ass.append(f"Dialogue: 1,{body_start_ass},{end_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com")
        ass.append(f"Dialogue: 1,{body_start_ass},{end_ass},CTA,,0,0,0,,Certifícate gratis · @jovenesstem")

    # Rotating 5 Key-Point cards exclusively from t_body -> total_dur (NEVER float over the 3D intro)
    if key_points:
        body_span = max(1.0, total_dur - t_body)
        seg = body_span / len(key_points)
        for idx, kp in enumerate(key_points):
            st = t_body + idx * seg
            en = min(total_dur, t_body + (idx + 1) * seg)
            ass.append(
                f"Dialogue: 2,{fmt_ass_time(st)},{fmt_ass_time(en)},CardLabel,,0,0,0,,"
                f"{{\\pos(474,244)\\fad(320,300)}}CONCEPTO CLAVE"
            )
            ass.append(
                f"Dialogue: 2,{fmt_ass_time(st)},{fmt_ass_time(en)},Card,,0,0,0,,"
                f"{{\\pos(474,404)\\fad(320,300)}}{format_key_point_ass(kp)}"
            )

    # Uniform Gold Standard v2 captions (54px, 0.00s -> total_dur, identical on 3D intro and dark cards)
    for st, en, words in chunks:
        if en <= st:
            en = st + 0.35
        ass.append(
            f"Dialogue: 3,{fmt_ass_time(st)},{fmt_ass_time(en)},Caption,,0,0,0,,{{\\fad(50,50)}}{highlight_two_lines(words)}"
        )

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="ID del módulo JSweb, ej. 0.1")
    parser.add_argument("--voice", default="es-MX-DaliaNeural", help="Voz Edge TTS (fija: Dalia Mujer MX)")
    parser.add_argument("--rate", default="+6%", help="Velocidad Edge TTS")
    parser.add_argument("--fps", type=int, default=30, help="FPS de salida (30 default gold_standard_v2)")
    parser.add_argument("--no-intro3d", action="store_true", help="Omite el intro 3D real Gold Standard v2")
    args = parser.parse_args()

    mod, ch_title = load_module(args.module)
    mod_id = str(mod.get("id"))
    title = str(mod.get("title") or "").strip()
    full_text = clean_for_tts(strip_standards_footer(mod.get("fullText") or mod.get("content") or ""))
    if not full_text:
        print(f"El módulo {mod_id} no tiene contenido.", file=sys.stderr)
        sys.exit(1)

    intro = f"Bienvenido a Jóvenes STEM. Módulo {mod_id}: {title}."
    outro = (
        "Este módulo está basado en el Bluebook de Alberto Yépiz y alineado a los estándares NGSS, CSTA y SEP CONOCER. "
        "Valida lo que aprendiste hoy y certifícate como JovenSTEM con el tutor de IA en jovenesstem.com."
    )
    narration = prepare_tts_text(f"{intro} {full_text} {outro}")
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

    voice = "es-MX-DaliaNeural"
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
                    edge_bin, "--voice", voice, f"--rate={args.rate}",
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

    pal = _pick_palette(mod_id, 0)
    theme = get_chapter_theme(mod_id)
    studio_loop = ensure_studio_loop(pal, theme, fps=args.fps)
    use_studio = studio_loop is not None

    t_split = _pick_yt_intro_split(all_entries, total_dur) if (not args.no_intro3d and total_dur > 24.0) else 0.0
    intro3d_path = None
    if t_split > 0.0:
        intro3d_path = build_youtube_3d_intro(
            mod_id, title, CACHE_DIR / f"_yt_intro3d_{mod_id}.mp4", fps=args.fps, dur_sec=round(t_split + 0.45, 2)
        )
        if intro3d_path is None:
            t_split = 0.0

    build_srt_and_ass(all_entries, srt_file, ass_file, mod, ch_title, total_dur, use_studio_bg=use_studio, t_intro=t_split)

    dur_safe = max(1.0, total_dur)
    if use_studio:
        vis_dir = CACHE_DIR / f"_vis_{mod_id}"
        vis_concat = build_synced_visual_stream(all_entries, total_dur, vis_dir, pal, theme, mod_id=mod_id)
        xf = 0.45
        if intro3d_path is not None:
            t_act1 = t_split + xf
            if vis_concat is not None:
                fc = (
                    f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                    f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,"
                    f"drawbox=x=0:y=0:w=1920:h=160:color=0x04070f@0.42:t=fill,"
                    f"drawbox=x=0:y=830:w=1920:h=250:color=0x04070f@0.56:t=fill,format=yuv420p,settb=AVTB[act1];"
                    f"[1:v][2:v]overlay=x=971:y='217+4*sin(t*1.6)':shortest=0,fps={args.fps},"
                    f"trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                    f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f},"
                    f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                    f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                    f"ass={ass_file},format=yuv420p[vout]"
                )
                print(f"==> Componiendo YouTube gold_standard_v2 (3D 0->{t_split:.1f}s + cartas + subtítulos uniformes 54px)...", flush=True)
                subprocess.run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-f", "concat", "-safe", "0", "-i", str(vis_concat),
                        "-i", str(audio_mp3),
                        "-filter_complex", fc,
                        "-map", "[vout]", "-map", "3:a:0",
                        "-r", str(args.fps),
                        "-t", f"{dur_safe:.2f}",
                        "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                        "-movflags", "+faststart",
                        "-shortest",
                        str(out_mp4),
                    ],
                    check=True,
                )
            else:
                fc = (
                    f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                    f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,"
                    f"drawbox=x=0:y=0:w=1920:h=160:color=0x04070f@0.42:t=fill,"
                    f"drawbox=x=0:y=830:w=1920:h=250:color=0x04070f@0.56:t=fill,format=yuv420p,settb=AVTB[act1];"
                    f"[1:v]fps={args.fps},trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                    f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f},"
                    f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                    f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                    f"ass={ass_file},format=yuv420p[vout]"
                )
                print(f"==> Componiendo YouTube gold_standard_v2 (3D 0->{t_split:.1f}s + studio + subtítulos uniformes 54px)...", flush=True)
                subprocess.run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-i", str(audio_mp3),
                        "-filter_complex", fc,
                        "-map", "[vout]", "-map", "2:a:0",
                        "-r", str(args.fps),
                        "-t", f"{dur_safe:.2f}",
                        "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                        "-movflags", "+faststart",
                        "-shortest",
                        str(out_mp4),
                    ],
                    check=True,
                )
        elif vis_concat is not None:
            fc = (
                "[0:v][1:v]overlay=x=971:y='217+4*sin(t*1.6)':shortest=0[bg];"
                "[bg]drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                f"ass={ass_file}[vout]"
            )
            print(f"==> Componiendo YouTube split-screen @ {args.fps}fps ({pal['name']} + guion gráfico)...", flush=True)
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-stream_loop", "-1", "-i", str(studio_loop),
                    "-f", "concat", "-safe", "0", "-i", str(vis_concat),
                    "-i", str(audio_mp3),
                    "-filter_complex", fc,
                    "-map", "[vout]", "-map", "2:a",
                    "-r", str(args.fps),
                    "-t", f"{dur_safe:.2f}",
                    "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    "-movflags", "+faststart",
                    "-shortest",
                    str(out_mp4),
                ],
                check=True,
            )
        else:
            vf = (
                "drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                f"ass={ass_file}"
            )
            print(f"==> Componiendo YouTube animado ({pal['name']} + 2 monitos) con FFmpeg...", flush=True)
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-stream_loop", "-1", "-i", str(studio_loop),
                    "-i", str(audio_mp3),
                    "-t", f"{dur_safe:.2f}",
                    "-vf", vf,
                    "-c:v", "libx264", "-crf", "22", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    "-movflags", "+faststart",
                    "-shortest",
                    str(out_mp4),
                ],
                check=True,
            )
    else:
        vf = (
            "drawgrid=w=80:h=80:t=1:c=0x1e293b@0.55,"
            "drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.9:t=fill,"
            f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
            "vignette=angle=PI/4,"
            f"ass={ass_file}"
        )
        print(f"==> Renderizando YouTube 1080p (fallback FFmpeg @ {args.fps}fps)...", flush=True)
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
    kp_bullets = "\n".join(f"• {normalize_subtitle_text(clean_for_tts(k))}" for k in (mod.get("keyPoints") or [])[:5])
    meta = {
        "module_id": mod_id,
        "slot": "youtube",
        "title": f"{title} | Módulo {mod_id} — Clase Completa JóvenesSTEM",
        "description": (
            f"Escucha la lectura completa del Módulo {mod_id}: {title} ({clean_ch}).\n\n"
            f"Puntos clave que aprenderás:\n{kp_bullets}\n\n"
            f"🚀 Valida lo que aprendiste hoy y certifícate como JovenSTEM con el tutor de IA en:\n"
            f"https://jovenesstem.com\n\n"
            f"📸 Síguenos en Instagram: https://www.instagram.com/jovenesstem/\n\n"
            f"#JóvenesSTEM #STEM #Ciencia #Tecnología #Educación #Ingeniería"
        ),
        "tags": ["JóvenesSTEM", "STEM", "Educación", "Ciencia", "Tecnología", f"Módulo {mod_id}", title],
        "voice": voice,
        "durationSec": round(total_dur, 1),
        "words": len(narration.split()),
        "resolution": "1920x1080",
        "fps": args.fps,
        "visual_profile": "gold_standard_v2",
        "intro3dSec": round(t_split, 2),
        "studioLoop": pal["name"] if use_studio else "ffmpeg-fallback",
    }
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"LISTO (YouTube): {out_mp4} ({meta_file.name})", flush=True)


if __name__ == "__main__":
    main()
