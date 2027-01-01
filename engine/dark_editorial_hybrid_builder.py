#!/usr/bin/env python3
"""
engine/dark_editorial_hybrid_builder.py — Perfil oficial GOLD STANDARD (`gold_standard_v1` / `dark_editorial_hybrid_v1`).
Arquitectura ganadora JóvenesSTEM® (graphics-heavy 3D intro -> beats editoriales oscuros limpios):
- Esqueleto oscuro de producción: barra superior, HUD `MÓDULO {id} · {Título oficial del catálogo}`,
  anillo segundero animado (dur → 0 s), gradientes oscuros `CINEMA_MOODS`, bokeh orbs, mascotas edge-peek
  `v4-bot`/`v4-profe`, footer con glow cian y cierre CTA oscuro original de producción.
- Kickers temáticos SIN numeración engañosa (la numeración 01–04 se reserva únicamente para los pasos
  reales de un proceso, como el Método Científico).
- Soporte completo para:
  * 0.4 Slot 1 (Brújula -> 4 pasos -> Parece vs Se comprueba -> Curiosidad con dirección -> YouTube -> CTA)
  * 0.4 Slot 2 (Mito del laboratorio 3D -> 4 pasos -> Leyes Científicas -> En la práctica -> YouTube -> CTA)
  * Módulos genéricos (intro 3D si existe o hero -> beats limpios desde VTT -> YouTube -> CTA)
"""
import html
import json
import math
import re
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

_CAT_CACHE: dict[str, str] | None = None


def _short_module_title(mod_id_raw: str, fallback: str = "") -> str:
    """Devuelve el título oficial conciso (antes de ':') desde public/jsweb_catalog.json."""
    global _CAT_CACHE
    if _CAT_CACHE is None:
        _CAT_CACHE = {}
        cat_path = Path(__file__).resolve().parent.parent / "public" / "jsweb_catalog.json"
        if cat_path.exists():
            try:
                raw = json.loads(cat_path.read_text(encoding="utf-8"))
                for m in raw.get("modules", []):
                    mid = str(m.get("id") or "").strip()
                    mt = str(m.get("title") or "").strip()
                    if mid and mt:
                        _CAT_CACHE[mid] = mt
            except Exception:
                pass
    full = _CAT_CACHE.get(str(mod_id_raw).strip(), fallback or "JóvenesSTEM").strip()
    short = full.split(":", 1)[0].strip() if ":" in full else full
    if len(short) > 32:
        cut = short[:31].rsplit(" ", 1)[0]
        short = cut.rstrip(",;:-·") + "…"
    return short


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


# ── Custom dark-mode inline SVGs (cero dependencias externas) ──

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


def _svg_laws_orbit_dark() -> str:
    return """<svg viewBox="0 0 420 230" width="390" height="214" aria-hidden="true">
      <ellipse cx="210" cy="115" rx="180" ry="64" fill="none" stroke="rgba(56,189,248,0.45)" stroke-width="4" stroke-dasharray="10 10" transform="rotate(-12 210 115)"/>
      <ellipse cx="210" cy="115" rx="146" ry="52" fill="none" stroke="rgba(250,204,21,0.55)" stroke-width="4" transform="rotate(14 210 115)"/>
      <circle cx="210" cy="115" r="24" fill="#facc15" opacity="0.92"/>
      <circle cx="352" cy="84" r="11" fill="#38bdf8"/>
      <circle cx="78" cy="138" r="9" fill="#34d399"/>
      <rect x="34" y="18" width="168" height="62" rx="18" fill="rgba(15,23,42,0.88)" stroke="#38bdf8" stroke-width="3"/>
      <text x="118" y="60" text-anchor="middle" fill="#e0f2fe" font-size="34" font-weight="800" font-family="Noto Sans, sans-serif">F = m · a</text>
      <rect x="228" y="148" width="158" height="62" rx="18" fill="rgba(15,23,42,0.88)" stroke="#facc15" stroke-width="3"/>
      <text x="307" y="190" text-anchor="middle" fill="#fef08a" font-size="34" font-weight="800" font-family="Noto Sans, sans-serif">v = d / t</text>
    </svg>"""


