#!/usr/bin/env python3
"""
Motor de temas visuales y animaciones SVG por capítulo (Capítulos 0–6 de JSweb).
Garantiza que cada Reel y cada video de YouTube 1080p muestre diagramas,
comparativas, barras, props flotantes y animaciones SVG coherentes con el tema real.
"""
import html


def _ch_num(module_id: str) -> int:
    try:
        return int(str(module_id).split(".")[0])
    except Exception:
        return 0


def _cosmos_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x2728; EXPANSIÓN CÓSMICA · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <!-- Elastic expanding space-time grid -->
          <g id="cos-grid" style="transform-origin:410px 215px;">
            <ellipse cx="410" cy="215" rx="340" ry="150" fill="none" stroke="{sub}" stroke-width="2.5" opacity="0.45"/>
            <ellipse cx="410" cy="215" rx="230" ry="102" fill="none" stroke="{sub}" stroke-width="2.5" opacity="0.58"/>
            <ellipse cx="410" cy="215" rx="120" ry="54" fill="none" stroke="{acc}" stroke-width="2.8" opacity="0.78"/>
            <line x1="70" y1="215" x2="750" y2="215" stroke="{sub}" stroke-width="2" opacity="0.4"/>
            <line x1="410" y1="65" x2="410" y2="365" stroke="{sub}" stroke-width="2" opacity="0.4"/>
            <line x1="160" y1="115" x2="660" y2="315" stroke="{g2}" stroke-width="2" opacity="0.35"/>
            <line x1="660" y1="115" x2="160" y2="315" stroke="{g2}" stroke-width="2" opacity="0.35"/>
          </g>
          <!-- Shockwave rings -->
          <circle id="cos-wave1" cx="410" cy="215" r="30" fill="none" stroke="{acc}" stroke-width="5" style="transform-origin:410px 215px;"/>
          <circle id="cos-wave2" cx="410" cy="215" r="30" fill="none" stroke="{sub}" stroke-width="4" style="transform-origin:410px 215px;"/>
          <!-- Outward drifting galaxies -->
          <g id="cos-gal1"><circle cx="385" cy="195" r="14" fill="{sub}"/><ellipse cx="385" cy="195" rx="28" ry="8" fill="none" stroke="#fff" stroke-width="2.5" transform="rotate(-25 385 195)"/></g>
          <g id="cos-gal2"><circle cx="435" cy="195" r="12" fill="{acc}"/><ellipse cx="435" cy="195" rx="24" ry="7" fill="none" stroke="{acc}" stroke-width="2.5" transform="rotate(20 435 195)"/></g>
          <g id="cos-gal3"><circle cx="385" cy="235" r="11" fill="{g2}"/><circle cx="385" cy="235" r="20" fill="none" stroke="{sub}" stroke-width="2" stroke-dasharray="6 5"/></g>
          <g id="cos-gal4"><circle cx="435" cy="235" r="13" fill="#34d399"/><ellipse cx="435" cy="235" rx="26" ry="7" fill="none" stroke="#34d399" stroke-width="2.2" transform="rotate(-18 435 235)"/></g>
          <!-- Singularity / Planck core -->
          <circle id="cos-core-halo" cx="410" cy="215" r="46" fill="{acc}" opacity="0.32" style="transform-origin:410px 215px;"/>
          <circle id="cos-core" cx="410" cy="215" r="22" fill="#ffffff" stroke="{acc}" stroke-width="5" style="transform-origin:410px 215px;"/>
          <!-- Epoch pill -->
          <rect x="190" y="368" width="440" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{acc}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{acc}">Época de Planck &lt; 10⁻⁴³ s</text>
        </svg>
        <div class="hero-caption">No fue una bomba en el vacío: el espacio mismo se estiró</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#cos-grid", {{ scale: 0.35, opacity: 0.25, svgOrigin: "410 215" }}, {{ scale: 1.06, opacity: 1, svgOrigin: "410 215", duration: 2.6, ease: "power2.out" }}, {t_start + 0.1:.2f});',
        f'tl.fromTo("#cos-wave1", {{ scale: 0.6, opacity: 0.95, svgOrigin: "410 215" }}, {{ scale: 8.5, opacity: 0, svgOrigin: "410 215", duration: 2.2, ease: "power1.out" }}, {t_start + 0.2:.2f});',
        f'tl.fromTo("#cos-wave2", {{ scale: 0.6, opacity: 0.9, svgOrigin: "410 215" }}, {{ scale: 7.5, opacity: 0, svgOrigin: "410 215", duration: 2.2, ease: "power1.out" }}, {t_start + 0.9:.2f});',
        f'tl.fromTo("#cos-gal1", {{ x: 0, y: 0 }}, {{ x: -175, y: -90, duration: 2.8, ease: "power2.out" }}, {t_start + 0.25:.2f});',
        f'tl.fromTo("#cos-gal2", {{ x: 0, y: 0 }}, {{ x: 185, y: -85, duration: 2.8, ease: "power2.out" }}, {t_start + 0.25:.2f});',
        f'tl.fromTo("#cos-gal3", {{ x: 0, y: 0 }}, {{ x: -160, y: 85, duration: 2.8, ease: "power2.out" }}, {t_start + 0.25:.2f});',
        f'tl.fromTo("#cos-gal4", {{ x: 0, y: 0 }}, {{ x: 170, y: 80, duration: 2.8, ease: "power2.out" }}, {t_start + 0.25:.2f});',
        f'tl.to("#cos-core-halo", {{ scale: 1.6, opacity: 0.55, svgOrigin: "410 215", duration: 0.85, ease: "sine.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.to("#cos-core-halo", {{ scale: 1.0, opacity: 0.28, svgOrigin: "410 215", duration: 0.85, ease: "sine.inOut" }}, {t_start + 1.15:.2f});',
        f'tl.to("#cos-core-halo", {{ scale: 1.65, opacity: 0.55, svgOrigin: "410 215", duration: 0.85, ease: "sine.inOut" }}, {t_start + 2.0:.2f});',
    ]
    return markup, tweens


