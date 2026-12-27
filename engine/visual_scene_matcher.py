#!/usr/bin/env python3
"""
Motor de Mapas Conceptuales e ilustraciones vectoriales interactivas sincronizadas
para YouTube (v7) + inline_icon_svg() para Reels.
Usa librerías open-source instaladas localmente en engine/icons/node_modules:
  - @iconify-json/flat-color-icons (329 iconos)
  - @iconify-json/noto (3,819 ilustraciones a color)
Características v7:
  - 50+ conceptos STEM con iconos distintos (cero repetición en escenas cercanas)
  - 4 layouts interconectados rotativos (860×386):
      1. concept_map: mapa mental de 3 nodos con curvas y flechas
      2. flow_chain: cadena horizontal de 3 pasos (A → B → C)
      3. dual_compare: par interconectado (A ↔ B) con puente luminoso
      4. hub_spoke: nodo central con 3 conceptos satélite extraídos de la voz
  - Sin etiqueta "CONCEPTO EN VOZ"
"""
import hashlib
import html
import json
import re
import subprocess
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_BASE = ROOT / "engine" / "icons" / "node_modules" / "@iconify-json"

# (regex, icon_pack, icon_name, label, accent_hex)
VISUAL_RULES = [
    (r"\b(certif\w*|diploma\w*|acredit\w*)\b", "flat-color-icons", "diploma-2", "Certificación JovenSTEM", "#facc15"),
    (r"\b(valida\w*|verificar|comprob\w*)\b", "flat-color-icons", "approval", "Valida tu aprendizaje", "#34d399"),
    (r"\b(tutor|joven\s*stem|jovenes\s*stem)\b", "flat-color-icons", "graduation-cap", "Tutor IA · JovenSTEM", "#38bdf8"),
    (r"\b(pantalla\w*|monitor\w*|display\w*)\b", "flat-color-icons", "multiple-devices", "Pantallas y Displays", "#38bdf8"),
    (r"\b(tel[eé]fono\w*|smartphone\w*|celular\w*|m[oó]vil\w*)\b", "flat-color-icons", "iphone", "Smartphones", "#38bdf8"),
    (r"\b(c[aá]mara\w*|lente\w*|fotograf\w*)\b", "flat-color-icons", "camera", "Óptica y Cámaras", "#facc15"),
    (r"\b(sensor\w*|detect\w*|radar\w*)\b", "flat-color-icons", "radar-plot", "Sensores", "#34d399"),
    (r"\b(microchip\w*|chip\w*|silicio|procesador\w*|cpu|transistor\w*)\b", "flat-color-icons", "electronics", "Microchips", "#facc15"),
    (r"\b(inteligencia artificial|\bia\b|neuronal\w*|modelo\w* ia|machine learning|llm)\b", "noto", "brain", "Inteligencia Artificial", "#c4b5fd"),
    (r"\b(rob[oó]tic\w*|robot\w*|dron\w*)\b", "noto", "robot", "Robótica", "#38bdf8"),
    (r"\b(automatiz\w*|engranaje\w*|aut[oó]mat\w*)\b", "flat-color-icons", "automatic", "Automatización", "#facc15"),
    (r"\b(c[oó]digo|programaci[oó]n|software|algoritmo\w*|python)\b", "flat-color-icons", "command-line", "Código y Software", "#34d399"),
    (r"\b(app\w*|plataforma\w*|interfaz|web)\b", "flat-color-icons", "template", "Plataformas Digitales", "#38bdf8"),
    (r"\b(datos|anal[ií]tica|estad[ií]stica|m[eé]trica\w*|gr[aá]fic\w*)\b", "flat-color-icons", "combo-chart", "Datos y Analítica", "#38bdf8"),
    (r"\b(big bang|universo|cosmos|galaxia\w*|c[oó]smic\w*)\b", "noto", "milky-way", "Cosmos y Galaxias", "#c4b5fd"),
    (r"\b(estrella\w*|sol|luz estelar|supernova)\b", "noto", "glowing-star", "Estrellas y Luz", "#facc15"),
    (r"\b(planeta\w*|tierra|global\w*|mundo|colectivo)\b", "flat-color-icons", "globe", "Escala Global", "#34d399"),
    (r"\b(cohete\w*|espacio|vanguardia|despeg\w*)\b", "noto", "rocket", "Vanguardia", "#facc15"),
    (r"\b(sat[eé]lite\w*|[oó]rbita\w*|espacial)\b", "noto", "satellite", "Satélites y Órbita", "#38bdf8"),
    (r"\b([aá]tomo\w*|cu[aá]ntic\w*|quark\w*|part[ií]cula\w*|electr[oó]n)\b", "noto", "atom-symbol", "Física Cuántica", "#38bdf8"),
    (r"\b(energ[ií]a|electricidad|voltaje|bater[ií]a\w*|corriente)\b", "flat-color-icons", "flash-on", "Energía Eléctrica", "#facc15"),
    (r"\b(telescopio\w*|observar|mirar)\b", "noto", "telescope", "Observación", "#facc15"),
    (r"\b(curiosidad|pregunt\w*|cuestion\w*|duda\w*)\b", "flat-color-icons", "questions", "Curiosidad", "#c4b5fd"),
    (r"\b(explorar|descubrir|aventura|camino|ruta)\b", "noto", "compass", "Exploración", "#34d399"),
    (r"\b(ciencia\w*|cient[ií]fic\w*|laboratorio|microscopio)\b", "noto", "microscope", "Ciencia", "#38bdf8"),
    (r"\b(experimento\w*|hip[oó]tesis|prueba\w*|ensayo)\b", "noto", "test-tube", "Experimentación", "#34d399"),
    (r"\b(nanobio\w*|adn|gen[eé]tic\w*|biotec\w*)\b", "noto", "dna", "Nanobiotecnología", "#34d399"),
    (r"\b(c[eé]lula\w*|mol[eé]cula\w*|qu[ií]mic\w*|reacci[oó]n)\b", "noto", "alembic", "Química y Vida", "#c4b5fd"),
    (r"\b(sostenib\w*|clima|ecol[oó]g\w*|ambiente|naturaleza|verde)\b", "noto", "herb", "Sostenibilidad", "#34d399"),
    (r"\b(recursos|agua|planeta verde|renovable)\b", "flat-color-icons", "biohazard", "Recursos", "#34d399"),
    (r"\b(innovaci[oó]n|innovar|idea\w*|invent\w*)\b", "flat-color-icons", "idea", "Innovación", "#facc15"),
    (r"\b(creativ\w*|dise[nñ]\w*|imagina\w*)\b", "noto", "artist-palette", "Creatividad", "#f472b6"),
    (r"\b(econom[ií]a|riqueza|finanz\w*|dinero|valor|capital)\b", "flat-color-icons", "bullish", "Economía", "#34d399"),
    (r"\b(empleo\w*|trabajo\w*|laboral|reentrenamiento|profesion\w*)\b", "flat-color-icons", "briefcase", "Futuro Laboral", "#facc15"),
    (r"\b(mercado\w*|pa[ií]s\w*|naci[oó]n|comercio|export\w*)\b", "flat-color-icons", "bar-chart", "Competitividad", "#38bdf8"),
    (r"\b(industria\w*|f[aá]brica\w*|manufactur\w*)\b", "flat-color-icons", "factory", "Industria", "#facc15"),
    (r"\b(ingenier[ií]a|construir|estructura|arquitect\w*)\b", "flat-color-icons", "engineering", "Ingeniería", "#38bdf8"),
    (r"\b(factura\w*|contable\w*|c[aá]lculo|matem[aá]tic\w*)\b", "flat-color-icons", "calculator", "Cálculo y Finanzas", "#38bdf8"),
    (r"\b(red(es)?|internet|telecom\w*|conectiv\w*|nube|cloud)\b", "flat-color-icons", "mind-map", "Redes y Nodos", "#38bdf8"),
    (r"\b(se[nñ]al\w*|onda\w*|fibra|antena\w*|frecuencia)\b", "noto", "satellite-antenna", "Señales", "#facc15"),
    (r"\b(estudiar|aprender|carrera\w*|conocimiento|educaci[oó]n)\b", "flat-color-icons", "reading", "Aprendizaje", "#38bdf8"),
    (r"\b(universidad\w*|escuela\w*|aula|curso|m[oó]dulo)\b", "flat-color-icons", "library", "Formación STEM", "#c4b5fd"),
    (r"\b(est[aá]ndar\w*|norma\w*|regla\w*|criterio)\b", "flat-color-icons", "rules", "Estándares", "#facc15"),
    (r"\b([eé]tica|responsab\w*|seguridad|privacidad)\b", "flat-color-icons", "privacy", "Ética y Seguridad", "#c4b5fd"),
    (r"\b(patente\w*|propiedad|derecho|registro)\b", "flat-color-icons", "document", "Patentes", "#facc15"),
    (r"\b(comunicaci[oó]n|llamada\w*|voz|mensaje\w*|interact\w*)\b", "flat-color-icons", "call-transfer", "Comunicación", "#38bdf8"),
    (r"\b(salud|medicin\w*|hospital\w*|biolog\w*)\b", "noto", "stethoscope", "Salud y Ciencia", "#f472b6"),
    (r"\b(tiempo|reloj|siglo|a[nñ]os|historia|evoluci[oó]n|futuro)\b", "flat-color-icons", "clock", "Evolución", "#facc15"),
    (r"\b(sistema\w*|proceso\w*|optimiz\w*|cadena\w*)\b", "flat-color-icons", "workflow", "Sistemas", "#38bdf8"),
    (r"\b(equipo\w*|colabora\w*|sociedad|comunidad|personas|humano)\b", "flat-color-icons", "collaboration", "Impacto Humano", "#34d399"),
    (r"\b(meta|objetivo|logro|[eé]xito|progreso|avanz\w*)\b", "noto", "trophy", "Progreso", "#facc15"),
    (r"\b(cerebro|mente|pensar|l[oó]gic\w*|inteligencia)\b", "flat-color-icons", "positive-dynamic", "Pensamiento STEM", "#c4b5fd"),
    (r"\b(soluci[oó]n|resolver|reto|desaf[ií]o|problema)\b", "noto", "puzzle-piece", "Resolución", "#34d399"),
]

