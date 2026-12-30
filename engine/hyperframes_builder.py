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

from cinema_scenes_v4 import build_hero_illustration_svg, build_v4_mascots_html_and_tweens
from dark_editorial_hybrid_builder import build_dark_editorial_hybrid_project
from light_editorial_builder import build_light_editorial_project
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


def parse_vtt_chunks_punchy(vtt_path: Path, max_words: int = 2, max_chars: int = 15) -> list[dict]:
    """Divide VTT en chunks ultra-punchy de 1–2 palabras (<= max_chars) para subtítulos gigantes 3×."""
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
        if not words:
            continue
        groups: list[list[str]] = []
        cur_g: list[str] = []
        for w in words:
            if not cur_g:
                cur_g = [w]
                if len(w) >= 10:
                    groups.append(cur_g)
                    cur_g = []
            elif len(cur_g) < max_words and len(" ".join(cur_g + [w])) <= max_chars:
                cur_g.append(w)
            else:
                groups.append(cur_g)
                cur_g = [w]
                if len(w) >= 10:
                    groups.append(cur_g)
                    cur_g = []
        if cur_g:
            groups.append(cur_g)

        dur = max(0.24, e_sec - s_sec)
        total_wt = max(1, sum(max(2, len(w)) for g in groups for w in g))
        cur = s_sec
        for g in groups:
            g_wt = sum(max(2, len(w)) for w in g)
            g_dur = dur * (g_wt / total_wt)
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

CINEMA_MOODS = [
    {"name": "midnight-abyss", "bg": "radial-gradient(920px 760px at 50% 34%, #17306b 0%, #091229 56%, #04070f 100%)", "streak": "#38bdf8", "glow": "#2563eb"},
    {"name": "blueprint-teal", "bg": "radial-gradient(920px 760px at 26% 30%, #0e5a6e 0%, #062235 55%, #030b14 100%)", "streak": "#22d3ee", "glow": "#0891b2"},
    {"name": "amethyst-nebula", "bg": "radial-gradient(920px 760px at 74% 32%, #4c1d95 0%, #1e103d 56%, #070512 100%)", "streak": "#c4b5fd", "glow": "#7c3aed"},
    {"name": "obsidian-amber", "bg": "radial-gradient(920px 760px at 50% 36%, #5a3808 0%, #1f1407 58%, #070503 100%)", "streak": "#facc15", "glow": "#d97706"},
    {"name": "quantum-emerald", "bg": "radial-gradient(920px 760px at 32% 38%, #065f46 0%, #05251f 58%, #020c0b 100%)", "streak": "#34d399", "glow": "#059669"},
]


