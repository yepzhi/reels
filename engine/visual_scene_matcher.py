#!/usr/bin/env python3
"""
Motor de ilustraciones vectoriales sincronizadas palabra por palabra para YouTube.
Usa librerías open-source instaladas localmente en engine/icons/node_modules:
  - @iconify-json/flat-color-icons
  - @iconify-json/noto
Convierte cada concepto detectado en la narración en una tarjeta SVG 860×440
a todo color, la rasteriza a PNG con FFmpeg librsvg (una sola vez por escena única)
y genera un concat.txt exacto sincronizado con el audio.
"""
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_BASE = ROOT / "engine" / "icons" / "node_modules" / "@iconify-json"

# (regex, icon_pack, icon_name, label, accent_hex)
VISUAL_RULES = [
    (r"\b(certif\w*|valida\w*|diploma\w*|acredit\w*)\b", "flat-color-icons", "diploma-2", "Certifícate como JovenSTEM", "#facc15"),
    (r"\b(tutor|joven\s*stem|jovenes\s*stem)\b", "flat-color-icons", "graduation-cap", "Tutor IA · JovenSTEM", "#38bdf8"),
    (r"\b(pantalla\w*|monitor\w*|display\w*|visual\w*)\b", "flat-color-icons", "Multiple-Devices".lower(), "Pantallas y Displays", "#38bdf8"),
    (r"\b(tel[eé]fono\w*|smartphone\w*|celular\w*|m[oó]vil\w*)\b", "flat-color-icons", "iphone", "Teléfonos Inteligentes", "#38bdf8"),
    (r"\b(c[aá]mara\w*|lente\w*|fotograf\w*)\b", "flat-color-icons", "camera", "Óptica y Cámaras", "#facc15"),
    (r"\b(sensor\w*|detect\w*|radar\w*)\b", "flat-color-icons", "radar-plot", "Sensores Inteligentes", "#34d399"),
    (r"\b(microchip\w*|chip\w*|silicio|procesador\w*|cpu|transistor\w*)\b", "flat-color-icons", "electronics", "Microchips y Silicio", "#facc15"),
    (r"\b(inteligencia artificial|\bia\b|neuronal\w*|modelo\w* ia|machine learning|llm)\b", "noto", "brain", "Inteligencia Artificial", "#c4b5fd"),
    (r"\b(rob[oó]tic\w*|robot\w*|automatiz\w*|dron\w*)\b", "noto", "robot", "Robótica y Automatización", "#38bdf8"),
    (r"\b(c[oó]digo|programaci[oó]n|software|algoritmo\w*|app\w*|python)\b", "flat-color-icons", "command-line", "Código y Programación", "#34d399"),
    (r"\b(datos|anal[ií]tica|estad[ií]stica|m[eé]trica\w*|gr[aá]fic\w*)\b", "flat-color-icons", "combo-chart", "Datos y Analítica", "#38bdf8"),
    (r"\b(big bang|universo|cosmos|galaxia\w*|c[oó]smic\w*|estrella\w*)\b", "noto", "milky-way", "Cosmos y Astrofísica", "#c4b5fd"),
    (r"\b(planeta\w*|tierra|global\w*|mundo|colectivo)\b", "flat-color-icons", "globe", "Escala Global", "#34d399"),
    (r"\b(cohete\w*|espacio|sat[eé]lite\w*|[oó]rbita\w*|vanguardia)\b", "noto", "rocket", "Vanguardia Tecnológica", "#facc15"),
    (r"\b([aá]tomo\w*|cu[aá]ntic\w*|quark\w*|part[ií]cula\w*|electr[oó]n)\b", "noto", "atom-symbol", "Física Cuántica y Átomos", "#38bdf8"),
    (r"\b(energ[ií]a|electricidad|voltaje|bater[ií]a\w*|corriente|luz)\b", "flat-color-icons", "flash-on", "Energía y Electricidad", "#facc15"),
    (r"\b(telescopio\w*|curiosidad|explorar|descubrir|observar|pregunt\w*)\b", "noto", "telescope", "Curiosidad y Exploración", "#facc15"),
    (r"\b(ciencia\w*|cient[ií]fic\w*|laboratorio|experimento\w*|hip[oó]tesis|m[eé]todo)\b", "noto", "microscope", "Ciencia y Laboratorio", "#38bdf8"),
    (r"\b(nanobio\w*|adn|gen[eé]tic\w*|biotec\w*|c[eé]lula\w*|mol[eé]cula\w*|qu[ií]mic\w*)\b", "noto", "dna", "Nanobiotecnología y ADN", "#34d399"),
    (r"\b(sostenib\w*|clima\w*|ecol[oó]g\w*|ambiente|naturaleza|recursos|verde)\b", "flat-color-icons", "biohazard", "Sostenibilidad", "#34d399"),
    (r"\b(innovaci[oó]n|innovar|creativ\w*|idea\w*|invent\w*|futuro)\b", "flat-color-icons", "idea", "Innovación y Creatividad", "#facc15"),
    (r"\b(econom[ií]a|riqueza|empleo\w*|trabajo\w*|mercado\w*|pa[ií]s\w*|naci[oó]n|factura\w*|contable\w*|reentrenamiento)\b", "flat-color-icons", "bullish", "Economía y Futuro Laboral", "#34d399"),
    (r"\b(industria\w*|f[aá]brica\w*|ingenier[ií]a|m[aá]quina\w*|cadena\w*)\b", "flat-color-icons", "factory", "Industria e Ingeniería", "#facc15"),
    (r"\b(red(es)?|internet|telecom\w*|se[nñ]al\w*|fibra|antena\w*|nube|cloud)\b", "flat-color-icons", "Globe".lower(), "Redes y Conectividad", "#38bdf8"),
    (r"\b(estudiar|aprender|educaci[oó]n|carrera\w*|universidad\w*|escuela\w*|conocimiento)\b", "flat-color-icons", "reading", "Educación STEM", "#38bdf8"),
    (r"\b(est[aá]ndar\w*|[eé]tica|patente\w*|seguridad|norma\w*|ley\w*)\b", "flat-color-icons", "privacy", "Estándares y Ética", "#c4b5fd"),
    (r"\b(comunicaci[oó]n|llamada\w*|voz|mensaje\w*|interact\w*)\b", "flat-color-icons", "call-transfer", "Comunicación Digital", "#38bdf8"),
    (r"\b(salud|medicin\w*|hospital\w*|vida)\b", "flat-color-icons", "like", "Salud y Vida", "#f472b6"),
    (r"\b(tiempo|reloj|siglo|a[nñ]os|historia|evoluci[oó]n)\b", "flat-color-icons", "clock", "Evolución en el Tiempo", "#facc15"),
    (r"\b(engranaje\w*|sistema\w*|proceso\w*|optimiz\w*)\b", "flat-color-icons", "settings", "Sistemas y Procesos", "#38bdf8"),
]