def _matter_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x269B;&#xFE0F; FÍSICA Y MATERIA · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <g id="mat-atom" style="transform-origin:410px 210px;">
            <ellipse cx="410" cy="210" rx="220" ry="74" fill="none" stroke="{sub}" stroke-width="5"/>
            <ellipse cx="410" cy="210" rx="220" ry="74" fill="none" stroke="{acc}" stroke-width="5" transform="rotate(60 410 210)"/>
            <ellipse cx="410" cy="210" rx="220" ry="74" fill="none" stroke="{g2}" stroke-width="5" transform="rotate(-60 410 210)"/>
            <circle cx="630" cy="210" r="14" fill="#ffffff"/>
            <circle cx="300" cy="20" r="13" fill="{acc}"/>
            <circle cx="300" cy="400" r="13" fill="{sub}"/>
          </g>
          <circle id="mat-core" cx="410" cy="210" r="46" fill="{acc}" opacity="0.28" style="transform-origin:410px 210px;"/>
          <circle cx="400" cy="200" r="18" fill="{sub}"/>
          <circle cx="422" cy="204" r="17" fill="{acc}"/>
          <circle cx="410" cy="224" r="17" fill="{g2}"/>
          <rect x="260" y="368" width="300" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{sub}">Átomos · Enlaces · Energía</text>
        </svg>
        <div class="hero-caption">Todo lo visible nace de fuerzas e interacciones invisibles</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#mat-atom", {{ rotation: 0, scale: 0.65 }}, {{ rotation: 180, scale: 1.0, duration: 3.4, ease: "power1.out" }}, {t_start:.2f});',
        f'tl.to("#mat-core", {{ scale: 1.45, opacity: 0.52, duration: 0.9, ease: "sine.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.to("#mat-core", {{ scale: 1.0, opacity: 0.25, duration: 0.9, ease: "sine.inOut" }}, {t_start + 1.2:.2f});',
    ]
    return markup, tweens


