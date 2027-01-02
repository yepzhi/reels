#!/usr/bin/env python3
"""
engine/render_07_reel1_showcase_suite.py — Suite comparativa de 4 estilos radicalmente distintos
a 60 fps nativos para `0.7_reel1` (*Neosys Aeon*), todos bajo el mismo guion humano conversacional
(`+3%`) y el mismo HUD / subtítulos +30% / márgenes -10% / CTA 3D `gold_standard_v4_final`:

  v3 -> exportar/0.7_reel1_v3_wow_threejs.mp4        (Stack WOW Viral: HyperFrames + Three.js/GLSL 3D + 8 golpes GSAP)
  v4 -> exportar/0.7_reel1_v4_vox_editorial.mp4      (Periodismo Visual Vox/NYT: papel crema, tinta, marcador, sello y barras)
  v5 -> exportar/0.7_reel1_v5_apple_keynote.mp4      (Apple Keynote / Linear: tipografía monumental 110-145px + Bento Grid 3D)
  v6 -> exportar/0.7_reel1_v6_shader_ocean_light.mp4 (Metáfora GLSL 60fps: tormenta en el mar -> nubes abriendo + god-rays)

Uso:
  .venv/bin/python3 engine/render_07_reel1_showcase_suite.py --variant all
  .venv/bin/python3 engine/render_07_reel1_showcase_suite.py --variant v3
"""
import argparse
import html
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
MOTION_PY = ROOT / ".venv_motion" / "bin" / "python3"
GSAP_VENDOR = ROOT / "engine" / "vendor" / "gsap.min.js"
THREE_VENDOR = ROOT / "engine" / "vendor" / "three.min.js"
BRAND_HERO = ROOT / "engine" / "brand_assets" / "jovenesstem_hero.jpg"
BRAND_PORTRAIT = ROOT / "engine" / "brand_assets" / "alberto_portrait.jpg"

sys.path.insert(0, str(ROOT / "engine"))
from dark_editorial_hybrid_builder import _chunk_vtt_bold, _svg_youtube_dark
from light_editorial_builder import _parse_vtt_cues
from render_07_reel1_human_demo import HUMAN_SCRIPT, ensure_tts, find_cue_time, get_dur
from sfx_engine import mix_audio_with_sfx

FPS = 60


def run(cmd: list[str], label: str, env=None):
    print(f"\n==> {label}", flush=True)
    subprocess.run(cmd, check=True, env=env)


def _shared_gold_css(cap_shadow: str, is_light: bool = False) -> str:
    hud_bg = "rgba(17, 24, 39, 0.88)" if is_light else "rgba(7, 11, 20, 0.78)"
    scrim_t = (
        "linear-gradient(180deg, rgba(245,239,226,0.92) 0%, rgba(245,239,226,0.35) 62%, transparent 100%)"
        if is_light
        else "linear-gradient(180deg, rgba(4,7,15,0.74) 0%, rgba(4,7,15,0.22) 60%, transparent 100%)"
    )
    scrim_b = (
        "linear-gradient(0deg, rgba(17,24,39,0.78) 0%, rgba(17,24,39,0.26) 52%, transparent 100%)"
        if is_light
        else "linear-gradient(0deg, rgba(4,7,15,0.88) 0%, rgba(4,7,15,0.38) 58%, transparent 100%)"
    )
    return f"""
  .scrim-t {{ position: absolute; top: 0; left: 0; right: 0; height: 390px; pointer-events: none; z-index: 40; background: {scrim_t}; }}
  .scrim-b {{ position: absolute; bottom: 0; left: 0; right: 0; height: 580px; pointer-events: none; z-index: 40; background: {scrim_b}; }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.16); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #facc15, #38bdf8); }}
  .hud-top {{ position: absolute; top: 252px; left: 54px; right: 54px; display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90; }}
  .hud-pill {{
    padding: 12px 26px; border-radius: 999px; background: {hud_bg};
    border: 2.5px solid rgba(250, 204, 21, 0.90);
    box-shadow: 0 8px 26px rgba(0,0,0,0.45);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em; white-space: nowrap;
  }}
  .hud-mod {{ color: #facc15; margin-right: 4px; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}
  .yt-scene {{
    position: absolute; inset: 0; z-index: 55; opacity: 0;
    background: radial-gradient(920px 760px at 42% 34%, #4f1d2e 0%, #170d1f 58%, #05060e 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 310px 62px 460px; text-align: center; perspective: 1300px;
  }}
  .dyt-card {{
    width: 880px; background: rgba(10,18,36,0.90); border-radius: 38px; padding: 54px 42px;
    border: 2.5px solid rgba(255,107,94,0.48); box-shadow: 0 36px 80px rgba(0,0,0,0.68);
    display: flex; flex-direction: column; align-items: center; gap: 22px; transform-style: preserve-3d;
  }}
  .dyt-kicker {{ padding: 8px 24px; border-radius: 999px; border: 2px solid #ff6b5e; color: #ff8a80; font-size: 21px; font-weight: 900; letter-spacing: 0.12em; margin-bottom: 18px; }}
  .dyt-pill {{ padding: 13px 32px; border-radius: 999px; background: rgba(255,107,94,0.18); border: 2px solid rgba(255,107,94,0.55); color: #fecaca; font-size: 28px; font-weight: 800; }}
  .dyt-channel {{ font-size: 30px; font-weight: 900; color: #ffffff; letter-spacing: 0.02em; padding: 10px 28px; border-radius: 999px; background: rgba(255,255,255,0.09); border: 1.5px solid rgba(255,255,255,0.28); }}
  .cta-scene {{
    position: absolute; inset: 0; z-index: 65; opacity: 0;
    background: radial-gradient(960px 840px at 50% 40%, #1d4ed8 0%, #0f172a 58%, #04070f 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 310px 46px 430px; text-align: center; perspective: 1300px;
  }}
  .site-stage {{ position: relative; width: 840px; margin-bottom: 22px; transform-style: preserve-3d; }}
  .site-glow {{ position: absolute; inset: -16px; border-radius: 34px; z-index: 0; pointer-events: none; background: linear-gradient(135deg, #38bdf8, #a78bfa, #f472b6, #facc15, #34d399); filter: blur(22px); opacity: 0.34; transform: translateZ(-24px); }}
  .site-browser {{ position: relative; z-index: 2; width: 100%; border-radius: 24px; background: #0b1222; border: 2.5px solid rgba(56, 189, 248, 0.82); box-shadow: 0 34px 78px rgba(0, 0, 0, 0.78), 0 0 46px rgba(56, 189, 248, 0.28); }}
  .site-chrome {{ height: 38px; padding: 0 16px; background: rgba(15, 23, 42, 0.96); border-radius: 22px 22px 0 0; border-bottom: 1px solid rgba(148, 163, 184, 0.22); display: flex; align-items: center; gap: 8px; }}
  .sdot {{ width: 11px; height: 11px; border-radius: 50%; }}
  .surl {{ margin-left: 10px; padding: 3px 14px; border-radius: 999px; background: rgba(7, 11, 20, 0.85); color: #7dd3fc; font-family: monospace; font-size: 16px; font-weight: 700; }}
  .site-viewport {{ position: relative; width: 100%; height: 420px; overflow: visible; }}
  .site-img-clip {{ width: 100%; height: 100%; overflow: hidden; border-radius: 0 0 21px 21px; }}
  .site-img {{ width: 100%; height: 420px; object-fit: cover; object-position: center top; display: block; }}
  .click-overlay {{ position: absolute; inset: 0; pointer-events: none; z-index: 8; overflow: visible; }}
  .click-anchor {{ position: absolute; left: 252px; top: 397px; width: 0; height: 0; overflow: visible; }}
  .btn-flash {{ position: absolute; left: 0; top: 0; width: 196px; height: 50px; border-radius: 16px; transform: translate(-50%, -50%) scale(0.92); opacity: 0; background: radial-gradient(ellipse at center, rgba(255,255,255,0.92) 0%, rgba(56,189,248,0.68) 46%, rgba(250,204,21,0.34) 76%, transparent 100%); box-shadow: 0 0 36px rgba(56,189,248,0.95), 0 0 64px rgba(250,204,21,0.65); border: 2.5px solid rgba(255,255,255,0.92); }}
  .ripple-ring {{ position: absolute; left: 0; top: 0; width: 46px; height: 46px; border-radius: 999px; margin-left: -23px; margin-top: -23px; opacity: 0; border: 4.5px solid #38bdf8; box-shadow: 0 0 22px currentColor; }}
  #ripple-1 {{ border-color: #38bdf8; color: #38bdf8; }} #ripple-2 {{ border-color: #facc15; color: #facc15; }} #ripple-3 {{ border-color: #f472b6; color: #f472b6; }}
  .spark {{ position: absolute; left: 0; top: 0; border-radius: 999px; opacity: 0; }}
  .click-toast {{ position: absolute; left: 0; top: -24px; transform: translate(-50%, -50%) scale(0.5); opacity: 0; white-space: nowrap; padding: 7px 18px; border-radius: 999px; background: linear-gradient(90deg, #38bdf8 0%, #a78bfa 50%, #f472b6 100%); color: #fff; font-size: 21px; font-weight: 900; border: 2px solid rgba(255,255,255,0.88); box-shadow: 0 10px 28px rgba(167,139,250,0.68), 0 0 18px rgba(56,189,248,0.55); }}
  .click-cursor {{ position: absolute; left: -8px; top: -6px; width: 64px; height: 64px; opacity: 0; transform-origin: 8px 6px; filter: drop-shadow(0 8px 14px rgba(0,0,0,0.72)); }}
  .founder-avatar-wrap {{ position: absolute; right: -22px; bottom: -32px; width: 156px; height: 156px; border-radius: 999px; padding: 5px; background: linear-gradient(135deg, #facc15 0%, #38bdf8 52%, #f472b6 100%); box-shadow: 0 18px 44px rgba(0,0,0,0.82), 0 0 36px rgba(56,189,248,0.48); z-index: 12; }}
  .founder-avatar-inner {{ width: 100%; height: 100%; border-radius: 999px; overflow: hidden; background: #0f172a; }}
  .founder-avatar {{ width: 100%; height: 100%; object-fit: cover; object-position: 54% 22%; display: block; }}
  .cta-scene h2 {{ font-size: 52px; font-weight: 900; margin-top: 10px; margin-bottom: 8px; letter-spacing: -0.02em; color: #ffffff; }}
  .cta-scene p {{ font-size: 26px; color: #dbeafe; margin-bottom: 14px; max-width: 760px; }}
  .cta-pill {{ display: inline-block; background: #facc15; color: #070b14; font-size: 39px; font-weight: 900; padding: 16px 46px; border-radius: 22px; box-shadow: 0 20px 52px rgba(250,204,21,0.38); }}
  .ig-tag {{ margin-top: 12px; font-size: 22px; font-weight: 700; color: #ffffff; }}
  .align-stack {{ margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 8px; max-width: 960px; }}
  .align-row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 8px; }}
  .align-label {{ font-size: 18px; font-weight: 800; color: #cbd5e1; text-transform: uppercase; letter-spacing: 0.06em; margin-right: 2px; }}
  .align-chip {{ display: inline-flex; padding: 6px 14px; border-radius: 12px; font-size: 19px; font-weight: 800; border: 2px solid; }}
  .align-chip.b {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.n {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.c {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.s {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .align-chip.w {{ background: rgba(244,114,182,0.18); border-color: rgba(244,114,182,0.82); color: #f9a8d4; }}
  .cta-credit {{ margin-top: 10px; display: inline-block; padding: 7px 22px; border-radius: 999px; background: rgba(56,189,248,0.16); border: 1.5px solid rgba(96,239,255,0.72); font-size: 23px; font-weight: 800; color: #60efff; }}
  .captions-box {{ position: absolute; left: 48px; right: 48px; bottom: 340px; height: 190px; z-index: 88; pointer-events: none; }}
  .caption-text {{ position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; font-size: 60px; font-weight: 900; line-height: 1.16; letter-spacing: -0.015em; color: #ffffff; opacity: 0; }}
  .caption-text .cw {{ display: inline-block; padding: 2px 10px; border-radius: 12px; margin: 0 2px; color: #ffffff; text-shadow: {cap_shadow}; }}
  .footer-brand {{ position: absolute; left: 0; right: 0; bottom: 248px; text-align: center; font-size: 25px; font-weight: 700; color: #e2e8f0; letter-spacing: 0.03em; text-shadow: 0 4px 16px rgba(0,0,0,0.85); z-index: 82; }}
  .footer-yepzhi {{ color: #60efff; font-weight: 800; text-shadow: 0 0 16px rgba(56,189,248,0.85); }}
"""