# Diverse fallback bank per chapter (cycled cleanly with zero immediate repeat)
CHAPTER_FALLBACKS = {
    0: [
        ("flat-color-icons", "idea", "Innovación", "#facc15"),
        ("noto", "microscope", "Ciencia", "#38bdf8"),
        ("flat-color-icons", "command-line", "Código", "#34d399"),
        ("noto", "rocket", "Futuro STEM", "#facc15"),
        ("flat-color-icons", "mind-map", "Conexión", "#c4b5fd"),
        ("flat-color-icons", "bullish", "Crecimiento", "#34d399"),
        ("flat-color-icons", "workflow", "Procesos", "#38bdf8"),
        ("noto", "puzzle-piece", "Soluciones", "#facc15"),
        ("flat-color-icons", "collaboration", "Impacto", "#34d399"),
        ("noto", "compass", "Rumbo", "#c4b5fd"),
    ],
    1: [
        ("noto", "milky-way", "Cosmos", "#c4b5fd"),
        ("noto", "telescope", "Astrofísica", "#facc15"),
        ("noto", "rocket", "Espacio", "#38bdf8"),
        ("noto", "glowing-star", "Estrellas", "#facc15"),
        ("noto", "satellite", "Órbita", "#38bdf8"),
        ("noto", "atom-symbol", "Física", "#34d399"),
    ],
    2: [
        ("noto", "atom-symbol", "Átomos", "#38bdf8"),
        ("noto", "dna", "Genética", "#34d399"),
        ("noto", "alembic", "Química", "#c4b5fd"),
        ("noto", "microscope", "Biología", "#facc15"),
        ("noto", "test-tube", "Laboratorio", "#38bdf8"),
    ],
    3: [
        ("flat-color-icons", "radar-plot", "Señales", "#38bdf8"),
        ("flat-color-icons", "globe", "Redes", "#34d399"),
        ("noto", "satellite-antenna", "Antenas", "#facc15"),
        ("flat-color-icons", "mind-map", "Topología", "#c4b5fd"),
    ],
    4: [
        ("flat-color-icons", "electronics", "Silicio", "#facc15"),
        ("flat-color-icons", "flash-on", "Voltaje", "#38bdf8"),
        ("flat-color-icons", "automatic", "Circuitos", "#34d399"),
        ("flat-color-icons", "engineering", "Hardware", "#c4b5fd"),
    ],
    5: [
        ("flat-color-icons", "command-line", "Código", "#34d399"),
        ("noto", "brain", "IA", "#c4b5fd"),
        ("flat-color-icons", "combo-chart", "Datos", "#38bdf8"),
        ("flat-color-icons", "workflow", "Algoritmos", "#facc15"),
    ],
    6: [
        ("noto", "rocket", "Frontera", "#facc15"),
        ("noto", "atom-symbol", "Cuántica", "#38bdf8"),
        ("noto", "dna", "Biotech", "#34d399"),
        ("noto", "trophy", "Futuro", "#c4b5fd"),
    ],
}