def _telecom_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc = pal["sub"], pal["accent"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x1F4E1; REDES Y SEÑALES · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <circle id="tel-r1" cx="410" cy="145" r="36" fill="none" stroke="{sub}" stroke-width="5" style="transform-origin:410px 145px;"/>
          <circle id="tel-r2" cx="410" cy="145" r="36" fill="none" stroke="{acc}" stroke-width="4" style="transform-origin:410px 145px;"/>
          <line x1="410" y1="145" x2="345" y2="340" stroke="#e2e8f0" stroke-width="8" stroke-linecap="round"/>
          <line x1="410" y1="145" x2="475" y2="340" stroke="#e2e8f0" stroke-width="8" stroke-linecap="round"/>
          <line x1="365" y1="275" x2="455" y2="275" stroke="{sub}" stroke-width="6"/>
          <circle cx="410" cy="145" r="18" fill="{acc}"/>
          <rect id="tel-pkt1" x="110" y="135" width="38" height="24" rx="7" fill="{sub}"/>
          <rect id="tel-pkt2" x="670" y="135" width="38" height="24" rx="7" fill="{acc}"/>
          <rect x="240" y="368" width="340" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{sub}">Ondas · Protocolos · Datos</text>
        </svg>
        <div class="hero-caption">Bits viajando a la velocidad de la luz entre nodos</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#tel-r1", {{ scale: 0.7, opacity: 1 }}, {{ scale: 5.2, opacity: 0, duration: 2.0, ease: "power1.out" }}, {t_start + 0.15:.2f});',
        f'tl.fromTo("#tel-r2", {{ scale: 0.7, opacity: 1 }}, {{ scale: 4.5, opacity: 0, duration: 2.0, ease: "power1.out" }}, {t_start + 0.85:.2f});',
        f'tl.fromTo("#tel-pkt1", {{ x: 0, opacity: 0 }}, {{ x: 250, opacity: 1, duration: 1.8, ease: "power2.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.fromTo("#tel-pkt2", {{ x: 0, opacity: 0 }}, {{ x: -240, opacity: 1, duration: 1.8, ease: "power2.inOut" }}, {t_start + 0.6:.2f});',
    ]
    return markup, tweens


def _hardware_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc = pal["sub"], pal["accent"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x1F50C; ELECTRÓNICA Y HARDWARE · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <line id="hw-t1" x1="90" y1="150" x2="310" y2="150" stroke="{sub}" stroke-width="6" style="transform-origin:90px 150px;"/>
          <line id="hw-t2" x1="90" y1="215" x2="310" y2="215" stroke="{acc}" stroke-width="6" style="transform-origin:90px 215px;"/>
          <line id="hw-t3" x1="90" y1="280" x2="310" y2="280" stroke="{sub}" stroke-width="6" style="transform-origin:90px 280px;"/>
          <line id="hw-t4" x1="510" y1="150" x2="730" y2="150" stroke="{acc}" stroke-width="6" style="transform-origin:510px 150px;"/>
          <line id="hw-t5" x1="510" y1="215" x2="730" y2="215" stroke="{sub}" stroke-width="6" style="transform-origin:510px 215px;"/>
          <line id="hw-t6" x1="510" y1="280" x2="730" y2="280" stroke="{acc}" stroke-width="6" style="transform-origin:510px 280px;"/>
          <rect id="hw-chip" x="310" y="105" width="200" height="220" rx="22" fill="#0f172a" stroke="{sub}" stroke-width="6"/>
          <rect id="hw-die" x="352" y="147" width="116" height="136" rx="14" fill="{sub}" opacity="0.25"/>
          <text x="410" y="226" text-anchor="middle" font-family="monospace" font-size="36" font-weight="900" fill="{acc}">CPU</text>
          <rect x="245" y="368" width="330" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{acc}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{acc}">0 · 1 · Silicio · Circuitos</text>
        </svg>
        <div class="hero-caption">Miles de millones de transistores tomando decisiones en nanosegundos</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#hw-t1,#hw-t2,#hw-t3,#hw-t4,#hw-t5,#hw-t6", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, stagger: 0.12, ease: "power2.out" }}, {t_start + 0.15:.2f});',
        f'tl.to("#hw-die", {{ opacity: 0.72, duration: 0.65, ease: "sine.inOut" }}, {t_start + 0.9:.2f});',
        f'tl.to("#hw-die", {{ opacity: 0.25, duration: 0.65, ease: "sine.inOut" }}, {t_start + 1.55:.2f});',
    ]
    return markup, tweens