def _shared_chrome_html(timer_nodes: list[str], cap_nodes: list[str], spark_nodes: list[str]) -> tuple[str, str]:
    hud_html = f"""
  <div class="scrim-t"></div>
  <div class="scrim-b"></div>
  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>
  <div class="hud-top">
    <div class="hud-pill"><span class="hud-mod">MÓDULO 0.7</span> · Neosys Aeon</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.72)" stroke="rgba(255,255,255,0.22)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>"""
    tail_html = f"""
  <section class="yt-scene" id="scene-yt">
    <div class="dyt-kicker">CLASE COMPLETA</div>
    <div class="dyt-card" id="yt-card">
      <div>{_svg_youtube_dark()}</div>
      <h2 style="font-size:58px;font-weight:900;color:#fff;">Sigue explorando</h2>
      <div class="dyt-pill">Módulo completo en YouTube</div>
      <div class="dyt-channel">youtube.com/@jovenesstem</div>
    </div>
  </section>
  <section class="cta-scene" id="scene-cta">
    <div class="site-stage" id="site-stage">
      <div class="site-glow" id="site-glow"></div>
      <div class="site-browser" id="site-browser">
        <div class="site-chrome">
          <span class="sdot" style="background:#ff6b5e"></span>
          <span class="sdot" style="background:#facc15"></span>
          <span class="sdot" style="background:#34d399"></span>
          <span class="surl">jovenesstem.com</span>
        </div>
        <div class="site-viewport"><div class="site-img-clip"><img class="site-img" src="./jovenesstem_hero.jpg" alt="" /></div></div>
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
              <defs><linearGradient id="curGrad" x1="8" y1="6" x2="48" y2="54" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#ffffff"/><stop offset="65%" stop-color="#e0f2fe"/><stop offset="100%" stop-color="#bae6fd"/></linearGradient></defs>
              <path d="M8 6L52 29L32 34L24 54L8 6Z" fill="url(#curGrad)" stroke="#0f172a" stroke-width="3.6" stroke-linejoin="round"/>
              <path d="M13 13L38 26.5L27 29.3L22.5 40.5L13 13Z" fill="#ffffff" fill-opacity="0.55"/>
            </svg>
          </div>
        </div>
      </div>
      <div class="founder-avatar-wrap" id="founder-avatar"><div class="founder-avatar-inner"><img class="founder-avatar" src="./alberto_portrait.jpg" alt="" /></div></div>
    </div>
    <h2>Certifícate como JovenSTEM</h2>
    <p>Valida lo que aprendiste hoy con el tutor de IA gratis</p>
    <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
    <div class="ig-tag">Síguenos en Instagram · @jovenesstem</div>
    <div class="align-stack">
      <div class="align-row"><span class="align-label">Basado en</span><span class="align-chip b">Bluebook · Alberto Yépiz</span></div>
      <div class="align-row"><span class="align-label">Alineado a</span><span class="align-chip n">NGSS</span><span class="align-chip c">CSTA K-12</span><span class="align-chip s">SEP CONOCER · EC0049</span><span class="align-chip w">Open Badges 3.0 · W3C</span></div>
    </div>
    <div class="cta-credit">Creado por yepzhi.com</div>
  </section>
  <div class="captions-box">{"".join(cap_nodes)}</div>
  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>"""
    return hud_html, tail_html


def _build_common_assets(cues: list, dur: float, t_yt: float, t_cta: float, t_click: float):
    total_int = max(1, int(round(dur)))
    timer_nodes, timer_tweens = [], []
    for sec_left in range(total_int, -1, -1):
        show_t = round(max(0.0, dur - sec_left), 2)
        hide_t = round(min(dur + 0.2, show_t + 1.0), 2)
        timer_nodes.append(f'<span class="timer-num" id="tsec-{sec_left}">{sec_left}</span>')
        timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 1 }}, {show_t:.2f});')
        if sec_left > 0:
            timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 0 }}, {hide_t:.2f});')

    chunks = _chunk_vtt_bold(cues, max_words=4, max_chars=26)
    cap_shadow = "0 3px 0 rgba(4,7,15,0.96), 0 6px 18px rgba(0,0,0,0.92)"
    cap_nodes, cap_tweens = [], []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(dur, float(ch["end"])))
        words = list(ch["words"])
        joined = " ".join(words)
        fs_px = 68 if len(joined) <= 12 else (60 if len(joined) <= 22 else 54)
        spans = [f'<span class="cw" id="cap-{i}-w-{wi}">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        cap_nodes.append(f'<div class="caption-text" id="cap-{i}" style="font-size:{fs_px}px;">{" ".join(spans)}</div>')
        fi = min(0.10, (en - st) * 0.24)
        fo = min(0.09, (en - st) * 0.20)
        cap_tweens.append(f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 10, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: {fi:.3f}, ease: "power2.out" }}, {st:.3f});')
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            wd = span * (max(2, len(w)) / total_chars)
            cap_tweens.append(f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "#facc15", color: "#070b14", textShadow: "none", scale: 1.05, y: -2, duration: {min(0.08, wd*0.3):.3f}, ease: "power2.out" }}, {w_cur:.3f});')
            if wi < len(words) - 1:
                cap_tweens.append(f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "rgba(0,0,0,0)", color: "#ffffff", textShadow: "{cap_shadow}", scale: 1.0, y: 0, duration: 0.07 }}, {max(w_cur+0.06, w_cur+wd-0.02):.3f});')
            w_cur += wd
        cap_tweens.append(f'tl.to("#cap-{i}", {{ opacity: 0, y: -6, duration: {fo:.3f}, ease: "power2.in" }}, {max(st+fi, en-fo):.3f});')

    spark_colors = ["#facc15", "#38bdf8", "#34d399", "#f472b6", "#a78bfa", "#fb923c"]
    spark_nodes, spark_tweens = [], []
    for si in range(12):
        angle = (si * (2.0 * math.pi / 12.0)) - 0.35
        dist = 92 + (si % 3) * 38
        dx = round(math.cos(angle) * dist, 1)
        dy = round(math.sin(angle) * dist, 1)
        sz = 12 + (si % 3) * 4
        col = spark_colors[si % len(spark_colors)]
        spark_nodes.append(
            f'<span class="spark" id="spark-{si}" '
            f'style="width:{sz}px;height:{sz}px;margin-left:{-sz/2:.1f}px;margin-top:{-sz/2:.1f}px;'
            f'background:{col};box-shadow:0 0 18px {col}, 0 0 6px #ffffff;"></span>'
        )
        spark_tweens.append(f'tl.fromTo("#spark-{si}", {{ x: 0, y: 0, scale: 0.25, opacity: 0 }}, {{ x: {dx}, y: {dy}, scale: 1.25, opacity: 1, duration: 0.28, ease: "power3.out" }}, {t_click:.2f});')
        spark_tweens.append(f'tl.to("#spark-{si}", {{ x: {dx * 1.28:.1f}, y: {dy * 1.28 + 14:.1f}, scale: 0.08, opacity: 0, duration: 0.52, ease: "power2.in" }}, {t_click + 0.26:.2f});')

    shared_js = f"""
  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.2f}, ease: "none" }}, 0);
  tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur:.2f}, ease: "none" }}, 0);
  {chr(10).join("  " + x for x in timer_tweens)}
  {chr(10).join("  " + x for x in cap_tweens)}
  tl.fromTo("#scene-yt", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.62, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});
  tl.fromTo("#yt-card", {{ rotateY: -22, rotateX: 10, scale: 0.90 }}, {{ rotateY: 5, rotateX: -2, scale: 1, duration: 1.8, ease: "power2.out" }}, {t_yt - 0.05:.2f});
  tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.78, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});
  tl.fromTo("#site-stage", {{ rotateY: -16, rotateX: 10, y: 30, scale: 0.86, opacity: 0 }}, {{ rotateY: 7, rotateX: -3, y: 0, scale: 1, opacity: 1, duration: 0.82, ease: "power2.out" }}, {t_cta + 0.10:.2f});
  tl.fromTo("#site-glow", {{ opacity: 0.18, scale: 0.96 }}, {{ opacity: 0.48, scale: 1.02, duration: 0.80, ease: "power2.out" }}, {t_cta + 0.16:.2f});
  tl.fromTo("#click-cursor", {{ x: 340, y: 120, scale: 1.25, rotation: 18, opacity: 0 }}, {{ x: 0, y: 0, scale: 1.0, rotation: 0, opacity: 1, duration: 0.80, ease: "power3.out" }}, {t_cta + 0.65:.2f});
  tl.fromTo("#btn-flash", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 0.55, scale: 1.02, duration: 0.24, ease: "power2.out" }}, {t_click - 0.26:.2f});
  tl.to("#click-cursor", {{ scale: 0.74, y: 7, rotation: -10, duration: 0.09, ease: "power2.in" }}, {t_click:.2f});
  tl.to("#click-cursor", {{ scale: 1.06, y: -2, rotation: 2, duration: 0.28, ease: "back.out(2.2)" }}, {t_click + 0.09:.2f});
  tl.to("#click-cursor", {{ x: 26, y: 18, opacity: 0, duration: 0.45, ease: "power2.in" }}, {t_click + 1.15:.2f});
  tl.to("#site-stage", {{ scale: 0.945, rotateX: 9, rotateY: -7, y: 8, duration: 0.11, ease: "power2.in" }}, {t_click:.2f});
  tl.to("#site-stage", {{ scale: 1.035, rotateX: -4, rotateY: 6, y: -4, duration: 0.58, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.11:.2f});
  tl.to("#site-stage", {{ scale: 1.0, rotateY: -5, rotateX: 2.5, y: 0, duration: 4.3, ease: "sine.inOut" }}, {t_click + 0.75:.2f});
  tl.to("#site-glow", {{ opacity: 0.95, scale: 1.07, duration: 0.16, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#site-glow", {{ opacity: 0.58, scale: 1.02, duration: 1.1, ease: "power2.out" }}, {t_click + 0.22:.2f});
  tl.to("#site-browser", {{ borderColor: "#facc15", duration: 0.14, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#site-browser", {{ borderColor: "#38bdf8", duration: 0.85, ease: "sine.inOut" }}, {t_click + 0.35:.2f});
  tl.to("#btn-flash", {{ opacity: 1, scale: 1.16, duration: 0.12, ease: "power2.out" }}, {t_click:.2f});
  tl.to("#btn-flash", {{ opacity: 0, scale: 1.38, duration: 0.52, ease: "power2.out" }}, {t_click + 0.14:.2f});
  tl.fromTo("#ripple-1", {{ scale: 0.35, opacity: 1 }}, {{ scale: 4.4, opacity: 0, duration: 0.68, ease: "power2.out" }}, {t_click:.2f});
  tl.fromTo("#ripple-2", {{ scale: 0.30, opacity: 0.98 }}, {{ scale: 4.0, opacity: 0, duration: 0.72, ease: "power2.out" }}, {t_click + 0.07:.2f});
  tl.fromTo("#ripple-3", {{ scale: 0.25, opacity: 0.95 }}, {{ scale: 3.6, opacity: 0, duration: 0.74, ease: "power2.out" }}, {t_click + 0.14:.2f});
  {chr(10).join("  " + x for x in spark_tweens)}
  tl.fromTo("#click-toast", {{ y: 4, scale: 0.45, opacity: 0 }}, {{ y: -58, scale: 1.05, opacity: 1, duration: 0.42, ease: "back.out(2.0)" }}, {t_click + 0.06:.2f});
  tl.to("#click-toast", {{ y: -76, scale: 1.0, opacity: 0.96, duration: 1.6, ease: "sine.inOut" }}, {t_click + 0.50:.2f});
  tl.fromTo("#founder-avatar", {{ scale: 0.22, opacity: 0, rotation: -14 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.68, ease: "back.out(1.8)" }}, {t_click + 0.22:.2f});
  tl.fromTo("#cta-pill", {{ scale: 0.82, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.52, ease: "power2.out" }}, {t_cta + 0.55:.2f});
  tl.to("#cta-pill", {{ scale: 1.08, duration: 0.18, ease: "power2.out" }}, {t_click + 0.08:.2f});
  tl.to("#cta-pill", {{ scale: 1.0, duration: 0.42, ease: "elastic.out(1, 0.55)" }}, {t_click + 0.26:.2f});
"""
    return timer_nodes, cap_nodes, spark_nodes, cap_shadow, shared_js


