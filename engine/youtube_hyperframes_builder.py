#!/usr/bin/env python3
"""
HyperFrames v0.10.x Animated 16:9 YouTube Studio Loop Builder (v3) — 1920×1080
Genera una composición de 30s matemáticamente perfecta para loop infinito (-stream_loop -1):
  - Tech-grid con deriva exacta de 64px en 30s (costura cero)
  - 3 aurora spotlights con ciclos divisores de 30s
  - 10 orbes flotantes + 4 objetos SVG STEM animados (Átomo orbital, </>, Cohete, Molécula)
  - 2 monitos SVG grandes y expresivos:
      * Profe STEM (izquierda, lentes + audífonos + brazo saludando + parpadeo)
      * Bot Tutor IA (derecha, visor brillante + antena pulsante + levitación + brazo)
  - Ventana glassmorphic estilo macOS al centro (1300×485) para tarjetas de Puntos Clave
  - Ecualizador animado de 16 barras centrado abajo
  - Pie visual: jovenesstem.com · creado por yepzhi.com (izquierda) y @jovenesstem (derecha)
"""
import html
import shutil
from pathlib import Path


def build_youtube_studio_project(
    project_dir: Path,
    pal: dict,
    theme: dict | None = None,
    loop_dur: float = 30.0,
) -> Path:
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    dur = float(loop_dur)
    sub = pal.get("sub", "#38bdf8")
    accent = pal.get("accent", "#facc15")
    g1 = pal.get("g1", "#2563eb")
    g2 = pal.get("g2", "#7c3aed")
    g3 = pal.get("g3", "#0ea5e9")
    border = pal.get("border", "rgba(56,189,248,0.45)")
    win_tag = html.escape((theme or {}).get("tag", "MINDSET STEM · CLASE COMPLETA"))

    # 10 ambient floating orbs (3 full 10s cycles = exact return at 30s)
    orb_defs = [
        (140, 150, 12, accent, 0.45, 28, -36),
        (1770, 160, 14, sub, 0.50, -30, -32),
        (260, 410, 9, "#ffffff", 0.32, 22, -28),
        (1650, 420, 10, accent, 0.42, -24, -30),
        (90, 690, 11, g2, 0.42, 20, -24),
        (1810, 680, 12, sub, 0.44, -22, -26),
        (460, 740, 8, accent, 0.36, 18, -22),
        (1460, 735, 9, g3, 0.38, -18, -24),
        (760, 115, 7, "#ffffff", 0.28, 16, -20),
        (1160, 120, 8, sub, 0.34, -16, -20),
    ]
    orb_nodes = []
    orb_tweens = []
    for oi, (ox, oy, orad, ocol, oop, dx, dy) in enumerate(orb_defs):
        orb_nodes.append(
            f'<div class="orb" id="yorb-{oi}" style="left:{ox}px;top:{oy}px;width:{orad*2}px;height:{orad*2}px;background:{ocol};opacity:{oop};"></div>'
        )
        for cyc in range(3):  # 3 × 10s = 30s exact
            t0 = cyc * 10.0
            orb_tweens.append(
                f'tl.to("#yorb-{oi}", {{ x: {dx}, y: {dy}, scale: 1.25, duration: 5, ease: "sine.inOut" }}, {t0:.2f});'
            )
            orb_tweens.append(
                f'tl.to("#yorb-{oi}", {{ x: 0, y: 0, scale: 1, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});'
            )

    # 16-bar equalizer waveform (exact periods dividing 30s: 0.5, 0.6, 0.75, 1.0)
    periods = [0.5, 0.6, 0.75, 1.0]
    wave_nodes = []
    wave_tweens = []
    for wi in range(16):
        wave_nodes.append(f'<span class="ywbar" id="yw-{wi}"></span>')
        p = periods[wi % len(periods)]
        n_steps = int(round(dur / p))
        for st_i in range(n_steps):
            t0 = st_i * p
            if st_i == n_steps - 1:
                h_sc = 0.35
            else:
                h_sc = 0.28 + ((wi * 5 + st_i * 7) % 10) * 0.08
            wave_tweens.append(
                f'tl.to("#yw-{wi}", {{ scaleY: {h_sc:.2f}, duration: {p:.2f}, ease: "sine.inOut" }}, {t0:.2f});'
            )

    # Profe STEM animations (left side, 2.5s float × 12 = 30s, 1.5s wave × 20 = 30s)
    profe_tweens = []
    for ci in range(12):
        t0 = ci * 2.5
        tilt = -3.5 if ci % 2 == 0 else 3.5
        profe_tweens.append(
            f'tl.to("#yt-profe", {{ y: -14, rotation: {tilt}, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});'
        )
        profe_tweens.append(
            f'tl.to("#yt-profe", {{ y: 0, rotation: 0, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});'
        )
    for wi in range(20):
        t0 = wi * 1.5
        profe_tweens.append(
            f'tl.to("#yp-arm", {{ rotation: -24, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});'
        )
        profe_tweens.append(
            f'tl.to("#yp-arm", {{ rotation: 6, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});'
        )
    for bi in range(6):  # blink every 5s
        bt = bi * 5.0 + 2.2
        profe_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 0.08, duration: 0.07 }}, {bt:.2f});')
        profe_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 1, duration: 0.09 }}, {bt + 0.07:.2f});')

    # Bot Tutor IA animations (right side, 2.0s hover × 15 = 30s, 1.5s antenna × 20 = 30s)
    bot_tweens = []
    for ci in range(15):
        t0 = ci * 2.0
        tilt = 4 if ci % 2 == 0 else -4
        bot_tweens.append(
            f'tl.to("#yt-bot", {{ y: -18, rotation: {tilt}, duration: 1.0, ease: "sine.inOut" }}, {t0:.2f});'
        )
        bot_tweens.append(
            f'tl.to("#yt-bot", {{ y: 0, rotation: 0, duration: 1.0, ease: "sine.inOut" }}, {t0 + 1.0:.2f});'
        )
        bot_tweens.append(
            f'tl.to("#yb-arm", {{ rotation: 22, duration: 1.0, ease: "sine.inOut" }}, {t0:.2f});'
        )
        bot_tweens.append(
            f'tl.to("#yb-arm", {{ rotation: -6, duration: 1.0, ease: "sine.inOut" }}, {t0 + 1.0:.2f});'
        )
    for ai in range(20):
        t0 = ai * 1.5
        bot_tweens.append(
            f'tl.to("#yb-beacon", {{ scale: 1.38, opacity: 1, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});'
        )
        bot_tweens.append(
            f'tl.to("#yb-beacon", {{ scale: 0.9, opacity: 0.55, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});'
        )
    for bi in range(6):
        bt = bi * 5.0 + 3.4
        bot_tweens.append(f'tl.to("#yb-eyes", {{ scaleY: 0.1, duration: 0.07 }}, {bt:.2f});')
        bot_tweens.append(f'tl.to("#yb-eyes", {{ scaleY: 1, duration: 0.09 }}, {bt + 0.07:.2f});')

    # Floating STEM prop animations (all divide 30s)
    prop_tweens = [
        # Atom: full 360° spin + 3×10s gentle float
        f'tl.fromTo("#prop-atom", {{ rotation: 0 }}, {{ rotation: 360, duration: {dur}, ease: "none" }}, 0);',
        # Molecule: full -360° spin
        f'tl.fromTo("#prop-mol", {{ rotation: 0 }}, {{ rotation: -360, duration: {dur}, ease: "none" }}, 0);',
    ]
    for cyc in range(3):
        t0 = cyc * 10.0
        prop_tweens.append(f'tl.to("#prop-atom", {{ y: -16, duration: 5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-atom", {{ y: 0, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});')
        prop_tweens.append(f'tl.to("#prop-mol", {{ scale: 1.12, duration: 5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-mol", {{ scale: 1.0, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});')
    for cyc in range(5):  # 5 × 6s = 30s
        t0 = cyc * 6.0
        prop_tweens.append(f'tl.to("#prop-code", {{ y: -18, rotation: -6, duration: 3, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-code", {{ y: 0, rotation: 5, duration: 3, ease: "sine.inOut" }}, {t0 + 3:.2f});')
    for cyc in range(6):  # 6 × 5s = 30s
        t0 = cyc * 5.0
        prop_tweens.append(f'tl.to("#prop-rocket", {{ y: -22, x: 10, rotation: 6, duration: 2.5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-rocket", {{ y: 0, x: 0, rotation: -4, duration: 2.5, ease: "sine.inOut" }}, {t0 + 2.5:.2f});')

    # Shimmer sweep across macOS window chrome (6 × 5s = 30s)
    shimmer_tweens = []
    for cyc in range(6):
        t0 = cyc * 5.0
        shimmer_tweens.append(
            f'tl.fromTo("#win-shimmer", {{ x: -420 }}, {{ x: 1400, duration: 2.4, ease: "power1.inOut" }}, {t0:.2f});'
        )

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: #070b14;
    font-family: "Inter", "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1920px; height: 1080px;
    background: #070b14; overflow: hidden;
  }}
  #yt-grid {{
    position: absolute; left: -64px; right: -64px; top: -64px; height: 1280px;
    background-image:
      linear-gradient(rgba(148,163,184,0.10) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.10) 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
  }}
  .glow {{
    position: absolute; border-radius: 9999px; filter: blur(130px);
    opacity: 0.44; pointer-events: none;
  }}
  .glow-1 {{ width: 780px; height: 780px; left: -120px; top: -60px; background: {g1}; }}
  .glow-2 {{ width: 740px; height: 740px; right: -120px; top: 180px; background: {g2}; }}
  .glow-3 {{ width: 680px; height: 680px; left: 600px; bottom: -180px; background: {g3}; opacity: 0.34; }}
  .orb {{
    position: absolute; border-radius: 9999px; pointer-events: none; z-index: 3;
    box-shadow: 0 0 26px rgba(255,255,255,0.28);
  }}

  /* Floating SVG STEM props */
  .stem-prop {{
    position: absolute; z-index: 6; pointer-events: none;
    filter: drop-shadow(0 16px 32px rgba(0,0,0,0.45));
  }}
  #prop-atom {{ left: 82px; top: 205px; width: 140px; height: 140px; }}
  #prop-code {{ right: 72px; top: 215px; width: 156px; height: 96px; }}
  #prop-rocket {{ left: 96px; top: 430px; width: 120px; height: 145px; }}
  #prop-mol {{ right: 86px; top: 430px; width: 138px; height: 138px; }}

  /* Centered Glassmorphic macOS Stage Window (cards overlay cleanly inside y=275..700) */
  .stage-window {{
    position: absolute; left: 310px; top: 215px; width: 1300px; height: 485px;
    border-radius: 28px; overflow: hidden; z-index: 8;
    background: rgba(15, 23, 42, 0.78);
    border: 2px solid {border};
    box-shadow: 0 36px 90px rgba(0,0,0,0.58), inset 0 1px 0 rgba(255,255,255,0.16);
  }}
  .win-chrome {{
    position: relative; height: 56px; padding: 0 24px;
    background: rgba(30, 41, 59, 0.92);
    border-bottom: 1px solid rgba(148,163,184,0.22);
    display: flex; align-items: center; gap: 12px;
    overflow: hidden;
  }}
  .wdot {{ width: 15px; height: 15px; border-radius: 50%; }}
  .wdot.r {{ background: #ef4444; }} .wdot.y {{ background: #facc15; }} .wdot.g {{ background: #22c55e; }}
  .win-url {{
    margin-left: 16px; padding: 7px 18px; border-radius: 10px;
    background: rgba(15,23,42,0.88); color: {sub};
    font-family: monospace; font-size: 19px; font-weight: 700;
    border: 1px solid rgba(148,163,184,0.24);
  }}
  .win-tag {{
    margin-left: auto; font-size: 18px; font-weight: 800; letter-spacing: 0.08em;
    color: {accent};
  }}
  .win-shimmer {{
    position: absolute; top: 0; left: 0; width: 340px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.18), transparent);
    pointer-events: none;
  }}
  .win-accent-bar {{
    height: 4px; width: 100%;
    background: linear-gradient(90deg, {g1}, {sub}, {accent});
  }}

  /* 2 Animated SVG Monitos */
  #yt-profe {{
    position: absolute; left: 34px; bottom: 72px; width: 250px; height: 290px;
    z-index: 12; pointer-events: none; transform-origin: 125px 250px;
  }}
  #yp-arm {{ transform-origin: 58px 232px; }}
  #yp-eyes {{ transform-origin: 130px 142px; }}

  #yt-bot {{
    position: absolute; right: 34px; bottom: 72px; width: 230px; height: 270px;
    z-index: 12; pointer-events: none; transform-origin: 115px 220px;
  }}
  #yb-arm {{ transform-origin: 184px 190px; }}
  #yb-beacon {{ transform-origin: 120px 30px; }}
  #yb-eyes {{ transform-origin: 120px 128px; }}

  /* Centered 16-bar animated equalizer waveform */
  .yt-wave {{
    position: absolute; left: 50%; transform: translateX(-50%); bottom: 84px;
    height: 46px; display: flex; align-items: flex-end; gap: 11px; z-index: 11;
  }}
  .ywbar {{
    width: 11px; height: 46px; border-radius: 999px;
    background: linear-gradient(180deg, {accent}, {sub});
    transform-origin: center bottom; transform: scaleY(0.35);
  }}

  /* Footer (visual-only — never spoken) */
  .footer-bar {{
    position: absolute; left: 96px; right: 96px; bottom: 32px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 24px; font-weight: 700; letter-spacing: 0.03em;
    z-index: 15;
  }}
  .footer-left {{ color: #cbd5e1; }}
  .footer-right {{ color: {sub}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080">
  <div id="yt-grid"></div>
  <div class="glow glow-1" id="yglow-1"></div>
  <div class="glow glow-2" id="yglow-2"></div>
  <div class="glow glow-3" id="yglow-3"></div>
  {"".join(orb_nodes)}

  <!-- Floating STEM SVG Props -->
  <div class="stem-prop" id="prop-atom">
    <svg viewBox="0 0 140 140" width="140" height="140">
      <ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{sub}" stroke-width="5" opacity="0.9"/>
      <ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{accent}" stroke-width="5" opacity="0.85" transform="rotate(60 70 70)"/>
      <ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{g2}" stroke-width="5" opacity="0.85" transform="rotate(-60 70 70)"/>
      <circle cx="70" cy="70" r="12" fill="{accent}"/>
      <circle cx="126" cy="70" r="6" fill="#ffffff"/>
      <circle cx="42" cy="21" r="6" fill="{sub}"/>
    </svg>
  </div>

  <div class="stem-prop" id="prop-code">
    <svg viewBox="0 0 156 96" width="156" height="96">
      <rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="4"/>
      <text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{accent}">&lt;/&gt;</text>
    </svg>
  </div>

  <div class="stem-prop" id="prop-rocket">
    <svg viewBox="0 0 120 145" width="120" height="145">
      <path d="M60 12 C86 38, 92 78, 86 102 L34 102 C28 78, 34 38, 60 12 Z" fill="#f8fafc" stroke="{sub}" stroke-width="4"/>
      <circle cx="60" cy="58" r="14" fill="{sub}" stroke="#0f172a" stroke-width="4"/>
      <path d="M34 84 L12 110 L36 104 Z" fill="{accent}"/>
      <path d="M86 84 L108 110 L84 104 Z" fill="{accent}"/>
      <path d="M46 104 L60 136 L74 104 Z" fill="#f97316"/>
      <path d="M52 104 L60 124 L68 104 Z" fill="{accent}"/>
    </svg>
  </div>

  <div class="stem-prop" id="prop-mol">
    <svg viewBox="0 0 138 138" width="138" height="138">
      <line x1="69" y1="69" x2="28" y2="34" stroke="{sub}" stroke-width="5" opacity="0.85"/>
      <line x1="69" y1="69" x2="112" y2="42" stroke="{accent}" stroke-width="5" opacity="0.85"/>
      <line x1="69" y1="69" x2="69" y2="116" stroke="{g2}" stroke-width="5" opacity="0.85"/>
      <circle cx="69" cy="69" r="18" fill="{g1}" stroke="#f8fafc" stroke-width="3"/>
      <circle cx="28" cy="34" r="12" fill="{sub}"/>
      <circle cx="112" cy="42" r="13" fill="{accent}"/>
      <circle cx="69" cy="116" r="12" fill="{g2}"/>
    </svg>
  </div>

  <!-- Centered Glassmorphic macOS Stage Window -->
  <div class="stage-window">
    <div class="win-chrome">
      <span class="wdot r"></span><span class="wdot y"></span><span class="wdot g"></span>
      <span class="win-url">jovenesstem.com · clase completa 1080p</span>
      <span class="win-tag">{win_tag}</span>
      <div class="win-shimmer" id="win-shimmer"></div>
    </div>
    <div class="win-accent-bar"></div>
  </div>

  <!-- Monito 1: Profe STEM (Left) -->
  <div id="yt-profe">
    <svg viewBox="0 0 260 300" width="250" height="290">
      <path d="M55 295 C55 215, 205 215, 205 295 Z" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
      <path d="M105 225 L130 275 L155 225 Z" fill="#f8fafc"/>
      <g id="yp-arm">
        <path d="M58 232 C36 208, 32 170, 42 140" fill="none" stroke="#1e293b" stroke-width="26" stroke-linecap="round"/>
        <circle cx="42" cy="134" r="15" fill="#f5c6a5"/>
        <path d="M42 124 L42 104" stroke="#f5c6a5" stroke-width="8" stroke-linecap="round"/>
      </g>
      <circle cx="130" cy="140" r="64" fill="#f5c6a5"/>
      <path d="M68 128 C66 64, 194 64, 192 128 C178 96, 152 88, 130 92 C104 88, 82 100, 68 128 Z" fill="#0f172a"/>
      <path d="M64 142 C60 66, 200 66, 196 142" fill="none" stroke="{sub}" stroke-width="10"/>
      <rect x="52" y="124" width="18" height="38" rx="9" fill="{g3}"/>
      <rect x="190" y="124" width="18" height="38" rx="9" fill="{g3}"/>
      <circle cx="106" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <circle cx="154" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <line x1="124" y1="142" x2="136" y2="142" stroke="#0f172a" stroke-width="4"/>
      <g id="yp-eyes">
        <circle cx="106" cy="142" r="5" fill="#0f172a"/>
        <circle cx="154" cy="142" r="5" fill="#0f172a"/>
      </g>
      <path d="M112 168 Q130 184 148 168" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Monito 2: Bot Tutor IA (Right) -->
  <div id="yt-bot">
    <svg viewBox="0 0 240 280" width="230" height="270">
      <!-- Hover glow -->
      <ellipse cx="120" cy="256" rx="58" ry="12" fill="{sub}" opacity="0.28"/>
      <!-- Antenna -->
      <line x1="120" y1="36" x2="120" y2="70" stroke="{sub}" stroke-width="7" stroke-linecap="round"/>
      <circle id="yb-beacon" cx="120" cy="30" r="12" fill="{accent}"/>
      <!-- Body -->
      <rect x="66" y="176" width="108" height="72" rx="28" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
      <rect x="96" y="198" width="48" height="24" rx="8" fill="#0f172a" stroke="{accent}" stroke-width="2.5"/>
      <circle cx="110" cy="210" r="4" fill="{accent}"/>
      <circle cx="124" cy="210" r="4" fill="{sub}"/>
      <circle cx="138" cy="210" r="4" fill="#34d399"/>
      <!-- Left static arm -->
      <path d="M66 196 C44 204, 38 220, 48 232" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
      <!-- Right waving arm -->
      <g id="yb-arm">
        <path d="M178 194 C202 182, 212 154, 204 128" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
        <circle cx="203" cy="122" r="12" fill="{accent}"/>
      </g>
      <!-- Head -->
      <rect x="52" y="68" width="136" height="106" rx="34" fill="#f8fafc" stroke="{sub}" stroke-width="5"/>
      <!-- Ear pods -->
      <rect x="34" y="106" width="18" height="36" rx="9" fill="{g1}"/>
      <rect x="188" y="106" width="18" height="36" rx="9" fill="{g1}"/>
      <!-- Glowing visor -->
      <rect x="68" y="94" width="104" height="58" rx="18" fill="#0f172a"/>
      <g id="yb-eyes">
        <circle cx="96" cy="122" r="10" fill="{sub}"/>
        <circle cx="144" cy="122" r="10" fill="{sub}"/>
        <circle cx="99" cy="119" r="3" fill="#ffffff"/>
        <circle cx="147" cy="119" r="3" fill="#ffffff"/>
      </g>
      <path d="M104 140 Q120 150 136 140" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Centered 16-bar animated equalizer -->
  <div class="yt-wave">{"".join(wave_nodes)}</div>

  <!-- Footer visual-only -->
  <div class="footer-bar">
    <span class="footer-left">jovenesstem.com · creado por yepzhi.com</span>
    <span class="footer-right">Regístrate gratis · @jovenesstem</span>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});

  // Seamless 64px vertical grid drift
  tl.fromTo("#yt-grid", {{ y: 0 }}, {{ y: -64, duration: {dur:.2f}, ease: "none" }}, 0);

  // Breathing spotlights (exact return at t=30s)
  tl.to("#yglow-1", {{ x: 140, y: 70, scale: 1.12, duration: 15, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-1", {{ x: 0, y: 0, scale: 1, duration: 15, ease: "sine.inOut" }}, 15);
  tl.to("#yglow-2", {{ x: -130, y: -60, scale: 1.1, duration: 10, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-2", {{ x: 0, y: 0, scale: 1, duration: 10, ease: "sine.inOut" }}, 10);
  tl.to("#yglow-2", {{ x: -110, y: -40, scale: 1.08, duration: 5, ease: "sine.inOut" }}, 20);
  tl.to("#yglow-2", {{ x: 0, y: 0, scale: 1, duration: 5, ease: "sine.inOut" }}, 25);
  tl.to("#yglow-3", {{ x: 100, y: -80, duration: 15, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-3", {{ x: 0, y: 0, duration: 15, ease: "sine.inOut" }}, 15);

  // Ambient orbs
  {chr(10).join("  " + ln for ln in orb_tweens)}

  // Floating STEM props
  {chr(10).join("  " + ln for ln in prop_tweens)}

  // macOS chrome shimmer
  {chr(10).join("  " + ln for ln in shimmer_tweens)}

  // Equalizer waveform
  {chr(10).join("  " + ln for ln in wave_tweens)}

  // Profe STEM (left)
  {chr(10).join("  " + ln for ln in profe_tweens)}

  // Bot Tutor IA (right)
  {chr(10).join("  " + ln for ln in bot_tweens)}

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
