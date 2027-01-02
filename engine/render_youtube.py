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
import hashlib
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
from youtube_cta_3d_builder import render_youtube_cta_3d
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


def enrich_youtube_sections(raw_text: str) -> str:
    """Agrega encuadre hablado breve en 'Conexiones profesionales' y 'Preguntas de reflexión' (sin duplicar)."""
    t = str(raw_text or "")
    low = t.lower()

    if "dónde podrías trabajar con este conocimiento" not in low:
        t = re.sub(
            r"(?im)^([ \t>*#]*)(conexiones\s+profesionales(?:\s+y\s+campo\s+laboral)?[^\n]*)\n",
            r"\1\2\nAntes de pasar al cierre, veamos dónde podrías trabajar con este conocimiento: estas son las industrias y carreras reales donde se aplica directamente lo que acabas de aprender.\n",
            t,
            count=1,
        )

    if "sirven para poner a prueba tu criterio" not in t.lower():
        t = re.sub(
            r"(?im)^([ \t>*#]*)(preguntas\s+de\s+reflexi[oó]n(?:\s+y\s+an[aá]lisis)?[^\n]*)\n",
            r"\1\2\nLlegamos a la sección de preguntas de reflexión. Estas preguntas no son un examen para memorizar: sirven para poner a prueba tu criterio, conectar lo que viste con problemas reales y prepararte para la validación interactiva con el tutor de inteligencia artificial en jovenesstem.com. Pausa el video unos segundos después de cada pregunta y piensa tu propia respuesta.\n",
            t,
            count=1,
        )
    return t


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


def _chunk_yt_reels_words(entries: list[tuple[float, float, str]], max_words: int = 4, max_chars: int = 28) -> list[tuple[float, float, list[str]]]:
    """Divide cada entrada VTT en bloques cortos estilo Reels (máx 4 palabras / 28 chars) para 108 px limpios."""
    chunks: list[tuple[float, float, list[str]]] = []
    for s, e, txt in entries:
        words = [w for w in str(txt or "").split() if w]
        if not words:
            continue
        groups: list[list[str]] = []
        cur: list[str] = []
        for w in words:
            cand = " ".join(cur + [w])
            if cur and (len(cur) >= max_words or len(cand) > max_chars):
                groups.append(cur)
                cur = [w]
            else:
                cur.append(w)
        if cur:
            groups.append(cur)
        total_chars = max(1, sum(max(2, len(w)) for g in groups for w in g))
        span = max(0.35, float(e) - float(s))
        t_cur = float(s)
        for gi, g in enumerate(groups):
            g_chars = sum(max(2, len(w)) for w in g)
            gd = span * (g_chars / total_chars)
            t_end = float(e) if gi == len(groups) - 1 else min(float(e), t_cur + max(0.18, gd))
            chunks.append((t_cur, max(t_cur + 0.16, t_end), g))
            t_cur = t_end
    return chunks


def _format_smooth_kf_lines(words: list[str], span_sec: float) -> str:
    """Karaoke nativo ASS \\kf fluido a 60 fps: barrido suave blanco -> #facc15 sin saltos ni reflow."""
    if not words:
        return ""
    total_chars = max(1, sum(max(2, len(w)) for w in words))
    total_cs = max(16, int(round(span_sec * 100)))
    parts = []
    used_cs = 0
    for i, w in enumerate(words):
        if i == len(words) - 1:
            cs = max(6, total_cs - used_cs)
        else:
            cs = max(6, int(round(total_cs * (max(2, len(w)) / total_chars))))
            used_cs += cs
        parts.append(rf"{{\kf{cs}}}{esc_ass(w)}")
    if len(parts) <= 2 or len(" ".join(words)) <= 22:
        return " ".join(parts)
    mid = (len(parts) + 1) // 2
    return " ".join(parts[:mid]) + r"\N" + " ".join(parts[mid:])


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
    """Elige una pausa natural de frase en [10.0, 15.0] s para cortar de la intro Manim a las cartas."""
    if total_dur < 28.0:
        return round(min(10.0, total_dur * 0.30), 2)
    candidates = [e for _s, e, _t in entries if 10.0 <= e <= 15.0]
    if candidates:
        return round(min(candidates, key=lambda x: abs(x - 12.5)), 2)
    return 12.5


