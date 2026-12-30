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
import unicodedata
from pathlib import Path

from stem_visuals_v3 import build_topic_ambient_svg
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


def parse_vtt_sentences(vtt_path: Path) -> list[tuple[float, float, str]]:
    """Agrupa bloques VTT en oraciones completas (start, end, sentence) sin partir frases a la mitad."""
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    raw_cues: list[tuple[float, float, str]] = []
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
        raw_cues.append((to_sec(m.group(1)), to_sec(m.group(2)), txt))

    if not raw_cues:
        return []

    sentences: list[tuple[float, float, str]] = []
    cur_start, cur_end, cur_parts = raw_cues[0][0], raw_cues[0][1], [raw_cues[0][2]]
    for st, en, txt in raw_cues[1:]:
        prev_joined = " ".join(cur_parts).strip()
        # Flush only when previous cue clearly ends a sentence (not domains like jovenesstem.com, Node.js or decimals)
        if re.search(r"[.!?][\"»)]?$", prev_joined) and not re.search(r"(?:\b(?:com|org|net|edu|ej|dr|sr|js|p\.?\s?ej)|\d)\.$", prev_joined, re.IGNORECASE):
            sentences.append((round(cur_start, 3), round(cur_end, 3), prev_joined))
            cur_start, cur_end, cur_parts = st, en, [txt]
        else:
            cur_end = en
            cur_parts.append(txt)
    if cur_parts:
        sentences.append((round(cur_start, 3), round(cur_end, 3), " ".join(cur_parts).strip()))
    return sentences


def _clean_cut(text: str, max_chars: int) -> str:
    """Recorta texto en límite de palabra sin cortar letras ni unidades a la mitad."""
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(",;:-·(") + "…"


def _trim_sentence_clean(sent: str, max_chars: int = 108) -> str:
    return _clean_cut(sent, max_chars)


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


def _load_module_storyboard(mod_id: str) -> list[dict]:
    sb_path = Path(__file__).resolve().parent / "youtube_storyboards" / f"{mod_id}.json"
    if not sb_path.exists():
        return []
    try:
        raw = json.loads(sb_path.read_text(encoding="utf-8"))
        scenes = raw.get("scenes")
        return scenes if isinstance(scenes, list) else []
    except Exception:
        return []


_SB_STOP = {
    "para", "como", "sobre", "entre", "desde", "hasta", "donde", "cuando",
    "porque", "esta", "este", "estos", "estas", "todo", "toda", "todos",
    "todas", "pero", "sino", "solo", "aqui", "alla", "sera", "estan",
    "tiene", "tienen", "hacer", "puede", "pueden", "cada", "otra", "otro",
    "otros", "mismo", "nuestro", "nuestra", "parte", "gran", "mayor",
    "mejor", "antes", "ahora", "luego", "hacia", "mediante", "sobre",
    "nunca", "siempre", "menos", "nada", "unos", "unas", "esto", "esos",
    "esas", "cual", "unos", "unas", "saber", "usar", "solo", "stem",
}


def _scene_text_blob(sc: dict) -> str:
    parts = [str(sc.get("title") or ""), str(sc.get("subtitle") or ""), str(sc.get("stat") or "")]
    for nd in sc.get("nodes") or []:
        if isinstance(nd, dict):
            parts.extend([str(nd.get("title") or ""), str(nd.get("subtitle") or "")])
    for it in sc.get("items") or []:
        if isinstance(it, (list, tuple)) and len(it) >= 3:
            parts.append(str(it[2]))
        elif isinstance(it, dict):
            parts.append(str(it.get("label") or ""))
    for side in ("left", "right"):
        sd = sc.get(side)
        if isinstance(sd, dict):
            parts.extend([str(sd.get("title") or ""), str(sd.get("subtitle") or "")])
    return " ".join(parts).lower()


_TECH_SHORT_TOKENS = {
    "ia", "adn", "arn", "led", "lcd", "cpu", "gpu", "ram", "ssd", "usb",
    "ccd", "cmos", "oled", "5g", "4g", "3g", "wifi", "http", "tcp", "dns",
    "api", "sql",
}


def _norm_match_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(text or "").lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _extract_match_tokens(text: str) -> set[str]:
    norm = _norm_match_text(text)
    out = set()
    for tok in re.findall(r"[a-z0-9]{2,}", norm):
        if tok in _TECH_SHORT_TOKENS or (len(tok) >= 4 and tok not in _SB_STOP):
            out.add(tok)
    return out