def _software_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x1F4BB; SOFTWARE E IA · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <g stroke="{sub}" stroke-width="3.5" opacity="0.55">
            <line x1="180" y1="120" x2="410" y2="95"/><line x1="180" y1="120" x2="410" y2="215"/>
            <line x1="180" y1="215" x2="410" y2="95"/><line x1="180" y1="215" x2="410" y2="215"/><line x1="180" y1="215" x2="410" y2="325"/>
            <line x1="180" y1="310" x2="410" y2="215"/><line x1="180" y1="310" x2="410" y2="325"/>
            <line x1="410" y1="95" x2="640" y2="165"/><line x1="410" y1="215" x2="640" y2="165"/>
            <line x1="410" y1="215" x2="640" y2="265"/><line x1="410" y1="325" x2="640" y2="265"/>
          </g>
          <circle id="nn-1" cx="180" cy="120" r="26" fill="{g2}" stroke="#fff" stroke-width="3"/>
          <circle id="nn-2" cx="180" cy="215" r="26" fill="{g2}" stroke="#fff" stroke-width="3"/>
          <circle id="nn-3" cx="180" cy="310" r="26" fill="{g2}" stroke="#fff" stroke-width="3"/>
          <circle id="nn-4" cx="410" cy="95" r="28" fill="{sub}" stroke="#fff" stroke-width="3"/>
          <circle id="nn-5" cx="410" cy="215" r="32" fill="{acc}" stroke="#fff" stroke-width="4"/>
          <circle id="nn-6" cx="410" cy="325" r="28" fill="{sub}" stroke="#fff" stroke-width="3"/>
          <circle id="nn-7" cx="640" cy="165" r="30" fill="#34d399" stroke="#fff" stroke-width="3"/>
          <circle id="nn-8" cx="640" cy="265" r="30" fill="#34d399" stroke="#fff" stroke-width="3"/>
          <rect x="240" y="368" width="340" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{acc}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{acc}">Datos → Modelo → Decisión</text>
        </svg>
        <div class="hero-caption">Lógica, código y redes neuronales resolviendo problemas reales</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#nn-1,#nn-2,#nn-3", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.1, ease: "back.out(1.7)" }}, {t_start + 0.1:.2f});',
        f'tl.fromTo("#nn-4,#nn-5,#nn-6", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.12, ease: "back.out(1.8)" }}, {t_start + 0.55:.2f});',
        f'tl.fromTo("#nn-7,#nn-8", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.15, ease: "back.out(1.8)" }}, {t_start + 1.05:.2f});',
    ]
    return markup, tweens


def _frontier_hero(pal: dict, mod_id: str, title: str, t_start: float) -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">&#x1F680; NUEVA FRONTERA · MÓDULO {html.escape(mod_id)}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <g id="fr-ring1" style="transform-origin:410px 210px;">
            <circle cx="410" cy="210" r="140" fill="none" stroke="{sub}" stroke-width="5" stroke-dasharray="28 16"/>
          </g>
          <g id="fr-ring2" style="transform-origin:410px 210px;">
            <ellipse cx="410" cy="210" rx="190" ry="68" fill="none" stroke="{acc}" stroke-width="4.5" transform="rotate(-24 410 210)"/>
          </g>
          <circle id="fr-core" cx="410" cy="210" r="56" fill="{g2}" opacity="0.55" style="transform-origin:410px 210px;"/>
          <circle cx="410" cy="210" r="30" fill="#ffffff" stroke="{acc}" stroke-width="5"/>
          <rect x="235" y="368" width="350" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{sub}">Cuántica · Biotech · Futuro</text>
        </svg>
        <div class="hero-caption">La ciencia de frontera que definirá las próximas décadas</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#fr-ring1", {{ rotation: 0 }}, {{ rotation: 220, duration: 3.4, ease: "none" }}, {t_start:.2f});',
        f'tl.fromTo("#fr-ring2", {{ rotation: 0 }}, {{ rotation: -140, duration: 3.4, ease: "none" }}, {t_start:.2f});',
        f'tl.to("#fr-core", {{ scale: 1.38, opacity: 0.85, duration: 0.9, ease: "sine.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.to("#fr-core", {{ scale: 1.0, opacity: 0.45, duration: 0.9, ease: "sine.inOut" }}, {t_start + 1.2:.2f});',
    ]
    return markup, tweens


def _intro_hero(pal: dict, mod_id: str, title: str, t_start: float, card_summary: str) -> tuple[str, list[str]]:
    markup = f"""
      <div class="browser">
        <div class="browser-top">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url-bar">jovenesstem.com/modulo/{html.escape(mod_id)}</div>
        </div>
        <div class="load-strip"><div class="load-fill" id="load-fill"></div></div>
        <div class="browser-body">
          <div class="step-bubble">1</div>
          <h2>{html.escape(card_summary)}</h2>
          <div class="code-chip">&gt; start_module({html.escape(mod_id)}) ✓</div>
        </div>
      </div>"""
    tweens = [
        f'tl.fromTo("#load-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 2.2, ease: "power2.out" }}, {t_start + 0.2:.2f});',
    ]
    return markup, tweens