_SPANISH_STOP = {
    "para", "como", "sobre", "entre", "desde", "hasta", "donde", "cuando",
    "porque", "quien", "esta", "este", "estos", "estas", "todo", "toda",
    "todos", "todas", "unos", "unas", "pero", "sino", "mas", "menos",
    "muy", "solo", "aqui", "alla", "sera", "estan", "estar", "tiene",
    "tienen", "hacer", "puede", "pueden", "cada", "otra", "otro", "otros",
    "otras", "mismo", "misma", "nuestro", "nuestra", "forma", "formas",
    "parte", "gran", "mayor", "mejor", "antes", "ahora", "luego", "desde",
    "hacia", "mediante", "través", "traves", "siendo", "haber", "sobre",
    "también", "tambien", "mucho", "mucha", "muchos", "muchas", "poco",
    "alguno", "alguna", "algunos", "algunas", "esos", "esas", "este",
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
        ("noto", "herb") if name == "biohazard" else (pack, name),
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
            pk, nm = ("noto", "herb") if name == "biohazard" else (pack, name)
            if (pk, nm) not in seen:
                seen.add((pk, nm))
                hits.append((pk, nm, label, acc))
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


def _extract_chips(text: str, limit: int = 3) -> list[str]:
    words = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]{5,}", str(text or ""))
    out = []
    seen = set()
    for w in words:
        low = w.lower()
        if low in _SPANISH_STOP or low in seen:
            continue
        seen.add(low)
        out.append(w[:1].upper() + w[1:].lower())
        if len(out) >= limit:
            break
    while len(out) < limit:
        out.append(["Ciencia", "Idea", "Futuro"][len(out) % 3])
    return out