def _svg_impact_icon(kind: str, color: str) -> str:
    if kind == "decide":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <circle cx="32" cy="32" r="22" fill="none" stroke="{color}" stroke-width="5"/>
          <polygon points="32,14 40,32 32,27 24,32" fill="#ff6b5e"/>
          <polygon points="32,50 40,32 32,37 24,32" fill="{color}"/>
        </svg>"""
    if kind == "project":
        return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <rect x="12" y="14" width="40" height="36" rx="8" fill="none" stroke="{color}" stroke-width="5"/>
          <line x1="20" y1="26" x2="44" y2="26" stroke="{color}" stroke-width="4.5" stroke-linecap="round"/>
          <line x1="20" y1="38" x2="36" y2="38" stroke="{color}" stroke-width="4.5" stroke-linecap="round" opacity="0.7"/>
        </svg>"""
    return f"""<svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
      <circle cx="32" cy="32" r="22" fill="none" stroke="{color}" stroke-width="5"/>
      <path d="M21 33 L29 41 L44 23" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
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


def _wrap_gold_html(
    project_dir: Path,
    audio_mp3: Path,
    dur: float,
    mod_id_raw: str,
    title_fallback: str,
    scenes_html: str,
    scene_intervals: list[tuple[float, float]],
    t_cta: float,
    extra_tweens: list[str],
    cues: list[tuple[float, float, str]],
    sfx_events: list[dict],
    intro3d_clean: Path | None = None,
    t_split: float = 0.0,
) -> Path:
    mod_id = html.escape(mod_id_raw)
    short_mod_title = html.escape(_short_module_title(mod_id_raw, title_fallback))

    pal = {
        "name": "gold-standard",
        "g1": "#2563eb",
        "g2": "#7c3aed",
        "g3": "#0ea5e9",
        "accent": "#facc15",
        "accent_ink": "#070b14",
        "sub": "#38bdf8",
        "border": "rgba(56,189,248,0.45)",
    }

    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    brand_dir = Path(__file__).resolve().parent / "brand_assets"
    hero_src = brand_dir / "jovenesstem_hero.jpg"
    portrait_src = brand_dir / "alberto_portrait.jpg"
    has_brand_assets = hero_src.exists() and portrait_src.exists()
    if has_brand_assets:
        shutil.copy2(hero_src, project_dir / "jovenesstem_hero.jpg")
        shutil.copy2(portrait_src, project_dir / "alberto_portrait.jpg")

    t_click = round(t_cta + 1.55, 2)
    spark_colors = ["#facc15", "#38bdf8", "#34d399", "#f472b6", "#a78bfa", "#fb923c"]
    spark_nodes, spark_tweens = [], []
    for si in range(12):
        angle = (si * (2.0 * math.pi / 12.0)) - 0.35
        dist = 92 + (si % 3) * 38
        dx = round(math.cos(angle) * dist, 1)
        dy = round(math.sin(angle) * dist, 1)
        sz = 12 + (si % 3) * 4
        col = spark_colors[si % len(spark_colors)]
        spark_nodes.append(
            f'<span class="spark" id="spark-{si}" '
            f'style="width:{sz}px;height:{sz}px;margin-left:{-sz/2:.1f}px;margin-top:{-sz/2:.1f}px;'
            f'background:{col};box-shadow:0 0 18px {col}, 0 0 6px #ffffff;"></span>'
        )
        spark_tweens.append(
            f'tl.fromTo("#spark-{si}", {{ x: 0, y: 0, scale: 0.25, opacity: 0 }}, '
            f'{{ x: {dx}, y: {dy}, scale: 1.25, opacity: 1, duration: 0.28, ease: "power3.out" }}, {t_click:.2f});'
        )
        spark_tweens.append(
            f'tl.to("#spark-{si}", {{ x: {dx * 1.28:.1f}, y: {dy * 1.28 + 14:.1f}, scale: 0.08, opacity: 0, duration: 0.52, ease: "power2.in" }}, {t_click + 0.26:.2f});'
        )

    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
        gsap_script_tag = '<script src="./gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

    # Countdown timer ring (dur -> 0 s)
    total_int = max(1, int(round(dur)))
    timer_nodes, timer_tweens = [], []
    use_intro_overlay = bool(intro3d_clean and intro3d_clean.exists() and intro3d_clean.stat().st_size > 50000 and t_split > 1.0)
    t_intro = round(min(dur, t_split + 0.28), 2) if use_intro_overlay else 0.0
    intro_timer_tweens: list[str] = []
    for sec_left in range(total_int, -1, -1):
        show_t = round(max(0.0, dur - sec_left), 2)
        hide_t = round(min(dur + 0.2, show_t + 1.0), 2)
        timer_nodes.append(f'<span class="timer-num" id="tsec-{sec_left}">{sec_left}</span>')
        timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 1 }}, {show_t:.2f});')
        if sec_left > 0:
            timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 0 }}, {hide_t:.2f});')
        if use_intro_overlay and show_t <= t_intro + 0.05:
            intro_timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 1 }}, {show_t:.2f});')
            if sec_left > 0 and hide_t <= t_intro + 0.25:
                intro_timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 0 }}, {hide_t:.2f});')

    # Bokeh orbs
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

    mascot_intervals = (
        [(max(a, t_split), b) for a, b in scene_intervals if b > t_split]
        if use_intro_overlay
        else scene_intervals
    )
    mascots_html, mascot_tweens = build_v4_mascots_html_and_tweens(pal, dur, mascot_intervals, t_cta)

    # Uniform kinetic captions (50% smaller: 42-52 px, 3-4 words, white + yellow pill #facc15)
    chunks = _chunk_vtt_bold(cues, max_words=4, max_chars=26)
    cap_shadow = "0 3px 0 rgba(4,7,15,0.95), 0 6px 16px rgba(0,0,0,0.92)"
    caption_nodes, caption_tweens = [], []
    intro_caption_nodes, intro_caption_tweens = [], []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(dur, float(ch["end"])))
        words = list(ch["words"])
        joined = " ".join(words)
        fs_px = 68 if len(joined) <= 12 else (60 if len(joined) <= 22 else 54)
        spans = [f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        node_html = f'<div class="caption-text" id="cap-{i}" style="font-size:{fs_px}px;">{" ".join(spans)}</div>'
        caption_nodes.append(node_html)

        ch_tweens: list[str] = []
        fi = min(0.10, (en - st) * 0.24)
        fo = min(0.09, (en - st) * 0.20)
        ch_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 12, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: {fi:.3f}, ease: "power2.out" }}, {st:.3f});'
        )
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            w_dur = span * (max(2, len(w)) / total_chars)
            ch_tweens.append(
                f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "#facc15", color: "#070b14", textShadow: "none", scale: 1.05, y: -2, duration: {min(0.08, w_dur * 0.3):.3f}, ease: "power2.out" }}, {w_cur:.3f});'
            )
            if wi < len(words) - 1:
                ch_tweens.append(
                    f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "rgba(0,0,0,0)", color: "#ffffff", textShadow: "{cap_shadow}", scale: 1.0, y: 0, duration: 0.07 }}, {max(w_cur + 0.06, w_cur + w_dur - 0.02):.3f});'
                )
            w_cur += w_dur
        ch_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -6, duration: {fo:.3f}, ease: "power2.in" }}, {max(st + fi, en - fo):.3f});'
        )
        caption_tweens.extend(ch_tweens)
        if use_intro_overlay and st < t_intro + 0.05:
            intro_caption_nodes.append(node_html)
            intro_caption_tweens.extend(ch_tweens)

    tweens = [
        f'tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);',
        f'tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur}, ease: "none" }}, 0);',
        *bokeh_tweens,
        *timer_tweens,
        *mascot_tweens,
        *extra_tweens,
        # Final Gold 3D Click CTA Finale (matching 0.5_reel1 & 0.5_reel2)
        f'tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.78, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});',
        f'tl.fromTo("#site-stage", {{ rotateY: -16, rotateX: 10, y: 30, scale: 0.86, opacity: 0 }}, {{ rotateY: 7, rotateX: -3, y: 0, scale: 1, opacity: 1, duration: 0.82, ease: "power2.out" }}, {t_cta + 0.10:.2f});',
        f'tl.fromTo("#site-glow", {{ opacity: 0.18, scale: 0.96 }}, {{ opacity: 0.48, scale: 1.02, duration: 0.80, ease: "power2.out" }}, {t_cta + 0.16:.2f});',
        f'tl.fromTo("#click-cursor", {{ x: 340, y: 120, scale: 1.25, rotation: 18, opacity: 0 }}, {{ x: 0, y: 0, scale: 1.0, rotation: 0, opacity: 1, duration: 0.80, ease: "power3.out" }}, {t_cta + 0.65:.2f});',
        f'tl.fromTo("#btn-flash", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 0.55, scale: 1.02, duration: 0.24, ease: "power2.out" }}, {t_click - 0.26:.2f});',
        f'tl.to("#click-cursor", {{ scale: 0.74, y: 7, rotation: -10, duration: 0.09, ease: "power2.in" }}, {t_click:.2f});',
        f'tl.to("#click-cursor", {{ scale: 1.06, y: -2, rotation: 2, duration: 0.28, ease: "back.out(2.2)" }}, {t_click + 0.09:.2f});',
        f'tl.to("#click-cursor", {{ x: 26, y: 18, opacity: 0, duration: 0.45, ease: "power2.in" }}, {t_click + 1.15:.2f});',
        f'tl.to("#site-stage", {{ scale: 0.945, rotateX: 9, rotateY: -7, y: 8, duration: 0.11, ease: "power2.in" }}, {t_click:.2f});',
        f'tl.to("#site-stage", {{ scale: 1.035, rotateX: -4, rotateY: 6, y: -4, duration: 0.58, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.11:.2f});',
        f'tl.to("#site-stage", {{ scale: 1.0, rotateY: -5, rotateX: 2.5, y: 0, duration: 4.3, ease: "sine.inOut" }}, {t_click + 0.75:.2f});',
        f'tl.to("#site-glow", {{ opacity: 0.95, scale: 1.07, duration: 0.16, ease: "power2.out" }}, {t_click:.2f});',
        f'tl.to("#site-glow", {{ opacity: 0.58, scale: 1.02, duration: 1.1, ease: "power2.out" }}, {t_click + 0.22:.2f});',
        f'tl.to("#site-browser", {{ borderColor: "#facc15", duration: 0.14, ease: "power2.out" }}, {t_click:.2f});',
        f'tl.to("#site-browser", {{ borderColor: "#38bdf8", duration: 0.85, ease: "sine.inOut" }}, {t_click + 0.35:.2f});',
        f'tl.to("#btn-flash", {{ opacity: 1, scale: 1.16, duration: 0.12, ease: "power2.out" }}, {t_click:.2f});',
        f'tl.to("#btn-flash", {{ opacity: 0, scale: 1.38, duration: 0.52, ease: "power2.out" }}, {t_click + 0.14:.2f});',
        f'tl.fromTo("#ripple-1", {{ scale: 0.35, opacity: 1 }}, {{ scale: 4.4, opacity: 0, duration: 0.68, ease: "power2.out" }}, {t_click:.2f});',
        f'tl.fromTo("#ripple-2", {{ scale: 0.30, opacity: 0.98 }}, {{ scale: 4.0, opacity: 0, duration: 0.72, ease: "power2.out" }}, {t_click + 0.07:.2f});',
        f'tl.fromTo("#ripple-3", {{ scale: 0.25, opacity: 0.95 }}, {{ scale: 3.6, opacity: 0, duration: 0.74, ease: "power2.out" }}, {t_click + 0.14:.2f});',
        *spark_tweens,
        f'tl.fromTo("#click-toast", {{ y: 4, scale: 0.45, opacity: 0 }}, {{ y: -58, scale: 1.05, opacity: 1, duration: 0.42, ease: "back.out(2.0)" }}, {t_click + 0.06:.2f});',
        f'tl.to("#click-toast", {{ y: -76, scale: 1.0, opacity: 0.96, duration: 1.6, ease: "sine.inOut" }}, {t_click + 0.50:.2f});',
        f'tl.fromTo("#founder-avatar", {{ scale: 0.22, opacity: 0, rotation: -14 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.68, ease: "back.out(1.8)" }}, {t_click + 0.22:.2f});',
        f'tl.fromTo("#cta-pill", {{ scale: 0.82, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.52, ease: "power2.out" }}, {t_cta + 0.55:.2f});',
        f'tl.to("#cta-pill", {{ scale: 1.08, duration: 0.18, ease: "power2.out" }}, {t_click + 0.08:.2f});',
        f'tl.to("#cta-pill", {{ scale: 1.0, duration: 0.42, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.26:.2f});',
        f'tl.fromTo(".align-chip", {{ y: 14, opacity: 0, scale: 0.92 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.44, stagger: 0.10, ease: "power2.out" }}, {t_cta + 0.62:.2f});',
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

  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.10); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #facc15, #38bdf8); }}

  /* Gold Standard v4 HUD: Official Module Title (tighter -10% extra margins, prominent 27px pill) + Countdown Timer Ring */
  .hud-top {{
    position: absolute; top: 252px; left: 54px; right: 54px;
    display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90;
  }}
  .hud-pill {{
    padding: 12px 26px; border-radius: 999px; max-width: 820px;
    background: rgba(7, 11, 20, 0.78);
    border: 2.5px solid rgba(250, 204, 21, 0.85);
    box-shadow: 0 8px 26px rgba(0,0,0,0.55), 0 0 18px rgba(250,204,21,0.22);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .hud-mod {{ color: #facc15; margin-right: 4px; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}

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

  .dk-kicker {{
    display: inline-block; padding: 9px 26px; border-radius: 999px;
    border: 2px solid; background: rgba(7, 11, 20, 0.54);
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

  .dm-wrap {{
    position: relative; width: 920px; margin-top: 28px;
    display: flex; flex-direction: column; gap: 18px; padding-right: 46px;
  }}
  .dm-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; }}
  .dm-step {{
    position: relative; z-index: 2; width: 100%;
    display: flex; align-items: center; gap: 22px; text-align: left;
    background: rgba(8, 15, 30, 0.80); border-radius: 28px; padding: 20px 26px;
    border: 2.5px solid rgba(148,163,184,0.24);
    box-shadow: 0 14px 30px rgba(0,0,0,0.42);
  }}
  .dm-ico {{
    width: 82px; height: 82px; border-radius: 22px; flex-shrink: 0;
    border: 2px solid; display: flex; align-items: center; justify-content: center;
  }}
  .dm-copy {{ flex: 1; display: flex; flex-direction: column; gap: 3px; }}
  .dm-num {{ font-size: 20px; font-weight: 800; letter-spacing: 0.08em; }}
  .dm-copy strong {{ font-size: 42px; font-weight: 900; color: #f8fafc; line-height: 1.12; }}
  .dm-desc {{ font-size: 23px; font-weight: 600; color: #cbd5e1; line-height: 1.24; }}
  .dm-dot {{ width: 24px; height: 24px; border-radius: 999px; border: 4px solid; flex-shrink: 0; }}

  .dk-stack {{ width: 900px; display: flex; flex-direction: column; align-items: center; gap: 18px; margin-top: 28px; }}
  .dk-card {{
    width: 100%; display: flex; align-items: center; gap: 28px; text-align: left;
    background: rgba(9, 16, 32, 0.82); border-radius: 32px; padding: 32px 34px;
    border: 2.5px solid rgba(148,163,184,0.25);
    box-shadow: 0 18px 42px rgba(0,0,0,0.48);
  }}
  .dk-card.coral {{ border-color: rgba(255,107,94,0.52); background: linear-gradient(135deg, rgba(69,20,26,0.68), rgba(10,16,32,0.86)); }}
  .dk-card.mint {{ border-color: rgba(52,211,153,0.68); background: linear-gradient(135deg, rgba(6,78,59,0.58), rgba(9,24,42,0.86)); box-shadow: 0 22px 54px rgba(52,211,153,0.20); }}
  .dk-card.blue {{ border-color: rgba(56,189,248,0.68); background: linear-gradient(135deg, rgba(14,74,110,0.56), rgba(10,18,38,0.88)); box-shadow: 0 22px 54px rgba(56,189,248,0.20); }}
  .dk-card.gold {{ border-color: rgba(250,204,21,0.62); background: linear-gradient(135deg, rgba(92,58,10,0.52), rgba(10,16,32,0.88)); box-shadow: 0 22px 54px rgba(250,204,21,0.16); }}
  .dk-card.col {{ flex-direction: column; align-items: center; text-align: center; padding: 44px 40px; gap: 22px; }}
  .dk-card-copy {{ display: flex; flex-direction: column; gap: 6px; }}
  .dk-tag {{ font-size: 22px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; }}
  .dk-card-copy strong {{ font-size: 50px; font-weight: 900; color: #f8fafc; line-height: 1.1; }}
  .dk-card-copy span:last-child {{ font-size: 29px; font-weight: 600; color: #cbd5e1; line-height: 1.26; }}
  .dk-conn {{ width: 8px; height: 46px; border-radius: 999px; background: linear-gradient(180deg, #ff6b5e, #34d399); transform-origin: center top; }}

  .ds-bubbles {{ width: 900px; height: 74px; display: flex; justify-content: space-around; align-items: center; }}
  .ds-bub {{
    padding: 12px 26px; border-radius: 999px;
    background: rgba(255,107,94,0.16); border: 2px solid rgba(255,107,94,0.46);
    color: #fca5a5; font-size: 26px; font-weight: 700;
  }}
  .ds-bub.v {{ background: rgba(196,181,253,0.16); border-color: rgba(196,181,253,0.46); color: #ddd6fe; }}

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
  .dyt-channel {{
    font-size: 30px; font-weight: 900; color: #ffffff; letter-spacing: 0.02em;
    padding: 10px 28px; border-radius: 999px;
    background: rgba(255,255,255,0.09); border: 1.5px solid rgba(255,255,255,0.28);
  }}

  .cta-scene {{
    position: absolute; inset: 0; z-index: 60; opacity: 0;
    background: {DARK_MOODS["cta"]};
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 310px 46px 430px; text-align: center; perspective: 1300px;
  }}
  .site-stage {{ position: relative; width: 840px; margin-bottom: 22px; transform-style: preserve-3d; }}
  .site-glow {{
    position: absolute; inset: -16px; border-radius: 34px; z-index: 0; pointer-events: none;
    background: linear-gradient(135deg, #38bdf8, #a78bfa, #f472b6, #facc15, #34d399);
    filter: blur(26px); opacity: 0.34; transform: translateZ(-24px);
  }}
  .site-browser {{
    position: relative; z-index: 2; width: 100%; border-radius: 24px; background: #0b1222;
    border: 2.5px solid rgba(56, 189, 248, 0.82);
    box-shadow: 0 34px 78px rgba(0, 0, 0, 0.78), 0 0 46px rgba(56, 189, 248, 0.28);
  }}
  .site-chrome {{
    height: 38px; padding: 0 16px; background: rgba(15, 23, 42, 0.96);
    border-radius: 22px 22px 0 0; border-bottom: 1px solid rgba(148, 163, 184, 0.22);
    display: flex; align-items: center; gap: 8px;
  }}
  .sdot {{ width: 11px; height: 11px; border-radius: 50%; }}
  .surl {{
    margin-left: 10px; padding: 3px 14px; border-radius: 999px;
    background: rgba(7, 11, 20, 0.85); color: #7dd3fc; font-family: monospace; font-size: 16px; font-weight: 700;
  }}
  .site-viewport {{ position: relative; width: 100%; height: 420px; overflow: visible; }}
  .site-img-clip {{ width: 100%; height: 100%; overflow: hidden; border-radius: 0 0 21px 21px; }}
  .site-img {{ width: 100%; height: 420px; object-fit: cover; object-position: center top; display: block; }}
  .click-overlay {{ position: absolute; inset: 0; pointer-events: none; z-index: 8; overflow: visible; }}
  .click-anchor {{ position: absolute; left: 252px; top: 397px; width: 0; height: 0; overflow: visible; }}
  .btn-flash {{
    position: absolute; left: 0; top: 0; width: 196px; height: 50px; border-radius: 16px;
    transform: translate(-50%, -50%) scale(0.92); opacity: 0;
    background: radial-gradient(ellipse at center, rgba(255,255,255,0.92) 0%, rgba(56,189,248,0.68) 46%, rgba(250,204,21,0.34) 76%, transparent 100%);
    box-shadow: 0 0 36px rgba(56,189,248,0.95), 0 0 64px rgba(250,204,21,0.65);
    border: 2.5px solid rgba(255,255,255,0.92);
  }}
  .ripple-ring {{
    position: absolute; left: 0; top: 0; width: 46px; height: 46px; border-radius: 999px;
    margin-left: -23px; margin-top: -23px; opacity: 0; border: 4.5px solid #38bdf8;
    box-shadow: 0 0 22px currentColor;
  }}
  #ripple-1 {{ border-color: #38bdf8; color: #38bdf8; }}
  #ripple-2 {{ border-color: #facc15; color: #facc15; }}
  #ripple-3 {{ border-color: #f472b6; color: #f472b6; }}
  .spark {{ position: absolute; left: 0; top: 0; border-radius: 999px; opacity: 0; }}
  .click-toast {{
    position: absolute; left: 0; top: -24px; transform: translate(-50%, -50%) scale(0.5); opacity: 0;
    white-space: nowrap; padding: 7px 18px; border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8 0%, #a78bfa 50%, #f472b6 100%);
    color: #fff; font-size: 21px; font-weight: 900; border: 2px solid rgba(255,255,255,0.88);
    box-shadow: 0 10px 28px rgba(167,139,250,0.68), 0 0 18px rgba(56,189,248,0.55);
  }}
  .click-cursor {{
    position: absolute; left: -8px; top: -6px; width: 64px; height: 64px; opacity: 0;
    transform-origin: 8px 6px;
    filter: drop-shadow(0 8px 14px rgba(0,0,0,0.72)) drop-shadow(0 0 12px rgba(56,189,248,0.75));
  }}
  .founder-avatar-wrap {{
    position: absolute; right: -22px; bottom: -32px;
    width: 156px; height: 156px; border-radius: 999px; padding: 5px;
    background: linear-gradient(135deg, #facc15 0%, #38bdf8 52%, #f472b6 100%);
    box-shadow: 0 18px 44px rgba(0,0,0,0.82), 0 0 36px rgba(56,189,248,0.48), 0 0 22px rgba(250,204,21,0.45);
    z-index: 12;
  }}
  .founder-avatar-inner {{ width: 100%; height: 100%; border-radius: 999px; overflow: hidden; background: #0f172a; }}
  .founder-avatar {{ width: 100%; height: 100%; object-fit: cover; object-position: 54% 22%; display: block; }}
  .cta-scene h2 {{ font-size: 52px; font-weight: 900; margin-top: 10px; margin-bottom: 8px; letter-spacing: -0.02em; }}
  .cta-scene p {{ font-size: 26px; color: #dbeafe; margin-bottom: 14px; max-width: 760px; }}
  .cta-pill {{
    display: inline-block; background: #facc15; color: #070b14;
    font-size: 39px; font-weight: 900; padding: 16px 46px; border-radius: 22px;
    box-shadow: 0 20px 52px rgba(250,204,21,0.38);
  }}
  .ig-tag {{ margin-top: 12px; font-size: 22px; font-weight: 700; color: #ffffff; }}
  .align-stack {{ margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 8px; max-width: 960px; }}
  .align-row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px; }}
  .align-label {{ font-size: 18px; font-weight: 800; color: #cbd5e1; text-transform: uppercase; letter-spacing: 0.06em; margin-right: 2px; }}
  .align-chip {{ display: inline-flex; padding: 6px 14px; border-radius: 12px; font-size: 19px; font-weight: 800; border: 2px solid; }}
  .align-chip.bluebook {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.ngss {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.csta {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.sep {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .align-chip.w3c {{ background: rgba(244,114,182,0.18); border-color: rgba(244,114,182,0.82); color: #f9a8d4; }}
  .cta-credit {{
    margin-top: 10px; display: inline-block; padding: 7px 22px; border-radius: 999px;
    background: rgba(56,189,248,0.16); border: 1.5px solid rgba(96,239,255,0.72);
    font-size: 23px; font-weight: 800; color: #60efff;
    text-shadow: 0 0 18px rgba(56,189,248,0.85);
  }}

  .v4-bot {{ position: absolute; left: 16px; bottom: 515px; width: 186px; height: 186px; z-index: 75; pointer-events: none; opacity: 0; }}
  .v4-profe {{ position: absolute; right: 12px; bottom: 500px; width: 232px; height: 270px; z-index: 75; pointer-events: none; opacity: 0; }}

  .captions-box {{ position: absolute; left: 48px; right: 48px; bottom: 340px; height: 190px; z-index: 88; pointer-events: none; }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 60px; font-weight: 900; line-height: 1.16;
    letter-spacing: -0.015em; color: #ffffff; opacity: 0;
  }}
  .caption-text .cw {{
    display: inline-block; padding: 2px 10px; border-radius: 12px; margin: 0 2px;
    color: #ffffff; text-shadow: {cap_shadow};
  }}

  .footer-brand {{
    position: absolute; left: 0; right: 0; bottom: 248px; text-align: center;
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

  <!-- Gold Standard HUD: Official Module Title + Countdown Timer Ring -->
  <div class="hud-top">
    <div class="hud-pill"><span class="hud-mod">MÓDULO {mod_id}</span> · {short_mod_title}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.65)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>

  {scenes_html}

  <!-- Final Gold 3D Click CTA Finale (matching 0.5_reel1 & 0.5_reel2) -->
  <section class="cta-scene" id="scene-cta">
    <div class="site-stage" id="site-stage">
      <div class="site-glow" id="site-glow"></div>
      <div class="site-browser" id="site-browser">
        <div class="site-chrome">
          <span class="sdot" style="background:#ff6b5e"></span>
          <span class="sdot" style="background:#facc15"></span>
          <span class="sdot" style="background:#34d399"></span>
          <span class="surl">jovenesstem.com</span>
        </div>
        <div class="site-viewport">
          <div class="site-img-clip">
            <img class="site-img" src="./jovenesstem_hero.jpg" alt="" />
          </div>
        </div>
      </div>
      <div class="click-overlay">
        <div class="click-anchor">
          <div class="btn-flash" id="btn-flash"></div>
          <div class="ripple-ring" id="ripple-1"></div>
          <div class="ripple-ring" id="ripple-2"></div>
          <div class="ripple-ring" id="ripple-3"></div>
          {"".join(spark_nodes)}
          <div class="click-toast" id="click-toast">¡GRATIS! ✨</div>
          <div class="click-cursor" id="click-cursor">
            <svg viewBox="0 0 64 64" width="64" height="64" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="curGrad" x1="8" y1="6" x2="48" y2="54" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="#ffffff"/>
                  <stop offset="65%" stop-color="#e0f2fe"/>
                  <stop offset="100%" stop-color="#bae6fd"/>
                </linearGradient>
              </defs>
              <path d="M8 6L52 29L32 34L24 54L8 6Z" fill="url(#curGrad)" stroke="#0f172a" stroke-width="3.6" stroke-linejoin="round"/>
              <path d="M13 13L38 26.5L27 29.3L22.5 40.5L13 13Z" fill="#ffffff" fill-opacity="0.55"/>
            </svg>
          </div>
        </div>
      </div>
      <div class="founder-avatar-wrap" id="founder-avatar">
        <div class="founder-avatar-inner">
          <img class="founder-avatar" src="./alberto_portrait.jpg" alt="" />
        </div>
      </div>
    </div>
    <h2>Certifícate como JovenSTEM</h2>
    <p>Valida lo que aprendiste hoy con el tutor de IA gratis</p>
    <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
    <div class="ig-tag">Síguenos en Instagram · @jovenesstem</div>
    <div class="align-stack">
      <div class="align-row">
        <span class="align-label">Basado en</span>
        <span class="align-chip bluebook">Bluebook · Alberto Yépiz</span>
      </div>
      <div class="align-row">
        <span class="align-label">Alineado a</span>
        <span class="align-chip ngss">NGSS</span>
        <span class="align-chip csta">CSTA K-12</span>
        <span class="align-chip sep">SEP CONOCER · EC0049</span>
        <span class="align-chip w3c">Open Badges 3.0 · W3C</span>
      </div>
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

    if use_intro_overlay and intro3d_clean is not None:
        intro_ratio = min(1.0, t_intro / max(0.1, dur))
        intro_tweens = [
            f'tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: {intro_ratio:.5f}, duration: {t_intro:.2f}, ease: "none" }}, 0);',
            f'tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {314.16 * intro_ratio:.2f}, duration: {t_intro:.2f}, ease: "none" }}, 0);',
            *intro_timer_tweens,
            *intro_caption_tweens,
        ]
        intro_hud_html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
{gsap_script_tag}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: transparent !important;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px;
    background: transparent !important; overflow: hidden;
  }}
  .hud-scrim-top {{
    position: absolute; top: 0; left: 0; right: 0; height: 390px; pointer-events: none; z-index: 10;
    background: linear-gradient(180deg, rgba(4,7,15,0.74) 0%, rgba(4,7,15,0.28) 58%, transparent 100%);
  }}
  .hud-scrim-bot {{
    position: absolute; bottom: 0; left: 0; right: 0; height: 580px; pointer-events: none; z-index: 10;
    background: linear-gradient(0deg, rgba(4,7,15,0.88) 0%, rgba(4,7,15,0.42) 55%, transparent 100%);
  }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.10); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #facc15, #38bdf8); }}
  .hud-top {{
    position: absolute; top: 252px; left: 54px; right: 54px;
    display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90;
  }}
  .hud-pill {{
    padding: 12px 26px; border-radius: 999px; max-width: 820px;
    background: rgba(7, 11, 20, 0.78);
    border: 2.5px solid rgba(250, 204, 21, 0.85);
    box-shadow: 0 8px 26px rgba(0,0,0,0.55), 0 0 18px rgba(250,204,21,0.22);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .hud-mod {{ color: #facc15; margin-right: 4px; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}
  .captions-box {{ position: absolute; left: 48px; right: 48px; bottom: 208px; height: 150px; z-index: 88; pointer-events: none; }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 46px; font-weight: 900; line-height: 1.18;
    letter-spacing: -0.015em; color: #ffffff; opacity: 0;
  }}
  .caption-text .cw {{
    display: inline-block; padding: 2px 10px; border-radius: 12px; margin: 0 2px;
    color: #ffffff; text-shadow: {cap_shadow};
  }}
  .footer-brand {{
    position: absolute; left: 0; right: 0; bottom: 154px; text-align: center;
    font-size: 25px; font-weight: 700; color: #e2e8f0; letter-spacing: 0.03em;
    text-shadow: 0 4px 16px rgba(0,0,0,0.8); z-index: 82;
  }}
  .footer-yepzhi {{ color: #60efff; font-weight: 800; text-shadow: 0 0 16px rgba(56,189,248,0.85); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{t_intro:.2f}" data-width="1080" data-height="1920">
  <div class="hud-scrim-top"></div>
  <div class="hud-scrim-bot"></div>
  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>
  <div class="hud-top">
    <div class="hud-pill"><span class="hud-mod">MÓDULO {mod_id}</span> · {short_mod_title}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.65)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>
  <div class="captions-box">{"".join(intro_caption_nodes)}</div>
  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + ln for ln in intro_tweens)}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
        (project_dir / "intro_hud.html").write_text(intro_hud_html, encoding="utf-8")
        (project_dir / "intro_meta.json").write_text(
            json.dumps(
                {
                    "intro3d_clean": str(intro3d_clean.resolve()),
                    "t_split": round(float(t_split), 3),
                    "intro_hud_html": "intro_hud.html",
                    "xfade": 0.24,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    events_payload = {
        "duration": dur,
        "visual_profile": "gold_standard_v2",
        "events": sorted(sfx_events, key=lambda e: float(e.get("t", 0.0))),
    }
    (project_dir / "scene_events.json").write_text(
        json.dumps(events_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out_html


def _build_04_slot1(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    cues,
    dur: float,
    intro3d_clean: Path | None = None,
) -> Path:
    mod_id_raw = str(data.get("module_id") or "0.4")
    title_raw = str(data.get("title") or "La brújula para navegar cuando no ves el horizonte").strip()

    t_compass_cue = max(3.0, _find_phrase_time(cues, r"alguien pone una br[uú]jula|br[uú]jula en tu mano", 7.39, snap_to_cue_start_if_within=12))
    t_dir = max(t_compass_cue + 1.2, _find_phrase_time(cues, r"te dice en qu[eé] direcci[oó]n|direcci[oó]n avanzar", 11.4))
    t_method = max(t_compass_cue + 2.5, _find_phrase_time(cues, r"en el mundo del conocimiento|m[eé]todo cient[ií]fico", 14.28, snap_to_cue_start_if_within=20))
    t_dir = min(t_method - 0.6, t_dir)
    t_compare = max(t_method + 4.0, _find_phrase_time(cues, r"que separa lo que solo parece|separa lo que solo parece", 24.10))
    t_curiosity = max(t_compare + 2.0, _find_phrase_time(cues, r"no es un ritual aburrido", 28.63, snap_to_cue_start_if_within=10))
    t_yt = max(t_curiosity + 3.0, _find_phrase_time(cues, r"escucha este m[oó]dulo completo", 38.13, snap_to_cue_start_if_within=10))
    t_cta = max(t_yt + 1.8, min(dur - 2.5, _find_phrase_time(cues, r"valida lo que aprendiste|certif[ií]cate como", 41.18, snap_to_cue_start_if_within=18)))

    t_obs = max(t_method + 0.5, min(t_compare - 1.8, _find_phrase_time(cues, r"\bobservaci[oó]n\b", t_method + 5.8)))
    t_hip = max(t_obs + 0.45, min(t_compare - 1.3, _find_phrase_time(cues, r"\bhip[oó]tesis\b", t_obs + 0.9)))
    t_exp = max(t_hip + 0.45, min(t_compare - 0.85, _find_phrase_time(cues, r"\bexperimentaci[oó]n\b", t_hip + 0.9)))
    t_val = max(t_exp + 0.45, min(t_compare - 0.35, _find_phrase_time(cues, r"\bvalidaci[oó]n\b", t_exp + 1.1)))
    t_cmp_right = max(t_compare + 0.8, min(t_curiosity - 0.5, _find_phrase_time(cues, r"realmente podemos comprobar|podemos comprobar", t_compare + 1.8)))
    t_investigar = max(t_curiosity + 1.6, min(t_yt - 1.2, _find_phrase_time(cues, r"herramienta m[aá]s confiable|rumores y suposiciones", t_curiosity + 2.8)))

    compass_src = Path(__file__).resolve().parent / "assets" / "studio_3d" / mod_id_raw / "hero_01_compass.png"
    if compass_src.exists():
        shutil.copy2(compass_src, project_dir / "hero_compass.png")

    steps = [
        ("obs", "01", "Observación", "Observa", "#38bdf8", "rgba(56,189,248,0.16)", t_obs),
        ("hip", "02", "Hipótesis", "Pregunta", "#fbbf24", "rgba(251,191,36,0.16)", t_hip),
        ("exp", "03", "Experimentación", "Prueba", "#c4b5fd", "rgba(196,181,253,0.16)", t_exp),
        ("val", "04", "Validación", "Valida", "#34d399", "rgba(52,211,153,0.16)", t_val),
    ]
    m_cards, m_tweens = [], []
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

    scenes_html = f"""
  <section class="d-scene" id="sc-1" style="z-index:10;opacity:1;background:{DARK_MOODS['compass']};">
    <div class="d-dots"></div>
    <div class="d-inner" id="sc-1-inner">
      <div id="s1-kicker" class="dk-kicker" style="color:#facc15;border-color:#facc15;">IDEA CLAVE</div>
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

  <section class="d-scene" id="sc-2" style="z-index:20;background:{DARK_MOODS['method']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s2-head">
        <div class="dk-kicker" style="color:#34d399;border-color:#34d399;">EL PROCESO</div>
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

  <section class="d-scene" id="sc-3" style="z-index:30;background:{DARK_MOODS['compare']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s3-head">
        <div class="dk-kicker" style="color:#fbbf24;border-color:#fbbf24;">CRITERIO</div>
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

  <section class="d-scene" id="sc-4" style="z-index:40;background:{DARK_MOODS['curiosity']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s4-head">
        <div class="dk-kicker" style="color:#c4b5fd;border-color:#c4b5fd;">HERRAMIENTA REAL</div>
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

  <section class="d-scene" id="sc-5" style="z-index:50;background:{DARK_MOODS['youtube']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div class="dk-kicker" style="color:#ff8a80;border-color:#ff6b5e;">CLASE COMPLETA</div>
      <div class="dyt-card" id="s5-card">
        <div id="s5-play" style="transform-origin:center center;">{_svg_youtube_dark()}</div>
        <h2 class="dk-h2" style="font-size:62px;">Sigue explorando</h2>
        <div class="dyt-pill">Módulo completo en YouTube</div>
        <div class="dyt-channel">youtube.com/@jovenesstem</div>
      </div>
    </div>
  </section>"""

    use_clean = bool(intro3d_clean and intro3d_clean.exists() and intro3d_clean.stat().st_size > 50000)
    sc2_open_tweens = (
        [
            f'tl.set("#sc-2", {{ opacity: 1, scale: 1 }}, {t_method:.2f});',
            f'tl.fromTo("#s2-head", {{ y: 12, opacity: 1 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power2.out" }}, {t_method:.2f});',
        ]
        if use_clean
        else [
            f'tl.to("#sc-1-inner", {{ scale: 1.12, opacity: 0, duration: 0.52, ease: "power2.in" }}, {t_method - 0.32:.2f});',
            f'tl.fromTo("#sc-2", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.72, ease: "power2.out" }}, {t_method - 0.14:.2f});',
            f'tl.fromTo("#s2-head", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.48, ease: "power2.out" }}, {t_method + 0.10:.2f});',
        ]
    )
    extra_tweens = [
        'tl.set("#sc-1", { opacity: 1 }, 0);',
        f'tl.fromTo("#s1-img", {{ scale: 1.00 }}, {{ scale: 1.09, duration: {t_method:.2f}, ease: "sine.inOut" }}, 0);',
        'tl.fromTo("#s1-kicker", { y: -16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, 0.08);',
        'tl.fromTo("#s1-frame", { y: 28, opacity: 0, scale: 0.95 }, { y: 0, opacity: 1, scale: 1, duration: 0.78, ease: "power2.out" }, 0.12);',
        'tl.fromTo("#s1-h1", { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.65, ease: "power2.out" }, 0.32);',
        'tl.fromTo("#s1-ul", { scaleX: 0 }, { scaleX: 1, duration: 0.65, ease: "power2.out" }, 0.62);',
        'tl.fromTo("#s1-sub1", { y: 14, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, 0.80);',
        'tl.fromTo("#s1-sheen", { x: -960, opacity: 0 }, { x: 960, opacity: 0.38, duration: 1.9, ease: "power2.inOut" }, 0.45);',
        f'tl.to("#s1-sub1", {{ opacity: 0, y: -10, duration: 0.34, ease: "power2.in" }}, {t_compass_cue - 0.12:.2f});',
        f'tl.fromTo("#s1-dir-pill", {{ opacity: 0, y: 18, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_compass_cue + 0.18:.2f});',
        *sc2_open_tweens,
        f'tl.fromTo("#dm-spine", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: {max(0.8, t_obs - t_method + 0.3):.2f}, ease: "power2.out" }}, {t_method + 0.18:.2f});',
        *m_tweens,
        f'tl.fromTo("#dm-return", {{ strokeDashoffset: 920, opacity: 0 }}, {{ strokeDashoffset: 0, opacity: 0.9, duration: 0.75, ease: "power2.out" }}, {t_val + 0.18:.2f});',
        f'tl.to("#dm-ret-arrow", {{ opacity: 0.9, duration: 0.26, ease: "power2.out" }}, {t_val + 0.76:.2f});',
        f'tl.fromTo("#sc-3", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.72, ease: "power2.inOut" }}, {t_compare - 0.16:.2f});',
        f'tl.fromTo("#s3-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_compare + 0.14:.2f});',
        f'tl.fromTo("#s3-left", {{ y: 22, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, ease: "power2.out" }}, {t_compare + 0.24:.2f});',
        f'tl.fromTo("#s3-conn", {{ scaleY: 0, opacity: 0 }}, {{ scaleY: 1, opacity: 1, duration: 0.36, ease: "power2.out" }}, {max(t_compare + 0.65, t_cmp_right - 0.28):.2f});',
        f'tl.fromTo("#s3-right", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_cmp_right:.2f});',
        f'tl.to("#s3-left", {{ opacity: 0.66, duration: 0.42, ease: "power2.out" }}, {t_cmp_right + 0.12:.2f});',
        f'tl.fromTo("#sc-4", {{ opacity: 1, clipPath: "inset(0 0 0 100%)" }}, {{ clipPath: "inset(0 0 0 0%)", duration: 0.72, ease: "power2.inOut" }}, {t_curiosity - 0.16:.2f});',
        f'tl.fromTo("#s4-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_curiosity + 0.12:.2f});',
        f'tl.fromTo("#s4-old", {{ y: 20, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, ease: "power2.out" }}, {t_curiosity + 0.22:.2f});',
        f'tl.fromTo(".ds-bub", {{ scale: 0.86, opacity: 0 }}, {{ scale: 1, opacity: 0.92, duration: 0.42, stagger: 0.10, ease: "power2.out" }}, {t_curiosity + 0.40:.2f});',
        f'tl.to("#s4-old", {{ y: -10, opacity: 0.52, scale: 0.95, duration: 0.46, ease: "power2.out" }}, {t_investigar:.2f});',
        f'tl.to(".ds-bub", {{ opacity: 0.30, scale: 0.90, duration: 0.46, ease: "power2.out" }}, {t_investigar:.2f});',
        f'tl.fromTo("#s4-path", {{ strokeDashoffset: 160 }}, {{ strokeDashoffset: 0, duration: 0.48, ease: "power2.out" }}, {t_investigar + 0.08:.2f});',
        f'tl.to("#s4-path-arr", {{ opacity: 1, duration: 0.22, ease: "power2.out" }}, {t_investigar + 0.42:.2f});',
        f'tl.fromTo("#s4-new", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_investigar + 0.16:.2f});',
        f'tl.fromTo("#sc-5", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.68, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});',
        f'tl.fromTo("#s5-card", {{ y: 26, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_yt + 0.14:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.06, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 0.72:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.0, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 1.37:.2f});',
    ]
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
    intervals = [(0.0, t_method), (t_method, t_compare), (t_compare, t_curiosity), (t_curiosity, t_yt), (t_yt, t_cta)]
    return _wrap_gold_html(
        project_dir, audio_mp3, dur, mod_id_raw, title_raw, scenes_html,
        intervals, t_cta, extra_tweens, cues, sfx_events,
        intro3d_clean=intro3d_clean if use_clean else None,
        t_split=t_method if use_clean else 0.0,
    )


def _build_04_slot2(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    cues,
    dur: float,
    intro3d_clean: Path | None = None,
) -> Path:
    mod_id_raw = str(data.get("module_id") or "0.4")
    title_raw = str(data.get("title") or "No empieza con matraces ni batas blancas").strip()

    use_clean = bool(intro3d_clean and intro3d_clean.exists() and intro3d_clean.stat().st_size > 50000)
    t_split = max(12.2, _find_phrase_time(cues, r"despu[eé]s formulas una hip[oó]tesis", 12.65, snap_to_cue_start_if_within=12))
    t_method = t_split if use_clean else max(3.5, _find_phrase_time(cues, r"arranca con la observaci[oó]n", 6.2, snap_to_cue_start_if_within=12))
    t_obs = t_method if use_clean else max(t_method + 0.2, _find_phrase_time(cues, r"\bobservaci[oó]n\b", t_method + 0.5))
    t_hip = max(t_method + 0.15, _find_phrase_time(cues, r"despu[eé]s formulas una hip[oó]tesis|\bhip[oó]tesis\b", t_method + 0.8))
    t_exp = max(t_hip + 1.2, _find_phrase_time(cues, r"luego llega la experimentaci[oó]n|\bexperimentaci[oó]n\b", t_hip + 5.5))
    t_val = max(t_exp + 1.2, _find_phrase_time(cues, r"cuando esos resultados se validan|\bvalidan\b|repetible", t_exp + 4.8))
    t_laws = max(t_val + 1.5, _find_phrase_time(cues, r"podemos construir leyes|leyes cient[ií]ficas", t_val + 2.8))
    t_impact = max(t_laws + 2.5, _find_phrase_time(cues, r"aprender esta secuencia|cambia tu forma de decidir", t_laws + 6.5, snap_to_cue_start_if_within=12))
    t_yt = max(t_impact + 2.5, _find_phrase_time(cues, r"escucha este m[oó]dulo completo", dur - 10.5, snap_to_cue_start_if_within=10))
    t_cta = max(t_yt + 1.8, min(dur - 2.5, _find_phrase_time(cues, r"valida lo que aprendiste|certif[ií]cate como", dur - 6.8, snap_to_cue_start_if_within=18)))

    steps = [
        ("obs", "01", "Observación", "Observa", "#38bdf8", "rgba(56,189,248,0.16)", "Registra fenómenos con sentidos o instrumentos", t_obs),
        ("hip", "02", "Hipótesis", "Pregunta", "#fbbf24", "rgba(251,191,36,0.16)", "Explicación tentativa y falsable a prueba", t_hip),
        ("exp", "03", "Experimentación", "Prueba", "#c4b5fd", "rgba(196,181,253,0.16)", "Pruebas controladas sin hacer trampa", t_exp),
        ("val", "04", "Validación", "Valida", "#34d399", "rgba(52,211,153,0.16)", "Resultados repetibles con evidencia real", t_val),
    ]
    m_cards, m_tweens = [], []
    for idx, (kind, num, lbl, verb, col, soft_bg, desc, t_hit) in enumerate(steps):
        m_cards.append(f"""
        <div class="dm-step" id="dm-st-{idx}">
          <div class="dm-ico" style="background:{soft_bg};border-color:{col};">{_svg_step_dark(kind, col)}</div>
          <div class="dm-copy">
            <span class="dm-num" style="color:{col};">{num} · {verb.upper()}</span>
            <strong>{html.escape(lbl)}</strong>
            <span class="dm-desc">{html.escape(desc)}</span>
          </div>
          <div class="dm-dot" id="dm-dot-{idx}" style="border-color:{col};background:{soft_bg};"></div>
        </div>""")
        if use_clean and idx == 0:
            m_tweens.extend([
                f'tl.set("#dm-st-0", {{ opacity: 1, y: 0, scale: 1, borderColor: "{col}", boxShadow: "0 14px 36px rgba(0,0,0,0.48), 0 0 24px {soft_bg}" }}, {t_method:.2f});',
                f'tl.set("#dm-dot-0", {{ backgroundColor: "{col}", scale: 1.18 }}, {t_method:.2f});',
            ])
        else:
            m_tweens.extend([
                f'tl.fromTo("#dm-st-{idx}", {{ opacity: 0.34, y: 18, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.44, ease: "power2.out" }}, {t_hit:.2f});',
                f'tl.to("#dm-st-{idx}", {{ borderColor: "{col}", boxShadow: "0 14px 36px rgba(0,0,0,0.48), 0 0 24px {soft_bg}", duration: 0.32, ease: "power2.out" }}, {t_hit:.2f});',
                f'tl.to("#dm-dot-{idx}", {{ backgroundColor: "{col}", scale: 1.18, duration: 0.28, ease: "power2.out" }}, {t_hit:.2f});',
            ])

    impacts = [
        ("decide", "Decidir mejor", "Con datos y criterio claro", "#38bdf8", "rgba(56,189,248,0.16)", t_impact + 0.30),
        ("project", "Diseñar proyectos", "Estructura paso a paso", "#facc15", "rgba(250,204,21,0.16)", t_impact + 1.45),
        ("solve", "Resolver problemas reales", "Sin adivinar resultados", "#34d399", "rgba(52,211,153,0.16)", t_impact + 2.55),
    ]
    imp_html, imp_tw = [], []
    for idx, (ik, it, idesc, col, bg, ti) in enumerate(impacts):
        ti_safe = min(t_yt - 0.8, ti)
        imp_html.append(f"""
        <div class="dk-card" id="imp-{idx}" style="padding:26px 32px;border-color:{col};">
          <div class="dm-ico" style="background:{bg};border-color:{col};">{_svg_impact_icon(ik, col)}</div>
          <div class="dk-card-copy">
            <strong style="font-size:42px;color:{col};">{html.escape(it)}</strong>
            <span style="font-size:27px;">{html.escape(idesc)}</span>
          </div>
        </div>""")
        imp_tw.append(f'tl.fromTo("#imp-{idx}", {{ y: 24, opacity: 0, scale: 0.96 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.48, ease: "power2.out" }}, {ti_safe:.2f});')

    scenes_html = f"""
  <section class="d-scene" id="sc-1" style="z-index:10;opacity:1;background:{DARK_MOODS['compass']};">
    <div class="d-dots"></div>
    <div class="d-inner" id="sc-1-inner">
      <div id="s1-kicker" class="dk-kicker" style="color:#facc15;border-color:#facc15;">MITO DEL LABORATORIO</div>
      <h1 id="s1-h1" class="dk-h1">No empieza con matraces ni batas blancas</h1>
      <div id="s1-ul" class="dk-ul"></div>
      <div class="dk-sub-stack">
        <div id="s1-dir-pill" class="dk-dir-pill" style="opacity:1;">Empieza con observación real ↗</div>
      </div>
    </div>
  </section>

  <section class="d-scene" id="sc-2" style="z-index:20;background:{DARK_MOODS['method']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s2-head">
        <div class="dk-kicker" style="color:#34d399;border-color:#34d399;">EL PROCESO</div>
        <h2 class="dk-h2">El método científico</h2>
      </div>
      <div class="dm-wrap">
        <svg class="dm-svg" viewBox="0 0 920 680" preserveAspectRatio="none" aria-hidden="true">
          <path id="dm-spine" d="M69 78 L69 602" fill="none" stroke="#38bdf8" stroke-width="7" stroke-linecap="round" stroke-dasharray="760" stroke-dashoffset="760" opacity="0.60"/>
          <path id="dm-return" d="M870 596 C916 596, 916 78, 870 78" fill="none" stroke="#34d399" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 12" opacity="0"/>
          <polygon id="dm-ret-arrow" points="860,78 877,68 877,88" fill="#34d399" opacity="0"/>
        </svg>
        {"".join(m_cards)}
      </div>
    </div>
  </section>

  <section class="d-scene" id="sc-3" style="z-index:30;background:{DARK_MOODS['compare']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s3-head">
        <div class="dk-kicker" style="color:#facc15;border-color:#facc15;">LEY CIENTÍFICA</div>
        <h2 class="dk-h2">Leyes Científicas</h2>
      </div>
      <div class="dk-stack">
        <div class="dk-card gold col" id="s3-law">
          {_svg_laws_orbit_dark()}
          <div class="dk-card-copy" style="align-items:center;">
            <strong style="font-size:44px;color:#fde047;">Modelos precisos</strong>
            <span style="font-size:30px;max-width:740px;">Descripciones y enunciados matemáticos de cómo se comporta el universo físico</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="d-scene" id="sc-4" style="z-index:40;background:{DARK_MOODS['curiosity']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div id="s4-head">
        <div class="dk-kicker" style="color:#c4b5fd;border-color:#c4b5fd;">EN LA PRÁCTICA</div>
        <h2 class="dk-h2">Cambia cómo piensas<br/>y creas</h2>
      </div>
      <div class="dk-stack" style="gap:22px;">
        {"".join(imp_html)}
      </div>
    </div>
  </section>

  <section class="d-scene" id="sc-5" style="z-index:50;background:{DARK_MOODS['youtube']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div class="dk-kicker" style="color:#ff8a80;border-color:#ff6b5e;">CLASE COMPLETA</div>
      <div class="dyt-card" id="s5-card">
        <div id="s5-play" style="transform-origin:center center;">{_svg_youtube_dark()}</div>
        <h2 class="dk-h2" style="font-size:62px;">Sigue explorando</h2>
        <div class="dyt-pill">Módulo completo en YouTube</div>
        <div class="dyt-channel">youtube.com/@jovenesstem</div>
      </div>
    </div>
  </section>"""

    sc2_open_tweens = (
        [
            f'tl.set("#sc-2", {{ opacity: 1, scale: 1 }}, {t_method:.2f});',
            f'tl.fromTo("#s2-head", {{ y: 12, opacity: 1 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power2.out" }}, {t_method:.2f});',
        ]
        if use_clean
        else [
            f'tl.to("#sc-1-inner", {{ scale: 1.10, opacity: 0, duration: 0.48, ease: "power2.in" }}, {t_method - 0.30:.2f});',
            f'tl.fromTo("#sc-2", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.68, ease: "power2.out" }}, {t_method - 0.14:.2f});',
            f'tl.fromTo("#s2-head", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_method + 0.08:.2f});',
        ]
    )
    extra_tweens = [
        'tl.set("#sc-1", { opacity: 1 }, 0);',
        'tl.fromTo("#s1-kicker", { y: -16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.52, ease: "power2.out" }, 0.08);',
        'tl.fromTo("#s1-h1", { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.58, ease: "power2.out" }, 0.28);',
        'tl.fromTo("#s1-ul", { scaleX: 0 }, { scaleX: 1, duration: 0.62, ease: "power2.out" }, 0.52);',
        'tl.fromTo("#s1-dir-pill", { y: 14, opacity: 0 }, { y: 0, opacity: 1, duration: 0.48, ease: "power2.out" }, 0.78);',
        *sc2_open_tweens,
        f'tl.fromTo("#dm-spine", {{ strokeDashoffset: 760 }}, {{ strokeDashoffset: 0, duration: {max(1.2, t_val - t_method):.2f}, ease: "power2.out" }}, {t_method + 0.16:.2f});',
        *m_tweens,
        f'tl.fromTo("#dm-return", {{ strokeDashoffset: 920, opacity: 0 }}, {{ strokeDashoffset: 0, opacity: 0.9, duration: 0.75, ease: "power2.out" }}, {t_val + 0.25:.2f});',
        f'tl.to("#dm-ret-arrow", {{ opacity: 0.9, duration: 0.26, ease: "power2.out" }}, {t_val + 0.85:.2f});',
        f'tl.fromTo("#sc-3", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.68, ease: "power2.inOut" }}, {t_laws - 0.16:.2f});',
        f'tl.fromTo("#s3-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_laws + 0.12:.2f});',
        f'tl.fromTo("#s3-law", {{ y: 26, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.54, ease: "power2.out" }}, {t_laws + 0.22:.2f});',
        f'tl.fromTo("#sc-4", {{ opacity: 1, clipPath: "inset(0 0 0 100%)" }}, {{ clipPath: "inset(0 0 0 0%)", duration: 0.68, ease: "power2.inOut" }}, {t_impact - 0.16:.2f});',
        f'tl.fromTo("#s4-head", {{ y: 16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "power2.out" }}, {t_impact + 0.12:.2f});',
        *imp_tw,
        f'tl.fromTo("#sc-5", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.68, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});',
        f'tl.fromTo("#s5-card", {{ y: 26, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "power2.out" }}, {t_yt + 0.14:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.06, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 0.72:.2f});',
        f'tl.to("#s5-play", {{ scale: 1.0, duration: 0.65, ease: "sine.inOut" }}, {t_yt + 1.37:.2f});',
    ]
    sfx_events = [
        {"t": 0.08, "type": "pop", "vol": 0.20},
        {"t": round(max(0.0, t_method - 0.14), 3), "type": "whoosh", "vol": 0.24},
        {"t": round(t_obs, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_hip, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_exp, 3), "type": "tick", "vol": 0.18},
        {"t": round(t_val, 3), "type": "tick", "vol": 0.20},
        {"t": round(max(0.0, t_laws - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(t_laws + 0.24, 3), "type": "pop", "vol": 0.20},
        {"t": round(max(0.0, t_impact - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(min(t_yt - 0.8, t_impact + 0.30), 3), "type": "tick", "vol": 0.16},
        {"t": round(min(t_yt - 0.8, t_impact + 1.45), 3), "type": "tick", "vol": 0.16},
        {"t": round(min(t_yt - 0.8, t_impact + 2.55), 3), "type": "tick", "vol": 0.16},
        {"t": round(max(0.0, t_yt - 0.14), 3), "type": "whoosh", "vol": 0.22},
        {"t": round(max(0.0, t_cta - 0.12), 3), "type": "whoosh", "vol": 0.24},
        {"t": round(t_cta + 0.22, 3), "type": "chime", "vol": 0.30},
    ]
    intervals = [(0.0, t_method), (t_method, t_laws), (t_laws, t_impact), (t_impact, t_yt), (t_yt, t_cta)]
    return _wrap_gold_html(
        project_dir, audio_mp3, dur, mod_id_raw, title_raw, scenes_html,
        intervals, t_cta, extra_tweens, cues, sfx_events,
        intro3d_clean=intro3d_clean if use_clean else None,
        t_split=t_method if use_clean else 0.0,
    )


def _build_generic_gold(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    cues,
    dur: float,
    intro3d_clean: Path | None = None,
) -> Path:
    """Ruta genérica gold_standard_v2 para módulos futuros (kickers temáticos sin números)."""
    mod_id_raw = str(data.get("module_id") or "0.1")
    title_raw = str(data.get("title") or _short_module_title(mod_id_raw)).strip()
    t_yt = max(dur * 0.65, _find_phrase_time(cues, r"escucha este m[oó]dulo completo", dur - 9.5, snap_to_cue_start_if_within=10))
    t_cta = max(t_yt + 1.8, min(dur - 2.5, _find_phrase_time(cues, r"valida lo que aprendiste|certif[ií]cate como", dur - 6.5, snap_to_cue_start_if_within=18)))
    use_clean = bool(intro3d_clean and intro3d_clean.exists() and intro3d_clean.stat().st_size > 50000)
    t_mid = max(12.0, min(15.0, t_yt * 0.40)) if use_clean else max(4.5, t_yt * 0.38)
    pre = [c for c in cues if c[0] < t_yt - 0.1]
    studio_dir = Path(__file__).resolve().parent / "assets" / "studio_3d" / mod_id_raw
    hero_files = sorted(studio_dir.glob("hero_*.png")) if (not use_clean and studio_dir.exists()) else []
    has_hero = bool(hero_files)
    if has_hero:
        shutil.copy2(hero_files[0], project_dir / "hero_intro.png")
    body_txt = " ".join(c[2] for c in pre if c[0] >= t_mid * 0.5)
    body_snippet = re.sub(r"\s+", " ", body_txt).strip()[:160]
    if len(body_txt) > 160:
        body_snippet = body_snippet.rsplit(" ", 1)[0] + "…"

    frame_html = (
        '<div id="s1-frame" class="v4-3d-frame"><img id="s1-img" class="v4-3d-img" src="./hero_intro.png" alt="" /><div id="s1-sheen" class="v4-3d-sheen"></div></div>'
        if has_hero else ""
    )
    scenes_html = f"""
  <section class="d-scene" id="sc-1" style="z-index:10;opacity:1;background:{DARK_MOODS['compass']};">
    <div class="d-dots"></div>
    <div class="d-inner" id="sc-1-inner">
      <div id="s1-kicker" class="dk-kicker" style="color:#facc15;border-color:#facc15;">IDEA CLAVE</div>
      {frame_html}
      <h1 id="s1-h1" class="dk-h1">{html.escape(title_raw)}</h1>
      <div id="s1-ul" class="dk-ul"></div>
    </div>
  </section>
  <section class="d-scene" id="sc-2" style="z-index:20;background:{DARK_MOODS['method']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div class="dk-kicker" style="color:#38bdf8;border-color:#38bdf8;">CONCEPTO CLAVE</div>
      <div class="dk-card blue col" id="s2-card">
        <strong style="font-size:42px;color:#e0f2fe;line-height:1.28;">{html.escape(body_snippet)}</strong>
      </div>
    </div>
  </section>
  <section class="d-scene" id="sc-3" style="z-index:30;background:{DARK_MOODS['youtube']};">
    <div class="d-dots"></div>
    <div class="d-inner">
      <div class="dk-kicker" style="color:#ff8a80;border-color:#ff6b5e;">CLASE COMPLETA</div>
      <div class="dyt-card" id="s3-card">
        <div id="s3-play" style="transform-origin:center center;">{_svg_youtube_dark()}</div>
        <h2 class="dk-h2" style="font-size:62px;">Sigue explorando</h2>
        <div class="dyt-pill">Módulo completo en YouTube</div>
        <div class="dyt-channel">youtube.com/@jovenesstem</div>
      </div>
    </div>
  </section>"""

    extra_tweens = [
        'tl.set("#sc-1", { opacity: 1 }, 0);',
        'tl.fromTo("#s1-kicker", { y: -16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.52, ease: "power2.out" }, 0.08);',
        'tl.fromTo("#s1-h1", { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.62, ease: "power2.out" }, 0.25);',
        'tl.fromTo("#s1-ul", { scaleX: 0 }, { scaleX: 1, duration: 0.62, ease: "power2.out" }, 0.50);',
        f'tl.fromTo("#sc-2", {{ opacity: 1, clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.72, ease: "power2.inOut" }}, {t_mid - 0.14:.2f});',
        f'tl.fromTo("#s2-card", {{ y: 22, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.52, ease: "power2.out" }}, {t_mid + 0.18:.2f});',
        f'tl.fromTo("#sc-3", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.68, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});',
        f'tl.fromTo("#s3-card", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.52, ease: "power2.out" }}, {t_yt + 0.14:.2f});',
    ]
    if has_hero:
        extra_tweens.insert(1, f'tl.fromTo("#s1-img", {{ scale: 1.00 }}, {{ scale: 1.08, duration: {t_mid:.2f}, ease: "sine.inOut" }}, 0);')
    sfx_events = [
        {"t": 0.08, "type": "pop", "vol": 0.20},
        {"t": round(t_mid - 0.12, 3), "type": "whoosh", "vol": 0.22},
        {"t": round(t_yt - 0.12, 3), "type": "whoosh", "vol": 0.22},
        {"t": round(t_cta - 0.12, 3), "type": "whoosh", "vol": 0.24},
        {"t": round(t_cta + 0.22, 3), "type": "chime", "vol": 0.30},
    ]
    intervals = [(0.0, t_mid), (t_mid, t_yt), (t_yt, t_cta)]
    return _wrap_gold_html(
        project_dir, audio_mp3, dur, mod_id_raw, title_raw, scenes_html,
        intervals, t_cta, extra_tweens, cues, sfx_events,
        intro3d_clean=intro3d_clean if use_clean else None,
        t_split=t_mid if use_clean else 0.0,
    )


def build_dark_editorial_hybrid_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 60,
) -> Path:
    """Enrutador principal Gold Standard (`gold_standard_v2` / `gold_standard_v1` / `dark_editorial_hybrid_v1`)."""
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    dur = round(max(8.0, float(total_dur)), 2)
    cues = _parse_vtt_cues(vtt_file)
    mod_id = str(data.get("module_id") or "").strip()
    slot = int(data.get("slot") or 1)
    script_low = str(data.get("script") or "").lower()

    candidate_clean = Path(__file__).resolve().parent / "assets" / "intros" / f"{mod_id}_reel{slot}_intro3d_clean.mp4"
    intro3d_clean = candidate_clean if (candidate_clean.exists() and candidate_clean.stat().st_size > 50000) else None

    if mod_id == "0.4" and (slot == 2 or "no arranca en un laboratorio" in script_low):
        return _build_04_slot2(project_dir, data, audio_mp3, cues, dur, intro3d_clean=intro3d_clean)
    if mod_id == "0.4" and slot == 1:
        return _build_04_slot1(project_dir, data, audio_mp3, cues, dur, intro3d_clean=intro3d_clean)
    return _build_generic_gold(project_dir, data, audio_mp3, cues, dur, intro3d_clean=intro3d_clean)
