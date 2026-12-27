#!/usr/bin/env python3
"""
HyperFrames v0.10.x Split-Screen YouTube Studio Loop Builder (v8 · 60fps) — 1920×1080
Loop perfecto de 15s (900 cuadros @ 60fps):
  - Split-screen elevado (top: 146px, height: 440px -> bottom 586px) para dar espacio
    generoso a subtítulos 84px (+33%) en 2 líneas balanceadas abajo (centro 1,280px libre)
  - Izquierda (x=64..884): Ventana "CONCEPTOS CLAVE"
  - Derecha (x=946..1856): Ventana "EN VIVO · VISUAL" (Guion Gráfico / ilustraciones únicas)
  - 4 monitos SVG expresivos en los extremos exteriores (sin estorbar los subtítulos):
      1. Profe STEM (izq. exterior, saluda, parpadea, sonríe/habla + burbuja 💡)
      2. Alumna STEM (izq. interior, asiente, guiña, cara O de asombro + chispa ✨)
      3. Mini Dron Buddy (der. interior, flota, guiña, antena girando + chispa ⚡)
      4. Bot Tutor IA (der. exterior, saluda, visor alterna puntos ↔ ^ ^ + antena)
  - Sin etiqueta "CONCEPTO EN VOZ" ni "1080p"
  - Pie visual: jovenesstem.com · creado por yepzhi.com (izq.) y Certifícate gratis · @jovenesstem (der.)
"""
import html
import shutil
from pathlib import Path


