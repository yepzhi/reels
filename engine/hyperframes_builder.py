#!/usr/bin/env python3
"""
HyperFrames v0.10.x High-Motion Fluid Builder (v2) — 1080×1920 vertical
Mejoras v2:
  - Paleta dinámica por módulo/reel (4 combinaciones curadas: nunca se ven iguales)
  - Fondo tech-grid con deriva continua + 6 partículas geométricas flotantes + 3 spotlights
  - Visualizador de audio animado (12 barras) en vivo durante todo el video
  - Anillo cronómetro SVG animado (strokeDashoffset suave + segundos discretos)
  - 6 escenas rápidas (~5–6s cada una):
      1. Hook Impact Slam (zoom + subrayado animado)
      2. Ventana browser macOS con barra de carga 0→100% + código
      3. Red/diagrama STEM SVG animado (4 nodos conectados + pulsos)
      4. 3 tarjetas de concepto con spring escalonado + flotación continua
      5. Comparativa ✕/✓ + 3 barras crecientes con rebote
      6. CTA final con botón jovenesstem.com ↗ + @jovenesstem
  - Mascota SVG expresiva (pop-in, float, head tilt, wave, blink)
  - Subtítulos kinéticos cortos (3–4 palabras) con rebote y contorno limpio
  - Pie visual: jovenesstem.com · creado por yepzhi.com (solo visual, nunca hablado)
"""
import hashlib
import html
import json
import re
import shutil
from pathlib import Path

from topic_themes import build_reel_visual_spec, get_chapter_theme
from tts_utils import normalize_subtitle_text
from visual_scene_matcher import _match_all_rules, inline_icon_svg

PALETTES = [
    {"name": "cyber-sky", "g1": "#2563eb", "g2": "#7c3aed", "g3": "#0ea5e9", "accent": "#facc15", "accent_ink": "#090d16", "sub": "#38bdf8", "border": "rgba(56,189,248,0.45)"},
    {"name": "emerald-cyan", "g1": "#059669", "g2": "#0284c7", "g3": "#14b8a6", "accent": "#facc15", "accent_ink": "#090d16", "sub": "#34d399", "border": "rgba(52,211,153,0.45)"},
    {"name": "violet-amber", "g1": "#7c3aed", "g2": "#db2777", "g3": "#4f46e5", "accent": "#fbbf24", "accent_ink": "#090d16", "sub": "#c4b5fd", "border": "rgba(196,181,253,0.45)"},
    {"name": "blue-coral", "g1": "#1d4ed8", "g2": "#0ea5e9", "g3": "#f97316", "accent": "#fde047", "accent_ink": "#090d16", "sub": "#7dd3fc", "border": "rgba(125,211,252,0.45)"},
]


def _pick_palette(mod_id: str, slot: int) -> dict:
    digest = hashlib.md5(f"{mod_id}:{slot}".encode("utf-8")).digest()
    return PALETTES[digest[0] % len(PALETTES)]


_CATALOG_CACHE: dict[str, str] | None = None


def _get_module_title(mod_id: str, fallback: str) -> str:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is None:
        _CATALOG_CACHE = {}
        cat_path = Path(__file__).resolve().parent.parent / "public" / "jsweb_catalog.json"
        if cat_path.exists():
            try:
                raw = json.loads(cat_path.read_text(encoding="utf-8"))
                for m in raw.get("modules", []):
                    mid = str(m.get("id") or "").strip()
                    mt = str(m.get("title") or "").strip()
                    if mid and mt:
                        _CATALOG_CACHE[mid] = mt
            except Exception:
                pass
    return _CATALOG_CACHE.get(str(mod_id).strip(), fallback)


def parse_vtt_chunks(vtt_path: Path, group_size: int = 4) -> list[dict]:
    """Parsea VTT exacto de Edge TTS y divide en bloques cortos de 3–4 palabras."""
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
        s_sec, e_sec = to_sec(m.group(1)), to_sec(m.group(2))
        words = txt.split()
        if len(words) <= group_size:
            entries.append({"start": round(s_sec, 3), "end": round(e_sec, 3), "words": words})
        else:
            dur = max(0.3, e_sec - s_sec)
            groups = [words[i:i + group_size] for i in range(0, len(words), group_size)]
            total_w = len(words)
            cur = s_sec
            for g in groups:
                g_dur = dur * (len(g) / total_w)
                entries.append({"start": round(cur, 3), "end": round(min(e_sec, cur + g_dur), 3), "words": g})
                cur += g_dur
    return entries


def _highlight_words_html(words: list[str]) -> str:
    if not words:
        return ""
    best_i = len(words) - 1
    best_len = 0
    for i, w in enumerate(words):
        clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
        if len(clean) >= best_len and len(clean) >= 4:
            best_len = len(clean)
            best_i = i
    out = []
    for i, w in enumerate(words):
        safe = html.escape(w)
        out.append(f'<span class="hi">{safe}</span>' if i == best_i else safe)
    return " ".join(out)