def _floating_props(key: str, pal: dict) -> tuple[str, str, str]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    if key == "cosmos":
        p1 = f'<svg viewBox="0 0 140 140" width="96" height="96"><circle cx="70" cy="70" r="30" fill="{acc}" stroke="#0f172a" stroke-width="3"/><ellipse cx="70" cy="70" rx="58" ry="18" fill="none" stroke="{sub}" stroke-width="6" transform="rotate(-22 70 70)"/></svg>'
        p2 = f'<svg viewBox="0 0 120 120" width="92" height="92"><path d="M60 12 L72 48 L108 60 L72 72 L60 108 L48 72 L12 60 L48 48 Z" fill="{acc}" opacity="0.95"/></svg>'
        p3 = f'<svg viewBox="0 0 120 145" width="84" height="100"><path d="M60 12 C86 38, 92 78, 86 102 L34 102 C28 78, 34 38, 60 12 Z" fill="#f8fafc" stroke="{sub}" stroke-width="4.5"/><circle cx="60" cy="58" r="14" fill="{sub}" stroke="#0f172a" stroke-width="4"/><path d="M46 104 L60 136 L74 104 Z" fill="#f97316"/></svg>'
        return p1, p2, p3
    if key == "software":
        p1 = f'<svg viewBox="0 0 140 140" width="92" height="92"><circle cx="70" cy="70" r="24" fill="{acc}"/><circle cx="30" cy="40" r="12" fill="{sub}"/><circle cx="110" cy="40" r="12" fill="{g2}"/><line x1="70" y1="70" x2="30" y2="40" stroke="{sub}" stroke-width="5"/><line x1="70" y1="70" x2="110" y2="40" stroke="{g2}" stroke-width="5"/></svg>'
        p2 = f'<svg viewBox="0 0 156 96" width="108" height="66"><rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.9)" stroke="{sub}" stroke-width="5"/><text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{acc}">&lt;/&gt;</text></svg>'
        p3 = f'<svg viewBox="0 0 120 96" width="88" height="70"><rect x="6" y="10" width="108" height="76" rx="14" fill="rgba(15,23,42,0.92)" stroke="{acc}" stroke-width="4"/><text x="60" y="59" text-anchor="middle" font-family="monospace" font-size="30" font-weight="900" fill="{sub}">AI</text></svg>'
        return p1, p2, p3
    # Default crisp STEM set (used by intro/matter/telecom/hardware/frontier)
    p1 = f'<svg viewBox="0 0 140 140" width="92" height="92"><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{sub}" stroke-width="5.5" opacity="0.88"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{acc}" stroke-width="5.5" opacity="0.82" transform="rotate(60 70 70)"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{g2}" stroke-width="5.5" opacity="0.82" transform="rotate(-60 70 70)"/><circle cx="70" cy="70" r="12" fill="{acc}"/></svg>'
    p2 = f'<svg viewBox="0 0 156 96" width="108" height="66"><rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.88)" stroke="{sub}" stroke-width="5"/><text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{acc}">&lt;/&gt;</text></svg>'
    p3 = f'<svg viewBox="0 0 120 145" width="82" height="98"><path d="M60 12 C86 38, 92 78, 86 102 L34 102 C28 78, 34 38, 60 12 Z" fill="#f8fafc" stroke="{sub}" stroke-width="4.5"/><circle cx="60" cy="58" r="14" fill="{sub}" stroke="#0f172a" stroke-width="4"/><path d="M34 84 L12 110 L36 104 Z" fill="{acc}"/><path d="M86 84 L108 110 L84 104 Z" fill="{acc}"/><path d="M46 104 L60 136 L74 104 Z" fill="#f97316"/></svg>'
    return p1, p2, p3


