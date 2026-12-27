#!/usr/bin/env python3
"""
HyperFrames v0.10.x Animated 16:9 YouTube Studio Loop Builder (v5) — 1920×1080
Genera una composición de 30s matemáticamente perfecta para loop infinito (-stream_loop -1):
  - Tech-grid con deriva exacta de 64px en 30s (costura cero)
  - 3 aurora spotlights con ciclos divisores de 30s
  - Red SVG de interconexión a pantalla completa (curvas luminosas + 8 pulsos viajeros)
    uniendo los 4 props STEM <-> ventana macOS <-> Profe STEM <-> Bot Tutor IA
  - 4 props SVG STEM conscientes del capítulo (átomo/saturno/cohete/código/etc.)
  - Ventana glassmorphic estilo macOS al centro (1300×485) con 2 rieles laterales animados
    en 3 fases rotativas (0–10s, 10–20s, 20–30s) dejando el centro 100% despejado para
    los conceptos clave:
      * Fase 1: Mini-red de 3 nodos (izq) + radar de ondas (der)
      * Fase 2: Barras crecientes (izq) + brújula orbital (der)
      * Fase 3: Engranajes/hexágonos giratorios (izq) + curva de crecimiento (der)
  - 2 monitos SVG grandes y expresivos (Profe STEM + Bot Tutor IA) con chispas de diálogo
    alternadas + orbe de energía viajando sobre el ecualizador de 16 barras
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

    # Optional chapter-aware floating props
    prop_fn = (theme or {}).get("floating_props_svg")
    if callable(prop_fn):
        p1_svg, p2_svg, p3_svg = prop_fn(pal)
    else:
        p1_svg = f'<svg viewBox="0 0 140 140" width="132" height="132"><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{sub}" stroke-width="5" opacity="0.9"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{accent}" stroke-width="5" opacity="0.85" transform="rotate(60 70 70)"/><ellipse cx="70" cy="70" rx="56" ry="22" fill="none" stroke="{g2}" stroke-width="5" opacity="0.85" transform="rotate(-60 70 70)"/><circle cx="70" cy="70" r="12" fill="{accent}"/></svg>'
        p2_svg = f'<svg viewBox="0 0 156 96" width="148" height="92"><rect x="4" y="4" width="148" height="88" rx="18" fill="rgba(15,23,42,0.92)" stroke="{sub}" stroke-width="4"/><text x="78" y="61" text-anchor="middle" font-family="monospace" font-size="42" font-weight="900" fill="{accent}">&lt;/&gt;</text></svg>'
        p3_svg = f'<svg viewBox="0 0 120 145" width="114" height="138"><path d="M60 12 C86 38, 92 78, 86 102 L34 102 C28 78, 34 38, 60 12 Z" fill="#f8fafc" stroke="{sub}" stroke-width="4"/><circle cx="60" cy="58" r="14" fill="{sub}" stroke="#0f172a" stroke-width="4"/><path d="M34 84 L12 110 L36 104 Z" fill="{accent}"/><path d="M86 84 L108 110 L84 104 Z" fill="{accent}"/><path d="M46 104 L60 136 L74 104 Z" fill="#f97316"/></svg>'

    p4_svg = f'<svg viewBox="0 0 138 138" width="132" height="132"><line x1="69" y1="69" x2="28" y2="34" stroke="{sub}" stroke-width="5" opacity="0.85"/><line x1="69" y1="69" x2="112" y2="42" stroke="{accent}" stroke-width="5" opacity="0.85"/><line x1="69" y1="69" x2="69" y2="116" stroke="{g2}" stroke-width="5" opacity="0.85"/><circle cx="69" cy="69" r="18" fill="{g1}" stroke="#f8fafc" stroke-width="3"/><circle cx="28" cy="34" r="12" fill="{sub}"/><circle cx="112" cy="42" r="13" fill="{accent}"/><circle cx="69" cy="116" r="12" fill="{g2}"/></svg>'

    # 10 ambient floating orbs (3 full 10s cycles = exact return at 30s)
    orb_defs = [
        (140, 150, 11, accent, 0.44, 24, -32),
        (1770, 160, 13, sub, 0.48, -26, -30),
        (260, 410, 8, "#ffffff", 0.30, 20, -24),
        (1650, 420, 9, accent, 0.40, -22, -26),
        (90, 690, 10, g2, 0.40, 18, -22),
        (1810, 680, 11, sub, 0.42, -20, -24),
        (460, 740, 7, accent, 0.34, 16, -18),
        (1460, 735, 8, g3, 0.36, -16, -20),
        (760, 115, 7, "#ffffff", 0.26, 14, -16),
        (1160, 120, 8, sub, 0.32, -14, -16),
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

    # Traveling energy packets along the interconnecting network (exact periods dividing 30s)
    # Using linear coordinate interpolation between exact anchors for reliable headless Chromium rendering
    packet_specs = [
        # (id, x1, y1, x2, y2, color, period_half, delay)
        ("pkt-0", 152, 275, 316, 360, accent, 2.5, 0.0),    # Atom -> Window UL
        ("pkt-1", 156, 500, 316, 480, sub, 3.0, 0.5),       # Rocket -> Window ML
        ("pkt-2", 1770, 265, 1604, 360, sub, 2.5, 0.8),     # Code -> Window UR
        ("pkt-3", 1765, 500, 1604, 480, accent, 3.0, 0.2),  # Mol -> Window MR
        ("pkt-4", 190, 745, 360, 695, accent, 2.5, 0.4),    # Profe -> Window BL
        ("pkt-5", 1730, 745, 1560, 695, sub, 2.5, 1.0),     # Bot -> Window BR
        ("pkt-6", 295, 970, 1625, 970, accent, 5.0, 0.0),   # Profe -> Bot energy orb
        ("pkt-7", 1625, 970, 295, 970, sub, 5.0, 2.5),      # Bot -> Profe energy orb
    ]
    packet_nodes = []
    packet_tweens = []
    for pid, x1, y1, x2, y2, pcol, phalf, pdelay in packet_specs:
        packet_nodes.append(
            f'<circle id="{pid}" cx="{x1}" cy="{y1}" r="8" fill="{pcol}" stroke="#ffffff" stroke-width="2" opacity="0.95"/>'
        )
        # Travel full cycles dividing 30s cleanly
        cycle_len = phalf * 2
        n_cycles = int(round(dur / cycle_len))
        for ci in range(n_cycles):
            t0 = (ci * cycle_len + pdelay) % dur
            # Guard so tween stays inside [0, dur]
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

    # 16-bar equalizer waveform (exact periods dividing 30s)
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

    # Profe STEM animations (left side) + alternating idea spark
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

    # Bot Tutor IA animations (right side)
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

    # Alternating dialogue sparks above Profe STEM & Bot Tutor IA (3 full 10s cycles)
    spark_tweens = []
    for cyc in range(3):
        t0 = cyc * 10.0
        spark_tweens.append(f'tl.fromTo("#profe-spark", {{ opacity: 0, scale: 0.6, y: 12 }}, {{ opacity: 1, scale: 1.08, y: -6, duration: 1.0, ease: "back.out(1.7)" }}, {t0 + 0.4:.2f});')
        spark_tweens.append(f'tl.to("#profe-spark", {{ opacity: 0, scale: 0.7, y: -16, duration: 0.8 }}, {t0 + 4.0:.2f});')
        spark_tweens.append(f'tl.fromTo("#bot-spark", {{ opacity: 0, scale: 0.6, y: 12 }}, {{ opacity: 1, scale: 1.08, y: -6, duration: 1.0, ease: "back.out(1.7)" }}, {t0 + 5.2:.2f});')
        spark_tweens.append(f'tl.to("#bot-spark", {{ opacity: 0, scale: 0.7, y: -16, duration: 0.8 }}, {t0 + 8.8:.2f});')

    # Floating STEM prop animations (all divide 30s)
    prop_tweens = [
        f'tl.fromTo("#prop-atom", {{ rotation: 0 }}, {{ rotation: 360, duration: {dur}, ease: "none" }}, 0);',
        f'tl.fromTo("#prop-mol", {{ rotation: 0 }}, {{ rotation: -360, duration: {dur}, ease: "none" }}, 0);',
    ]
    for cyc in range(3):
        t0 = cyc * 10.0
        prop_tweens.append(f'tl.to("#prop-atom", {{ y: -14, duration: 5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-atom", {{ y: 0, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});')
        prop_tweens.append(f'tl.to("#prop-mol", {{ scale: 1.12, duration: 5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-mol", {{ scale: 1.0, duration: 5, ease: "sine.inOut" }}, {t0 + 5:.2f});')
    for cyc in range(5):
        t0 = cyc * 6.0
        prop_tweens.append(f'tl.to("#prop-code", {{ y: -16, rotation: -5, duration: 3, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-code", {{ y: 0, rotation: 5, duration: 3, ease: "sine.inOut" }}, {t0 + 3:.2f});')
    for cyc in range(6):
        t0 = cyc * 5.0
        prop_tweens.append(f'tl.to("#prop-rocket", {{ y: -20, x: 8, rotation: 6, duration: 2.5, ease: "sine.inOut" }}, {t0:.2f});')
        prop_tweens.append(f'tl.to("#prop-rocket", {{ y: 0, x: 0, rotation: -4, duration: 2.5, ease: "sine.inOut" }}, {t0 + 2.5:.2f});')

    # Shimmer sweep across macOS window chrome (6 × 5s = 30s)
    shimmer_tweens = []
    for cyc in range(6):
        t0 = cyc * 5.0
        shimmer_tweens.append(f'tl.fromTo("#win-shimmer", {{ x: -420 }}, {{ x: 1400, duration: 2.4, ease: "power1.inOut" }}, {t0:.2f});')

    # 3 Rotating Side-Rail Visual Phases inside the macOS Stage Window (leaving center x=520..1400 clean!)
    rail_tweens = [
        # Phase 1 (0 -> 10s): mini-network (left) + radar signal arcs (right)
        'tl.fromTo("#rail-p1", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.7, ease: "back.out(1.5)" }, 0.0);',
        'tl.fromTo("#r1-n1,#r1-n2,#r1-n3", { scale: 0.4, svgOrigin: "90 120" }, { scale: 1, duration: 0.8, stagger: 0.2, ease: "back.out(1.8)" }, 0.5);',
        'tl.fromTo("#r1-arc1", { scale: 0.5, opacity: 0.95, svgOrigin: "90 140" }, { scale: 2.3, opacity: 0, svgOrigin: "90 140", duration: 2.6, ease: "power1.out" }, 0.8);',
        'tl.fromTo("#r1-arc2", { scale: 0.5, opacity: 0.95, svgOrigin: "90 140" }, { scale: 2.3, opacity: 0, svgOrigin: "90 140", duration: 2.6, ease: "power1.out" }, 3.4);',
        'tl.fromTo("#r1-arc3", { scale: 0.5, opacity: 0.95, svgOrigin: "90 140" }, { scale: 2.3, opacity: 0, svgOrigin: "90 140", duration: 2.6, ease: "power1.out" }, 6.0);',
        'tl.to("#rail-p1", { opacity: 0, y: -18, duration: 0.6 }, 9.3);',

        # Phase 2 (10 -> 20s): rising metric bars (left) + rotating orbital compass (right)
        'tl.fromTo("#rail-p2", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.7, ease: "back.out(1.5)" }, 10.0);',
        'tl.fromTo("#r2-b1", { scaleY: 0.2 }, { scaleY: 0.85, duration: 1.8, ease: "back.out(1.4)" }, 10.5);',
        'tl.fromTo("#r2-b2", { scaleY: 0.15 }, { scaleY: 1.0, duration: 1.8, ease: "back.out(1.4)" }, 10.9);',
        'tl.fromTo("#r2-b3", { scaleY: 0.25 }, { scaleY: 0.72, duration: 1.8, ease: "back.out(1.4)" }, 11.3);',
        'tl.to("#r2-b1,#r2-b3", { scaleY: 0.95, duration: 2.5, ease: "sine.inOut" }, 13.5);',
        'tl.to("#r2-b2", { scaleY: 0.55, duration: 2.5, ease: "sine.inOut" }, 13.5);',
        'tl.fromTo("#r2-orbit", { rotation: 0, svgOrigin: "90 140" }, { rotation: 360, svgOrigin: "90 140", duration: 9.2, ease: "none" }, 10.2);',
        'tl.to("#rail-p2", { opacity: 0, y: -18, duration: 0.6 }, 19.3);',

        # Phase 3 (20 -> 30s): interlocking gears/hexagons (left) + rising curve & traveling dot (right)
        'tl.fromTo("#rail-p3", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.7, ease: "back.out(1.5)" }, 20.0);',
        'tl.fromTo("#r3-hex1", { rotation: 0, svgOrigin: "66 115" }, { rotation: 180, svgOrigin: "66 115", duration: 9.2, ease: "none" }, 20.2);',
        'tl.fromTo("#r3-hex2", { rotation: 0, svgOrigin: "120 175" }, { rotation: -180, svgOrigin: "120 175", duration: 9.2, ease: "none" }, 20.2);',
        'tl.fromTo("#r3-dot", { attr: { cx: 20, cy: 205 } }, { attr: { cx: 160, cy: 78 }, duration: 4.0, ease: "power1.inOut" }, 20.6);',
        'tl.to("#r3-dot", { attr: { cx: 20, cy: 205 }, duration: 4.0, ease: "power1.inOut" }, 24.8);',
        'tl.to("#rail-p3", { opacity: 0, y: -12, duration: 0.6 }, 29.3);',
    ]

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

  /* Full-canvas Interconnecting Network SVG */
  #net-canvas {{
    position: absolute; inset: 0; width: 1920px; height: 1080px;
    z-index: 5; pointer-events: none;
  }}

  /* Floating SVG STEM props */
  .stem-prop {{
    position: absolute; z-index: 7; pointer-events: none;
    filter: drop-shadow(0 16px 32px rgba(0,0,0,0.45));
    display: flex; align-items: center; justify-content: center;
  }}
  #prop-atom {{ left: 82px; top: 205px; width: 140px; height: 140px; }}
  #prop-code {{ right: 72px; top: 215px; width: 156px; height: 96px; }}
  #prop-rocket {{ left: 96px; top: 430px; width: 120px; height: 145px; }}
  #prop-mol {{ right: 86px; top: 430px; width: 138px; height: 138px; }}

  /* Centered Glassmorphic macOS Stage Window (cards overlay cleanly inside center x=520..1400, y=275..700) */
  .stage-window {{
    position: absolute; left: 310px; top: 215px; width: 1300px; height: 485px;
    border-radius: 28px; overflow: hidden; z-index: 8;
    background: rgba(15, 23, 42, 0.80);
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

  /* Side decorative rails inside stage-window (never touch center Key Point column!) */
  .rail-phase {{
    position: absolute; left: 0; right: 0; top: 64px; bottom: 16px;
    pointer-events: none; opacity: 0;
  }}
  .rail-box {{
    position: absolute; top: 62px; width: 180px; height: 270px;
    display: flex; align-items: center; justify-content: center;
    border-radius: 20px;
    background: rgba(30,41,59,0.42);
    border: 1px solid rgba(148,163,184,0.18);
  }}
  .rail-box.left {{ left: 26px; }}
  .rail-box.right {{ right: 26px; }}
  .rail-bar {{ transform-origin: center bottom; }}

  /* 2 Animated SVG Monitos + interactive sparks */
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

  .dialogue-spark {{
    position: absolute; z-index: 14; pointer-events: none; opacity: 0;
    padding: 8px 14px; border-radius: 16px; font-size: 20px; font-weight: 800;
    box-shadow: 0 12px 28px rgba(0,0,0,0.45);
  }}
  #profe-spark {{
    left: 222px; bottom: 325px;
    background: {accent}; color: #090d16;
  }}
  #bot-spark {{
    right: 214px; bottom: 315px;
    background: {sub}; color: #090d16;
  }}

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

  <!-- Full-canvas Interconnecting Network SVG + 8 traveling energy packets -->
  <svg id="net-canvas" viewBox="0 0 1920 1080">
    <g fill="none" stroke-linecap="round" opacity="0.52">
      <path d="M152 275 Q235 315 316 360" stroke="{accent}" stroke-width="3.5" stroke-dasharray="10 8"/>
      <path d="M156 500 Q236 490 316 480" stroke="{sub}" stroke-width="3.5" stroke-dasharray="10 8"/>
      <path d="M1770 265 Q1685 315 1604 360" stroke="{sub}" stroke-width="3.5" stroke-dasharray="10 8"/>
      <path d="M1765 500 Q1685 490 1604 480" stroke="{accent}" stroke-width="3.5" stroke-dasharray="10 8"/>
      <path d="M190 745 Q270 715 360 695" stroke="{accent}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <path d="M1730 745 Q1650 715 1560 695" stroke="{sub}" stroke-width="3.5" stroke-dasharray="8 8"/>
      <line x1="295" y1="970" x2="1625" y2="970" stroke="{sub}" stroke-width="3" stroke-dasharray="12 10" opacity="0.45"/>
    </g>
    {"".join(packet_nodes)}
  </svg>

  <!-- Floating Chapter-Aware STEM SVG Props -->
  <div class="stem-prop" id="prop-atom">{p1_svg}</div>
  <div class="stem-prop" id="prop-code">{p2_svg}</div>
  <div class="stem-prop" id="prop-rocket">{p3_svg}</div>
  <div class="stem-prop" id="prop-mol">{p4_svg}</div>

  <!-- Centered Glassmorphic macOS Stage Window with 3 rotating side-rail animations -->
  <div class="stage-window">
    <div class="win-chrome">
      <span class="wdot r"></span><span class="wdot y"></span><span class="wdot g"></span>
      <span class="win-url">jovenesstem.com · clase completa 1080p</span>
      <span class="win-tag">{win_tag}</span>
      <div class="win-shimmer" id="win-shimmer"></div>
    </div>
    <div class="win-accent-bar"></div>

    <!-- Phase 1 (0–10s): Mini 3-node network + Radar arcs -->
    <div class="rail-phase" id="rail-p1">
      <div class="rail-box left">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <line x1="48" y1="76" x2="132" y2="135" stroke="{sub}" stroke-width="4" opacity="0.7"/>
          <line x1="132" y1="135" x2="54" y2="200" stroke="{accent}" stroke-width="4" opacity="0.7"/>
          <line x1="48" y1="76" x2="54" y2="200" stroke="{g2}" stroke-width="3" stroke-dasharray="6 6" opacity="0.6"/>
          <circle id="r1-n1" cx="48" cy="76" r="18" fill="{g1}" stroke="#fff" stroke-width="3"/>
          <circle id="r1-n2" cx="132" cy="135" r="22" fill="{accent}" stroke="#090d16" stroke-width="3"/>
          <circle id="r1-n3" cx="54" cy="200" r="18" fill="{sub}" stroke="#fff" stroke-width="3"/>
        </svg>
      </div>
      <div class="rail-box right">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <circle id="r1-arc1" cx="90" cy="140" r="24" fill="none" stroke="{sub}" stroke-width="4"/>
          <circle id="r1-arc2" cx="90" cy="140" r="24" fill="none" stroke="{accent}" stroke-width="4"/>
          <circle id="r1-arc3" cx="90" cy="140" r="24" fill="none" stroke="{g2}" stroke-width="3.5"/>
          <circle cx="90" cy="140" r="14" fill="{accent}"/>
        </svg>
      </div>
    </div>

    <!-- Phase 2 (10–20s): Rising metric bars + Rotating orbital compass -->
    <div class="rail-phase" id="rail-p2">
      <div class="rail-box left">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <line x1="24" y1="220" x2="156" y2="220" stroke="rgba(148,163,184,0.4)" stroke-width="3"/>
          <rect class="rail-bar" id="r2-b1" x="34" y="96" width="28" height="124" rx="8" fill="{sub}"/>
          <rect class="rail-bar" id="r2-b2" x="76" y="64" width="28" height="156" rx="8" fill="{accent}"/>
          <rect class="rail-bar" id="r2-b3" x="118" y="114" width="28" height="106" rx="8" fill="#34d399"/>
        </svg>
      </div>
      <div class="rail-box right">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <circle cx="90" cy="140" r="56" fill="none" stroke="rgba(148,163,184,0.28)" stroke-width="3"/>
          <g id="r2-orbit">
            <circle cx="90" cy="140" r="56" fill="none" stroke="{sub}" stroke-width="5" stroke-dasharray="36 24"/>
            <circle cx="146" cy="140" r="10" fill="{accent}"/>
          </g>
          <circle cx="90" cy="140" r="18" fill="{g1}" stroke="#fff" stroke-width="3"/>
        </svg>
      </div>
    </div>

    <!-- Phase 3 (20–30s): Interlocking rotating hexagons + Rising growth curve -->
    <div class="rail-phase" id="rail-p3">
      <div class="rail-box left">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <g id="r3-hex1">
            <polygon points="66,77 99,96 99,134 66,153 33,134 33,96" fill="none" stroke="{accent}" stroke-width="6"/>
            <circle cx="66" cy="115" r="10" fill="{accent}"/>
          </g>
          <g id="r3-hex2">
            <polygon points="120,141 149,158 149,192 120,209 91,192 91,158" fill="none" stroke="{sub}" stroke-width="6"/>
            <circle cx="120" cy="175" r="9" fill="{sub}"/>
          </g>
        </svg>
      </div>
      <div class="rail-box right">
        <svg viewBox="0 0 180 270" width="180" height="270">
          <path d="M20 205 Q65 180 95 140 T160 78" fill="none" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>
          <line x1="20" y1="215" x2="162" y2="215" stroke="rgba(148,163,184,0.35)" stroke-width="3"/>
          <circle id="r3-dot" cx="20" cy="205" r="10" fill="#ffffff" stroke="{sub}" stroke-width="4"/>
        </svg>
      </div>
    </div>
  </div>

  <!-- Interactive alternating sparks -->
  <div class="dialogue-spark" id="profe-spark">&#x1F4A1; ¡Idea!</div>
  <div class="dialogue-spark" id="bot-spark">&#x26A1; IA +</div>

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
  {chr(10).join("  " + ln for ln in prop_tweens)}
  {chr(10).join("  " + ln for ln in shimmer_tweens)}
  {chr(10).join("  " + ln for ln in rail_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}
  {chr(10).join("  " + ln for ln in profe_tweens)}
  {chr(10).join("  " + ln for ln in bot_tweens)}
  {chr(10).join("  " + ln for ln in spark_tweens)}

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
