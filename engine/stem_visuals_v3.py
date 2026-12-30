#!/usr/bin/env python3
"""
Capa visual STEM procedural v3 Pro (SVG animado determinista por GSAP).
- Clasifica cada Reel en uno de 7 dominios STEM reales según su contenido y capítulo:
    1. cosmos   — órbitas concéntricas + estrellas pulsantes + cometa
    2. atom     — 3 elipses orbitales + electrones girando + núcleo pulsante
    3. bio      — doble hélice ADN oscilando con pares de bases
    4. network  — 5 nodos conectados con paquetes de datos fluyendo (stroke-dashoffset)
    5. chip     — pistas PCB/microchip con señales eléctricas recorriendo trazas
    6. code_ai  — red neuronal de 3 capas disparando activaciones + barras de código
    7. science  — brújula/radar de precisión + curva de telemetría dibujándose
- Solo genera tweens GSAP deterministas sobre `tl` (cero requestAnimationFrame ni CSS
  infinito), garantizando captura frame-a-frame perfecta en HyperFrames.
"""
import re


def _classify_domain(mod_id: str, text_blob: str) -> str:
    low = (text_blob or "").lower()
    if re.search(r"\b(hip[oó]tesis|experimento|m[eé]todo cient|observaci[oó]n|falsable|causalidad|correlaci[oó]n|doble ciego|reproducib|br[uú]jula|teor[ií]a|leyes cient)\b", low):
        return "science"
    if re.search(r"\b(big bang|universo|galaxia|estrella|cosmos|supernova|agujero negro|telescopio|planeta|[oó]rbita|luz|a[nñ]os luz|espacio)\b", low):
        return "cosmos"
    if re.search(r"\b(adn|arn|gen[eé]tic|c[eé]lula|biolog|prote[ií]na|mol[eé]cula|biomol|virus|bacteria|nanobio|evoluci[oó]n)\b", low):
        return "bio"
    if re.search(r"\b([aá]tomo|cu[aá]ntic|electr[oó]n|prot[oó]n|neutr[oó]n|fot[oó]n|quark|plasma|fusi[oó]n|part[ií]cula|f[ií]sica|qu[ií]mica)\b", low):
        return "atom"
    if re.search(r"\b(wi-?fi|5g|4g|tcp|ip|http|dns|red(es)?|sat[eé]lite|fibra [oó]ptica|antena|paquete|internet|telecom|router|bluetooth)\b", low):
        return "network"
    if re.search(r"\b(chip|microchip|silicio|transistor|semiconductor|procesador|cpu|gpu|circuito|pcb|voltaje|hardware|bater[ií]a|sensor|diodo|led|oled)\b", low):
        return "chip"
    if re.search(r"\b(c[oó]digo|python|algoritmo|software|programaci[oó]n|inteligencia artificial|\bia\b|red neuronal|llm|modelo|machine learning|api|sql|cloud)\b", low):
        return "code_ai"
    try:
        ch = int(str(mod_id).split(".")[0])
    except Exception:
        ch = 0
    return {
        0: "science",
        1: "cosmos",
        2: "atom",
        3: "network",
        4: "chip",
        5: "code_ai",
        6: "code_ai",
    }.get(ch, "science")