def _pick_best_sb_scene(
    seg_text: str,
    sb_scenes: list[dict],
    used_indices: set[int],
    seg_idx: int,
) -> tuple[int | None, dict | None]:
    low = seg_text.lower()
    low_norm = _norm_match_text(seg_text)
    seg_words = _extract_match_tokens(seg_text)
    best_i, best_sc, best_score = None, None, 0
    for i, sc in enumerate(sb_scenes):
        if i in used_indices:
            continue
        trig = str(sc.get("trigger") or "").strip()
        # Skip final certification CTA scene for content segments 0..4
        if re.search(r"certif[ií]c\w*|valida lo que aprendiste", trig + " " + str(sc.get("title") or ""), re.IGNORECASE):
            continue
        score = 0
        if trig:
            trig_norm = _norm_match_text(trig)
            try:
                if re.search(trig, low, re.IGNORECASE) or (trig_norm and trig_norm in low_norm):
                    score += 10
            except re.error:
                if trig_norm in low_norm:
                    score += 10
        blob = _scene_text_blob(sc)
        blob_words = _extract_match_tokens(blob)
        overlap = len(seg_words & blob_words)
        # Ligero emparejamiento por raíz (5+ chars) para plurales/conjugaciones (ej. cientifica/cientificas, validan/valida)
        rem_seg = seg_words - blob_words
        rem_blob = blob_words - seg_words
        if rem_seg and rem_blob:
            seg_stems = {w[:6] for w in rem_seg if len(w) >= 6}
            blob_stems = {w[:6] for w in rem_blob if len(w) >= 6}
            overlap += len(seg_stems & blob_stems)
        score += overlap
        if score == 0 and seg_idx == 0 and i == 0:
            score = 2
        if score > best_score:
            best_score = score
            best_i = i
            best_sc = sc
    if best_score >= 2 and best_i is not None:
        return best_i, best_sc
    return None, None


def _parse_stat_counter(stat_raw: str) -> dict | None:
    """Extrae prefijo, valor numérico, decimales, separador de miles y sufijo para contador animado."""
    s = str(stat_raw or "").strip()
    m = re.match(r"^([^0-9\-]*)(\d[\d,]*(?:\.\d+)?)(.*)$", s)
    if not m:
        return None
    prefix, num_str, suffix = m.group(1), m.group(2), m.group(3)
    # No animar años cortos sueltos con rangos o ratios como "68 / 27 / 5%"
    if "/" in suffix and re.search(r"\d", suffix):
        return None
    use_commas = "," in num_str
    decimals = len(num_str.split(".")[1]) if "." in num_str else 0
    try:
        target = float(num_str.replace(",", ""))
    except ValueError:
        return None
    if target <= 0:
        return None
    return {
        "prefix": prefix,
        "target": target,
        "decimals": decimals,
        "use_commas": use_commas,
        "suffix": suffix,
        "is_year": (1500 <= target <= 2100 and decimals == 0 and not use_commas and not suffix.strip()),
    }


