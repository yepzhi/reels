#!/usr/bin/env python3
"""
Motor de temas visuales y animaciones SVG dinámicas por Reel y por capítulo (Capítulos 0–6 de JSweb).
Cada Reel obtiene su propio hero animado, props flotantes, nodos de flujo, títulos de tarjeta,
comparativa y barras acordes al guion REAL que narra la voz de Dalia.
"""
import html
import re


def _ch_num(module_id: str) -> int:
    try:
        return int(str(module_id).split(".")[0])
    except Exception:
        return 0


def _clusters_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    tag = html.escape(pill_text or f"⚡ 3 CLÚSTERS GLOBALES · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Los 3 sectores que definen si un país crea o compra tecnología")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
        <svg viewBox="0 0 820 430" width="820" height="430" style="display:block;margin:0 auto;">
          <!-- Animated growth grid -->
          <g stroke="rgba(148,163,184,0.20)" stroke-width="2">
            <line x1="70" y1="340" x2="750" y2="340"/>
            <line x1="70" y1="260" x2="750" y2="260" stroke-dasharray="8 8"/>
            <line x1="70" y1="180" x2="750" y2="180" stroke-dasharray="8 8"/>
          </g>
          <!-- Rising trend curve -->
          <path id="clu-line" d="M85 322 Q250 285 410 210 T735 90" fill="none" stroke="{acc}" stroke-width="6" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900"/>
          <circle id="clu-dot" cx="735" cy="90" r="14" fill="{acc}" stroke="#0f172a" stroke-width="4" opacity="0"/>
          <!-- 3 Cluster nodes -->
          <g id="clu-n1" style="transform-origin:175px 230px;">
            <rect x="65" y="138" width="220" height="170" rx="26" fill="rgba(15,23,42,0.94)" stroke="{sub}" stroke-width="4"/>
            <circle cx="175" cy="202" r="36" fill="{sub}" opacity="0.22"/>
            <text x="175" y="216" text-anchor="middle" font-size="44">&#x1F916;</text>
            <text x="175" y="280" text-anchor="middle" font-family="Inter,Noto Sans,sans-serif" font-size="25" font-weight="800" fill="#f8fafc">Robótica e IA</text>
          </g>
          <g id="clu-n2" style="transform-origin:410px 195px;">
            <rect x="300" y="102" width="220" height="170" rx="26" fill="rgba(15,23,42,0.94)" stroke="#34d399" stroke-width="4"/>
            <circle cx="410" cy="166" r="36" fill="#34d399" opacity="0.22"/>
            <text x="410" y="180" text-anchor="middle" font-size="44">&#x1F9EC;</text>
            <text x="410" y="244" text-anchor="middle" font-family="Inter,Noto Sans,sans-serif" font-size="25" font-weight="800" fill="#f8fafc">Nanobiotec</text>
          </g>
          <g id="clu-n3" style="transform-origin:645px 158px;">
            <rect x="535" y="66" width="220" height="170" rx="26" fill="rgba(15,23,42,0.94)" stroke="{acc}" stroke-width="4"/>
            <circle cx="645" cy="130" r="36" fill="{acc}" opacity="0.22"/>
            <text x="645" y="144" text-anchor="middle" font-size="44">&#x1F4BB;</text>
            <text x="645" y="208" text-anchor="middle" font-family="Inter,Noto Sans,sans-serif" font-size="25" font-weight="800" fill="#f8fafc">Programación</text>
          </g>
          <!-- Pill -->
          <rect x="175" y="366" width="470" height="48" rx="24" fill="rgba(15,23,42,0.92)" stroke="{g2}" stroke-width="2.5"/>
          <text x="410" y="398" text-anchor="middle" font-family="monospace" font-size="23" font-weight="800" fill="{acc}">Crear Tecnología &gt; Solo Comprar</text>
        </svg>
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#clu-n1", {{ y: 40, scale: 0.72, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.52, ease: "back.out(1.7)" }}, {t_start + 0.12:.2f});',
        f'tl.fromTo("#clu-n2", {{ y: 40, scale: 0.72, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.52, ease: "back.out(1.7)" }}, {t_start + 0.42:.2f});',
        f'tl.fromTo("#clu-n3", {{ y: 40, scale: 0.72, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.52, ease: "back.out(1.7)" }}, {t_start + 0.72:.2f});',
        f'tl.to("#clu-line", {{ strokeDashoffset: 0, duration: 1.9, ease: "power2.out" }}, {t_start + 0.6:.2f});',
        f'tl.fromTo("#clu-dot", {{ scale: 0.2, opacity: 0 }}, {{ scale: 1.1, opacity: 1, duration: 0.4, ease: "back.out(2.0)" }}, {t_start + 2.35:.2f});',
    ]
    return markup, tweens


