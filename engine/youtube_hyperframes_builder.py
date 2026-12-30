#!/usr/bin/env python3
"""
engine/youtube_hyperframes_builder.py — Gold Standard Studio Loop (v9 · 1920×1080)
Lógica transferida desde REELS_GOLD_STANDARD.md:
- Estética editorial oscura tranquila (fondo radial suave + dot-grid sutil, sin rejillas ruidosas
  ni burbujas flotantes ¡Clave!/¡Wow!/Data ni monitos interiores redundantes).
- Conserva únicamente 2 monitos exteriores limpios (Profe STEM izq. + Bot Tutor IA der.),
  panel split-screen glassmorphic (CONCEPTOS CLAVE izq. + EN VIVO · VISUAL der.),
  ecualizador discreto de 16 barras y pie jovenesstem.com · creado por yepzhi.com.
- Copia GSAP local desde engine/vendor/gsap.min.js (cero dependencia CDN).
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

    dur = float(loop_dur)  # 15.0s exact seamless cycle
    sub = pal.get("sub", "#38bdf8")
    accent = pal.get("accent", "#facc15")
    g1 = pal.get("g1", "#2563eb")
    g2 = pal.get("g2", "#7c3aed")
    g3 = pal.get("g3", "#0ea5e9")
    border = pal.get("border", "rgba(56,189,248,0.38)")
    win_tag = html.escape((theme or {}).get("tag", "MINDSET STEM"))

    gsap_vendor = Path(__file__).resolve().parent / "vendor" / "gsap.min.js"
    if gsap_vendor.exists() and gsap_vendor.stat().st_size > 10000:
        shutil.copy2(gsap_vendor, project_dir / "gsap.min.js")
        gsap_script_tag = '<script src="./gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

    # Subtle ambient bokeh orbs (calm dark editorial depth)
    orb_defs = [
        (80, 140, 26, accent, 0.10, 18, -22),
        (1820, 160, 30, sub, 0.12, -16, -20),
        (940, 660, 28, g2, 0.11, 14, -14),
    ]
    orb_nodes, orb_tweens = [], []
    for oi, (ox, oy, orad, ocol, oop, dx, dy) in enumerate(orb_defs):
        orb_nodes.append(
            f'<div class="orb" id="yorb-{oi}" style="left:{ox}px;top:{oy}px;width:{orad*2}px;height:{orad*2}px;background:{ocol};opacity:{oop};"></div>'
        )
        for cyc in range(3):
            t0 = cyc * 5.0
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: {dx}, y: {dy}, scale: 1.18, duration: 2.5, ease: "sine.inOut" }}, {t0:.2f});')
            orb_tweens.append(f'tl.to("#yorb-{oi}", {{ x: 0, y: 0, scale: 1, duration: 2.5, ease: "sine.inOut" }}, {t0 + 2.5:.2f});')

    # Clean 16-bar equalizer (periods dividing 15s)
    periods = [0.5, 0.75, 1.0, 1.5]
    wave_nodes, wave_tweens = [], []
    for wi in range(16):
        wave_nodes.append(f'<span class="ywbar" id="yw-{wi}"></span>')
        p = periods[wi % len(periods)]
        n_steps = int(round(dur / p))
        for st_i in range(n_steps):
            t0 = st_i * p
            h_sc = 0.32 if st_i == n_steps - 1 else 0.24 + ((wi * 5 + st_i * 7) % 10) * 0.075
            wave_tweens.append(f'tl.to("#yw-{wi}", {{ scaleY: {h_sc:.2f}, duration: {p:.2f}, ease: "sine.inOut" }}, {t0:.2f});')

    # 2 clean outer mascots only: Profe STEM (left) + Bot Tutor IA (right)
    m_tweens = []
    for ci in range(5):  # 5 × 3.0s = 15s
        t0 = ci * 3.0
        tilt_p = -3.0 if ci % 2 == 0 else 3.0
        tilt_b = 3.0 if ci % 2 == 0 else -3.0
        m_tweens.append(f'tl.to("#yt-profe", {{ y: -10, rotation: {tilt_p}, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-profe", {{ y: 0, rotation: 0, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
        m_tweens.append(f'tl.to("#yt-bot", {{ y: -12, rotation: {tilt_b}, duration: 1.5, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yt-bot", {{ y: 0, rotation: 0, duration: 1.5, ease: "sine.inOut" }}, {t0 + 1.5:.2f});')
    for wi in range(6):  # 6 × 2.5s = 15s
        t0 = wi * 2.5
        m_tweens.append(f'tl.to("#yp-arm", {{ rotation: -18, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yp-arm", {{ rotation: 4, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});')
        m_tweens.append(f'tl.to("#yb-arm", {{ rotation: 18, duration: 1.25, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yb-arm", {{ rotation: -4, duration: 1.25, ease: "sine.inOut" }}, {t0 + 1.25:.2f});')
    for bt in [2.2, 7.2, 12.2]:
        m_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 0.08, duration: 0.06 }}, {bt:.2f});')
        m_tweens.append(f'tl.to("#yp-eyes", {{ scaleY: 1, duration: 0.08 }}, {bt + 0.06:.2f});')
    for ai in range(10):
        t0 = ai * 1.5
        m_tweens.append(f'tl.to("#yb-beacon", {{ scale: 1.32, opacity: 1, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        m_tweens.append(f'tl.to("#yb-beacon", {{ scale: 0.92, opacity: 0.58, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')

    shimmer_tweens = []
    for cyc in range(3):
        t0 = cyc * 5.0
        shimmer_tweens.append(f'tl.fromTo("#shimmer-l", {{ x: -320 }}, {{ x: 900, duration: 2.4, ease: "power1.inOut" }}, {t0:.2f});')
        shimmer_tweens.append(f'tl.fromTo("#shimmer-r", {{ x: -320 }}, {{ x: 980, duration: 2.4, ease: "power1.inOut" }}, {t0 + 2.5:.2f});')

    pulse_tweens = []
    for pi in range(10):
        t0 = pi * 1.5
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.35, opacity: 0.55, duration: 0.75, ease: "sine.inOut" }}, {t0:.2f});')
        pulse_tweens.append(f'tl.to("#live-dot", {{ scale: 1.0, opacity: 1.0, duration: 0.75, ease: "sine.inOut" }}, {t0 + 0.75:.2f});')

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
{gsap_script_tag}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: #04070f;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1920px; height: 1080px; overflow: hidden;
    background:
      radial-gradient(960px 680px at 22% 28%, rgba(37,99,235,0.22), transparent 68%),
      radial-gradient(920px 660px at 80% 72%, rgba(124,58,237,0.18), transparent 68%),
      #050914;
  }}
  #dot-bg {{
    position: absolute; inset: 0; pointer-events: none;
    background-image: radial-gradient(rgba(226,232,240,0.11) 1.5px, transparent 1.5px);
    background-size: 56px 56px; opacity: 0.30;
  }}
  .orb {{ position: absolute; border-radius: 9999px; filter: blur(18px); pointer-events: none; z-index: 3; }}

  /* Calm Dark-Glass Split Windows */
  .win {{
    position: absolute; top: 146px; height: 440px;
    border-radius: 28px; overflow: hidden; z-index: 8;
    background: rgba(9, 16, 32, 0.80);
    border: 2px solid {border};
    box-shadow: 0 28px 68px rgba(0,0,0,0.52), inset 0 1px 0 rgba(255,255,255,0.12);
  }}
  .win-left {{ left: 64px; width: 820px; }}
  .win-right {{ left: 946px; width: 910px; border-color: rgba(250,204,21,0.40); }}
  .win-chrome {{
    position: relative; height: 54px; padding: 0 24px;
    background: rgba(15, 23, 42, 0.88);
    border-bottom: 1px solid rgba(148,163,184,0.16);
    display: flex; align-items: center; gap: 11px; overflow: hidden;
  }}
  .wdot {{ width: 12px; height: 12px; border-radius: 50%; opacity: 0.85; }}
  .wdot.r {{ background: #ff6b5e; }} .wdot.y {{ background: #facc15; }} .wdot.g {{ background: #34d399; }}
  .win-url {{
    margin-left: 12px; padding: 5px 14px; border-radius: 999px;
    background: rgba(7,11,20,0.82); color: {sub};
    font-size: 15px; font-weight: 800; letter-spacing: 0.08em;
    border: 1px solid rgba(56,189,248,0.28);
  }}
  .win-tag {{ margin-left: auto; font-size: 15px; font-weight: 800; letter-spacing: 0.08em; color: {accent}; }}
  .live-badge {{
    display: inline-flex; align-items: center; gap: 9px;
    padding: 5px 14px; border-radius: 999px;
    background: rgba(255,107,94,0.14); border: 1px solid rgba(255,107,94,0.42);
    color: #fecaca; font-size: 15px; font-weight: 800; letter-spacing: 0.08em;
  }}
  #live-dot {{ width: 9px; height: 9px; border-radius: 999px; background: #ff6b5e; display: inline-block; }}
  .win-shimmer {{
    position: absolute; top: 0; left: 0; width: 260px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.10), transparent); pointer-events: none;
  }}
  .win-accent-bar {{ height: 3px; width: 100%; background: linear-gradient(90deg, {g1}, {sub}, {accent}); opacity: 0.85; }}
  .win-accent-bar.gold {{ background: linear-gradient(90deg, {accent}, {sub}, {g2}); opacity: 0.85; }}

  /* 2 clean outer mascots (leaves maximum breathing room for 84px captions) */
  #yt-profe {{ position: absolute; left: 32px; bottom: 72px; width: 164px; height: 190px; z-index: 12; pointer-events: none; transform-origin: 82px 164px; }}
  #yp-arm {{ transform-origin: 58px 232px; }}
  #yp-eyes {{ transform-origin: 130px 142px; }}

  #yt-bot {{ position: absolute; right: 32px; bottom: 72px; width: 162px; height: 190px; z-index: 12; pointer-events: none; transform-origin: 81px 160px; }}
  #yb-arm {{ transform-origin: 184px 190px; }}
  #yb-beacon {{ transform-origin: 120px 30px; }}

  .yt-wave {{
    position: absolute; left: 50%; transform: translateX(-50%); bottom: 84px;
    height: 40px; display: flex; align-items: flex-end; gap: 11px; z-index: 11; opacity: 0.88;
  }}
  .ywbar {{
    width: 10px; height: 40px; border-radius: 999px;
    background: linear-gradient(180deg, {accent}, {sub});
    transform-origin: center bottom; transform: scaleY(0.32);
  }}

  .footer-bar {{
    position: absolute; left: 96px; right: 96px; bottom: 28px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 23px; font-weight: 700; letter-spacing: 0.02em; z-index: 15;
  }}
  .footer-left {{ color: #e2e8f0; }}
  .footer-yepzhi {{ color: #60efff; font-weight: 800; text-shadow: 0 0 14px rgba(56,189,248,0.75); }}
  .footer-right {{ color: {sub}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080">
  <div id="dot-bg"></div>
  {"".join(orb_nodes)}

  <div class="win win-left">
    <div class="win-chrome">
      <span class="wdot r"></span><span class="wdot y"></span><span class="wdot g"></span>
      <span class="win-url">CONCEPTOS CLAVE</span>
      <span class="win-tag">jovenesstem.com</span>
      <div class="win-shimmer" id="shimmer-l"></div>
    </div>
    <div class="win-accent-bar"></div>
  </div>

  <div class="win win-right">
    <div class="win-chrome">
      <span class="live-badge"><span id="live-dot"></span>EN VIVO · VISUAL</span>
      <span class="win-tag">{win_tag}</span>
      <div class="win-shimmer" id="shimmer-r"></div>
    </div>
    <div class="win-accent-bar gold"></div>
  </div>

  <!-- Profe STEM (Left outer) -->
  <div id="yt-profe">
    <svg viewBox="0 0 260 300" width="164" height="190">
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
      <circle cx="106" cy="142" r="18" fill="rgba(56,189,248,0.16)" stroke="#0f172a" stroke-width="4"/>
      <circle cx="154" cy="142" r="18" fill="rgba(56,189,248,0.16)" stroke="#0f172a" stroke-width="4"/>
      <line x1="124" y1="142" x2="136" y2="142" stroke="#0f172a" stroke-width="4"/>
      <g id="yp-eyes">
        <circle cx="106" cy="142" r="5" fill="#0f172a"/>
        <circle cx="154" cy="142" r="5" fill="#0f172a"/>
      </g>
      <path d="M112 168 Q130 184 148 168" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
    </svg>
  </div>

  <!-- Bot Tutor IA (Right outer) -->
  <div id="yt-bot">
    <svg viewBox="0 0 240 280" width="162" height="190">
      <ellipse cx="120" cy="256" rx="58" ry="12" fill="{sub}" opacity="0.22"/>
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
      <circle cx="96" cy="122" r="10" fill="{sub}"/>
      <circle cx="144" cy="122" r="10" fill="{sub}"/>
      <circle cx="99" cy="119" r="3" fill="#ffffff"/>
      <circle cx="147" cy="119" r="3" fill="#ffffff"/>
      <path d="M104 140 Q120 150 136 140" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
    </svg>
  </div>

  <div class="yt-wave">{"".join(wave_nodes)}</div>

  <div class="footer-bar">
    <span class="footer-left">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></span>
    <span class="footer-right">Certifícate gratis · @jovenesstem</span>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + ln for ln in orb_tweens)}
  {chr(10).join("  " + ln for ln in shimmer_tweens)}
  {chr(10).join("  " + ln for ln in pulse_tweens)}
  {chr(10).join("  " + ln for ln in wave_tweens)}
  {chr(10).join("  " + ln for ln in m_tweens)}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