def _render_reel_sb_scene_html(
    sc: dict,
    seg_snippet: str,
    pal: dict,
    used_icons: set[tuple[str, str]],
    s_idx: int = 0,
    t_in: float = 0.0,
    t_out: float = 4.0,
) -> tuple[str, list[str], list[dict]]:
    stype = str(sc.get("type") or "spotlight").strip().lower()
    acc = str(sc.get("accent") or pal["accent"])
    title_txt = html.escape(_clean_cut(str(sc.get("title") or ""), 42))
    sub_txt = html.escape(_clean_cut(str(sc.get("subtitle") or ""), 72))
    sid = f"sc{s_idx}"
    inner_tweens: list[str] = []
    sfx_events: list[dict] = []
    scene_dur = max(1.2, t_out - t_in)

    if stype == "stat_card":
        ico = sc.get("icon") or ["flat-color-icons", "bullish"]
        svg, pk = inline_icon_svg("", size=112, force=(str(ico[0]), str(ico[1])))
        used_icons.add(pk)
        stat_raw = _clean_cut(str(sc.get("stat") or ""), 16)
        stat_fs = 116 if len(stat_raw) <= 7 else (88 if len(stat_raw) <= 11 else 70)
        stat = html.escape(stat_raw)
        counter = _parse_stat_counter(stat_raw)
        sfx_events.append({"t": round(t_in + 0.14, 3), "type": "pop", "vol": 0.34})
        inner_tweens.append(
            f'tl.fromTo("#{sid}-ring-arc", {{ strokeDashoffset: 478 }}, {{ strokeDashoffset: 0, duration: 0.85, ease: "power2.out" }}, {t_in + 0.08:.2f});'
        )
        inner_tweens.append(
            f'tl.fromTo("#{sid}-ico", {{ scale: 0.6, rotation: -10 }}, {{ scale: 1, rotation: 0, duration: 0.52, ease: "back.out(2.0)" }}, {t_in + 0.12:.2f});'
        )
        inner_tweens.append(
            f'tl.fromTo("#{sid}-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.72, ease: "power3.out" }}, {t_in + 0.25:.2f});'
        )
        inner_tweens.append(
            f'tl.fromTo("#{sid}-pill", {{ y: 18, opacity: 0, scale: 0.92 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.42, ease: "back.out(1.7)" }}, {t_in + 0.45:.2f});'
        )
        if counter:
            start_val = max(0, int(counter["target"] - 40)) if counter["is_year"] else 0
            c_pref = json.dumps(counter["prefix"], ensure_ascii=False)
            c_suff = json.dumps(counter["suffix"], ensure_ascii=False)
            dec = int(counter["decimals"])
            use_c = "true" if counter["use_commas"] else "false"
            inner_tweens.append(
                f'{{ const _el = document.getElementById("{sid}-stat"); const _p = {{ v: {start_val} }}; '
                f'tl.to(_p, {{ v: {counter["target"]}, duration: 1.05, ease: "power2.out", '
                f'onUpdate: () => {{ if (!_el) return; let n = _p.v; '
                f'let s = {dec} > 0 ? n.toFixed({dec}) : String(Math.round(n)); '
                f'if ({use_c}) {{ const ps = s.split("."); ps[0] = ps[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ","); s = ps.join("."); }} '
                f'_el.textContent = {c_pref} + s + {c_suff}; }} }}, {t_in + 0.12:.2f}); }}'
            )
        card_html = f"""
      <div class="sbv-card sbv-v3" style="border-color:{acc};">
        <div class="sbv-ico-ring-wrap" style="width:168px;height:168px;">
          <svg class="sbv-ring-svg" viewBox="0 0 168 168" width="168" height="168">
            <circle cx="84" cy="84" r="76" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="6"/>
            <circle id="{sid}-ring-arc" cx="84" cy="84" r="76" fill="none" stroke="{acc}" stroke-width="6" stroke-linecap="round" stroke-dasharray="478" stroke-dashoffset="478" transform="rotate(-90 84 84)"/>
          </svg>
          <div id="{sid}-ico" class="sbv-ico-inner">{svg}</div>
        </div>
        <div id="{sid}-stat" class="sbv-stat" style="color:{acc};font-size:{stat_fs}px;">{stat}</div>
        <div id="{sid}-bar" class="sbv-accent-bar" style="background:linear-gradient(90deg,{acc},{pal['sub']});"></div>
        <h2 class="sbv-title">{title_txt}</h2>
        <div id="{sid}-pill" class="sbv-pill" style="border-color:{acc};color:{acc};">{sub_txt or html.escape(_trim_sentence_clean(seg_snippet, 72))}</div>
      </div>"""
        return card_html, inner_tweens, sfx_events

    if stype == "equation_triad":
        nodes = list(sc.get("nodes") or [])[:3]
        rows = []
        inner_tweens.append(
            f'tl.fromTo("#{sid}-head", {{ y: -16, opacity: 0, scale: 0.9 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.36, ease: "back.out(1.7)" }}, {t_in + 0.05:.2f});'
        )
        for idx, nd in enumerate(nodes):
            pk_nm = (str(nd.get("pack") or "flat-color-icons"), str(nd.get("icon") or "idea"))
            svg, _ = inline_icon_svg("", size=62, force=pk_nm)
            used_icons.add(pk_nm)
            nt = html.escape(_clean_cut(str(nd.get("title") or ""), 28))
            ns = html.escape(_clean_cut(str(nd.get("subtitle") or ""), 44))
            rows.append(
                f'<div id="{sid}-row-{idx}" class="sbv-row" style="border-color:{acc if idx != 1 else pal["accent"]};">'
                f'<div class="sbv-row-ico">{svg}</div>'
                f'<div class="sbv-row-txt"><strong>{nt}</strong><span>{ns}</span></div>'
                f'</div>'
            )
            rt = t_in + 0.16 + idx * 0.28
            x_off = -44 if idx % 2 == 0 else 44
            inner_tweens.append(
                f'tl.fromTo("#{sid}-row-{idx}", {{ x: {x_off}, opacity: 0, scale: 0.94 }}, {{ x: 0, opacity: 1, scale: 1, duration: 0.44, ease: "back.out(1.55)" }}, {rt:.2f});'
            )
            if idx >= 1:
                sfx_events.append({"t": round(rt, 3), "type": "tick", "vol": 0.26})
            if idx < len(nodes) - 1:
                rows.append(f'<div id="{sid}-plus-{idx}" class="sbv-plus" style="color:{acc};">+</div>')
                inner_tweens.append(
                    f'tl.fromTo("#{sid}-plus-{idx}", {{ scale: 0, opacity: 0, rotation: -45 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.26, ease: "back.out(2.2)" }}, {rt + 0.14:.2f});'
                )
        card_html = f"""
      <div class="sbv-panel sbv-v3" style="border-color:{acc};">
        <div id="{sid}-head" class="sbv-head" style="color:{acc};border-color:{acc};">{title_txt}</div>
        <div class="sbv-stack">{"".join(rows)}</div>
      </div>"""
        return card_html, inner_tweens, sfx_events

    if stype == "before_after":
        left = sc.get("left") or {"pack": "flat-color-icons", "icon": "factory", "title": "Antes", "subtitle": ""}
        right = sc.get("right") or {"pack": "noto", "icon": "rocket", "title": "Después", "subtitle": ""}
        l_svg, l_k = inline_icon_svg("", size=94, force=(str(left.get("pack", "flat-color-icons")), str(left.get("icon", "factory"))))
        r_svg, r_k = inline_icon_svg("", size=94, force=(str(right.get("pack", "noto")), str(right.get("icon", "rocket"))))
        used_icons.update([l_k, r_k])
        inner_tweens.extend([
            f'tl.fromTo("#{sid}-left", {{ x: -56, opacity: 0, scale: 0.92 }}, {{ x: 0, opacity: 1, scale: 1, duration: 0.44, ease: "power3.out" }}, {t_in + 0.10:.2f});',
            f'tl.fromTo("#{sid}-arrow", {{ scale: 0.2, opacity: 0, rotation: -60 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.34, ease: "back.out(2.2)" }}, {t_in + 0.38:.2f});',
            f'tl.fromTo("#{sid}-right", {{ x: 56, opacity: 0, scale: 0.92 }}, {{ x: 0, opacity: 1, scale: 1.03, duration: 0.44, ease: "back.out(1.8)" }}, {t_in + 0.50:.2f});',
            f'tl.to("#{sid}-right", {{ scale: 1.0, duration: 0.28, ease: "sine.inOut" }}, {t_in + 0.94:.2f});',
            f'tl.fromTo("#{sid}-cap", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.38 }}, {t_in + 0.62:.2f});',
        ])
        sfx_events.append({"t": round(t_in + 0.50, 3), "type": "pop", "vol": 0.32})
        card_html = f"""
      <div class="sbv-panel sbv-v3" style="border-color:{acc};">
        <div class="sbv-head" style="color:{acc};border-color:{acc};">{title_txt}</div>
        <div class="sbv-ba-row">
          <div id="{sid}-left" class="sbv-ba-box old">
            {l_svg}
            <strong>{html.escape(_clean_cut(str(left.get("title", "")), 26))}</strong>
            <span>{html.escape(_clean_cut(str(left.get("subtitle", "")), 38))}</span>
          </div>
          <div id="{sid}-arrow" class="sbv-arrow" style="color:{acc};border-color:{acc};">→</div>
          <div id="{sid}-right" class="sbv-ba-box new" style="border-color:{acc};box-shadow:0 0 34px rgba(56,189,248,0.22);">
            {r_svg}
            <strong>{html.escape(_clean_cut(str(right.get("title", "")), 26))}</strong>
            <span style="color:{acc};">{html.escape(_clean_cut(str(right.get("subtitle", "")), 38))}</span>
          </div>
        </div>
        <div id="{sid}-cap" class="sbv-caption">{html.escape(_trim_sentence_clean(seg_snippet, 92))}</div>
      </div>"""
        return card_html, inner_tweens, sfx_events

    if stype == "device_grid":
        items = list(sc.get("items") or [])[:4]
        tiles = []
        for idx, it in enumerate(items):
            if isinstance(it, dict):
                pk_nm, lbl = (str(it.get("pack", "flat-color-icons")), str(it.get("icon", "idea"))), str(it.get("label", ""))
            else:
                pk_nm, lbl = (str(it[0]), str(it[1])), str(it[2])
            svg, _ = inline_icon_svg("", size=84, force=pk_nm)
            used_icons.add(pk_nm)
            tiles.append(
                f'<div id="{sid}-tile-{idx}" class="sbv-tile" style="border-color:{acc};">{svg}<span>{html.escape(_clean_cut(lbl, 24))}</span></div>'
            )
            rt = t_in + 0.10 + idx * 0.13
            inner_tweens.append(
                f'tl.fromTo("#{sid}-tile-{idx}", {{ scale: 0.72, y: 24, opacity: 0 }}, {{ scale: 1, y: 0, opacity: 1, duration: 0.38, ease: "back.out(1.75)" }}, {rt:.2f});'
            )
        if items:
            sfx_events.append({"t": round(t_in + 0.16, 3), "type": "tick", "vol": 0.22})
            # Spotlight secuencial a lo largo de la escena para mantener dinamismo vivo
            avail = max(1.0, scene_dur - 0.9)
            step = avail / len(items)
            for idx in range(len(items)):
                st_p = t_in + 0.72 + idx * step
                if st_p + 0.45 < t_out - 0.2:
                    inner_tweens.append(
                        f'tl.to("#{sid}-tile-{idx}", {{ scale: 1.055, boxShadow: "0 0 32px rgba(250,204,21,0.34)", duration: 0.24, ease: "power2.out" }}, {st_p:.2f});'
                    )
                    inner_tweens.append(
                        f'tl.to("#{sid}-tile-{idx}", {{ scale: 1.0, boxShadow: "0 14px 32px rgba(0,0,0,0.38)", duration: 0.30, ease: "sine.inOut" }}, {min(t_out - 0.25, st_p + step * 0.65):.2f});'
                    )
        card_html = f"""
      <div class="sbv-panel sbv-v3" style="border-color:{acc};">
        <div class="sbv-head" style="color:{acc};border-color:{acc};">{title_txt}</div>
        <div class="sbv-grid4">{"".join(tiles)}</div>
      </div>"""
        return card_html, inner_tweens, sfx_events

    # Default spotlight
    ico = sc.get("icon") or ["flat-color-icons", "idea"]
    svg, pk = inline_icon_svg("", size=132, force=(str(ico[0]), str(ico[1])))
    used_icons.add(pk)
    inner_tweens.extend([
        f'tl.fromTo("#{sid}-ring-arc", {{ strokeDashoffset: 534 }}, {{ strokeDashoffset: 0, duration: 0.85, ease: "power2.out" }}, {t_in + 0.08:.2f});',
        f'tl.fromTo("#{sid}-ico", {{ scale: 0.65, y: 12 }}, {{ scale: 1, y: 0, duration: 0.50, ease: "back.out(1.9)" }}, {t_in + 0.12:.2f});',
        f'tl.to("#{sid}-ico", {{ y: -8, duration: {max(0.8, scene_dur * 0.45):.2f}, ease: "sine.inOut" }}, {t_in + 0.65:.2f});',
        f'tl.fromTo("#{sid}-title", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, {t_in + 0.22:.2f});',
        f'tl.fromTo("#{sid}-pill", {{ scale: 0.86, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.36, ease: "back.out(1.8)" }}, {t_in + 0.38:.2f});',
    ])
    card_html = f"""
      <div class="sbv-card sbv-v3" style="border-color:{acc};">
        <div class="sbv-ico-ring-wrap" style="width:186px;height:186px;">
          <svg class="sbv-ring-svg" viewBox="0 0 186 186" width="186" height="186">
            <circle cx="93" cy="93" r="85" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="6"/>
            <circle id="{sid}-ring-arc" cx="93" cy="93" r="85" fill="none" stroke="{acc}" stroke-width="6" stroke-linecap="round" stroke-dasharray="534" stroke-dashoffset="534" transform="rotate(-90 93 93)"/>
          </svg>
          <div id="{sid}-ico" class="sbv-ico-inner">{svg}</div>
        </div>
        <h2 id="{sid}-title" class="sbv-title">{title_txt}</h2>
        {f'<div id="{sid}-pill" class="sbv-pill" style="border-color:{acc};color:{acc};">{sub_txt}</div>' if sub_txt else ''}
        <p class="sbv-caption">{html.escape(_trim_sentence_clean(seg_snippet, 96))}</p>
      </div>"""
    return card_html, inner_tweens, sfx_events


