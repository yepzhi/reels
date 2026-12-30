#!/usr/bin/env python3
"""
engine/light_editorial_builder.py — Perfil visual `light_editorial_youth_v1` (HyperFrames).
Diseñado exclusivamente para el tryout de `0.4 Reel 1` según REEL_0.4_REEL1_MODELO_GENERACION.md:
- Fondo marfil frío #F7F8FC con lavados pastel azul cielo / coral (cero negro/neón/3D pesado)
- Tinta #172033, acentos funcionales: Azul #4F7DF3, Coral #FF6B5E, Menta #35B89A, Mandarina #FF9A4D, Violeta #9A77E8
- 7 beats didácticos conectados: Horizonte -> Brújula -> 4 pasos (en orden + flecha retorno)
  -> Parece vs Se comprueba -> Curiosidad con dirección -> YouTube -> CTA
- Ilustraciones 100% SVG/CSS propias (cero descargas, cero dependencias de Iconify)
- VTT exacto como reloj maestro (sub-cue timing por carácter para los 4 pasos y subtítulos)
- Gramática de movimiento suave: power2.out / power3.out (280–420 ms), un solo zoom-through
"""
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

from tts_utils import normalize_subtitle_text


# Paleta oficial light_editorial_youth_v1
C_BG = "#F7F8FC"
C_BG_ALT = "#F1F4FB"
C_INK = "#172033"
C_INK_SOFT = "#4B5670"
C_INK_MUTE = "#6B768F"
C_CARD = "#FFFFFF"
C_BORDER = "rgba(23, 32, 51, 0.085)"
C_BLUE = "#4F7DF3"
C_CORAL = "#FF6B5E"
C_MINT = "#35B89A"
C_ORANGE = "#FF9A4D"
C_VIOLET = "#9A77E8"


