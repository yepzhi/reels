#!/usr/bin/env python3
"""
HyperFrames v4 Cinema — Ilustraciones vectoriales protagonistas animadas y Mascotas dinámicas.
- Reemplaza emojis planos en círculo por composiciones SVG multicapa (viewBox 560x440)
  con iluminación, profundidad parallax y animaciones deterministas en GSAP `tl`.
- Incluye mascotas v4 rediseñadas con coreografía edge-peek (aparecen jugando desde los
  bordes en Hook, un gesto sorpresa a mitad de video y celebración en el CTA).
"""
import re


def _pick_illustration_key(topic_text: str, mod_id: str, avoid: set[str] | None = None) -> str:
    low = (topic_text or "").lower()
    avoid_set = avoid or set()
    rules = [
        ("compass_ocean", r"br[uú]jula|oc[eé]ano|horizonte|navegar|direcci[oó]n|rumbo|medianoche|agua"),
        ("truth_vs_rumor", r"rumor|suposici[oó]n|oscuridad|ritual|memorizar|mito|falsable|correlaci[oó]n|enga[nñ]"),
        ("scientific_lab", r"observaci[oó]n|microscopio|laboratorio|experimento|hip[oó]tesis|m[eé]todo|prueba|validar|comprobar|matraz|proceso sistem"),
        ("cosmos_warp", r"big bang|universo|galaxia|estrella|cosmos|luz|planeta|espacio|supernova|a[nñ]os luz"),
        ("quantum_atom", r"[aá]tomo|electr[oó]n|cu[aá]ntic|energ[ií]a|onda|f[ií]sica|qu[ií]mica|mol[eé]cula|adn"),
        ("cyber_network", r"red(es)?|wi-?fi|5g|internet|sat[eé]lite|tcp|chip|silicio|c[oó]digo|algoritmo|\bia\b|software|transistor|circuito"),
    ]
    # Prefer unused keyword matches first
    for key, pat in rules:
        if key not in avoid_set and re.search(pat, low):
            return key
    # Smart secondary rotation before repeating an illustration
    fallback_order = ["stem_rocket", "scientific_lab", "quantum_atom", "cosmos_warp", "truth_vs_rumor", "cyber_network", "compass_ocean"]
    for key in fallback_order:
        if key not in avoid_set:
            return key
    try:
        ch = int(str(mod_id).split(".")[0])
    except Exception:
        ch = 0
    return {
        0: "compass_ocean",
        1: "cosmos_warp",
        2: "quantum_atom",
        3: "cyber_network",
        4: "cyber_network",
        5: "cyber_network",
        6: "stem_rocket",
    }.get(ch, "stem_rocket")


