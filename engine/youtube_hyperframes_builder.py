#!/usr/bin/env python3
"""
HyperFrames v0.10.x Split-Screen YouTube Studio Loop Builder (v6) — 1920×1080
Diseño Split-Screen (cero "1080p" en pantalla):
  - Izquierda (x=64..884, y=205..710): Ventana glassmorphic "CONCEPTOS CLAVE"
    (FFmpeg superpone los 5 conceptos clave centrados en x=474, y=335..505)
  - Derecha (x=946..1856, y=205..710): Ventana glassmorphic "ESCENA VISUAL EN VIVO"
    (FFmpeg superpone ilustraciones vectoriales a todo color de Iconify sincronizadas
     con cada palabra que dice la narración, con flotación suave)
  - Puente luminoso central (x=884..946) + red de energía con pulsos viajeros entre
    Conceptos <-> Escena Visual <-> Profe STEM (izq.) <-> Bot Tutor IA (der.)
  - Ecualizador animado de 16 barras + orbe viajero
  - Pie visual: jovenesstem.com · creado por yepzhi.com (izq.) y Certifícate gratis · @jovenesstem (der.)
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
    win_tag = html.escape((theme or {}).get("tag", "MINDSET STEM"))

    # Ambient orbs (3 × 10s = 30s exact loop)
    orb_defs = [
        (52, 130, 9, accent, 0.42, 16, -24),
        (1865, 135, 10, sub, 0.45, -18, -22),
        (915, 168, 7, "#ffffff", 0.32, 0, -18),
        (915, 742, 8, accent, 0.38, 12, -16),
        (330, 748, 8, sub, 0.36, 16, -18),
        (1580, 748, 9, g2, 0.38, -16, -18),
    ]
    orb_nodes = []
    orb_tweens = []
    for oi, (ox, oy, orad, ocol, oop, dx, dy) in enumerate(orb_defs):
        orb_nodes.append(
            f'<div class="orb" id="yorb-{oi}" style="left:{ox}px;top:{oy}px;width:{orad*2}px;height:{orad*2}px;background:{ocol};opacity:{oop};"></div>'
        )
        for cyc in range(3):
            t0 = cyc * 10.0
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: {dx}, y: {dy}, scale: 1.25, duration: 5, ease: "sine.inOut" }}, {t0:.2f});')
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: 0, y: 0, scale: 1, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});')

    # Traveling energy packets connecting Left Concepts <-> Right Visuals <-> Monitos
    packet_specs = [
        ("pkt-0", 884, 420, 946, 420, accent, 1.5, 0.0),   # Bridge Left -> Right
        ("pkt-1", 946, 495, 884, 495, sub, 1.5, 0.75),     # Bridge Right -> Left
        ("pkt-2", 185, 748, 360, 710, accent, 2.5, 0.0),   # Profe -> Left Window
        ("pkt-3", 1735, 748, 1560, 710, sub, 2.5, 0.5),    # Bot -> Right Window
        ("pkt-4", 295, 970, 1625, 970, accent, 5.0, 0.0),  # Profe -> Bot energy orb
        ("pkt-5", 1625, 970, 295, 970, sub, 5.0, 2.5),     # Bot -> Profe energy orb
    ]
    packet_nodes = []
    packet_tweens = []
    for pid, x1, y1, x2, y2, pcol, phalf, pdelay in packet_specs:
        packet_nodes.append(
            f'<circle id="{pid}" cx="{x1}" cy="{y1}" r="8" fill="{pcol}" stroke="#ffffff" stroke-width="2" opacity="0.95"/>'
        )
        cycle_len = phalf * 2
        n_cycles = int(round(dur / cycle_len))
        for ci in range(n_cycles):
            t0 = (ci * cycle_len + pdelay) % dur
            if t0 + phalf <= dur:
                packet_tweens.append(
                    f'tl.fromTo("#{pid}", {{ attr: {{ cx: {x1}, cy: {y1} }}, opacity: 0.95 }}, '
                    f'{{ attr: {{ cx: {x2}, cy: {y2} }}, opacity: 1, duration: {phalf:.2f}, ease: "sine.inOut" }}, {t0:.2f});'
                )
            if t0 + cycle_len <= dur:
                packet_tweens.append(
                    f'tl.fromTo("#{pid}", {{ attr: {{ cx: {x2}, cy: {y2} }}, opacity: 0.9 }}, '
                    f'{{ attr: {{ cx: {x1}, cy: {y1} }}, opacity: 0.95, duration: {phalf:.2f}, ease: "sine.inOut" }}, {t0 + phalf:.2f});'
                )

    # 16-bar equalizer waveform
    periods = [0.5, 0.6, 0.75, 1.0]
    wave_nodes = []
    wave_tweens = []
    for wi in range(16):
        wave_nodes.append(f'<span class="ywbar" id="yw-{wi}"></span>')
        p = periods[wi % len(periods)]
        n_steps = int(round(dur / p))
        for st_i in range(n_steps):
            t0 = st_i * p
            h_sc = 0.35 if st_i == n_steps - 1 else 0.28 + ((wi * 5 + st_i * 7) % 10) * 0.08
            wave_tweens.append(f'tl.to("#yw-{wi}", {{ scaleY: {h_sc:.2f}, duration: {p:.2f}, ease: "sine.inOut" }}, {t0:.2f});')

    # Profe STEM (left)
    profe_tweens = []
    for ci in range(12):
        t0 = ci * 2.5
        tilt = -3.5 if ci % 2 == 0 else 3.5
        profe_tweens.append(f'tl.to("#yt-profe", {{ y: -14, rotation: {tilt}, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});')
        profe_tweens.append(f'tl.to("#yt-profe", {{ y: 0, rotation: 0, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});')
    for wi in range(20):
        t0 = wi * 1.5
        profe_tweens.append(f'tl.to("#yp-arm", {{ rotation: -24, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        profe_tweens.append(f'tl.to("#yp-arm", {{ rotation: 6, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')
    for bi in range(6):
        bt = bi * 5.0 + 2.2
        profe_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 0.08, duration: 0.07 }}, {bt:.2f});')
        profe_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 1, duration: 0.09 }}, {bt + 0.07:.2f});')

    # Bot Tutor IA (right)
    bot_tweens = []
    for ci in range(15):
        t0 = ci * 2.0
        tilt = 4 if ci % 2 == 0 else -4
        bot_tweens.append(f'tl.to("#yt-bot", {{ y: -18, rotation: {tilt}, duration: 1.0, ease: "sine.inOut" }}, {t0:.2f});')
        bot_tweens.append(f'tl.to("#yt-bot", {{ y: 0, rotation: 0, duration: 1.0, ease: "sine.inOut" }}, {t0 + 1.0:.2f});')
        bot_tweens.append(f'tl.to("#yb-arm", {{ rotation: 22, duration: 1.0, ease: "sine.inOut" }}, {t0:.2f});')
        bot_tweens.append(f'tl.to("#yb-arm", {{ rotation: -6, duration: 1.0, ease: "sine.inOut" }}, {t0 + 1.0:.2f});')
    for ai in range(20):
        t0 = ai * 1.5
        bot_tweens.append(f'tl.to("#yb-beacon", {{ scale: 1.38, opacity: 1, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        bot_tweens.append(f'tl.to("#yb-beacon", {{ scale: 0.9, opacity: 0.55, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')
    for bi in range(6):
        bt = bi * 5.0 + 3.4
        bot_tweens.append(f'tl.to("#yb-eyes", {{ scaleY: 0.1, duration: 0.07 }}, {bt:.2f});')
        bot_tweens.append(f'tl.to("#yb-eyes", {{ scaleY: 1, duration: 0.09 }}, {bt + 0.07:.2f});')

    # Shimmer sweeps on both windows
    shimmer_tweens = []
    for cyc in range(6):
        t0 = cyc * 5.0
        shimmer_tweens.append(f'tl.fromTo("#shimmer-l", {{ x: -320 }}, {{ x: 900, duration: 2.2, ease: "power1.inOut" }}, {t0:.2f});')
        shimmer_tweens.append(f'tl.fromTo("#shimmer-r", {{ x: -320 }}, {{ x: 980, duration: 2.2, ease: "power1.inOut" }}, {t0 + 2.5:.2f});')

    # Live pulsing dot on Right Visual window (15 × 2s = 30s)
    pulse_tweens = []
    for pi in range(15):
        t0 = pi * 2.0
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.45, opacity: 0.55, duration: 1.0, ease: "sine.inOut" }}, {t0:.2f});')
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.0, opacity: 1.0, duration: 1.0, ease: "sine.inOut" }}, {t0 + 1.0:.2f});')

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
    opacity: 0.42; pointer-events: none;
  }}
  .glow-1 {{ width: 760px; height: 760px; left: -120px; top: -60px; background: {g1}; }}
  .glow-2 {{ width: 780px; height: 780px; right: -120px; top: 140px; background: {g2}; }}
  .glow-3 {{ width: 680px; height: 680px; left: 600px; bottom: -180px; background: {g3}; opacity: 0.32; }}
  .orb {{
    position: absolute; border-radius: 9999px; pointer-events: none; z-index: 3;
    box-shadow: 0 0 24px rgba(255,255,255,0.28);
  }}

  #net-canvas {{
    position: absolute; inset: 0; width: 1920px; height: 1080px;
    z-index: 6; pointer-events: none;
  }}

  /* Split-screen glassmorphic windows */
  .win {{
    position: absolute; top: 205px; height: 505px;
    border-radius: 26px; overflow: hidden; z-index: 8;
    background: rgba(15, 23, 42, 0.82);
    border: 2px solid {border};
    box-shadow: 0 34px 86px rgba(0,0,0,0.58), inset 0 1px 0 rgba(255,255,255,0.16);
  }}
  .win-left {{ left: 64px; width: 820px; }}
  .win-right {{ left: 946px; width: 910px; border-color: rgba(250,204,21,0.45); }}

  .win-chrome {{
    position: relative; height: 54px; padding: 0 22px;
    background: rgba(30, 41, 59, 0.94);
    border-bottom: 1px solid rgba(148,163,184,0.22);
    display: flex; align-items: center; gap: 11px;
    overflow: hidden;
  }}
  .wdot {{ width: 14px; height: 14px; border-radius: 50%; }}
  .wdot.r {{ background: #ef4444; }} .wdot.y {{ background: #facc15; }} .wdot.g {{ background: #22c55e; }}
  .win-url {{
    margin-left: 12px; padding: 6px 15px; border-radius: 9px;
    background: rgba(15,23,42,0.88); color: {sub};
    font-family: monospace; font-size: 17px; font-weight: 700;
    border: 1px solid rgba(148,163,184,0.22);
  }}
  .win-tag {{
    margin-left: auto; font-size: 16px; font-weight: 800; letter-spacing: 0.08em;
    color: {accent};
  }}
  .live-badge {{
    display: inline-flex; align-items: center; gap: 9px;
    padding: 5px 14px; border-radius: 999px;
    background: rgba(239,68,68,0.16); border: 1px solid rgba(239,68,68,0.45);
    color: #fecaca; font-size: 15px; font-weight: 800; letter-spacing: 0.08em;
  }}
  #live-dot {{
    width: 10px; height: 10px; border-radius: 999px; background: #ef4444; display: inline-block;
  }}
  .win-shimmer {{
    position: absolute; top: 0; left: 0; width: 280px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.16), transparent);
    pointer-events: none;
  }}
  .win-accent-bar {{
    height: 4px; width: 100%;
    background: linear-gradient(90deg, {g1}, {sub}, {accent});
  }}
  .win-accent-bar.gold {{
    background: linear-gradient(90deg, {accent}, {sub}, {g2});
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

  /* Centered 16-bar equalizer */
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

  <!-- Interconnecting Energy Lines + Traveling Packets -->
  <svg id="net-canvas" viewBox="0 0 1920 1080">
    <g fill="none" stroke-linecap="round" opacity="0.55">
      <line x1="884" y1="420" x2="946" y2="420" stroke="{accent}" stroke-width="4" stroke-dasharray="8 6"/>
      <line x1="884" y1="495" x2="946" y2="495" stroke="{sub}" stroke-width="4" stroke-dasharray="8 6"/>
      <path d="M185 748 Q265 725 360 710" stroke="{accent}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <path d="M1735 748 Q1655 725 1560 710" stroke="{sub}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <line x1="295" y1="970" x2="1625" y2="970" stroke="{sub}" stroke-width="3" stroke-dasharray="12 10" opacity="0.45"/>
    </g>
    {"".join(packet_nodes)}
  </svg>

  <!-- LEFT WINDOW: Conceptos Clave -->
  <div class="win win-left">
    <div class="win-chrome">
      <span class="wdot r"></span><span class="wdot y"></span><span class="wdot g"></span>
      <span class="win-url">CONCEPTOS CLAVE</span>
      <span class="win-tag">jovenesstem.com</span>
      <div class="win-shimmer" id="shimmer-l"></div>
    </div>
    <div class="win-accent-bar"></div>
  </div>

  <!-- RIGHT WINDOW: Escena Visual En Vivo (FFmpeg overlays synced Iconify vector cards here) -->
  <div class="win win-right">
    <div class="win-chrome">
      <span class="live-badge"><span id="live-dot"></span>EN VIVO · VISUAL</span>
      <span class="win-tag">{win_tag}</span>
      <div class="win-shimmer" id="shimmer-r"></div>
    </div>
    <div class="win-accent-bar gold"></div>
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
      <ellipse cx="120" cy="256" rx="58" ry="12" fill="{sub}" opacity="0.28"/>
      <line x1="120" y1="36" x2="120" y2="70" stroke="{sub}" stroke-width="7" stroke-linecap="round"/>
      <circle id="yb-beacon" cx="120" cy="30" r="12" fill="{accent}"/>
      <rect x="66" y="176" width="108" height="72" rx="28" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
      <rect x="96" y="198" width="48" height="24" rx="8" fill="#0f172a" stroke="{accent}" stroke-width="2.5"/>
      <circle cx="110" cy="210" r="4" fill="{accent}"/>
      <circle cx="124" cy="210" r="4" fill="{sub}"/>
      <circle cx="138" cy="210" r="4" fill="#34d399"/>
      <path d="M66 196 C44 204, 38 220, 48 232" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
      <g id="yb-arm">
        <path d="M178 194 C202 182, 212 154, 204 128" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
        <circle cx="203" cy="122" r="12" fill="{accent}"/>
      </g>
      <rect x="52" y="68" width="136" height="106" rx="34" fill="#f8fafc" stroke="{sub}" stroke-width="5"/>
      <rect x="34" y="106" width="18" height="36" rx="9" fill="{g1}"/>
      <rect x="188" y="106" width="18" height="36" rx="9" fill="{g1}"/>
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

  <!-- Centered 16-bar equalizer -->
  <div class="yt-wave">{"".join(wave_nodes)}</div>

  <!-- Footer visual-only -->
  <div class="footer-bar">
    <span class="footer-left">jovenesstem.com · creado por yepzhi.com</span>
    <span class="footer-right">Certifícate gratis · @jovenesstem</span>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});

  tl.fromTo("#yt-grid", {{ y: 0 }}, {{ y: -64, duration: {dur:.2f}, ease: "none" }}, 0);

  tl.to("#yglow-1", {{ x: 140, y: 70, scale: 1.12, duration: 15, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-1", {{ x: 0, y: 0, scale: 1, duration: 15, ease: "sine.inOut" }}, 15);
  tl.to("#yglow-2", {{ x: -130, y: -60, scale: 1.1, duration: 10, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-2", {{ x: 0, y: 0, scale: 1, duration: 10, ease: "sine.inOut" }}, 10);
  tl.to("#yglow-2", {{ x: -110, y: -40, scale: 1.08, duration: 5, ease: "sine.inOut" }}, 20);
  tl.to("#yglow-2", {{ x: 0, y: 0, scale: 1, duration: 5, ease: "sine.inOut" }}, 25);
  tl.to("#yglow-3", {{ x: 100, y: -80, duration: 15, ease: "sine.inOut" }}, 0);
  tl.to("#yglow-3", {{ x: 0, y: 0, duration: 15, ease: "sine.inOut" }}, 15);

  {chr(10).join("  " + ln for ln in orb_tweens)}
  {chr(10).join("  " + ln for ln in packet_tweens)}
  {chr(10).join("  " + ln for ln in shimmer_tweens)}
  {chr(10).join("  " + ln for ln in pulse_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}
  {chr(10).join("  " + ln for ln in profe_tweens)}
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