def _pick_yt_outro_split(entries: list[tuple[float, float, str]], total_dur: float, t_intro: float) -> float:
    """Detecta el inicio del cierre Bluebook/CTA para insertar el final 16:9 con click 3D."""
    if total_dur < t_intro + 18.0:
        return 0.0
    for s, _e, txt in reversed(entries):
        low = txt.lower()
        if s > total_dur - 26.0 and ("bluebook" in low or "valida lo que aprendiste" in low or "certifícate" in low):
            if s > t_intro + 8.0:
                return round(max(t_intro + 8.0, s), 2)
    return round(max(t_intro + 8.0, total_dur - 10.5), 2)


def build_youtube_manim_intro(
    mod_id: str,
    title: str,
    chapter_title: str,
    key_points: list[str],
    intro_out: Path,
    fps: int = 60,
    dur_sec: float = 12.5,
) -> Path | None:
    """
    Gold Standard v3 YouTube: intro 100% Manim 3Blue1Brown nativa 16:9 (1920×1080, sin Blender).
    """
    motion_py = ROOT / ".venv_motion" / "bin" / "python3"
    scene_file = ROOT / "engine" / "scenes" / "manim_youtube_generic.py"
    if not (motion_py.exists() and scene_file.exists()):
        print("==> AVISO: .venv_motion o manim_youtube_generic.py no disponibles; omitiendo intro Manim.", flush=True)
        return None

    intro_out.parent.mkdir(parents=True, exist_ok=True)
    spec_dir = CACHE_DIR / f"_yt_manim_{mod_id}"
    if spec_dir.exists():
        shutil.rmtree(spec_dir)
    spec_dir.mkdir(parents=True, exist_ok=True)
    spec_json = spec_dir / "spec.json"
    spec_json.write_text(json.dumps({
        "module_id": mod_id,
        "title": title,
        "chapter": re.sub(r"\s+", " ", chapter_title).strip(),
        "key_points": [normalize_subtitle_text(clean_for_tts(k)) for k in (key_points or [])[:3]],
        "duration": round(float(dur_sec), 2),
    }, ensure_ascii=False), encoding="utf-8")

    env = os.environ.copy()
    env["MANIM_YT_SPEC_JSON"] = str(spec_json)
    print(f"==> Renderizando intro Manim 3Blue1Brown 16:9 ({dur_sec:.1f}s @ {fps}fps)...", flush=True)
    proc = subprocess.run([
        str(motion_py), "-m", "manim", "--media_dir", str(spec_dir / "media"),
        "-r", "1920,1080", "--fps", str(fps),
        str(scene_file), "YouTubeManimIntro",
    ], env=env)
    if proc.returncode == 0:
        found = next((spec_dir / "media").rglob("YouTubeManimIntro.mp4"), None)
        if found and found.stat().st_size > 20_000:
            shutil.copy2(found, intro_out)
            return intro_out
    print(f"==> AVISO: Manim intro YouTube salió con código {proc.returncode}.", flush=True)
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
    t_outro: float = 0.0,
):
    # SRT
    srt_lines = []
    for i, (s, e, txt) in enumerate(entries, 1):
        srt_lines.append(f"{i}\n{fmt_srt_time(s)} --> {fmt_srt_time(e)}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Reels-style short chunks (max 4 words / 28 chars) for crisp 108px word-by-word karaoke captions
    chunks = _chunk_yt_reels_words(entries, max_words=4, max_chars=28)

    mod_id = esc_ass(mod.get("id", ""))
    short_title = esc_ass(_short_module_title(mod.get("title", "JóvenesSTEM")))
    title = esc_ass(mod.get("title", "JóvenesSTEM"))
    clean_ch = esc_ass(re.sub(r"\s+", " ", chapter_title)[:64])
    key_points = [normalize_subtitle_text(clean_for_tts(k)) for k in (mod.get("keyPoints") or []) if str(k).strip()][:5]
    end_ass = fmt_ass_time(total_dur)
    t_body = max(0.0, min(total_dur - 1.0, float(t_intro)))
    t_body_end = float(t_outro) if (t_outro and t_outro > t_body + 2.0 and t_outro < total_dur - 1.0) else total_dur
    body_start_ass = fmt_ass_time(t_body)
    body_end_ass = fmt_ass_time(t_body_end)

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
        "Style: Caption,Noto Sans,76,&H0015CCFA,&H00FFFFFF,&H00090D16,&HD0000000,-1,0,0,0,100,100,0,0,1,5,2,2,220,220,175,1",
        "Style: CaptionCTA,Noto Sans,52,&H0015CCFA,&H00FFFFFF,&H00090D16,&HD0000000,-1,0,0,0,100,100,0,0,1,4,2,2,180,180,30,1",
        "Style: Brand,Noto Sans,24,&H00CBD5E1,&H00CBD5E1,&H00090D16,&H00000000,0,0,0,0,100,100,1.2,0,1,2,0,1,96,96,34,1",
        "Style: CTA,Noto Sans,24,&H00F8BD38,&H00F8BD38,&H00090D16,&H00000000,-1,0,0,0,100,100,0.8,0,1,2,0,3,96,96,34,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,{body_start_ass},{body_end_ass},Pill,,0,0,0,,  MÓDULO {mod_id} · {short_title}  ",
        f"Dialogue: 2,{body_start_ass},{body_end_ass},Chapter,,0,0,0,,{clean_ch}",
        f"Dialogue: 2,{body_start_ass},{body_end_ass},Title,,0,0,0,,{wrap_ass_text(title, 54)}",
    ]

    if not use_studio_bg:
        ass.append(f"Dialogue: 1,{body_start_ass},{body_end_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com")
        ass.append(f"Dialogue: 1,{body_start_ass},{body_end_ass},CTA,,0,0,0,,Certifícate gratis · @jovenesstem")

    # Rotating 5 Key-Point cards exclusively from t_body -> t_body_end (never over Manim intro or 3D CTA finale)
    if key_points:
        body_span = max(1.0, t_body_end - t_body)
        seg = body_span / len(key_points)
        for idx, kp in enumerate(key_points):
            st = t_body + idx * seg
            en = min(t_body_end, t_body + (idx + 1) * seg)
            ass.append(
                f"Dialogue: 2,{fmt_ass_time(st)},{fmt_ass_time(en)},CardLabel,,0,0,0,,"
                f"{{\\pos(474,244)\\fad(320,300)}}CONCEPTO CLAVE"
            )
            ass.append(
                f"Dialogue: 2,{fmt_ass_time(st)},{fmt_ass_time(en)},Card,,0,0,0,,"
                f"{{\\pos(474,404)\\fad(320,300)}}{format_key_point_ass(kp)}"
            )

    # Silky 60fps ASS \kf karaoke sweep (-30% size: 76px body / 52px CTA) — 1 smooth event per chunk, zero jitter
    for st, en, words in chunks:
        if en <= st:
            en = st + 0.35
        span = max(0.16, en - st)
        is_cta = (t_body_end < total_dur - 1.0) and (st >= t_body_end - 0.15)
        style_name = "CaptionCTA" if is_cta else "Caption"
        move_tag = r"\move(960,1058,960,1050,0,110)" if is_cta else r"\move(960,916,960,905,0,110)"
        ass.append(
            f"Dialogue: 3,{fmt_ass_time(st)},{fmt_ass_time(en)},{style_name},,0,0,0,,"
            f"{{{move_tag}\\fad(85,65)}}{_format_smooth_kf_lines(words, span)}"
        )

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def _compute_yt_pivot_u(entries: list[tuple[float, float, str]], act1_dur: float) -> float:
    """Detecta el pivote narrativo real en los primeros segundos del VTT para sincronizar el 3D 16:9."""
    kws = (
        "pero", "sin embargo", "hoy", "por eso", "evidencia", "sistema", "energía",
        "tecnología", "universo", "ciencia", "algoritmo", "patente", "inglés",
    )
    low_t = max(1.8, act1_dur * 0.25)
    high_t = max(low_t + 1.0, act1_dur * 0.80)
    for s, _e, txt in entries:
        if s > high_t:
            break
        if s >= low_t and any(k in txt.lower() for k in kws):
            return round(max(0.25, min(0.78, s / max(1.0, act1_dur))), 3)
    return 0.48