def build_hero_illustration_svg(
    topic_text: str,
    mod_id: str,
    pal: dict,
    s_idx: int,
    t_in: float,
    t_out: float,
    avoid: set[str] | None = None,
) -> tuple[str, list[str]]:
    """Devuelve (svg_html, gsap_tweens) para una ilustración protagonista animada v4."""
    key = _pick_illustration_key(topic_text, mod_id, avoid=avoid)
    if avoid is not None:
        avoid.add(key)
    uid = f"il{s_idx}"
    dur = max(1.6, float(t_out) - float(t_in))
    acc = pal.get("accent", "#facc15")
    sub = pal.get("sub", "#38bdf8")
    g2 = pal.get("g2", "#8b5cf6")
    tw: list[str] = []

    if key == "compass_ocean":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <defs>
    <radialGradient id="{uid}-moon-g" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#facc15" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#facc15" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{uid}-dial" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#070c1a"/>
    </radialGradient>
    <linearGradient id="{uid}-gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="50%" stop-color="#f59e0b"/>
      <stop offset="100%" stop-color="#b45309"/>
    </linearGradient>
    <linearGradient id="{uid}-sea1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0e4f7d" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#051328" stop-opacity="0.98"/>
    </linearGradient>
  </defs>
  <!-- Moonlight aura & stars -->
  <circle id="{uid}-aura" cx="280" cy="195" r="185" fill="url(#{uid}-moon-g)" style="transform-origin:280px 195px;"/>
  <g id="{uid}-stars">
    <circle cx="90" cy="70" r="3.2" fill="#fff" opacity="0.8"/>
    <circle cx="155" cy="122" r="2.2" fill="{sub}" opacity="0.7"/>
    <circle cx="445" cy="84" r="3.5" fill="#fef08a" opacity="0.85"/>
    <circle cx="490" cy="150" r="2.4" fill="#fff" opacity="0.65"/>
    <circle cx="72" cy="175" r="2.5" fill="{acc}" opacity="0.7"/>
  </g>
  <!-- Compass north rays -->
  <g id="{uid}-rays" stroke="{acc}" stroke-width="2.2" stroke-linecap="round" opacity="0.55" style="transform-origin:280px 196px;">
    <line x1="280" y1="22" x2="280" y2="54"/>
    <line x1="168" y1="68" x2="188" y2="92"/>
    <line x1="392" y1="68" x2="372" y2="92"/>
  </g>
  <!-- Giant ornate compass -->
  <g id="{uid}-compass" style="transform-origin:280px 196px;">
    <circle cx="280" cy="196" r="126" fill="url(#{uid}-dial)" stroke="url(#{uid}-gold)" stroke-width="9"/>
    <circle cx="280" cy="196" r="106" fill="none" stroke="{sub}" stroke-width="2" stroke-dasharray="6 10" opacity="0.65"/>
    <g id="{uid}-rose" style="transform-origin:280px 196px;">
      <polygon points="280,104 294,182 372,196 294,210 280,288 266,210 188,196 266,182" fill="rgba(56,189,248,0.16)" stroke="{sub}" stroke-width="1.8"/>
      <text x="280" y="101" text-anchor="middle" fill="{acc}" font-size="22" font-weight="900" font-family="Inter,sans-serif">N</text>
      <text x="280" y="308" text-anchor="middle" fill="#94a3b8" font-size="18" font-weight="800" font-family="Inter,sans-serif">S</text>
      <text x="382" y="203" text-anchor="middle" fill="#94a3b8" font-size="18" font-weight="800" font-family="Inter,sans-serif">E</text>
      <text x="176" y="203" text-anchor="middle" fill="#94a3b8" font-size="18" font-weight="800" font-family="Inter,sans-serif">O</text>
    </g>
    <!-- Magnetic needle -->
    <g id="{uid}-needle" style="transform-origin:280px 196px;">
      <polygon points="280,100 296,196 280,184 264,196" fill="#ef4444" stroke="#fecaca" stroke-width="1.5"/>
      <polygon points="280,292 296,196 280,208 264,196" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1.5"/>
      <circle cx="280" cy="196" r="11" fill="url(#{uid}-gold)" stroke="#0f172a" stroke-width="3"/>
    </g>
  </g>
  <!-- Parallax ocean waves -->
  <path id="{uid}-w1" d="M-40 330 Q90 302 220 330 T480 330 T660 330 V460 H-40 Z" fill="url(#{uid}-sea1)"/>
  <path id="{uid}-w2" d="M-60 364 Q80 336 220 364 T500 364 T680 364 V460 H-60 Z" fill="rgba(14,165,233,0.28)" stroke="{sub}" stroke-width="2.5"/>
  <path id="{uid}-w3" d="M-40 396 Q110 374 260 396 T560 396 T720 396 V460 H-40 Z" fill="rgba(2,132,199,0.42)"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-compass", {{ scale: 0.45, rotation: -35, opacity: 0 }}, {{ scale: 1, rotation: 0, opacity: 1, duration: 0.72, ease: "back.out(1.7)" }}, {t_in + 0.08:.2f});',
            f'tl.fromTo("#{uid}-needle", {{ rotation: -52 }}, {{ rotation: 22, duration: 0.65, ease: "elastic.out(1, 0.42)" }}, {t_in + 0.38:.2f});',
            f'tl.to("#{uid}-needle", {{ rotation: -12, duration: 0.75, ease: "sine.inOut" }}, {t_in + 1.05:.2f});',
            f'tl.to("#{uid}-needle", {{ rotation: 0, duration: 0.85, ease: "elastic.out(1, 0.5)" }}, {t_in + 1.80:.2f});',
            f'tl.fromTo("#{uid}-rose", {{ rotation: 0 }}, {{ rotation: 28, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.to("#{uid}-aura", {{ scale: 1.18, opacity: 0.9, duration: {dur * 0.5:.2f}, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.to("#{uid}-aura", {{ scale: 0.94, opacity: 0.65, duration: {dur * 0.5:.2f}, ease: "sine.inOut" }}, {t_in + dur * 0.5:.2f});',
            f'tl.fromTo("#{uid}-w1", {{ x: 0 }}, {{ x: -42, duration: {dur:.2f}, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-w2", {{ x: -30 }}, {{ x: 26, duration: {dur:.2f}, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-w3", {{ x: 0 }}, {{ x: -56, duration: {dur:.2f}, ease: "sine.inOut" }}, {t_in:.2f});',
        ])

    elif key == "scientific_lab":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <defs>
    <radialGradient id="{uid}-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{sub}" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="{sub}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-beam" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{sub}" stop-opacity="0.06"/>
    </linearGradient>
  </defs>
  <circle cx="280" cy="220" r="195" fill="url(#{uid}-glow)"/>
  <!-- Orbiting radar ticks -->
  <circle id="{uid}-ring" cx="280" cy="220" r="168" fill="none" stroke="{sub}" stroke-width="2.5" stroke-dasharray="14 14" opacity="0.55" style="transform-origin:280px 220px;"/>
  <!-- Glowing specimen plate -->
  <rect x="135" y="294" width="290" height="18" rx="9" fill="#0f172a" stroke="{sub}" stroke-width="3"/>
  <rect id="{uid}-slide" x="172" y="276" width="216" height="16" rx="8" fill="rgba(56,189,248,0.28)" stroke="{acc}" stroke-width="2"/>
  <!-- Laser scan beam -->
  <polygon id="{uid}-beam-cone" points="280,152 195,282 365,282" fill="url(#{uid}-beam)" opacity="0.65"/>
  <line id="{uid}-laser" x1="184" y1="284" x2="376" y2="284" stroke="{acc}" stroke-width="4" stroke-linecap="round"/>
  <!-- Sleek vector microscope silhouette -->
  <g id="{uid}-scope" style="transform-origin:280px 220px;">
    <path d="M180 356 H380" stroke="#e2e8f0" stroke-width="14" stroke-linecap="round"/>
    <path d="M214 352 Q160 250 220 174" fill="none" stroke="#cbd5e1" stroke-width="18" stroke-linecap="round"/>
    <g transform="rotate(-24 286 150)">
      <rect x="262" y="64" width="48" height="122" rx="14" fill="#f8fafc" stroke="{sub}" stroke-width="4"/>
      <rect x="272" y="42" width="28" height="24" rx="6" fill="{acc}"/>
      <rect x="270" y="186" width="32" height="24" rx="6" fill="{sub}"/>
    </g>
    <circle cx="212" cy="186" r="18" fill="{g2}" stroke="#f8fafc" stroke-width="4"/>
  </g>
  <!-- Floating molecular nodes -->
  <circle id="{uid}-p1" cx="132" cy="148" r="11" fill="{acc}" opacity="0.9"/>
  <circle id="{uid}-p2" cx="436" cy="158" r="14" fill="#34d399" opacity="0.88"/>
  <circle id="{uid}-p3" cx="420" cy="260" r="9" fill="{g2}" opacity="0.88"/>
  <circle id="{uid}-p4" cx="122" cy="242" r="8" fill="{sub}" opacity="0.88"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-scope", {{ y: 46, scale: 0.78, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.65, ease: "back.out(1.65)" }}, {t_in + 0.08:.2f});',
            f'tl.fromTo("#{uid}-ring", {{ rotation: 0 }}, {{ rotation: 90, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-laser", {{ y: -96, opacity: 0.2 }}, {{ y: 0, opacity: 1, duration: 0.9, ease: "sine.inOut" }}, {t_in + 0.25:.2f});',
            f'tl.to("#{uid}-laser", {{ y: -76, duration: 0.9, ease: "sine.inOut" }}, {t_in + 1.15:.2f});',
            f'tl.to("#{uid}-laser", {{ y: 0, duration: 0.9, ease: "sine.inOut" }}, {t_in + 2.05:.2f});',
            f'tl.fromTo("#{uid}-p1", {{ y: 0 }}, {{ y: -26, duration: 1.6, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-p2", {{ y: 0 }}, {{ y: 24, duration: 1.8, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-p3", {{ x: 0, y: 0 }}, {{ x: -16, y: -20, duration: 1.9, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-p4", {{ x: 0, y: 0 }}, {{ x: 18, y: -18, duration: 1.5, ease: "sine.inOut" }}, {t_in:.2f});',
        ])

    elif key == "truth_vs_rumor":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <defs>
    <linearGradient id="{uid}-prism" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.92"/>
      <stop offset="50%" stop-color="{sub}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{g2}" stop-opacity="0.82"/>
    </linearGradient>
  </defs>
  <!-- Chaotic rumor scribbles (left, fading red) -->
  <g id="{uid}-chaos" fill="none" stroke="#f87171" stroke-width="4" stroke-linecap="round" opacity="0.85">
    <path d="M40 165 Q95 110 135 170 T215 188"/>
    <path d="M35 230 Q100 280 155 210 T220 220"/>
    <path d="M58 300 Q118 250 165 295 T225 245"/>
    <text x="86" y="138" fill="#fca5a5" font-size="36" font-weight="900">?</text>
    <text x="112" y="330" fill="#fca5a5" font-size="28" font-weight="900">?</text>
  </g>
  <!-- Central crystal prism separating noise from truth -->
  <g id="{uid}-prism-g" style="transform-origin:280px 220px;">
    <polygon points="280,76 378,322 182,322" fill="url(#{uid}-prism)" stroke="#ffffff" stroke-width="3.5"/>
    <polygon points="280,104 346,300 214,300" fill="rgba(15,23,42,0.34)"/>
  </g>
  <!-- Clean aligned truth rays (right, glowing cyan/gold/green) -->
  <g id="{uid}-rays-out" fill="none" stroke-width="6" stroke-linecap="round">
    <line id="{uid}-r1" x1="336" y1="184" x2="520" y2="146" stroke="{acc}" stroke-dasharray="220" stroke-dashoffset="220"/>
    <line id="{uid}-r2" x1="348" y1="220" x2="526" y2="220" stroke="{sub}" stroke-dasharray="220" stroke-dashoffset="220"/>
    <line id="{uid}-r3" x1="360" y1="256" x2="520" y2="294" stroke="#34d399" stroke-dasharray="220" stroke-dashoffset="220"/>
  </g>
  <circle id="{uid}-ok" cx="486" cy="220" r="24" fill="#059669" stroke="#d1fae5" stroke-width="3" opacity="0"/>
  <path id="{uid}-chk" d="M475 220 L483 228 L498 211" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-chaos", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 0.9, duration: 0.55, ease: "power2.out" }}, {t_in + 0.08:.2f});',
            f'tl.fromTo("#{uid}-prism-g", {{ scale: 0.5, opacity: 0, rotation: -8 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.65, ease: "back.out(1.7)" }}, {t_in + 0.22:.2f});',
            f'tl.to("#{uid}-r1", {{ strokeDashoffset: 0, duration: 0.52, ease: "power2.out" }}, {t_in + 0.55:.2f});',
            f'tl.to("#{uid}-r2", {{ strokeDashoffset: 0, duration: 0.52, ease: "power2.out" }}, {t_in + 0.68:.2f});',
            f'tl.to("#{uid}-r3", {{ strokeDashoffset: 0, duration: 0.52, ease: "power2.out" }}, {t_in + 0.80:.2f});',
            f'tl.fromTo("#{uid}-ok", {{ scale: 0.2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.42, ease: "back.out(2.1)" }}, {t_in + 0.95:.2f});',
            f'tl.fromTo("#{uid}-chk", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {t_in + 1.05:.2f});',
            f'tl.to("#{uid}-chaos", {{ opacity: 0.35, duration: 0.9 }}, {t_in + 1.4:.2f});',
        ])

    elif key == "cosmos_warp":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <defs>
    <radialGradient id="{uid}-core" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff"/>
      <stop offset="35%" stop-color="{acc}"/>
      <stop offset="100%" stop-color="{g2}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g id="{uid}-gal" style="transform-origin:280px 220px;">
    <ellipse cx="280" cy="220" rx="220" ry="88" transform="rotate(-18 280 220)" fill="none" stroke="{sub}" stroke-width="3" opacity="0.72"/>
    <ellipse cx="280" cy="220" rx="166" ry="62" transform="rotate(24 280 220)" fill="none" stroke="{g2}" stroke-width="3" stroke-dasharray="14 10" opacity="0.82"/>
    <ellipse cx="280" cy="220" rx="112" ry="44" transform="rotate(-48 280 220)" fill="none" stroke="{acc}" stroke-width="2.6" opacity="0.88"/>
    <circle cx="490" cy="184" r="10" fill="{acc}"/>
    <circle cx="114" cy="262" r="8" fill="{sub}"/>
  </g>
  <circle id="{uid}-sun" cx="280" cy="220" r="56" fill="url(#{uid}-core)" style="transform-origin:280px 220px;"/>
  <path id="{uid}-comet" d="M20 92 Q260 44 540 246" fill="none" stroke="{acc}" stroke-width="4" stroke-linecap="round" stroke-dasharray="90 700" stroke-dashoffset="90"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-gal", {{ scale: 0.5, rotation: -30, opacity: 0 }}, {{ scale: 1, rotation: 55, opacity: 1, duration: {dur:.2f}, ease: "power1.out" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-sun", {{ scale: 0.7 }}, {{ scale: 1.25, duration: {dur * 0.5:.2f}, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-comet", {{ strokeDashoffset: 90 }}, {{ strokeDashoffset: -680, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
        ])

    elif key == "quantum_atom":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <g id="{uid}-o1" style="transform-origin:280px 220px;">
    <ellipse cx="280" cy="220" rx="196" ry="70" fill="none" stroke="{sub}" stroke-width="3.5"/>
    <circle cx="476" cy="220" r="11" fill="{acc}"/>
  </g>
  <g id="{uid}-o2" style="transform-origin:280px 220px;">
    <ellipse cx="280" cy="220" rx="196" ry="70" transform="rotate(60 280 220)" fill="none" stroke="{g2}" stroke-width="3.5"/>
    <circle cx="280" cy="150" r="10" fill="{sub}"/>
  </g>
  <g id="{uid}-o3" style="transform-origin:280px 220px;">
    <ellipse cx="280" cy="220" rx="196" ry="70" transform="rotate(-60 280 220)" fill="none" stroke="{acc}" stroke-width="3"/>
    <circle cx="84" cy="220" r="10" fill="#34d399"/>
  </g>
  <circle id="{uid}-core" cx="280" cy="220" r="28" fill="{acc}" style="transform-origin:280px 220px;"/>
  <path id="{uid}-wave" d="M40 380 Q100 340 160 380 T280 380 T400 380 T520 380" fill="none" stroke="{sub}" stroke-width="3.5" stroke-dasharray="560" stroke-dashoffset="560"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-o1", {{ rotation: 0 }}, {{ rotation: 180, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-o2", {{ rotation: 0 }}, {{ rotation: -160, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-o3", {{ rotation: 0 }}, {{ rotation: 140, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-core", {{ scale: 0.75 }}, {{ scale: 1.25, duration: 0.9, ease: "sine.inOut" }}, {t_in:.2f});',
            f'tl.to("#{uid}-wave", {{ strokeDashoffset: 0, duration: 1.6, ease: "power2.out" }}, {t_in + 0.2:.2f});',
        ])

    elif key == "cyber_network":
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <rect x="200" y="130" width="160" height="180" rx="24" fill="#0f172a" stroke="{sub}" stroke-width="4"/>
  <rect x="228" y="158" width="104" height="124" rx="14" fill="rgba(56,189,248,0.16)" stroke="{acc}" stroke-width="2.5"/>
  <text x="280" y="232" text-anchor="middle" fill="{acc}" font-size="38" font-weight="900" font-family="monospace">&lt;/&gt;</text>
  <path id="{uid}-b1" d="M40 165 H150 L200 185" fill="none" stroke="{acc}" stroke-width="4" stroke-dasharray="18 24"/>
  <path id="{uid}-b2" d="M520 165 H410 L360 185" fill="none" stroke="{sub}" stroke-width="4" stroke-dasharray="18 24"/>
  <path id="{uid}-b3" d="M40 275 H150 L200 255" fill="none" stroke="{g2}" stroke-width="4" stroke-dasharray="18 24"/>
  <path id="{uid}-b4" d="M520 275 H410 L360 255" fill="none" stroke="#34d399" stroke-width="4" stroke-dasharray="18 24"/>
  <circle cx="40" cy="165" r="10" fill="{acc}"/>
  <circle cx="520" cy="165" r="10" fill="{sub}"/>
  <circle cx="40" cy="275" r="10" fill="{g2}"/>
  <circle cx="520" cy="275" r="10" fill="#34d399"/>