def _render_reel_spoken_fallback_html(
    seg_idx: int,
    seg_text: str,
    pal: dict,
    used_icons: set[tuple[str, str]],
    t_in: float = 0.0,
    t_out: float = 4.0,
) -> tuple[str, list[str], list[dict]]:
    hits = _match_all_rules(seg_text)
    if hits:
        label = re.split(r"\s+y\s+|\s*·\s*", hits[0][2])[0].strip()[:26]
        acc = hits[0][3]
    else:
        label = f"Clave 0{seg_idx + 1}"
        acc = pal["sub"] if seg_idx % 2 == 0 else pal["accent"]
    svg, chosen = inline_icon_svg(seg_text, size=128, fallback=("flat-color-icons", "idea"), avoid=used_icons)
    used_icons.add(chosen)
    snippet = seg_text.strip()
    if len(snippet) > 96:
        snippet = snippet[:95].rsplit(" ", 1)[0] + "…"
    sid = f"scf{seg_idx}"
    inner_tweens = [
        f'tl.fromTo("#{sid}-ring-arc", {{ strokeDashoffset: 534 }}, {{ strokeDashoffset: 0, duration: 0.85, ease: "power2.out" }}, {t_in + 0.08:.2f});',
        f'tl.fromTo("#{sid}-ico", {{ scale: 0.7 }}, {{ scale: 1, duration: 0.48, ease: "back.out(1.9)" }}, {t_in + 0.12:.2f});',
        f'tl.fromTo("#{sid}-txt", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42 }}, {t_in + 0.28:.2f});',
    ]
    card_html = f"""
      <div class="sbv-card sbv-v3" style="border-color:{acc};">
        <div class="sbv-ico-ring-wrap" style="width:186px;height:186px;">
          <svg class="sbv-ring-svg" viewBox="0 0 186 186" width="186" height="186">
            <circle cx="93" cy="93" r="85" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="6"/>
            <circle id="{sid}-ring-arc" cx="93" cy="93" r="85" fill="none" stroke="{acc}" stroke-width="6" stroke-linecap="round" stroke-dasharray="534" stroke-dashoffset="534" transform="rotate(-90 93 93)"/>
          </svg>
          <div id="{sid}-ico" class="sbv-ico-inner">{svg}</div>
        </div>
        <div class="sbv-head" style="color:{acc};border-color:{acc};">{html.escape(label)}</div>
        <p id="{sid}-txt" class="sbv-spoken">{html.escape(snippet)}</p>
      </div>"""
    return card_html, inner_tweens, []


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
    t_len = len(official_title_raw)
    h1_size = 52 if t_len <= 36 else (40 if t_len <= 64 else 35)
    stage_top = 516 if t_len <= 36 else 548
    stage_h = 740 if t_len <= 36 else 710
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
    cta_diploma_svg, _ = inline_icon_svg("diploma", size=96, force=("flat-color-icons", "diploma-2"))

    # Whole-sentence audio-synced scene boundaries (NEVER splits a sentence mid-phrase!)
    vtt_sents = parse_vtt_sentences(vtt_file)
    t_cta = None
    for st_s, _en_s, s_txt in vtt_sents:
        if re.search(r"escucha este m[oó]dulo|valida lo que aprendiste|certif[ií]cate como", s_txt, re.IGNORECASE):
            t_cta = round(float(st_s), 2)
            break
    if t_cta is None:
        for ch in chunks:
            if re.search(r"escucha este m[oó]dulo|valida lo que aprendiste|certif[ií]cate como", " ".join(ch["words"]), re.IGNORECASE):
                t_cta = round(float(ch["start"]), 2)
                break
    if t_cta is None or t_cta < dur * 0.55 or t_cta > dur - 2.0:
        t_cta = round(dur * 0.84, 2)

    pre_cta_sents = [s for s in vtt_sents if s[0] < t_cta - 0.1]
    if not pre_cta_sents and content_sentences:
        seg_est = t_cta / len(content_sentences)
        pre_cta_sents = [(round(i * seg_est, 2), round((i + 1) * seg_est, 2), s) for i, s in enumerate(content_sentences)]

    n_scenes = min(5, max(1, len(pre_cta_sents)))
    # Balanced contiguous grouping of WHOLE sentences by duration
    sent_groups: list[list[tuple[float, float, str]]] = []
    if n_scenes == 1:
        sent_groups = [pre_cta_sents]
    else:
        cuts = [0]
        total_pre = max(1.0, t_cta)
        for k in range(1, n_scenes):
            target = (total_pre * k) / n_scenes
            lo = cuts[-1] + 1
            hi = len(pre_cta_sents) - (n_scenes - k)
            if lo >= hi:
                cuts.append(lo)
            else:
                best_idx = min(range(lo, hi + 1), key=lambda i: abs(pre_cta_sents[i][0] - target))
                cuts.append(best_idx)
        cuts.append(len(pre_cta_sents))
        for k in range(n_scenes):
            sent_groups.append(pre_cta_sents[cuts[k]:cuts[k + 1]])

    # Build exact chronological scene intervals [st, en] staying visible until Dalia finishes!
    scene_intervals: list[tuple[float, float]] = []
    for k in range(n_scenes):
        st_k = 0.0 if k == 0 else round(float(sent_groups[k][0][0]), 2)
        en_k = t_cta if k == n_scenes - 1 else round(float(sent_groups[k + 1][0][0]), 2)
        scene_intervals.append((st_k, max(st_k + 0.8, en_k)))
    t5 = t_cta

    # Build audio-synced v3 Pro scenes directly from Storyboard JSON + micro-animations + SFX events
    sb_scenes = _load_module_storyboard(mod_id_raw)
    used_sb: set[int] = set()
    used_reel_icos: set[tuple[str, str]] = set()
    scene_nodes_html: list[str] = []
    scene_tweens: list[str] = []
    sfx_events: list[dict] = []
    entrances = [
        ("scale: 0.88, y: 42", "scale: 1, y: 0", "scale: 1.07, y: -18"),
        ("x: 78, scale: 0.92", "x: 0, scale: 1", "x: -66, scale: 1.04"),
        ("scale: 0.85, y: 26", "scale: 1, y: 0", "scale: 1.08, y: -20"),
        ("x: -78, scale: 0.92", "x: 0, scale: 1", "scale: 1.05, y: -14"),
        ("y: 44, scale: 0.88", "y: 0, scale: 1", "scale: 1.06, y: -20"),
    ]
    for s_idx, grp in enumerate(sent_groups):
        st_s, en_s = scene_intervals[s_idx]
        seg_text = " ".join(s[2] for s in grp).strip()
        # NEVER clip the start of a sentence — always start cleanly at word 1 of the first complete sentence!
        seg_snippet = _trim_sentence_clean(grp[0][2], max_chars=108)
        t_in = 0.12 if s_idx == 0 else st_s
        t_out = max(t_in + 0.55, round(en_s - 0.22, 2))
        if s_idx > 0:
            sfx_events.append({"t": round(max(0.0, t_in - 0.08), 3), "type": "whoosh", "vol": 0.30})
        picked_i, picked_sc = _pick_best_sb_scene(seg_text, sb_scenes, used_sb, s_idx)
        if picked_sc is not None and picked_i is not None:
            used_sb.add(picked_i)
            sc_html, inner_tw, sc_sfx = _render_reel_sb_scene_html(
                picked_sc, seg_snippet, pal, used_reel_icos, s_idx=s_idx, t_in=t_in, t_out=t_out
            )
        else:
            sc_html, inner_tw, sc_sfx = _render_reel_spoken_fallback_html(
                s_idx, seg_snippet, pal, used_reel_icos, t_in=t_in, t_out=t_out
            )
        sfx_events.extend(sc_sfx)
        scene_nodes_html.append(
            f'    <!-- SCENE {s_idx + 1} ({st_s} -> {en_s}s): v3 Pro whole-sentence synced -->\n'
            f'    <div class="scene" id="scene-{s_idx + 1}">{sc_html}</div>'
        )
        in_from, in_to, out_to = entrances[s_idx % len(entrances)]
        scene_tweens.append(
            f'tl.fromTo("#scene-{s_idx + 1}", {{ opacity: 0, {in_from} }}, {{ opacity: 1, {in_to}, duration: 0.42, ease: "back.out(1.6)" }}, {t_in:.2f});'
        )
        # Subtle Ken Burns camera push across the active scene duration
        if t_out - t_in > 1.2:
            scene_tweens.append(
                f'tl.to("#scene-{s_idx + 1}", {{ scale: 1.032, duration: {max(0.6, t_out - t_in - 0.45):.2f}, ease: "sine.inOut" }}, {t_in + 0.44:.2f});'
            )
        scene_tweens.extend(inner_tw)
        scene_tweens.append(
            f'tl.to("#scene-{s_idx + 1}", {{ opacity: 0, {out_to}, duration: 0.22 }}, {t_out:.2f});'
        )

    # CTA SFX cues: subtle riser right before transition + warm maj9 chime on diploma pop
    if t5 > 0.7:
        sfx_events.append({"t": round(t5 - 0.50, 3), "type": "riser", "vol": 0.24})
    sfx_events.append({"t": round(t5 + 0.18, 3), "type": "chime", "vol": 0.34})

    # Living topic-matched animated STEM background SVG layer
    ambient_blob = f"{mod_id_raw} {title_raw} {hook_raw} {' '.join(content_sentences)}"
    ambient_svg_html, ambient_tweens = build_topic_ambient_svg(mod_id_raw, ambient_blob, pal, dur)

    # Copy audio into project dir
    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    # Pre-render word-by-word kinetic Highlight-Pop caption chunks
    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.14, min(dur, float(ch["end"])))
        words = list(ch["words"])
        word_spans = [
            f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>'
            for wi, w in enumerate(words)
        ]
        caption_nodes.append(f'<div class="caption-text" id="cap-{i}">{" ".join(word_spans)}</div>')
        fi = min(0.08, (en - st) * 0.24)
        fo = min(0.07, (en - st) * 0.20)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 20, scale: 0.90 }}, '
            f'{{ opacity: 1, y: 0, scale: 1.0, duration: {fi:.3f}, ease: "back.out(1.8)" }}, {st:.3f});'
        )
        # Sequential per-word highlight-pop proportional to word length
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        c_span = max(0.14, en - st)
        for wi, w in enumerate(words):
            w_dur = c_span * (max(2, len(w)) / total_chars)
            pop_in = min(0.07, w_dur * 0.35)
            pop_out = min(0.08, w_dur * 0.30)
            caption_tweens.append(
                f'tl.to("#cap-{i}-w-{wi}", {{ color: "{pal["accent"]}", scale: 1.16, y: -4, duration: {pop_in:.3f}, ease: "back.out(2.2)" }}, {w_cur:.3f});'
            )
            if wi < len(words) - 1:
                caption_tweens.append(
                    f'tl.to("#cap-{i}-w-{wi}", {{ color: "#ffffff", scale: 1.0, y: 0, duration: {pop_out:.3f} }}, {max(w_cur + pop_in, w_cur + w_dur - pop_out * 0.4):.3f});'
                )
            w_cur += w_dur
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -10, scale: 0.96, duration: {fo:.3f} }}, {max(st + fi, en - fo):.3f});'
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

    # Expressive mascot motion: visible in Hook (0..hook_end) & CTA finale (t5..dur) so middle diagrams breathe!
    hook_end = min(3.4, scene_intervals[0][1] if scene_intervals else 3.4)
    mascot_tweens = [
        'tl.fromTo("#mascot", { y: 120, opacity: 0, scale: 0.8 }, { y: 0, opacity: 1, scale: 1, duration: 0.65, ease: "back.out(1.7)" }, 0.1);',
    ]
    if t5 > hook_end + 1.5:
        mascot_tweens.append(f'tl.to("#mascot", {{ y: 95, opacity: 0, scale: 0.86, duration: 0.45, ease: "power2.in" }}, {hook_end:.2f});')
        mascot_tweens.append(f'tl.fromTo("#mascot", {{ y: 95, opacity: 0, scale: 0.82 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "back.out(1.7)" }}, {t5:.2f});')
    s = 0.8
    idx_wave = 0
    while s + 1.8 <= dur:
        if s < hook_end or s >= t5 - 0.1:
            tilt = -4 if idx_wave % 2 == 0 else 4
            mascot_tweens.append(f'tl.to("#mascot", {{ y: -16, rotation: {tilt}, duration: 0.9, ease: "sine.inOut" }}, {s:.2f});')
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

    # 2nd monito: Bot Tutor IA (Hook & CTA only)
    bot_tweens = [
        'tl.fromTo("#bot-mascot", { y: 90, opacity: 0, scale: 0.72 }, { y: 0, opacity: 1, scale: 1, duration: 0.65, ease: "back.out(1.7)" }, 0.35);',
    ]
    if t5 > hook_end + 1.5:
        bot_tweens.append(f'tl.to("#bot-mascot", {{ y: 90, opacity: 0, scale: 0.80, duration: 0.45, ease: "power2.in" }}, {hook_end:.2f});')
        bot_tweens.append(f'tl.fromTo("#bot-mascot", {{ y: 90, opacity: 0, scale: 0.76 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.52, ease: "back.out(1.7)" }}, {t5 + 0.12:.2f});')
    bs = 1.0
    b_idx = 0
    while bs + 2.0 <= dur:
        if bs < hook_end or bs >= t5 - 0.1:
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

    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        import shutil as _shutil
        _shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
        gsap_script_tag = '<script src="./gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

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
    font-size: {h1_size}px; font-weight: 900; line-height: 1.08; letter-spacing: -0.025em;
    text-shadow: 0 10px 30px rgba(0,0,0,0.5);
  }}
  .headline .sub {{
    margin-top: 10px; padding: 0 36px; font-size: 25px; color: {pal["sub"]}; font-style: italic; font-weight: 600; line-height: 1.28;
  }}

  /* Stage for kinetic v3 Pro scenes (expanded safe zone) */
  .amb-stem {{
    position: absolute; left: 0; top: 430px; width: 1080px; height: 960px;
    z-index: 3; pointer-events: none; opacity: 0.34;
  }}
  #camera-rig {{
    position: absolute; inset: 0; transform-origin: 540px 880px; z-index: 12;
  }}
  .stage {{
    position: absolute; top: {stage_top}px; left: 48px; right: 48px; height: {stage_h}px; z-index: 12;
  }}
  /* Audio-synced Storyboard Vertical Cards (v3 Pro 2.5D glass) */
  .sbv-card, .sbv-panel {{
    width: 940px; border-radius: 34px; padding: 38px 34px;
    background: linear-gradient(155deg, rgba(15, 23, 42, 0.94), rgba(9, 14, 28, 0.92));
    border: 2.5px solid {pal["border"]};
    box-shadow: 0 36px 96px rgba(0,0,0,0.62), inset 0 1px 0 rgba(255,255,255,0.16);
    text-align: center;
    display: flex; flex-direction: column; align-items: center; gap: 16px;
  }}
  .sbv-ico-ring-wrap {{
    position: relative; display: flex; align-items: center; justify-content: center;
    border-radius: 999px;
    background: radial-gradient(circle, rgba(250,204,21,0.18), rgba(56,189,248,0.06));
    box-shadow: 0 20px 50px rgba(0,0,0,0.48);
  }}
  .sbv-ring-svg {{ position: absolute; inset: 0; pointer-events: none; }}
  .sbv-ico-inner {{ position: relative; display: flex; align-items: center; justify-content: center; z-index: 2; }}
  .sbv-accent-bar {{
    width: 220px; height: 7px; border-radius: 999px;
    transform-origin: center center; transform: scaleX(0);
    box-shadow: 0 0 18px rgba(56,189,248,0.45);
  }}
  .sbv-ico-ring {{
    width: 170px; height: 170px; border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(250,204,21,0.18), rgba(56,189,248,0.08));
    border: 3px solid {pal["accent"]};
    box-shadow: 0 18px 44px rgba(0,0,0,0.45);
  }}
  .sbv-head {{
    display: inline-block; padding: 8px 26px; border-radius: 999px;
    background: rgba(15,23,42,0.95); border: 2px solid {pal["accent"]};
    font-size: 24px; font-weight: 900; letter-spacing: 0.04em; text-transform: uppercase;
  }}
  .sbv-title {{ font-size: 42px; font-weight: 900; line-height: 1.14; color: #f8fafc; }}
  .sbv-stat {{ font-size: 112px; font-weight: 900; line-height: 0.95; letter-spacing: -0.03em; }}
  .sbv-pill {{
    display: inline-block; padding: 10px 24px; border-radius: 999px;
    background: rgba(15,23,42,0.95); border: 2px solid {pal["accent"]};
    font-size: 23px; font-weight: 800; line-height: 1.25;
  }}
  .sbv-caption {{ font-size: 24px; font-weight: 600; color: #cbd5e1; line-height: 1.3; max-width: 820px; }}
  .sbv-spoken {{ font-size: 33px; font-weight: 800; color: #f8fafc; line-height: 1.28; max-width: 800px; }}
  .sbv-stack {{ width: 100%; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
  .sbv-row {{
    width: 100%; display: flex; align-items: center; gap: 20px; text-align: left;
    padding: 16px 24px; border-radius: 22px;
    background: rgba(30, 41, 59, 0.85); border: 2px solid {pal["sub"]};
  }}
  .sbv-row-ico {{ width: 70px; height: 70px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .sbv-row-txt {{ display: flex; flex-direction: column; gap: 3px; }}
  .sbv-row-txt strong {{ font-size: 29px; font-weight: 800; color: #f8fafc; }}
  .sbv-row-txt span {{ font-size: 22px; font-weight: 600; color: #cbd5e1; }}
  .sbv-plus {{ font-size: 30px; font-weight: 900; line-height: 1; }}
  .sbv-ba-row {{ width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 16px; }}
  .sbv-ba-box {{
    flex: 1; min-height: 300px; border-radius: 24px; padding: 24px 16px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;
    background: rgba(30, 41, 59, 0.86); border: 2.5px solid #94a3b8;
  }}
  .sbv-ba-box strong {{ font-size: 26px; font-weight: 800; color: #f8fafc; }}
  .sbv-ba-box span {{ font-size: 20px; font-weight: 600; color: #cbd5e1; }}
  .sbv-arrow {{
    width: 58px; height: 58px; border-radius: 999px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: #0f172a; border: 3px solid {pal["accent"]}; font-size: 34px; font-weight: 900;
  }}
  .sbv-grid4 {{ width: 100%; display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .sbv-tile {{
    min-height: 196px; border-radius: 22px; padding: 18px 14px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;
    background: rgba(30, 41, 59, 0.86); border: 2.5px solid {pal["sub"]};
  }}
  .sbv-tile span {{ font-size: 22px; font-weight: 800; color: #f8fafc; line-height: 1.18; }}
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
  .caption-text .cw {{ display: inline-block; transform-origin: center bottom; color: #ffffff; }}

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

  <!-- Living topic-matched STEM procedural background -->
  {ambient_svg_html}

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

  <div id="camera-rig">
  <div class="stage">
{chr(10).join(scene_nodes_html)}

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

  // Living STEM background SVG
  {chr(10).join("  " + ln for ln in ambient_tweens)}

  // Floating orbs & waveform
  {chr(10).join("  " + ln for ln in particle_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}

  // Countdown numbers
  {chr(10).join("  " + ln for ln in timer_tweens)}

  // Expressive mascots & floating STEM props
  {chr(10).join("  " + ln for ln in mascot_tweens)}
  {chr(10).join("  " + ln for ln in bot_tweens)}
  {chr(10).join("  " + ln for ln in prop_tweens)}

  // WHOLE-SENTENCE AUDIO-SYNCED SCENES (1..{n_scenes})
  {chr(10).join("  " + ln for ln in scene_tweens)}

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
    events_payload = {"duration": dur, "events": sorted(sfx_events, key=lambda e: float(e.get("t", 0.0)))}
    (project_dir / "scene_events.json").write_text(json.dumps(events_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_html