# Fallbacks per chapter when a segment has no specific keyword hit
CHAPTER_FALLBACKS = {
    0: [("flat-color-icons", "idea", "Innovación STEM", "#facc15"), ("noto", "microscope", "Ciencia Aplicada", "#38bdf8"), ("flat-color-icons", "command-line", "Código y Tecnología", "#34d399"), ("noto", "rocket", "Tu Futuro STEM", "#facc15")],
    1: [("noto", "milky-way", "Cosmos y Galaxias", "#c4b5fd"), ("noto", "telescope", "Astrofísica", "#facc15"), ("noto", "rocket", "Espacio Profundo", "#38bdf8")],
    2: [("noto", "atom-symbol", "Átomos y Materia", "#38bdf8"), ("noto", "dna", "Química y Vida", "#34d399"), ("noto", "microscope", "Física Elemental", "#facc15")],
    3: [("flat-color-icons", "radar-plot", "Señales y Ondas", "#38bdf8"), ("flat-color-icons", "globe", "Redes Globales", "#34d399"), ("flat-color-icons", "electronics", "Transmisión Digital", "#facc15")],
    4: [("flat-color-icons", "electronics", "Silicio y Circuitos", "#facc15"), ("flat-color-icons", "flash-on", "Energía Eléctrica", "#38bdf8"), ("flat-color-icons", "settings", "Hardware STEM", "#34d399")],
    5: [("flat-color-icons", "command-line", "Código y Software", "#34d399"), ("noto", "brain", "Inteligencia Artificial", "#c4b5fd"), ("flat-color-icons", "combo-chart", "Datos y Modelos", "#38bdf8")],
    6: [("noto", "rocket", "Nueva Frontera", "#facc15"), ("noto", "atom-symbol", "Ciencia Cuántica", "#38bdf8"), ("noto", "dna", "Biotecnología", "#34d399")],
}