</svg>"""
        tw.extend([
            f'tl.fromTo("#{uid}-b1", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -240, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-b2", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 240, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-b3", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: -240, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
            f'tl.fromTo("#{uid}-b4", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 240, duration: {dur:.2f}, ease: "none" }}, {t_in:.2f});',
        ])

    else:
        # stem_rocket
        svg = f"""
<svg class="v4-hero-svg" viewBox="0 0 560 440" width="560" height="440" aria-hidden="true">
  <path id="{uid}-arc" d="M70 370 Q210 290 300 190 T475 70" fill="none" stroke="{sub}" stroke-width="4" stroke-dasharray="560" stroke-dashoffset="560" stroke-linecap="round"/>
  <g id="{uid}-rk" style="transform-origin:280px 210px;">
    <polygon points="280,104 316,204 244,204" fill="#f8fafc" stroke="{sub}" stroke-width="4"/>
    <rect x="254" y="204" width="52" height="68" rx="10" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
    <circle cx="280" cy="186" r="14" fill="{acc}"/>
    <polygon points="254,238 220,282 254,270" fill="{g2}"/>
    <polygon points="306,238 340,282 306,270" fill="{g2}"/>
    <polygon id="{uid}-fl" points="262,272 280,334 298,272" fill="{acc}" style="transform-origin:280px 272px;"/>
  </g>
