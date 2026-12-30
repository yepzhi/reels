#!/usr/bin/env python3
"""
engine/dark_editorial_hybrid_builder.py — Perfil `dark_editorial_hybrid_v1` (HyperFrames).
Combina:
- Esqueleto oscuro de producción HyperFrames v4 Cinema (gradientes `CINEMA_MOODS`, pill
  `JÓVENESSTEM · 0.4`, anillo segundero 48→0 s, barra superior, bokeh orbs, mascotas edge-peek
  `v4-bot`/`v4-profe`, footer con glow cian y cierre CTA oscuro de producción).
- Apertura hasta la brújula (0.0 → ~14.3 s): tarjeta 3D futurista `hero_01_compass.png`
  (Ken Burns + sheen + titular + pill de dirección).
- Después de la brújula (~14.3 → 47.95 s): la nueva estructura editorial limpia de 7 beats
  (Método científico 4 nodos conectados en orden + flecha de retorno, Parece vs Se comprueba,
  Curiosidad con dirección, YouTube y CTA final) en glassmorphism oscuro elegante.
"""
import html
import json
import shutil
from pathlib import Path

from cinema_scenes_v4 import build_v4_mascots_html_and_tweens
from light_editorial_builder import _find_phrase_time, _parse_vtt_cues

DARK_MOODS = {
    "compass": "radial-gradient(920px 760px at 50% 34%, #17306b 0%, #091229 56%, #04070f 100%)",
    "method": "radial-gradient(920px 760px at 26% 30%, #0e5a6e 0%, #062235 55%, #030b14 100%)",
    "compare": "radial-gradient(920px 760px at 50% 36%, #5a3808 0%, #1f1407 58%, #070503 100%)",
    "curiosity": "radial-gradient(920px 760px at 74% 32%, #4c1d95 0%, #1e103d 56%, #070512 100%)",
    "youtube": "radial-gradient(920px 760px at 42% 34%, #4f1d2e 0%, #170d1f 58%, #05060e 100%)",
    "cta": "radial-gradient(960px 840px at 50% 40%, #1d4ed8 0%, #0f172a 58%, #04070f 100%)",
}


def _chunk_vtt_bold(cues: list[tuple[float, float, str]], max_words: int = 3, max_chars: int = 18) -> list[dict]:
    entries: list[dict] = []
    for st, en, txt in cues:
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
            if len(cur) == 1 and groups and len(groups[-1]) < 3 and len(" ".join(groups[-1] + cur)) <= max_chars + 4:
                groups[-1].extend(cur)
            else:
                groups.append(cur)

        dur = max(0.24, en - st)
        total_wt = max(1, sum(max(2, len(w)) for g in groups for w in g))
        t_cur = st
        for g in groups:
            g_wt = sum(max(2, len(w)) for w in g)
            g_dur = dur * (g_wt / total_wt)
            entries.append({"start": round(t_cur, 3), "end": round(min(en, t_cur + g_dur), 3), "words": g})
            t_cur += g_dur
    return entries


# Dark-mode custom inline SVGs (translucent jewel fills, crisp bright strokes, zero external deps)

def _svg_step_dark(kind: str, color: str) -> str:
    if kind == "obs":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <circle cx="28" cy="28" r="15" fill="none" stroke="{color}" stroke-width="5.5"/>
          <line x1="39" y1="39" x2="54" y2="54" stroke="{color}" stroke-width="5.5" stroke-linecap="round"/>
          <circle cx="24" cy="24" r="4.5" fill="{color}" opacity="0.35"/>
        </svg>"""
    if kind == "hip":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <path d="M22 24 C22 15, 42 15, 42 24 C42 32, 32 32, 32 40" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round"/>
          <circle cx="32" cy="51" r="4.5" fill="{color}"/>
        </svg>"""
    if kind == "exp":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <rect x="22" y="10" width="20" height="6" rx="3" fill="{color}"/>
          <path d="M25 16 V40 A7 7 0 0 0 39 40 V16" fill="none" stroke="{color}" stroke-width="5" stroke-linejoin="round"/>
          <path d="M27 36 H37 V40 A5 5 0 0 1 27 40 Z" fill="{color}" opacity="0.55"/>
        </svg>"""
    return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
      <circle cx="32" cy="32" r="21" fill="none" stroke="{color}" stroke-width="5"/>
      <path d="M22 33 L29 40 L43 24" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def _svg_bubble_dark() -> str:
    return """<svg viewBox="0 0 120 104" width="94" height="82" aria-hidden="true">
      <rect x="8" y="8" width="104" height="72" rx="26" fill="rgba(255,107,94,0.16)" stroke="#ff6b5e" stroke-width="4.5"/>
      <path d="M36 80 L28 96 L52 80 Z" fill="rgba(255,107,94,0.16)" stroke="#ff6b5e" stroke-width="4.5" stroke-linejoin="round"/>
      <text x="60" y="57" text-anchor="middle" fill="#fca5a5" font-size="42" font-weight="800" font-family="Noto Sans, sans-serif">?</text>
    </svg>"""


def _svg_check_dark() -> str:
    return """<svg viewBox="0 0 120 104" width="94" height="82" aria-hidden="true">
      <rect x="14" y="8" width="92" height="88" rx="22" fill="rgba(52,211,153,0.16)" stroke="#34d399" stroke-width="4.5"/>
      <line x1="34" y1="34" x2="86" y2="34" stroke="#6ee7b7" stroke-width="5" stroke-linecap="round" opacity="0.55"/>
      <line x1="34" y1="52" x2="68" y2="52" stroke="#6ee7b7" stroke-width="5" stroke-linecap="round" opacity="0.45"/>
      <path d="M36 72 L48 82 L82 54" fill="none" stroke="#34d399" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def _svg_notebook_dark() -> str:
    return """<svg viewBox="0 0 130 130" width="98" height="98" aria-hidden="true">
      <rect x="24" y="14" width="84" height="102" rx="14" fill="rgba(148,163,184,0.12)" stroke="#94a3b8" stroke-width="5"/>
      <line x1="42" y1="38" x2="90" y2="38" stroke="#94a3b8" stroke-width="5" stroke-linecap="round" opacity="0.65"/>
      <line x1="42" y1="56" x2="90" y2="56" stroke="#94a3b8" stroke-width="5" stroke-linecap="round" opacity="0.55"/>
      <line x1="42" y1="74" x2="78" y2="74" stroke="#94a3b8" stroke-width="5" stroke-linecap="round" opacity="0.45"/>
      <circle cx="24" cy="34" r="5" fill="#94a3b8"/>
      <circle cx="24" cy="64" r="5" fill="#94a3b8"/>
      <circle cx="24" cy="94" r="5" fill="#94a3b8"/>
    </svg>"""