def build_youtube_studio_project(
    project_dir: Path,
    pal: dict,
    theme: dict | None = None,
    loop_dur: float = 15.0,
) -> Path:
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    dur = float(loop_dur)  # 15.0s exact seamless cycle (900 frames @ 60fps)
    sub = pal.get("sub", "#38bdf8")
    accent = pal.get("accent", "#facc15")
    g1 = pal.get("g1", "#2563eb")
    g2 = pal.get("g2", "#7c3aed")
    g3 = pal.get("g3", "#0ea5e9")
    border = pal.get("border", "rgba(56,189,248,0.45)")
    win_tag = html.escape((theme or {}).get("tag", "MINDSET STEM"))

    # Ambient orbs (3 × 5s = 15s exact)
    orb_defs = [
        (42, 118, 8, accent, 0.44, 14, -18),
        (1868, 122, 9, sub, 0.46, -14, -18),
        (915, 148, 7, "#ffffff", 0.34, 0, -14),
        (915, 672, 8, accent, 0.38, 10, -12),
        (450, 684, 7, sub, 0.34, 14, -14),
        (1460, 684, 8, g2, 0.36, -14, -14),
    ]
    orb_nodes, orb_tweens = [], []
    for oi, (ox, oy, orad, ocol, oop, dx, dy) in enumerate(orb_defs):
        orb_nodes.append(
            f'<div class="orb" id="yorb-{oi}" style="left:{ox}px;top:{oy}px;width:{orad*2}px;height:{orad*2}px;background:{ocol};opacity:{oop};"></div>'
        )
        for cyc in range(3):
            t0 = cyc * 5.0
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: {dx}, y: {dy}, scale: 1.25, duration: 2.5, ease: "sine.inOut" }}, {t0:.2f});')
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: 0, y: 0, scale: 1, duration: 2.5, ease: "sine.inOut" }}, {t0 + 2.5:.2f});')

    # Energy bridge packets (periods divide 15s: 1.5, 2.5, 5.0)
    packet_specs = [
        ("pkt-0", 884, 335, 946, 335, accent, 1.5, 0.0),
        ("pkt-1", 946, 395, 884, 395, sub, 1.5, 0.75),
        ("pkt-2", 150, 720, 300, 586, accent, 2.5, 0.0),
        ("pkt-3", 1770, 720, 1620, 586, sub, 2.5, 0.5),
        ("pkt-4", 320, 968, 1600, 968, accent, 2.5, 0.0),
        ("pkt-5", 1600, 968, 320, 968, sub, 2.5, 1.25),
    ]
    packet_nodes, packet_tweens = [], []
    for pid, x1, y1, x2, y2, pcol, phalf, pdelay in packet_specs:
        packet_nodes.append(
            f'<circle id="{pid}" cx="{x1}" cy="{y1}" r="7" fill="{pcol}" stroke="#ffffff" stroke-width="2" opacity="0.95"/>'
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

    # 16-bar equalizer (periods dividing 15s: 0.5, 0.75, 1.0, 1.5)
    periods = [0.5, 0.75, 1.0, 1.5]
    wave_nodes, wave_tweens = [], []
    for wi in range(16):
        wave_nodes.append(f'<span class="ywbar" id="yw-{wi}"></span>')
        p = periods[wi % len(periods)]
        n_steps = int(round(dur / p))
        for st_i in range(n_steps):
            t0 = st_i * p
            h_sc = 0.35 if st_i == n_steps - 1 else 0.28 + ((wi * 5 + st_i * 7) % 10) * 0.08
            wave_tweens.append(f'tl.to("#yw-{wi}", {{ scaleY: {h_sc:.2f}, duration: {p:.2f}, ease: "sine.inOut" }}, {t0:.2f});')

    # Monito 1: Profe STEM (wave + float + talking/smile face switch + 💡 bubble)
    m_tweens = []
    for ci in range(6):  # 6 × 2.5s = 15s
        t0 = ci * 2.5
        tilt = -4 if ci % 2 == 0 else 4
        m_tweens.append(f'tl.to("#yt-profe", {{ y: -12, rotation: {tilt}, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-profe", {{ y: 0, rotation: 0, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});')
    for wi in range(10):  # 10 × 1.5s = 15s
        t0 = wi * 1.5
        m_tweens.append(f'tl.to("#yp-arm", {{ rotation: -26, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yp-arm", {{ rotation: 6, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')
    # Alternating smile <-> wow/talk mouth on Profe STEM (3 × 5s = 15s)
    for fi in range(3):
        t0 = fi * 5.0
        m_tweens.append(f'tl.set("#yp-mouth-smile", {{ opacity: 0 }}, {t0 + 1.8:.2f});')
        m_tweens.append(f'tl.set("#yp-mouth-wow", {{ opacity: 1 }}, {t0 + 1.8:.2f});')
        m_tweens.append(f'tl.to("#yp-eyes", {{ y: -3, duration: 0.25 }}, {t0 + 1.8:.2f});')
        m_tweens.append(f'tl.set("#yp-mouth-smile", {{ opacity: 1 }}, {t0 + 3.4:.2f});')
        m_tweens.append(f'tl.set("#yp-mouth-wow", {{ opacity: 0 }}, {t0 + 3.4:.2f});')
        m_tweens.append(f'tl.to("#yp-eyes", {{ y: 0, duration: 0.25 }}, {t0 + 3.4:.2f});')
    for bt in [2.1, 7.1, 12.1]:
        m_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 0.08, duration: 0.06 }}, {bt:.2f});')
        m_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 1, duration: 0.08 }}, {bt + 0.06:.2f});')

    # Monito 2: Alumna STEM (nod + ponytail bob + wink + smile/O face)
    for ci in range(5):  # 5 × 3.0s = 15s
        t0 = ci * 3.0
        tilt = 4.5 if ci % 2 == 0 else -4.5
        m_tweens.append(f'tl.to("#yt-alumna", {{ y: -15, rotation: {tilt}, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-alumna", {{ y: 0, rotation: 0, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
        m_tweens.append(f'tl.to("#ya-arm", {{ rotation: 22, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#ya-arm", {{ rotation: -6, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
    for fi in range(3):
        t0 = fi * 5.0
        m_tweens.append(f'tl.set("#ya-smile", {{ opacity: 0 }}, {t0 + 2.6:.2f});')
        m_tweens.append(f'tl.set("#ya-ooh", {{ opacity: 1 }}, {t0 + 2.6:.2f});')
        m_tweens.append(f'tl.set("#ya-smile", {{ opacity: 1 }}, {t0 + 4.1:.2f});')
        m_tweens.append(f'tl.set("#ya-ooh", {{ opacity: 0 }}, {t0 + 4.1:.2f});')
    for bt in [1.4, 6.4, 11.4]:
        m_tweens.append(f'tl.to("#ya-eye-l", {{ scaleY: 0.1, duration: 0.08 }}, {bt:.2f});')
        m_tweens.append(f'tl.to("#ya-eye-l", {{ scaleY: 1, duration: 0.1 }}, {bt + 0.18:.2f});')

    # Monito 3: Mini Dron Buddy (bounce + happy/wink visor)
    for ci in range(6):  # 6 × 2.5s = 15s
        t0 = ci * 2.5
        m_tweens.append(f'tl.to("#yt-drone", {{ y: -22, rotation: -6, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-drone", {{ y: 0, rotation: 6, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});')
    m_tweens.append(f'tl.fromTo("#yd-prop", {{ scaleX: 1, svgOrigin: "90 22" }}, {{ scaleX: 0.25, svgOrigin: "90 22", duration: 0.25, repeat: 59, yoyo: true, ease: "none" }}, 0);')
    for fi in range(3):
        t0 = fi * 5.0
        m_tweens.append(f'tl.set("#yd-eyes-dot", {{ opacity: 0 }}, {t0 + 1.0:.2f});')
        m_tweens.append(f'tl.set("#yd-eyes-happy", {{ opacity: 1 }}, {t0 + 1.0:.2f});')
        m_tweens.append(f'tl.set("#yd-eyes-dot", {{ opacity: 1 }}, {t0 + 2.6:.2f});')
        m_tweens.append(f'tl.set("#yd-eyes-happy", {{ opacity: 0 }}, {t0 + 2.6:.2f});')

    # Monito 4: Bot Tutor IA (hover + wave + beacon + dots <-> ^ ^ eyes)
    for ci in range(5):  # 5 × 3.0s = 15s
        t0 = ci * 3.0
        tilt = 4 if ci % 2 == 0 else -4
        m_tweens.append(f'tl.to("#yt-bot", {{ y: -16, rotation: {tilt}, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-bot", {{ y: 0, rotation: 0, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
        m_tweens.append(f'tl.to("#yb-arm", {{ rotation: 24, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yb-arm", {{ rotation: -6, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
    for ai in range(10):  # 10 × 1.5s = 15s
        t0 = ai * 1.5
        m_tweens.append(f'tl.to("#yb-beacon", {{ scale: 1.4, opacity: 1, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yb-beacon", {{ scale: 0.9, opacity: 0.55, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')
    for fi in range(3):
        t0 = fi * 5.0
        m_tweens.append(f'tl.set("#yb-eyes-dot", {{ opacity: 0 }}, {t0 + 2.2:.2f});')
        m_tweens.append(f'tl.set("#yb-eyes-happy", {{ opacity: 1 }}, {t0 + 2.2:.2f});')
        m_tweens.append(f'tl.set("#yb-eyes-dot", {{ opacity: 1 }}, {t0 + 4.0:.2f});')
        m_tweens.append(f'tl.set("#yb-eyes-happy", {{ opacity: 0 }}, {t0 + 4.0:.2f});')

    # Alternating reaction bubbles above the 4 monitos (3 × 5s = 15s)
    bubbles_tweens = []
    for cyc in range(3):
        t0 = cyc * 5.0
        bubbles_tweens.append(f'tl.fromTo("#b-profe", {{ opacity: 0, scale: 0.4, y: 8 }}, {{ opacity: 1, scale: 1, y: -8, duration: 0.45, ease: "back.out(1.9)" }}, {t0 + 0.2:.2f});')
        bubbles_tweens.append(f'tl.to("#b-profe", {{ opacity: 0, scale: 0.6, duration: 0.35 }}, {t0 + 1.6:.2f});')
        bubbles_tweens.append(f'tl.fromTo("#b-alumna", {{ opacity: 0, scale: 0.4, y: 8 }}, {{ opacity: 1, scale: 1, y: -8, duration: 0.45, ease: "back.out(1.9)" }}, {t0 + 1.8:.2f});')
        bubbles_tweens.append(f'tl.to("#b-alumna", {{ opacity: 0, scale: 0.6, duration: 0.35 }}, {t0 + 3.0:.2f});')
        bubbles_tweens.append(f'tl.fromTo("#b-drone", {{ opacity: 0, scale: 0.4, y: 8 }}, {{ opacity: 1, scale: 1, y: -8, duration: 0.45, ease: "back.out(1.9)" }}, {t0 + 2.8:.2f});')
        bubbles_tweens.append(f'tl.to("#b-drone", {{ opacity: 0, scale: 0.6, duration: 0.35 }}, {t0 + 4.0:.2f});')
        bubbles_tweens.append(f'tl.fromTo("#b-bot", {{ opacity: 0, scale: 0.4, y: 8 }}, {{ opacity: 1, scale: 1, y: -8, duration: 0.45, ease: "back.out(1.9)" }}, {t0 + 3.6:.2f});')
        bubbles_tweens.append(f'tl.to("#b-bot", {{ opacity: 0, scale: 0.6, duration: 0.35 }}, {t0 + 4.7:.2f});')

    # Shimmer sweeps (3 × 5s = 15s)
    shimmer_tweens = []
    for cyc in range(3):
        t0 = cyc * 5.0
        shimmer_tweens.append(f'tl.fromTo("#shimmer-l", {{ x: -320 }}, {{ x: 900, duration: 2.2, ease: "power1.inOut" }}, {t0:.2f});')
        shimmer_tweens.append(f'tl.fromTo("#shimmer-r", {{ x: -320 }}, {{ x: 980, duration: 2.2, ease: "power1.inOut" }}, {t0 + 2.5:.2f});')

    pulse_tweens = []
    for pi in range(10):
        t0 = pi * 1.5
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.45, opacity: 0.55, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.0, opacity: 1.0, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')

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
  #net-canvas {{ position: absolute; inset: 0; width: 1920px; height: 1080px; z-index: 6; pointer-events: none; }}

  /* Split-screen windows (lifted to y=146..586 to leave generous room for 84px 2-line captions) */
  .win {{
    position: absolute; top: 146px; height: 440px;
    border-radius: 26px; overflow: hidden; z-index: 8;
    background: rgba(15, 23, 42, 0.84);
    border: 2px solid {border};
    box-shadow: 0 32px 82px rgba(0,0,0,0.58), inset 0 1px 0 rgba(255,255,255,0.16);
  }}
  .win-left {{ left: 64px; width: 820px; }}
  .win-right {{ left: 946px; width: 910px; border-color: rgba(250,204,21,0.45); }}
  .win-chrome {{
    position: relative; height: 54px; padding: 0 22px;
    background: rgba(30, 41, 59, 0.94);
    border-bottom: 1px solid rgba(148,163,184,0.22);
    display: flex; align-items: center; gap: 11px; overflow: hidden;
  }}
  .wdot {{ width: 14px; height: 14px; border-radius: 50%; }}
  .wdot.r {{ background: #ef4444; }} .wdot.y {{ background: #facc15; }} .wdot.g {{ background: #22c55e; }}
  .win-url {{
    margin-left: 12px; padding: 6px 15px; border-radius: 9px;
    background: rgba(15,23,42,0.88); color: {sub};
    font-family: monospace; font-size: 17px; font-weight: 700;
    border: 1px solid rgba(148,163,184,0.22);
  }}
  .win-tag {{ margin-left: auto; font-size: 16px; font-weight: 800; letter-spacing: 0.08em; color: {accent}; }}
  .live-badge {{
    display: inline-flex; align-items: center; gap: 9px;
    padding: 5px 14px; border-radius: 999px;
    background: rgba(239,68,68,0.16); border: 1px solid rgba(239,68,68,0.45);
    color: #fecaca; font-size: 15px; font-weight: 800; letter-spacing: 0.08em;
  }}
  #live-dot {{ width: 10px; height: 10px; border-radius: 999px; background: #ef4444; display: inline-block; }}
  .win-shimmer {{
    position: absolute; top: 0; left: 0; width: 280px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.16), transparent); pointer-events: none;
  }}
  .win-accent-bar {{ height: 4px; width: 100%; background: linear-gradient(90deg, {g1}, {sub}, {accent}); }}
  .win-accent-bar.gold {{ background: linear-gradient(90deg, {accent}, {sub}, {g2}); }}

  /* 4 Expressive Interacting SVG Monitos tucked to outer sides (center x=320..1600 wide open for 84px captions) */
  #yt-profe {{ position: absolute; left: 10px; bottom: 68px; width: 158px; height: 184px; z-index: 12; pointer-events: none; transform-origin: 79px 158px; }}
  #yp-arm {{ transform-origin: 58px 232px; }}
  #yp-eyes {{ transform-origin: 130px 142px; }}

  #yt-alumna {{ position: absolute; left: 164px; bottom: 68px; width: 144px; height: 174px; z-index: 12; pointer-events: none; transform-origin: 72px 152px; }}
  #ya-arm {{ transform-origin: 182px 218px; }}

  #yt-drone {{ position: absolute; right: 164px; bottom: 80px; width: 138px; height: 162px; z-index: 12; pointer-events: none; transform-origin: 69px 88px; }}

  #yt-bot {{ position: absolute; right: 10px; bottom: 68px; width: 156px; height: 184px; z-index: 12; pointer-events: none; transform-origin: 78px 152px; }}
  #yb-arm {{ transform-origin: 184px 190px; }}
  #yb-beacon {{ transform-origin: 120px 30px; }}

  /* Reaction bubbles */
  .bubble {{
    position: absolute; z-index: 14; pointer-events: none; opacity: 0;
    padding: 5px 11px; border-radius: 999px; font-size: 16px; font-weight: 900;
    box-shadow: 0 10px 22px rgba(0,0,0,0.45);
  }}
  #b-profe {{ left: 96px; bottom: 244px; background: {accent}; color: #090d16; }}
  #b-alumna {{ left: 206px; bottom: 234px; background: #f472b6; color: #090d16; }}
  #b-drone {{ right: 206px; bottom: 230px; background: {sub}; color: #090d16; }}
  #b-bot {{ right: 96px; bottom: 244px; background: #34d399; color: #090d16; }}

  /* Centered 16-bar equalizer */
  .yt-wave {{
    position: absolute; left: 50%; transform: translateX(-50%); bottom: 84px;
    height: 44px; display: flex; align-items: flex-end; gap: 11px; z-index: 11;
  }}
  .ywbar {{
    width: 11px; height: 44px; border-radius: 999px;
    background: linear-gradient(180deg, {accent}, {sub});
    transform-origin: center bottom; transform: scaleY(0.35);
  }}

  /* Visual-only footer */
  .footer-bar {{
    position: absolute; left: 96px; right: 96px; bottom: 30px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 24px; font-weight: 700; letter-spacing: 0.03em; z-index: 15;
  }}
  .footer-left {{ color: #cbd5e1; }}
  .footer-right {{ color: {sub}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080">
  <div id="yt-grid"></div>
  <div class="glow glow-1"></div>
  <div class="glow glow-2"></div>
  <div class="glow glow-3"></div>
  {"".join(orb_nodes)}

  <!-- Energy bridge lines + packets -->
  <svg id="net-canvas" viewBox="0 0 1920 1080">
    <g fill="none" stroke-linecap="round" opacity="0.55">
      <line x1="884" y1="335" x2="946" y2="335" stroke="{accent}" stroke-width="4" stroke-dasharray="8 6"/>
      <line x1="884" y1="395" x2="946" y2="395" stroke="{sub}" stroke-width="4" stroke-dasharray="8 6"/>
      <path d="M150 720 Q215 650 300 586" stroke="{accent}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <path d="M1770 720 Q1705 650 1620 586" stroke="{sub}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <line x1="320" y1="968" x2="1600" y2="968" stroke="{sub}" stroke-width="3" stroke-dasharray="12 10" opacity="0.45"/>
    </g>
    {"".join(packet_nodes)}
  </svg>

  <!-- LEFT: Conceptos Clave -->
  <div class="win win-left">
    <div class="win-chrome">
      <span class="wdot r"></span><span class="wdot y"></span><span class="wdot g"></span>
      <span class="win-url">CONCEPTOS CLAVE</span>
      <span class="win-tag">jovenesstem.com</span>
      <div class="win-shimmer" id="shimmer-l"></div>
    </div>
    <div class="win-accent-bar"></div>
  </div>

  <!-- RIGHT: Mapas Visuales Interactivos (sin "CONCEPTO EN VOZ") -->
  <div class="win win-right">
    <div class="win-chrome">
      <span class="live-badge"><span id="live-dot"></span>EN VIVO · VISUAL</span>
      <span class="win-tag">{win_tag}</span>
      <div class="win-shimmer" id="shimmer-r"></div>
    </div>
    <div class="win-accent-bar gold"></div>
  </div>

  <!-- Reaction Bubbles -->
  <div class="bubble" id="b-profe">&#x1F4A1; ¡Clave!</div>
  <div class="bubble" id="b-alumna">&#x2728; ¡Wow!</div>
  <div class="bubble" id="b-drone">&#x26A1; Data</div>
  <div class="bubble" id="b-bot">IA ✓</div>

  <!-- MONITO 1: Profe STEM -->
  <div id="yt-profe">
    <svg viewBox="0 0 260 300" width="158" height="184">
      <path d="M55 295 C55 215, 205 215, 205 295 Z" fill="#1e293b" stroke="{sub}" stroke-width="4"/>
      <path d="M105 225 L130 275 L155 225 Z" fill="#f8fafc"/>
      <g id="yp-arm">
        <path d="M58 232 C36 208, 32 170, 42 140" fill="none" stroke="#1e293b" stroke-width="26" stroke-linecap="round"/>
        <circle cx="42" cy="134" r="15" fill="#f5c6a5"/>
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
      <path id="yp-mouth-smile" d="M112 168 Q130 184 148 168" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
      <ellipse id="yp-mouth-wow" cx="130" cy="174" rx="10" ry="12" fill="#0f172a" opacity="0"/>
    </svg>
  </div>

  <!-- MONITO 2: Alumna STEM -->
  <div id="yt-alumna">
    <svg viewBox="0 0 240 290" width="144" height="174">
      <circle cx="192" cy="118" r="24" fill="#312e81"/>
      <path d="M56 285 C56 208, 184 208, 184 285 Z" fill="#6366f1" stroke="#c4b5fd" stroke-width="4"/>
      <g id="ya-arm">
        <path d="M182 218 C206 196, 212 166, 200 142" fill="none" stroke="#6366f1" stroke-width="22" stroke-linecap="round"/>
        <circle cx="200" cy="136" r="13" fill="#f3c1a2"/>
      </g>
      <circle cx="120" cy="136" r="60" fill="#f3c1a2"/>
      <path d="M60 124 C62 60, 178 60, 180 124 C162 96, 144 90, 120 94 C98 90, 78 100, 60 124 Z" fill="#312e81"/>
      <circle cx="96" cy="138" r="16" fill="rgba(244,114,182,0.14)" stroke="#1e1b4b" stroke-width="4"/>
      <circle cx="144" cy="138" r="16" fill="rgba(244,114,182,0.14)" stroke="#1e1b4b" stroke-width="4"/>
      <line x1="112" y1="138" x2="128" y2="138" stroke="#1e1b4b" stroke-width="4"/>
      <circle id="ya-eye-l" cx="96" cy="138" r="5" fill="#1e1b4b" style="transform-origin:96px 138px;"/>
      <circle cx="144" cy="138" r="5" fill="#1e1b4b"/>
      <path id="ya-smile" d="M104 162 Q120 176 136 162" fill="none" stroke="#1e1b4b" stroke-width="5" stroke-linecap="round"/>
      <circle id="ya-ooh" cx="120" cy="168" r="9" fill="#f43f5e" stroke="#1e1b4b" stroke-width="3" opacity="0"/>
    </svg>
  </div>

  <!-- MONITO 3: Mini Dron Buddy -->
  <div id="yt-drone">
    <svg viewBox="0 0 180 210" width="138" height="162">
      <line x1="90" y1="26" x2="90" y2="54" stroke="{accent}" stroke-width="6" stroke-linecap="round"/>
      <ellipse id="yd-prop" cx="90" cy="22" rx="44" ry="8" fill="{accent}"/>
      <circle cx="90" cy="112" r="58" fill="#1e293b" stroke="{sub}" stroke-width="5"/>
      <rect x="48" y="88" width="84" height="46" rx="18" fill="#090d16"/>
      <g id="yd-eyes-dot">
        <circle cx="72" cy="110" r="8" fill="{accent}"/>
        <circle cx="108" cy="110" r="8" fill="{accent}"/>
      </g>
      <g id="yd-eyes-happy" opacity="0">
        <path d="M62 114 Q72 100 82 114" fill="none" stroke="{sub}" stroke-width="5" stroke-linecap="round"/>
        <path d="M98 114 Q108 100 118 114" fill="none" stroke="{sub}" stroke-width="5" stroke-linecap="round"/>
      </g>
      <ellipse cx="90" cy="186" rx="34" ry="8" fill="{sub}" opacity="0.28"/>
    </svg>
  </div>

  <!-- MONITO 4: Bot Tutor IA -->
  <div id="yt-bot">
    <svg viewBox="0 0 240 280" width="156" height="184">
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
      <g id="yb-eyes-dot">
        <circle cx="96" cy="122" r="10" fill="{sub}"/>
        <circle cx="144" cy="122" r="10" fill="{sub}"/>
        <circle cx="99" cy="119" r="3" fill="#ffffff"/>
        <circle cx="147" cy="119" r="3" fill="#ffffff"/>
      </g>
      <g id="yb-eyes-happy" opacity="0">
        <path d="M84 126 Q96 110 108 126" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
        <path d="M132 126 Q144 110 156 126" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
      </g>
      <path d="M104 140 Q120 150 136 140" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Centered 16-bar equalizer -->
  <div class="yt-wave">{"".join(wave_nodes)}</div>

  <!-- Visual-only footer -->
  <div class="footer-bar">
    <span class="footer-left">jovenesstem.com · creado por yepzhi.com</span>
    <span class="footer-right">Certifícate gratis · @jovenesstem</span>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});

  tl.fromTo("#yt-grid", {{ y: 0 }}, {{ y: -64, duration: {dur:.2f}, ease: "none" }}, 0);

  {chr(10).join("  " + ln for ln in orb_tweens)}
  {chr(10).join("  " + ln for ln in packet_tweens)}
  {chr(10).join("  " + ln for ln in shimmer_tweens)}
  {chr(10).join("  " + ln for ln in pulse_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}
  {chr(10).join("  " + ln for ln in m_tweens)}
  {chr(10).join("  " + ln for ln in bubbles_tweens)}

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