</svg>"""
        tw.extend([
            f'tl.to("#{uid}-arc", {{ strokeDashoffset: 0, duration: 1.5, ease: "power2.out" }}, {t_in + 0.1:.2f});',
            f'tl.fromTo("#{uid}-rk", {{ y: 90, x: -45, rotation: 22, opacity: 0 }}, {{ y: -12, x: 18, rotation: 16, opacity: 1, duration: 1.1, ease: "back.out(1.4)" }}, {t_in + 0.12:.2f});',
            f'tl.fromTo("#{uid}-fl", {{ scaleY: 0.7 }}, {{ scaleY: 1.25, duration: 0.28, ease: "sine.inOut" }}, {t_in + 0.3:.2f});',
        ])

    return svg, tw


def build_v4_mascots_html_and_tweens(
    pal: dict,
    dur: float,
    scene_intervals: list[tuple[float, float]],
    t_cta: float,
) -> tuple[str, list[str]]:
    """Mascotas v4 modernas con coreografía edge-peek (Hook, cameo medio y CTA)."""
    sub = pal.get("sub", "#38bdf8")
    acc = pal.get("accent", "#facc15")
    g2 = pal.get("g2", "#7c3aed")

    html_block = f"""
  <!-- Mascot v4: Drone Bot Tutor IA (Left edge-peek) -->
  <div id="v4-bot" class="v4-bot">
    <svg viewBox="0 0 220 220" width="186" height="186" aria-hidden="true">
      <ellipse id="v4-bot-halo" cx="110" cy="112" rx="92" ry="30" fill="none" stroke="{acc}" stroke-width="3.5" stroke-dasharray="18 14" opacity="0.72" style="transform-origin:110px 112px;"/>
      <polygon id="v4-bot-jet" points="92,166 110,210 128,166" fill="{sub}" opacity="0.88" style="transform-origin:110px 166px;"/>
      <line x1="110" y1="22" x2="110" y2="54" stroke="{sub}" stroke-width="6" stroke-linecap="round"/>
      <circle id="v4-bot-orb" cx="110" cy="18" r="10" fill="{acc}"/>
      <circle cx="110" cy="112" r="58" fill="#f8fafc" stroke="{sub}" stroke-width="5"/>
      <rect x="64" y="84" width="92" height="52" rx="22" fill="#0b1222"/>
      <g id="v4-bot-eyes" style="transform-origin:110px 108px;">
        <rect x="82" y="99" width="16" height="18" rx="8" fill="{sub}"/>
        <rect x="122" y="99" width="16" height="18" rx="8" fill="{sub}"/>
      </g>
      <path d="M94 123 Q110 133 126 123" fill="none" stroke="{acc}" stroke-width="4" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Mascot v4: Profe STEM (Right edge-peek) -->
  <div id="v4-profe" class="v4-profe">
    <svg viewBox="0 0 240 280" width="232" height="270" aria-hidden="true">
      <path d="M46 276 C46 196, 194 196, 194 276 Z" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
      <polygon points="100,206 120,256 140,206" fill="#f8fafc"/>
      <g id="v4-profe-arm" style="transform-origin:52px 218px;">
        <path d="M52 218 C24 190, 22 146, 36 116" fill="none" stroke="#1e293b" stroke-width="24" stroke-linecap="round"/>
        <circle cx="36" cy="110" r="14" fill="#f5c6a5"/>
      </g>
      <circle cx="120" cy="128" r="58" fill="#f5c6a5"/>
      <path d="M62 118 C60 56, 180 56, 178 118 C164 88, 140 80, 120 84 C96 80, 74 92, 62 118 Z" fill="#0f172a"/>
      <path d="M58 130 C54 58, 186 58, 182 130" fill="none" stroke="{sub}" stroke-width="9"/>
      <rect x="46" y="114" width="16" height="36" rx="8" fill="{g2}"/>
      <rect x="178" y="114" width="16" height="36" rx="8" fill="{g2}"/>
      <circle cx="98" cy="130" r="17" fill="rgba(56,189,248,0.22)" stroke="#0f172a" stroke-width="4"/>
      <circle cx="142" cy="130" r="17" fill="rgba(56,189,248,0.22)" stroke="#0f172a" stroke-width="4"/>
      <line x1="115" y1="130" x2="125" y2="130" stroke="#0f172a" stroke-width="4"/>
      <g id="v4-profe-eyes" style="transform-origin:120px 130px;">
        <circle cx="98" cy="130" r="4.8" fill="#0f172a"/>
        <circle cx="142" cy="130" r="4.8" fill="#0f172a"/>
      </g>
      <path d="M104 155 Q120 170 136 155" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
    </svg>
  </div>"""

    hook_exit = min(3.4, (scene_intervals[0][1] - 0.3) if scene_intervals else 3.2)
    mid_peek = round(t_cta * 0.54, 2) if t_cta > 14.0 else None

    tw: list[str] = [
        f'tl.fromTo("#v4-bot-halo", {{ rotation: 0 }}, {{ rotation: 360, duration: {dur:.2f}, ease: "none" }}, 0);',
        # Hook entrance & playful exit
        'tl.fromTo("#v4-profe", { x: 260, rotation: 18, opacity: 0 }, { x: 0, rotation: -6, opacity: 1, duration: 0.58, ease: "back.out(1.7)" }, 0.28);',
        'tl.to("#v4-profe-arm", { rotation: -28, duration: 0.36, ease: "sine.inOut" }, 0.85);',
        'tl.to("#v4-profe-arm", { rotation: 8, duration: 0.36, ease: "sine.inOut" }, 1.22);',
        'tl.to("#v4-profe-arm", { rotation: -22, duration: 0.36, ease: "sine.inOut" }, 1.58);',
        'tl.to("#v4-profe-arm", { rotation: 0, duration: 0.36, ease: "sine.inOut" }, 1.94);',
        f'tl.to("#v4-profe", {{ x: 260, rotation: 16, opacity: 0, duration: 0.42, ease: "power2.in" }}, {hook_exit:.2f});',
        'tl.fromTo("#v4-bot", { x: -240, y: 40, rotation: -18, opacity: 0 }, { x: 0, y: 0, rotation: 4, opacity: 1, duration: 0.62, ease: "back.out(1.7)" }, 0.42);',
        'tl.to("#v4-bot", { y: -18, duration: 0.9, ease: "sine.inOut" }, 1.05);',
        'tl.to("#v4-bot", { y: 4, duration: 0.9, ease: "sine.inOut" }, 1.95);',
        f'tl.to("#v4-bot", {{ x: -240, opacity: 0, duration: 0.40, ease: "power2.in" }}, {hook_exit:.2f});',
    ]

    # Cameo rápido en mitad del Reel para mantener carisma sin tapar gráficas
    if mid_peek is not None and mid_peek + 3.0 < t_cta:
        tw.extend([
            f'tl.fromTo("#v4-profe", {{ x: 260, rotation: 14, opacity: 0 }}, {{ x: 28, rotation: -8, opacity: 1, duration: 0.48, ease: "back.out(1.7)" }}, {mid_peek:.2f});',
            f'tl.to("#v4-profe-arm", {{ rotation: -30, duration: 0.35 }}, {mid_peek + 0.5:.2f});',
            f'tl.to("#v4-profe-arm", {{ rotation: 0, duration: 0.35 }}, {mid_peek + 1.0:.2f});',
            f'tl.to("#v4-profe", {{ x: 260, opacity: 0, duration: 0.38, ease: "power2.in" }}, {mid_peek + 2.2:.2f});',
        ])

    # CTA finale celebration
    tw.extend([
        f'tl.fromTo("#v4-profe", {{ x: 260, rotation: 16, opacity: 0 }}, {{ x: 0, rotation: -4, opacity: 1, duration: 0.55, ease: "back.out(1.7)" }}, {t_cta + 0.08:.2f});',
        f'tl.to("#v4-profe-arm", {{ rotation: -32, duration: 0.38, ease: "sine.inOut" }}, {t_cta + 0.65:.2f});',
        f'tl.to("#v4-profe-arm", {{ rotation: 6, duration: 0.38, ease: "sine.inOut" }}, {t_cta + 1.05:.2f});',
        f'tl.to("#v4-profe-arm", {{ rotation: -26, duration: 0.38, ease: "sine.inOut" }}, {t_cta + 1.45:.2f});',
        f'tl.to("#v4-profe-arm", {{ rotation: 0, duration: 0.38, ease: "sine.inOut" }}, {t_cta + 1.85:.2f});',
        f'tl.fromTo("#v4-bot", {{ x: -240, y: 30, opacity: 0 }}, {{ x: 0, y: -6, opacity: 1, duration: 0.58, ease: "back.out(1.7)" }}, {t_cta + 0.16:.2f});',
        f'tl.to("#v4-bot", {{ y: -22, rotation: -6, duration: 0.9, ease: "sine.inOut" }}, {t_cta + 0.8:.2f});',
        f'tl.to("#v4-bot", {{ y: 0, rotation: 6, duration: 0.9, ease: "sine.inOut" }}, {t_cta + 1.7:.2f});',
    ])

    # Thruster flicker + eye blinks
    t_b = 2.4
    while t_b + 0.2 < dur:
        tw.append(f'tl.to("#v4-profe-eyes", {{ scaleY: 0.08, duration: 0.07 }}, {t_b:.2f});')
        tw.append(f'tl.to("#v4-profe-eyes", {{ scaleY: 1, duration: 0.09 }}, {t_b + 0.07:.2f});')
        tw.append(f'tl.to("#v4-bot-eyes", {{ scaleY: 0.08, duration: 0.07 }}, {t_b + 0.6:.2f});')
        tw.append(f'tl.to("#v4-bot-eyes", {{ scaleY: 1, duration: 0.09 }}, {t_b + 0.67:.2f});')
        t_b += 3.2

    t_j = 0.0
    while t_j + 0.3 < dur:
        tw.append(f'tl.to("#v4-bot-jet", {{ scaleY: {0.72 if int(t_j*10)%2==0 else 1.28}, duration: 0.18 }}, {t_j:.2f});')
        t_j += 0.22

    return html_block, tw