def _render_yt_blender_intro(
    scene_script: Path,
    out_mp4: Path,
    dur_sec: float,
    fps: int = 60,
    spec_extra: dict | None = None,
    extra_args: list[str] | None = None,
) -> Path | None:
    """Ejecuta un script Blender 5.0.1 (dedicado o 8 Arquetipos 16:9) a 1920x1080 @ 24 spp y empaqueta a 60 fps."""
    if not scene_script.is_file() or shutil.which("blender") is None:
        return None
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        frames_dir = td_p / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        spec_json = td_p / "spec.json"
        blender_fps = 30
        frame_count = max(30, int(round(dur_sec * blender_fps)))
        payload = {"frame_count": frame_count, "width": 1920, "height": 1080}
        if spec_extra:
            payload.update(spec_extra)
        spec_json.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        try:
            print(f"==> Blender 5.0.1 YouTube 16:9 ({scene_script.name}, {frame_count} frames · {dur_sec:.1f}s @ 24spp)", flush=True)
            cmd = [
                "blender", "-b", "--factory-startup",
                "--python", str(scene_script),
                "--", "--spec", str(spec_json), "--out", str(frames_dir / "frame.png"),
                "--fps", str(blender_fps), "--samples", "24", "--res-scale", "100",
            ]
            if extra_args:
                cmd.extend(extra_args)
            subprocess.run(cmd, check=True)
            pngs = sorted((frames_dir / "frame").glob("frame_*.png")) or sorted(frames_dir.glob("*.png"))
            if not pngs:
                return None
            pattern = str(pngs[0].parent / "frame_%04d.png")
            print(f"==> Interpolando Intro 3D YouTube 30→{fps} fps ({dur_sec:.1f}s)...", flush=True)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-framerate", str(blender_fps), "-i", pattern,
                    "-vf",
                    f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                    f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    str(out_mp4),
                ],
                check=True,
            )
            return out_mp4 if out_mp4.is_file() else None
        except Exception as exc:
            print(f"==> AVISO: Intro Blender 3D 16:9 falló ({exc}); usando fallback Manim 16:9.", flush=True)
            return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="ID del módulo JSweb, ej. 0.1")
    parser.add_argument("--voice", default="es-MX-DaliaNeural", help="Voz Edge TTS (fija: Dalia Mujer MX)")
    parser.add_argument("--rate", default="+6%", help="Velocidad Edge TTS")
    parser.add_argument("--fps", type=int, default=60, help="FPS de salida (60 default permanente)")
    parser.add_argument("--no-intro3d", action="store_true", help="Omite el intro Acto 1 (gold_standard_v4_final)")
    parser.add_argument("--intro3d-video", default="", help="Ruta opcional a un intro 16:9 Blender 5.0.1 / Three.js fotorrealista para Acto 1")
    parser.add_argument("--founder-clip", default="", help="Ruta opcional a clip corto real de Alberto (PiP circular en cierre)")
    parser.add_argument("--regen-tts", action="store_true", help="Forzar regeneración de audio/subtítulos TTS")
    args = parser.parse_args()

    mod, ch_title = load_module(args.module)
    mod_id = str(mod.get("id"))
    title = str(mod.get("title") or "").strip()
    full_text = clean_for_tts(enrich_youtube_sections(strip_standards_footer(mod.get("fullText") or mod.get("content") or "")))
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
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tts_cache_json = CACHE_DIR / f"_yt_tts_{mod_id}.json"
    narration_hash = hashlib.sha256(f"{narration}|{voice}|{args.rate}".encode("utf-8")).hexdigest()
    all_entries = []
    cached_ok = False
    if not args.regen_tts and audio_mp3.exists() and tts_cache_json.exists():
        try:
            c_obj = json.loads(tts_cache_json.read_text(encoding="utf-8"))
            if c_obj.get("hash") == narration_hash and isinstance(c_obj.get("entries"), list) and c_obj["entries"]:
                all_entries = [(float(e[0]), float(e[1]), str(e[2])) for e in c_obj["entries"]]
                cached_ok = True
                print(f"==> Reutilizando audio TTS YouTube en caché (SHA-256 idéntico): {audio_mp3.name}", flush=True)
        except Exception:
            cached_ok = False

    if not cached_ok:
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
        tts_cache_json.write_text(
            json.dumps({"hash": narration_hash, "entries": all_entries}, ensure_ascii=False),
            encoding="utf-8",
        )

    total_dur = get_duration(audio_mp3)
    print(f"==> Audio completo: {total_dur:.2f}s ({total_dur/60:.1f} min)", flush=True)

    pal = _pick_palette(mod_id, 0)
    theme = get_chapter_theme(mod_id)
    studio_loop = ensure_studio_loop(pal, theme, fps=args.fps)
    use_studio = studio_loop is not None

    t_split = _pick_yt_intro_split(all_entries, total_dur) if (not args.no_intro3d and total_dur > 24.0) else 0.0
    intro3d_path = None
    intro_source = "none"
    if t_split > 0.0:
        custom_intro = Path(args.intro3d_video).expanduser() if args.intro3d_video else None
        asset_intro_1 = ROOT / "engine" / "assets" / "intros" / f"{mod_id}_youtube_intro3d.mp4"
        asset_intro_2 = ROOT / "engine" / "assets" / "intros" / f"{mod_id}_youtube_intro3d_clean.mp4"
        blender_script = ROOT / "engine" / "scenes" / f"yt_{mod_id.replace('.', '_')}_intro3d.py"
        generic_yt_3d = ROOT / "engine" / "scenes" / "yt_intro3d_generic.py"
        yt_pivot_u = _compute_yt_pivot_u(all_entries, t_split)

        if custom_intro is not None and custom_intro.is_file():
            intro3d_path = custom_intro
            intro_source = "custom_video"
            print(f"==> Usando intro 3D fotorrealista personalizado (gold_standard_v4_final): {intro3d_path}", flush=True)
        elif asset_intro_1.is_file():
            intro3d_path = asset_intro_1
            intro_source = "assets_intro3d"
            print(f"==> Auto-detectado intro 3D 16:9 en assets: {intro3d_path}", flush=True)
        elif asset_intro_2.is_file():
            intro3d_path = asset_intro_2
            intro_source = "assets_intro3d"
            print(f"==> Auto-detectado intro 3D 16:9 limpio en assets: {intro3d_path}", flush=True)
        elif blender_script.is_file():
            print(f"==> Renderizando intro 3D Blender 5.0.1 16:9 dedicado ({blender_script.name}, 1920x1080 @ 24spp)...", flush=True)
            intro3d_path = _render_yt_blender_intro(
                blender_script, CACHE_DIR / f"_yt_3d_intro_{mod_id}.mp4",
                dur_sec=round(t_split + 0.45, 2), fps=args.fps,
                spec_extra={"module_id": mod_id, "title": title, "pivot_u": yt_pivot_u},
            )
            if intro3d_path is not None:
                intro_source = "blender_3d_16x9_dedicated"
        elif generic_yt_3d.is_file():
            print(f"==> Renderizando intro 3D Blender 5.0.1 16:9 (8 Arquetipos Cinema 3D · pivot_u={yt_pivot_u:.2f})...", flush=True)
            intro3d_path = _render_yt_blender_intro(
                generic_yt_3d, CACHE_DIR / f"_yt_3d_intro_{mod_id}.mp4",
                dur_sec=round(t_split + 0.45, 2), fps=args.fps,
                spec_extra={
                    "module_id": mod_id,
                    "title": title,
                    "script": full_text[:1200],
                    "key_points": [normalize_subtitle_text(clean_for_tts(k)) for k in (mod.get("keyPoints") or [])[:4]],
                    "pivot_u": yt_pivot_u,
                },
                extra_args=["--module", mod_id],
            )
            if intro3d_path is not None:
                intro_source = "blender_3d_16x9_archetype"

        if intro3d_path is None:
            intro3d_path = build_youtube_manim_intro(
                mod_id, title, ch_title, mod.get("keyPoints") or [],
                CACHE_DIR / f"_yt_manim_intro_{mod_id}.mp4",
                fps=args.fps, dur_sec=round(t_split + 0.45, 2),
            )
            if intro3d_path is not None:
                intro_source = "manim_3b1b_16x9"

        if intro3d_path is None:
            t_split = 0.0

    t_outro = _pick_yt_outro_split(all_entries, total_dur, t_split) if (not args.no_intro3d and total_dur > 28.0) else 0.0
    cta3d_path = None
    if t_outro > 0.0:
        cta_dur = max(4.0, round(total_dur - t_outro + 0.45, 2))
        print(f"==> Renderizando cierre YouTube 16:9 con click 3D ({cta_dur:.1f}s @ {args.fps}fps)...", flush=True)
        try:
            cta3d_path = render_youtube_cta_3d(
                mod_id, title, CACHE_DIR / f"_yt_cta3d_{mod_id}.mp4", CACHE_DIR, duration=cta_dur, fps=args.fps
            )
        except Exception as exc:
            print(f"==> AVISO: CTA 3D YouTube falló ({exc}); continuando sin cierre 3D.", flush=True)
            cta3d_path = None
        if cta3d_path is None:
            t_outro = 0.0

    build_srt_and_ass(
        all_entries, srt_file, ass_file, mod, ch_title, total_dur,
        use_studio_bg=use_studio, t_intro=t_split, t_outro=t_outro,
    )

    dur_safe = max(1.0, total_dur)
    if use_studio:
        vis_dir = CACHE_DIR / f"_vis_{mod_id}"
        vis_concat = build_synced_visual_stream(all_entries, total_dur, vis_dir, pal, theme, mod_id=mod_id)
        xf = 0.45
        if intro3d_path is not None:
            t_act1 = t_split + xf
            body_trim_end = (t_outro + xf) if cta3d_path is not None else dur_safe
            if vis_concat is not None:
                if cta3d_path is not None:
                    fc = (
                        f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act1];"
                        f"[1:v][2:v]overlay=x=971:y='217+4*sin(t*1.6)':shortest=0,fps={args.fps},"
                        f"trim=start={t_split:.3f}:end={body_trim_end:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                        f"[3:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=4,setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act3];"
                        f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f}[m12];"
                        f"[m12][act3]xfade=transition=fade:duration={xf:.2f}:offset={t_outro:.3f},"
                        f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                        f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                        f"ass={ass_file},format=yuv420p[vout]"
                    )
                    ff_inputs = [
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-f", "concat", "-safe", "0", "-i", str(vis_concat),
                        "-i", str(cta3d_path),
                        "-i", str(audio_mp3),
                    ]
                    audio_map = "4:a:0"
                else:
                    fc = (
                        f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act1];"
                        f"[1:v][2:v]overlay=x=971:y='217+4*sin(t*1.6)':shortest=0,fps={args.fps},"
                        f"trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                        f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f},"
                        f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                        f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                        f"ass={ass_file},format=yuv420p[vout]"
                    )
                    ff_inputs = [
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-f", "concat", "-safe", "0", "-i", str(vis_concat),
                        "-i", str(audio_mp3),
                    ]
                    audio_map = "3:a:0"
                print(f"==> Componiendo YouTube gold_standard_v4_final (Acto 1 0->{t_split:.1f}s + cartas + CTA 3D)...", flush=True)
                subprocess.run(
                    [
                        "ffmpeg", "-y",
                        *ff_inputs,
                        "-filter_complex", fc,
                        "-map", "[vout]", "-map", audio_map,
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
                if cta3d_path is not None:
                    fc = (
                        f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act1];"
                        f"[1:v]fps={args.fps},trim=start={t_split:.3f}:end={body_trim_end:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                        f"[2:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=4,setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act3];"
                        f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f}[m12];"
                        f"[m12][act3]xfade=transition=fade:duration={xf:.2f}:offset={t_outro:.3f},"
                        f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                        f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                        f"ass={ass_file},format=yuv420p[vout]"
                    )
                    ff_inputs = [
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-i", str(cta3d_path),
                        "-i", str(audio_mp3),
                    ]
                    audio_map = "3:a:0"
                else:
                    fc = (
                        f"[0:v]fps={args.fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                        f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act1];"
                        f"[1:v]fps={args.fps},trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[act2];"
                        f"[act1][act2]xfade=transition=fade:duration={xf:.2f}:offset={t_split:.3f},"
                        f"drawbox=x=0:y=0:w=1920:h=10:color=0x0f172a@0.75:t=fill,"
                        f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
                        f"ass={ass_file},format=yuv420p[vout]"
                    )
                    ff_inputs = [
                        "-i", str(intro3d_path),
                        "-stream_loop", "-1", "-i", str(studio_loop),
                        "-i", str(audio_mp3),
                    ]
                    audio_map = "2:a:0"
                print(f"==> Componiendo YouTube gold_standard_v4_final (Acto 1 0->{t_split:.1f}s + studio + CTA 3D)...", flush=True)
                subprocess.run(
                    [
                        "ffmpeg", "-y",
                        *ff_inputs,
                        "-filter_complex", fc,
                        "-map", "[vout]", "-map", audio_map,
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

    # Si se pasó --founder-clip (o existe exportar/_founder_clips/<mod>_youtube.mp4), agregar burbuja PiP circular en cierre CTA
    founder_clip = Path(args.founder_clip).expanduser().resolve() if args.founder_clip else None
    if founder_clip is None or not founder_clip.is_file():
        cand_clip = EXPORT_DIR / "_founder_clips" / f"{mod_id}_youtube.mp4"
        founder_clip = cand_clip if cand_clip.is_file() else None
    if founder_clip is not None and out_mp4.is_file() and t_outro > 0.0:
        print(f"==> Integrando burbuja PiP circular de Alberto en cierre YouTube: {founder_clip.name}", flush=True)
        tmp_pip = out_mp4.with_name(f"._pip_{out_mp4.name}")
        fc_pip = (
            f"[1:v]fps={args.fps},scale=240:240:force_original_aspect_ratio=increase,crop=240:240,format=yuva420p,"
            f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='if(lte(hypot(X-120,Y-120),116),255,0)',"
            f"setpts=PTS+{t_outro:.2f}/TB[pip];"
            f"[0:v][pip]overlay=x=1620:y=680:enable='between(t,{t_outro:.2f},{dur_safe:.2f})':eof_action=pass,format=yuv420p[vout]"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(out_mp4), "-stream_loop", "-1", "-i", str(founder_clip),
                "-filter_complex", fc_pip, "-map", "[vout]", "-map", "0:a:0",
                "-r", str(args.fps), "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", "-shortest", str(tmp_pip),
            ],
            check=True,
        )
        tmp_pip.replace(out_mp4)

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
        "visual_profile": "gold_standard_v4_final",
        "introAct1Sec": round(t_split, 2),
        "introAct1Source": intro_source,
        "outroCta3dSec": round(total_dur - t_outro, 2) if t_outro > 0 else 0.0,
        "studioLoop": pal["name"] if use_studio else "ffmpeg-fallback",
    }
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"LISTO (YouTube): {out_mp4} ({meta_file.name})", flush=True)


if __name__ == "__main__":
    main()