def _render_v4_cinema_scene(
    s_idx: int,
    sc: dict | None,
    seg_text: str,
    seg_snippet: str,
    title_raw: str,
    mod_id_raw: str,
    pal: dict,
    used_icons: set[tuple[str, str]],
    t_in: float,
    t_out: float,
    used_heroes: set[str] | None = None,
    hero_img_rel: str | None = None,
) -> tuple[str, list[str], list[dict]]:
    """Genera una escena editorial full-canvas v4 Cinema (cero cajas PowerPoint repetitivas)."""
    sid = f"v4s{s_idx}"
    scene_dur = max(1.4, t_out - t_in)
    tw: list[str] = []
    sfx: list[dict] = []
    acc = str((sc or {}).get("accent") or pal["accent"])
    sub = pal["sub"]

    # Modo híbrido con tarjetas 3D futuristas Blender 5.0.1 (48 TAA) dentro del estilo producción v4 Cinema
    if hero_img_rel:
        tw.append(f'tl.fromTo("#{sid}-img", {{ scale: 1.00 }}, {{ scale: 1.08, duration: {scene_dur:.2f}, ease: "sine.inOut" }}, {t_in:.2f});')
        tw.append(f'tl.fromTo("#{sid}-sheen", {{ x: -960, opacity: 0.0 }}, {{ x: 960, opacity: 0.42, duration: 1.9, ease: "power2.inOut" }}, {t_in + 0.35:.2f});')
        if s_idx == 0:
            hook_headline = html.escape(_clean_cut(title_raw, 62))
            sub_line = html.escape(_clean_cut(seg_snippet, 88))
            sfx.append({"t": round(t_in + 0.08, 3), "type": "impact", "vol": 0.42})
            tw.extend([
                f'tl.fromTo("#{sid}-kicker", {{ y: -18, opacity: 0, scale: 0.92 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.65, ease: "power2.out" }}, {t_in + 0.10:.2f});',
                f'tl.fromTo("#{sid}-frame", {{ y: 34, opacity: 0, scale: 0.94 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.85, ease: "power2.out" }}, {t_in + 0.14:.2f});',
                f'tl.fromTo("#{sid}-h1", {{ clipPath: "inset(0 0 100% 0)", y: 24 }}, {{ clipPath: "inset(0 0 0% 0)", y: 0, duration: 0.78, ease: "power2.out" }}, {t_in + 0.36:.2f});',
                f'tl.fromTo("#{sid}-ul", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.78, ease: "power2.out" }}, {t_in + 0.72:.2f});',
                f'tl.fromTo("#{sid}-sub", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.68, ease: "power2.out" }}, {t_in + 0.92:.2f});',
            ])
            body = f"""
      <div class="v4-hook-layout">
        <div id="{sid}-kicker" class="v4-kicker" style="color:{acc};border-color:{acc};">MÓDULO {html.escape(mod_id_raw)} · IDEA CLAVE</div>
        <div id="{sid}-frame" class="v4-3d-frame" style="border-color:{sub};">
          <img id="{sid}-img" class="v4-3d-img" src="{html.escape(hero_img_rel)}" alt="" />
          <div id="{sid}-sheen" class="v4-3d-sheen"></div>
        </div>
        <h1 id="{sid}-h1" class="v4-hook-h1">{hook_headline}</h1>
        <div id="{sid}-ul" class="v4-underline" style="background:linear-gradient(90deg,{acc},{sub});"></div>
        <p id="{sid}-sub" class="v4-hook-sub">{sub_line}</p>
      </div>"""
            return body, tw, sfx

        if s_idx == 1:
            steps = [
                ("01", "Observación", "Detecta patrones y preguntas", "#38bdf8"),
                ("02", "Hipótesis", "Plantea una idea comprobable", "#facc15"),
                ("03", "Experimentación", "Compara grupo control vs. prueba", "#c4b5fd"),
                ("04", "Validación", "Mide datos antes de concluir", "#34d399"),
            ]
            step_cards = []
            for idx, (num, nm, desc, col_s) in enumerate(steps):
                rt = t_in + 0.42 + idx * 0.55
                step_cards.append(f"""
          <div id="{sid}-st-{idx}" class="v4-step-card" style="border-color:{col_s};">
            <span class="v4-step-num" style="background:{col_s};color:#060a14;">{num}</span>
            <div class="v4-step-txt">
              <strong style="color:{col_s};">{html.escape(nm)}</strong>
              <span>{html.escape(desc)}</span>
            </div>
          </div>""")
                tw.append(
                    f'tl.fromTo("#{sid}-st-{idx}", {{ y: 26, opacity: 0, scale: 0.94 }}, '
                    f'{{ y: 0, opacity: 1, scale: 1, duration: 0.68, ease: "power2.out" }}, {rt:.2f});'
                )
                sfx.append({"t": round(rt, 3), "type": "tick", "vol": 0.24})
            tw.extend([
                f'tl.fromTo("#{sid}-kicker", {{ y: -16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.64, ease: "power2.out" }}, {t_in + 0.14:.2f});',
                f'tl.fromTo("#{sid}-frame", {{ y: 30, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.80, ease: "power2.out" }}, {t_in + 0.20:.2f});',
            ])
            body = f"""
      <div class="v4-hook-layout">
        <div id="{sid}-kicker" class="v4-kicker" style="color:{acc};border-color:{acc};">MÉTODO CIENTÍFICO · 4 PASOS</div>
        <div id="{sid}-frame" class="v4-3d-frame compact" style="border-color:{acc};">
          <img id="{sid}-img" class="v4-3d-img" src="{html.escape(hero_img_rel)}" alt="" />
          <div id="{sid}-sheen" class="v4-3d-sheen"></div>
        </div>
        <div class="v4-steps-grid">{"".join(step_cards)}</div>
      </div>"""
            return body, tw, sfx

        if s_idx == 2:
            sfx.append({"t": round(t_in + 0.52, 3), "type": "impact", "vol": 0.30})
            tw.extend([
                f'tl.fromTo("#{sid}-head", {{ opacity: 0, y: -18 }}, {{ opacity: 1, y: 0, duration: 0.62, ease: "power2.out" }}, {t_in + 0.12:.2f});',
                f'tl.fromTo("#{sid}-frame", {{ y: 24, opacity: 0, scale: 0.95 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.78, ease: "power2.out" }}, {t_in + 0.20:.2f});',
                f'tl.fromTo("#{sid}-top", {{ x: -90, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.72, ease: "power2.out" }}, {t_in + 0.36:.2f});',
                f'tl.fromTo("#{sid}-slash", {{ scaleX: 0, rotation: -5 }}, {{ scaleX: 1, rotation: -5, duration: 0.68, ease: "power2.out" }}, {t_in + 0.62:.2f});',
                f'tl.fromTo("#{sid}-vs", {{ scale: 0.2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.62, ease: "power2.out" }}, {t_in + 0.72:.2f});',
                f'tl.fromTo("#{sid}-bot", {{ x: 90, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.74, ease: "power2.out" }}, {t_in + 0.80:.2f});',
            ])
            body = f"""
      <div class="v4-vs-layout compact">
        <div id="{sid}-head" class="v4-vs-title">¿Qué realmente se comprueba?</div>
        <div id="{sid}-frame" class="v4-3d-frame banner" style="border-color:{sub};">
          <img id="{sid}-img" class="v4-3d-img" src="{html.escape(hero_img_rel)}" alt="" />
          <div id="{sid}-sheen" class="v4-3d-sheen"></div>
        </div>
        <div id="{sid}-top" class="v4-vs-half old compact">
          <div class="v4-vs-txt">
            <span class="v4-vs-tag bad">✕ SOLO PARECE</span>
            <strong>Rumores y suposiciones</strong>
            <p>Opiniones sin evidencia repetible</p>
          </div>
        </div>
        <div class="v4-vs-divider compact">
          <div id="{sid}-slash" class="v4-vs-slash" style="background:linear-gradient(90deg,{acc},{sub});"></div>
          <div id="{sid}-vs" class="v4-vs-badge compact" style="background:{acc};color:#070b14;">VS</div>
        </div>
        <div id="{sid}-bot" class="v4-vs-half good compact" style="border-color:{acc};">
          <div class="v4-vs-txt">
            <span class="v4-vs-tag ok" style="color:{acc};">✓ SE COMPRUEBA</span>
            <strong>Datos y pruebas reales</strong>
            <p>Resultados medibles y replicables</p>
          </div>
        </div>
      </div>"""
            return body, tw, sfx

        # Scene 3+: Instruments / reliable tool showcase
        sfx.append({"t": round(t_in + 0.22, 3), "type": "pop", "vol": 0.28})
        ed_title = "La brújula real del conocimiento"
        ed_sub = html.escape(_trim_sentence_clean(seg_snippet, 92))
        tw.extend([
            f'tl.fromTo("#{sid}-bdg", {{ y: -16, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.62, ease: "power2.out" }}, {t_in + 0.14:.2f});',
            f'tl.fromTo("#{sid}-frame", {{ y: 32, opacity: 0, scale: 0.94 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.85, ease: "power2.out" }}, {t_in + 0.20:.2f});',
            f'tl.fromTo("#{sid}-t", {{ clipPath: "inset(0 0 100% 0)", y: 22 }}, {{ clipPath: "inset(0 0 0% 0)", y: 0, duration: 0.76, ease: "power2.out" }}, {t_in + 0.44:.2f});',
            f'tl.fromTo("#{sid}-p", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.68, ease: "power2.out" }}, {t_in + 0.72:.2f});',
        ])
        body = f"""
      <div class="v4-edit-layout">
        <div id="{sid}-bdg" class="v4-kicker" style="color:{acc};border-color:{acc};">HERRAMIENTA CONFIABLE</div>
        <div id="{sid}-frame" class="v4-3d-frame" style="border-color:{acc};">
          <img id="{sid}-img" class="v4-3d-img" src="{html.escape(hero_img_rel)}" alt="" />
          <div id="{sid}-sheen" class="v4-3d-sheen"></div>
        </div>
        <h2 id="{sid}-t" class="v4-edit-title">{ed_title}</h2>
        <p id="{sid}-p" class="v4-edit-sub">{ed_sub}</p>
      </div>"""
        return body, tw, sfx

    # Escena 0: Full-bleed Cinema Opener Hook con ilustración animada protagonista + mask reveal
    if s_idx == 0:
        hero_svg, hero_tw = build_hero_illustration_svg(
            f"{title_raw} {seg_text}", mod_id_raw, pal, s_idx=s_idx, t_in=t_in, t_out=t_out, avoid=used_heroes
        )
        tw.extend(hero_tw)
        hook_headline = html.escape(_clean_cut(title_raw, 66))
        sub_line = html.escape(_clean_cut(seg_snippet, 92))
        sfx.append({"t": round(t_in + 0.06, 3), "type": "impact", "vol": 0.42})
        tw.extend([
            f'tl.fromTo("#{sid}-kicker", {{ y: -18, opacity: 0, scale: 0.9 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.36, ease: "back.out(1.8)" }}, {t_in + 0.08:.2f});',
            f'tl.fromTo("#{sid}-h1", {{ clipPath: "inset(0 0 100% 0)", y: 26 }}, {{ clipPath: "inset(0 0 0% 0)", y: 0, duration: 0.56, ease: "power3.out" }}, {t_in + 0.20:.2f});',
            f'tl.fromTo("#{sid}-ul", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.55, ease: "power3.out" }}, {t_in + 0.52:.2f});',
            f'tl.fromTo("#{sid}-sub", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45 }}, {t_in + 0.72:.2f});',
        ])
        body = f"""
      <div class="v4-hook-layout">
        <div id="{sid}-kicker" class="v4-kicker" style="color:{acc};border-color:{acc};">MÓDULO {html.escape(mod_id_raw)} · IDEA CLAVE</div>
        <div class="v4-hero-wrap">{hero_svg}</div>
        <h1 id="{sid}-h1" class="v4-hook-h1">{hook_headline}</h1>
        <div id="{sid}-ul" class="v4-underline" style="background:linear-gradient(90deg,{acc},{sub});"></div>
        <p id="{sid}-sub" class="v4-hook-sub">{sub_line}</p>
      </div>"""
        return body, tw, sfx

    stype = str((sc or {}).get("type") or "spotlight").strip().lower()
    stitle = html.escape(_clean_cut(str((sc or {}).get("title") or ""), 44))
    ssub = html.escape(_clean_cut(str((sc or {}).get("subtitle") or ""), 78))

    # Layout A: Vertical Neon Spine Timeline (equation_triad)
    if stype == "equation_triad" and sc:
        nodes = list(sc.get("nodes") or [])[:3]
        rows_html = []
        for idx, nd in enumerate(nodes):
            pk_nm = (str(nd.get("pack") or "flat-color-icons"), str(nd.get("icon") or "idea"))
            svg, _ = inline_icon_svg("", size=66, force=pk_nm)
            used_icons.add(pk_nm)
            nt = html.escape(_clean_cut(str(nd.get("title") or ""), 28))
            ns = html.escape(_clean_cut(str(nd.get("subtitle") or ""), 46))
            dot_col = acc if idx == 1 else sub
            rows_html.append(f"""
          <div id="{sid}-row-{idx}" class="v4-tl-row">
            <div class="v4-tl-dot" style="border-color:{dot_col};box-shadow:0 0 24px {dot_col};">{svg}</div>
            <div class="v4-tl-txt">
              <span class="v4-tl-step" style="color:{dot_col};">PASO 0{idx + 1}</span>
              <strong>{nt}</strong>
              <span>{ns}</span>
            </div>
          </div>""")
            rt = t_in + 0.22 + idx * 0.34
            tw.append(
                f'tl.fromTo("#{sid}-row-{idx}", {{ x: {52 if idx % 2 == 0 else -52}, opacity: 0, scale: 0.92 }}, '
                f'{{ x: 0, opacity: 1, scale: 1, duration: 0.48, ease: "back.out(1.6)" }}, {rt:.2f});'
            )
            sfx.append({"t": round(rt, 3), "type": "tick", "vol": 0.28})
        tw.append(f'tl.fromTo("#{sid}-head", {{ y: -24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.40, ease: "power3.out" }}, {t_in + 0.08:.2f});')
        tw.append(f'tl.fromTo("#{sid}-spine", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 1.05, ease: "power2.out" }}, {t_in + 0.16:.2f});')
        body = f"""
      <div class="v4-tl-layout">
        <div id="{sid}-head" class="v4-sec-title" style="color:{acc};">{stitle}</div>
        <div class="v4-tl-wrap">
          <div id="{sid}-spine" class="v4-tl-spine" style="background:linear-gradient(180deg,{sub},{acc},{g2_col := pal["g2"]});"></div>
          {"".join(rows_html)}
        </div>
        <p class="v4-caption-line">{html.escape(_trim_sentence_clean(seg_snippet, 92))}</p>
      </div>"""
        return body, tw, sfx

    # Layout B: Full-Screen Diagonal Split VS (before_after)
    if stype == "before_after" and sc:
        left = sc.get("left") or {"pack": "flat-color-icons", "icon": "questions", "title": "Mito", "subtitle": ""}
        right = sc.get("right") or {"pack": "noto", "icon": "rocket", "title": "Ciencia", "subtitle": ""}
        l_svg, l_k = inline_icon_svg("", size=104, force=(str(left.get("pack", "flat-color-icons")), str(left.get("icon", "questions"))))
        r_svg, r_k = inline_icon_svg("", size=104, force=(str(right.get("pack", "noto")), str(right.get("icon", "rocket"))))
        used_icons.update([l_k, r_k])
        tw.extend([
            f'tl.fromTo("#{sid}-head", {{ opacity: 0, y: -22 }}, {{ opacity: 1, y: 0, duration: 0.36 }}, {t_in + 0.08:.2f});',
            f'tl.fromTo("#{sid}-top", {{ x: -160, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, {t_in + 0.12:.2f});',
            f'tl.fromTo("#{sid}-slash", {{ scaleX: 0, rotation: -8 }}, {{ scaleX: 1, rotation: -8, duration: 0.44, ease: "expo.out" }}, {t_in + 0.44:.2f});',
            f'tl.fromTo("#{sid}-vs", {{ scale: 0.1, rotation: -90, opacity: 0 }}, {{ scale: 1, rotation: 0, opacity: 1, duration: 0.40, ease: "back.out(2.2)" }}, {t_in + 0.52:.2f});',
            f'tl.fromTo("#{sid}-bot", {{ x: 160, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.52, ease: "back.out(1.5)" }}, {t_in + 0.58:.2f});',
        ])
        sfx.append({"t": round(t_in + 0.50, 3), "type": "impact", "vol": 0.32})
        body = f"""
      <div class="v4-vs-layout">
        <div id="{sid}-head" class="v4-vs-title">{stitle}</div>
        <div id="{sid}-top" class="v4-vs-half old">
          <div class="v4-vs-ico">{l_svg}</div>
          <div class="v4-vs-txt">
            <span class="v4-vs-tag bad">✕ ENFOQUE VIEJO</span>
            <strong>{html.escape(_clean_cut(str(left.get("title", "")), 26))}</strong>
            <p>{html.escape(_clean_cut(str(left.get("subtitle", "")), 44))}</p>
          </div>
        </div>
        <div class="v4-vs-divider">
          <div id="{sid}-slash" class="v4-vs-slash" style="background:linear-gradient(90deg,{acc},{sub});"></div>
          <div id="{sid}-vs" class="v4-vs-badge" style="background:{acc};color:#070b14;">VS</div>
        </div>
        <div id="{sid}-bot" class="v4-vs-half good" style="border-color:{acc};">
          <div class="v4-vs-ico">{r_svg}</div>
          <div class="v4-vs-txt">
            <span class="v4-vs-tag ok" style="color:{acc};">✓ REALIDAD STEM</span>
            <strong>{html.escape(_clean_cut(str(right.get("title", "")), 26))}</strong>
            <p>{html.escape(_clean_cut(str(right.get("subtitle", "")), 44))}</p>
          </div>
        </div>
      </div>"""
        return body, tw, sfx

    # Layout C: Giant Kinetic Poster (stat_card)
    if stype == "stat_card" and sc:
        stat_raw = _clean_cut(str(sc.get("stat") or ""), 16)
        stat_fs = 178 if len(stat_raw) <= 6 else (132 if len(stat_raw) <= 10 else 96)
        counter = _parse_stat_counter(stat_raw)
        sfx.append({"t": round(t_in + 0.16, 3), "type": "impact", "vol": 0.36})
        tw.extend([
            f'tl.fromTo("#{sid}-ring", {{ strokeDashoffset: 660 }}, {{ strokeDashoffset: 0, duration: 1.0, ease: "power2.out" }}, {t_in + 0.1:.2f});',
            f'tl.fromTo("#{sid}-num", {{ scale: 0.55, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.54, ease: "back.out(1.7)" }}, {t_in + 0.12:.2f});',
            f'tl.fromTo("#{sid}-lbl", {{ y: 26, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.44 }}, {t_in + 0.40:.2f});',
            f'tl.fromTo("#{sid}-rib", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.55, ease: "expo.out" }}, {t_in + 0.52:.2f});',
        ])
        if counter:
            start_val = max(0, int(counter["target"] - 40)) if counter["is_year"] else 0
            c_pref = json.dumps(counter["prefix"], ensure_ascii=False)
            c_suff = json.dumps(counter["suffix"], ensure_ascii=False)
            dec = int(counter["decimals"])
            use_c = "true" if counter["use_commas"] else "false"
            tw.append(
                f'{{ const _el = document.getElementById("{sid}-num"); const _p = {{ v: {start_val} }}; '
                f'tl.to(_p, {{ v: {counter["target"]}, duration: 1.15, ease: "power2.out", '
                f'onUpdate: () => {{ if (!_el) return; let n = _p.v; '
                f'let s = {dec} > 0 ? n.toFixed({dec}) : String(Math.round(n)); '
                f'if ({use_c}) {{ const ps = s.split("."); ps[0] = ps[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ","); s = ps.join("."); }} '
                f'_el.textContent = {c_pref} + s + {c_suff}; }} }}, {t_in + 0.14:.2f}); }}'
            )
        body = f"""
      <div class="v4-poster-layout">
        <div class="v4-poster-ring-wrap">
          <svg viewBox="0 0 260 260" width="520" height="520">
            <circle cx="130" cy="130" r="105" fill="none" stroke="rgba(255,255,255,0.10)" stroke-width="5"/>
            <circle id="{sid}-ring" cx="130" cy="130" r="105" fill="none" stroke="{acc}" stroke-width="6" stroke-linecap="round" stroke-dasharray="660" stroke-dashoffset="660" transform="rotate(-90 130 130)"/>
          </svg>
          <div id="{sid}-num" class="v4-poster-num" style="font-size:{stat_fs}px;color:{acc};">{html.escape(stat_raw)}</div>
        </div>
        <h2 id="{sid}-lbl" class="v4-poster-title">{stitle}</h2>
        <div id="{sid}-rib" class="v4-poster-ribbon" style="border-color:{sub};color:{sub};">{ssub or html.escape(_trim_sentence_clean(seg_snippet, 72))}</div>
      </div>"""
        return body, tw, sfx

    # Layout D: 3D Floating Bento Mosaic (device_grid)
    if stype == "device_grid" and sc:
        items = list(sc.get("items") or [])[:4]
        tiles = []
        for idx, it in enumerate(items):
            if isinstance(it, dict):
                pk_nm, lbl = (str(it.get("pack", "flat-color-icons")), str(it.get("icon", "idea"))), str(it.get("label", ""))
            else:
                pk_nm, lbl = (str(it[0]), str(it[1])), str(it[2])
            svg, _ = inline_icon_svg("", size=92, force=pk_nm)
            used_icons.add(pk_nm)
            tiles.append(f'<div id="{sid}-tile-{idx}" class="v4-bento-tile" style="border-color:{sub};">{svg}<span>{html.escape(_clean_cut(lbl, 24))}</span></div>')
            rt = t_in + 0.14 + idx * 0.16
            tw.append(
                f'tl.fromTo("#{sid}-tile-{idx}", {{ scale: 0.65, y: 40, rotationX: 28, opacity: 0 }}, '
                f'{{ scale: 1, y: 0, rotationX: 0, opacity: 1, duration: 0.46, ease: "back.out(1.7)" }}, {rt:.2f});'
            )
        if items:
            sfx.append({"t": round(t_in + 0.18, 3), "type": "tick", "vol": 0.24})
            avail = max(1.0, scene_dur - 1.0)
            step = avail / len(items)
            for idx in range(len(items)):
                st_p = t_in + 0.8 + idx * step
                if st_p + 0.4 < t_out - 0.2:
                    tw.append(f'tl.to("#{sid}-tile-{idx}", {{ scale: 1.07, borderColor: "{acc}", boxShadow: "0 0 38px rgba(250,204,21,0.42)", duration: 0.24 }}, {st_p:.2f});')
                    tw.append(f'tl.to("#{sid}-tile-{idx}", {{ scale: 1.0, borderColor: "{sub}", boxShadow: "0 20px 44px rgba(0,0,0,0.42)", duration: 0.28 }}, {min(t_out - 0.25, st_p + step * 0.68):.2f});')
        body = f"""
      <div class="v4-bento-layout">
        <div class="v4-sec-title" style="color:{acc};">{stitle}</div>
        <div class="v4-bento-grid">{"".join(tiles)}</div>
        <p class="v4-caption-line">{html.escape(_trim_sentence_clean(seg_snippet, 92))}</p>
      </div>"""
        return body, tw, sfx

    # Layout E: Full-Bleed Illustrated Editorial (spotlight / spoken fallback) — NO enclosing box!
    hero_svg, hero_tw = build_hero_illustration_svg(
        f"{stitle} {ssub} {seg_text}", mod_id_raw, pal, s_idx=s_idx, t_in=t_in, t_out=t_out, avoid=used_heroes
    )
    tw.extend(hero_tw)
    ed_title = stitle if stitle else html.escape(_clean_cut(seg_snippet, 42))
    ed_sub = ssub if ssub else html.escape(_trim_sentence_clean(seg_snippet, 94))
    badge_lbl = f"CONCEPTO 0{s_idx + 1}"
    tw.extend([
        f'tl.fromTo("#{sid}-bdg", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.34, ease: "back.out(1.9)" }}, {t_in + 0.08:.2f});',
        f'tl.fromTo("#{sid}-t", {{ clipPath: "inset(0 0 100% 0)", y: 24 }}, {{ clipPath: "inset(0 0 0% 0)", y: 0, duration: 0.50, ease: "power3.out" }}, {t_in + 0.22:.2f});',
        f'tl.fromTo("#{sid}-p", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.42 }}, {t_in + 0.42:.2f});',
    ])
    sfx.append({"t": round(t_in + 0.14, 3), "type": "pop", "vol": 0.28})
    body = f"""
      <div class="v4-edit-layout">
        <div id="{sid}-bdg" class="v4-kicker" style="color:{acc};border-color:{acc};">{badge_lbl}</div>
        <div class="v4-hero-wrap">{hero_svg}</div>
        <h2 id="{sid}-t" class="v4-edit-title">{ed_title}</h2>
        <p id="{sid}-p" class="v4-edit-sub">{ed_sub}</p>
      </div>"""
    return body, tw, sfx