def build_hyperframes_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 30,
) -> Path:
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    chunks = parse_vtt_chunks(vtt_file, group_size=4)
    dur = round(max(6.0, float(total_dur)), 2)

    mod_id_raw = str(data.get("module_id") or "0.1")
    slot_num = int(data.get("slot") or 1)
    pal = _pick_palette(mod_id_raw, slot_num)

    mod_id = html.escape(mod_id_raw)
    title_raw = str(data.get("title") or "JóvenesSTEM").strip()
    official_title_raw = _get_module_title(mod_id_raw, title_raw)
    title = html.escape(official_title_raw)
    hook_raw = str(data.get("hook") or "").strip()
    subtitle_raw = title_raw if title_raw and title_raw.lower() != official_title_raw.lower() else hook_raw
    hook = html.escape(subtitle_raw)
    script_text = str(data.get("script") or "")

    # Exclude final CTA sentence from concept cards & theme matching (split only on punctuation followed by whitespace so domains like jovenesstem.com never split!)
    raw_sentences = [s.strip().rstrip(".!?") for s in re.split(r"(?<=[.!?])\s+", script_text.strip()) if len(s.strip()) > 14]
    content_sentences = [
        s for s in raw_sentences
        if not re.search(r"(escucha este m[oó]dulo|reg[ií]strate gratis|jovenesstem\.com|sigue tu camino de aprendizaje)", s, re.IGNORECASE)
    ] or raw_sentences

    matched_rules = _match_all_rules(f"{title_raw} {hook_raw} {' '.join(content_sentences)}")
    theme = build_reel_visual_spec(mod_id_raw, slot_num, title_raw, hook_raw, " ".join(content_sentences), matched_rules)
    p1_svg, p2_svg, p3_svg = theme["floating_props_svg"](pal)

    def _pick_sent(idx: int, fallback: str) -> str:
        if not content_sentences:
            return html.escape(fallback[:82])
        s_txt = content_sentences[min(idx, len(content_sentences) - 1)]
        return html.escape(s_txt[:88] + ("…" if len(s_txt) > 88 else ""))

    card1 = _pick_sent(0, title_raw)
    card2 = _pick_sent(max(1, len(content_sentences) // 2), "Descubre cómo funciona paso a paso.")
    card3 = _pick_sent(len(content_sentences) - 1, "La ciencia real explicada de forma clara.")

    n1_pk, n1_nm, n1_lbl = theme["nodes"][0]
    n2_pk, n2_nm, n2_lbl = theme["nodes"][1]
    n3_pk, n3_nm, n3_lbl = theme["nodes"][2]
    n4_pk, n4_nm, n4_lbl = theme["nodes"][3]
    cmp_no, cmp_yes = theme["compare"]
    bar1_lbl, bar2_lbl, bar3_lbl = theme["bars"]

    # Crisp full-color Iconify vector illustrations matched to this reel's exact words
    hook_ico_svg, _ = inline_icon_svg(f"{title_raw} {hook}", size=132, fallback=("flat-color-icons", "idea"))
    n1_svg, _ = inline_icon_svg(n1_lbl, size=56, force=(n1_pk, n1_nm))
    n2_svg, _ = inline_icon_svg(n2_lbl, size=56, force=(n2_pk, n2_nm))
    n3_svg, _ = inline_icon_svg(n3_lbl, size=56, force=(n3_pk, n3_nm))
    n4_svg, _ = inline_icon_svg(n4_lbl, size=56, force=(n4_pk, n4_nm))

    # Dynamic card labels derived directly from each sentence's matched topic
    def _card_label(idx: int, sent_txt: str, fb: str) -> str:
        hits = _match_all_rules(sent_txt)
        if hits:
            short = re.split(r"\s+y\s+|\s*·\s*", hits[0][2])[0].strip()
            return f"0{idx} · {short[:20]}"
        return fb

    cl1 = _card_label(1, html.unescape(card1), theme["card_labels"][0])
    cl2 = _card_label(2, html.unescape(card2), theme["card_labels"][1])
    cl3 = _card_label(3, html.unescape(card3), theme["card_labels"][2])

    used_card_icos: set[tuple[str, str]] = set()
    c1_svg, k_c1 = inline_icon_svg(card1, size=54, fallback=("flat-color-icons", "idea"), avoid=used_card_icos); used_card_icos.add(k_c1)
    c2_svg, k_c2 = inline_icon_svg(card2, size=54, fallback=("noto", "microscope"), avoid=used_card_icos); used_card_icos.add(k_c2)
    c3_svg, _ = inline_icon_svg(card3, size=54, fallback=("noto", "rocket"), avoid=used_card_icos)
    cta_diploma_svg, _ = inline_icon_svg("diploma", size=96, force=("flat-color-icons", "diploma-2"))

    # 6 fast-paced scene boundaries
    t1 = round(dur * 0.15, 2)
    t2 = round(dur * 0.31, 2)
    t3 = round(dur * 0.49, 2)
    t4 = round(dur * 0.67, 2)
    t5 = round(dur * 0.85, 2)

    hero_html, hero_tweens = theme["hero_svg"](pal, mod_id_raw, title_raw, t1, card_summary=content_sentences[0][:82] if content_sentences else title_raw)

    # Copy audio into project dir
    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    # Pre-render punchy kinetic caption chunks
    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.14, min(dur, float(ch["end"])))
        caption_nodes.append(f'<div class="caption-text" id="cap-{i}">{_highlight_words_html(ch["words"])}</div>')
        fi = min(0.08, (en - st) * 0.28)
        fo = min(0.07, (en - st) * 0.22)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 22, scale: 0.88 }}, '
            f'{{ opacity: 1, y: 0, scale: 1.0, duration: {fi:.3f}, ease: "back.out(1.9)" }}, {st:.3f});'
        )
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -12, scale: 0.96, duration: {fo:.3f} }}, {max(st + fi, en - fo):.3f});'
        )

    # Pre-render discrete countdown seconds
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

    # Expressive mascot motion (pop-in, float, tilt, enthusiastic wave, blink)
    mascot_tweens = [
        'tl.fromTo("#mascot", { y: 120, opacity: 0, scale: 0.8 }, { y: 0, opacity: 1, scale: 1, duration: 0.65, ease: "back.out(1.7)" }, 0.1);'
    ]
    s = 0.8
    idx_wave = 0
    while s + 1.8 <= dur:
        tilt = -4 if idx_wave % 2 == 0 else 4
        mascot_tweens.append(f'tl.to("#mascot", {{ y: -18, rotation: {tilt}, duration: 0.9, ease: "sine.inOut" }}, {s:.2f});')
        mascot_tweens.append(f'tl.to("#mascot", {{ y: 0, rotation: 0, duration: 0.9, ease: "sine.inOut" }}, {s + 0.9:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: -22, duration: 0.45, ease: "sine.inOut" }}, {s:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: 8, duration: 0.45, ease: "sine.inOut" }}, {s + 0.45:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: -12, duration: 0.45, ease: "sine.inOut" }}, {s + 0.9:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: 0, duration: 0.45, ease: "sine.inOut" }}, {s + 1.35:.2f});')
        s += 1.8
        idx_wave += 1

    b = 2.6
    while b + 0.2 < dur:
        mascot_tweens.append(f'tl.to("#mascot-eyes", {{ scaleY: 0.08, duration: 0.07 }}, {b:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-eyes", {{ scaleY: 1, duration: 0.09 }}, {b + 0.07:.2f});')
        b += 3.5

    # 2nd monito: Bot Tutor IA (bottom-left above waveform)
    bot_tweens = [
        'tl.fromTo("#bot-mascot", { y: 90, opacity: 0, scale: 0.72 }, { y: 0, opacity: 1, scale: 1, duration: 0.65, ease: "back.out(1.7)" }, 0.35);'
    ]
    bs = 1.0
    b_idx = 0
    while bs + 2.0 <= dur:
        btilt = 5 if b_idx % 2 == 0 else -5
        bot_tweens.append(f'tl.to("#bot-mascot", {{ y: -14, rotation: {btilt}, duration: 1.0, ease: "sine.inOut" }}, {bs:.2f});')
        bot_tweens.append(f'tl.to("#bot-mascot", {{ y: 0, rotation: 0, duration: 1.0, ease: "sine.inOut" }}, {bs + 1.0:.2f});')
        bot_tweens.append(f'tl.to("#bot-arm", {{ rotation: 24, duration: 0.5, ease: "sine.inOut" }}, {bs:.2f});')
        bot_tweens.append(f'tl.to("#bot-arm", {{ rotation: -8, duration: 0.5, ease: "sine.inOut" }}, {bs + 0.5:.2f});')
        bot_tweens.append(f'tl.to("#bot-arm", {{ rotation: 16, duration: 0.5, ease: "sine.inOut" }}, {bs + 1.0:.2f});')
        bot_tweens.append(f'tl.to("#bot-arm", {{ rotation: 0, duration: 0.5, ease: "sine.inOut" }}, {bs + 1.5:.2f});')
        bot_tweens.append(f'tl.to("#bot-beacon", {{ scale: 1.38, opacity: 1, duration: 0.5, ease: "sine.inOut" }}, {bs:.2f});')
        bot_tweens.append(f'tl.to("#bot-beacon", {{ scale: 0.9, opacity: 0.55, duration: 0.5, ease: "sine.inOut" }}, {bs + 0.5:.2f});')
        bs += 2.0
        b_idx += 1
    bb = 3.2
    while bb + 0.2 < dur:
        bot_tweens.append(f'tl.to("#bot-eyes", {{ scaleY: 0.1, duration: 0.07 }}, {bb:.2f});')
        bot_tweens.append(f'tl.to("#bot-eyes", {{ scaleY: 1, duration: 0.09 }}, {bb + 0.07:.2f});')
        bb += 4.2

    # 3 floating STEM SVG props (atom, code badge, rocket)
    prop_tweens = [
        f'tl.fromTo("#rprop-atom", {{ rotation: 0 }}, {{ rotation: 360, duration: {dur}, ease: "none" }}, 0);',
    ]
    pt = 0.0
    pstep = 0
    while pt + 3.0 <= dur + 0.5:
        if pstep % 2 == 0:
            prop_tweens.append(f'tl.to("#rprop-atom", {{ y: -18, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
            prop_tweens.append(f'tl.to("#rprop-code", {{ y: -16, rotation: -8, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
            prop_tweens.append(f'tl.to("#rprop-rocket", {{ y: -24, x: 10, rotation: 8, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
        else:
            prop_tweens.append(f'tl.to("#rprop-atom", {{ y: 0, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
            prop_tweens.append(f'tl.to("#rprop-code", {{ y: 0, rotation: 6, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
            prop_tweens.append(f'tl.to("#rprop-rocket", {{ y: 0, x: 0, rotation: -6, duration: 3.0, ease: "sine.inOut" }}, {pt:.2f});')
        pt += 3.0
        pstep += 1

    # Floating ambient particles (6 geometric orbs)
    particle_defs = [
        (110, 420, 18, pal["accent"], 0.45),
        (940, 380, 14, pal["sub"], 0.55),
        (180, 1180, 22, pal["g2"], 0.42),
        (880, 1120, 16, pal["accent"], 0.48),
        (520, 290, 10, "#ffffff", 0.38),
        (260, 740, 12, pal["sub"], 0.42),
    ]
    particle_nodes = []
    particle_tweens = []
    for pi, (px, py, pr, pcol, pop) in enumerate(particle_defs):
        particle_nodes.append(
            f'<div class="orb" id="orb-{pi}" style="left:{px}px;top:{py}px;width:{pr*2}px;height:{pr*2}px;background:{pcol};opacity:{pop};"></div>'
        )
        dx = 55 if pi % 2 == 0 else -55
        dy = -90 if pi % 3 == 0 else -65
        t_cur = 0.0
        step = 0
        seg = 3.2
        while t_cur + seg <= dur + 0.5:
            if step % 2 == 0:
                particle_tweens.append(f'tl.to("#orb-{pi}", {{ x: {dx}, y: {dy}, scale: 1.28, duration: {seg}, ease: "sine.inOut" }}, {t_cur:.2f});')
            else:
                particle_tweens.append(f'tl.to("#orb-{pi}", {{ x: 0, y: 0, scale: 0.85, duration: {seg}, ease: "sine.inOut" }}, {t_cur:.2f});')
            t_cur += seg
            step += 1

    # Animated 12-bar audio waveform visualizer near bottom-left
    wave_nodes = []
    wave_tweens = []
    for wi in range(12):
        wave_nodes.append(f'<span class="wbar" id="wbar-{wi}"></span>')
        t_cur = 0.0
        step = 0
        period = 0.32 + (wi % 4) * 0.05
        while t_cur + period <= dur:
            h_scale = 0.3 + ((wi * 7 + step * 11) % 10) * 0.09
            wave_tweens.append(f'tl.to("#wbar-{wi}", {{ scaleY: {h_scale:.2f}, duration: {period:.2f}, ease: "sine.inOut" }}, {t_cur:.2f});')
            t_cur += period
            step += 1

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #070b14;
    font-family: "Inter", "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px;
    background: #070b14; overflow: hidden;
  }}
  /* Continuously drifting tech grid */
  #grid-layer {{
    position: absolute; left: -64px; right: -64px; top: -64px; height: 2240px;
    background-image:
      linear-gradient(rgba(148,163,184,0.10) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.10) 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
  }}
  .glow {{
    position: absolute; border-radius: 9999px; filter: blur(115px);
    opacity: 0.48; pointer-events: none;
  }}
  .glow-1 {{ width: 740px; height: 740px; left: -160px; top: 80px; background: {pal["g1"]}; }}
  .glow-2 {{ width: 680px; height: 680px; right: -160px; top: 720px; background: {pal["g2"]}; }}
  .glow-3 {{ width: 580px; height: 580px; left: 160px; bottom: 140px; background: {pal["g3"]}; opacity: 0.34; }}
  .orb {{
    position: absolute; border-radius: 9999px; pointer-events: none; z-index: 4;
    box-shadow: 0 0 28px rgba(255,255,255,0.28);
  }}

  /* Top progress bar */
  .top-bar {{
    position: absolute; top: 0; left: 0; width: 1080px; height: 13px;
    background: rgba(255,255,255,0.1); z-index: 30;
  }}
  .top-bar-fill {{
    height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0);
    background: linear-gradient(90deg, {pal["accent"]}, {pal["sub"]});
  }}

  /* Header (moved down into vertical safe zone) */
  .header {{
    position: absolute; top: 230px; left: 60px; right: 60px;
    display: flex; align-items: center; justify-content: space-between; z-index: 20;
  }}
  .pill {{
    background: {pal["accent"]}; color: {pal["accent_ink"]};
    font-weight: 900; font-size: 27px; letter-spacing: 0.06em;
    padding: 13px 26px; border-radius: 16px;
    box-shadow: 0 14px 36px rgba(250,204,21,0.34);
  }}
  .timer-wrap {{
    position: relative; width: 104px; height: 104px;
    display: flex; align-items: center; justify-content: center;
  }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 80px; height: 60px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 2px; font-size: 34px; font-weight: 800; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 16px; color: #94a3b8; font-weight: 600; }}

  /* Headline */
  .headline {{
    position: absolute; top: 356px; left: 60px; right: 60px;
    text-align: center; z-index: 15;
  }}
  .headline h1 {{
    font-size: 52px; font-weight: 900; line-height: 1.08; letter-spacing: -0.025em;
    text-shadow: 0 10px 30px rgba(0,0,0,0.5);
  }}
  .headline .sub {{
    margin-top: 10px; padding: 0 36px; font-size: 25px; color: {pal["sub"]}; font-style: italic; font-weight: 600; line-height: 1.28;
  }}

  /* Stage for 6 kinetic scenes (compact vertical safe zone) */
  .stage {{
    position: absolute; top: 530px; left: 60px; right: 60px; height: 690px; z-index: 12;
  }}
  .scene {{
    position: absolute; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    opacity: 0;
  }}

  /* Scene 1: Hook Impact Slam */
  .impact-card {{
    width: 900px; text-align: center; padding: 62px 44px; border-radius: 34px;
    background: rgba(15, 23, 42, 0.88);
    border: 2px solid {pal["border"]};
    box-shadow: 0 34px 86px rgba(0,0,0,0.55);
  }}
  .impact-tag {{
    display: inline-block; font-size: 26px; font-weight: 900; letter-spacing: 0.08em;
    color: {pal["accent"]}; margin-bottom: 20px; text-transform: uppercase;
  }}
  .impact-ico {{
    width: 158px; height: 158px; margin: 0 auto 22px;
    border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(250,204,21,0.22), rgba(56,189,248,0.10));
    border: 2px solid {pal["border"]};
    box-shadow: 0 18px 46px rgba(0,0,0,0.45);
  }}
  .cta-diploma {{
    width: 96px; height: 96px; margin: 0 auto 10px;
    border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(250,204,21,0.28), rgba(56,189,248,0.08));
    border: 2px solid {pal["accent"]};
    box-shadow: 0 16px 38px rgba(250,204,21,0.25);
  }}
  .impact-card h2 {{ font-size: 52px; font-weight: 900; line-height: 1.15; margin-bottom: 24px; }}
  .impact-line {{
    height: 10px; width: 420px; margin: 0 auto; border-radius: 999px;
    background: linear-gradient(90deg, {pal["accent"]}, {pal["sub"]});
    transform-origin: left center; transform: scaleX(0);
  }}

  /* Chapter-themed Hero Visual Card (Scene 2) */
  .hero-card {{
    width: 920px; border-radius: 30px; padding: 28px 30px 30px;
    background: rgba(15, 23, 42, 0.90);
    border: 2px solid {pal["border"]};
    box-shadow: 0 36px 90px rgba(0,0,0,0.58);
    text-align: center;
  }}
  .hero-tag {{
    font-size: 26px; font-weight: 900; letter-spacing: 0.06em;
    color: {pal["accent"]}; margin-bottom: 12px;
  }}
  .hero-caption {{
    margin-top: 14px; font-size: 26px; font-weight: 700; color: #e2e8f0; line-height: 1.28;
  }}

  /* Scene 2: macOS Browser Window + Loading Bar */
  .browser {{
    width: 920px; border-radius: 28px; overflow: hidden;
    background: #ffffff; color: #0f172a;
    box-shadow: 0 36px 90px rgba(0,0,0,0.58), 0 0 0 2px rgba(255,255,255,0.18);
  }}
  .browser-top {{
    height: 76px; background: #e2e8f0; padding: 0 26px;
    display: flex; align-items: center; gap: 14px;
  }}
  .dot {{ width: 18px; height: 18px; border-radius: 50%; }}
  .dot.r {{ background: #ef4444; }} .dot.y {{ background: #facc15; }} .dot.g {{ background: #22c55e; }}
  .url-bar {{
    margin-left: 14px; flex: 1; background: #fff; border-radius: 12px;
    padding: 11px 20px; font-family: monospace; font-size: 24px; color: #334155;
  }}
  .load-strip {{ height: 7px; background: #cbd5e1; width: 100%; }}
  .load-fill {{
    height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0);
    background: linear-gradient(90deg, {pal["g1"]}, {pal["sub"]});
  }}
  .browser-body {{ padding: 44px; background: linear-gradient(135deg, #f8fafc, #e0f2fe); }}
  .step-bubble {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 66px; height: 66px; border-radius: 50%;
    background: {pal["accent"]}; color: #0f172a; font-weight: 900; font-size: 34px;
    margin-bottom: 22px; box-shadow: 0 10px 24px rgba(250,204,21,0.42);
  }}
  .browser-body h2 {{ font-size: 39px; line-height: 1.24; color: #0f172a; margin-bottom: 22px; }}
  .code-chip {{
    display: inline-block; background: #0f172a; color: {pal["sub"]};
    font-family: monospace; font-size: 25px; padding: 14px 22px; border-radius: 14px;
  }}

  /* Scene 3: Animated STEM Network Diagram */
  .net-panel {{
    width: 920px; height: 585px; position: relative;
    background: rgba(15,23,42,0.88); border: 2px solid {pal["border"]};
    border-radius: 30px; box-shadow: 0 30px 75px rgba(0,0,0,0.55);
  }}
  .net-title {{
    position: absolute; top: 26px; left: 0; right: 0; text-align: center;
    font-size: 30px; font-weight: 800; color: {pal["accent"]}; letter-spacing: 0.04em;
  }}
  .net-node {{
    position: absolute; width: 220px; height: 140px; border-radius: 24px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
    font-weight: 800; font-size: 26px;
    background: linear-gradient(145deg, rgba(30,41,59,0.96), rgba(15,23,42,0.96));
    border: 2px solid {pal["sub"]};
    box-shadow: 0 20px 44px rgba(0,0,0,0.45);
    opacity: 0;
  }}
  .net-node span.ico {{ font-size: 40px; }}
  .net-link {{
    position: absolute; height: 8px; border-radius: 999px;
    background: linear-gradient(90deg, {pal["accent"]}, {pal["sub"]});
    transform-origin: left center; transform: scaleX(0);
  }}
  .net-link-v {{
    position: absolute; width: 8px; border-radius: 999px;
    background: linear-gradient(180deg, {pal["accent"]}, {pal["sub"]});
    transform-origin: top center; transform: scaleY(0);
  }}

  /* Scene 4: 3 Staggered Kinetic Cards */
  .cards-stack {{ width: 920px; display: flex; flex-direction: column; gap: 22px; }}
  .concept-card {{
    background: rgba(15, 23, 42, 0.92);
    border: 2px solid {pal["border"]};
    border-radius: 26px; padding: 28px 32px;
    display: flex; align-items: center; gap: 24px;
    box-shadow: 0 24px 54px rgba(0,0,0,0.48);
  }}
  .concept-icon {{
    width: 82px; height: 82px; border-radius: 20px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center; font-size: 42px;
    background: rgba(30, 41, 59, 0.92);
    border: 2px solid {pal["border"]};
    box-shadow: 0 10px 24px rgba(0,0,0,0.35);
  }}
  .concept-card h3 {{ font-size: 30px; color: {pal["accent"]}; margin-bottom: 6px; }}
  .concept-card p {{ font-size: 26px; color: #e2e8f0; line-height: 1.3; }}

  /* Scene 5: Comparison & Rising Bars */
  .chart-panel {{
    width: 920px; background: rgba(15, 23, 42, 0.92);
    border: 2px solid {pal["border"]};
    border-radius: 28px; padding: 40px;
    box-shadow: 0 30px 70px rgba(0,0,0,0.52);
  }}
  .compare-row {{ display: flex; justify-content: space-between; gap: 20px; margin-bottom: 34px; }}
  .badge-no, .badge-yes {{
    flex: 1; text-align: center; padding: 18px; border-radius: 16px;
    font-size: 28px; font-weight: 800;
  }}
  .badge-no {{ background: rgba(239,68,68,0.22); border: 2px solid #ef4444; color: #fca5a5; }}
  .badge-yes {{ background: rgba(34,197,94,0.22); border: 2px solid #22c55e; color: #86efac; }}
  .bars {{
    display: flex; align-items: flex-end; justify-content: space-around;
    height: 280px; padding-top: 24px; border-bottom: 2px solid rgba(148,163,184,0.28);
  }}
  .bar-col {{ display: flex; flex-direction: column; align-items: center; gap: 14px; width: 170px; }}
  .bar {{ width: 112px; height: 0px; border-radius: 18px 18px 4px 4px; background: linear-gradient(180deg, #38bdf8, #6366f1); }}
  .bar.gold {{ background: linear-gradient(180deg, #facc15, #f59e0b); }}
  .bar.green {{ background: linear-gradient(180deg, #34d399, #059669); }}
  .bar-lbl {{ font-size: 24px; font-weight: 700; color: #cbd5e1; }}

  /* Scene 6: CTA Finale */
  .cta-box {{
    width: 900px; text-align: center; padding: 32px 34px; border-radius: 34px;
    background: linear-gradient(145deg, rgba(14,165,233,0.25), rgba(99,102,241,0.32));
    border: 2px solid {pal["sub"]};
    box-shadow: 0 36px 90px rgba(14,165,233,0.28);
  }}
  .cta-box h2 {{ font-size: 50px; font-weight: 900; margin-bottom: 12px; }}
  .cta-box p {{ font-size: 27px; color: #cbd5e1; margin-bottom: 22px; line-height: 1.3; }}
  .cta-pill {{
    display: inline-block; background: {pal["accent"]}; color: {pal["accent_ink"]};
    font-size: 34px; font-weight: 900; padding: 17px 40px; border-radius: 20px;
    box-shadow: 0 18px 40px rgba(250,204,21,0.35);
  }}
  .ig-tag {{
    margin-top: 16px; font-size: 25px; font-weight: 700; color: #ffffff;
  }}
  .cta-align-wrap {{
    margin-top: 18px; display: flex; flex-direction: column; align-items: center; gap: 10px;
  }}
  .cta-align-kicker {{
    font-size: 18px; font-weight: 800; letter-spacing: 0.14em;
    color: #94a3b8; text-transform: uppercase;
  }}
  .align-badges {{
    display: flex; flex-wrap: wrap; justify-content: center; gap: 12px;
  }}
  .align-chip {{
    display: inline-flex; align-items: center; padding: 10px 20px; border-radius: 14px;
    font-size: 24px; font-weight: 800; letter-spacing: 0.02em;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.38);
  }}
  .align-chip.bluebook {{
    background: linear-gradient(135deg, rgba(250,204,21,0.20), rgba(245,158,11,0.08));
    border: 2px solid rgba(250,204,21,0.78); color: #fde047;
  }}
  .align-chip.ngss {{
    background: linear-gradient(135deg, rgba(56,189,248,0.22), rgba(14,165,233,0.08));
    border: 2px solid rgba(56,189,248,0.78); color: #7dd3fc;
  }}
  .align-chip.csta {{
    background: linear-gradient(135deg, rgba(167,139,250,0.22), rgba(124,58,237,0.08));
    border: 2px solid rgba(167,139,250,0.78); color: #d8b4fe;
  }}
  .align-chip.sep {{
    background: linear-gradient(135deg, rgba(52,211,153,0.22), rgba(16,185,129,0.08));
    border: 2px solid rgba(52,211,153,0.78); color: #6ee7b7;
  }}
  .cta-credit {{
    margin-top: 16px; display: inline-block; padding: 8px 24px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.14);
    border: 1.5px solid rgba(96, 239, 255, 0.7);
    font-size: 27px; font-weight: 800; letter-spacing: 0.04em;
    color: #60efff;
    text-shadow: 0 0 18px rgba(56, 189, 248, 0.85), 0 2px 10px rgba(0,0,0,0.75);
    box-shadow: 0 0 24px rgba(56, 189, 248, 0.28);
  }}

  /* Mascot 1: Profe STEM (Right, raised into safe zone) */
  .mascot {{
    position: absolute; right: 26px; bottom: 235px; width: 265px; height: 298px;
    z-index: 25; pointer-events: none; opacity: 0;
  }}
  #mascot-arm {{ transform-origin: 58px 232px; }}
  #mascot-eyes {{ transform-origin: 130px 142px; }}

  /* Mascot 2: Bot Tutor IA (Left, raised above waveform in safe zone) */
  .bot-mascot {{
    position: absolute; left: 40px; bottom: 355px; width: 155px; height: 178px;
    z-index: 25; pointer-events: none; opacity: 0; transform-origin: 78px 142px;
  }}
  #bot-arm {{ transform-origin: 184px 190px; }}
  #bot-beacon {{ transform-origin: 120px 30px; }}
  #bot-eyes {{ transform-origin: 120px 128px; }}

  /* Floating background SVG STEM props */
  .rprop {{
    position: absolute; z-index: 5; pointer-events: none;
    filter: drop-shadow(0 12px 24px rgba(0,0,0,0.45));
  }}
  #rprop-atom {{ left: 26px; top: 506px; width: 72px; height: 72px; }}
  #rprop-atom svg {{ width: 72px; height: 72px; }}
  #rprop-code {{ right: 26px; top: 510px; width: 86px; height: 54px; }}
  #rprop-code svg {{ width: 86px; height: 54px; }}
  #rprop-rocket {{ left: 54px; top: 1210px; width: 82px; height: 98px; }}

  /* Waveform visualizer */
  .wave-wrap {{
    position: absolute; left: 60px; bottom: 292px; height: 54px;
    display: flex; align-items: flex-end; gap: 10px; z-index: 24;
  }}
  .wbar {{
    width: 11px; height: 50px; border-radius: 999px;
    background: linear-gradient(180deg, {pal["accent"]}, {pal["sub"]});
    transform-origin: center bottom; transform: scaleY(0.3);
  }}

  /* Punchy kinetic captions with clean stroke */
  .captions-box {{
    position: absolute; left: 52px; right: 52px; bottom: 515px; height: 145px; z-index: 28;
  }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 52px; font-weight: 900; line-height: 1.2;
    color: #ffffff;
    paint-order: stroke fill;
    -webkit-text-stroke: 4px #070b14;
    text-shadow: 0 8px 24px rgba(0,0,0,0.85);
    opacity: 0;
  }}
  .caption-text .hi {{ color: {pal["accent"]}; }}

  .footer-brand {{
    position: absolute; left: 60px; bottom: 235px;
    font-size: 25px; font-weight: 700; color: #cbd5e1; letter-spacing: 0.03em;
    z-index: 24;
  }}
  .footer-yepzhi {{
    color: #60efff; font-weight: 800;
    text-shadow: 0 0 14px rgba(56, 189, 248, 0.78);
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
  <audio id="voice" src="./{audio_rel}" data-start="0" data-duration="{dur}" data-track-index="0" data-volume="1"></audio>

  <div id="grid-layer"></div>
  <div class="glow glow-1" id="glow-1"></div>
  <div class="glow glow-2" id="glow-2"></div>
  <div class="glow glow-3" id="glow-3"></div>
  {"".join(particle_nodes)}

  <!-- Floating Chapter-Themed STEM SVG Props -->
  <div class="rprop" id="rprop-atom">{p1_svg}</div>
  <div class="rprop" id="rprop-code">{p2_svg}</div>
  <div class="rprop" id="rprop-rocket">{p3_svg}</div>

  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>

  <div class="header">
    <div class="pill">JÓVENESSTEM · MÓDULO {mod_id}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(15,23,42,0.86)" stroke="rgba(255,255,255,0.16)" stroke-width="8"/>
        <circle id="ring-prog" cx="60" cy="60" r="50" fill="none" stroke="{pal["accent"]}" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">
        {"".join(timer_nodes)}
        <span class="timer-unit">seg</span>
      </div>
    </div>
  </div>

  <div class="headline" id="headline">
    <h1>{title}</h1>
    <div class="sub">{hook}</div>
  </div>

  <div class="stage">
    <!-- SCENE 1: Hook Impact Slam with full-color vector illustration -->
    <div class="scene" id="scene-1">
      <div class="impact-card">
        <div class="impact-ico" id="impact-ico">{hook_ico_svg}</div>
        <div class="impact-tag">&#x26A1; Dato clave en {int(round(dur))}s</div>
        <h2>{card1}</h2>
        <div class="impact-line" id="impact-line"></div>
      </div>
    </div>

    <!-- SCENE 2: Topic-Specific Animated Hero Visual -->
    <div class="scene" id="scene-2">
      {hero_html}
    </div>

    <!-- SCENE 3: Topic-Specific Animated Flow Diagram -->
    <div class="scene" id="scene-3">
      <div class="net-panel">
        <div class="net-title">{html.escape(theme["flow_title"])}</div>
        <div class="net-link" id="nlink-1" style="left:305px;top:191px;width:310px;"></div>
        <div class="net-link" id="nlink-2" style="left:305px;top:416px;width:310px;"></div>
        <div class="net-link-v" id="nlink-3" style="left:191px;top:265px;height:85px;"></div>
        <div class="net-link-v" id="nlink-4" style="left:721px;top:265px;height:85px;"></div>

        <div class="net-node" id="node-1" style="left:85px;top:125px;">{n1_svg}<span>{html.escape(n1_lbl)}</span></div>
        <div class="net-node" id="node-2" style="right:85px;top:125px;">{n2_svg}<span>{html.escape(n2_lbl)}</span></div>
        <div class="net-node" id="node-3" style="left:85px;top:350px;">{n3_svg}<span>{html.escape(n3_lbl)}</span></div>
        <div class="net-node" id="node-4" style="right:85px;top:350px;border-color:{pal["accent"]};">{n4_svg}<span>{html.escape(n4_lbl)}</span></div>
      </div>
    </div>

    <!-- SCENE 4: 3 Staggered Script-Driven Concept Cards -->
    <div class="scene" id="scene-4">
      <div class="cards-stack">
        <div class="concept-card" id="c-card-1">
          <div class="concept-icon">{c1_svg}</div>
          <div><h3>{html.escape(cl1)}</h3><p>{card1}</p></div>
        </div>
        <div class="concept-card" id="c-card-2">
          <div class="concept-icon">{c2_svg}</div>
          <div><h3>{html.escape(cl2)}</h3><p>{card2}</p></div>
        </div>
        <div class="concept-card" id="c-card-3">
          <div class="concept-icon">{c3_svg}</div>
          <div><h3>{html.escape(cl3)}</h3><p>{card3}</p></div>
        </div>
      </div>
    </div>

    <!-- SCENE 5: Topic-Specific Comparison & Rising Bars -->
    <div class="scene" id="scene-5">
      <div class="chart-panel">
        <div class="compare-row">
          <div class="badge-no">{html.escape(cmp_no)}</div>
          <div class="badge-yes">{html.escape(cmp_yes)}</div>
        </div>
        <div class="bars">
          <div class="bar-col"><div class="bar" id="bar-1"></div><span class="bar-lbl">{html.escape(bar1_lbl)}</span></div>
          <div class="bar-col"><div class="bar green" id="bar-2"></div><span class="bar-lbl">{html.escape(bar2_lbl)}</span></div>
          <div class="bar-col"><div class="bar gold" id="bar-3"></div><span class="bar-lbl">{html.escape(bar3_lbl)}</span></div>
        </div>
      </div>
    </div>

    <!-- SCENE 6: CTA Finale -->
    <div class="scene" id="scene-6">
      <div class="cta-box" id="cta-box">
        <div class="cta-diploma" id="cta-diploma">{cta_diploma_svg}</div>
        <h2>Certifícate como JovenSTEM</h2>
        <p>Valida lo que aprendiste hoy con el tutor de IA gratis</p>
        <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
        <div class="ig-tag">Síguenos en Instagram · @jovenesstem</div>
        <div class="cta-align-wrap">
          <div class="cta-align-kicker">Basado y alineado a</div>
          <div class="align-badges">
            <span class="align-chip bluebook">Bluebook · Alberto Yépiz</span>
            <span class="align-chip ngss">NGSS</span>
            <span class="align-chip csta">CSTA</span>
            <span class="align-chip sep">SEP CONOCER</span>
          </div>
        </div>
        <div class="cta-credit">Creado por yepzhi.com</div>
      </div>
    </div>
  </div>

  <!-- Kinetic Captions -->
  <div class="captions-box">{"".join(caption_nodes)}</div>

  <!-- Animated Audio Waveform -->
  <div class="wave-wrap">{"".join(wave_nodes)}</div>

  <!-- Animated SVG Mascot 2: Bot Tutor IA (Left) -->
  <div class="bot-mascot" id="bot-mascot">
    <svg viewBox="0 0 240 280" width="155" height="178">
      <ellipse cx="120" cy="256" rx="54" ry="11" fill="{pal["sub"]}" opacity="0.28"/>
      <line x1="120" y1="36" x2="120" y2="70" stroke="{pal["sub"]}" stroke-width="7" stroke-linecap="round"/>
      <circle id="bot-beacon" cx="120" cy="30" r="12" fill="{pal["accent"]}"/>
      <rect x="66" y="176" width="108" height="72" rx="28" fill="#1e293b" stroke="{pal["sub"]}" stroke-width="4"/>
      <rect x="96" y="198" width="48" height="24" rx="8" fill="#0f172a" stroke="{pal["accent"]}" stroke-width="2.5"/>
      <circle cx="110" cy="210" r="4" fill="{pal["accent"]}"/>
      <circle cx="124" cy="210" r="4" fill="{pal["sub"]}"/>
      <circle cx="138" cy="210" r="4" fill="#34d399"/>
      <path d="M66 196 C44 204, 38 220, 48 232" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
      <g id="bot-arm">
        <path d="M178 194 C202 182, 212 154, 204 128" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
        <circle cx="203" cy="122" r="12" fill="{pal["accent"]}"/>
      </g>
      <rect x="52" y="68" width="136" height="106" rx="34" fill="#f8fafc" stroke="{pal["sub"]}" stroke-width="5"/>
      <rect x="34" y="106" width="18" height="36" rx="9" fill="{pal["g1"]}"/>
      <rect x="188" y="106" width="18" height="36" rx="9" fill="{pal["g1"]}"/>
      <rect x="68" y="94" width="104" height="58" rx="18" fill="#0f172a"/>
      <g id="bot-eyes">
        <circle cx="96" cy="122" r="10" fill="{pal["sub"]}"/>
        <circle cx="144" cy="122" r="10" fill="{pal["sub"]}"/>
        <circle cx="99" cy="119" r="3" fill="#ffffff"/>
        <circle cx="147" cy="119" r="3" fill="#ffffff"/>
      </g>
      <path d="M104 140 Q120 150 136 140" fill="none" stroke="{pal["accent"]}" stroke-width="4" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Animated SVG Mascot 1: Profe STEM (Right) -->
  <div class="mascot" id="mascot">
    <svg viewBox="0 0 260 300" width="265" height="298">
      <path d="M55 295 C55 215, 205 215, 205 295 Z" fill="#1e293b" stroke="{pal["sub"]}" stroke-width="4"/>
      <path d="M105 225 L130 275 L155 225 Z" fill="#f8fafc"/>
      <g id="mascot-arm">
        <path d="M58 232 C36 208, 32 170, 42 140" fill="none" stroke="#1e293b" stroke-width="26" stroke-linecap="round"/>
        <circle cx="42" cy="134" r="15" fill="#f5c6a5"/>
        <path d="M42 124 L42 104" stroke="#f5c6a5" stroke-width="8" stroke-linecap="round"/>
      </g>
      <circle cx="130" cy="140" r="64" fill="#f5c6a5"/>
      <path d="M68 128 C66 64, 194 64, 192 128 C178 96, 152 88, 130 92 C104 88, 82 100, 68 128 Z" fill="#0f172a"/>
      <path d="M64 142 C60 66, 200 66, 196 142" fill="none" stroke="{pal["sub"]}" stroke-width="10"/>
      <rect x="52" y="124" width="18" height="38" rx="9" fill="{pal["g3"]}"/>
      <rect x="190" y="124" width="18" height="38" rx="9" fill="{pal["g3"]}"/>
      <circle cx="106" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <circle cx="154" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <line x1="124" y1="142" x2="136" y2="142" stroke="#0f172a" stroke-width="4"/>
      <g id="mascot-eyes">
        <circle cx="106" cy="142" r="5" fill="#0f172a"/>
        <circle cx="154" cy="142" r="5" fill="#0f172a"/>
      </g>
      <path d="M112 168 Q130 184 148 168" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
    </svg>
  </div>

  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});

  // Continuous drifting grid, spotlights & top progress bar
  tl.fromTo("#grid-layer", {{ y: 0 }}, {{ y: -128, duration: {dur}, ease: "none" }}, 0);
  tl.fromTo("#glow-1", {{ x: 0, y: 0 }}, {{ x: 240, y: 120, duration: {dur}, ease: "sine.inOut" }}, 0);
  tl.fromTo("#glow-2", {{ x: 0, y: 0 }}, {{ x: -210, y: -160, duration: {dur}, ease: "sine.inOut" }}, 0);
  tl.fromTo("#glow-3", {{ x: 0, y: 0 }}, {{ x: 140, y: -110, duration: {dur}, ease: "sine.inOut" }}, 0);
  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
  tl.fromTo("#headline", {{ y: -48, opacity: 0, scale: 0.94 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.55, ease: "back.out(1.6)" }}, 0);

  // Floating orbs & waveform
  {chr(10).join("  " + ln for ln in particle_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}

  // Countdown numbers
  {chr(10).join("  " + ln for ln in timer_tweens)}

  // Expressive mascots & floating STEM props
  {chr(10).join("  " + ln for ln in mascot_tweens)}
  {chr(10).join("  " + ln for ln in bot_tweens)}
  {chr(10).join("  " + ln for ln in prop_tweens)}

  // SCENE 1 (0 -> {t1}s): Impact Slam
  tl.fromTo("#scene-1", {{ opacity: 0, scale: 0.82, y: 50 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.48, ease: "back.out(1.8)" }}, 0.12);
  tl.fromTo("#impact-ico", {{ scale: 0.35, rotation: -14 }}, {{ scale: 1, rotation: 0, duration: 0.65, ease: "back.out(2.0)" }}, 0.25);
  tl.fromTo("#impact-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, ease: "power3.out" }}, 0.45);
  tl.to("#scene-1", {{ opacity: 0, scale: 1.08, y: -30, duration: 0.35 }}, {max(0.8, t1 - 0.38):.2f});

  // SCENE 2 ({t1} -> {t2}s): Topic-Specific Animated Hero Visual
  tl.fromTo("#scene-2", {{ opacity: 0, y: 60, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.5)" }}, {t1:.2f});
  {chr(10).join("  " + ln for ln in hero_tweens)}
  tl.to("#scene-2", {{ opacity: 0, x: -70, duration: 0.35 }}, {max(t1 + 1.4, t2 - 0.38):.2f});

  // SCENE 3 ({t2} -> {t3}s): Animated STEM Network Diagram
  tl.fromTo("#scene-3", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.4 }}, {t2:.2f});
  tl.fromTo("#node-1", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {t2 + 0.15:.2f});
  tl.fromTo("#nlink-1", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4, ease: "power2.out" }}, {t2 + 0.45:.2f});
  tl.fromTo("#node-2", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {t2 + 0.6:.2f});
  tl.fromTo("#nlink-3", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.35 }}, {t2 + 0.9:.2f});
  tl.fromTo("#nlink-4", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.35 }}, {t2 + 0.95:.2f});
  tl.fromTo("#node-3", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {t2 + 1.05:.2f});
  tl.fromTo("#nlink-2", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4 }}, {t2 + 1.3:.2f});
  tl.fromTo("#node-4", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {t2 + 1.45:.2f});
  tl.to("#scene-3", {{ opacity: 0, y: -40, duration: 0.35 }}, {max(t2 + 2.2, t3 - 0.38):.2f});

  // SCENE 4 ({t3} -> {t4}s): Staggered Concept Cards + gentle float
  tl.fromTo("#scene-4", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, {t3:.2f});
  tl.fromTo("#c-card-1", {{ x: -110, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "back.out(1.5)" }}, {t3 + 0.08:.2f});
  tl.fromTo("#c-card-2", {{ x: 110, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "back.out(1.5)" }}, {t3 + 0.5:.2f});
  tl.fromTo("#c-card-3", {{ x: -110, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.5, ease: "back.out(1.5)" }}, {t3 + 0.92:.2f});
  tl.to("#scene-4", {{ opacity: 0, scale: 0.94, duration: 0.35 }}, {max(t3 + 1.8, t4 - 0.38):.2f});

  // SCENE 5 ({t4} -> {t5}s): Comparison + Rising Bars
  tl.fromTo("#scene-5", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, {t4:.2f});
  tl.fromTo("#bar-1", {{ height: 0 }}, {{ height: 150, duration: 0.85, ease: "back.out(1.3)" }}, {t4 + 0.25:.2f});
  tl.fromTo("#bar-2", {{ height: 0 }}, {{ height: 210, duration: 0.85, ease: "back.out(1.3)" }}, {t4 + 0.48:.2f});
  tl.fromTo("#bar-3", {{ height: 0 }}, {{ height: 265, duration: 0.95, ease: "back.out(1.5)" }}, {t4 + 0.72:.2f});
  tl.to("#scene-5", {{ opacity: 0, y: -32, duration: 0.35 }}, {max(t4 + 1.9, t5 - 0.38):.2f});

  // SCENE 6 ({t5} -> {dur}s): Pulsing CTA Finale
  tl.fromTo("#scene-6", {{ opacity: 0, scale: 0.84, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.5, ease: "back.out(1.7)" }}, {t5:.2f});
  tl.fromTo("#cta-diploma", {{ scale: 0.3, rotation: -12 }}, {{ scale: 1, rotation: 0, duration: 0.65, ease: "back.out(2.0)" }}, {t5 + 0.18:.2f});
  tl.to("#cta-pill", {{ scale: 1.07, duration: 0.55, ease: "sine.inOut" }}, {t5 + 0.6:.2f});
  tl.to("#cta-pill", {{ scale: 1.0, duration: 0.55, ease: "sine.inOut" }}, {t5 + 1.15:.2f});
  tl.to("#cta-pill", {{ scale: 1.07, duration: 0.55, ease: "sine.inOut" }}, {t5 + 1.7:.2f});
  tl.to("#cta-pill", {{ scale: 1.0, duration: 0.55, ease: "sine.inOut" }}, {t5 + 2.25:.2f});

  // Punchy kinetic captions
  {chr(10).join("  " + ln for ln in caption_tweens)}

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