def _html_v3_wow_threejs(dur: float, t: dict, cues: list) -> str:
    """V3: Stack WOW Viral — HyperFrames + Three.js/GLSL 3D + 8 golpes cinéticos GSAP."""
    tn, cn, sn, cs, shared_js = _shared_gold_assets_pack(cues, dur, t["yt"], t["cta"], t["click"])
    hud_html, tail_html = _shared_chrome_html(tn, cn, sn)
    b1, b2, b3, b4, b5, b6, b7, b8 = 0.05, 3.85, t["s2"], t["s2"] + 4.4, t["s3"], t["s3"] + 5.4, t["s4"], t["s4"] + 4.9

    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<script src="./three.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #050814; font-family: "Noto Sans", sans-serif; color: #f8fafc; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; perspective: 1300px; }}
  #bg3d {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 1; display: block; }}
  .beat {{ position: absolute; inset: 0; z-index: 15; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 365px 62px 540px; text-align: center; }}
  .tag {{ padding: 8px 24px; border-radius: 999px; font-size: 21px; font-weight: 900; letter-spacing: 0.12em; text-transform: uppercase; background: rgba(56,189,248,0.16); border: 2px solid rgba(56,189,248,0.75); color: #7dd3fc; margin-bottom: 20px; }}
  .tag.hot {{ background: rgba(244,63,94,0.18); border-color: #fb7185; color: #fda4af; }}
  .tag.gold {{ background: rgba(250,204,21,0.16); border-color: #facc15; color: #fde047; }}
  .big {{ font-size: 86px; font-weight: 900; line-height: 1.02; letter-spacing: -0.03em; text-shadow: 0 12px 44px rgba(0,0,0,0.68); }}
  .med {{ font-size: 54px; font-weight: 900; line-height: 1.12; letter-spacing: -0.02em; text-shadow: 0 10px 30px rgba(0,0,0,0.62); }}
  .glass {{ background: rgba(8, 15, 32, 0.72); border: 2px solid rgba(125,211,252,0.45); border-radius: 30px; padding: 36px 42px; box-shadow: 0 30px 70px rgba(0,0,0,0.58); width: 880px; }}
  .counter {{ font-size: 132px; font-weight: 900; color: #facc15; letter-spacing: -0.04em; text-shadow: 0 0 42px rgba(250,204,21,0.45); }}
  .stamp {{ display: inline-block; margin-top: 22px; padding: 14px 36px; border: 6px solid #fb7185; border-radius: 16px; color: #fda4af; font-size: 46px; font-weight: 900; letter-spacing: 0.08em; transform: rotate(-6deg); background: rgba(68,12,28,0.78); box-shadow: 0 0 36px rgba(244,63,94,0.45); }}
  .scanline {{ position: absolute; left: 30px; right: 30px; height: 6px; border-radius: 6px; background: linear-gradient(90deg, transparent, #facc15, #fb7185, transparent); box-shadow: 0 0 24px #fb7185; top: 40px; }}
  .chat-c {{ width: 860px; display: flex; flex-direction: column; gap: 20px; text-align: left; }}
  .cc {{ padding: 24px 30px; border-radius: 26px; font-size: 31px; font-weight: 800; background: rgba(11,18,36,0.82); border: 2px solid rgba(255,255,255,0.18); box-shadow: 0 20px 44px rgba(0,0,0,0.48); }}
  .cc.warn {{ border-color: #fb7185; color: #ffe4e6; align-self: flex-end; max-width: 740px; }}
  .cc.alg {{ border-color: #facc15; color: #fef3c7; text-align: center; font-size: 34px; }}
  .g-grid {{ width: 860px; display: flex; flex-direction: column; gap: 20px; margin-top: 20px; }}
  .g-bar {{ height: 34px; border-radius: 999px; background: rgba(255,255,255,0.10); overflow: hidden; }}
  .g-fill {{ height: 100%; transform-origin: left center; border-radius: 999px; }}
  .b-cards {{ width: 880px; display: flex; flex-direction: column; gap: 20px; }}
  .b-card {{ display: flex; align-items: center; gap: 24px; padding: 24px 30px; border-radius: 26px; background: rgba(8,18,36,0.82); border: 2.5px solid rgba(52,211,153,0.58); text-align: left; }}
  .b-num {{ font-size: 40px; font-weight: 900; color: #34d399; width: 70px; }}
  {_shared_gold_css(cs)}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  <canvas id="bg3d" width="1080" height="1920"></canvas>
  {hud_html}

  <section class="beat" id="b1">
    <div class="tag gold">11:00 PM · EN TU CELULAR</div>
    <div class="glass">
      <div class="med" style="margin-bottom:14px;">Un video viral</div>
      <div class="counter" id="cnt-viral">0.0M</div>
      <div style="font-size:28px;color:#cbd5e1;font-weight:700;">vistas antes de que puedas verificarlo</div>
    </div>
  </section>

  <section class="beat" id="b2">
    <div class="glass" style="position:relative;overflow:hidden;">
      <div class="scanline" id="scan-line"></div>
      <div class="tag hot">TITULAR PERFECTO</div>
      <div class="med">“Suena demasiado lógico para dudarlo”</div>
      <div class="stamp" id="stamp-unv">⚠ SIN VERIFICAR</div>
    </div>
  </section>

  <section class="beat" id="b3">
    <div class="tag">SOBRECARGA DE DATOS</div>
    <div class="big">∞ DATOS<br/><span style="color:#fb7185;">≠</span> CLARIDAD</div>
    <div class="glass" style="margin-top:34px;">
      <div style="display:flex;justify-content:space-between;font-size:26px;font-weight:900;margin-bottom:12px;"><span>Saturación de ruido</span><span style="color:#fb7185;">98%</span></div>
      <div class="g-bar"><div class="g-fill" id="sat-bar" style="background:linear-gradient(90deg,#f59e0b,#f43f5e);transform:scaleX(0.05);"></div></div>
    </div>
  </section>

  <section class="beat" id="b4">
    <div class="tag hot">BUCLE DE RETENCIÓN</div>
    <div class="chat-c">
      <div class="cc" id="c-wa">“Me lo mandaron por WhatsApp… pásalo”</div>
      <div class="cc warn" id="c-tk">“Tiene 1M de likes en TikTok, es obvio”</div>
      <div class="cc alg" id="c-al">ALGORITMO: retenerte &gt; informarte</div>
    </div>
  </section>

  <section class="beat" id="b5">
    <div class="tag hot">TRAMPA SILENCIOSA</div>
    <div class="big" style="font-size:74px;margin-bottom:26px;">RAZONAMIENTO<br/><span style="color:#facc15;">MOTIVADO</span></div>
    <svg width="780" height="260" viewBox="0 0 780 260">
      <rect x="190" y="105" width="400" height="58" rx="22" fill="rgba(139,92,246,0.35)" stroke="#a78bfa" stroke-width="5"/>
      <text x="390" y="143" text-anchor="middle" fill="#e9d5ff" font-size="27" font-weight="900">ESCUDO DEL EGO</text>
      <circle id="svg-ok" cx="290" cy="36" r="24" fill="#facc15"/>
      <text x="290" y="44" text-anchor="middle" fill="#070b14" font-size="22" font-weight="900">✓</text>
      <circle id="svg-no" cx="490" cy="36" r="24" fill="#38bdf8"/>
      <text x="490" y="44" text-anchor="middle" fill="#070b14" font-size="22" font-weight="900">?</text>
    </svg>
  </section>

  <section class="beat" id="b6">
    <div class="tag gold">SESGO DE CONFIRMACIÓN</div>
    <div class="glass g-grid">
      <div style="text-align:left;">
        <div style="display:flex;justify-content:space-between;font-size:28px;font-weight:900;margin-bottom:10px;"><span style="color:#fda4af;">DEFENDER MI EGO</span><span style="color:#fb7185;">92%</span></div>
        <div class="g-bar"><div class="g-fill" id="v3-ego" style="background:linear-gradient(90deg,#f59e0b,#f43f5e);transform:scaleX(0.15);"></div></div>
      </div>
      <div style="text-align:left;">
        <div style="display:flex;justify-content:space-between;font-size:28px;font-weight:900;margin-bottom:10px;"><span style="color:#7dd3fc;">VERDAD MEDIBLE</span><span style="color:#38bdf8;">18%</span></div>
        <div class="g-bar"><div class="g-fill" id="v3-ver" style="background:linear-gradient(90deg,#38bdf8,#34d399);transform:scaleX(0.85);"></div></div>
      </div>
    </div>
  </section>

  <section class="beat" id="b7">
    <div class="tag" style="border-color:#34d399;color:#6ee7b7;background:rgba(52,211,153,0.16);">DEBUG // TU MENTE</div>
    <div class="med" style="margin-bottom:24px;">Antes de programar una máquina,<br/><span style="color:#34d399;">depura tu criterio</span></div>
    <div class="glass" style="padding:26px;">
      <svg width="780" height="190" viewBox="0 0 780 190">
        <path id="w-noise" d="M20,95 Q60,15 100,145 T180,45 T260,155 T340,30 T420,160 T500,35 T580,150 T660,40 T760,95" fill="none" stroke="#fb7185" stroke-width="7" stroke-linecap="round"/>
        <path id="w-clean" d="M20,95 Q112,25 205,95 T390,95 T575,95 T760,95" fill="none" stroke="#34d399" stroke-width="8" stroke-linecap="round" opacity="0"/>
      </svg>
      <div id="w-lbl" style="font-size:26px;font-weight:900;color:#fda4af;margin-top:8px;">RUIDO → CALIBRANDO SEÑAL</div>
    </div>
  </section>

  <section class="beat" id="b8">
    <div class="tag gold">BRÚJULA METODOLÓGICA</div>
    <div class="b-cards">
      <div class="b-card" id="bc1"><div class="b-num">01</div><div><div style="font-size:33px;font-weight:900;">¿Quién lo dice?</div><div style="font-size:23px;color:#cbd5e1;">Fuente original, no reenvío</div></div></div>
      <div class="b-card" id="bc2"><div class="b-num">02</div><div><div style="font-size:33px;font-weight:900;">¿Qué evidencia tiene?</div><div style="font-size:23px;color:#cbd5e1;">Datos medibles, no likes</div></div></div>
      <div class="b-card" id="bc3"><div class="b-num">03</div><div><div style="font-size:33px;font-weight:900;">¿Puedes comprobarlo?</div><div style="font-size:23px;color:#cbd5e1;">Resiste buenas preguntas</div></div></div>
    </div>
  </section>

  {tail_html}
</div>
<script>
  // ── Escena 3D Three.js + Custom GLSL Shader determinístico (frame a frame) ──
  const canvas = document.getElementById("bg3d");
  const DUR = {dur:.2f};
  const T_S2 = {t["s2"]:.2f}, T_S3 = {t["s3"]:.2f}, T_S4 = {t["s4"]:.2f};
  let renderSceneAt = (sec) => {{}};

  function initThree() {{
    if (!window.THREE) return false;
    let renderer;
    try {{
      renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true }});
    }} catch (e) {{
      return false;
    }}
    renderer.setSize(1080, 1920, false);
    renderer.setPixelRatio(1);
    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(48, 1080 / 1920, 0.1, 100);
    cam.position.set(0, 0, 8.2);

    // Custom GLSL Nebula Background Shader
    const bgMat = new THREE.ShaderMaterial({{
      depthWrite: false,
      uniforms: {{
        uTime: {{ value: 0 }},
        uChaos: {{ value: 0 }},
        uClarity: {{ value: 0 }},
      }},
      vertexShader: `varying vec2 vUv; void main() {{ vUv = uv; gl_Position = vec4(position.xy, 0.999, 1.0); }}`,
      fragmentShader: `
        uniform float uTime, uChaos, uClarity;
        varying vec2 vUv;
        float hash(vec2 p) {{ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }}
        float noise(vec2 p) {{
          vec2 i = floor(p), f = fract(p);
          f = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y);
        }}
        void main() {{
          vec2 uv = (vUv - 0.5) * vec2(1.0, 1.77);
          float n1 = noise(uv * 2.8 + vec2(uTime * 0.12, -uTime * 0.08));
          float n2 = noise(uv * 5.2 - vec2(uTime * 0.18, uTime * 0.10));
          float nebula = n1 * 0.65 + n2 * 0.35;
          vec3 baseDark = vec3(0.03, 0.05, 0.11);
          vec3 warm = vec3(0.24, 0.14, 0.05);
          vec3 crimson = vec3(0.32, 0.05, 0.14);
          vec3 mint = vec3(0.04, 0.24, 0.20);
          vec3 col = mix(baseDark, warm, nebula * (1.0 - uChaos) * 0.9);
          col = mix(col, crimson, nebula * uChaos * 1.15);
          col = mix(col, mint, smoothstep(0.25, 0.95, nebula) * uClarity * 0.95);
          float vign = 1.0 - smoothstep(0.35, 1.28, length(uv * vec2(1.0, 0.65)));
          gl_FragColor = vec4(col * (0.55 + 0.65 * vign), 1.0);
        }}
      `,
    }});
    const bgQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), bgMat);
    bgQuad.frustumCulled = false;
    scene.add(bgQuad);

    // Core crystalline icosahedron + wireframe
    const heroGroup = new THREE.Group();
    const coreGeo = new THREE.IcosahedronGeometry(1.45, 2);
    const coreMesh = new THREE.Mesh(
      coreGeo,
      new THREE.MeshBasicMaterial({{ color: 0x0f1c36, transparent: true, opacity: 0.72 }})
    );
    const wireMesh = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.50, 2),
      new THREE.MeshBasicMaterial({{ color: 0xfacc15, wireframe: true, transparent: true, opacity: 0.38 }})
    );
    heroGroup.add(coreMesh, wireMesh);

    const ringCols = [0x38bdf8, 0xfacc15, 0x34d399];
    const rings = ringCols.map((c, i) => {{
      const rm = new THREE.Mesh(
        new THREE.TorusGeometry(2.15 + i * 0.42, 0.025, 12, 96),
        new THREE.MeshBasicMaterial({{ color: c, transparent: true, opacity: 0.55 }})
      );
      rm.rotation.set(0.6 + i * 0.7, i * 0.9, 0);
      heroGroup.add(rm);
      return rm;
    }});
    scene.add(heroGroup);

    // 1400 3D particles shifting from chaotic vortex -> ordered geodesic sphere
    const N = 1400;
    const pChaos = new Float32Array(N * 3);
    const pOrder = new Float32Array(N * 3);
    const pCur = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {{
      const a = i * 2.3999632;
      const rC = 1.6 + ((i * 73) % 100) / 100 * 4.2;
      pChaos[i*3] = Math.cos(a) * rC;
      pChaos[i*3+1] = (((i * 41) % 200) / 100 - 1.0) * 5.6;
      pChaos[i*3+2] = Math.sin(a) * rC;
      const phi = Math.acos(1 - 2 * (i + 0.5) / N);
      const theta = Math.PI * (1 + Math.sqrt(5)) * i;
      const rO = 2.65;
      pOrder[i*3] = rO * Math.sin(phi) * Math.cos(theta);
      pOrder[i*3+1] = rO * Math.cos(phi);
      pOrder[i*3+2] = rO * Math.sin(phi) * Math.sin(theta);
    }}
    const pGeo = new THREE.BufferGeometry();
    pGeo.setAttribute("position", new THREE.BufferAttribute(pCur, 3));
    const pMat = new THREE.PointsMaterial({{ color: 0xfde047, size: 0.065, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending }});
    const pts = new THREE.Points(pGeo, pMat);
    scene.add(pts);

    renderSceneAt = (sec) => {{
      const u = Math.max(0, Math.min(1, sec / Math.max(1, DUR)));
      const chaos = sec < T_S2 ? 0.15 : (sec < T_S4 ? Math.min(1.0, (sec - T_S2) / 3.0) : Math.max(0.0, 1.0 - (sec - T_S4) / 3.2));
      const clarity = sec < T_S4 ? 0.0 : Math.min(1.0, (sec - T_S4) / 4.0);
      bgMat.uniforms.uTime.value = sec;
      bgMat.uniforms.uChaos.value = chaos;
      bgMat.uniforms.uClarity.value = clarity;

      const mixOrder = clarity;
      const posAttr = pGeo.getAttribute("position");
      for (let i = 0; i < N; i++) {{
        const sw = sec * (0.28 + chaos * 0.45);
        const cx = pChaos[i*3] * Math.cos(sw * 0.18) - pChaos[i*3+2] * Math.sin(sw * 0.18);
        const cz = pChaos[i*3] * Math.sin(sw * 0.18) + pChaos[i*3+2] * Math.cos(sw * 0.18);
        const cy = pChaos[i*3+1] + Math.sin(sec * 1.1 + i * 0.05) * 0.25 * chaos;
        posAttr.array[i*3] = cx * (1 - mixOrder) + pOrder[i*3] * mixOrder;
        posAttr.array[i*3+1] = cy * (1 - mixOrder) + pOrder[i*3+1] * mixOrder;
        posAttr.array[i*3+2] = cz * (1 - mixOrder) + pOrder[i*3+2] * mixOrder;
      }}
      posAttr.needsUpdate = true;
      pMat.color.setHex(clarity > 0.45 ? 0x34d399 : (chaos > 0.5 ? 0xfb7185 : 0xfde047));
      wireMesh.material.color.setHex(clarity > 0.45 ? 0x34d399 : (chaos > 0.5 ? 0xfb7185 : 0xfacc15));

      heroGroup.rotation.set(sec * 0.16, sec * 0.28, 0);
      heroGroup.position.y = Math.sin(sec * 0.9) * 0.22;
      rings.forEach((rm, idx) => {{ rm.rotation.z = sec * (0.35 + idx * 0.18) * (idx % 2 === 0 ? 1 : -1); }});
      pts.rotation.y = sec * 0.14;
      cam.position.x = Math.sin(sec * 0.24) * 0.85;
      cam.position.y = Math.cos(sec * 0.19) * 0.45;
      cam.position.z = 8.4 - Math.sin(u * Math.PI) * 1.4;
      cam.lookAt(0, 0, 0);
      renderer.render(scene, cam);
    }};
    return true;
  }}

  if (!initThree()) {{
    const ctx = canvas.getContext("2d");
    renderSceneAt = (sec) => {{
      const g = ctx.createRadialGradient(540, 820, 80, 540, 960, 1200);
      g.addColorStop(0, sec > T_S4 ? "#0f473a" : (sec > T_S2 ? "#4a1228" : "#2d2010"));
      g.addColorStop(1, "#050814");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 1080, 1920);
      ctx.fillStyle = "rgba(250,204,21,0.45)";
      for (let i = 0; i < 90; i++) {{
        const a = i * 0.7 + sec * 0.35;
        ctx.beginPath();
        ctx.arc(540 + Math.cos(a) * (120 + i * 5), 960 + Math.sin(a * 1.3) * (180 + i * 6), 3, 0, 6.28);
        ctx.fill();
      }}
    }};
  }}

  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true, onUpdate: () => renderSceneAt(tl.time()) }});
  const _origSeek = tl.seek.bind(tl);
  tl.seek = function(pos, sup) {{ const r = _origSeek(pos, sup); renderSceneAt(tl.time()); return r; }};
  {shared_js}

  // 8 golpes visuales GSAP sincronizados (cada 3–5 s)
  const viralObj = {{ v: 0 }};
  tl.fromTo("#b1", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "expo.out" }}, {b1:.2f});
  tl.to(viralObj, {{ v: 2.4, duration: 2.4, ease: "power2.out", onUpdate: () => {{ document.getElementById("cnt-viral").textContent = viralObj.v.toFixed(1) + "M"; }} }}, {b1 + 0.25:.2f});
  tl.to("#b1", {{ opacity: 0, y: -40, duration: 0.35 }}, {b2 - 0.28:.2f});

  tl.fromTo("#b2", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.42, ease: "expo.out" }}, {b2:.2f});
  tl.fromTo("#scan-line", {{ y: 0 }}, {{ y: 270, duration: 1.5, ease: "power1.inOut", repeat: 1, yoyo: true }}, {b2 + 0.2:.2f});
  tl.fromTo("#stamp-unv", {{ scale: 2.2, opacity: 0, rotation: -18 }}, {{ scale: 1, opacity: 1, rotation: -6, duration: 0.36, ease: "back.out(2.0)" }}, {b2 + 0.95:.2f});
  tl.to("#b2", {{ opacity: 0, scale: 1.08, duration: 0.35 }}, {b3 - 0.28:.2f});

  tl.fromTo("#b3", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.44, ease: "expo.out" }}, {b3:.2f});
  tl.to("#sat-bar", {{ scaleX: 0.98, duration: 1.5, ease: "power2.out" }}, {b3 + 0.45:.2f});
  tl.to("#b3", {{ opacity: 0, x: -50, duration: 0.35 }}, {b4 - 0.28:.2f});

  tl.fromTo("#b4", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.30 }}, {b4:.2f});
  tl.fromTo("#c-wa", {{ x: -80, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {b4 + 0.15:.2f});
  tl.fromTo("#c-tk", {{ x: 80, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {b4 + 1.05:.2f});
  tl.fromTo("#c-al", {{ scale: 0.78, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.50, ease: "back.out(1.7)" }}, {b4 + 1.95:.2f});
  tl.to("#b4", {{ opacity: 0, y: -36, duration: 0.35 }}, {b5 - 0.28:.2f});

  tl.fromTo("#b5", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "expo.out" }}, {b5:.2f});
  tl.to("#svg-ok", {{ attr: {{ cy: 215 }}, duration: 1.2, ease: "power2.inOut" }}, {b5 + 0.8:.2f});
  tl.to("#svg-no", {{ attr: {{ cx: 690, cy: 18 }}, opacity: 0.3, duration: 1.1, ease: "power2.out" }}, {b5 + 1.2:.2f});
  tl.to("#b5", {{ opacity: 0, duration: 0.35 }}, {b6 - 0.28:.2f});

  tl.fromTo("#b6", {{ opacity: 0, y: 34 }}, {{ opacity: 1, y: 0, duration: 0.42, ease: "expo.out" }}, {b6:.2f});
  tl.to("#v3-ego", {{ scaleX: 0.92, duration: 1.2, ease: "power2.out" }}, {b6 + 0.35:.2f});
  tl.to("#v3-ver", {{ scaleX: 0.18, duration: 1.2, ease: "power2.out" }}, {b6 + 0.35:.2f});
  tl.to("#b6", {{ opacity: 0, duration: 0.35 }}, {b7 - 0.28:.2f});

  tl.fromTo("#b7", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "expo.out" }}, {b7:.2f});
  tl.to("#w-noise", {{ opacity: 0.12, duration: 1.1 }}, {b7 + 1.35:.2f});
  tl.to("#w-clean", {{ opacity: 1, duration: 1.1 }}, {b7 + 1.35:.2f});
  tl.to("#b7", {{ opacity: 0, duration: 0.35 }}, {b8 - 0.28:.2f});

  tl.fromTo("#b8", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.30 }}, {b8:.2f});
  tl.fromTo("#bc1", {{ x: -50, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {b8 + 0.2:.2f});
  tl.fromTo("#bc2", {{ x: -50, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {b8 + 1.1:.2f});
  tl.fromTo("#bc3", {{ x: -50, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, {b8 + 2.0:.2f});

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""


def _html_v4_vox_editorial(dur: float, t: dict, cues: list) -> str:
    """V4: Periodismo Visual estilo Vox / NYT — Papel crema, tinta, marcador amarillo y sello."""
    tn, cn, sn, cs, shared_js = _shared_gold_assets_pack(cues, dur, t["yt"], t["cta"], t["click"])
    hud_html, tail_html = _shared_chrome_html(tn, cn, sn)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #f5efe2; font-family: "Noto Sans", Georgia, serif; color: #111827; }}
  #root {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden;
    background:
      linear-gradient(rgba(17,24,39,0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(17,24,39,0.045) 1px, transparent 1px),
      radial-gradient(900px 900px at 50% 42%, #faf6ec 0%, #f1e8d6 70%, #e6dac2 100%);
    background-size: 48px 48px, 48px 48px, 100% 100%;
  }}
  .v-scene {{ position: absolute; inset: 0; z-index: 12; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 365px 66px 540px; }}
  .paper-tag {{ font-family: monospace; font-size: 23px; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; color: #dc2626; border-bottom: 4px solid #dc2626; padding-bottom: 4px; margin-bottom: 22px; }}
  .paper-h {{ font-size: 62px; font-weight: 900; line-height: 1.08; color: #111827; text-align: center; max-width: 900px; margin-bottom: 34px; letter-spacing: -0.025em; }}
  .hl-wrap {{ position: relative; display: inline-block; padding: 0 8px; }}
  .hl-bg {{ position: absolute; left: 0; right: 0; bottom: 4px; height: 42%; background: #facc15; z-index: -1; transform-origin: left center; transform: scaleX(0); }}
  .clipping {{
    width: 860px; background: #fffdf7; border: 3px solid #111827; padding: 38px 40px;
    box-shadow: 12px 14px 0 rgba(17,24,39,0.92); position: relative;
  }}
  .clip-head {{ font-family: Georgia, serif; font-size: 42px; font-weight: 900; line-height: 1.15; color: #111827; margin-bottom: 16px; }}
  .clip-meta {{ font-family: monospace; font-size: 20px; font-weight: 700; color: #6b7280; border-top: 2px solid #d1d5db; padding-top: 12px; display: flex; justify-content: space-between; }}
  .rubber-stamp {{
    position: absolute; right: 26px; bottom: 26px; padding: 10px 26px;
    border: 7px solid #dc2626; border-radius: 10px; color: #dc2626;
    font-family: monospace; font-size: 40px; font-weight: 900; letter-spacing: 0.08em;
    transform: rotate(-11deg); opacity: 0; background: rgba(255,253,247,0.88);
  }}
  .econ-chart {{ width: 860px; background: #fffdf7; border: 3px solid #111827; padding: 34px 38px; box-shadow: 10px 12px 0 rgba(17,24,39,0.90); }}
  .econ-row {{ margin-bottom: 26px; }}
  .econ-lbl {{ display: flex; justify-content: space-between; font-size: 27px; font-weight: 900; margin-bottom: 10px; color: #111827; }}
  .econ-track {{ height: 48px; background: #e5dfd1; border: 2px solid #111827; overflow: hidden; }}
  .econ-fill {{ height: 100%; transform-origin: left center; }}
  .note-list {{ width: 860px; display: flex; flex-direction: column; gap: 20px; }}
  .note-item {{ display: flex; align-items: center; gap: 24px; background: #fffdf7; border: 3px solid #111827; padding: 26px 32px; box-shadow: 8px 10px 0 rgba(17,24,39,0.90); }}
  .note-num {{ font-family: monospace; font-size: 38px; font-weight: 900; background: #facc15; color: #111827; width: 78px; height: 78px; display: flex; align-items: center; justify-content: center; border: 3px solid #111827; flex-shrink: 0; }}
  {_shared_gold_css(cs, is_light=True)}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  {hud_html}

  <section class="v-scene" id="v4-s1">
    <div class="paper-tag">CRÓNICA DE MEDIANOCHE · 23:04</div>
    <div class="paper-h">¿Por qué algo falso se ve <span class="hl-wrap"><span class="hl-bg" id="hl1"></span>tan convincente?</span></div>
    <div class="clipping" id="clip1" style="transform:rotate(-2deg);">
      <div class="clip-head">“Esto explica TODO lo que pasó: 100% confirmado”</div>
      <div style="height:12px;background:#e5e7eb;width:92%;margin-bottom:10px;"></div>
      <div style="height:12px;background:#e5e7eb;width:74%;margin-bottom:18px;"></div>
      <div class="clip-meta"><span>REENVIADO 2.4M VECES</span><span>FUENTE: ???</span></div>
      <div class="rubber-stamp" id="st-s1">SIN FUENTE</div>
    </div>
  </section>

  <section class="v-scene" id="v4-s2">
    <div class="paper-tag">EL DATO CLAVE</div>
    <div class="paper-h">Más información <span style="color:#dc2626;">no crea</span> <span class="hl-wrap"><span class="hl-bg" id="hl2"></span>más claridad</span></div>
    <div class="clipping" id="clip2" style="transform:rotate(1.6deg);margin-bottom:24px;">
      <div style="font-size:32px;font-weight:900;margin-bottom:10px;">1. Cadenas de WhatsApp</div>
      <div style="font-size:26px;color:#374151;">“Me lo mandaron hoy, pásalo antes de que lo borren.”</div>
    </div>
    <div class="clipping" id="clip3" style="transform:rotate(-1.2deg);">
      <div style="font-size:32px;font-weight:900;margin-bottom:10px;">2. Algoritmos de retención</div>
      <div style="font-size:26px;color:#374151;">Premian lo que te emociona o indigna, no lo que es cierto.</div>
    </div>
  </section>

  <section class="v-scene" id="v4-s3">
    <div class="paper-tag">RAZONAMIENTO MOTIVADO</div>
    <div class="paper-h">Lo que el <span class="hl-wrap"><span class="hl-bg" id="hl3"></span>sesgo</span> hace con tu mente</div>
    <div class="econ-chart">
      <div class="econ-row">
        <div class="econ-lbl"><span>Defender lo que ya creía (Ego)</span><span style="color:#dc2626;">92%</span></div>
        <div class="econ-track"><div class="econ-fill" id="ef-1" style="background:#dc2626;transform:scaleX(0.08);"></div></div>
      </div>
      <div class="econ-row" style="margin-bottom:0;">
        <div class="econ-lbl"><span>Aceptar prueba en contra</span><span style="color:#0284c7;">18%</span></div>
        <div class="econ-track"><div class="econ-fill" id="ef-2" style="background:#0284c7;transform:scaleX(0.82);"></div></div>
      </div>
    </div>
  </section>

  <section class="v-scene" id="v4-s4">
    <div class="paper-tag">MANUAL PRÁCTICO</div>
    <div class="paper-h">Tu <span class="hl-wrap"><span class="hl-bg" id="hl4"></span>brújula</span> antes de creer</div>
    <div class="note-list">
      <div class="note-item" id="ni1"><div class="note-num">01</div><div><div style="font-size:34px;font-weight:900;">¿Quién lo dice?</div><div style="font-size:25px;color:#4b5563;">Busca la fuente original, no el recorte.</div></div></div>
      <div class="note-item" id="ni2"><div class="note-num">02</div><div><div style="font-size:34px;font-weight:900;">¿Qué evidencia real tiene?</div><div style="font-size:25px;color:#4b5563;">Datos verificables, no likes.</div></div></div>
      <div class="note-item" id="ni3"><div class="note-num">03</div><div><div style="font-size:34px;font-weight:900;">¿Lo podrías comprobar?</div><div style="font-size:25px;color:#4b5563;">Si no se puede medir, duda.</div></div></div>
    </div>
  </section>

  {tail_html}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {shared_js}
  tl.fromTo("#v4-s1", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.05);
  tl.to("#hl1", {{ scaleX: 1, duration: 0.72, ease: "power2.out" }}, 0.55);
  tl.fromTo("#clip1", {{ y: 70, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, 0.75);
  tl.fromTo("#st-s1", {{ scale: 2.3, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.34, ease: "back.out(2.0)" }}, 2.45);
  tl.to("#v4-s1", {{ opacity: 0, x: -46, duration: 0.38 }}, {max(0.5, t["s2"] - 0.32):.2f});

  tl.fromTo("#v4-s2", {{ opacity: 0, x: 46 }}, {{ opacity: 1, x: 0, duration: 0.44, ease: "power3.out" }}, {t["s2"]:.2f});
  tl.to("#hl2", {{ scaleX: 1, duration: 0.68, ease: "power2.out" }}, {t["s2"] + 0.4:.2f});
  tl.fromTo("#clip2", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {t["s2"] + 0.85:.2f});
  tl.fromTo("#clip3", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {t["s2"] + 2.25:.2f});
  tl.to("#v4-s2", {{ opacity: 0, y: -36, duration: 0.38 }}, {max(t["s2"]+1.0, t["s3"] - 0.32):.2f});

  tl.fromTo("#v4-s3", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.44, ease: "power3.out" }}, {t["s3"]:.2f});
  tl.to("#hl3", {{ scaleX: 1, duration: 0.65, ease: "power2.out" }}, {t["s3"] + 0.35:.2f});
  tl.to("#ef-1", {{ scaleX: 0.92, duration: 1.25, ease: "power2.out" }}, {t["s3"] + 0.95:.2f});
  tl.to("#ef-2", {{ scaleX: 0.18, duration: 1.25, ease: "power2.out" }}, {t["s3"] + 0.95:.2f});
  tl.to("#v4-s3", {{ opacity: 0, x: -46, duration: 0.38 }}, {max(t["s3"]+1.0, t["s4"] - 0.32):.2f});

  tl.fromTo("#v4-s4", {{ opacity: 0, x: 46 }}, {{ opacity: 1, x: 0, duration: 0.44, ease: "power3.out" }}, {t["s4"]:.2f});
  tl.to("#hl4", {{ scaleX: 1, duration: 0.65, ease: "power2.out" }}, {t["s4"] + 0.35:.2f});
  tl.fromTo("#ni1", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t["s4"] + 0.75:.2f});
  tl.fromTo("#ni2", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t["s4"] + 1.85:.2f});
  tl.fromTo("#ni3", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t["s4"] + 2.95:.2f});
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""


def _html_v5_apple_keynote(dur: float, t: dict, cues: list) -> str:
    """V5: Apple Keynote / Linear — Tipografía monumental, Bento Grid 3D y luz especular."""
    tn, cn, sn, cs, shared_js = _shared_gold_assets_pack(cues, dur, t["yt"], t["cta"], t["click"])
    hud_html, tail_html = _shared_chrome_html(tn, cn, sn)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #05070c; font-family: "Noto Sans", -apple-system, sans-serif; color: #f8fafc; }}
  #root {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden; perspective: 1400px;
    background: radial-gradient(880px 760px at 50% 34%, #10192e 0%, #05070c 66%, #020306 100%);
  }}
  .spec-orb {{ position: absolute; width: 760px; height: 760px; border-radius: 50%; left: 160px; top: 480px; background: radial-gradient(circle, rgba(250,204,21,0.13) 0%, rgba(56,189,248,0.08) 44%, transparent 72%); pointer-events: none; z-index: 2; }}
  .k-scene {{ position: absolute; inset: 0; z-index: 12; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 365px 60px 540px; text-align: center; }}
  .mask {{ overflow: hidden; }}
  .mega {{ font-size: 138px; font-weight: 900; letter-spacing: -0.055em; line-height: 0.94; background: linear-gradient(180deg, #ffffff 0%, #94a3b8 100%); -webkit-background-clip: text; color: transparent; }}
  .mega-gold {{ background: linear-gradient(135deg, #fef08a 0%, #f59e0b 60%, #fb7185 100%); -webkit-background-clip: text; color: transparent; }}
  .sub-k {{ font-size: 38px; font-weight: 700; color: #94a3b8; margin-top: 26px; letter-spacing: -0.015em; max-width: 820px; }}
  .bento {{ width: 900px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 34px; text-align: left; }}
  .b-tile {{
    background: linear-gradient(160deg, rgba(255,255,255,0.065) 0%, rgba(255,255,255,0.015) 100%);
    border: 1.5px solid rgba(255,255,255,0.16); border-radius: 30px; padding: 32px;
    box-shadow: 0 28px 60px rgba(0,0,0,0.52);
  }}
  .b-tile.wide {{ grid-column: 1 / -1; }}
  .b-num {{ font-size: 74px; font-weight: 900; letter-spacing: -0.04em; line-height: 1; margin-bottom: 10px; }}
  .b-lbl {{ font-size: 25px; font-weight: 700; color: #cbd5e1; }}
  {_shared_gold_css(cs)}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  <div class="spec-orb" id="spec-orb"></div>
  {hud_html}

  <section class="k-scene" id="k1">
    <div class="mask"><div class="mega" id="k1-t">23:04</div></div>
    <div class="sub-k" id="k1-s">Una sola notificación puede nublar horas de criterio.</div>
  </section>

  <section class="k-scene" id="k2">
    <div class="mask"><div class="mega mega-gold" id="k2-t">≠</div></div>
    <div style="font-size:66px;font-weight:900;letter-spacing:-0.03em;line-height:1.06;margin-top:16px;">Más información<br/>no es claridad.</div>
    <div class="bento">
      <div class="b-tile" id="kt1"><div class="b-num" style="color:#fb7185;">2.4M</div><div class="b-lbl">vistas sin fuente</div></div>
      <div class="b-tile" id="kt2"><div class="b-num" style="color:#facc15;">0</div><div class="b-lbl">datos verificados</div></div>
    </div>
  </section>

  <section class="k-scene" id="k3">
    <div style="font-size:24px;font-weight:800;letter-spacing:0.18em;color:#facc15;margin-bottom:20px;">RAZONAMIENTO MOTIVADO</div>
    <div class="bento" style="margin-top:0;">
      <div class="b-tile" id="kt3"><div class="b-num" style="color:#fb7185;" id="k-ego">92%</div><div class="b-lbl">defender el ego</div></div>
      <div class="b-tile" id="kt4"><div class="b-num" style="color:#38bdf8;" id="k-tru">18%</div><div class="b-lbl">buscar evidencia</div></div>
      <div class="b-tile wide" id="kt5"><div style="font-size:36px;font-weight:900;color:#ffffff;">Sesgo de confirmación</div><div class="b-lbl" style="margin-top:8px;">Filtramos solo lo que ya queríamos creer.</div></div>
    </div>
  </section>

  <section class="k-scene" id="k4">
    <div class="mask"><div class="mega" style="font-size:96px;" id="k4-t">3 filtros.</div></div>
    <div class="bento">
      <div class="b-tile wide" id="kf1" style="border-color:rgba(56,189,248,0.55);"><div style="font-size:38px;font-weight:900;color:#7dd3fc;">01 · ¿Quién lo dice?</div></div>
      <div class="b-tile wide" id="kf2" style="border-color:rgba(250,204,21,0.55);"><div style="font-size:38px;font-weight:900;color:#fde047;">02 · ¿Qué evidencia tiene?</div></div>
      <div class="b-tile wide" id="kf3" style="border-color:rgba(52,211,153,0.55);"><div style="font-size:38px;font-weight:900;color:#6ee7b7;">03 · ¿Puedes comprobarlo?</div></div>
    </div>
  </section>

  {tail_html}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {shared_js}
  tl.to("#spec-orb", {{ y: -120, scale: 1.25, duration: {dur * 0.5:.2f}, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);

  tl.fromTo("#k1", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.55, ease: "expo.out" }}, 0.05);
  tl.fromTo("#k1-t", {{ y: 150 }}, {{ y: 0, duration: 0.72, ease: "expo.out" }}, 0.12);
  tl.fromTo("#k1-s", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.60, ease: "expo.out" }}, 0.65);
  tl.to("#k1", {{ opacity: 0, scale: 1.12, duration: 0.42, ease: "power2.in" }}, {max(0.5, t["s2"] - 0.36):.2f});

  tl.fromTo("#k2", {{ opacity: 0, scale: 0.90 }}, {{ opacity: 1, scale: 1, duration: 0.50, ease: "expo.out" }}, {t["s2"]:.2f});
  tl.fromTo("#k2-t", {{ y: 140 }}, {{ y: 0, duration: 0.65, ease: "expo.out" }}, {t["s2"] + 0.08:.2f});
  tl.fromTo("#kt1", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "expo.out" }}, {t["s2"] + 0.65:.2f});
  tl.fromTo("#kt2", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "expo.out" }}, {t["s2"] + 1.05:.2f});
  tl.to("#k2", {{ opacity: 0, scale: 1.10, duration: 0.40 }}, {max(t["s2"]+1.0, t["s3"] - 0.36):.2f});

  tl.fromTo("#k3", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.48, ease: "expo.out" }}, {t["s3"]:.2f});
  tl.fromTo("#kt3", {{ y: 36, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "expo.out" }}, {t["s3"] + 0.25:.2f});
  tl.fromTo("#kt4", {{ y: 36, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.50, ease: "expo.out" }}, {t["s3"] + 0.55:.2f});
  tl.fromTo("#kt5", {{ y: 36, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "expo.out" }}, {t["s3"] + 0.95:.2f});
  tl.to("#k3", {{ opacity: 0, scale: 1.08, duration: 0.40 }}, {max(t["s3"]+1.0, t["s4"] - 0.36):.2f});

  tl.fromTo("#k4", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.48, ease: "expo.out" }}, {t["s4"]:.2f});
  tl.fromTo("#k4-t", {{ y: 120 }}, {{ y: 0, duration: 0.62, ease: "expo.out" }}, {t["s4"] + 0.08:.2f});
  tl.fromTo("#kf1", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "expo.out" }}, {t["s4"] + 0.55:.2f});
  tl.fromTo("#kf2", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "expo.out" }}, {t["s4"] + 1.55:.2f});
  tl.fromTo("#kf3", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.46, ease: "expo.out" }}, {t["s4"] + 2.55:.2f});
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""


def _html_v6_shader_ocean_light(dur: float, t: dict, cues: list) -> str:
    """V6: Metáfora Cinematográfica GLSL — Tormenta en el océano → nubes abriendo + god-rays dorados."""
    tn, cn, sn, cs, shared_js = _shared_gold_assets_pack(cues, dur, t["yt"], t["cta"], t["click"])
    hud_html, tail_html = _shared_chrome_html(tn, cn, sn)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #040914; font-family: "Noto Sans", sans-serif; color: #f8fafc; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; perspective: 1300px; }}
  #oceanCanvas {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 1; display: block; }}
  .o-scene {{ position: absolute; inset: 0; z-index: 15; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 380px 72px 540px; text-align: center; }}
  .o-kicker {{ padding: 8px 24px; border-radius: 999px; background: rgba(7,11,20,0.58); border: 2px solid rgba(253,230,138,0.68); color: #fde68a; font-size: 21px; font-weight: 900; letter-spacing: 0.14em; margin-bottom: 22px; }}
  .o-title {{ font-size: 68px; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em; text-shadow: 0 10px 40px rgba(0,0,0,0.78); max-width: 880px; }}
  .o-sub {{ font-size: 32px; font-weight: 700; color: #e2e8f0; margin-top: 20px; text-shadow: 0 6px 24px rgba(0,0,0,0.82); max-width: 780px; }}
  .o-steps {{ width: 840px; display: flex; flex-direction: column; gap: 18px; margin-top: 28px; }}
  .o-step {{ padding: 22px 28px; border-radius: 24px; background: rgba(6,12,24,0.66); border: 2px solid rgba(253,230,138,0.58); font-size: 31px; font-weight: 900; text-align: left; text-shadow: 0 4px 16px rgba(0,0,0,0.7); }}
  {_shared_gold_css(cs)}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  <canvas id="oceanCanvas" width="1080" height="1920"></canvas>
  {hud_html}

  <section class="o-scene" id="o1">
    <div class="o-kicker">11:00 PM · MAREA DE DATOS</div>
    <div class="o-title">En plena tormenta de ruido…</div>
    <div class="o-sub">Un video viral basta para hacerte perder el horizonte.</div>
  </section>

  <section class="o-scene" id="o2">
    <div class="o-kicker">CADA VEZ MÁS OLAS</div>
    <div class="o-title">Más información<br/><span style="color:#fda4af;">no despeja</span> el cielo.</div>
    <div class="o-sub">Cadenas, algoritmos y prisas alimentan la niebla.</div>
  </section>

  <section class="o-scene" id="o3">
    <div class="o-kicker">EL SESGO</div>
    <div class="o-title">Razonamiento<br/><span style="color:#fde047;">motivado</span></div>
    <div class="o-sub">Solo vemos la luz que confirma lo que ya queríamos creer.</div>
  </section>

  <section class="o-scene" id="o4">
    <div class="o-kicker">DESPEJA EL HORIZONTE</div>
    <div class="o-title">Tu brújula<br/><span style="color:#fde68a;">metodológica</span></div>
    <div class="o-steps">
      <div class="o-step" id="os1">01 · ¿Quién lo dice realmente?</div>
      <div class="o-step" id="os2">02 · ¿Qué evidencia lo respalda?</div>
      <div class="o-step" id="os3">03 · ¿Puedes comprobarlo tú mismo?</div>
    </div>
  </section>

  {tail_html}
</div>
<script>
  const cv = document.getElementById("oceanCanvas");
  const T_S2 = {t["s2"]:.2f}, T_S4 = {t["s4"]:.2f};
  let drawOceanAt = (sec) => {{}};

  function initShader() {{
    const gl = cv.getContext("webgl", {{ preserveDrawingBuffer: true, antialias: false }});
    if (!gl) return false;
    const vsSrc = `attribute vec2 aPos; varying vec2 vUv; void main() {{ vUv = aPos * 0.5 + 0.5; gl_Position = vec4(aPos, 0.0, 1.0); }}`;
    const fsSrc = `
      precision mediump float;
      varying vec2 vUv;
      uniform float uTime, uClarity;
      float hash(vec2 p) {{ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }}
      float noise(vec2 p) {{
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y);
      }}
      float fbm(vec2 p) {{
        float v = 0.0, a = 0.5;
        for (int i = 0; i < 4; i++) {{ v += a * noise(p); p *= 2.03; a *= 0.5; }}
        return v;
      }}
      void main() {{
        vec2 uv = vUv;
        float horiz = 0.44;
        vec2 sunPos = vec2(0.50, horiz + 0.16);
        float c = uClarity;

        // Sky & clouds
        vec3 skyDark = vec3(0.03, 0.06, 0.14);
        vec3 skyWarm = mix(vec3(0.10, 0.18, 0.34), vec3(0.95, 0.58, 0.24), pow(max(0.0, 1.0 - abs(uv.y - horiz) * 2.2), 2.0));
        vec3 col = mix(skyDark, skyWarm, c);

        if (uv.y >= horiz) {{
          vec2 cuv = vec2(uv.x * 2.2 + uTime * 0.035, (uv.y - horiz) * 3.4);
          float cl = fbm(cuv);
          float cloudDensity = smoothstep(mix(0.28, 0.54, c), mix(0.72, 0.90, c), cl);
          vec3 cloudCol = mix(vec3(0.08, 0.11, 0.20), vec3(0.98, 0.86, 0.68), c * (0.4 + 0.6 * max(0.0, 1.0 - length(uv - sunPos) * 1.4)));
          col = mix(col, cloudCol, cloudDensity * 0.85);

          // Golden volumetric god-rays radiating from sunPos
          vec2 d = uv - sunPos;
          float ang = atan(d.y, d.x);
          float rays = pow(max(0.0, sin(ang * 14.0 + uTime * 0.35) * 0.5 + 0.5), 4.0);
          float rayFade = exp(-length(d) * 2.1);
          col += vec3(1.0, 0.82, 0.42) * rays * rayFade * c * 1.15;
          float sunDisc = exp(-length((uv - sunPos) * vec2(1.0, 1.77)) * 11.0);
          col += vec3(1.0, 0.90, 0.62) * sunDisc * (0.15 + c * 1.2);
        }} else {{
          // Procedural ocean with ripples & sun glitter path
          float depth = max(0.004, horiz - uv.y);
          float z = 0.26 / depth;
          float x = (uv.x - 0.5) * z * 1.8;
          float waveSpeed = mix(1.8, 0.75, c);
          float w = fbm(vec2(x * 0.9, z * 0.45 - uTime * waveSpeed * 0.28));
          vec3 waterDark = mix(vec3(0.015, 0.04, 0.10), vec3(0.04, 0.16, 0.24), c);
          col = waterDark + vec3(0.08, 0.18, 0.30) * w * 0.75;
          // Sun glitter path
          float glitterX = exp(-pow((uv.x - 0.5) / (0.06 + depth * 0.35), 2.0));
          float sparkle = pow(w, 3.0);
          col += mix(vec3(0.32, 0.52, 0.88), vec3(1.0, 0.78, 0.36), c) * glitterX * sparkle * (0.35 + c * 1.85);
          // Horizon haze
          col = mix(col, mix(vec3(0.07, 0.12, 0.22), vec3(0.95, 0.66, 0.34), c), exp(-depth * 18.0));
        }}
        gl_FragColor = vec4(col, 1.0);
      }}
    `;
    const compile = (type, src) => {{
      const s = gl.createShader(type);
      gl.shaderSource(s, src); gl.compileShader(s);
      return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
    }};
    const vs = compile(gl.VERTEX_SHADER, vsSrc), fs = compile(gl.FRAGMENT_SHADER, fsSrc);
    if (!vs || !fs) return false;
    const prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
    gl.useProgram(prog);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, "aPos");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const uTime = gl.getUniformLocation(prog, "uTime");
    const uClarity = gl.getUniformLocation(prog, "uClarity");
    drawOceanAt = (sec) => {{
      const clarity = sec < T_S2 ? 0.05 : (sec < T_S4 ? 0.05 + 0.18 * ((sec - T_S2) / Math.max(1, T_S4 - T_S2)) : Math.min(1.0, 0.23 + (sec - T_S4) / 4.2));
      gl.viewport(0, 0, 1080, 1920);
      gl.uniform1f(uTime, sec);
      gl.uniform1f(uClarity, clarity);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }};
    return true;
  }}

  if (!initShader()) {{
    const ctx = cv.getContext("2d");
    drawOceanAt = (sec) => {{
      const c = Math.max(0, Math.min(1, (sec - T_S4) / 4.0));
      const sky = ctx.createLinearGradient(0, 0, 0, 1080);
      sky.addColorStop(0, c > 0.3 ? "#1e3a5f" : "#070c18");
      sky.addColorStop(1, c > 0.3 ? "#f59e0b" : "#1e293b");
      ctx.fillStyle = sky; ctx.fillRect(0, 0, 1080, 1080);
      const sea = ctx.createLinearGradient(0, 1080, 0, 1920);
      sea.addColorStop(0, c > 0.3 ? "#d97706" : "#0f172a");
      sea.addColorStop(1, "#040914");
      ctx.fillStyle = sea; ctx.fillRect(0, 1080, 1080, 840);
    }};
  }}

  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true, onUpdate: () => drawOceanAt(tl.time()) }});
  const _origSeek = tl.seek.bind(tl);
  tl.seek = function(pos, sup) {{ const r = _origSeek(pos, sup); drawOceanAt(tl.time()); return r; }};
  {shared_js}

  tl.fromTo("#o1", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.65, ease: "power2.out" }}, 0.10);
  tl.to("#o1", {{ opacity: 0, y: -24, duration: 0.45 }}, {max(0.6, t["s2"] - 0.38):.2f});
  tl.fromTo("#o2", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, {t["s2"]:.2f});
  tl.to("#o2", {{ opacity: 0, y: -24, duration: 0.45 }}, {max(t["s2"]+1.0, t["s3"] - 0.38):.2f});
  tl.fromTo("#o3", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, {t["s3"]:.2f});
  tl.to("#o3", {{ opacity: 0, y: -24, duration: 0.45 }}, {max(t["s3"]+1.0, t["s4"] - 0.38):.2f});
  tl.fromTo("#o4", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, {t["s4"]:.2f});
  tl.fromTo("#os1", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, {t["s4"] + 0.45:.2f});
  tl.fromTo("#os2", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, {t["s4"] + 1.55:.2f});
  tl.fromTo("#os3", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.50, ease: "power3.out" }}, {t["s4"] + 2.65:.2f});
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""


def _shared_gold_assets_pack(cues: list, dur: float, t_yt: float, t_cta: float, t_click: float):
    return _build_common_assets(cues, dur, t_yt, t_cta, t_click)


VARIANTS = {
    "v3": ("0.7_reel1_v3_wow_threejs.mp4", _html_v3_wow_threejs, True),
    "v4": ("0.7_reel1_v4_vox_editorial.mp4", _html_v4_vox_editorial, False),
    "v5": ("0.7_reel1_v5_apple_keynote.mp4", _html_v5_apple_keynote, False),
    "v6": ("0.7_reel1_v6_shader_ocean_light.mp4", _html_v6_shader_ocean_light, False),
}


def render_variant(key: str, audio_mp3: Path, cues: list, beats: list, dur: float, timings: dict):
    out_name, html_fn, needs_three = VARIANTS[key]
    out_final = EXPORT_DIR / out_name
    work_dir = EXPORT_DIR / f"_hf_07_r1_{key}"
    if work_dir.exists():
        shutil.rmtree(work_dir)
    hf_dir = work_dir / "hf"
    hf_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, hf_dir / "gsap.min.js")
    if needs_three:
        shutil.copy2(THREE_VENDOR, hf_dir / "three.min.js")
    shutil.copy2(BRAND_HERO, hf_dir / "jovenesstem_hero.jpg")
    shutil.copy2(BRAND_PORTRAIT, hf_dir / "alberto_portrait.jpg")

    (hf_dir / "index.html").write_text(html_fn(dur, timings, cues), encoding="utf-8")

    raw_mp4 = work_dir / "video_raw.mp4"
    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    run(
        ["npx", "--yes", "hyperframes", "render", str(hf_dir), "-o", str(raw_mp4), "-f", str(FPS), "-q", "standard"],
        f"HyperFrames {out_name} @ 60fps",
        env=hf_env,
    )

    sfx = [
        {"t": 0.10, "type": "pop", "vol": 0.20},
        {"t": 3.85, "type": "whoosh", "vol": 0.20},
        {"t": timings["s2"], "type": "whoosh", "vol": 0.22},
        {"t": timings["s3"], "type": "whoosh", "vol": 0.24},
        {"t": timings["s4"], "type": "chime", "vol": 0.22},
        {"t": timings["yt"], "type": "whoosh", "vol": 0.22},
        {"t": timings["cta"], "type": "chime", "vol": 0.28},
        {"t": timings["click"], "type": "pop", "vol": 0.28},
        {"t": round(timings["click"] + 0.07, 2), "type": "chime", "vol": 0.22},
    ]
    beat_ev = [{"t": round(b, 3), "type": "tick", "vol": 0.045} for i, b in enumerate(beats) if i % 4 == 0 and 0.6 < b < dur - 7.0]
    mixed = work_dir / "mix.m4a"
    final_audio = mix_audio_with_sfx(audio_mp3, sorted(sfx + beat_ev, key=lambda e: e["t"]), mixed, dur)

    run(
        [
            "ffmpeg", "-y",
            "-i", str(raw_mp4),
            "-i", str(final_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if final_audio == mixed else "aac",
            *([] if final_audio == mixed else ["-ar", "48000", "-b:a", "192k"]),
            "-movflags", "+faststart",
            "-shortest",
            str(out_final),
        ],
        f"Empaquetando -> {out_final.name} @ 60fps",
    )
    shutil.rmtree(work_dir, ignore_errors=True)
    print(f"SUITE_OK [{key}]: {out_final} ({out_final.stat().st_size / (1024*1024):.1f} MB)", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Suite comparativa 4 estilos distintos 0.7_reel1 @ 60fps")
    parser.add_argument("--variant", default="all", choices=["v3", "v4", "v5", "v6", "all"])
    parser.add_argument("--rate", default="+3%")
    args = parser.parse_args()

    audio_mp3 = EXPORT_DIR / "0.7_reel1_humano.mp3"
    vtt_file = EXPORT_DIR / "0.7_reel1_humano.vtt"
    beats_file = EXPORT_DIR / "0.7_reel1_humano_beats.json"

    ensure_tts(audio_mp3, vtt_file, rate=args.rate, force=False)
    cues = _parse_vtt_cues(vtt_file)
    dur = round(get_dur(audio_mp3), 2)

    if not beats_file.exists() and MOTION_PY.exists():
        run(
            [str(MOTION_PY), str(ROOT / "engine" / "librosa_beats.py"), "--audio", str(audio_mp3), "--dur", str(dur), "--out", str(beats_file)],
            "Extrayendo beats Librosa para suite 0.7_reel1",
        )
    beats = list(json.loads(beats_file.read_text(encoding="utf-8")).get("beats") or []) if beats_file.exists() else []

    t_s2 = find_cue_time(cues, ["más información", "mas informacion", "cadenas"], max(7.0, dur * 0.21))
    t_s3 = find_cue_time(cues, ["razonamiento", "trampa silenciosa"], max(t_s2 + 6.0, dur * 0.43))
    t_s4 = find_cue_time(cues, ["antes de confiar", "depura", "brújula"], max(t_s3 + 6.0, dur * 0.65))
    t_yt = find_cue_time(cues, ["youtube", "módulo completo"], max(t_s4 + 4.0, dur - 10.0))
    t_cta = find_cue_time(cues, ["valida", "certifícate", "jovenesstem"], max(t_yt + 2.6, dur - 6.7))
    timings = {
        "s2": t_s2, "s3": t_s3, "s4": t_s4,
        "yt": t_yt, "cta": t_cta, "click": round(t_cta + 1.55, 2),
    }
    print(f"==> Suite 0.7_reel1 ({dur:.2f}s): {timings}", flush=True)

    targets = ["v3", "v4", "v5", "v6"] if args.variant == "all" else [args.variant]
    for key in targets:
        render_variant(key, audio_mp3, cues, beats, dur, timings)


if __name__ == "__main__":
    main()