def _cosmos_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    tag = html.escape(pill_text or f"✨ EXPANSIÓN CÓSMICA · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Tu celular a nivel atómico es un fragmento del cosmos")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="24" font-weight="800" fill="{acc}">Big Bang → Átomos → Tecnología</text>
        </svg>
        <div class="hero-caption">{cap}</div>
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


def _matter_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    tag = html.escape(pill_text or f"⚛️ FÍSICA Y MATERIA · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Todo lo visible nace de fuerzas e interacciones invisibles")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
          <rect x="205" y="368" width="410" height="46" rx="23" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="2.5"/>
          <text x="410" y="399" text-anchor="middle" font-family="monospace" font-size="23" font-weight="800" fill="{sub}">Átomos · Elementos · Energía</text>
        </svg>
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#mat-atom", {{ rotation: 0, scale: 0.65, svgOrigin: "410 210" }}, {{ rotation: 180, scale: 1.0, svgOrigin: "410 210", duration: 3.4, ease: "power1.out" }}, {t_start:.2f});',
        f'tl.to("#mat-core", {{ scale: 1.45, opacity: 0.52, svgOrigin: "410 210", duration: 0.9, ease: "sine.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.to("#mat-core", {{ scale: 1.0, opacity: 0.25, svgOrigin: "410 210", duration: 0.9, ease: "sine.inOut" }}, {t_start + 1.2:.2f});',
    ]
    return markup, tweens


def _telecom_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc = pal["sub"], pal["accent"]
    tag = html.escape(pill_text or f"📡 REDES Y SEÑALES · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Bits viajando a la velocidad de la luz entre nodos")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#tel-r1", {{ scale: 0.7, opacity: 1, svgOrigin: "410 145" }}, {{ scale: 5.2, opacity: 0, svgOrigin: "410 145", duration: 2.0, ease: "power1.out" }}, {t_start + 0.15:.2f});',
        f'tl.fromTo("#tel-r2", {{ scale: 0.7, opacity: 1, svgOrigin: "410 145" }}, {{ scale: 4.5, opacity: 0, svgOrigin: "410 145", duration: 2.0, ease: "power1.out" }}, {t_start + 0.85:.2f});',
        f'tl.fromTo("#tel-pkt1", {{ x: 0, opacity: 0 }}, {{ x: 250, opacity: 1, duration: 1.8, ease: "power2.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.fromTo("#tel-pkt2", {{ x: 0, opacity: 0 }}, {{ x: -240, opacity: 1, duration: 1.8, ease: "power2.inOut" }}, {t_start + 0.6:.2f});',
    ]
    return markup, tweens