THEMES = {
    0: {
        "key": "intro",
        "tag": "MINDSET STEM · FUNDAMENTOS",
        "flow_title": "TRINOMIO DEL FUTURO STEM",
        "nodes": [("&#x1F52C;", "Ciencia"), ("&#x26A1;", "Tecnología"), ("&#x1F4BB;", "Código"), ("&#x1F680;", "Futuro")],
        "card_labels": ["01 · Ciencia", "02 · Tecnología", "03 · Innovación"],
        "compare": ("Memorizar ✕", "Crear con STEM ✓"),
        "bars": ("Ciencia", "Código", "IA & Futuro"),
    },
    1: {
        "key": "cosmos",
        "tag": "ASTROFÍSICA · COSMOS",
        "flow_title": "EXPANSIÓN DEL ESPACIO-TIEMPO",
        "nodes": [("&#x2728;", "Singularidad"), ("&#x1F30C;", "Expansión"), ("&#x1F30D;", "Gravedad"), ("&#x1F52D;", "Cosmos")],
        "card_labels": ["01 · El Mito", "02 · La Física", "03 · El Límite"],
        "compare": ("Mito: Explosión ✕", "Realidad: Expansión ✓"),
        "bars": ("Espacio", "Tiempo", "Energía"),
    },
    2: {
        "key": "matter",
        "tag": "FÍSICA · QUÍMICA · VIDA",
        "flow_title": "ESTRUCTURA DE LA MATERIA",
        "nodes": [("&#x269B;&#xFE0F;", "Átomos"), ("&#x26A1;", "Fuerzas"), ("&#x1F9EA;", "Moléculas"), ("&#x1F9EC;", "Vida")],
        "card_labels": ["01 · Principio", "02 · Interacción", "03 · Impacto"],
        "compare": ("Suponer ✕", "Medir y probar ✓"),
        "bars": ("Física", "Química", "Biología"),
    },
    3: {
        "key": "telecom",
        "tag": "REDES · TELECOMUNICACIONES",
        "flow_title": "VIAJE DE UNA SEÑAL",
        "nodes": [("&#x1F4E4;", "Emisor"), ("&#x1F4E1;", "Señal"), ("&#x1F310;", "Protocolo"), ("&#x1F4E5;", "Receptor")],
        "card_labels": ["01 · Origen", "02 · Transmisión", "03 · Velocidad"],
        "compare": ("Ruido ✕", "Señal clara ✓"),
        "bars": ("Frecuencia", "Ancho banda", "Alcance"),
    },
    4: {
        "key": "hardware",
        "tag": "ELECTRÓNICA · HARDWARE",
        "flow_title": "DEL VOLTAJE AL SILICIO",
        "nodes": [("&#x26A1;", "Voltaje"), ("&#x1F50C;", "Transistor"), ("&#x1F9EE;", "Lógica"), ("&#x1F4BB;", "Chip")],
        "card_labels": ["01 · Señal", "02 · Circuito", "03 · Potencia"],
        "compare": ("Lento y manual ✕", "Automatizado ✓"),
        "bars": ("Energía", "Lógica", "Velocidad"),
    },
    5: {
        "key": "software",
        "tag": "SOFTWARE · PROGRAMACIÓN · IA",
        "flow_title": "DEL CÓDIGO A LA IA",
        "nodes": [("&#x1F4CA;", "Datos"), ("&#x2699;&#xFE0F;", "Algoritmo"), ("&#x1F4BB;", "Código"), ("&#x1F916;", "IA")],
        "card_labels": ["01 · Datos", "02 · Lógica", "03 · Resultado"],
        "compare": ("Solo usar apps ✕", "Construir IA ✓"),
        "bars": ("Datos", "Código", "Modelos IA"),
    },
    6: {
        "key": "frontier",
        "tag": "NUEVA FRONTERA CIENTÍFICA",
        "flow_title": "FRONTERA TECNOLÓGICA",
        "nodes": [("&#x1F52C;", "Teoría"), ("&#x269B;&#xFE0F;", "Cuántica"), ("&#x1F9EC;", "Biotech"), ("&#x1F680;", "Futuro")],
        "card_labels": ["01 · Descubrimiento", "02 · Reto", "03 · Futuro"],
        "compare": ("Límites de ayer ✕", "Ciencia de mañana ✓"),
        "bars": ("Ciencia", "Innovación", "Impacto"),
    },
}


def get_chapter_theme(module_id: str) -> dict:
    ch = _ch_num(module_id)
    base = dict(THEMES.get(ch, THEMES[0]))
    base["ch_num"] = ch

    def _hero(pal: dict, mod_id: str, title: str, t_start: float, card_summary: str = "") -> tuple[str, list[str]]:
        k = base["key"]
        if k == "cosmos":
            return _cosmos_hero(pal, mod_id, title, t_start)
        if k == "matter":
            return _matter_hero(pal, mod_id, title, t_start)
        if k == "telecom":
            return _telecom_hero(pal, mod_id, title, t_start)
        if k == "hardware":
            return _hardware_hero(pal, mod_id, title, t_start)
        if k == "software":
            return _software_hero(pal, mod_id, title, t_start)
        if k == "frontier":
            return _frontier_hero(pal, mod_id, title, t_start)
        return _intro_hero(pal, mod_id, title, t_start, card_summary or title)

    base["hero_svg"] = _hero
    base["floating_props_svg"] = lambda pal: _floating_props(base["key"], pal)
    return base