def _norm(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(s or "").lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _parse_vtt_cues(vtt_path: Path) -> list[tuple[float, float, str]]:
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    cues: list[tuple[float, float, str]] = []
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
        cues.append((to_sec(m.group(1)), to_sec(m.group(2)), txt))
    return cues


def _find_phrase_time(
    cues: list[tuple[float, float, str]],
    pattern: str,
    fallback: float,
    snap_to_cue_start_if_within: int = 0,
) -> float:
    """Encuentra el timestamp exacto (proporcional por carácter) de una frase dentro de un cue VTT."""
    pat = re.compile(pattern, re.IGNORECASE)
    for st, en, txt in cues:
        norm_txt = _norm(txt)
        m = pat.search(norm_txt)
        if m:
            if snap_to_cue_start_if_within > 0 and m.start() <= snap_to_cue_start_if_within:
                return round(st, 3)
            span = max(0.2, en - st)
            ratio = m.start() / max(1, len(norm_txt))
            return round(st + span * ratio, 3)
    return round(fallback, 3)


def _chunk_vtt_editorial(vtt_cues: list[tuple[float, float, str]], max_words: int = 4, max_chars: int = 24) -> list[dict]:
    """Subtítulos limpios de 2–4 palabras (máx. 2 líneas) sincronizados con el VTT maestro."""
    entries: list[dict] = []
    for st, en, txt in vtt_cues:
        words = txt.split()
        if not words:
            continue
        groups: list[list[str]] = []
        cur: list[str] = []
        for w in words:
            if not cur:
                cur = [w]
            elif len(cur) < max_words and len(" ".join(cur + [w])) <= max_chars:
                cur.append(w)
            else:
                groups.append(cur)
                cur = [w]
        if cur:
            # Evitar palabra huérfana de 1 palabra corta fusionándola si cabe razonablemente
            if len(cur) == 1 and groups and len(groups[-1]) < 5 and len(" ".join(groups[-1] + cur)) <= max_chars + 6:
                groups[-1].extend(cur)
            else:
                groups.append(cur)

        dur = max(0.24, en - st)
        total_wt = max(1, sum(max(2, len(w)) for g in groups for w in g))
        t_cur = st
        for g in groups:
            g_wt = sum(max(2, len(w)) for w in g)
            g_dur = dur * (g_wt / total_wt)
            entries.append({
                "start": round(t_cur, 3),
                "end": round(min(en, t_cur + g_dur), 3),
                "words": g,
            })
            t_cur += g_dur
    return entries


# ── Custom Inline SVGs (cero descargas externas) ──

def _svg_horizon_waves() -> str:
    return f"""
<svg class="art-svg" viewBox="0 0 840 430" width="840" height="430" aria-hidden="true">
  <defs>
    <linearGradient id="skyWash" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#DCE8FF"/>
      <stop offset="100%" stop-color="#FDE9E6"/>
    </linearGradient>
    <linearGradient id="seaBack" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#B9D0FB" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#9BBBF7" stop-opacity="0.90"/>
    </linearGradient>
    <linearGradient id="seaFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7BA3F5" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#4F7DF3" stop-opacity="0.92"/>
    </linearGradient>
    <clipPath id="horizonClip">
      <rect x="0" y="0" width="840" height="430" rx="34"/>
    </clipPath>
  </defs>
  <g clip-path="url(#horizonClip)">
    <rect x="0" y="0" width="840" height="430" fill="url(#skyWash)"/>
    <!-- Soft pastel orb (ambiguous moon/sun hint, no harsh contrast) -->
    <circle id="b1-orb" cx="628" cy="126" r="56" fill="#FFFFFF" opacity="0.78"/>
    <circle cx="628" cy="126" r="88" fill="#FFFFFF" opacity="0.28"/>
    <!-- Ambiguous mist band blending sky and ocean -->
    <ellipse cx="420" cy="236" rx="460" ry="44" fill="#FFFFFF" opacity="0.58"/>
    <!-- Curved layered sky-blue waves -->
    <path id="b1-w1" d="M-80 245 Q130 205 340 245 T760 245 T1040 245 V450 H-80 Z" fill="url(#seaBack)"/>
    <path id="b1-w2" d="M-60 296 Q170 258 410 296 T880 296 T1080 296 V450 H-60 Z" fill="url(#seaFront)"/>
    <path id="b1-w3" d="M-40 356 Q190 328 430 356 T900 356 V450 H-40 Z" fill="#FFFFFF" opacity="0.16"/>
    <!-- Delicate dashed horizon question line -->
    <line id="b1-line" x1="120" y1="234" x2="720" y2="234" stroke="{C_CORAL}" stroke-width="4" stroke-dasharray="14 14" stroke-linecap="round" opacity="0.85"/>
    <!-- Big friendly coral question mark pill floating above horizon -->
    <g id="b1-qbadge" style="transform-origin:420px 140px;">
      <rect x="358" y="84" width="124" height="106" rx="30" fill="#FFFFFF" stroke="rgba(255,107,94,0.32)" stroke-width="3"/>
      <text x="420" y="159" text-anchor="middle" fill="{C_CORAL}" font-size="76" font-weight="800" font-family="Noto Sans, sans-serif">?</text>
    </g>
    <!-- Small friendly compass peeking softly near end of Beat 1 -->
    <g id="b1-mini-comp" opacity="0" style="transform-origin:420px 350px;">
      <circle cx="420" cy="350" r="40" fill="#FFFFFF" stroke="{C_BLUE}" stroke-width="5"/>
      <polygon points="420,322 429,350 420,344 411,350" fill="{C_CORAL}"/>
      <polygon points="420,378 429,350 420,356 411,350" fill="{C_BLUE}"/>
      <circle cx="420" cy="350" r="5" fill="{C_INK}"/>
    </g>
  </g>
</svg>"""


def _svg_compass_hero() -> str:
    return f"""
<svg class="art-svg" viewBox="0 0 820 520" width="820" height="520" aria-hidden="true">
  <!-- Soft pastel halo rings -->
  <circle cx="410" cy="222" r="196" fill="#EBF1FF" opacity="0.72"/>
  <circle cx="410" cy="222" r="158" fill="#FFFFFF" stroke="rgba(79,125,243,0.18)" stroke-width="3"/>
  <!-- Outer compass body -->
  <circle cx="410" cy="222" r="134" fill="#FFFFFF" stroke="{C_BLUE}" stroke-width="10"/>
  <circle cx="410" cy="222" r="110" fill="#F7F8FC" stroke="rgba(23,32,51,0.10)" stroke-width="2.5"/>
  <!-- Cardinal labels -->
  <text x="410" y="138" text-anchor="middle" fill="{C_CORAL}" font-size="28" font-weight="800" font-family="Noto Sans, sans-serif">N</text>
  <text x="410" y="324" text-anchor="middle" fill="{C_INK_MUTE}" font-size="24" font-weight="700" font-family="Noto Sans, sans-serif">S</text>
  <text x="504" y="231" text-anchor="middle" fill="{C_INK_MUTE}" font-size="24" font-weight="700" font-family="Noto Sans, sans-serif">E</text>
  <text x="316" y="231" text-anchor="middle" fill="{C_INK_MUTE}" font-size="24" font-weight="700" font-family="Noto Sans, sans-serif">O</text>
  <!-- Subtle ticks -->
  <line x1="410" y1="98" x2="410" y2="112" stroke="{C_BLUE}" stroke-width="4" stroke-linecap="round"/>
  <line x1="410" y1="332" x2="410" y2="346" stroke="{C_INK_MUTE}" stroke-width="3" stroke-linecap="round"/>
  <line x1="286" y1="222" x2="300" y2="222" stroke="{C_INK_MUTE}" stroke-width="3" stroke-linecap="round"/>
  <line x1="520" y1="222" x2="534" y2="222" stroke="{C_INK_MUTE}" stroke-width="3" stroke-linecap="round"/>
  <!-- Animated needle -->
  <g id="b2-needle" style="transform-origin:410px 222px;">
    <polygon points="410,130 429,222 410,206 391,222" fill="{C_CORAL}"/>
    <polygon points="410,314 429,222 410,238 391,222" fill="{C_BLUE}"/>
    <circle cx="410" cy="222" r="14" fill="#FFFFFF" stroke="{C_INK}" stroke-width="5"/>
  </g>
  <!-- Direction route extending downwards to seamlessly lead into Beat 3 -->
  <path id="b2-route" d="M410 356 L410 478" fill="none" stroke="{C_BLUE}" stroke-width="8" stroke-linecap="round" stroke-dasharray="16 14" stroke-dashoffset="180"/>
  <circle id="b2-route-dot" cx="410" cy="482" r="14" fill="{C_BLUE}" opacity="0"/>
  <!-- Small direction arrow chevron -->
  <path id="b2-arrow" d="M392 464 L410 486 L428 464" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
</svg>"""


def _svg_step_icon(kind: str, color: str) -> str:
    if kind == "obs":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <circle cx="28" cy="28" r="15" fill="none" stroke="{color}" stroke-width="6"/>
          <line x1="39" y1="39" x2="54" y2="54" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <circle cx="24" cy="24" r="4" fill="{color}" opacity="0.35"/>
        </svg>"""
    if kind == "hip":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <path d="M22 24 C22 15, 42 15, 42 24 C42 32, 32 32, 32 40" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <circle cx="32" cy="51" r="4.5" fill="{color}"/>
        </svg>"""
    if kind == "exp":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <rect x="22" y="10" width="20" height="6" rx="3" fill="{color}"/>
          <path d="M25 16 V40 A7 7 0 0 0 39 40 V16" fill="none" stroke="{color}" stroke-width="5.5" stroke-linejoin="round"/>
          <path d="M27 36 H37 V40 A5 5 0 0 1 27 40 Z" fill="{color}" opacity="0.38"/>
        </svg>"""
    return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
      <circle cx="32" cy="32" r="21" fill="none" stroke="{color}" stroke-width="5.5"/>
      <path d="M22 33 L29 40 L43 24" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def _svg_bubble_claim() -> str:
    return f"""<svg viewBox="0 0 120 104" width="96" height="84" aria-hidden="true">
      <rect x="8" y="8" width="104" height="72" rx="26" fill="#FFF0EE" stroke="{C_CORAL}" stroke-width="4.5"/>
      <path d="M36 80 L28 96 L52 80 Z" fill="#FFF0EE" stroke="{C_CORAL}" stroke-width="4.5" stroke-linejoin="round"/>
      <line x1="38" y1="80" x2="50" y2="80" stroke="#FFF0EE" stroke-width="6"/>
      <text x="60" y="56" text-anchor="middle" fill="{C_CORAL}" font-size="40" font-weight="800" font-family="Noto Sans, sans-serif">?</text>
    </svg>"""


def _svg_check_evidence() -> str:
    return f"""<svg viewBox="0 0 120 104" width="96" height="84" aria-hidden="true">
      <rect x="14" y="8" width="92" height="88" rx="22" fill="#EBF9F5" stroke="{C_MINT}" stroke-width="4.5"/>
      <line x1="34" y1="34" x2="86" y2="34" stroke="{C_MINT}" stroke-width="5" stroke-linecap="round" opacity="0.5"/>
      <line x1="34" y1="52" x2="68" y2="52" stroke="{C_MINT}" stroke-width="5" stroke-linecap="round" opacity="0.5"/>
      <path d="M36 72 L48 82 L82 54" fill="none" stroke="{C_MINT}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def _svg_notebook_rigid() -> str:
    return f"""<svg viewBox="0 0 130 130" width="102" height="102" aria-hidden="true">
      <rect x="24" y="14" width="84" height="102" rx="14" fill="#EEF1F8" stroke="{C_INK_MUTE}" stroke-width="5"/>
      <line x1="42" y1="38" x2="90" y2="38" stroke="{C_INK_MUTE}" stroke-width="5" stroke-linecap="round" opacity="0.6"/>
      <line x1="42" y1="56" x2="90" y2="56" stroke="{C_INK_MUTE}" stroke-width="5" stroke-linecap="round" opacity="0.6"/>
      <line x1="42" y1="74" x2="78" y2="74" stroke="{C_INK_MUTE}" stroke-width="5" stroke-linecap="round" opacity="0.6"/>
      <circle cx="24" cy="34" r="5" fill="{C_INK_MUTE}"/>
      <circle cx="24" cy="64" r="5" fill="{C_INK_MUTE}"/>
      <circle cx="24" cy="94" r="5" fill="{C_INK_MUTE}"/>
    </svg>"""


def _svg_lightbulb_route() -> str:
    return f"""<svg viewBox="0 0 130 130" width="108" height="108" aria-hidden="true">
      <circle cx="65" cy="54" r="40" fill="#EBF1FF"/>
      <path d="M65 22 C47 22, 35 35, 35 51 C35 63, 42 71, 49 78 V88 H81 V78 C88 71, 95 63, 95 51 C95 35, 83 22, 65 22 Z" fill="#FFFFFF" stroke="{C_BLUE}" stroke-width="6" stroke-linejoin="round"/>
      <rect x="50" y="94" width="30" height="8" rx="4" fill="{C_BLUE}"/>
      <rect x="54" y="106" width="22" height="7" rx="3.5" fill="{C_MINT}"/>
      <polygon points="65,36 72,54 65,49 58,54" fill="{C_CORAL}"/>
      <polygon points="65,70 72,54 65,59 58,54" fill="{C_BLUE}"/>
    </svg>"""


def _svg_youtube_card() -> str:
    return f"""<svg viewBox="0 0 260 160" width="220" height="136" aria-hidden="true">
      <rect x="8" y="8" width="244" height="144" rx="34" fill="#FFF0EE" stroke="{C_CORAL}" stroke-width="6"/>
      <circle cx="130" cy="80" r="40" fill="{C_CORAL}"/>
      <polygon points="118,58 156,80 118,102" fill="#FFFFFF"/>
    </svg>"""


def _svg_diploma_badge() -> str:
    return f"""<svg viewBox="0 0 180 180" width="150" height="150" aria-hidden="true">
      <circle cx="90" cy="90" r="78" fill="#EBF1FF" stroke="rgba(79,125,243,0.22)" stroke-width="4"/>
      <rect x="38" y="48" width="104" height="76" rx="18" fill="#FFFFFF" stroke="{C_BLUE}" stroke-width="6"/>
      <line x1="56" y1="74" x2="124" y2="74" stroke="{C_BLUE}" stroke-width="5" stroke-linecap="round" opacity="0.45"/>
      <line x1="56" y1="92" x2="104" y2="92" stroke="{C_INK_MUTE}" stroke-width="5" stroke-linecap="round" opacity="0.35"/>
      <circle cx="122" cy="116" r="24" fill="{C_MINT}" stroke="#FFFFFF" stroke-width="5"/>
      <path d="M112 116 L119 123 L133 108" fill="none" stroke="#FFFFFF" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def build_light_editorial_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 30,
) -> Path:
    """Construye la composición HyperFrames `light_editorial_youth_v1` (7 beats claros, SVG propios)."""
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    dur = round(max(8.0, float(total_dur)), 2)
    cues = _parse_vtt_cues(vtt_file)
    chunks = _chunk_vtt_editorial(cues, max_words=4, max_chars=24)

    # Reloj maestro VTT para los 7 beats exactos
    t1 = 0.0
    t2 = _find_phrase_time(cues, r"alguien pone una br[uú]jula|br[uú]jula en tu mano", 7.39, snap_to_cue_start_if_within=12)
    t3 = _find_phrase_time(cues, r"en el mundo del conocimiento|m[eé]todo cient[ií]fico", 14.28, snap_to_cue_start_if_within=20)
    t4 = _find_phrase_time(cues, r"que separa lo que solo parece|separa lo que solo parece", 24.10)
    t5 = _find_phrase_time(cues, r"no es un ritual aburrido", 28.63, snap_to_cue_start_if_within=10)
    t6 = _find_phrase_time(cues, r"escucha este m[oó]dulo completo", 38.13, snap_to_cue_start_if_within=10)
    t7 = _find_phrase_time(cues, r"valida lo que aprendiste|certif[ií]cate como", 41.18, snap_to_cue_start_if_within=18)

    # Garantizar orden monótono seguro
    t2 = max(3.5, t2)
    t3 = max(t2 + 2.5, t3)
    t4 = max(t3 + 4.0, t4)
    t5 = max(t4 + 2.0, t5)
    t6 = max(t5 + 3.0, t6)
    t7 = max(t6 + 1.8, min(dur - 2.5, t7))

    # Sub-cue timestamps exactos para los 4 pasos del método científico (en orden)
    t_obs = _find_phrase_time(cues, r"\bobservaci[oó]n\b", t3 + 5.8)
    t_hip = _find_phrase_time(cues, r"\bhip[oó]tesis\b", t_obs + 0.9)
    t_exp = _find_phrase_time(cues, r"\bexperimentaci[oó]n\b", t_hip + 0.9)
    t_val = _find_phrase_time(cues, r"\bvalidaci[oó]n\b", t_exp + 1.1)
    # Clamp limpio dentro de Beat 3
    t_obs = max(t3 + 0.45, min(t4 - 1.8, t_obs))
    t_hip = max(t_obs + 0.45, min(t4 - 1.3, t_hip))
    t_exp = max(t_hip + 0.45, min(t4 - 0.85, t_exp))
    t_val = max(t_exp + 0.45, min(t4 - 0.38, t_val))

    # Sub-timing secundario dentro de Beats 2, 4 y 5
    t2_dir = _find_phrase_time(cues, r"te dice en qu[eé] direcci[oó]n|direcci[oó]n avanzar", t2 + 3.6)
    t2_dir = max(t2 + 1.2, min(t3 - 0.6, t2_dir))
    t4_right = _find_phrase_time(cues, r"realmente podemos comprobar|podemos comprobar", t4 + 1.8)
    t4_right = max(t4 + 0.9, min(t5 - 0.6, t4_right))
    t5_inv = _find_phrase_time(cues, r"herramienta m[aá]s confiable|rumores y suposiciones", t5 + 2.8)
    t5_inv = max(t5 + 1.6, min(t6 - 1.2, t5_inv))

    # Copiar audio y GSAP local
    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
        gsap_script_tag = '<script src="./gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

    beat_starts = [t1, t2, t3, t4, t5, t6, t7]

    # Step counter nodes in top progress capsule (01/07 .. 07/07)
    step_nodes = []
    step_tweens = []
    for bi, bt in enumerate(beat_starts):
        lbl = f"0{bi + 1}/07"
        step_nodes.append(f'<span class="top-step" id="tstep-{bi}">{lbl}</span>')
        if bi == 0:
            step_tweens.append('tl.set("#tstep-0", { opacity: 1 }, 0);')
        else:
            step_tweens.append(f'tl.set("#tstep-{bi - 1}", {{ opacity: 0 }}, {bt:.2f});')
            step_tweens.append(f'tl.set("#tstep-{bi}", {{ opacity: 1 }}, {bt:.2f});')

    # Soft SFX only (NO booms or trailer impacts!)
    sfx_events: list[dict] = [
        {"t": 0.08, "type": "pop", "vol": 0.16},
        {"t": round(max(0.0, t2 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(t2_dir, 3), "type": "pop", "vol": 0.15},
        {"t": round(max(0.0, t3 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(t_obs, 3), "type": "tick", "vol": 0.15},
        {"t": round(t_hip, 3), "type": "tick", "vol": 0.15},
        {"t": round(t_exp, 3), "type": "tick", "vol": 0.15},
        {"t": round(t_val, 3), "type": "tick", "vol": 0.16},
        {"t": round(max(0.0, t4 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(t4_right, 3), "type": "pop", "vol": 0.17},
        {"t": round(max(0.0, t5 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(t5_inv, 3), "type": "pop", "vol": 0.17},
        {"t": round(max(0.0, t6 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(max(0.0, t7 - 0.10), 3), "type": "whoosh", "vol": 0.18},
        {"t": round(t7 + 0.25, 3), "type": "chime", "vol": 0.24},
    ]

    # Subtítulos en zona segura inferior (y=1455..1610) — color activo azul o coral según beat
    def _cap_accent(ts: float) -> tuple[str, str]:
        if ts < t2 or (t4 <= ts < t5) or (t6 <= ts < t7):
            return C_CORAL, "rgba(255, 107, 94, 0.14)"
        return C_BLUE, "rgba(79, 125, 243, 0.14)"

    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.18, min(dur, float(ch["end"])))
        words = list(ch["words"])
        hi_col, hi_bg = _cap_accent(st)
        spans = [f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        caption_nodes.append(f'<div class="cap-phrase" id="cap-{i}">{" ".join(spans)}</div>')

        fi = min(0.14, (en - st) * 0.24)
        fo = min(0.12, (en - st) * 0.20)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: {fi:.3f}, ease: "power2.out" }}, {st:.3f});'
        )
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.18, en - st)
        for wi, w in enumerate(words):
            w_dur = span * (max(2, len(w)) / total_chars)
            caption_tweens.append(
                f'tl.to("#cap-{i}-w-{wi}", {{ color: "{hi_col}", backgroundColor: "{hi_bg}", duration: {min(0.10, w_dur * 0.3):.3f}, ease: "power2.out" }}, {w_cur:.3f});'
            )
            if wi < len(words) - 1:
                caption_tweens.append(
                    f'tl.to("#cap-{i}-w-{wi}", {{ color: "{C_INK}", backgroundColor: "rgba(0,0,0,0)", duration: 0.08 }}, {max(w_cur + 0.08, w_cur + w_dur - 0.03):.3f});'
                )
            w_cur += w_dur
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -6, duration: {fo:.3f}, ease: "power2.in" }}, {max(st + fi, en - fo):.3f});'
        )

    # Beat 3 steps data (strict order: Observación -> Hipótesis -> Experimentación -> Validación)
    b3_steps = [
        ("obs", "01", "Observación", "Observa", C_BLUE, "#EBF1FF", t_obs),
        ("hip", "02", "Hipótesis", "Pregunta", C_ORANGE, "#FFF3E8", t_hip),
        ("exp", "03", "Experimentación", "Prueba", C_VIOLET, "#F3EEFC", t_exp),
        ("val", "04", "Validación", "Valida", C_MINT, "#EBF9F5", t_val),
    ]
    b3_cards_html = []
    b3_tweens = []
    for idx, (kind, num, title_s, verb_s, col, soft_bg, t_hit) in enumerate(b3_steps):
        b3_cards_html.append(f"""
      <div class="m-step" id="b3-step-{idx}">
        <div class="m-icon" id="b3-ico-{idx}" style="background:{soft_bg};">{_svg_step_icon(kind, col)}</div>
        <div class="m-copy">
          <span class="m-num" style="color:{col};">{num} · {verb_s.upper()}</span>
          <strong>{html.escape(title_s)}</strong>
        </div>
        <div class="m-dot" id="b3-dot-{idx}" style="background:{soft_bg};border-color:{col};"></div>
      </div>""")
        b3_tweens.extend([
            f'tl.fromTo("#b3-step-{idx}", {{ opacity: 0.42, y: 18, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power2.out" }}, {t_hit:.2f});',
            f'tl.to("#b3-step-{idx}", {{ borderColor: "{col}", boxShadow: "0 14px 34px rgba(23,32,51,0.08)", duration: 0.28, ease: "power2.out" }}, {t_hit:.2f});',
            f'tl.to("#b3-dot-{idx}", {{ backgroundColor: "{col}", scale: 1.15, duration: 0.24, ease: "power2.out" }}, {t_hit:.2f});',
        ])

    # GSAP master timeline (smooth, editorial, ZERO flashes/bounces)
    tweens = [
        f'tl.fromTo("#top-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);',
        *step_tweens,

        # ── BEAT 1 (visible immediately at t=0!) ──
        'tl.set("#beat-1", { opacity: 1 }, 0);',
        'tl.fromTo("#b1-qbadge", { scale: 0.96, y: 12 }, { scale: 1, y: 0, duration: 0.40, ease: "power2.out" }, 0.02);',
        f'tl.to("#b1-w1", {{ x: -34, duration: {max(2.0, t2):.2f}, ease: "sine.inOut" }}, 0);',
        f'tl.to("#b1-w2", {{ x: 30, duration: {max(2.0, t2):.2f}, ease: "sine.inOut" }}, 0);',
        f'tl.to("#b1-orb", {{ y: -10, duration: {max(2.0, t2):.2f}, ease: "sine.inOut" }}, 0);',
        f'tl.fromTo("#b1-mini-comp", {{ opacity: 0, scale: 0.86, y: 16 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.42, ease: "power2.out" }}, {max(0.8, t2 - 1.45):.2f});',

        # ── BEAT 2 (soft wipe 0.45s -> compass aligns & route extends) ──
        f'tl.fromTo("#beat-2", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.45, ease: "power3.out" }}, {max(0.0, t2 - 0.14):.2f});',
        f'tl.fromTo("#b2-card", {{ y: 24, opacity: 0, scale: 0.97 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.42, ease: "power2.out" }}, {t2 + 0.06:.2f});',
        f'tl.fromTo("#b2-needle", {{ rotation: -58 }}, {{ rotation: 0, duration: 0.95, ease: "power3.out" }}, {t2 + 0.25:.2f});',
        f'tl.fromTo("#b2-h1", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: "power2.out" }}, {t2 + 0.18:.2f});',
        f'tl.fromTo("#b2-h2", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.38, ease: "power2.out" }}, {t2_dir:.2f});',
        f'tl.to("#b2-route", {{ strokeDashoffset: 0, duration: 0.85, ease: "power2.out" }}, {t2_dir:.2f});',
        f'tl.to("#b2-route-dot", {{ opacity: 1, duration: 0.26, ease: "power2.out" }}, {t2_dir + 0.55:.2f});',
        f'tl.to("#b2-arrow", {{ opacity: 1, duration: 0.26, ease: "power2.out" }}, {t2_dir + 0.62:.2f});',

        # ── THE ONE Zoom-Through Transition: Compass (Beat 2) -> Connected Diagram (Beat 3) ──
        f'tl.to("#beat-2-inner", {{ scale: 1.08, opacity: 0, duration: 0.42, ease: "power2.in" }}, {t3 - 0.28:.2f});',
        f'tl.fromTo("#beat-3", {{ opacity: 0, scale: 0.96 }}, {{ opacity: 1, scale: 1, duration: 0.48, ease: "power3.out" }}, {t3 - 0.12:.2f});',
        f'tl.fromTo("#b3-head", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: "power2.out" }}, {t3 + 0.08:.2f});',
        f'tl.fromTo("#b3-spine", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: {max(0.7, t_obs - t3 + 0.3):.2f}, ease: "power2.out" }}, {t3 + 0.16:.2f});',
        *b3_tweens,
        # Return dashed arc hinting scientific iteration (Validación -> Observación)
        f'tl.fromTo("#b3-return", {{ strokeDashoffset: 920, opacity: 0 }}, {{ strokeDashoffset: 0, opacity: 0.85, duration: 0.68, ease: "power2.out" }}, {t_val + 0.22:.2f});',
        f'tl.to("#b3-ret-arrow", {{ opacity: 0.85, duration: 0.22, ease: "power2.out" }}, {t_val + 0.74:.2f});',

        # ── BEAT 4 (wipe left-to-right 0.45s: Parece -> Se comprueba) ──
        f'tl.fromTo("#beat-4", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.45, ease: "power3.out" }}, {t4 - 0.10:.2f});',
        f'tl.fromTo("#b4-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power2.out" }}, {t4 + 0.06:.2f});',
        f'tl.fromTo("#b4-left", {{ y: 22, opacity: 0, scale: 0.97 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.38, ease: "power2.out" }}, {t4 + 0.16:.2f});',
        f'tl.fromTo("#b4-connector", {{ scaleY: 0, opacity: 0 }}, {{ scaleY: 1, opacity: 1, duration: 0.30, ease: "power2.out" }}, {max(t4 + 0.6, t4_right - 0.25):.2f});',
        f'tl.fromTo("#b4-right", {{ y: 24, opacity: 0, scale: 0.97 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.42, ease: "power2.out" }}, {t4_right:.2f});',
        f'tl.to("#b4-left", {{ opacity: 0.72, duration: 0.34, ease: "power2.out" }}, {t4_right + 0.10:.2f});',

        # ── BEAT 5 (clean soft wipe: Notebook -> Clear route through bubbles) ──
        f'tl.fromTo("#beat-5", {{ opacity: 1, clipPath: "inset(0 0 0 100%)" }}, {{ clipPath: "inset(0 0 0 0%)", duration: 0.45, ease: "power3.out" }}, {t5 - 0.10:.2f});',
        f'tl.fromTo("#b5-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power2.out" }}, {t5 + 0.08:.2f});',
        f'tl.fromTo("#b5-old", {{ y: 20, opacity: 0, scale: 0.97 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.38, ease: "power2.out" }}, {t5 + 0.18:.2f});',
        f'tl.fromTo(".b5-bub", {{ scale: 0.85, opacity: 0 }}, {{ scale: 1, opacity: 0.92, duration: 0.38, stagger: 0.08, ease: "power2.out" }}, {t5 + 0.34:.2f});',
        # Transition to clarity inside Beat 5
        f'tl.to("#b5-old", {{ y: -12, opacity: 0.56, scale: 0.95, duration: 0.38, ease: "power2.out" }}, {t5_inv:.2f});',
        f'tl.to(".b5-bub", {{ opacity: 0.28, scale: 0.88, duration: 0.44, ease: "power2.out" }}, {t5_inv:.2f});',
        f'tl.fromTo("#b5-path", {{ strokeDashoffset: 160 }}, {{ strokeDashoffset: 0, duration: 0.44, ease: "power2.out" }}, {t5_inv + 0.06:.2f});',
        f'tl.to("#b5-path-arrow", {{ opacity: 1, duration: 0.20, ease: "power2.out" }}, {t5_inv + 0.40:.2f});',
        f'tl.fromTo("#b5-new", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.42, ease: "power2.out" }}, {t5_inv + 0.12:.2f});',

        # ── BEAT 6 (YouTube illustrative card) ──
        f'tl.fromTo("#beat-6", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.42, ease: "power3.out" }}, {t6 - 0.08:.2f});',
        f'tl.fromTo("#b6-card", {{ y: 26, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.42, ease: "power2.out" }}, {t6 + 0.08:.2f});',
        f'tl.to("#b6-play", {{ scale: 1.04, duration: 0.65, ease: "sine.inOut" }}, {t6 + 0.70:.2f});',
        f'tl.to("#b6-play", {{ scale: 1.0, duration: 0.65, ease: "sine.inOut" }}, {t6 + 1.35:.2f});',

        # ── BEAT 7 (CTA clean certificate card + 100% progress) ──
        f'tl.fromTo("#beat-7", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.46, ease: "power3.out" }}, {t7 - 0.08:.2f});',
        f'tl.fromTo("#b7-card", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.44, ease: "power2.out" }}, {t7 + 0.08:.2f});',
        f'tl.fromTo("#b7-url", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.36, ease: "power2.out" }}, {t7 + 0.36:.2f});',
        f'tl.to("#b7-url", {{ scale: 1.04, duration: 0.70, ease: "sine.inOut" }}, {t7 + 1.05:.2f});',
        f'tl.to("#b7-url", {{ scale: 1.0, duration: 0.70, ease: "sine.inOut" }}, {t7 + 1.75:.2f});',

        *caption_tweens,
    ]

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
{gsap_script_tag}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: {C_BG};
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: {C_INK};
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px;
    background: {C_BG}; overflow: hidden;
  }}

  /* Persistent light editorial top progress capsule */
  .top-capsule {{
    position: absolute; top: 132px; left: 84px; right: 84px; height: 64px;
    z-index: 90; display: flex; align-items: center; gap: 20px;
    padding: 0 26px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.90);
    border: 2px solid {C_BORDER};
    box-shadow: 0 10px 26px rgba(23, 32, 51, 0.06);
  }}
  .top-brand {{
    font-size: 21px; font-weight: 800; letter-spacing: 0.06em;
    color: {C_INK}; white-space: nowrap;
  }}
  .top-track {{
    flex: 1; height: 10px; border-radius: 999px;
    background: #E6ECF8; overflow: hidden;
  }}
  .top-fill {{
    width: 100%; height: 100%; border-radius: 999px;
    background: linear-gradient(90deg, {C_BLUE}, {C_MINT});
    transform-origin: left center; transform: scaleX(0);
  }}
  .top-counter {{
    position: relative; width: 72px; height: 28px;
    font-size: 21px; font-weight: 800; color: {C_BLUE}; text-align: right;
  }}
  .top-step {{
    position: absolute; right: 0; top: 0; opacity: 0;
  }}

  /* Shared Beat Canvas */
  .beat {{
    position: absolute; inset: 0; opacity: 0; overflow: hidden;
    background:
      radial-gradient(640px 520px at 14% 16%, rgba(79, 125, 243, 0.10), transparent 72%),
      radial-gradient(600px 500px at 88% 82%, rgba(255, 107, 94, 0.08), transparent 72%),
      {C_BG};
  }}
  .beat.alt {{
    background:
      radial-gradient(680px 560px at 82% 18%, rgba(154, 119, 232, 0.12), transparent 72%),
      radial-gradient(640px 520px at 18% 76%, rgba(79, 125, 243, 0.09), transparent 72%),
      {C_BG_ALT};
  }}
  .dot-bg {{
    position: absolute; inset: 0; pointer-events: none;
    background-image: radial-gradient(rgba(23, 32, 51, 0.06) 2px, transparent 2px);
    background-size: 48px 48px;
  }}
  .beat-inner {{
    position: absolute; left: 84px; right: 84px; top: 236px; bottom: 480px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center;
  }}

  /* Editorial Typography */
  .kicker {{
    display: inline-flex; align-items: center; gap: 10px;
    padding: 10px 24px; border-radius: 999px;
    font-size: 23px; font-weight: 800; letter-spacing: 0.06em;
    text-transform: uppercase; margin-bottom: 24px;
    border: 2px solid transparent;
  }}
  .k-coral {{ background: #FFF0EE; color: {C_CORAL}; border-color: rgba(255,107,94,0.28); }}
  .k-blue  {{ background: #EBF1FF; color: {C_BLUE};  border-color: rgba(79,125,243,0.25); }}
  .k-mint  {{ background: #EBF9F5; color: {C_MINT};  border-color: rgba(53,184,154,0.28); }}
  .k-violet {{ background: #F3EEFC; color: {C_VIOLET}; border-color: rgba(154,119,232,0.28); }}
  .k-orange {{ background: #FFF3E8; color: {C_ORANGE}; border-color: rgba(255,154,77,0.30); }}

  .h-hero {{
    font-size: 76px; font-weight: 800; line-height: 1.06;
    letter-spacing: -0.025em; color: {C_INK};
  }}
  .h-sec {{
    font-size: 64px; font-weight: 800; line-height: 1.10;
    letter-spacing: -0.02em; color: {C_INK};
  }}
  .sub-txt {{
    font-size: 36px; font-weight: 600; line-height: 1.32;
    color: {C_INK_SOFT}; max-width: 820px; margin-top: 18px;
  }}
  .card {{
    width: 100%; background: {C_CARD}; border-radius: 36px;
    border: 2px solid {C_BORDER};
    box-shadow: 0 18px 46px rgba(23, 32, 51, 0.065);
    padding: 36px;
  }}
  .art-card {{
    width: 100%; background: {C_CARD}; border-radius: 38px;
    border: 2px solid {C_BORDER};
    box-shadow: 0 18px 46px rgba(23, 32, 51, 0.06);
    padding: 20px; overflow: hidden; margin-bottom: 34px;
  }}
  .art-svg {{ width: 100%; height: auto; display: block; }}

  /* Beat 2 Headline pair */
  .b2-lines {{ margin-top: 8px; display: flex; flex-direction: column; gap: 10px; }}
  .b2-l1 {{ font-size: 56px; font-weight: 700; color: {C_INK_SOFT}; line-height: 1.12; }}
  .b2-l2 {{ font-size: 74px; font-weight: 800; color: {C_BLUE}; line-height: 1.08; letter-spacing: -0.02em; }}

  /* Beat 3 Connected 4-step Diagram */
  .m-wrap {{
    position: relative; width: 100%; margin-top: 26px;
    display: flex; flex-direction: column; gap: 22px; padding-right: 48px;
  }}
  .m-route-svg {{
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: 1;
  }}
  .m-step {{
    position: relative; z-index: 2; width: 100%;
    display: flex; align-items: center; gap: 24px; text-align: left;
    background: {C_CARD}; border-radius: 30px; padding: 24px 28px;
    border: 3px solid {C_BORDER};
    box-shadow: 0 10px 26px rgba(23, 32, 51, 0.05);
  }}
  .m-icon {{
    width: 88px; height: 88px; border-radius: 24px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
  }}
  .m-copy {{ flex: 1; display: flex; flex-direction: column; gap: 4px; }}
  .m-num {{ font-size: 22px; font-weight: 800; letter-spacing: 0.08em; }}
  .m-copy strong {{ font-size: 46px; font-weight: 800; color: {C_INK}; line-height: 1.12; }}
  .m-dot {{
    width: 24px; height: 24px; border-radius: 999px;
    border: 4px solid; flex-shrink: 0;
  }}

  /* Beat 4 Comparison */
  .cmp-stack {{ width: 100%; display: flex; flex-direction: column; align-items: center; gap: 18px; margin-top: 32px; }}
  .cmp-card {{
    width: 100%; display: flex; align-items: center; gap: 28px; text-align: left;
    background: {C_CARD}; border-radius: 34px; padding: 38px 36px;
    border: 3px solid {C_BORDER};
    box-shadow: 0 16px 40px rgba(23, 32, 51, 0.06);
  }}
  .cmp-card.mint {{
    background: linear-gradient(135deg, #FFFFFF 0%, #F1FCF8 100%);
    border-color: rgba(53, 184, 154, 0.55);
    box-shadow: 0 22px 52px rgba(53, 184, 154, 0.14);
  }}
  .cmp-card.coral {{
    border-color: rgba(255, 107, 94, 0.35);
  }}
  .cmp-copy {{ display: flex; flex-direction: column; gap: 6px; }}
  .cmp-tag {{ font-size: 23px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; }}
  .cmp-copy strong {{ font-size: 54px; font-weight: 800; color: {C_INK}; line-height: 1.1; }}
  .cmp-copy span:last-child {{ font-size: 33px; font-weight: 600; color: {C_INK_SOFT}; line-height: 1.25; }}
  .cmp-connector {{
    width: 8px; height: 48px; border-radius: 999px;
    background: linear-gradient(180deg, {C_CORAL}, {C_MINT});
    transform-origin: center top;
  }}

  /* Beat 5 Transformation */
  .b5-stage {{ position: relative; width: 100%; margin-top: 26px; display: flex; flex-direction: column; align-items: center; gap: 18px; }}
  .b5-bubbles {{ position: relative; width: 100%; height: 84px; display: flex; justify-content: space-around; align-items: center; }}
  .b5-bub {{
    padding: 12px 24px; border-radius: 999px;
    background: #FFF0EE; border: 2px solid rgba(255,107,94,0.34);
    color: {C_CORAL}; font-size: 26px; font-weight: 700;
  }}
  .b5-bub.v {{
    background: #F3EEFC; border-color: rgba(154,119,232,0.34); color: {C_VIOLET};
  }}
  .b5-route-wrap {{ height: 74px; display: flex; align-items: center; justify-content: center; }}

  /* Beat 6 YouTube Player Card */
  .yt-card {{
    width: 100%; background: {C_CARD}; border-radius: 40px; padding: 62px 48px;
    border: 2px solid {C_BORDER};
    box-shadow: 0 22px 54px rgba(23, 32, 51, 0.08);
    display: flex; flex-direction: column; align-items: center; gap: 28px;
  }}
  .yt-pill {{
    display: inline-flex; padding: 12px 30px; border-radius: 999px;
    background: #FFF0EE; color: {C_CORAL}; font-size: 28px; font-weight: 800;
  }}

  /* Beat 7 CTA Card */
  .cta-card {{
    width: 100%; background: {C_CARD}; border-radius: 42px; padding: 58px 46px;
    border: 3px solid rgba(79, 125, 243, 0.25);
    box-shadow: 0 24px 60px rgba(79, 125, 243, 0.12);
    display: flex; flex-direction: column; align-items: center; gap: 22px;
  }}
  .cta-url {{
    display: inline-flex; align-items: center; gap: 10px;
    margin-top: 10px; padding: 22px 52px; border-radius: 999px;
    background: {C_BLUE}; color: #FFFFFF;
    font-size: 44px; font-weight: 800; letter-spacing: -0.01em;
    box-shadow: 0 16px 38px rgba(79, 125, 243, 0.28);
  }}
  .cta-done-tag {{
    margin-top: 4px; font-size: 26px; font-weight: 700; color: {C_MINT};
  }}

  /* Safe-zone kinetic subtitles (y=1455..1610) */
  .captions-zone {{
    position: absolute; left: 84px; right: 84px; top: 1455px; height: 155px;
    z-index: 88; pointer-events: none;
    display: flex; align-items: center; justify-content: center;
  }}
  .cap-phrase {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 48px; font-weight: 800; line-height: 1.24;
    color: {C_INK}; opacity: 0;
    padding: 12px 26px; border-radius: 26px;
    background: rgba(255, 255, 255, 0.88);
    border: 2px solid rgba(23, 32, 51, 0.06);
    box-shadow: 0 10px 26px rgba(23, 32, 51, 0.07);
  }}
  .cap-phrase .cw {{
    display: inline-block; padding: 2px 10px; border-radius: 14px;
    color: {C_INK};
  }}

  /* Discrete visual credit below subtitles */
  .brand-foot {{
    position: absolute; left: 84px; right: 84px; top: 1646px;
    text-align: center; font-size: 24px; font-weight: 700; color: {C_INK_MUTE};
    z-index: 82; letter-spacing: 0.01em;
  }}
  .brand-foot span {{ color: {C_BLUE}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
  <audio id="voice" src="./{audio_rel}" data-start="0" data-duration="{dur}" data-track-index="0" data-volume="1"></audio>

  <!-- Persistent Top Progress Capsule -->
  <div class="top-capsule">
    <div class="top-brand">JÓVENESSTEM · 0.4</div>
    <div class="top-track"><div class="top-fill" id="top-fill"></div></div>
    <div class="top-counter">{"".join(step_nodes)}</div>
  </div>

  <!-- BEAT 1: Incertidumbre -->
  <section class="beat" id="beat-1" style="z-index:10;opacity:1;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div class="kicker k-coral">01 · El punto de partida</div>
      <div class="art-card">{_svg_horizon_waves()}</div>
      <h1 class="h-hero">¿Dónde termina?</h1>
      <p class="sub-txt">Investigar empieza sin tener todas las respuestas.</p>
    </div>
  </section>

  <!-- BEAT 2: La brújula -->
  <section class="beat" id="beat-2" style="z-index:20;">
    <div class="dot-bg"></div>
    <div class="beat-inner" id="beat-2-inner">
      <div class="kicker k-blue">02 · La brújula</div>
      <div class="card" id="b2-card" style="padding:28px 28px 18px;margin-bottom:28px;">
        {_svg_compass_hero()}
      </div>
      <div class="b2-lines">
        <div class="b2-l1" id="b2-h1">No te da el destino.</div>
        <div class="b2-l2" id="b2-h2">Te da dirección.</div>
      </div>
    </div>
  </section>

  <!-- BEAT 3: El método científico (4 nodos conectados + flecha de retorno) -->
  <section class="beat" id="beat-3" style="z-index:30;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div id="b3-head">
        <div class="kicker k-mint">03 · El proceso</div>
        <h2 class="h-sec">El método científico</h2>
      </div>
      <div class="m-wrap">
        <svg class="m-route-svg" viewBox="0 0 912 640" preserveAspectRatio="none" aria-hidden="true">
          <!-- Spine connecting all 4 steps in exact order -->
          <path id="b3-spine" d="M72 72 L72 568" fill="none" stroke="{C_BLUE}" stroke-width="7" stroke-linecap="round" stroke-dasharray="700" stroke-dashoffset="700" opacity="0.45"/>
          <!-- Return dashed arc hinting iteration from Validación back to Observación -->
          <path id="b3-return" d="M862 560 C910 560, 910 72, 862 72" fill="none" stroke="{C_MINT}" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 12" opacity="0"/>
          <polygon id="b3-ret-arrow" points="852,72 869,62 869,82" fill="{C_MINT}" opacity="0"/>
        </svg>
        {"".join(b3_cards_html)}
      </div>
    </div>
  </section>

  <!-- BEAT 4: Criterio (Parece vs Se comprueba) -->
  <section class="beat" id="beat-4" style="z-index:40;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div id="b4-head">
        <div class="kicker k-orange">04 · Criterio</div>
        <h2 class="h-sec">¿Parece cierto o<br/>se comprobó?</h2>
      </div>
      <div class="cmp-stack">
        <div class="cmp-card coral" id="b4-left">
          {_svg_bubble_claim()}
          <div class="cmp-copy">
            <span class="cmp-tag" style="color:{C_CORAL};">Sin evidencia</span>
            <strong>Parece</strong>
            <span>Una idea sin prueba</span>
          </div>
        </div>
        <div class="cmp-connector" id="b4-connector"></div>
        <div class="cmp-card mint" id="b4-right">
          {_svg_check_evidence()}
          <div class="cmp-copy">
            <span class="cmp-tag" style="color:{C_MINT};">Con evidencia</span>
            <strong>Se comprueba</strong>
            <span>Una idea puesta a prueba</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- BEAT 5: Herramienta, no ritual -->
  <section class="beat alt" id="beat-5" style="z-index:50;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div id="b5-head">
        <div class="kicker k-violet">05 · Para pensar</div>
        <h2 class="h-sec">Curiosidad con dirección</h2>
      </div>
      <div class="b5-stage">
        <div class="cmp-card" id="b5-old" style="border-color:rgba(75,86,112,0.22);padding:28px 34px;">
          {_svg_notebook_rigid()}
          <div class="cmp-copy">
            <span class="cmp-tag" style="color:{C_INK_MUTE};">No es esto</span>
            <strong style="font-size:46px;">Memorizar pasos</strong>
            <span style="font-size:30px;">Un ritual sin contexto</span>
          </div>
        </div>
        <div class="b5-bubbles">
          <div class="b5-bub">¿Rumor?</div>
          <div class="b5-bub v">¿Suposición?</div>
          <div class="b5-bub">¿Será cierto?</div>
        </div>
        <div class="b5-route-wrap">
          <svg viewBox="0 0 80 74" width="60" height="70" aria-hidden="true">
            <path id="b5-path" d="M40 4 L40 62" fill="none" stroke="{C_BLUE}" stroke-width="8" stroke-linecap="round" stroke-dasharray="160" stroke-dashoffset="160"/>
            <path id="b5-path-arrow" d="M24 46 L40 64 L56 46" fill="none" stroke="{C_BLUE}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
          </svg>
        </div>
        <div class="cmp-card" id="b5-new" style="border-color:rgba(79,125,243,0.48);box-shadow:0 22px 54px rgba(79,125,243,0.14);padding:34px 36px;">
          {_svg_lightbulb_route()}
          <div class="cmp-copy">
            <span class="cmp-tag" style="color:{C_BLUE};">Herramienta real</span>
            <strong style="font-size:52px;color:{C_BLUE};">Investigar</strong>
            <span style="font-size:32px;">Preguntar, probar y aprender</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- BEAT 6: YouTube -->
  <section class="beat" id="beat-6" style="z-index:60;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div class="kicker k-coral">06 · Profundiza</div>
      <div class="yt-card" id="b6-card">
        <div id="b6-play" style="transform-origin:center center;">{_svg_youtube_card()}</div>
        <h2 class="h-sec" style="font-size:66px;">Sigue explorando</h2>
        <div class="yt-pill">Módulo completo en YouTube</div>
      </div>
    </div>
  </section>

  <!-- BEAT 7: CTA -->
  <section class="beat" id="beat-7" style="z-index:70;">
    <div class="dot-bg"></div>
    <div class="beat-inner">
      <div class="kicker k-blue">07 · Siguiente paso</div>
      <div class="cta-card" id="b7-card">
        {_svg_diploma_badge()}
        <h2 class="h-sec" style="font-size:62px;">Certifícate como<br/>JovenSTEM</h2>
        <p class="sub-txt" style="margin-top:4px;">Valida lo que aprendiste con el tutor de IA gratis</p>
        <div class="cta-url" id="b7-url">jovenesstem.com</div>
        <div class="cta-done-tag">✓ Recorrido completado · 100%</div>
      </div>
    </div>
  </section>

  <!-- Safe-zone kinetic subtitles -->
  <div class="captions-zone">{"".join(caption_nodes)}</div>
  <div class="brand-foot">jovenesstem.com · <span>creado por yepzhi.com</span></div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + ln for ln in tweens)}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    events_payload = {
        "duration": dur,
        "visual_profile": "light_editorial_youth_v1",
        "beats": {
            "b1": t1, "b2": t2, "b3": t3, "obs": t_obs, "hip": t_hip,
            "exp": t_exp, "val": t_val, "b4": t4, "b5": t5, "b6": t6, "b7": t7,
        },
        "events": sorted(sfx_events, key=lambda e: float(e.get("t", 0.0))),
    }
    (project_dir / "scene_events.json").write_text(
        json.dumps(events_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out_html