def _hardware_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc = pal["sub"], pal["accent"]
    tag = html.escape(pill_text or f"🔌 ELECTRÓNICA Y HARDWARE · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Miles de millones de transistores tomando decisiones en nanosegundos")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#hw-t1,#hw-t2,#hw-t3,#hw-t4,#hw-t5,#hw-t6", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.9, stagger: 0.12, ease: "power2.out" }}, {t_start + 0.15:.2f});',
        f'tl.to("#hw-die", {{ opacity: 0.72, duration: 0.65, ease: "sine.inOut" }}, {t_start + 0.9:.2f});',
        f'tl.to("#hw-die", {{ opacity: 0.25, duration: 0.65, ease: "sine.inOut" }}, {t_start + 1.55:.2f});',
    ]
    return markup, tweens


def _software_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    tag = html.escape(pill_text or f"💻 SOFTWARE E IA · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "Lógica, código y redes neuronales resolviendo problemas reales")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#nn-1,#nn-2,#nn-3", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.1, ease: "back.out(1.7)" }}, {t_start + 0.1:.2f});',
        f'tl.fromTo("#nn-4,#nn-5,#nn-6", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.12, ease: "back.out(1.8)" }}, {t_start + 0.55:.2f});',
        f'tl.fromTo("#nn-7,#nn-8", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, stagger: 0.15, ease: "back.out(1.8)" }}, {t_start + 1.05:.2f});',
    ]
    return markup, tweens