def build_topic_ambient_svg(mod_id: str, text_blob: str, pal: dict, dur: float) -> tuple[str, list[str]]:
    """Devuelve (svg_html, gsap_tweens) para la capa ambiental STEM viva detrás del stage."""
    domain = _classify_domain(mod_id, text_blob)
    sub = pal.get("sub", "#38bdf8")
    acc = pal.get("accent", "#facc15")
    g2 = pal.get("g2", "#7c3aed")
    d = max(6.0, float(dur))
    tweens: list[str] = []

    if domain == "cosmos":
        stars = [(140, 180, 3.5), (260, 95, 2.5), (420, 210, 4.0), (760, 120, 3.2), (910, 240, 2.8), (640, 320, 3.8), (190, 410, 3.0), (880, 470, 3.6)]
        star_svg = "".join(
            f'<circle id="amb-st-{i}" cx="{x}" cy="{y}" r="{r}" fill="{acc if i % 3 == 0 else "#e2e8f0"}" opacity="0.35"/>'
            for i, (x, y, r) in enumerate(stars)
        )
        svg = f"""
<svg class="amb-stem" data-domain="cosmos" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  <g id="amb-cos-ring1" style="transform-origin:540px 440px;">
    <ellipse cx="540" cy="440" rx="460" ry="190" fill="none" stroke="{sub}" stroke-width="2" stroke-dasharray="14 14" opacity="0.45"/>
    <circle cx="1000" cy="440" r="10" fill="{acc}" opacity="0.85"/>
  </g>
  <g id="amb-cos-ring2" style="transform-origin:540px 440px;">
    <ellipse cx="540" cy="440" rx="340" ry="132" transform="rotate(-14 540 440)" fill="none" stroke="{g2}" stroke-width="2.2" opacity="0.48"/>
    <circle cx="200" cy="440" r="8" fill="{sub}" opacity="0.85"/>
  </g>
  <path id="amb-comet" d="M60 190 Q460 60 1020 340" fill="none" stroke="{acc}" stroke-width="3" stroke-linecap="round" stroke-dasharray="120 1200" stroke-dashoffset="120"/>
  {star_svg}
</svg>"""
        tweens.append(f'tl.fromTo("#amb-cos-ring1", {{ rotation: 0 }}, {{ rotation: 36, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-cos-ring2", {{ rotation: 0 }}, {{ rotation: -54, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-comet", {{ strokeDashoffset: 120 }}, {{ strokeDashoffset: -1150, duration: {d:.2f}, ease: "none" }}, 0);')
        for i in range(len(stars)):
            t = (i * 0.7) % 3.0
            while t + 1.8 < d:
                tweens.append(f'tl.to("#amb-st-{i}", {{ opacity: 0.95, scale: 1.4, duration: 0.9, ease: "sine.inOut" }}, {t:.2f});')
                tweens.append(f'tl.to("#amb-st-{i}", {{ opacity: 0.25, scale: 0.9, duration: 0.9, ease: "sine.inOut" }}, {t + 0.9:.2f});')
                t += 2.6

    elif domain == "atom":
        svg = f"""
<svg class="amb-stem" data-domain="atom" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  <circle id="amb-nuc" cx="540" cy="440" r="24" fill="{acc}" opacity="0.5" style="transform-origin:540px 440px;"/>
  <g id="amb-orb-a" style="transform-origin:540px 440px;">
    <ellipse cx="540" cy="440" rx="430" ry="150" fill="none" stroke="{sub}" stroke-width="2.5" opacity="0.55"/>
    <circle cx="970" cy="440" r="10" fill="{acc}" opacity="0.9"/>
  </g>
  <g id="amb-orb-b" style="transform-origin:540px 440px;">
    <ellipse cx="540" cy="440" rx="430" ry="150" transform="rotate(60 540 440)" fill="none" stroke="{g2}" stroke-width="2.5" opacity="0.50"/>
    <circle cx="540" cy="290" r="9" fill="{sub}" opacity="0.9"/>
  </g>
  <g id="amb-orb-c" style="transform-origin:540px 440px;">
    <ellipse cx="540" cy="440" rx="430" ry="150" transform="rotate(-60 540 440)" fill="none" stroke="{acc}" stroke-width="2.2" opacity="0.45"/>
    <circle cx="110" cy="440" r="9" fill="#34d399" opacity="0.9"/>
  </g>
</svg>"""
        tweens.append(f'tl.fromTo("#amb-orb-a", {{ rotation: 0 }}, {{ rotation: 180, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-orb-b", {{ rotation: 0 }}, {{ rotation: -140, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-orb-c", {{ rotation: 0 }}, {{ rotation: 120, duration: {d:.2f}, ease: "none" }}, 0);')
        t = 0.0
        while t + 2.0 < d:
            tweens.append(f'tl.to("#amb-nuc", {{ scale: 1.35, opacity: 0.78, duration: 1.0, ease: "sine.inOut" }}, {t:.2f});')
            tweens.append(f'tl.to("#amb-nuc", {{ scale: 0.92, opacity: 0.35, duration: 1.0, ease: "sine.inOut" }}, {t + 1.0:.2f});')
            t += 2.0

    elif domain == "bio":
        rungs = []
        for i in range(10):
            y = 140 + i * 70
            dx = int(120 * (1 if i % 2 == 0 else -1) * 0.75)
            rungs.append(
                f'<g id="amb-dna-{i}" style="transform-origin:540px {y}px;">'
                f'<line x1="{540 - dx}" y1="{y}" x2="{540 + dx}" y2="{y}" stroke="{sub}" stroke-width="3" opacity="0.45"/>'
                f'<circle cx="{540 - dx}" cy="{y}" r="8" fill="{acc}" opacity="0.72"/>'
                f'<circle cx="{540 + dx}" cy="{y}" r="8" fill="{g2}" opacity="0.72"/>'
                f'</g>'
            )
        svg = f"""
<svg class="amb-stem" data-domain="bio" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  <path d="M440 100 Q650 280 440 460 T440 820" fill="none" stroke="{sub}" stroke-width="3.5" opacity="0.38"/>
  <path d="M640 100 Q430 280 640 460 T640 820" fill="none" stroke="{acc}" stroke-width="3.5" opacity="0.38"/>
  {"".join(rungs)}
</svg>"""
        for i in range(10):
            t = i * 0.18
            while t + 2.4 < d:
                tweens.append(f'tl.to("#amb-dna-{i}", {{ scaleX: -0.92, duration: 1.2, ease: "sine.inOut" }}, {t:.2f});')
                tweens.append(f'tl.to("#amb-dna-{i}", {{ scaleX: 1.0, duration: 1.2, ease: "sine.inOut" }}, {t + 1.2:.2f});')
                t += 2.4

    elif domain == "network":
        nodes = [(140, 210), (540, 130), (940, 230), (240, 620), (840, 610)]
        links = [(0, 1), (1, 2), (0, 3), (2, 4), (1, 3), (1, 4), (3, 4)]
        link_svg = "".join(
            f'<line id="amb-nl-{i}" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" '
            f'stroke="{sub if i % 2 == 0 else acc}" stroke-width="2.6" stroke-dasharray="16 20" opacity="0.58"/>'
            for i, (a, b) in enumerate(links)
        )
        node_svg = "".join(
            f'<circle id="amb-nn-{i}" cx="{x}" cy="{y}" r="14" fill="{acc if i == 1 else sub}" opacity="0.62" style="transform-origin:{x}px {y}px;"/>'
            for i, (x, y) in enumerate(nodes)
        )
        svg = f"""
<svg class="amb-stem" data-domain="network" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  {link_svg}
  {node_svg}
</svg>"""
        for i in range(len(links)):
            dir_off = -360 if i % 2 == 0 else 360
            tweens.append(f'tl.fromTo("#amb-nl-{i}", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {dir_off}, duration: {d:.2f}, ease: "none" }}, 0);')
        for i in range(len(nodes)):
            t = i * 0.5
            while t + 2.0 < d:
                tweens.append(f'tl.to("#amb-nn-{i}", {{ scale: 1.45, opacity: 0.95, duration: 0.65, ease: "sine.inOut" }}, {t:.2f});')
                tweens.append(f'tl.to("#amb-nn-{i}", {{ scale: 1.0, opacity: 0.45, duration: 0.95, ease: "sine.inOut" }}, {t + 0.65:.2f});')
                t += 2.6

    elif domain == "chip":
        traces = [
            "M60 220 H260 L340 300 H460",
            "M1020 220 H820 L740 300 H620",
            "M60 560 H280 L360 480 H460",
            "M1020 560 H800 L720 480 H620",
            "M540 80 V260",
            "M540 700 V520",
        ]
        tr_svg = "".join(
            f'<path d="{p}" fill="none" stroke="{sub}" stroke-width="2.4" opacity="0.26"/>'
            f'<path id="amb-tr-{i}" d="{p}" fill="none" stroke="{acc if i % 2 == 0 else sub}" stroke-width="3.6" stroke-linecap="round" stroke-dasharray="60 420" stroke-dashoffset="60" opacity="0.78"/>'
            for i, p in enumerate(traces)
        )
        svg = f"""
<svg class="amb-stem" data-domain="chip" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  <rect x="440" y="260" width="200" height="260" rx="22" fill="none" stroke="{sub}" stroke-width="3" opacity="0.34"/>
  <rect x="478" y="298" width="124" height="184" rx="14" fill="none" stroke="{acc}" stroke-width="2" opacity="0.28"/>
  {tr_svg}
</svg>"""
        for i in range(len(traces)):
            tweens.append(f'tl.fromTo("#amb-tr-{i}", {{ strokeDashoffset: 60 }}, {{ strokeDashoffset: {-420 * max(2, int(d // 7))}, duration: {d:.2f}, ease: "none" }}, 0);')

    elif domain == "code_ai":
        l1 = [(180, 200), (180, 380), (180, 560)]
        l2 = [(540, 140), (540, 300), (540, 460), (540, 620)]
        l3 = [(900, 260), (900, 500)]
        edges = []
        idx = 0
        for a in l1:
            for b in l2:
                edges.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{sub}" stroke-width="1.8" opacity="0.24"/>')
                idx += 1
        for a in l2:
            for b in l3:
                edges.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{g2}" stroke-width="1.8" opacity="0.26"/>')
                idx += 1
        all_nodes = l1 + l2 + l3
        n_svg = "".join(
            f'<circle id="amb-ai-{i}" cx="{x}" cy="{y}" r="12" fill="{acc if i >= 7 else sub}" opacity="0.45" style="transform-origin:{x}px {y}px;"/>'
            for i, (x, y) in enumerate(all_nodes)
        )
        svg = f"""
<svg class="amb-stem" data-domain="code_ai" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  {"".join(edges)}
  {n_svg}
</svg>"""
        for i in range(len(all_nodes)):
            t = (i * 0.35) % 2.4
            while t + 1.4 < d:
                tweens.append(f'tl.to("#amb-ai-{i}", {{ scale: 1.5, opacity: 0.92, duration: 0.55, ease: "sine.inOut" }}, {t:.2f});')
                tweens.append(f'tl.to("#amb-ai-{i}", {{ scale: 0.95, opacity: 0.35, duration: 0.75, ease: "sine.inOut" }}, {t + 0.55:.2f});')
                t += 2.2

    else:
        # science: Brújula/radar de precisión + curva de telemetría dibujándose
        svg = f"""
<svg class="amb-stem" data-domain="science" viewBox="0 0 1080 960" width="1080" height="960" aria-hidden="true">
  <g id="amb-sci-ring" style="transform-origin:540px 380px;">
    <circle cx="540" cy="380" r="360" fill="none" stroke="{sub}" stroke-width="2" stroke-dasharray="10 18" opacity="0.40"/>
    <circle cx="540" cy="380" r="270" fill="none" stroke="{g2}" stroke-width="1.8" stroke-dasharray="4 14" opacity="0.34"/>
    <line x1="540" y1="0" x2="540" y2="54" stroke="{acc}" stroke-width="3" opacity="0.58"/>
    <line x1="540" y1="706" x2="540" y2="760" stroke="{acc}" stroke-width="3" opacity="0.58"/>
  </g>
  <g id="amb-sci-sweep" style="transform-origin:540px 380px;">
    <line x1="540" y1="380" x2="860" y2="240" stroke="{acc}" stroke-width="2.5" opacity="0.36"/>
    <circle cx="860" cy="240" r="7" fill="{acc}" opacity="0.72"/>
  </g>
  <path id="amb-sci-curve" d="M80 650 Q280 610 430 480 T760 280 T1000 130" fill="none" stroke="{sub}" stroke-width="3" stroke-linecap="round" stroke-dasharray="1200" stroke-dashoffset="1200" opacity="0.45"/>
</svg>"""
        tweens.append(f'tl.fromTo("#amb-sci-ring", {{ rotation: 0 }}, {{ rotation: 48, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-sci-sweep", {{ rotation: 0 }}, {{ rotation: 360, duration: {d:.2f}, ease: "none" }}, 0);')
        tweens.append(f'tl.fromTo("#amb-sci-curve", {{ strokeDashoffset: 1200 }}, {{ strokeDashoffset: 0, duration: {min(d, 10.0):.2f}, ease: "power2.out" }}, 0.4);')

    return svg, tweens