def build_hyperframes_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 30,
) -> Path:
    """HyperFrames v4 Cinema: escenas full-canvas, transiciones iris/diagonal/zoom y mascotas edge-peek."""
    mod_id_raw = str(data.get("module_id") or "0.1")
    slot_num = int(data.get("slot") or 1)

    # Perfil editorial claro opcional (estrictamente acotado por módulo+slot o flag explícito en JSON)
    visual_profile = str(data.get("visual_profile") or "").strip()
    if not visual_profile:
        sb_path = Path(__file__).resolve().parent / "youtube_storyboards" / f"{mod_id_raw}.json"
        if sb_path.exists():
            try:
                sb_raw = json.loads(sb_path.read_text(encoding="utf-8"))
                sb_slot = sb_raw.get("slot")
                if sb_slot is None or int(sb_slot) == slot_num:
                    visual_profile = str(sb_raw.get("visual_profile") or "").strip()
            except Exception:
                pass
    if visual_profile == "light_editorial_youth_v1":
        return build_light_editorial_project(project_dir, data, audio_mp3, vtt_file, total_dur, fps=fps)
    if visual_profile in ("dark_editorial_hybrid_v1", "gold_standard_v1", "gold_standard_v2"):
        return build_dark_editorial_hybrid_project(project_dir, data, audio_mp3, vtt_file, total_dur, fps=fps)

    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    chunks = parse_vtt_chunks_punchy(vtt_file, max_words=2, max_chars=15)
    dur = round(max(6.0, float(total_dur)), 2)

    pal = _pick_palette(mod_id_raw, slot_num)
    mod_id = html.escape(mod_id_raw)
    title_raw = str(data.get("title") or "JóvenesSTEM").strip()
    hook_raw = str(data.get("hook") or "").strip()
    script_text = str(data.get("script") or "")

    # Auto-detectar tarjetas 3D futuristas Blender 5.0.1 si existen para este módulo
    studio_dir = Path(__file__).resolve().parent / "assets" / "studio_3d" / mod_id_raw
    studio_files = sorted(studio_dir.glob("hero_*.png")) if studio_dir.exists() else []
    studio_rels: list[str] = []
    for si, sf in enumerate(studio_files):
        dst_name = f"hero3d_{si}.png"
        shutil.copy2(sf, project_dir / dst_name)
        studio_rels.append(f"./{dst_name}")

    raw_sentences = [s.strip().rstrip(".!?") for s in re.split(r"(?<=[.!?])\s+", script_text.strip()) if len(s.strip()) > 14]
    content_sentences = [
        s for s in raw_sentences
        if not re.search(r"(escucha este m[oó]dulo|reg[ií]strate gratis|jovenesstem\.com|sigue tu camino de aprendizaje)", s, re.IGNORECASE)
    ] or raw_sentences

    cta_diploma_svg, _ = inline_icon_svg("diploma", size=108, force=("flat-color-icons", "diploma-2"))

    # Limites de escena sincronizados a oraciones COMPLETAS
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

    if studio_rels:
        n_scenes = min(len(studio_rels), max(1, len(pre_cta_sents)))
    else:
        n_scenes = min(5, max(1, len(pre_cta_sents)))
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

    scene_intervals: list[tuple[float, float]] = []
    for k in range(n_scenes):
        st_k = 0.0 if k == 0 else round(float(sent_groups[k][0][0]), 2)
        en_k = t_cta if k == n_scenes - 1 else round(float(sent_groups[k + 1][0][0]), 2)
        scene_intervals.append((st_k, max(st_k + 0.9, en_k)))
    t5 = t_cta

    sb_scenes = _load_module_storyboard(mod_id_raw)
    used_sb: set[int] = set()
    used_icos: set[tuple[str, str]] = set()
    used_heroes: set[str] = set()
    scene_nodes_html: list[str] = []
    scene_tweens: list[str] = []
    sfx_events: list[dict] = []

    for s_idx, grp in enumerate(sent_groups):
        st_s, en_s = scene_intervals[s_idx]
        seg_text = " ".join(s[2] for s in grp).strip()
        seg_snippet = _trim_sentence_clean(grp[0][2], max_chars=104)
        t_in = 0.0 if s_idx == 0 else st_s
        t_out = round(en_s, 2)
        mood = CINEMA_MOODS[(s_idx + slot_num - 1) % len(CINEMA_MOODS)]

        picked_i, picked_sc = _pick_best_sb_scene(seg_text, sb_scenes, used_sb, s_idx)
        if picked_sc is not None and picked_i is not None:
            used_sb.add(picked_i)
        else:
            picked_sc = None

        hero_img_rel = studio_rels[s_idx] if s_idx < len(studio_rels) else None
        inner_html, inner_tw, sc_sfx = _render_v4_cinema_scene(
            s_idx=s_idx,
            sc=picked_sc,
            seg_text=seg_text,
            seg_snippet=seg_snippet,
            title_raw=title_raw,
            mod_id_raw=mod_id_raw,
            pal=pal,
            used_icons=used_icos,
            t_in=t_in,
            t_out=t_out,
            used_heroes=used_heroes,
            hero_img_rel=hero_img_rel,
        )
        sfx_events.extend(sc_sfx)

        scene_nodes_html.append(f"""
    <section class="cinema-scene" id="scene-{s_idx + 1}" style="z-index:{10 + s_idx};background:{mood['bg']};">
      <div class="mood-glow" style="background:{mood['glow']};"></div>
      <div class="light-streak" id="streak-{s_idx + 1}" style="background:linear-gradient(90deg,transparent,{mood['streak']},transparent);"></div>
      <div class="cinema-grid"></div>
      <div class="cinema-inner" id="cin-{s_idx + 1}">{inner_html}</div>
    </section>""")

        # 4 transiciones cinematográficas sedosas (0.90–0.95s) rotativas entre escenas full-canvas
        if s_idx == 0:
            scene_tweens.append(f'tl.set("#scene-1", {{ opacity: 1 }}, 0);')
        else:
            trans = s_idx % 4
            sfx_events.append({"t": round(max(0.0, t_in - 0.14), 3), "type": "whoosh", "vol": 0.30})
            if trans == 1:
                # Circular Iris Reveal (sedosa 0.95s)
                scene_tweens.append(
                    f'tl.fromTo("#scene-{s_idx + 1}", {{ opacity: 1, clipPath: "circle(0% at 50% 42%)" }}, '
                    f'{{ clipPath: "circle(138% at 50% 42%)", duration: 0.95, ease: "power2.inOut" }}, {max(0.0, t_in - 0.18):.2f});'
                )
            elif trans == 2:
                # Diagonal Blade Wipe (sedosa 0.92s)
                scene_tweens.append(
                    f'tl.fromTo("#scene-{s_idx + 1}", {{ opacity: 1, clipPath: "polygon(0 0, 0 0, 0 100%, 0 100%)" }}, '
                    f'{{ clipPath: "polygon(0 0, 100% 0, 100% 100%, 0 100%)", duration: 0.92, ease: "power2.inOut" }}, {max(0.0, t_in - 0.16):.2f});'
                )
            elif trans == 3:
                # Zoom-Through Cross (suave 0.60s / 0.90s)
                scene_tweens.append(
                    f'tl.to("#cin-{s_idx}", {{ scale: 1.18, opacity: 0, duration: 0.60, ease: "power2.in" }}, {max(0.0, t_in - 0.35):.2f});'
                )
                scene_tweens.append(
                    f'tl.fromTo("#scene-{s_idx + 1}", {{ opacity: 0, scale: 0.86 }}, {{ opacity: 1, scale: 1, duration: 0.90, ease: "power2.out" }}, {max(0.0, t_in - 0.14):.2f});'
                )
            else:
                # Vertical Curtain Lift (sedosa 0.92s)
                scene_tweens.append(
                    f'tl.fromTo("#scene-{s_idx + 1}", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, '
                    f'{{ clipPath: "inset(0% 0 0 0)", duration: 0.92, ease: "power2.inOut" }}, {max(0.0, t_in - 0.16):.2f});'
                )

        # Deriva Ken Burns y haz de luz cinemático
        scene_tweens.append(
            f'tl.fromTo("#cin-{s_idx + 1}", {{ scale: 0.99 }}, {{ scale: 1.045, duration: {max(1.0, t_out - t_in):.2f}, ease: "sine.inOut" }}, {t_in:.2f});'
        )
        scene_tweens.append(
            f'tl.fromTo("#streak-{s_idx + 1}", {{ x: -1200, opacity: 0.0 }}, {{ x: 1200, opacity: 0.32, duration: 1.15, ease: "power2.inOut" }}, {t_in + 0.1:.2f});'
        )
        scene_tweens.extend(inner_tw)

    # SFX del cierre CTA
    if t5 > 0.7:
        sfx_events.append({"t": round(t5 - 0.50, 3), "type": "riser", "vol": 0.28})
    sfx_events.append({"t": round(t5 + 0.18, 3), "type": "chime", "vol": 0.38})

    # Mascotas v4 dinámicas (edge-peek en Hook, cameo medio y celebración CTA)
    mascots_html, mascot_tweens = build_v4_mascots_html_and_tweens(pal, dur, scene_intervals, t5)

    # Copiar audio
    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    # Subtítulos cinéticos gigantes (~3×) de 1–2 palabras con pill luminoso activo de alto contraste
    cap_shadow = "0 7px 0 rgba(4,7,15,0.94), 0 14px 32px rgba(0,0,0,0.95)"
    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.14, min(dur, float(ch["end"])))
        words = list(ch["words"])
        chunk_str = " ".join(words)
        if len(chunk_str) <= 7:
            fs_px = 150
        elif len(chunk_str) <= 11:
            fs_px = 130
        elif len(chunk_str) <= 15:
            fs_px = 114
        else:
            fs_px = 96
        word_spans = [f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        caption_nodes.append(f'<div class="caption-text" id="cap-{i}" style="font-size:{fs_px}px;">{" ".join(word_spans)}</div>')
        fi = min(0.08, (en - st) * 0.22)
        fo = min(0.07, (en - st) * 0.18)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 20, scale: 0.90 }}, {{ opacity: 1, y: 0, scale: 1.0, duration: {fi:.3f}, ease: "back.out(1.7)" }}, {st:.3f});'
        )
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        c_span = max(0.14, en - st)
        for wi, w in enumerate(words):
            w_dur = c_span * (max(2, len(w)) / total_chars)
            pop_in = min(0.06, w_dur * 0.30)
            pop_out = min(0.06, w_dur * 0.24)
            caption_tweens.append(
                f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "{pal["accent"]}", color: "#070b14", textShadow: "none", scale: 1.08, y: -6, duration: {pop_in:.3f}, ease: "back.out(1.8)" }}, {w_cur:.3f});'
            )
            if wi < len(words) - 1:
                caption_tweens.append(
                    f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "rgba(0,0,0,0)", color: "#ffffff", textShadow: "{cap_shadow}", scale: 1.0, y: 0, duration: {pop_out:.3f} }}, {max(w_cur + pop_in, w_cur + w_dur - pop_out * 0.3):.3f});'
                )
            w_cur += w_dur
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -10, scale: 0.96, duration: {fo:.3f} }}, {max(st + fi, en - fo):.3f});'
        )

    # Contador discreto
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

    # Bokeh orbs flotantes
    bokeh_defs = [
        (120, 320, 88, pal["sub"], 0.14),
        (920, 560, 120, pal["g2"], 0.14),
        (160, 1340, 108, pal["accent"], 0.10),
        (890, 1240, 92, pal["sub"], 0.12),
    ]
    bokeh_html = "".join(
        f'<div class="bokeh" id="bk-{i}" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px;background:{col};opacity:{op};"></div>'
        for i, (x, y, r, col, op) in enumerate(bokeh_defs)
    )
    bokeh_tweens = [
        f'tl.fromTo("#bk-{i}", {{ y: 0, x: 0 }}, {{ y: {-80 if i%2==0 else 70}, x: {40 if i<2 else -40}, duration: {dur:.2f}, ease: "sine.inOut" }}, 0);'
        for i in range(len(bokeh_defs))
    ]

    # Local GSAP vendor (0 dependencia CDN)
    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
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
    background: #04070f;
    font-family: "Inter", "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px;
    background: #04070f; overflow: hidden;
  }}

  /* Full-bleed Cinema Scenes */
  .cinema-scene {{
    position: absolute; inset: 0;
    opacity: 0; overflow: hidden;
  }}
  .mood-glow {{
    position: absolute; width: 820px; height: 820px; border-radius: 999px;
    left: 130px; top: 340px; filter: blur(150px); opacity: 0.34; pointer-events: none;
  }}
  .light-streak {{
    position: absolute; width: 920px; height: 220px; top: 440px; left: 80px;
    transform: rotate(-18deg); filter: blur(44px); opacity: 0; pointer-events: none;
  }}
  .cinema-grid {{
    position: absolute; inset: 0;
    background-image: radial-gradient(rgba(226,232,240,0.14) 1.5px, transparent 1.5px);
    background-size: 56px 56px;
    opacity: 0.28; pointer-events: none;
  }}
  .cinema-inner {{
    position: absolute; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 255px 52px 545px;
    transform-origin: 540px 800px;
  }}
  .bokeh {{
    position: absolute; border-radius: 999px; filter: blur(48px);
    pointer-events: none; z-index: 42;
  }}

  /* Razor-thin top progress bar */
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.10); z-index: 90; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, {pal["accent"]}, {pal["sub"]}); }}

  /* Minimal floating HUD */
  .hud-top {{
    position: absolute; top: 185px; left: 54px; right: 54px;
    display: flex; align-items: center; justify-content: space-between; z-index: 80;
  }}
  .hud-pill {{
    padding: 10px 22px; border-radius: 999px;
    background: rgba(7, 11, 20, 0.56);
    border: 1.8px solid rgba(250, 204, 21, 0.62);
    color: {pal["accent"]}; font-size: 22px; font-weight: 900; letter-spacing: 0.08em;
    backdrop-filter: blur(8px);
  }}
  .timer-wrap {{ position: relative; width: 82px; height: 82px; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}

  /* Shared Cinema Typography */
  .v4-kicker {{
    display: inline-block; padding: 9px 24px; border-radius: 999px;
    border: 2px solid; background: rgba(7,11,20,0.48);
    font-size: 22px; font-weight: 900; letter-spacing: 0.12em;
    margin-bottom: 18px;
  }}
  .v4-sec-title {{
    font-size: 46px; font-weight: 900; letter-spacing: -0.02em; text-align: center;
    text-shadow: 0 12px 32px rgba(0,0,0,0.55); margin-bottom: 24px;
  }}
  .v4-hero-wrap {{
    width: 620px; height: 480px; display: flex; align-items: center; justify-content: center;
    filter: drop-shadow(0 28px 54px rgba(0,0,0,0.58));
  }}
  .v4-hero-svg {{ width: 620px; height: 480px; display: block; }}

  /* Futuristic 3D Blender Hero Frame */
  .v4-3d-frame {{
    position: relative; width: 880px; height: 540px; border-radius: 34px;
    overflow: hidden; border: 3px solid; background: #040814;
    box-shadow: 0 32px 72px rgba(0,0,0,0.68), 0 0 44px rgba(56,189,248,0.28);
    margin: 4px 0 12px;
  }}
  .v4-3d-frame.compact {{ height: 430px; margin: 2px 0 14px; }}
  .v4-3d-frame.banner {{ height: 320px; width: 860px; margin: 2px 0 10px; }}
  .v4-3d-img {{
    width: 100%; height: 100%; object-fit: cover; display: block;
    transform-origin: center center;
  }}
  .v4-3d-sheen {{
    position: absolute; top: -40%; left: 0; width: 320px; height: 180%;
    background: linear-gradient(105deg, transparent 25%, rgba(255,255,255,0.22) 50%, transparent 75%);
    transform: rotate(18deg); pointer-events: none; opacity: 0;
  }}
  .v4-steps-grid {{
    width: 880px; display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
  }}
  .v4-step-card {{
    display: flex; align-items: center; gap: 14px; text-align: left;
    padding: 16px 20px; border-radius: 22px; border: 2.5px solid;
    background: rgba(7, 13, 28, 0.78);
    box-shadow: 0 14px 32px rgba(0,0,0,0.45);
  }}
  .v4-step-num {{
    width: 48px; height: 48px; border-radius: 14px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 23px; font-weight: 900;
  }}
  .v4-step-txt {{ display: flex; flex-direction: column; gap: 2px; }}
  .v4-step-txt strong {{ font-size: 26px; font-weight: 900; line-height: 1.1; }}
  .v4-step-txt span {{ font-size: 19px; font-weight: 600; color: #dbeafe; line-height: 1.2; }}

  /* Hook Layout */
  .v4-hook-layout, .v4-edit-layout {{
    width: 100%; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 14px;
  }}
  .v4-hook-h1 {{
    font-size: 56px; font-weight: 900; line-height: 1.09; letter-spacing: -0.025em;
    max-width: 920px; text-shadow: 0 14px 36px rgba(0,0,0,0.65);
  }}
  .v4-underline {{ width: 420px; height: 9px; border-radius: 999px; transform-origin: left center; transform: scaleX(0); margin: 4px 0 8px; }}
  .v4-hook-sub, .v4-edit-sub {{
    font-size: 29px; font-weight: 600; color: #dbeafe; line-height: 1.32; max-width: 860px;
    text-shadow: 0 6px 20px rgba(0,0,0,0.6);
  }}
  .v4-edit-title {{
    font-size: 54px; font-weight: 900; line-height: 1.1; letter-spacing: -0.025em; max-width: 900px;
    text-shadow: 0 14px 34px rgba(0,0,0,0.62);
  }}
  .v4-caption-line {{
    margin-top: 24px; font-size: 26px; font-weight: 600; color: #cbd5e1; text-align: center; max-width: 860px; line-height: 1.32;
  }}

  /* Layout A: Vertical Neon Spine Timeline */
  .v4-tl-layout {{ width: 100%; display: flex; flex-direction: column; align-items: center; }}
  .v4-tl-wrap {{ position: relative; width: 880px; display: flex; flex-direction: column; gap: 38px; padding: 14px 0; }}
  .v4-tl-spine {{
    position: absolute; left: 56px; top: 34px; bottom: 34px; width: 7px; border-radius: 999px;
    transform-origin: center top; box-shadow: 0 0 22px rgba(56,189,248,0.65);
  }}
  .v4-tl-row {{ position: relative; z-index: 2; display: flex; align-items: center; gap: 28px; }}
  .v4-tl-dot {{
    width: 118px; height: 118px; border-radius: 999px; flex-shrink: 0;
    background: rgba(9, 14, 28, 0.94); border: 4px solid;
    display: flex; align-items: center; justify-content: center;
  }}
  .v4-tl-txt {{ display: flex; flex-direction: column; gap: 5px; text-align: left; }}
  .v4-tl-step {{ font-size: 19px; font-weight: 900; letter-spacing: 0.12em; }}
  .v4-tl-txt strong {{ font-size: 40px; font-weight: 900; color: #fff; line-height: 1.1; }}
  .v4-tl-txt span:last-child {{ font-size: 27px; font-weight: 600; color: #cbd5e1; }}

  /* Layout B: Diagonal Split VS */
  .v4-vs-layout {{ width: 100%; display: flex; flex-direction: column; align-items: center; gap: 18px; }}
  .v4-vs-layout.compact {{ gap: 10px; }}
  .v4-vs-title {{ font-size: 44px; font-weight: 900; text-align: center; margin-bottom: 10px; letter-spacing: -0.02em; }}
  .v4-vs-layout.compact .v4-vs-title {{ font-size: 40px; margin-bottom: 4px; }}
  .v4-vs-half {{
    width: 940px; border-radius: 30px; padding: 36px 38px;
    display: flex; align-items: center; gap: 30px;
  }}
  .v4-vs-half.compact {{ width: 860px; padding: 20px 30px; border-radius: 24px; gap: 20px; }}
  .v4-vs-half.old {{
    background: linear-gradient(135deg, rgba(127,29,29,0.52), rgba(15,23,42,0.78));
    border: 2.5px solid rgba(248,113,113,0.55);
  }}
  .v4-vs-half.good {{
    background: linear-gradient(135deg, rgba(6,78,59,0.52), rgba(14,116,144,0.62));
    border: 3px solid;
    box-shadow: 0 24px 64px rgba(14,165,233,0.28);
  }}
  .v4-vs-ico {{ width: 124px; height: 124px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .v4-vs-txt {{ display: flex; flex-direction: column; gap: 6px; text-align: left; }}
  .v4-vs-tag {{ font-size: 20px; font-weight: 900; letter-spacing: 0.1em; }}
  .v4-vs-tag.bad {{ color: #fca5a5; }}
  .v4-vs-txt strong {{ font-size: 40px; font-weight: 900; color: #fff; }}
  .v4-vs-half.compact .v4-vs-txt strong {{ font-size: 32px; }}
  .v4-vs-txt p {{ font-size: 26px; color: #e2e8f0; font-weight: 600; }}
  .v4-vs-half.compact .v4-vs-txt p {{ font-size: 22px; }}
  .v4-vs-divider {{ position: relative; width: 1020px; height: 68px; display: flex; align-items: center; justify-content: center; }}
  .v4-vs-divider.compact {{ width: 900px; height: 46px; }}
  .v4-vs-slash {{ position: absolute; left: -20px; right: -20px; height: 8px; border-radius: 999px; transform-origin: center center; }}
  .v4-vs-badge {{
    position: relative; z-index: 2; width: 88px; height: 88px; border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    font-size: 32px; font-weight: 900; box-shadow: 0 12px 34px rgba(0,0,0,0.55);
  }}
  .v4-vs-badge.compact {{ width: 64px; height: 64px; font-size: 24px; }}

  /* Layout C: Giant Kinetic Poster */
  .v4-poster-layout {{ display: flex; flex-direction: column; align-items: center; text-align: center; gap: 18px; }}
  .v4-poster-ring-wrap {{ position: relative; width: 520px; height: 520px; display: flex; align-items: center; justify-content: center; }}
  .v4-poster-ring-wrap svg {{ position: absolute; inset: 0; }}
  .v4-poster-num {{ position: relative; font-weight: 900; letter-spacing: -0.04em; text-shadow: 0 18px 46px rgba(0,0,0,0.65); }}
  .v4-poster-title {{ font-size: 50px; font-weight: 900; color: #fff; max-width: 880px; }}
  .v4-poster-ribbon {{
    padding: 12px 30px; border-radius: 999px; border: 2.5px solid;
    background: rgba(7,11,20,0.55); font-size: 26px; font-weight: 800; transform-origin: center center;
  }}

  /* Layout D: 3D Floating Bento Mosaic */
  .v4-bento-layout {{ width: 100%; display: flex; flex-direction: column; align-items: center; }}
  .v4-bento-grid {{
    width: 900px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px; perspective: 1000px;
  }}
  .v4-bento-tile {{
    min-height: 248px; border-radius: 28px; padding: 26px 18px;
    background: linear-gradient(155deg, rgba(15,23,42,0.82), rgba(7,11,20,0.72));
    border: 2.5px solid;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
    box-shadow: 0 20px 44px rgba(0,0,0,0.42);
  }}
  .v4-bento-tile span {{ font-size: 28px; font-weight: 800; color: #f8fafc; text-align: center; line-height: 1.2; }}

  /* CTA Finale Scene (EXACT production ending, lifted cleanly above 3× captions) */
  .cta-scene {{
    position: absolute; inset: 0; z-index: 60; opacity: 0;
    background: radial-gradient(960px 840px at 50% 40%, #1d4ed8 0%, #0f172a 58%, #04070f 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 210px 52px 545px; text-align: center;
  }}
  .cta-halo {{
    width: 144px; height: 144px; border-radius: 999px; margin-bottom: 16px;
    display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(250,204,21,0.34), rgba(56,189,248,0.08));
    border: 3px solid {pal["accent"]};
    box-shadow: 0 0 60px rgba(250,204,21,0.40);
  }}
  .cta-scene h2 {{ font-size: 52px; font-weight: 900; margin-bottom: 10px; letter-spacing: -0.02em; }}
  .cta-scene p {{ font-size: 27px; color: #dbeafe; margin-bottom: 20px; max-width: 780px; }}
  .cta-pill {{
    display: inline-block; background: {pal["accent"]}; color: #070b14;
    font-size: 38px; font-weight: 900; padding: 16px 42px; border-radius: 22px;
    box-shadow: 0 20px 54px rgba(250,204,21,0.42);
  }}
  .ig-tag {{ margin-top: 16px; font-size: 26px; font-weight: 700; color: #ffffff; }}
  .cta-align-kicker {{ margin-top: 16px; font-size: 18px; font-weight: 800; letter-spacing: 0.14em; color: #94a3b8; text-transform: uppercase; }}
  .align-badges {{ margin-top: 10px; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; }}
  .align-chip {{
    display: inline-flex; align-items: center; padding: 9px 20px; border-radius: 14px;
    font-size: 23px; font-weight: 800; border: 2px solid;
  }}
  .align-chip.bluebook {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.ngss {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.csta {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.sep {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .cta-credit {{
    margin-top: 16px; display: inline-block; padding: 8px 24px; border-radius: 999px;
    background: rgba(56, 189, 248, 0.16); border: 1.5px solid rgba(96, 239, 255, 0.72);
    font-size: 25px; font-weight: 800; color: #60efff;
    text-shadow: 0 0 18px rgba(56, 189, 248, 0.85);
  }}

  /* Dynamic edge-peek Mascots v4 (above giant captions) */
  .v4-bot {{ position: absolute; left: 16px; bottom: 515px; width: 186px; height: 186px; z-index: 75; pointer-events: none; opacity: 0; }}
  .v4-profe {{ position: absolute; right: 12px; bottom: 500px; width: 232px; height: 270px; z-index: 75; pointer-events: none; opacity: 0; }}

  /* Giant 3× Word-by-word Kinetic Pill Captions */
  .captions-box {{ position: absolute; left: 32px; right: 32px; bottom: 248px; height: 270px; z-index: 88; pointer-events: none; }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%);
    text-align: center; font-size: 130px; font-weight: 900; line-height: 1.08;
    letter-spacing: -0.02em; color: #ffffff; opacity: 0;
    white-space: normal; word-break: keep-all;
  }}
  .caption-text .cw {{
    display: inline-block; padding: 4px 18px; border-radius: 22px; margin: 0 3px;
    transform-origin: center center; color: #ffffff;
    text-shadow: {cap_shadow};
  }}

  .footer-brand {{
    position: absolute; left: 0; right: 0; bottom: 188px; text-align: center;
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

  <!-- Minimal floating HUD -->
  <div class="hud-top">
    <div class="hud-pill">JÓVENESSTEM · {mod_id}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.65)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle cx="60" cy="60" r="50" fill="none" stroke="{pal["accent"]}" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>

  <!-- Full-bleed Cinema Scenes -->
  {"".join(scene_nodes_html)}

  <!-- CTA Finale -->
  <section class="cta-scene" id="scene-cta">
    <div class="cta-halo" id="cta-diploma">{cta_diploma_svg}</div>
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

  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
  {chr(10).join("  " + ln for ln in bokeh_tweens)}
  {chr(10).join("  " + ln for ln in timer_tweens)}
  {chr(10).join("  " + ln for ln in scene_tweens)}
  {chr(10).join("  " + ln for ln in mascot_tweens)}

  // CTA Finale circular iris reveal (sedosa 0.95s) + staggered chips
  tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.95, ease: "power2.inOut" }}, {max(0.0, t5 - 0.10):.2f});
  tl.fromTo("#cta-diploma", {{ scale: 0.25, rotation: -16 }}, {{ scale: 1, rotation: 0, duration: 0.85, ease: "back.out(1.7)" }}, {t5 + 0.18:.2f});
  tl.fromTo("#cta-pill", {{ scale: 0.80, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.68, ease: "power2.out" }}, {t5 + 0.42:.2f});
  tl.to("#cta-pill", {{ scale: 1.07, duration: 0.62, ease: "sine.inOut" }}, {t5 + 1.15:.2f});
  tl.to("#cta-pill", {{ scale: 1.0, duration: 0.62, ease: "sine.inOut" }}, {t5 + 1.77:.2f});
  tl.fromTo(".align-chip", {{ y: 18, opacity: 0, scale: 0.90 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.55, stagger: 0.14, ease: "power2.out" }}, {t5 + 0.66:.2f});

  // Word-by-word kinetic pill captions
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