def _frontier_hero(pal: dict, mod_id: str, title: str, t_start: float, pill_text: str = "", caption_text: str = "") -> tuple[str, list[str]]:
    sub, acc, g2 = pal["sub"], pal["accent"], pal["g2"]
    tag = html.escape(pill_text or f"🚀 NUEVA FRONTERA · MÓDULO {mod_id}")
    cap = html.escape(caption_text or "La ciencia de frontera que definirá las próximas décadas")
    markup = f"""
      <div class="hero-card">
        <div class="hero-tag">{tag}</div>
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
        <div class="hero-caption">{cap}</div>
      </div>"""
    tweens = [
        f'tl.fromTo("#fr-ring1", {{ rotation: 0, svgOrigin: "410 210" }}, {{ rotation: 220, svgOrigin: "410 210", duration: 3.4, ease: "none" }}, {t_start:.2f});',
        f'tl.fromTo("#fr-ring2", {{ rotation: 0, svgOrigin: "410 210" }}, {{ rotation: -140, svgOrigin: "410 210", duration: 3.4, ease: "none" }}, {t_start:.2f});',
        f'tl.to("#fr-core", {{ scale: 1.38, opacity: 0.85, svgOrigin: "410 210", duration: 0.9, ease: "sine.inOut" }}, {t_start + 0.3:.2f});',
        f'tl.to("#fr-core", {{ scale: 1.0, opacity: 0.45, svgOrigin: "410 210", duration: 0.9, ease: "sine.inOut" }}, {t_start + 1.2:.2f});',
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
    if key in ("software", "clusters"):
        p1 = f'<svg viewBox="0 0 140 140" width="92" height="92"><circle cx="70" cy="70" r="24" fill="{acc}"/><circle cx="30" cy="40" r="12" fill="{sub}"/><circle cx="110" cy="40" r="12" fill="{g2}"/><line x1="70" y1="70" x2="30" y2="40" stroke="{sub}" stroke-width="5"/><line x1="70" y1="70" x2="110" y2="40" stroke="{g2}" stroke-width="5"/></svg>'
        p2 = f'<svg viewBox="0 0 156 96" width="108" height="66"><rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.9)" stroke="{sub}" stroke-width="5"/><text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{acc}">&lt;/&gt;</text></svg>'
        p3 = f'<svg viewBox="0 0 120 96" width="88" height="70"><rect x="6" y="10" width="108" height="76" rx="14" fill="rgba(15,23,42,0.92)" stroke="{acc}" stroke-width="4"/><text x="60" y="59" text-anchor="middle" font-family="monospace" font-size="30" font-weight="900" fill="{sub}">AI</text></svg>'
        return p1, p2, p3
    if key == "matter":
        p1 = f'<svg viewBox="0 0 140 140" width="92" height="92"><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{sub}" stroke-width="5.5"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{acc}" stroke-width="5.5" transform="rotate(60 70 70)"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{g2}" stroke-width="5.5" transform="rotate(-60 70 70)"/><circle cx="70" cy="70" r="14" fill="{acc}"/></svg>'
        p2 = f'<svg viewBox="0 0 120 120" width="90" height="90"><path d="M60 12 L72 48 L108 60 L72 72 L60 108 L48 72 L12 60 L48 48 Z" fill="{acc}" opacity="0.95"/></svg>'
        p3 = f'<svg viewBox="0 0 120 120" width="84" height="84"><polygon points="60,12 104,36 104,84 60,108 16,84 16,36" fill="rgba(15,23,42,0.9)" stroke="{sub}" stroke-width="5"/><circle cx="60" cy="60" r="14" fill="{acc}"/></svg>'
        return p1, p2, p3
    p1 = f'<svg viewBox="0 0 140 140" width="92" height="92"><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{sub}" stroke-width="5.5" opacity="0.88"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{acc}" stroke-width="5.5" opacity="0.82" transform="rotate(60 70 70)"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{g2}" stroke-width="5.5" opacity="0.82" transform="rotate(-60 70 70)"/><circle cx="70" cy="70" r="12" fill="{acc}"/></svg>'
    p2 = f'<svg viewBox="0 0 156 96" width="108" height="66"><rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.88)" stroke="{sub}" stroke-width="5"/><text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{acc}">&lt;/&gt;</text></svg>'
    p3 = f'<svg viewBox="0 0 120 145" width="82" height="98"><path d="M60 12 C86 38, 92 78, 86 102 L34 102 C28 78, 34 38, 60 12 Z" fill="#f8fafc" stroke="{sub}" stroke-width="4.5"/><circle cx="60" cy="58" r="14" fill="{sub}" stroke="#0f172a" stroke-width="4"/><path d="M34 84 L12 110 L36 104 Z" fill="{acc}"/><path d="M86 84 L108 110 L84 104 Z" fill="{acc}"/><path d="M46 104 L60 136 L74 104 Z" fill="#f97316"/></svg>'
    return p1, p2, p3


THEMES = {
    0: {
        "key": "intro",
        "tag": "MINDSET STEM · FUNDAMENTOS",
        "flow_title": "TRINOMIO DEL FUTURO STEM",
        "nodes": [
            ("noto", "microscope", "Ciencia"),
            ("flat-color-icons", "flash-on", "Tecnología"),
            ("flat-color-icons", "command-line", "Código"),
            ("noto", "rocket", "Futuro"),
        ],
        "card_labels": ["01 · Ciencia", "02 · Tecnología", "03 · Innovación"],
        "compare": ("Memorizar ✕", "Crear con STEM ✓"),
        "bars": ("Ciencia", "Código", "IA & Futuro"),
    },
    1: {
        "key": "cosmos",
        "tag": "ASTROFÍSICA · COSMOS",
        "flow_title": "EXPANSIÓN DEL ESPACIO-TIEMPO",
        "nodes": [
            ("noto", "sparkles", "Singularidad"),
            ("noto", "milky-way", "Expansión"),
            ("noto", "globe-showing-americas", "Gravedad"),
            ("noto", "telescope", "Cosmos"),
        ],
        "card_labels": ["01 · El Mito", "02 · La Física", "03 · El Límite"],
        "compare": ("Mito: Explosión ✕", "Realidad: Expansión ✓"),
        "bars": ("Espacio", "Tiempo", "Energía"),
    },
    2: {
        "key": "matter",
        "tag": "FÍSICA · QUÍMICA · VIDA",
        "flow_title": "ESTRUCTURA DE LA MATERIA",
        "nodes": [
            ("noto", "atom-symbol", "Átomos"),
            ("flat-color-icons", "flash-on", "Fuerzas"),
            ("noto", "test-tube", "Moléculas"),
            ("noto", "dna", "Vida"),
        ],
        "card_labels": ["01 · Principio", "02 · Interacción", "03 · Impacto"],
        "compare": ("Suponer ✕", "Medir y probar ✓"),
        "bars": ("Física", "Química", "Biología"),
    },
    3: {
        "key": "telecom",
        "tag": "REDES · TELECOMUNICACIONES",
        "flow_title": "VIAJE DE UNA SEÑAL",
        "nodes": [
            ("flat-color-icons", "multiple-devices", "Emisor"),
            ("noto", "satellite-antenna", "Señal"),
            ("flat-color-icons", "globe", "Protocolo"),
            ("flat-color-icons", "iphone", "Receptor"),
        ],
        "card_labels": ["01 · Origen", "02 · Transmisión", "03 · Velocidad"],
        "compare": ("Ruido ✕", "Señal clara ✓"),
        "bars": ("Frecuencia", "Ancho banda", "Alcance"),
    },
    4: {
        "key": "hardware",
        "tag": "ELECTRÓNICA · HARDWARE",
        "flow_title": "DEL VOLTAJE AL SILICIO",
        "nodes": [
            ("flat-color-icons", "flash-on", "Voltaje"),
            ("flat-color-icons", "electronics", "Transistor"),
            ("flat-color-icons", "automatic", "Lógica"),
            ("flat-color-icons", "engineering", "Chip"),
        ],
        "card_labels": ["01 · Señal", "02 · Circuito", "03 · Potencia"],
        "compare": ("Lento y manual ✕", "Automatizado ✓"),
        "bars": ("Energía", "Lógica", "Velocidad"),
    },
    5: {
        "key": "software",
        "tag": "SOFTWARE · PROGRAMACIÓN · IA",
        "flow_title": "DEL CÓDIGO A LA IA",
        "nodes": [
            ("flat-color-icons", "combo-chart", "Datos"),
            ("flat-color-icons", "workflow", "Algoritmo"),
            ("flat-color-icons", "command-line", "Código"),
            ("noto", "brain", "IA"),
        ],
        "card_labels": ["01 · Datos", "02 · Lógica", "03 · Resultado"],
        "compare": ("Solo usar apps ✕", "Construir IA ✓"),
        "bars": ("Datos", "Código", "Modelos IA"),
    },
    6: {
        "key": "frontier",
        "tag": "NUEVA FRONTERA CIENTÍFICA",
        "flow_title": "FRONTERA TECNOLÓGICA",
        "nodes": [
            ("noto", "microscope", "Teoría"),
            ("noto", "atom-symbol", "Cuántica"),
            ("noto", "dna", "Biotech"),
            ("noto", "rocket", "Futuro"),
        ],
        "card_labels": ["01 · Descubrimiento", "02 · Reto", "03 · Futuro"],
        "compare": ("Límites de ayer ✕", "Ciencia de mañana ✓"),
        "bars": ("Ciencia", "Innovación", "Impacto"),
    },
}

# Hand-tuned specs for flagship Reels so they match every spoken beat 100%
_BESPOKE_REEL_SPECS = {
    ("0.1", 2): {
        "hero_key": "clusters",
        "hero_pill": "⚡ 3 CLÚSTERS GLOBALES · MÓDULO 0.1",
        "hero_caption": "Riqueza nacional, inventiva propia y reentrenamiento continuo",
        "flow_title": "MAPA GLOBAL STEM",
        "nodes": [
            ("flat-color-icons", "bullish", "Modelo STEM"),
            ("noto", "robot", "Robótica e IA"),
            ("noto", "dna", "Nanobiotec"),
            ("flat-color-icons", "briefcase", "Reentrenar"),
        ],
        "compare": ("Solo comprar ✕", "Crear tecnología ✓"),
        "bars": ("Robótica & IA", "Nanobiotec", "Código"),
    },
    ("0.2", 1): {
        "hero_key": "cosmos",
        "hero_pill": "✨ DEL COSMOS A TU CELULAR · MÓDULO 0.2",
        "hero_caption": "Tu smartphone a nivel atómico nace en el Big Bang y las estrellas",
        "flow_title": "DEL COSMOS A TU CELULAR",
        "nodes": [
            ("noto", "milky-way", "Big Bang"),
            ("noto", "atom-symbol", "Átomos"),
            ("flat-color-icons", "iphone", "Tu Celular"),
            ("noto", "brain", "IA Moderna"),
        ],
        "compare": ("Verlo como magia ✕", "Entender la lógica ✓"),
        "bars": ("Cosmos", "Física", "IA"),
    },
    ("0.2", 2): {
        "hero_key": "matter",
        "hero_pill": "⭐ ÁTOMOS ESTELARES · 3 CAPAS · MÓDULO 0.2",
        "hero_caption": "Oro, neodimio e itrio forjados en estrellas antes de llegar a tu bocina",
        "flow_title": "3 CAPAS DE LA TECNOLOGÍA",
        "nodes": [
            ("noto", "glowing-star", "Estrellas"),
            ("noto", "atom-symbol", "Ciencia"),
            ("flat-color-icons", "electronics", "Hardware"),
            ("flat-color-icons", "command-line", "Código"),
        ],
        "compare": ("Solo usar apps ✕", "Dominar 3 capas ✓"),
        "bars": ("Ciencia", "Hardware", "Código"),
    },
}

_COMPARE_BY_HERO = {
    "clusters": ("Solo comprar ✕", "Crear tecnología ✓"),
    "cosmos": ("Verlo como magia ✕", "Entender el cosmos ✓"),
    "matter": ("Suponer ✕", "Entender la materia ✓"),
    "telecom": ("Ruido ✕", "Señal clara ✓"),
    "hardware": ("Solo usar chips ✕", "Entender hardware ✓"),
    "software": ("Solo usar apps ✕", "Construir IA ✓"),
    "frontier": ("Límites de ayer ✕", "Ciencia de mañana ✓"),
    "intro": ("Memorizar ✕", "Crear con STEM ✓"),
}


def _short_label(raw: str, max_len: int = 14) -> str:
    txt = str(raw or "").strip()
    txt = re.split(r"\s+y\s+|\s*·\s*", txt)[0].strip()
    if txt.lower() == "inteligencia artificial":
        return "IA"
    if len(txt) <= max_len:
        return txt
    words = txt.split()
    out = ""
    for w in words:
        cand = f"{out} {w}".strip()
        if len(cand) <= max_len:
            out = cand
        else:
            break
    return out or txt[:max_len].rstrip()


def _detect_hero_key(text: str, ch_fallback: str) -> str:
    low = str(text or "").lower()
    if re.search(r"cl[uú]ster|reentrenamiento|riqueza nacional|dependencia for[aá]nea|pa[ií]s\b", low):
        return "clusters"
    if re.search(r"big bang|estrellas|supernova|universo|galaxia|cosmos", low):
        return "cosmos"
    if re.search(r"tierras raras|neodimio|itrio|\boro\b|[aá]tomo|electr[oó]n|mol[eé]cula|\badn\b|nanobio", low):
        return "matter"
    if re.search(r"wi-fi|5g|bluetooth|antena|se[nñ]al|protocolo|telecom", low):
        return "telecom"
    if re.search(r"semiconductor|microchip|transistor|silicio|circuito|voltaje", low):
        return "hardware"
    if re.search(r"algoritmo|programaci[oó]n|inteligencia artificial|red neuronal|software", low):
        return "software"
    return ch_fallback


def _hero_builder(hero_key: str, pill_text: str, caption_text: str):
    def _build(pal: dict, mod_id: str, title: str, t_start: float, card_summary: str = "") -> tuple[str, list[str]]:
        if hero_key == "clusters":
            return _clusters_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "cosmos":
            return _cosmos_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "matter":
            return _matter_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "telecom":
            return _telecom_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "hardware":
            return _hardware_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "software":
            return _software_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        if hero_key == "frontier":
            return _frontier_hero(pal, mod_id, title, t_start, pill_text, caption_text)
        return _intro_hero(pal, mod_id, title, t_start, card_summary or title)
    return _build


def build_reel_visual_spec(
    mod_id: str,
    slot: int,
    title: str,
    hook: str,
    script: str,
    matched_rules: list[tuple[str, str, str, str]] | None = None,
) -> dict:
    """Devuelve la configuración visual única para ESTE Reel según su guion real."""
    ch = _ch_num(mod_id)
    base = dict(THEMES.get(ch, THEMES[0]))
    base["ch_num"] = ch

    bespoke = _BESPOKE_REEL_SPECS.get((str(mod_id).strip(), int(slot or 1)))
    if bespoke:
        hero_key = bespoke["hero_key"]
        hero_pill = bespoke["hero_pill"]
        hero_caption = bespoke["hero_caption"]
        flow_title = bespoke["flow_title"]
        nodes = list(bespoke["nodes"])
        compare = bespoke["compare"]
        bars = bespoke["bars"]
    else:
        combined = f"{title} {hook} {script}"
        hero_key = _detect_hero_key(combined, base["key"])
        clean_title = str(title or base["tag"]).strip()
        hero_pill = f"⚡ {clean_title[:28].upper()} · MÓDULO {mod_id}"
        hero_caption = (str(hook or clean_title).strip())[:78]
        # Build 4 unique nodes from matched script concepts + chapter fallbacks
        nodes = []
        seen_icons: set[tuple[str, str]] = set()
        for pk, nm, lbl, _acc in (matched_rules or []):
            if (pk, nm) in seen_icons:
                continue
            seen_icons.add((pk, nm))
            nodes.append((pk, nm, _short_label(lbl)))
            if len(nodes) == 4:
                break
        for pk, nm, lbl in base["nodes"]:
            if len(nodes) == 4:
                break
            if (pk, nm) in seen_icons:
                continue
            seen_icons.add((pk, nm))
            nodes.append((pk, nm, lbl))
        while len(nodes) < 4:
            nodes.append(base["nodes"][len(nodes) % len(base["nodes"])])

        if matched_rules:
            top_lbl = _short_label(matched_rules[0][2], 22).upper()
            flow_title = _short_label(clean_title, 28).upper() if clean_title != base["tag"] else f"RUTA: {top_lbl}"
        else:
            flow_title = base["flow_title"]

        compare = _COMPARE_BY_HERO.get(hero_key, base["compare"])
        bars = (
            _short_label(nodes[0][2], 12),
            _short_label(nodes[1][2], 12),
            _short_label(nodes[2][2], 12),
        )

    return {
        "ch_num": ch,
        "key": hero_key,
        "tag": base["tag"],
        "hero_pill": hero_pill,
        "hero_caption": hero_caption,
        "flow_title": flow_title,
        "nodes": nodes,
        "card_labels": base["card_labels"],
        "compare": compare,
        "bars": bars,
        "hero_svg": _hero_builder(hero_key, hero_pill, hero_caption),
        "floating_props_svg": lambda pal, _hk=hero_key: _floating_props(_hk, pal),
    }


def get_chapter_theme(module_id: str) -> dict:
    """Compatibilidad con render_youtube.py y utilidades existentes."""
    ch = _ch_num(module_id)
    base = dict(THEMES.get(ch, THEMES[0]))
    base["ch_num"] = ch
    base["hero_svg"] = _hero_builder(base["key"], "", "")
    base["floating_props_svg"] = lambda pal: _floating_props(base["key"], pal)
    return base
