#!/usr/bin/env python3
"""
engine/youtube_cta_3d_builder.py — Cierre CTA 16:9 (1920×1080 @ 30 fps) oficial Gold
para TODOS los videos de YouTube de JóvenesSTEM.

Replica el cierre ganador de los Reels en formato horizontal:
  - Header superior prominente: `MÓDULO <id> · <title>`
  - Izquierda: ventana 2.5D inclinada con captura REAL de `jovenesstem.com`,
    animación 3D colorida de click sobre `¡Comienza gratis hoy! →`, ondas y chispas
    multicolor, `¡GRATIS! ✨` y foto circular de Alberto con anillo degradado.
  - Derecha: `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `youtube.com/@jovenesstem`,
    `BASADO EN [Bluebook · Alberto Yépiz]`, `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`
    y `Creado por yepzhi.com`.
"""
import html
import math
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GSAP_VENDOR = ROOT / "engine" / "vendor" / "gsap.min.js"
BRAND_HERO = ROOT / "engine" / "brand_assets" / "jovenesstem_hero.jpg"
BRAND_PORTRAIT = ROOT / "engine" / "brand_assets" / "alberto_portrait.jpg"


def render_youtube_cta_3d(
    mod_id: str,
    title: str,
    out_mp4: Path,
    work_dir: Path,
    duration: float = 10.0,
    fps: int = 60,
) -> Path | None:
    """Renderiza el cierre 16:9 con click 3D colorido en HyperFrames -> out_mp4."""
    if not (GSAP_VENDOR.exists() and BRAND_HERO.exists() and BRAND_PORTRAIT.exists()):
        return None
    dur = max(4.0, round(float(duration), 2))
    t_click = round(min(dur - 1.4, max(1.4, dur * 0.24)), 2)

    hf_dir = work_dir / f"hf_yt_cta_{mod_id}"
    if hf_dir.exists():
        shutil.rmtree(hf_dir)
    hf_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, hf_dir / "gsap.min.js")
    shutil.copy2(BRAND_HERO, hf_dir / "jovenesstem_hero.jpg")
    shutil.copy2(BRAND_PORTRAIT, hf_dir / "alberto_portrait.jpg")

    # 12 partículas luminosas de colores
    spark_colors = ["#facc15", "#38bdf8", "#34d399", "#f472b6", "#a78bfa", "#fb923c"]
    spark_nodes, spark_tweens = [], []
    for si in range(12):
        angle = (si * (2.0 * math.pi / 12.0)) - 0.35
        dist = 96 + (si % 3) * 40
        dx = round(math.cos(angle) * dist, 1)
        dy = round(math.sin(angle) * dist, 1)
        sz = 12 + (si % 3) * 4
        col = spark_colors[si % len(spark_colors)]
        spark_nodes.append(
            f'<span class="spark" id="spark-{si}" '
            f'style="width:{sz}px;height:{sz}px;margin-left:{-sz/2:.1f}px;margin-top:{-sz/2:.1f}px;'
            f'background:{col};box-shadow:0 0 18px {col}, 0 0 6px #ffffff;"></span>'
        )
        spark_tweens.append(
            f'tl.fromTo("#spark-{si}", {{ x: 0, y: 0, scale: 0.25, opacity: 0 }}, '
            f'{{ x: {dx}, y: {dy}, scale: 1.25, opacity: 1, duration: 0.28, ease: "power3.out" }}, {t_click:.2f});'
        )
        spark_tweens.append(
            f'tl.to("#spark-{si}", {{ x: {dx * 1.28:.1f}, y: {dy * 1.28 + 14:.1f}, scale: 0.08, opacity: 0, duration: 0.52, ease: "power2.in" }}, {t_click + 0.26:.2f});'
        )

    # Botón "¡Comienza gratis hoy! →" dentro de jovenesstem_hero.jpg (2000x1083)
    # mostrado en 900x487 (escala 0.45 exacta -> cover sin recorte): center (270px, 382px) + 40px chrome = (270, 422)
    safe_title = html.escape(title[:46])
    safe_mod = html.escape(str(mod_id))
    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: #050914;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1920px; height: 1080px; overflow: hidden;
    background: radial-gradient(1280px 920px at 30% 48%, #1d4ed8 0%, #0f172a 55%, #04070f 100%);
    perspective: 1400px;
  }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1920px; height: 10px; background: linear-gradient(90deg, #facc15, #38bdf8); z-index: 95; }}
  .hud-top {{
    position: absolute; top: 44px; left: 74px; right: 74px;
    display: flex; align-items: center; justify-content: space-between; z-index: 90;
  }}
  .hud-pill {{
    padding: 12px 28px; border-radius: 999px;
    background: rgba(7, 11, 20, 0.80);
    border: 2.5px solid rgba(250, 204, 21, 0.88);
    box-shadow: 0 8px 26px rgba(0,0,0,0.55), 0 0 18px rgba(250,204,21,0.22);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em;
  }}
  .hud-mod {{ color: #facc15; margin-right: 6px; }}
  .yt-pill-top {{
    padding: 10px 24px; border-radius: 999px;
    background: rgba(255,107,94,0.18); border: 2px solid rgba(255,107,94,0.65);
    color: #fecaca; font-size: 22px; font-weight: 800;
  }}

  .grid {{
    position: absolute; top: 148px; bottom: 138px; left: 74px; right: 74px;
    display: grid; grid-template-columns: 940px 1fr; gap: 56px; align-items: center;
  }}
  .site-stage {{ position: relative; width: 900px; transform-style: preserve-3d; }}
  .site-glow {{
    position: absolute; inset: -18px; border-radius: 36px; z-index: 0; pointer-events: none;
    background: linear-gradient(135deg, #38bdf8, #a78bfa, #f472b6, #facc15, #34d399);
    filter: blur(28px); opacity: 0.36; transform: translateZ(-24px);
  }}
  .site-browser {{
    position: relative; z-index: 2; width: 100%; border-radius: 26px; background: #0b1222;
    border: 2.5px solid rgba(56, 189, 248, 0.85);
    box-shadow: 0 36px 82px rgba(0,0,0,0.80), 0 0 46px rgba(56,189,248,0.28);
  }}
  .site-chrome {{
    height: 40px; padding: 0 18px; background: rgba(15, 23, 42, 0.96);
    border-radius: 24px 24px 0 0; border-bottom: 1px solid rgba(148,163,184,0.22);
    display: flex; align-items: center; gap: 8px;
  }}
  .sdot {{ width: 12px; height: 12px; border-radius: 50%; }}
  .surl {{
    margin-left: 10px; padding: 3px 14px; border-radius: 999px;
    background: rgba(7,11,20,0.88); color: #7dd3fc; font-family: monospace; font-size: 16px; font-weight: 700;
  }}
  .site-img-clip {{ width: 100%; height: 487px; overflow: hidden; border-radius: 0 0 23px 23px; }}
  .site-img {{ width: 100%; height: 487px; object-fit: cover; object-position: center top; display: block; }}

  .click-overlay {{ position: absolute; inset: 0; pointer-events: none; z-index: 8; overflow: visible; }}
  .click-anchor {{ position: absolute; left: 270px; top: 422px; width: 0; height: 0; overflow: visible; }}
  .btn-flash {{
    position: absolute; left: 0; top: 0; width: 210px; height: 54px; border-radius: 16px;
    transform: translate(-50%, -50%) scale(0.92); opacity: 0;
    background: radial-gradient(ellipse at center, rgba(255,255,255,0.92) 0%, rgba(56,189,248,0.68) 46%, rgba(250,204,21,0.34) 76%, transparent 100%);
    box-shadow: 0 0 36px rgba(56,189,248,0.95), 0 0 64px rgba(250,204,21,0.65);
    border: 2.5px solid rgba(255,255,255,0.92);
  }}
  .ripple-ring {{
    position: absolute; left: 0; top: 0; width: 48px; height: 48px; border-radius: 999px;
    margin-left: -24px; margin-top: -24px; opacity: 0; border: 4.5px solid #38bdf8;
    box-shadow: 0 0 22px currentColor;
  }}
  #ripple-1 {{ border-color: #38bdf8; color: #38bdf8; }}
  #ripple-2 {{ border-color: #facc15; color: #facc15; }}
  #ripple-3 {{ border-color: #f472b6; color: #f472b6; }}
  .spark {{ position: absolute; left: 0; top: 0; border-radius: 999px; opacity: 0; }}
  .click-toast {{
    position: absolute; left: 0; top: -24px; transform: translate(-50%, -50%) scale(0.5); opacity: 0;
    white-space: nowrap; padding: 7px 18px; border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8 0%, #a78bfa 50%, #f472b6 100%);
    color: #fff; font-size: 21px; font-weight: 900; border: 2px solid rgba(255,255,255,0.88);
    box-shadow: 0 10px 28px rgba(167,139,250,0.68);
  }}
  .click-cursor {{
    position: absolute; left: -8px; top: -6px; width: 64px; height: 64px; opacity: 0;
    transform-origin: 8px 6px;
    filter: drop-shadow(0 8px 14px rgba(0,0,0,0.72)) drop-shadow(0 0 12px rgba(56,189,248,0.75));
  }}
  .founder-avatar-wrap {{
    position: absolute; right: -26px; bottom: -32px;
    width: 158px; height: 158px; border-radius: 999px; padding: 5px;
    background: linear-gradient(135deg, #facc15 0%, #38bdf8 52%, #f472b6 100%);
    box-shadow: 0 18px 44px rgba(0,0,0,0.82), 0 0 36px rgba(56,189,248,0.48);
    z-index: 12;
  }}
  .founder-avatar-inner {{ width: 100%; height: 100%; border-radius: 999px; overflow: hidden; background: #0f172a; }}
  .founder-avatar {{ width: 100%; height: 100%; object-fit: cover; object-position: 54% 22%; display: block; }}

  .right-col {{ display: flex; flex-direction: column; align-items: flex-start; text-align: left; gap: 18px; }}
  .right-col h2 {{ font-size: 56px; font-weight: 900; line-height: 1.06; letter-spacing: -0.02em; }}
  .right-col p {{ font-size: 27px; color: #dbeafe; line-height: 1.32; max-width: 720px; }}
  .cta-pill {{
    display: inline-block; background: #facc15; color: #070b14;
    font-size: 40px; font-weight: 900; padding: 16px 46px; border-radius: 22px;
    box-shadow: 0 20px 52px rgba(250,204,21,0.38); margin-top: 4px;
  }}
  .social-row {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: 4px; }}
  .soc-chip {{
    padding: 8px 20px; border-radius: 999px; font-size: 21px; font-weight: 800;
    background: rgba(255,255,255,0.09); border: 1.5px solid rgba(255,255,255,0.28); color: #fff;
  }}
  .align-stack {{ margin-top: 6px; display: flex; flex-direction: column; align-items: flex-start; gap: 10px; }}
  .align-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 9px; }}
  .align-label {{ font-size: 18px; font-weight: 800; color: #cbd5e1; text-transform: uppercase; letter-spacing: 0.06em; }}
  .align-chip {{ display: inline-flex; padding: 6px 14px; border-radius: 12px; font-size: 19px; font-weight: 800; border: 2px solid; }}
  .align-chip.b {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.n {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.c {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.s {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .align-chip.w {{ background: rgba(244,114,182,0.18); border-color: rgba(244,114,182,0.82); color: #f9a8d4; }}
  .cta-credit {{
    margin-top: 6px; display: inline-block; padding: 7px 22px; border-radius: 999px;
    background: rgba(56,189,248,0.16); border: 1.5px solid rgba(96,239,255,0.72);
    font-size: 22px; font-weight: 800; color: #60efff;
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1920" data-height="1080">
  <div class="top-bar"></div>
  <div class="hud-top">
    <div class="hud-pill"><span class="hud-mod">MÓDULO {safe_mod}</span> · {safe_title}</div>
    <div class="yt-pill-top">youtube.com/@jovenesstem</div>
  </div>

  <div class="grid">
    <div class="site-stage" id="site-stage">
      <div class="site-glow" id="site-glow"></div>
      <div class="site-browser" id="site-browser">
        <div class="site-chrome">
          <span class="sdot" style="background:#ff6b5e"></span>
          <span class="sdot" style="background:#facc15"></span>
          <span class="sdot" style="background:#34d399"></span>
          <span class="surl">jovenesstem.com</span>
        </div>
        <div class="site-img-clip">
          <img class="site-img" src="./jovenesstem_hero.jpg" alt="" />
        </div>
      </div>
      <div class="click-overlay">
        <div class="click-anchor">
          <div class="btn-flash" id="btn-flash"></div>
          <div class="ripple-ring" id="ripple-1"></div>
          <div class="ripple-ring" id="ripple-2"></div>
          <div class="ripple-ring" id="ripple-3"></div>
          {"".join(spark_nodes)}
          <div class="click-toast" id="click-toast">¡GRATIS! ✨</div>
          <div class="click-cursor" id="click-cursor">
            <svg viewBox="0 0 64 64" width="64" height="64" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="curGrad" x1="8" y1="6" x2="48" y2="54" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="#ffffff"/>
                  <stop offset="65%" stop-color="#e0f2fe"/>
                  <stop offset="100%" stop-color="#bae6fd"/>
                </linearGradient>
              </defs>
              <path d="M8 6L52 29L32 34L24 54L8 6Z" fill="url(#curGrad)" stroke="#0f172a" stroke-width="3.6" stroke-linejoin="round"/>
              <path d="M13 13L38 26.5L27 29.3L22.5 40.5L13 13Z" fill="#ffffff" fill-opacity="0.55"/>
            </svg>
          </div>
        </div>
      </div>
      <div class="founder-avatar-wrap" id="founder-avatar">
        <div class="founder-avatar-inner">
          <img class="founder-avatar" src="./alberto_portrait.jpg" alt="" />
        </div>
      </div>
    </div>

    <div class="right-col">
      <h2>Certifícate como JovenSTEM</h2>
      <p>Valida lo que aprendiste hoy con el tutor de IA 100% gratis.</p>
      <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
      <div class="social-row">
        <span class="soc-chip">YouTube · @jovenesstem</span>
        <span class="soc-chip">Instagram · @jovenesstem</span>
      </div>
      <div class="align-stack">
        <div class="align-row">
          <span class="align-label">Basado en</span>
          <span class="align-chip b">Bluebook · Alberto Yépiz</span>
        </div>
        <div class="align-row">
          <span class="align-label">Alineado a</span>
          <span class="align-chip n">NGSS</span>
          <span class="align-chip c">CSTA K-12</span>
          <span class="align-chip s">SEP CONOCER · EC0049</span>
          <span class="align-chip w">Open Badges 3.0 · W3C</span>
        </div>
      </div>
      <div class="cta-credit">Creado por yepzhi.com</div>
    </div>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo("#site-stage", {{ rotateY: -14, rotateX: 9, y: 26, scale: 0.90, opacity: 0 }}, {{ rotateY: 8, rotateX: -3, y: 0, scale: 1, opacity: 1, duration: 0.78, ease: "power2.out" }}, 0.12);
  tl.fromTo("#site-glow", {{ opacity: 0.18, scale: 0.96 }}, {{ opacity: 0.48, scale: 1.02, duration: 0.78, ease: "power2.out" }}, 0.16);
  tl.fromTo("#click-cursor", {{ x: 360, y: 120, scale: 1.25, rotation: 18, opacity: 0 }}, {{ x: 0, y: 0, scale: 1.0, rotation: 0, opacity: 1, duration: 0.75, ease: "power3.out" }}, {max(0.45, t_click - 0.85):.2f});
  tl.fromTo("#btn-flash", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 0.55, scale: 1.02, duration: 0.24, ease: "power2.out" }}, {max(0.3, t_click - 0.26):.2f});
  tl.to("#click-cursor", {{ scale: 0.74, y: 7, rotation: -10, duration: 0.09, ease: "power2.in" }}, {t_click:.2f});
  tl.to("#click-cursor", {{ scale: 1.06, y: -2, rotation: 2, duration: 0.28, ease: "back.out(2.2)" }}, {t_click + 0.09:.2f});
  tl.to("#site-stage", {{ scale: 0.945, rotateX: 8, rotateY: -6, y: 8, duration: 0.11, ease: "power2.in" }}, {t_click:.2f});
  tl.to("#site-stage", {{ scale: 1.032, rotateX: -4, rotateY: 7, y: -4, duration: 0.58, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.11:.2f});
  tl.to("#site-stage", {{ scale: 1.0, rotateY: 5, rotateX: -2, y: 0, duration: {max(1.5, dur - t_click - 0.8):.2f}, ease: "sine.inOut" }}, {t_click + 0.75:.2f});
  tl.to("#site-glow", {{ opacity: 0.95, scale: 1.07, duration: 0.16, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#site-glow", {{ opacity: 0.58, scale: 1.02, duration: 1.1, ease: "power2.out" }}, {t_click + 0.22:.2f});
  tl.to("#site-browser", {{ borderColor: "#facc15", duration: 0.14, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#site-browser", {{ borderColor: "#38bdf8", duration: 0.85, ease: "sine.inOut" }}, {t_click + 0.35:.2f});
  tl.to("#btn-flash", {{ opacity: 1, scale: 1.16, duration: 0.12, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#btn-flash", {{ opacity: 0, scale: 1.38, duration: 0.52, ease: "power2.out" }}, {t_click + 0.14:.2f});
  tl.fromTo("#ripple-1", {{ scale: 0.35, opacity: 1 }}, {{ scale: 4.5, opacity: 0, duration: 0.68, ease: "power2.out" }}, {t_click:.2f});
  tl.fromTo("#ripple-2", {{ scale: 0.30, opacity: 0.98 }}, {{ scale: 4.1, opacity: 0, duration: 0.72, ease: "power2.out" }}, {t_click + 0.07:.2f});
  tl.fromTo("#ripple-3", {{ scale: 0.25, opacity: 0.95 }}, {{ scale: 3.7, opacity: 0, duration: 0.74, ease: "power2.out" }}, {t_click + 0.14:.2f});
  {chr(10).join("  " + x for x in spark_tweens)}
  tl.fromTo("#click-toast", {{ y: 4, scale: 0.45, opacity: 0 }}, {{ y: -58, scale: 1.05, opacity: 1, duration: 0.42, ease: "back.out(2.0)" }}, {t_click + 0.06:.2f});
  tl.fromTo("#founder-avatar", {{ scale: 0.22, opacity: 0, rotation: -14 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.68, ease: "back.out(1.8)" }}, {t_click + 0.20:.2f});
  tl.fromTo("#cta-pill", {{ scale: 0.86, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.52, ease: "power2.out" }}, 0.45);
  tl.to("#cta-pill", {{ scale: 1.07, duration: 0.18, ease: "power2.out" }}, {t_click + 0.08:.2f});
  tl.to("#cta-pill", {{ scale: 1.0, duration: 0.42, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.26:.2f});
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    (hf_dir / "index.html").write_text(html_doc, encoding="utf-8")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    subprocess.run(
        [
            "npx", "--yes", "hyperframes", "render", str(hf_dir),
            "-o", str(out_mp4), "-f", str(fps), "-q", "standard",
        ],
        check=True,
        env=hf_env,
    )
    return out_mp4 if out_mp4.exists() else None
