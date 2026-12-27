#!/usr/bin/env python3
"""
Motor de Guiones Gráficos (Storyboards) e ilustraciones vectoriales precisas
para YouTube (v8) + inline_icon_svg() intacto para Reels.
Usa librerías open-source instaladas localmente en engine/icons/node_modules:
  - @iconify-json/flat-color-icons (329 iconos)
  - @iconify-json/noto (3,819 ilustraciones a color)
Características v8:
  - Si existe engine/youtube_storyboards/<mod_id>.json, sigue el Guion Gráfico
    al pie de la letra usando 5 plantillas SVG limpias (860×360):
      1. spotlight      — ilustración central protagonista + título + pill
      2. stat_card      — icono + cifra gigante + título y contexto
      3. equation_triad — 3 tarjetas conectadas (A · B · C)
      4. before_after   — comparación directa (Antes → Después)
      5. device_grid    — cuadrícula limpia de 4 elementos
  - Si NO existe storyboard para un módulo, usa un fallback estricto de tarjeta
    única spotlight (sin mapas conceptuales forzados ni palabras vagas).
  - Sin etiqueta "CONCEPTO EN VOZ".
"""
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_BASE = ROOT / "engine" / "icons" / "node_modules" / "@iconify-json"
STORYBOARDS_DIR = ROOT / "engine" / "youtube_storyboards"

CARD_W = 860
CARD_H = 360

# Strict concrete Spanish STEM regexes (no vague words like forma, resultado, evolución, progreso, rumbo, colectivo)
# Format: (regex, icon_pack, icon_name, label, accent_hex)
VISUAL_RULES = [
    (r"\b(certif[ií]c\w*|diploma\w*|acredit\w*)\b", "flat-color-icons", "diploma-2", "Certificación JovenSTEM", "#facc15"),
    (r"\b(tel[eé]fono\w*|smartphone\w*|celular\w*|pantalla\w*|monitor\w*|display\w*)\b", "flat-color-icons", "iphone", "Teléfonos y Pantallas", "#38bdf8"),
    (r"\b(c[aá]mara\w*|lente\w*|sensor\w*|radar\w*)\b", "flat-color-icons", "camera", "Cámaras y Sensores", "#facc15"),
    (r"\b(microchip\w*|chip\w*|silicio|semiconductor\w*|procesador\w*|cpu|transistor\w*)\b", "flat-color-icons", "electronics", "Microchips y Silicio", "#facc15"),
    (r"\b(rob[oó]tic\w*|robot\w*|dron\w*|automatiz\w*)\b", "noto", "robot", "Robótica y Automatización", "#38bdf8"),
    (r"\b(inteligencia artificial|\bia\b|red(es)? neuronal\w*|machine learning|llm)\b", "noto", "brain", "Inteligencia Artificial", "#c4b5fd"),
    (r"\b(c[oó]digo|programaci[oó]n|software|algoritmo\w*|python)\b", "flat-color-icons", "command-line", "Código y Programación", "#34d399"),
    (r"\b(nanobio\w*|nanotecnolog\w*|biotec\w*|adn|gen[eé]tic\w*)\b", "noto", "dna", "Nanobiotecnología", "#34d399"),
    (r"\b(sostenib\w*|calentamiento global|cambio clim[aá]tico|contaminaci[oó]n|ecol[oó]g\w*)\b", "noto", "globe-showing-americas", "Sostenibilidad y Planeta", "#34d399"),
    (r"\b(ciencia\w*|cient[ií]fic\w*|laboratorio|microscopio|experimento\w*)\b", "noto", "microscope", "Ciencia y Laboratorio", "#38bdf8"),
    (r"\b(innovaci[oó]n|innovar|curiosidad)\b", "flat-color-icons", "idea", "Innovación y Curiosidad", "#facc15"),
    (r"\b(econom[ií]a|macroecon[oó]mic\w*|empleo\w*|reentrenamiento|mckinsey|riqueza nacional)\b", "flat-color-icons", "bullish", "Economía y Empleos STEM", "#34d399"),
    (r"\b(industria\w*|f[aá]brica\w*|maquiladora|manufactur\w*|ingenier[ií]a)\b", "flat-color-icons", "factory", "Industria e Ingeniería", "#facc15"),
    (r"\b(big bang|universo|cosmos|galaxia\w*|estrella\w*|supernova|telescopio\w*)\b", "noto", "milky-way", "Cosmos y Astrofísica", "#c4b5fd"),
    (r"\b([aá]tomo\w*|cu[aá]ntic\w*|quark\w*|part[ií]cula\w*|electr[oó]n|fot[oó]n)\b", "noto", "atom-symbol", "Física Atómica y Cuántica", "#38bdf8"),
    (r"\b(energ[ií]a|electricidad|voltaje|bater[ií]a\w*|corriente el[eé]ctrica)\b", "flat-color-icons", "flash-on", "Energía y Electricidad", "#facc15"),
    (r"\b(wi-fi|5g|bluetooth|telecom\w*|sat[eé]lite\w*|fibra [oó]ptica|antena\w*)\b", "noto", "satellite-antenna", "Redes y Telecomunicaciones", "#38bdf8"),
    (r"\b(carreras? stem|modelo stem|educaci[oó]n stem|universidad\w*|tutor de ia)\b", "flat-color-icons", "graduation-cap", "Educación y Carreras STEM", "#c4b5fd"),
]