# Clean up sustainability icon choice if nicer exists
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
    """Devuelve (body_svg, width, height) desde @iconify-json/* instalado localmente."""
    candidates = [(pack, name), ("flat-color-icons", "globe" if "sosten" in name else name), (fallback_pack, fallback_name), ("noto", "sparkles")]
    for pk, nm in candidates:
        data = _load_pack(pk)
        icons = data.get("icons") or {}
        if nm in icons:
            ic = icons[nm]
            w = int(ic.get("width") or data.get("width") or 48)
            h = int(ic.get("height") or data.get("height") or 48)
            return str(ic.get("body") or ""), w, h
    # Absolute fallback vector circle
    return '<circle cx="24" cy="24" r="18" fill="#38bdf8"/>', 48, 48


def inline_icon_svg(
    text: str,
    size: int = 64,
    fallback: tuple[str, str] = ("flat-color-icons", "idea"),
    avoid: set[tuple[str, str]] | None = None,
    force: tuple[str, str] | None = None,
) -> tuple[str, tuple[str, str]]:
    """
    Devuelve (svg_html, (pack, name)) listo para incrustar inline en HyperFrames.
    Si 'avoid' contiene íconos ya usados, prioriza otra regla coincidente distinta.
    """
    chosen: tuple[str, str] | None = force
    if chosen is None:
        low = str(text or "").lower()
        matches = []
        for pat, pack, name, _label, _acc in VISUAL_RULES:
            if re.search(pat, low, re.IGNORECASE):
                pk, nm = ("noto", "herb") if name == "biohazard" else (pack, name)
                if (pk, nm) not in matches:
                    matches.append((pk, nm))
        for m in matches:
            if not avoid or m not in avoid:
                chosen = m
                break
        if chosen is None and matches:
            chosen = matches[0]
        if chosen is None:
            chosen = fallback
    body, iw, ih = _resolve_icon_svg(chosen[0], chosen[1], fallback[0], fallback[1])
    svg = f'<svg viewBox="0 0 {iw} {ih}" width="{size}" height="{size}" style="display:block;flex-shrink:0;">{body}</svg>'
    return svg, chosen


def _match_rule(text: str) -> tuple[str, str, str, str] | None:
    low = str(text or "").lower()
    for pat, pack, name, label, acc in VISUAL_RULES:
        if re.search(pat, low, re.IGNORECASE):
            # Prefer nicer sustainability leaf/earth if biohazard matched
            if name == "biohazard":
                return ("noto", "herb", label, acc)
            return (pack, name, label, acc)
    return None


def _render_card_svg(pack: str, name: str, label: str, acc: str, out_svg: Path):
    body, iw, ih = _resolve_icon_svg(pack, name)
    safe_lbl = html.escape(label[:34])
    # Fit icon cleanly inside 230×230 centered box at (315, 76)
    scale = min(230.0 / max(1, iw), 230.0 / max(1, ih))
    tx = 430.0 - (iw * scale) / 2.0
    ty = 190.0 - (ih * scale) / 2.0
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="420" viewBox="0 0 860 420">
  <defs>
    <radialGradient id="halo" cx="50%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.34"/>
      <stop offset="62%" stop-color="{acc}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0" y="0" width="860" height="420" rx="22" fill="#0d1526" fill-opacity="0.0"/>
  <circle cx="430" cy="190" r="185" fill="url(#halo)"/>
  <circle cx="430" cy="190" r="142" fill="none" stroke="{acc}" stroke-width="2" stroke-opacity="0.30" stroke-dasharray="10 8"/>
  <g transform="translate({tx:.2f},{ty:.2f}) scale({scale:.4f})">
    {body}
  </g>
  <rect x="190" y="340" width="480" height="54" rx="27" fill="#0f172a" fill-opacity="0.92" stroke="{acc}" stroke-width="2.5"/>
  <text x="430" y="376" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="25" font-weight="700" fill="#f8fafc">{safe_lbl}</text>
  <rect x="290" y="16" width="280" height="32" rx="16" fill="{acc}" fill-opacity="0.16" stroke="{acc}" stroke-width="1.5"/>
  <text x="430" y="38" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="15" font-weight="700" fill="{acc}" letter-spacing="1.4">CONCEPTO EN VOZ</text>