def _svg_bulb_compass_dark() -> str:
    return """<svg viewBox="0 0 130 130" width="104" height="104" aria-hidden="true">
      <circle cx="65" cy="54" r="42" fill="rgba(56,189,248,0.14)"/>
      <path d="M65 22 C47 22, 35 35, 35 51 C35 63, 42 71, 49 78 V88 H81 V78 C88 71, 95 63, 95 51 C95 35, 83 22, 65 22 Z" fill="rgba(15,23,42,0.75)" stroke="#38bdf8" stroke-width="5.5" stroke-linejoin="round"/>
      <rect x="50" y="94" width="30" height="8" rx="4" fill="#38bdf8"/>
      <rect x="54" y="106" width="22" height="7" rx="3.5" fill="#facc15"/>
      <polygon points="65,36 72,54 65,49 58,54" fill="#ff6b5e"/>
      <polygon points="65,70 72,54 65,59 58,54" fill="#38bdf8"/>
    </svg>"""


def _svg_youtube_dark() -> str:
    return """<svg viewBox="0 0 260 160" width="232" height="144" aria-hidden="true">
      <rect x="8" y="8" width="244" height="144" rx="34" fill="rgba(255,107,94,0.16)" stroke="#ff6b5e" stroke-width="6"/>
      <circle cx="130" cy="80" r="42" fill="#ff6b5e"/>
      <polygon points="118,58 158,80 118,102" fill="#ffffff"/>
    </svg>"""