# Single concrete default card per chapter (only used before the first strict keyword hits)
CHAPTER_DEFAULTS = {
    0: ("noto", "light-bulb", "Mindset STEM", "Ciencia, tecnología y código", "#facc15"),
    1: ("noto", "milky-way", "Cosmos y Astrofísica", "Origen del universo", "#c4b5fd"),
    2: ("noto", "atom-symbol", "Materia y Vida", "Átomos, química y ADN", "#38bdf8"),
    3: ("noto", "satellite-antenna", "Redes y Señales", "Comunicación moderna", "#38bdf8"),
    4: ("flat-color-icons", "electronics", "Silicio y Hardware", "Arquitectura electrónica", "#facc15"),
    5: ("flat-color-icons", "command-line", "Software e IA", "El idioma de las máquinas", "#34d399"),
    6: ("noto", "rocket", "Frontera Tecnológica", "Innovación para el futuro", "#facc15"),
}

_PACK_CACHE: dict[str, dict] = {}


def _load_pack(pack: str) -> dict:
    if pack in _PACK_CACHE:
        return _PACK_CACHE[pack]
    p = ICONS_BASE / pack / "icons.json"
    if not p.exists():
        _PACK_CACHE[pack] = {}
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    _PACK_CACHE[pack] = data
    return data


def _resolve_icon_svg(pack: str, name: str, fallback_pack: str = "flat-color-icons", fallback_name: str = "idea") -> tuple[str, int, int]:
    candidates = [
        (pack, name),
        (fallback_pack, fallback_name),
        ("flat-color-icons", "idea"),
        ("noto", "sparkles"),
    ]
    for pk, nm in candidates:
        data = _load_pack(pk)
        icons = data.get("icons") or {}
        if nm in icons:
            ic = icons[nm]
            w = int(ic.get("width") or data.get("width") or 48)
            h = int(ic.get("height") or data.get("height") or 48)
            return str(ic.get("body") or ""), w, h
    return '<circle cx="24" cy="24" r="18" fill="#38bdf8"/>', 48, 48


def _match_all_rules(text: str) -> list[tuple[str, str, str, str]]:
    low = str(text or "").lower()
    hits = []
    seen = set()
    for pat, pack, name, label, acc in VISUAL_RULES:
        if re.search(pat, low, re.IGNORECASE):
            if (pack, name) not in seen:
                seen.add((pack, name))
                hits.append((pack, name, label, acc))
    return hits


def inline_icon_svg(
    text: str,
    size: int = 64,
    fallback: tuple[str, str] = ("flat-color-icons", "idea"),
    avoid: set[tuple[str, str]] | None = None,
    force: tuple[str, str] | None = None,
) -> tuple[str, tuple[str, str]]:
    """Devuelve (svg_html, (pack, name)) listo para incrustar inline en HyperFrames (Reels)."""
    chosen: tuple[str, str] | None = force
    if chosen is None:
        hits = _match_all_rules(text)
        for pk, nm, _lbl, _acc in hits:
            if not avoid or (pk, nm) not in avoid:
                chosen = (pk, nm)
                break
        if chosen is None and hits:
            chosen = (hits[0][0], hits[0][1])
        if chosen is None:
            chosen = fallback
    body, iw, ih = _resolve_icon_svg(chosen[0], chosen[1], fallback[0], fallback[1])
    svg = f'<svg viewBox="0 0 {iw} {ih}" width="{size}" height="{size}" style="display:block;flex-shrink:0;">{body}</svg>'
    return svg, chosen