def _render_layout_svg(
    layout: str,
    nodes: list[tuple[str, str, str, str]],
    chips: list[str],
    out_svg: Path,
):
    """Renderiza una tarjeta SVG interactiva 860×386 sin 'CONCEPTO EN VOZ'."""
    n0 = nodes[0]
    n1 = nodes[1] if len(nodes) > 1 else ("flat-color-icons", "idea", "Idea", "#facc15")
    n2 = nodes[2] if len(nodes) > 2 else ("noto", "rocket", "Futuro", "#34d399")
    acc0, acc1, acc2 = n0[3], n1[3], n2[3]

    defs = f"""
  <defs>
    <radialGradient id="h0" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc0}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{acc0}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="h1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc1}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{acc1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="h2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{acc2}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{acc2}" stop-opacity="0"/>
    </radialGradient>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="{acc0}"/>
    </marker>
  </defs>"""

    if layout == "concept_map":
        # 3-node connected mind map (top center -> bottom left + bottom right)
        content = f"""
  <circle cx="430" cy="116" r="115" fill="url(#h0)"/>
  <circle cx="195" cy="285" r="88" fill="url(#h1)"/>
  <circle cx="665" cy="285" r="88" fill="url(#h2)"/>
  <path d="M352 146 Q255 166 226 218" fill="none" stroke="{acc1}" stroke-width="4" stroke-dasharray="9 6" marker-end="url(#arr)"/>
  <path d="M508 146 Q605 166 634 218" fill="none" stroke="{acc2}" stroke-width="4" stroke-dasharray="9 6" marker-end="url(#arr)"/>
  <line x1="278" y1="286" x2="582" y2="286" stroke="#38bdf8" stroke-width="2.5" stroke-dasharray="6 8" opacity="0.55"/>
  <rect x="330" y="24" width="200" height="148" rx="26" fill="#0f172a" fill-opacity="0.90" stroke="{acc0}" stroke-width="3"/>
  {_icon_group_svg(n0[0], n0[1], 430, 88, 96)}
  <text x="430" y="158" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="19" font-weight="700" fill="#f8fafc">{html.escape(n0[2][:20])}</text>
  <rect x="85" y="220" width="220" height="136" rx="22" fill="#0f172a" fill-opacity="0.90" stroke="{acc1}" stroke-width="2.5"/>
  {_icon_group_svg(n1[0], n1[1], 195, 276, 76)}
  <text x="195" y="338" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="18" font-weight="700" fill="#e2e8f0">{html.escape(n1[2][:20])}</text>
  <rect x="555" y="220" width="220" height="136" rx="22" fill="#0f172a" fill-opacity="0.90" stroke="{acc2}" stroke-width="2.5"/>
  {_icon_group_svg(n2[0], n2[1], 665, 276, 76)}
  <text x="665" y="338" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="18" font-weight="700" fill="#e2e8f0">{html.escape(n2[2][:20])}</text>"""
    elif layout == "flow_chain":
        # 3-step horizontal cause-and-effect chain: N0 -> N1 -> N2
        content = f"""
  <circle cx="150" cy="193" r="105" fill="url(#h0)"/>
  <circle cx="430" cy="193" r="105" fill="url(#h1)"/>
  <circle cx="710" cy="193" r="105" fill="url(#h2)"/>
  <line x1="252" y1="193" x2="322" y2="193" stroke="{acc0}" stroke-width="5" marker-end="url(#arr)"/>
  <line x1="532" y1="193" x2="602" y2="193" stroke="{acc1}" stroke-width="5" marker-end="url(#arr)"/>
  <rect x="40" y="96" width="212" height="194" rx="24" fill="#0f172a" fill-opacity="0.90" stroke="{acc0}" stroke-width="3"/>
  {_icon_group_svg(n0[0], n0[1], 146, 174, 108)}
  <text x="146" y="268" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="18" font-weight="700" fill="#f8fafc">{html.escape(n0[2][:18])}</text>
  <rect x="324" y="96" width="212" height="194" rx="24" fill="#0f172a" fill-opacity="0.90" stroke="{acc1}" stroke-width="3"/>
  {_icon_group_svg(n1[0], n1[1], 430, 174, 108)}
  <text x="430" y="268" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="18" font-weight="700" fill="#f8fafc">{html.escape(n1[2][:18])}</text>
  <rect x="608" y="96" width="212" height="194" rx="24" fill="#0f172a" fill-opacity="0.90" stroke="{acc2}" stroke-width="3"/>
  {_icon_group_svg(n2[0], n2[1], 714, 174, 108)}
  <text x="714" y="268" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="18" font-weight="700" fill="#f8fafc">{html.escape(n2[2][:18])}</text>
  <rect x="275" y="322" width="310" height="38" rx="19" fill="#0f172a" fill-opacity="0.88" stroke="{acc0}" stroke-width="1.8"/>
  <text x="430" y="347" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="17" font-weight="700" fill="{acc0}">Conexión · {html.escape(chips[0][:18])}</text>"""
    elif layout == "dual_compare":
        # Interconnected pair A <-> B
        content = f"""
  <circle cx="235" cy="186" r="138" fill="url(#h0)"/>
  <circle cx="625" cy="186" r="138" fill="url(#h1)"/>
  <line x1="355" y1="186" x2="505" y2="186" stroke="{acc0}" stroke-width="5" stroke-dasharray="10 6" marker-start="url(#arr)" marker-end="url(#arr)"/>
  <rect x="85" y="68" width="275" height="236" rx="28" fill="#0f172a" fill-opacity="0.90" stroke="{acc0}" stroke-width="3"/>
  {_icon_group_svg(n0[0], n0[1], 222, 166, 140)}
  <text x="222" y="278" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="22" font-weight="700" fill="#f8fafc">{html.escape(n0[2][:22])}</text>
  <rect x="500" y="68" width="275" height="236" rx="28" fill="#0f172a" fill-opacity="0.90" stroke="{acc1}" stroke-width="3"/>
  {_icon_group_svg(n1[0], n1[1], 638, 166, 140)}
  <text x="638" y="278" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="22" font-weight="700" fill="#f8fafc">{html.escape(n1[2][:22])}</text>
  <circle cx="430" cy="186" r="28" fill="#0f172a" stroke="{acc1}" stroke-width="3"/>
  <text x="430" y="196" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="26" font-weight="900" fill="{acc0}">↔</text>
  <text x="430" y="352" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="19" font-weight="700" fill="#cbd5e1">{html.escape(chips[0])}  ·  {html.escape(chips[1])}  ·  {html.escape(chips[2])}</text>"""
    else:
        # hub_spoke: spotlight central icon + 3 orbiting spoken keyword chips
        content = f"""
  <circle cx="430" cy="186" r="158" fill="url(#h0)"/>
  <circle cx="430" cy="186" r="118" fill="none" stroke="{acc0}" stroke-width="2.5" stroke-dasharray="10 8" opacity="0.45"/>
  <line x1="210" y1="104" x2="352" y2="152" stroke="{acc1}" stroke-width="3.5" stroke-dasharray="7 6"/>
  <line x1="650" y1="104" x2="508" y2="152" stroke="{acc2}" stroke-width="3.5" stroke-dasharray="7 6"/>
  <line x1="210" y1="268" x2="352" y2="220" stroke="{acc0}" stroke-width="3.5" stroke-dasharray="7 6"/>
  <line x1="650" y1="268" x2="508" y2="220" stroke="#38bdf8" stroke-width="3.5" stroke-dasharray="7 6"/>
  <circle cx="430" cy="186" r="94" fill="#0f172a" fill-opacity="0.92" stroke="{acc0}" stroke-width="3.5"/>
  {_icon_group_svg(n0[0], n0[1], 430, 186, 130)}
  <rect x="38" y="72" width="194" height="58" rx="29" fill="#0f172a" stroke="{acc1}" stroke-width="2.5"/>
  <text x="135" y="108" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="20" font-weight="700" fill="#f8fafc">{html.escape(chips[0][:15])}</text>
  <rect x="628" y="72" width="194" height="58" rx="29" fill="#0f172a" stroke="{acc2}" stroke-width="2.5"/>
  <text x="725" y="108" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="20" font-weight="700" fill="#f8fafc">{html.escape(chips[1][:15])}</text>
  <rect x="38" y="242" width="194" height="58" rx="29" fill="#0f172a" stroke="{acc0}" stroke-width="2.5"/>
  <text x="135" y="278" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="20" font-weight="700" fill="#f8fafc">{html.escape(chips[2][:15])}</text>
  <rect x="628" y="242" width="194" height="58" rx="29" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5"/>
  <text x="725" y="278" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="19" font-weight="700" fill="{acc0}">{html.escape(n1[2][:15])}</text>
  <rect x="240" y="316" width="380" height="48" rx="24" fill="#0f172a" fill-opacity="0.94" stroke="{acc0}" stroke-width="2.5"/>
  <text x="430" y="348" text-anchor="middle" font-family="Noto Sans, Inter, sans-serif" font-size="22" font-weight="700" fill="#f8fafc">{html.escape(n0[2][:26])}</text>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="386" viewBox="0 0 860 386">
{defs}
{content}
</svg>
"""
    out_svg.write_text(svg, encoding="utf-8")