</svg>
"""
    out_svg.write_text(svg, encoding="utf-8")


def _rasterize_svg_to_png(svg_path: Path, png_path: Path) -> bool:
    proc = subprocess.run(
        ["ffmpeg", "-y", "-i", str(svg_path), "-vf", "scale=860:420:flags=lanczos", str(png_path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return proc.returncode == 0 and png_path.exists() and png_path.stat().st_size > 1000


def build_synced_visual_stream(
    entries: list[tuple[float, float, str]],
    total_dur: float,
    work_dir: Path,
    pal: dict,
    theme: dict,
) -> Path | None:
    """
    Construye una línea de tiempo de tarjetas PNG 860×420 sincronizadas con lo que
    dice la voz en cada momento. Devuelve ruta a visuals_concat.txt o None si falla.
    """
    if not ICONS_BASE.exists():
        print("==> AVISO: no se encontraron librerías Iconify en engine/icons/node_modules", flush=True)
        return None

    work_dir.mkdir(parents=True, exist_ok=True)
    ch_num = int((theme or {}).get("ch_num", 0))
    fallbacks = CHAPTER_FALLBACKS.get(ch_num, CHAPTER_FALLBACKS[0])
    fb_idx = 0

    # Build timeline blocks with minimum hold 3.2s so visuals feel lively but readable
    timeline: list[tuple[float, float, tuple[str, str, str, str]]] = []
    min_hold = 3.2
    cur_t = 0.0
    cur_scene = fallbacks[0]

    for s, e, txt in entries:
        hit = _match_rule(txt)
        if hit is not None and hit != cur_scene and (s - cur_t) >= min_hold:
            timeline.append((cur_t, s, cur_scene))
            cur_t = s
            cur_scene = hit
        elif (s - cur_t) >= 12.0:
            # Keep video visually dynamic even during long abstract paragraphs
            timeline.append((cur_t, s, cur_scene))
            cur_t = s
            fb_idx = (fb_idx + 1) % len(fallbacks)
            cur_scene = fallbacks[fb_idx]

    # Always append the final certification scene cleanly when final CTA starts
    if total_dur > cur_t:
        timeline.append((cur_t, total_dur, cur_scene))

    if not timeline:
        timeline = [(0.0, max(1.0, total_dur), fallbacks[0])]

    # Render each unique scene PNG once
    png_map: dict[tuple[str, str, str, str], Path] = {}
    unique_scenes = list(dict.fromkeys(sc for _, _, sc in timeline))
    print(f"==> Generando {len(unique_scenes)} ilustración(es) vectorial(es) única(s) para {len(timeline)} cambios visuales...", flush=True)
    for sc in unique_scenes:
        pk, nm, lbl, acc = sc
        digest = hashlib.md5(f"{pk}:{nm}:{lbl}:{acc}".encode("utf-8")).hexdigest()[:10]
        svg_p = work_dir / f"scene_{digest}.svg"
        png_p = work_dir / f"scene_{digest}.png"
        if not png_p.exists():
            _render_card_svg(pk, nm, lbl, acc, svg_p)
            if not _rasterize_svg_to_png(svg_p, png_p):
                print(f"==> AVISO: falló rasterizar {pk}:{nm}", flush=True)
                continue
        png_map[sc] = png_p

    if not png_map:
        return None

    concat_lines = []
    last_valid_png = next(iter(png_map.values()))
    for st, en, sc in timeline:
        dur = max(0.5, round(en - st, 3))
        png_p = png_map.get(sc, last_valid_png)
        last_valid_png = png_p
        concat_lines.append(f"file '{png_p.resolve()}'")
        concat_lines.append(f"duration {dur:.3f}")
    # FFmpeg concat demuxer requires repeating the final file
    concat_lines.append(f"file '{last_valid_png.resolve()}'")

    concat_path = work_dir / "visuals_concat.txt"
    concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    return concat_path