def _icon_group_svg(pack: str, name: str, cx: float, cy: float, box_size: float) -> str:
    body, iw, ih = _resolve_icon_svg(pack, name)
    scale = min(box_size / max(1, iw), box_size / max(1, ih))
    tx = cx - (iw * scale) / 2.0
    ty = cy - (ih * scale) / 2.0
    return f'<g transform="translate({tx:.2f},{ty:.2f}) scale({scale:.4f})">{body}</g>'


def _clean_cut(text: str, max_chars: int) -> str:
    """Recorta texto en límite de palabra sin partir letras ni unidades a la mitad."""
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(",;:-·(") + "…"


def _wrap_svg_lines(text: str, max_chars: int, max_lines: int = 2) -> list[str]:
    """Divide texto en 1..max_lines líneas equilibradas sin cortar palabras a la mitad."""
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if not s:
        return []
    if len(s) <= max_chars or max_lines <= 1:
        return [_clean_cut(s, max_chars)]
    words = s.split()
    lines: list[str] = []
    cur = ""
    for i, w in enumerate(words):
        cand = f"{cur} {w}".strip() if cur else w
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            if len(lines) + 1 >= max_lines:
                rest = f"{cur} {' '.join(words[i:])}".strip()
                lines.append(_clean_cut(rest, max_chars + 2))
                cur = ""
                break
            lines.append(cur)
            cur = w
    if cur:
        lines.append(_clean_cut(cur, max_chars + 2))
    return lines[:max_lines]


def _svg_multiline_text(
    x: float,
    y: float,
    lines: list[str],
    line_h: float,
    font_size: float,
    font_weight: int,
    fill: str,
) -> str:
    if not lines:
        return ""
    if len(lines) == 1:
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" '
            f'font-family="Noto Sans, Inter, sans-serif" font-size="{font_size}" '
            f'font-weight="{font_weight}" fill="{fill}">{html.escape(lines[0])}</text>'
        )
    tspans = []
    for idx, ln in enumerate(lines):
        dy = "0" if idx == 0 else f"{line_h:.1f}"
        tspans.append(f'<tspan x="{x:.1f}" dy="{dy}">{html.escape(ln)}</tspan>')
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" '
        f'font-family="Noto Sans, Inter, sans-serif" font-size="{font_size}" '
        f'font-weight="{font_weight}" fill="{fill}">{"".join(tspans)}</text>'
    )


def _header_pill(title: str, accent: str) -> str:
    if not title:
        return ""
    t = _clean_cut(title, 44)
    fs = 18 if len(t) <= 36 else 16
    w = max(250, min(780, len(t) * (11.4 if fs == 18 else 10.2) + 64))
    x = (CARD_W - w) / 2.0
    return f"""
  <rect x="{x:.1f}" y="12" width="{w:.1f}" height="40" rx="20" fill="#0f172a" fill-opacity="0.92" stroke="{accent}" stroke-width="2"/>
  <text x="430" y="38" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{fs}" font-weight="800" fill="{accent}">{html.escape(t)}</text>"""