def _rasterize_svg_to_png(svg_path: Path, png_path: Path) -> bool:
    proc = subprocess.run(
        ["ffmpeg", "-y", "-i", str(svg_path), "-vf", "scale=860:386:flags=lanczos", str(png_path)],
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
    Construye una secuencia de Mapas Conceptuales e ilustraciones interconectadas
    860×386 sin repetir el icono principal en escenas cercanas y sin "CONCEPTO EN VOZ".
    """
    if not ICONS_BASE.exists():
        print("==> AVISO: no se encontraron librerías Iconify en engine/icons/node_modules", flush=True)
        return None

    work_dir.mkdir(parents=True, exist_ok=True)
    ch_num = int((theme or {}).get("ch_num", 0))
    fallbacks = CHAPTER_FALLBACKS.get(ch_num, CHAPTER_FALLBACKS[0])
    layouts = ["concept_map", "flow_chain", "dual_compare", "hub_spoke"]

    # Build a rich list of non-repeating ~5.5s beats aligned to narration cues
    recent_keys: deque[tuple[str, str]] = deque(maxlen=10)
    fb_idx = 0
    raw_beats: list[tuple[float, float, str, list[tuple[str, str, str, str]]]] = []

    def _pick_distinct(candidates: list[tuple[str, str, str, str]], extra_avoid: set[tuple[str, str]]) -> tuple[str, str, str, str]:
        nonlocal fb_idx
        for c in candidates:
            k = (c[0], c[1])
            if k not in recent_keys and k not in extra_avoid:
                return c
        for _ in range(len(fallbacks)):
            c = fallbacks[fb_idx % len(fallbacks)]
            fb_idx += 1
            k = (c[0], c[1])
            if k not in extra_avoid and k not in recent_keys:
                return c
        for _ in range(len(fallbacks)):
            c = fallbacks[fb_idx % len(fallbacks)]
            fb_idx += 1
            if (c[0], c[1]) not in extra_avoid:
                return c
        return fallbacks[0]

    # Segment entries into visual beats (~4.5s - 7.5s)
    beat_start = 0.0
    beat_texts: list[str] = []
    for idx, (s, e, txt) in enumerate(entries):
        beat_texts.append(txt)
        is_last = idx == len(entries) - 1
        span = e - beat_start
        hits = _match_all_rules(txt)
        should_cut = is_last or span >= 7.0 or (span >= 4.2 and any((h[0], h[1]) not in recent_keys for h in hits))
        if should_cut:
            combined = " ".join(beat_texts)
            all_hits = _match_all_rules(combined)
            used_local: set[tuple[str, str]] = set()
            nodes = []
            for _ in range(3):
                chosen = _pick_distinct(all_hits, used_local)
                used_local.add((chosen[0], chosen[1]))
                nodes.append(chosen)
            recent_keys.append((nodes[0][0], nodes[0][1]))
            end_t = total_dur if is_last else e
            raw_beats.append((beat_start, max(beat_start + 1.0, end_t), combined, nodes))
            beat_start = end_t
            beat_texts = []

    if not raw_beats:
        raw_beats = [(0.0, max(1.0, total_dur), "", [fallbacks[0], fallbacks[1 % len(fallbacks)], fallbacks[2 % len(fallbacks)]])]

    # Render unique SVGs to PNGs
    concat_lines = []
    last_png = None
    print(f"==> Generando {len(raw_beats)} mapas conceptuales/escenas interactivas únicas (cero repetición cercana)...", flush=True)
    for b_idx, (st, en, combined_txt, nodes) in enumerate(raw_beats):
        layout = layouts[b_idx % len(layouts)]
        chips = _extract_chips(combined_txt, limit=3)
        sig = hashlib.md5(f"v7:{layout}:{nodes}:{chips}".encode("utf-8")).hexdigest()[:12]
        svg_p = work_dir / f"map_{sig}.svg"
        png_p = work_dir / f"map_{sig}.png"
        if not png_p.exists():
            _render_layout_svg(layout, nodes, chips, svg_p)
            if not _rasterize_svg_to_png(svg_p, png_p):
                print(f"==> AVISO: falló rasterizar {layout} #{b_idx}", flush=True)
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