def _svg_diploma_dark() -> str:
    return """<svg viewBox="0 0 120 120" width="96" height="96" aria-hidden="true">
      <rect x="18" y="24" width="84" height="62" rx="14" fill="rgba(15,23,42,0.65)" stroke="#facc15" stroke-width="5"/>
      <line x1="34" y1="44" x2="86" y2="44" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round"/>
      <line x1="34" y1="60" x2="68" y2="60" stroke="#e2e8f0" stroke-width="4.5" stroke-linecap="round" opacity="0.65"/>
      <circle cx="84" cy="78" r="20" fill="#34d399" stroke="#070b14" stroke-width="4"/>
      <path d="M75 78 L81 84 L93 71" fill="none" stroke="#070b14" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def build_dark_editorial_hybrid_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 30,
) -> Path:
    """Construye la composición híbrida oscura: 3D Compass + esqueleto oscuro + 5 beats editoriales."""
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    mod_id_raw = str(data.get("module_id") or "0.4")
    mod_id = html.escape(mod_id_raw)
    title_raw = str(data.get("title") or "La brújula para navegar cuando no ves el horizonte").strip()
    dur = round(max(8.0, float(total_dur)), 2)

    pal = {
        "name": "dark-hybrid",
        "g1": "#2563eb",
        "g2": "#7c3aed",
        "g3": "#0ea5e9",
        "accent": "#facc15",
        "accent_ink": "#070b14",
        "sub": "#38bdf8",
        "border": "rgba(56,189,248,0.45)",
    }

    cues = _parse_vtt_cues(vtt_file)
    chunks = _chunk_vtt_bold(cues, max_words=3, max_chars=18)

    # Reloj maestro VTT
    t_open = 0.0
    t_compass_cue = _find_phrase_time(cues, r"alguien pone una br[uú]jula|br[uú]jula en tu mano", 7.39, snap_to_cue_start_if_within=12)
    t_dir = _find_phrase_time(cues, r"te dice en qu[eé] direcci[oó]n|direcci[oó]n avanzar", 11.4)
    t_method = _find_phrase_time(cues, r"en el mundo del conocimiento|m[eé]todo cient[ií]fico", 14.28, snap_to_cue_start_if_within=20)
    t_compare = _find_phrase_time(cues, r"que separa lo que solo parece|separa lo que solo parece", 24.10)
    t_curiosity = _find_phrase_time(cues, r"no es un ritual aburrido", 28.63, snap_to_cue_start_if_within=10)
    t_yt = _find_phrase_time(cues, r"escucha este m[oó]dulo completo", 38.13, snap_to_cue_start_if_within=10)
    t_cta = _find_phrase_time(cues, r"valida lo que aprendiste|certif[ií]cate como", 41.18, snap_to_cue_start_if_within=18)

    t_compass_cue = max(3.0, t_compass_cue)
    t_dir = max(t_compass_cue + 1.2, min(t_method - 0.6, t_dir))
    t_method = max(t_compass_cue + 2.5, t_method)
    t_compare = max(t_method + 4.0, t_compare)
    t_curiosity = max(t_compare + 2.0, t_curiosity)
    t_yt = max(t_curiosity + 3.0, t_yt)
    t_cta = max(t_yt + 1.8, min(dur - 2.5, t_cta))

    t_obs = max(t_method + 0.5, min(t_compare - 1.8, _find_phrase_time(cues, r"\bobservaci[oó]n\b", t_method + 5.8)))
    t_hip = max(t_obs + 0.45, min(t_compare - 1.3, _find_phrase_time(cues, r"\bhip[oó]tesis\b", t_obs + 0.9)))
    t_exp = max(t_hip + 0.45, min(t_compare - 0.85, _find_phrase_time(cues, r"\bexperimentaci[oó]n\b", t_hip + 0.9)))
    t_val = max(t_exp + 0.45, min(t_compare - 0.35, _find_phrase_time(cues, r"\bvalidaci[oó]n\b", t_exp + 1.1)))

    t_cmp_right = max(t_compare + 0.8, min(t_curiosity - 0.5, _find_phrase_time(cues, r"realmente podemos comprobar|podemos comprobar", t_compare + 1.8)))
    t_investigar = max(t_curiosity + 1.6, min(t_yt - 1.2, _find_phrase_time(cues, r"herramienta m[aá]s confiable|rumores y suposiciones", t_curiosity + 2.8)))

    # Copiar hero 3D de la brújula + audio + GSAP local
    compass_src = Path(__file__).resolve().parent / "assets" / "studio_3d" / mod_id_raw / "hero_01_compass.png"
    if not compass_src.exists():
        raise FileNotFoundError(f"Falta hero 3D de brújula: {compass_src}")
    shutil.copy2(compass_src, project_dir / "hero_compass.png")

    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
        gsap_script_tag = '<script src="./gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

    # Segundero discreto + anillo SVG animado (48 -> 0 s)
    total_int = max(1, int(round(dur)))
    timer_nodes = []
    timer_tweens = []
    for sec_left in range(total_int, -1, -1):
        show_t = round(max(0.0, dur - sec_left), 2)
        hide_t = round(min(dur + 0.2, show_t + 1.0), 2)
        timer_nodes.append(f'<span class="timer-num" id="tsec-{sec_left}">{sec_left}</span>')
        timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 1 }}, {show_t:.2f});')
        if sec_left > 0:
            timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 0 }}, {hide_t:.2f});')

    # Bokeh orbs flotantes (esqueleto oscuro v4 Cinema)
    bokeh_defs = [
        (110, 320, 92, "#38bdf8", 0.14),
        (920, 560, 124, "#7c3aed", 0.14),
        (150, 1320, 108, "#facc15", 0.10),
        (890, 1220, 96, "#34d399", 0.12),
    ]
    bokeh_html = "".join(
        f'<div class="bokeh" id="bk-{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px;background:{col};opacity:{op};"></div>'
        for i, (x, y, r, col, op) in enumerate(bokeh_defs)
    )
    bokeh_tweens = [
        f'tl.fromTo("#bk-{i}", {{ y: 0, x: 0 }}, {{ y: {-76 if i % 2 == 0 else 68}, x: {38 if i < 2 else -38}, duration: {dur:.2f}, ease: "sine.inOut" }}, 0);'
        for i in range(len(bokeh_defs))
    ]

    # Mascotas edge-peek de producción v4
    scene_intervals = [(t_open, t_method), (t_method, t_compare), (t_compare, t_curiosity), (t_curiosity, t_yt), (t_yt, t_cta)]
    mascots_html, mascot_tweens = build_v4_mascots_html_and_tweens(pal, dur, scene_intervals, t_cta)

    # 4 nodos conectados del método científico (modo oscuro glass)
    steps = [
        ("obs", "01", "Observación", "Observa", "#38bdf8", "rgba(56,189,248,0.16)", t_obs),
        ("hip", "02", "Hipótesis", "Pregunta", "#fbbf24", "rgba(251,191,36,0.16)", t_hip),
        ("exp", "03", "Experimentación", "Prueba", "#c4b5fd", "rgba(196,181,253,0.16)", t_exp),
        ("val", "04", "Validación", "Valida", "#34d399", "rgba(52,211,153,0.16)", t_val),
    ]
    m_cards = []
    m_tweens = []
    for idx, (kind, num, lbl, verb, col, soft_bg, t_hit) in enumerate(steps):
        m_cards.append(f"""
        <div class="dm-step" id="dm-st-{idx}">
          <div class="dm-ico" style="background:{soft_bg};border-color:{col};">{_svg_step_dark(kind, col)}</div>
          <div class="dm-copy">
            <span class="dm-num" style="color:{col};">{num} · {verb.upper()}</span>
            <strong>{html.escape(lbl)}</strong>
          </div>
          <div class="dm-dot" id="dm-dot-{idx}" style="border-color:{col};background:{soft_bg};"></div>
        </div>""")
        m_tweens.extend([
            f'tl.fromTo("#dm-st-{idx}", {{ opacity: 0.36, y: 18, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power2.out" }}, {t_hit:.2f});',
            f'tl.to("#dm-st-{idx}", {{ borderColor: "{col}", boxShadow: "0 14px 36px rgba(0,0,0,0.48), 0 0 24px {soft_bg}", duration: 0.32, ease: "power2.out" }}, {t_hit:.2f});',
            f'tl.to("#dm-dot-{idx}", {{ backgroundColor: "{col}", scale: 1.18, duration: 0.28, ease: "power2.out" }}, {t_hit:.2f});',
        ])

    # Subtítulos cinéticos grandes y legibles (modo oscuro + pill amarillo #facc15)
    cap_shadow = "0 6px 0 rgba(4,7,15,0.92), 0 12px 26px rgba(0,0,0,0.92)"
    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(dur, float(ch["end"])))
        words = list(ch["words"])
        joined = " ".join(words)
        fs_px = 104 if len(joined) <= 10 else (92 if len(joined) <= 15 else 78)
        spans = [f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        caption_nodes.append(f'<div class="caption-text" id="cap-{i}" style="font-size:{fs_px}px;">{" ".join(spans)}</div>')

        fi = min(0.10, (en - st) * 0.24)
        fo = min(0.09, (en - st) * 0.20)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 16, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: {fi:.3f}, ease: "power2.out" }}, {st:.3f});'
        )
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            w_dur = span * (max(2, len(w)) / total_chars)
            caption_tweens.append(
                f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "#facc15", color: "#070b14", textShadow: "none", scale: 1.07, y: -4, duration: {min(0.08, w_dur * 0.3):.3f}, ease: "power2.out" }}, {w_cur:.3f});'
            )
            if wi < len(words) - 1:
                caption_tweens.append(
                    f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "rgba(0,0,0,0)", color: "#ffffff", textShadow: "{cap_shadow}", scale: 1.0, y: 0, duration: 0.07 }}, {max(w_cur + 0.06, w_cur + w_dur - 0.02):.3f});'
                )
            w_cur += w_dur
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -8, duration: {fo:.3f}, ease: "power2.in" }}, {max(st + fi, en - fo):.3f});'
        )

    # SFX limpios (sin booms pesados)
    sfx_events = [
        {"t": 0.08, "type": "pop", "vol": 0.20},
        {"t": round(t_compass_cue, 3), "type": "pop", "vol": 0.18},
        {"t": round(t_dir, 3), "type": "tick", "vol": 0.16},
        {"t": round(max(0.0, t_method - 0.14), 3), "type": "whoosh", "vol": 0.24},
        {"t": round(t_obs, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_hip, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_exp, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_val, 3), "type": "tick", "vol": 0.20},
        {"t": round(max(0.0, t_compare - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(t_cmp_right, 3), "type": "pop", "vol": 0.20},
        {"t": round(max(0.0, t_curiosity - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(t_investigar, 3), "type": "pop", "vol": 0.20},
        {"t": round(max(0.0, t_yt - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(max(0.0, t_cta - 0.12), 3), "type": "whoosh", "vol": 0.24},
        {"t": round(t_cta + 0.22, 3), "type": "chime", "vol": 0.30},
    ]

    tweens = [
        f'tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);',
        f'tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur}, ease: "none" }}, 0);',
        *bokeh_tweens,
        *timer_tweens,
        *mascot_tweens,

        # ── SCENE 1: Opening + 3D Compass (0 -> t_method) ──
        'tl.set("#sc-1", { opacity: 1 }, 0);',
        f'tl.fromTo("#s1-img", {{ scale: 1.00 }}, {{ scale: 1.09, duration: {t_method:.2f}, ease: "sine.inOut" }}, 0);',
        'tl.fromTo("#s1-kicker", { y: -16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, 0.08);',
        'tl.fromTo("#s1-frame", { y: 28, opacity: 0, scale: 0.95 }, { y: 0, opacity: 1, scale: 1, duration: 0.78, ease: "power2.out" }, 0.12);',
        'tl.fromTo("#s1-h1", { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.65, ease: "power2.out" }, 0.32);',
        'tl.fromTo("#s1-ul", { scaleX: 0 }, { scaleX: 1, duration: 0.65, ease: "power2.out" }, 0.62);',
        'tl.fromTo("#s1-sub1", { y: 14, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, 0.80);',
        f'tl.fromTo("#s1-sheen", {{ x: -960, opacity: 0 }}, {{ x: 960, opacity: 0.38, duration: 1.9, ease: "power2.inOut" }}, 0.45);',
        # Compass cue emphasis
        f'tl.to("#s1-sub1", {{ opacity: 0, y: -10, duration: 0.34, ease: "power2.in" }}, {t_compass_cue - 0.12:.2f});',
        f'tl.fromTo("#s1-dir-pill", {{ opacity: 0, y: 18, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_compass_cue + 0.18:.2f});',
        f'tl.fromTo("#s1-sheen", {{ x: -960, opacity: 0 }}, {{ x: 960, opacity: 0.34, duration: 1.7, ease: "power2.inOut" }}, {t_dir:.2f});',

        # ── THE ONE Zoom-Through Transition: Compass -> 4-Step Method ──
        f'tl.to("#sc-1-inner", {{ scale: 1.12, opacity: 0, duration: 0.52, ease: "power2.in" }}, {t_method - 0.32:.2f});',
        f'tl.fromTo("#sc-2", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.72, ease: "power2.out" }}, {t_method - 0.14:.2f});',
        f'tl.fromTo("#s2-head", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.48, ease: "power2.out" }}, {t_method + 0.10:.2f});',
        f'tl.fromTo("#dm-spine", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: {max(0.8, t_obs - t_method + 0.3):.2f}, ease: "power2.out" }}, {t_method + 0.18:.2f});',
        *m_tweens,
        f'tl.fromTo("#dm-return", {{ strokeDashoffset: 920, opacity: 0 }}, {{ strokeDashoffset: 0, opacity: 0.9, duration: 0.75, ease: "power2.out" }}, {t_val + 0.18:.2f});',
        f'tl.to("#dm-ret-arrow", {{ opacity: 0.9, duration: 0.26, ease: "power2.out" }}, {t_val + 0.76:.2f});',

        # ── SCENE 3: Parece vs Se comprueba (wipe 0.72s) ──
        f'tl.fromTo("#sc-3", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.72, ease: "power2.inOut" }}, {t_compare - 0.16:.2f});',
        f'tl.fromTo("#s3-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_compare + 0.14:.2f});',
        f'tl.fromTo("#s3-left", {{ y: 22, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, ease: "power2.out" }}, {t_compare + 0.24:.2f});',
        f'tl.fromTo("#s3-conn", {{ scaleY: 0, opacity: 0 }}, {{ scaleY: 1, opacity: 1, duration: 0.36, ease: "power2.out" }}, {max(t_compare + 0.65, t_cmp_right - 0.28):.2f});',
        f'tl.fromTo("#s3-right", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_cmp_right:.2f});',
        f'tl.to("#s3-left", {{ opacity: 0.66, duration: 0.42, ease: "power2.out" }}, {t_cmp_right + 0.12:.2f});',

        # ── SCENE 4: Curiosidad con dirección (wipe 0.72s) ──
        f'tl.fromTo("#sc-4", {{ opacity: 1, clipPath: "inset(0 0 0 100%)" }}, {{ clipPath: "inset(0 0 0 0%)", duration: 0.72, ease: "power2.inOut" }}, {t_curiosity - 0.16:.2f});',
        f'tl.fromTo("#s4-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_curiosity + 0.12:.2f});',
        f'tl.fromTo("#s4-old", {{ y: 20, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, ease: "power2.out" }}, {t_curiosity + 0.22:.2f});',
        f'tl.fromTo(".ds-bub", {{ scale: 0.86, opacity: 0 }}, {{ scale: 1, opacity: 0.92, duration: 0.42, stagger: 0.10, ease: "power2.out" }}, {t_curiosity + 0.40:.2f});',
        f'tl.to("#s4-old", {{ y: -10, opacity: 0.52, scale: 0.95, duration: 0.46, ease: "power2.out" }}, {t_investigar:.2f});',
        f'tl.to(".ds-bub", {{ opacity: 0.30, scale: 0.90, duration: 0.46, ease: "power2.out" }}, {t_investigar:.2f});',
        f'tl.fromTo("#s4-path", {{ strokeDashoffset: 160 }}, {{ strokeDashoffset: 0, duration: 0.48, ease: "power2.out" }}, {t_investigar + 0.08:.2f});',
        f'tl.to("#s4-path-arr", {{ opacity: 1, duration: 0.22, ease: "power2.out" }}, {t_investigar + 0.42:.2f});',
        f'tl.fromTo("#s4-new", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_investigar + 0.16:.2f});',

        # ── SCENE 5: YouTube (curtain wipe 0.68s) ──
        f'tl.fromTo("#sc-5", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.68, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});',
        f'tl.fromTo("#s5-card", {{ y: 26, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_yt + 0.14:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.06, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 0.72:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.0, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 1.37:.2f});',

        # ── SCENE 6: Exact Production Dark CTA Finale (iris 0.85s) ──
        f'tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.85, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});',
        f'tl.fromTo("#cta-diploma", {{ scale: 0.30, rotation: -14 }}, {{ scale: 1, rotation: 0, duration: 0.75, ease: "back.out(1.6)" }}, {t_cta + 0.18:.2f});',
        f'tl.fromTo("#cta-pill", {{ scale: 0.82, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.58, ease: "power2.out" }}, {t_cta + 0.40:.2f});',
        f'tl.to("#cta-pill", {{ scale: 1.06, duration: 0.62, ease: "sine.inOut" }}, {t_cta + 1.12:.2f});',
        f'tl.to("#cta-pill", {{ scale: 1.0, duration: 0.62, ease: "sine.inOut" }}, {t_cta + 1.74:.2f});',
        f'tl.fromTo(".align-chip", {{ y: 16, opacity: 0, scale: 0.90 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, stagger: 0.12, ease: "power2.out" }}, {t_cta + 0.62:.2f});',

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
    background: #04070f;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px;
    background: #04070f; overflow: hidden;
  }}

  /* Top razor-thin progress bar */
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.10); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #facc15, #38bdf8); }}

  /* Minimal floating HUD + Countdown Timer Ring */
  .hud-top {{
    position: absolute; top: 185px; left: 54px; right: 54px;
    display: flex; align-items: center; justify-content: space-between; z-index: 90;
  }}
  .hud-pill {{
    padding: 10px 24px; border-radius: 999px;
    background: rgba(7, 11, 20, 0.58);
    border: 2px solid rgba(250, 204, 21, 0.62);
    color: #facc15; font-size: 22px; font-weight: 900; letter-spacing: 0.08em;
    backdrop-filter: blur(8px);
  }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}

  /* Dark gradient scenes */
  .d-scene {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
  .d-dots {{
    position: absolute; inset: 0; pointer-events: none;
    background-image: radial-gradient(rgba(226,232,240,0.13) 1.5px, transparent 1.5px);
    background-size: 56px 56px; opacity: 0.28;
  }}
  .d-inner {{
    position: absolute; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 255px 62px 510px; text-align: center;
    transform-origin: 540px 800px;
  }}
  .bokeh {{ position: absolute; border-radius: 999px; filter: blur(48px); pointer-events: none; z-index: 48; }}

  /* Shared dark editorial typography */
  .dk-kicker {{
    display: inline-block; padding: 9px 24px; border-radius: 999px;
    border: 2px solid; background: rgba(7, 11, 20, 0.52);
    font-size: 22px; font-weight: 900; letter-spacing: 0.11em; text-transform: uppercase;
    margin-bottom: 18px;
  }}
  .dk-h1 {{
    font-size: 56px; font-weight: 900; line-height: 1.09; letter-spacing: -0.025em;
    color: #ffffff; max-width: 900px; text-shadow: 0 12px 32px rgba(0,0,0,0.62);
  }}
  .dk-h2 {{
    font-size: 58px; font-weight: 900; line-height: 1.10; letter-spacing: -0.02em;
    color: #ffffff; text-shadow: 0 10px 28px rgba(0,0,0,0.56);
  }}
  .dk-ul {{
    width: 390px; height: 8px; border-radius: 999px; margin: 14px 0 18px;
    background: linear-gradient(90deg, #facc15, #38bdf8);
    transform-origin: left center; transform: scaleX(0);
  }}
  .dk-sub-stack {{ position: relative; width: 740px; height: 92px; display: flex; align-items: center; justify-content: center; }}
  .dk-sub {{
    position: absolute; font-size: 29px; font-weight: 600; color: #dbeafe;
    line-height: 1.32; max-width: 720px; text-align: center;
  }}
  .dk-dir-pill {{
    position: absolute; opacity: 0; padding: 14px 32px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.16); border: 2.5px solid #38bdf8;
    color: #e0f2fe; font-size: 29px; font-weight: 800;
    box-shadow: 0 12px 30px rgba(56, 189, 248, 0.22);
  }}

  /* 3D Compass frame (Opening) */
  .v4-3d-frame {{
    position: relative; width: 880px; height: 530px; border-radius: 34px;
    overflow: hidden; border: 3px solid #38bdf8; background: #040814;
    box-shadow: 0 32px 72px rgba(0,0,0,0.68), 0 0 44px rgba(56,189,248,0.28);
    margin: 2px 0 22px;
  }}
  .v4-3d-img {{ width: 100%; height: 100%; object-fit: cover; display: block; transform-origin: center center; }}
  .v4-3d-sheen {{
    position: absolute; top: -40%; left: 0; width: 320px; height: 180%;
    background: linear-gradient(105deg, transparent 25%, rgba(255,255,255,0.22) 50%, transparent 75%);
    transform: rotate(18deg); pointer-events: none; opacity: 0;
  }}

  /* Dark-glass 4-step Method diagram */
  .dm-wrap {{
    position: relative; width: 920px; margin-top: 28px;
    display: flex; flex-direction: column; gap: 20px; padding-right: 46px;
  }}
  .dm-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; }}
  .dm-step {{
    position: relative; z-index: 2; width: 100%;
    display: flex; align-items: center; gap: 24px; text-align: left;
    background: rgba(8, 15, 30, 0.80); border-radius: 28px; padding: 22px 26px;
    border: 2.5px solid rgba(148,163,184,0.24);
    box-shadow: 0 14px 30px rgba(0,0,0,0.42);
  }}
  .dm-ico {{
    width: 86px; height: 86px; border-radius: 22px; flex-shrink: 0;
    border: 2px solid; display: flex; align-items: center; justify-content: center;
  }}
  .dm-copy {{ flex: 1; display: flex; flex-direction: column; gap: 4px; }}
  .dm-num {{ font-size: 21px; font-weight: 800; letter-spacing: 0.08em; }}
  .dm-copy strong {{ font-size: 46px; font-weight: 900; color: #f8fafc; line-height: 1.12; }}
  .dm-dot {{ width: 24px; height: 24px; border-radius: 999px; border: 4px solid; flex-shrink: 0; }}

  /* Dark-glass comparison & curiosity cards */
  .dk-stack {{ width: 900px; display: flex; flex-direction: column; align-items: center; gap: 18px; margin-top: 30px; }}
  .dk-card {{
    width: 100%; display: flex; align-items: center; gap: 28px; text-align: left;
    background: rgba(9, 16, 32, 0.82); border-radius: 32px; padding: 34px 34px;
    border: 2.5px solid rgba(148,163,184,0.25);
    box-shadow: 0 18px 42px rgba(0,0,0,0.48);
  }}
  .dk-card.coral {{ border-color: rgba(255,107,94,0.52); background: linear-gradient(135deg, rgba(69,20,26,0.68), rgba(10,16,32,0.86)); }}
  .dk-card.mint {{ border-color: rgba(52,211,153,0.68); background: linear-gradient(135deg, rgba(6,78,59,0.58), rgba(9,24,42,0.86)); box-shadow: 0 22px 54px rgba(52,211,153,0.20); }}
  .dk-card.blue {{ border-color: rgba(56,189,248,0.68); background: linear-gradient(135deg, rgba(14,74,110,0.56), rgba(10,18,38,0.88)); box-shadow: 0 22px 54px rgba(56,189,248,0.20); }}
  .dk-card-copy {{ display: flex; flex-direction: column; gap: 6px; }}
  .dk-tag {{ font-size: 22px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; }}
  .dk-card-copy strong {{ font-size: 52px; font-weight: 900; color: #f8fafc; line-height: 1.1; }}
  .dk-card-copy span:last-child {{ font-size: 31px; font-weight: 600; color: #cbd5e1; line-height: 1.26; }}
  .dk-conn {{ width: 8px; height: 46px; border-radius: 999px; background: linear-gradient(180deg, #ff6b5e, #34d399); transform-origin: center top; }}

  .ds-bubbles {{ width: 900px; height: 74px; display: flex; justify-content: space-around; align-items: center; }}
  .ds-bub {{
    padding: 12px 26px; border-radius: 999px;
    background: rgba(255,107,94,0.16); border: 2px solid rgba(255,107,94,0.46);
    color: #fca5a5; font-size: 26px; font-weight: 700;
  }}
  .ds-bub.v {{ background: rgba(196,181,253,0.16); border-color: rgba(196,181,253,0.46); color: #ddd6fe; }}

  /* YouTube Dark Card */
  .dyt-card {{
    width: 880px; background: rgba(10, 18, 36, 0.84); border-radius: 40px; padding: 58px 46px;
    border: 2.5px solid rgba(255, 107, 94, 0.42);
    box-shadow: 0 26px 64px rgba(0,0,0,0.56);
    display: flex; flex-direction: column; align-items: center; gap: 26px;
  }}
  .dyt-pill {{
    display: inline-flex; padding: 13px 32px; border-radius: 999px;
    background: rgba(255,107,94,0.18); border: 2px solid rgba(255,107,94,0.55);
    color: #fecaca; font-size: 29px; font-weight: 800;
  }}

  /* Production Dark CTA Finale */
  .cta-scene {{
    position: absolute; inset: 0; z-index: 60; opacity: 0;
    background: {DARK_MOODS["cta"]};
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 215px 52px 510px; text-align: center;
  }}
  .cta-halo {{
    width: 148px; height: 148px; border-radius: 999px; margin-bottom: 16px;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(250,204,21,0.28), rgba(56,189,248,0.08));
    border: 3px solid #facc15;
    box-shadow: 0 0 56px rgba(250,204,21,0.34);
  }}
  .cta-scene h2 {{ font-size: 54px; font-weight: 900; margin-bottom: 10px; letter-spacing: -0.02em; }}
  .cta-scene p {{ font-size: 27px; color: #dbeafe; margin-bottom: 22px; max-width: 780px; }}
  .cta-pill {{
    display: inline-block; background: #facc15; color: #070b14;
    font-size: 40px; font-weight: 900; padding: 18px 46px; border-radius: 22px;
    box-shadow: 0 20px 52px rgba(250,204,21,0.38);
  }}
  .ig-tag {{ margin-top: 18px; font-size: 26px; font-weight: 700; color: #ffffff; }}
  .cta-align-kicker {{ margin-top: 18px; font-size: 18px; font-weight: 800; letter-spacing: 0.14em; color: #94a3b8; text-transform: uppercase; }}
  .align-badges {{ margin-top: 10px; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; }}
  .align-chip {{ display: inline-flex; align-items: center; padding: 9px 20px; border-radius: 14px; font-size: 23px; font-weight: 800; border: 2px solid; }}
  .align-chip.bluebook {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.ngss {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.csta {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.sep {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .cta-credit {{
    margin-top: 16px; display: inline-block; padding: 8px 24px; border-radius: 999px;
    background: rgba(56,189,248,0.16); border: 1.5px solid rgba(96,239,255,0.72);
    font-size: 25px; font-weight: 800; color: #60efff;
    text-shadow: 0 0 18px rgba(56,189,248,0.85);
  }}

  /* Edge-peek mascots lifted above captions */
  .v4-bot {{ position: absolute; left: 16px; bottom: 515px; width: 186px; height: 186px; z-index: 75; pointer-events: none; opacity: 0; }}
  .v4-profe {{ position: absolute; right: 12px; bottom: 500px; width: 232px; height: 270px; z-index: 75; pointer-events: none; opacity: 0; }}

  /* Bold dark-mode kinetic captions */
  .captions-box {{ position: absolute; left: 42px; right: 42px; bottom: 245px; height: 230px; z-index: 88; pointer-events: none; }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 92px; font-weight: 900; line-height: 1.12;
    letter-spacing: -0.02em; color: #ffffff; opacity: 0;
  }}
  .caption-text .cw {{
    display: inline-block; padding: 3px 14px; border-radius: 18px; margin: 0 2px;
    color: #ffffff; text-shadow: {cap_shadow};
  }}

  .footer-brand {{
    position: absolute; left: 0; right: 0; bottom: 182px; text-align: center;
    font-size: 25px; font-weight: 700; color: #e2e8f0; letter-spacing: 0.03em;
    text-shadow: 0 4px 16px rgba(0,0,0,0.8); z-index: 82;
  }}
  .footer-yepzhi {{ color: #60efff; font-weight: 800; text-shadow: 0 0 16px rgba(56,189,248,0.85); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
  <audio id="voice" src="./{audio_rel}" data-start="0" data-duration="{dur}" data-track-index="0" data-volume="1"></audio>

  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>

  <!-- Dark Production HUD + Countdown Timer Ring -->
  <div class="hud-top">
    <div class="hud-pill">JÓVENESSTEM · {mod_id}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.65)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>

  <!-- SCENE 1: Previous Dark 3D Compass Opening (0 -> t_method) -->
  <section class="d-scene" id="sc-1" style="z-index:10;opacity:1;background:{DARK_MOODS['compass']};">
    <div class="d-dots"></div>
    <div class="d-inner" id="sc-1-inner">
      <div id="s1-kicker" class="dk-kicker" style="color:#facc15;border-color:#facc15;">MÓDULO {mod_id} · IDEA CLAVE</div>
      <div id="s1-frame" class="v4-3d-frame">
        <img id="s1-img" class="v4-3d-img" src="./hero_compass.png" alt="" />
        <div id="s1-sheen" class="v4-3d-sheen"></div>
      </div>
      <h1 id="s1-h1" class="dk-h1">{html.escape(title_raw)}</h1>
      <div id="s1-ul" class="dk-ul"></div>
      <div class="dk-sub-stack">
        <p id="s1-sub1" class="dk-sub">Imagina pararte frente a un océano a medianoche.</p>
        <div id="s1-dir-pill" class="dk-dir-pill">No revela el destino · Te da dirección ↗</div>
      </div>
    </div>
  </section>

  <!-- SCENE 2: El método científico (Dark-glass 4 connected nodes + return arc) -->
  <section class="d-scene" id="sc-2" style="z-index:20;background:{DARK_MOODS['method']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s2-head">
        <div class="dk-kicker" style="color:#34d399;border-color:#34d399;">03 · EL PROCESO</div>
        <h2 class="dk-h2">El método científico</h2>
      </div>
      <div class="dm-wrap">
        <svg class="dm-svg" viewBox="0 0 920 620" preserveAspectRatio="none" aria-hidden="true">
          <path id="dm-spine" d="M69 72 L69 548" fill="none" stroke="#38bdf8" stroke-width="7" stroke-linecap="round" stroke-dasharray="700" stroke-dashoffset="700" opacity="0.60"/>
          <path id="dm-return" d="M870 542 C916 542, 916 72, 870 72" fill="none" stroke="#34d399" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 12" opacity="0"/>
          <polygon id="dm-ret-arrow" points="860,72 877,62 877,82" fill="#34d399" opacity="0"/>
        </svg>
        {"".join(m_cards)}
      </div>
    </div>
  </section>

  <!-- SCENE 3: Parece vs Se comprueba (Dark obsidian-amber mood) -->
  <section class="d-scene" id="sc-3" style="z-index:30;background:{DARK_MOODS['compare']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s3-head">
        <div class="dk-kicker" style="color:#fbbf24;border-color:#fbbf24;">04 · CRITERIO</div>
        <h2 class="dk-h2">¿Parece cierto o<br/>se comprobó?</h2>
      </div>
      <div class="dk-stack">
        <div class="dk-card coral" id="s3-left">
          {_svg_bubble_dark()}
          <div class="dk-card-copy">
            <span class="dk-tag" style="color:#ff8a80;">Sin evidencia</span>
            <strong>Parece</strong>
            <span>Una idea sin prueba</span>
          </div>
        </div>
        <div class="dk-conn" id="s3-conn"></div>
        <div class="dk-card mint" id="s3-right">
          {_svg_check_dark()}
          <div class="dk-card-copy">
            <span class="dk-tag" style="color:#34d399;">Con evidencia</span>
            <strong>Se comprueba</strong>
            <span>Una idea puesta a prueba</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- SCENE 4: Curiosidad con dirección (Dark amethyst-nebula mood) -->
  <section class="d-scene" id="sc-4" style="z-index:40;background:{DARK_MOODS['curiosity']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s4-head">
        <div class="dk-kicker" style="color:#c4b5fd;border-color:#c4b5fd;">05 · PARA PENSAR</div>
        <h2 class="dk-h2">Curiosidad con dirección</h2>
      </div>
      <div class="dk-stack">
        <div class="dk-card" id="s4-old" style="padding:26px 32px;">
          {_svg_notebook_dark()}
          <div class="dk-card-copy">
            <span class="dk-tag" style="color:#94a3b8;">No es esto</span>
            <strong style="font-size:44px;">Memorizar pasos</strong>
            <span style="font-size:28px;">Un ritual sin contexto</span>
          </div>
        </div>
        <div class="ds-bubbles">
          <div class="ds-bub">¿Rumor?</div>
          <div class="ds-bub v">¿Suposición?</div>
          <div class="ds-bub">¿Será cierto?</div>
        </div>
        <svg viewBox="0 0 80 72" width="58" height="62" aria-hidden="true">
          <path id="s4-path" d="M40 4 L40 60" fill="none" stroke="#38bdf8" stroke-width="8" stroke-linecap="round" stroke-dasharray="160" stroke-dashoffset="160"/>
          <path id="s4-path-arr" d="M24 44 L40 62 L56 44" fill="none" stroke="#38bdf8" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
        </svg>
        <div class="dk-card blue" id="s4-new" style="padding:32px 34px;">
          {_svg_bulb_compass_dark()}
          <div class="dk-card-copy">
            <span class="dk-tag" style="color:#38bdf8;">Herramienta real</span>
            <strong style="font-size:50px;color:#38bdf8;">Investigar</strong>
            <span style="font-size:30px;">Preguntar, probar y aprender</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- SCENE 5: YouTube -->
  <section class="d-scene" id="sc-5" style="z-index:50;background:{DARK_MOODS['youtube']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div class="dk-kicker" style="color:#ff8a80;border-color:#ff6b5e;">06 · PROFUNDIZA</div>
      <div class="dyt-card" id="s5-card">
        <div id="s5-play" style="transform-origin:center center;">{_svg_youtube_dark()}</div>
        <h2 class="dk-h2" style="font-size:62px;">Sigue explorando</h2>
        <div class="dyt-pill">Módulo completo en YouTube</div>
      </div>
    </div>
  </section>

  <!-- SCENE 6: Exact Production Dark CTA Finale -->
  <section class="cta-scene" id="scene-cta">
    <div class="cta-halo" id="cta-diploma">{_svg_diploma_dark()}</div>
    <h2>Certifícate como JovenSTEM</h2>
    <p>Valida lo que aprendiste hoy con el tutor de IA gratis</p>
    <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
    <div class="ig-tag">Síguenos en Instagram · @jovenesstem</div>
    <div class="cta-align-kicker">Basado y alineado a</div>
    <div class="align-badges">
      <span class="align-chip bluebook">Bluebook · Alberto Yépiz</span>
      <span class="align-chip ngss">NGSS</span>
      <span class="align-chip csta">CSTA</span>
      <span class="align-chip sep">SEP CONOCER</span>
    </div>
    <div class="cta-credit">Creado por yepzhi.com</div>
  </section>

  {bokeh_html}
  {mascots_html}

  <div class="captions-box">{"".join(caption_nodes)}</div>
  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>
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
        "visual_profile": "dark_editorial_hybrid_v1",
        "events": sorted(sfx_events, key=lambda e: float(e.get("t", 0.0))),
    }
    (project_dir / "scene_events.json").write_text(
        json.dumps(events_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out_html