def _svg_wrap(defs: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" viewBox="0 0 {CARD_W} {CARD_H}">
  <defs>
{defs}
  </defs>
{body}
</svg>
"""


def _render_spotlight_svg(scene: dict, out_svg: Path):
    icon = scene.get("icon") or ["flat-color-icons", "idea"]
    pack, name = str(icon[0]), str(icon[1])
    title_raw = _clean_cut(str(scene.get("title") or ""), 42)
    title_fs = 30 if len(title_raw) <= 32 else 26
    subtitle = _clean_cut(str(scene.get("subtitle") or ""), 62)
    sub_fs = 19 if len(subtitle) <= 48 else 16.5
    acc = str(scene.get("accent") or "#facc15")
    sub_w = max(260, min(800, len(subtitle) * (10.8 if sub_fs == 19 else 9.6) + 52))
    sub_x = (CARD_W - sub_w) / 2.0

    defs = f"""    <radialGradient id="sg" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.34"/>
      <stop offset="65%" stop-color="{acc}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>"""
    sub_block = ""
    if subtitle:
        sub_block = f"""
  <rect x="{sub_x:.1f}" y="294" width="{sub_w:.1f}" height="44" rx="22" fill="#0f172a" fill-opacity="0.92" stroke="{acc}" stroke-width="2"/>
  <text x="430" y="322" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{sub_fs}" font-weight="700" fill="{acc}">{html.escape(subtitle)}</text>"""

    body = f"""  <circle cx="430" cy="142" r="145" fill="url(#sg)"/>
  <circle cx="430" cy="142" r="110" fill="#0f172a" fill-opacity="0.72" stroke="{acc}" stroke-width="2.5" stroke-opacity="0.65"/>
  {_icon_group_svg(pack, name, 430, 142, 168)}
  <text x="430" y="276" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{title_fs}" font-weight="800" fill="#f8fafc">{html.escape(title_raw)}</text>{sub_block}"""
    out_svg.write_text(_svg_wrap(defs, body), encoding="utf-8")


def _render_stat_card_svg(scene: dict, out_svg: Path):
    icon = scene.get("icon") or ["flat-color-icons", "bullish"]
    pack, name = str(icon[0]), str(icon[1])
    stat_raw = _clean_cut(str(scene.get("stat") or ""), 16)
    stat_fs = 96 if len(stat_raw) <= 6 else (76 if len(stat_raw) <= 9 else (60 if len(stat_raw) <= 12 else 50))
    stat_y = 176 if stat_fs >= 76 else 166
    title_raw = _clean_cut(str(scene.get("title") or ""), 38)
    title_fs = 24 if len(title_raw) <= 30 else 21
    sub_lines = _wrap_svg_lines(str(scene.get("subtitle") or ""), 40, max_lines=2)
    sub_y = 272 if len(sub_lines) <= 1 else 260
    acc = str(scene.get("accent") or "#facc15")

    defs = f"""    <radialGradient id="stg" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>"""
    body = f"""  <rect x="34" y="34" width="792" height="292" rx="30" fill="#0f172a" fill-opacity="0.88" stroke="{acc}" stroke-width="3"/>
  <circle cx="176" cy="180" r="126" fill="url(#stg)"/>
  <circle cx="176" cy="180" r="96" fill="#1e293b" fill-opacity="0.75" stroke="{acc}" stroke-width="2.5"/>
  {_icon_group_svg(pack, name, 176, 180, 134)}
  <line x1="308" y1="82" x2="308" y2="278" stroke="{acc}" stroke-width="2" stroke-opacity="0.35"/>
  <text x="564" y="{stat_y}" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{stat_fs}" font-weight="900" fill="{acc}">{html.escape(stat_raw)}</text>
  <text x="564" y="228" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{title_fs}" font-weight="800" fill="#f8fafc">{html.escape(title_raw)}</text>
  {_svg_multiline_text(564, sub_y, sub_lines, 21, 17, 600, "#cbd5e1")}"""
    out_svg.write_text(_svg_wrap(defs, body), encoding="utf-8")


def _render_equation_triad_svg(scene: dict, out_svg: Path):
    title = str(scene.get("title") or "")
    acc = str(scene.get("accent") or "#38bdf8")
    nodes = list(scene.get("nodes") or [])[:3]
    while len(nodes) < 3:
        nodes.append({"pack": "flat-color-icons", "icon": "idea", "title": "STEM", "subtitle": ""})

    xs = [32, 308, 584]
    cw, ch, cy = 244, 256, 76
    card_colors = [acc, "#facc15" if acc != "#facc15" else "#38bdf8", "#34d399"]
    defs = "".join(
        f"""    <radialGradient id="tg{i}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{card_colors[i]}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{card_colors[i]}" stop-opacity="0"/>
    </radialGradient>
""" for i in range(3)
    )
    parts = [_header_pill(title, acc)]
    for i, nd in enumerate(nodes):
        pk = str(nd.get("pack") or "flat-color-icons")
        nm = str(nd.get("icon") or "idea")
        nt_raw = _clean_cut(str(nd.get("title") or ""), 24)
        nt_fs = 21 if len(nt_raw) <= 16 else (18 if len(nt_raw) <= 20 else 16.5)
        ns_lines = _wrap_svg_lines(str(nd.get("subtitle") or ""), 22, max_lines=2)
        ns_y = cy + 214 if len(ns_lines) <= 1 else cy + 204
        cx = xs[i] + cw / 2.0
        col = card_colors[i]
        parts.append(f"""
  <circle cx="{cx:.1f}" cy="168" r="84" fill="url(#tg{i})"/>
  <rect x="{xs[i]}" y="{cy}" width="{cw}" height="{ch}" rx="24" fill="#0f172a" fill-opacity="0.90" stroke="{col}" stroke-width="2.5"/>
  {_icon_group_svg(pk, nm, cx, cy + 78, 98)}
  <text x="{cx:.1f}" y="{cy + 174}" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{nt_fs}" font-weight="800" fill="#f8fafc">{html.escape(nt_raw)}</text>
  {_svg_multiline_text(cx, ns_y, ns_lines, 18, 14.5, 600, "#cbd5e1")}""")
    # Crisp "+" connector badges between cards
    for bx in (292, 568):
        parts.append(f"""
  <circle cx="{bx}" cy="{cy + ch / 2:.1f}" r="18" fill="#0f172a" stroke="{acc}" stroke-width="2.5"/>
  <text x="{bx}" y="{cy + ch / 2 + 8:.1f}" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="24" font-weight="900" fill="{acc}">+</text>""")
    out_svg.write_text(_svg_wrap(defs, "".join(parts)), encoding="utf-8")


def _render_before_after_svg(scene: dict, out_svg: Path):
    title = str(scene.get("title") or "")
    acc = str(scene.get("accent") or "#34d399")
    left = scene.get("left") or {"pack": "flat-color-icons", "icon": "factory", "title": "Antes", "subtitle": ""}
    right = scene.get("right") or {"pack": "noto", "icon": "rocket", "title": "Después", "subtitle": ""}
    lt_raw = _clean_cut(str(left.get("title") or ""), 28)
    rt_raw = _clean_cut(str(right.get("title") or ""), 28)
    lt_fs = 21 if len(lt_raw) <= 19 else 18
    rt_fs = 21 if len(rt_raw) <= 19 else 18
    ls_lines = _wrap_svg_lines(str(left.get("subtitle") or ""), 26, max_lines=2)
    rs_lines = _wrap_svg_lines(str(right.get("subtitle") or ""), 26, max_lines=2)
    ls_y = 290 if len(ls_lines) <= 1 else 280
    rs_y = 290 if len(rs_lines) <= 1 else 280
    defs = f"""    <radialGradient id="bal" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f87171" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#f87171" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bar" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>"""
    body = f"""{_header_pill(title, acc)}
  <circle cx="220" cy="176" r="112" fill="url(#bal)"/>
  <circle cx="640" cy="176" r="112" fill="url(#bar)"/>
  <rect x="52" y="76" width="330" height="256" rx="26" fill="#0f172a" fill-opacity="0.90" stroke="#94a3b8" stroke-width="2.5"/>
  {_icon_group_svg(str(left.get('pack','flat-color-icons')), str(left.get('icon','factory')), 217, 156, 108)}
  <text x="217" y="248" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{lt_fs}" font-weight="800" fill="#e2e8f0">{html.escape(lt_raw)}</text>
  {_svg_multiline_text(217, ls_y, ls_lines, 20, 15.5, 600, "#94a3b8")}
  <rect x="478" y="76" width="330" height="256" rx="26" fill="#0f172a" fill-opacity="0.92" stroke="{acc}" stroke-width="3"/>
  {_icon_group_svg(str(right.get('pack','noto')), str(right.get('icon','rocket')), 643, 156, 108)}
  <text x="643" y="248" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="{rt_fs}" font-weight="800" fill="#f8fafc">{html.escape(rt_raw)}</text>
  {_svg_multiline_text(643, rs_y, rs_lines, 20, 15.5, 700, acc)}
  <circle cx="430" cy="204" r="30" fill="#0f172a" stroke="{acc}" stroke-width="3"/>
  <text x="430" y="214" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="32" font-weight="900" fill="{acc}">→</text>"""
    out_svg.write_text(_svg_wrap(defs, body), encoding="utf-8")


def _render_device_grid_svg(scene: dict, out_svg: Path):
    title = str(scene.get("title") or "")
    acc = str(scene.get("accent") or "#38bdf8")
    items = list(scene.get("items") or [])[:4]
    while len(items) < 4:
        items.append(["flat-color-icons", "idea", "STEM"])

    defs = f"""    <radialGradient id="dg" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>"""
    parts = [_header_pill(title, acc)]
    # 4 equal tiles: 192px wide, gap 16px -> 4*192 + 3*16 = 816px -> start x=22
    tw, gap, ty, th = 192, 16, 86, 232
    x0 = (CARD_W - (4 * tw + 3 * gap)) / 2.0
    for i, item in enumerate(items):
        if isinstance(item, dict):
            pk, nm, lbl = str(item.get("pack", "flat-color-icons")), str(item.get("icon", "idea")), str(item.get("label", ""))
        else:
            pk, nm, lbl = str(item[0]), str(item[1]), str(item[2])
        x = x0 + i * (tw + gap)
        cx = x + tw / 2.0
        lbl_lines = _wrap_svg_lines(lbl, 15, max_lines=2)
        if len(lbl_lines) <= 1:
            lbl_fs = 18 if len(lbl_lines[0] if lbl_lines else "") <= 14 else 16
            lbl_y = ty + 188
        else:
            lbl_fs = 16
            lbl_y = ty + 176
        parts.append(f"""
  <circle cx="{cx:.1f}" cy="{ty + 84}" r="72" fill="url(#dg)"/>
  <rect x="{x:.1f}" y="{ty}" width="{tw}" height="{th}" rx="22" fill="#0f172a" fill-opacity="0.90" stroke="{acc}" stroke-width="2.2"/>
  {_icon_group_svg(pk, nm, cx, ty + 80, 96)}
  {_svg_multiline_text(cx, lbl_y, lbl_lines, 21, lbl_fs, 800, "#f8fafc")}""")
    out_svg.write_text(_svg_wrap(defs, "".join(parts)), encoding="utf-8")


def _render_scene_svg(scene: dict, out_svg: Path):
    stype = str(scene.get("type") or "spotlight").strip().lower()
    if stype == "stat_card":
        _render_stat_card_svg(scene, out_svg)
    elif stype == "equation_triad":
        _render_equation_triad_svg(scene, out_svg)
    elif stype == "before_after":
        _render_before_after_svg(scene, out_svg)
    elif stype == "device_grid":
        _render_device_grid_svg(scene, out_svg)
    else:
        _render_spotlight_svg(scene, out_svg)


def _rasterize_svg_to_png(svg_path: Path, png_path: Path) -> bool:
    proc = subprocess.run(
        ["ffmpeg", "-y", "-i", str(svg_path), "-vf", f"scale={CARD_W}:{CARD_H}:flags=lanczos", str(png_path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return proc.returncode == 0 and png_path.exists() and png_path.stat().st_size > 1000


def _load_storyboard(mod_id: str | None) -> dict | None:
    if not mod_id:
        return None
    sb_path = STORYBOARDS_DIR / f"{mod_id}.json"
    if not sb_path.exists():
        return None
    try:
        data = json.loads(sb_path.read_text(encoding="utf-8"))
        if isinstance(data.get("scenes"), list) and data["scenes"]:
            return data
    except Exception as exc:
        print(f"==> AVISO: error leyendo storyboard {sb_path.name}: {exc}", flush=True)
    return None


def _schedule_storyboard(
    scenes: list[dict],
    entries: list[tuple[float, float, str]],
    total_dur: float,
) -> tuple[list[tuple[float, float, dict]], int]:
    """Asigna tiempos exactos [start, end] a cada escena del Guion Gráfico usando la voz real."""
    if not scenes:
        return [], 0
    # Build 2-entry sliding windows so triggers spanning cue boundaries match cleanly
    windows: list[tuple[float, str]] = []
    for i in range(len(entries)):
        t_s = entries[i][0]
        txt = entries[i][2]
        if i + 1 < len(entries):
            txt = f"{txt} {entries[i + 1][2]}"
        windows.append((t_s, txt.lower()))

    matched: list[tuple[float, dict]] = []
    cursor = 0
    matched_count = 0
    for sc in scenes:
        trig = str(sc.get("trigger") or "").strip()
        if not trig:
            matched.append((0.0, sc))
            matched_count += 1
            continue
        found_idx = None
        for idx in range(cursor, len(windows)):
            if re.search(trig, windows[idx][1], re.IGNORECASE):
                found_idx = idx
                break
        if found_idx is not None:
            t_hit = windows[found_idx][0]
            # Keep strictly chronological; avoid zero-length scenes
            if matched and t_hit <= matched[-1][0] + 1.0:
                t_hit = matched[-1][0] + 1.5
            matched.append((min(t_hit, max(0.0, total_dur - 1.5)), sc))
            cursor = found_idx + 1
            matched_count += 1
        else:
            print(f"==> AVISO storyboard: trigger sin coincidencia -> '{trig}' ({sc.get('title','')})", flush=True)

    if not matched:
        return [(0.0, max(1.0, total_dur), scenes[0])], 0

    if matched[0][0] > 0.5:
        matched.insert(0, (0.0, scenes[0]))

    timeline: list[tuple[float, float, dict]] = []
    for i, (st, sc) in enumerate(matched):
        en = matched[i + 1][0] if i + 1 < len(matched) else total_dur
        if en > st + 0.5:
            timeline.append((st, en, sc))
    return timeline, matched_count


def _schedule_fallback_spotlights(
    entries: list[tuple[float, float, str]],
    total_dur: float,
    ch_num: int,
) -> list[tuple[float, float, dict]]:
    """Fallback estricto de tarjeta única spotlight (sin mapas forzados ni ciclos aleatorios)."""
    pk, nm, ttl, sub, acc = CHAPTER_DEFAULTS.get(ch_num, CHAPTER_DEFAULTS[0])
    cur_scene = {"type": "spotlight", "icon": [pk, nm], "title": ttl, "subtitle": sub, "accent": acc}
    cur_key = (pk, nm)
    cur_start = 0.0
    timeline: list[tuple[float, float, dict]] = []

    for s, _e, txt in entries:
        span = s - cur_start
        if span < 7.0:
            continue
        hits = _match_all_rules(txt)
        if not hits:
            continue
        h_pk, h_nm, h_lbl, h_acc = hits[0]
        if (h_pk, h_nm) == cur_key:
            continue
        timeline.append((cur_start, s, cur_scene))
        cur_start = s
        cur_key = (h_pk, h_nm)
        cur_scene = {
            "type": "spotlight",
            "icon": [h_pk, h_nm],
            "title": h_lbl,
            "subtitle": "",
            "accent": h_acc,
        }

    timeline.append((cur_start, max(cur_start + 1.0, total_dur), cur_scene))
    return timeline


def build_synced_visual_stream(
    entries: list[tuple[float, float, str]],
    total_dur: float,
    work_dir: Path,
    pal: dict,
    theme: dict,
    mod_id: str | None = None,
) -> Path | None:
    """
    Construye una secuencia 860×360 siguiendo el Guion Gráfico (si existe)
    o un fallback estricto de tarjetas spotlight únicas (sin mapas conceptuales).
    """
    if not ICONS_BASE.exists():
        print("==> AVISO: no se encontraron librerías Iconify en engine/icons/node_modules", flush=True)
        return None

    work_dir.mkdir(parents=True, exist_ok=True)
    ch_num = int((theme or {}).get("ch_num", 0))
    sb = _load_storyboard(mod_id)

    if sb is not None:
        scenes = sb["scenes"]
        timeline, matched_count = _schedule_storyboard(scenes, entries, total_dur)
        print(f"==> Guion Gráfico {mod_id}: {matched_count}/{len(scenes)} escenas sincronizadas con la voz", flush=True)
    else:
        timeline = _schedule_fallback_spotlights(entries, total_dur, ch_num)
        print(f"==> Sin storyboard para {mod_id or 'módulo'}: {len(timeline)} tarjetas spotlight estrictas (sin mapas)", flush=True)

    concat_lines = []
    last_png = None
    for idx, (st, en, scene) in enumerate(timeline):
        sig = hashlib.md5(f"v9:{json.dumps(scene, sort_keys=True, ensure_ascii=False)}".encode("utf-8")).hexdigest()[:12]
        svg_p = work_dir / f"v9_{sig}.svg"
        png_p = work_dir / f"v9_{sig}.png"
        if not png_p.exists():
            _render_scene_svg(scene, svg_p)
            if not _rasterize_svg_to_png(svg_p, png_p):
                print(f"==> AVISO: falló rasterizar escena v9 #{idx} ({scene.get('type')}: {scene.get('title')})", flush=True)
                continue
        last_png = png_p
        dur = max(0.8, round(en - st, 3))
        concat_lines.append(f"file '{png_p.resolve()}'")
        concat_lines.append(f"duration {dur:.3f}")

    if last_png is None:
        return None
    concat_lines.append(f"file '{last_png.resolve()}'")
    concat_path = work_dir / "visuals_concat.txt"
    concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    return concat_path
