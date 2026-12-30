#!/usr/bin/env python3
"""
engine/render_05_reel1_demos.py — Renderiza las 6 versiones SUSTANCIALMENTE DISTINTAS
del Reel demo `0.5_reel1` ("La misma fórmula que salva vidas puede destruirlas"):

  1. 0.5_reel1_v1_manim_3b1b.mp4       — Manim v0.22.1 (3Blue1Brown vectorial) + Librosa
  2. 0.5_reel1_v2_lemo_lidar.mp4       — Lemo-Opuscar LiDAR Survey & Blueprint Canvas + Librosa
  3. 0.5_reel1_v3_pixelfx_arcade.mp4   — PixelFX v0.3.1 (6 spritesheets 16-bit reales) + Librosa
  4. 0.5_reel1_v4_rapier_physics.mp4   — Rapier 3D Rigid-Body Physics + Three.js WebGL + Librosa
  5. 0.5_reel1_v5_blender_shotcraft.mp4 — Blender 5.0.1 3D PBR + Video Shotcraft 2.5D UI + Librosa
  6. 0.5_reel1_v6_lemo_watercolor.mp4  — Lemo-Opuscar Acuarela & Tinta científica + Librosa

Todas comparten:
  - Misma voz exacta `exportar/0.5_reel1.mp3` + `.vtt`
  - HUD oficial `MÓDULO 0.5 · Ética en la Ciencia` + anillo segundero
  - Subtítulos uniformes `42–52 px` con pill amarillo `#facc15` de `0.00 s` al final
  - Audio AAC 48 kHz estéreo + Librosa beat SFX + `+faststart`
  - Salida `1080×1920 @ 30 fps` en `exportar/`
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
AUDIO_MP3 = EXPORT_DIR / "0.5_reel1.mp3"
VTT_FILE = EXPORT_DIR / "0.5_reel1.vtt"
BEATS_FILE = EXPORT_DIR / "0.5_reel1_beats.json"
WORK_ROOT = EXPORT_DIR / "_demos_05_r1"
MOTION_PY = ROOT / ".venv_motion" / "bin" / "python3"
PIXELFX_RECORDS = ROOT / "engine" / "tools" / "pixelfx" / "records"
RAPIER_THREE = ROOT / "engine" / "tools" / "rapier_lab" / "node_modules" / "three" / "build" / "three.module.js"
GSAP_VENDOR = ROOT / "engine" / "vendor" / "gsap.min.js"

sys.path.insert(0, str(ROOT / "engine"))
from dark_editorial_hybrid_builder import _chunk_vtt_bold, _svg_diploma_dark, _svg_youtube_dark
from light_editorial_builder import _parse_vtt_cues
from sfx_engine import mix_audio_with_sfx

FPS = 30
MOD_ID = "0.5"
MOD_TITLE = "Ética en la Ciencia"


def run(cmd: list[str], label: str, env=None):
    print(f"\n==> {label}", flush=True)
    subprocess.run(cmd, check=True, env=env)


def get_dur(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def load_beats() -> list[float]:
    if BEATS_FILE.exists():
        return list(json.loads(BEATS_FILE.read_text(encoding="utf-8")).get("beats") or [])
    return []


def hf_render(proj_dir: Path, out_mp4: Path, comp: str | None = None, fmt: str | None = None):
    env = os.environ.copy()
    env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    cmd = ["npx", "--yes", "hyperframes", "render", str(proj_dir)]
    if comp:
        cmd += ["-c", comp]
    cmd += ["-o", str(out_mp4), "-f", str(FPS)]
    if fmt:
        cmd += ["--format", fmt]
    cmd += ["-q", "standard"]
    run(cmd, f"HyperFrames render -> {out_mp4.name}", env=env)


def mux_sfx_audio(video_mp4: Path, final_mp4: Path, dur: float, sfx_events: list[dict], beats: list[float]):
    # Añade micro-pulsos sutiles en 1 de cada 4 beats detectados por Librosa (nunca tapa la voz)
    beat_events = [
        {"t": round(b, 3), "type": "tick", "vol": 0.06}
        for i, b in enumerate(beats)
        if i % 4 == 0 and 0.5 < b < dur - 7.0
    ]
    all_ev = sorted(sfx_events + beat_events, key=lambda e: float(e["t"]))
    mixed = WORK_ROOT / f"{final_mp4.stem}_mix.m4a"
    final_audio = mix_audio_with_sfx(AUDIO_MP3, all_ev, mixed, dur)
    run(
        [
            "ffmpeg", "-y",
            "-i", str(video_mp4),
            "-i", str(final_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if final_audio == mixed else "aac",
            *([] if final_audio == mixed else ["-ar", "48000", "-b:a", "192k"]),
            "-movflags", "+faststart",
            "-shortest",
            str(final_mp4),
        ],
        f"Mux final + Librosa SFX -> {final_mp4.name}",
    )
    mixed.unlink(missing_ok=True)


def build_shared_hud_and_captions(cues, dur: float, light_theme: bool = False):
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
    base_ink = "#1f1a16" if light_theme else "#ffffff"
    cap_shadow = "0 1px 0 rgba(243,235,220,0.9)" if light_theme else "0 3px 0 rgba(4,7,15,0.95), 0 6px 16px rgba(0,0,0,0.92)"
    active_bg = "#c8442a" if light_theme else "#facc15"
    active_ink = "#f8f3e8" if light_theme else "#070b14"

    cap_nodes, cap_tweens = [], []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(dur, float(ch["end"])))
        cue_dark = (not light_theme) or (st >= 36.8)
        c_base_ink = "#f8fafc" if cue_dark else "#1f1a16"
        c_shadow = "0 3px 0 rgba(4,7,15,0.95), 0 6px 16px rgba(0,0,0,0.92)" if cue_dark else "0 1px 0 rgba(243,235,220,0.9)"
        c_act_bg = "#facc15" if cue_dark else "#c8442a"
        c_act_ink = "#070b14" if cue_dark else "#f8f3e8"
        words = list(ch["words"])
        joined = " ".join(words)
        fs_px = 52 if len(joined) <= 12 else (46 if len(joined) <= 22 else 42)
        spans = [f'<span class="cw" id="cap-{i}-w-{wi}" style="color:{c_base_ink};text-shadow:{c_shadow};">{html.escape(w)}</span>' for wi, w in enumerate(words)]
        cap_nodes.append(f'<div class="caption-text" id="cap-{i}" style="font-size:{fs_px}px;">{" ".join(spans)}</div>')
        fi = min(0.10, (en - st) * 0.24)
        fo = min(0.09, (en - st) * 0.20)
        cap_tweens.append(f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 10, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: {fi:.3f}, ease: "power2.out" }}, {st:.3f});')
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            wd = span * (max(2, len(w)) / total_chars)
            cap_tweens.append(f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "{c_act_bg}", color: "{c_act_ink}", textShadow: "none", scale: 1.05, y: -2, duration: {min(0.08, wd*0.3):.3f}, ease: "power2.out" }}, {w_cur:.3f});')
            if wi < len(words) - 1:
                cap_tweens.append(f'tl.to("#cap-{i}-w-{wi}", {{ backgroundColor: "rgba(0,0,0,0)", color: "{c_base_ink}", textShadow: "{c_shadow}", scale: 1.0, y: 0, duration: 0.07 }}, {max(w_cur+0.06, w_cur+wd-0.02):.3f});')
            w_cur += wd
        cap_tweens.append(f'tl.to("#cap-{i}", {{ opacity: 0, y: -6, duration: {fo:.3f}, ease: "power2.in" }}, {max(st+fi, en-fo):.3f});')

    return "".join(timer_nodes), timer_tweens, "".join(cap_nodes), cap_tweens, base_ink, cap_shadow


def shared_shell_css(base_ink: str, cap_shadow: str, light_theme: bool = False) -> str:
    pill_bg = "rgba(31,26,22,0.88)" if light_theme else "rgba(7,11,20,0.68)"
    pill_fg = "#f3ebdc" if light_theme else "#facc15"
    pill_bd = "#c8442a" if light_theme else "rgba(250,204,21,0.66)"
    t_bg = "rgba(243,235,220,0.82)" if light_theme else "rgba(7,11,20,0.66)"
    t_num = "#1f1a16" if light_theme else "#ffffff"
    t_unit = "#6b5d50" if light_theme else "#cbd5e1"
    f_col = "#3d332a" if light_theme else "#e2e8f0"
    f_y = "#c8442a" if light_theme else "#60efff"
    return f"""
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; font-family: "Noto Sans", sans-serif; color: {base_ink}; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.12); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, {"#c8442a, #4e6e3c" if light_theme else "#facc15, #38bdf8"}); }}
  .hud-top {{ position: absolute; top: 185px; left: 54px; right: 54px; display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90; }}
  .hud-pill {{ padding: 10px 22px; border-radius: 999px; background: {pill_bg}; border: 2px solid {pill_bd}; color: {pill_fg}; font-size: 20px; font-weight: 900; letter-spacing: 0.05em; white-space: nowrap; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: {t_num}; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: {t_unit}; font-weight: 700; }}
  .captions-box {{ position: absolute; left: 48px; right: 48px; bottom: 245px; height: 150px; z-index: 88; pointer-events: none; }}
  .caption-text {{ position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; font-size: 46px; font-weight: 900; line-height: 1.18; letter-spacing: -0.015em; color: {base_ink}; opacity: 0; }}
  .caption-text .cw {{ display: inline-block; padding: 2px 10px; border-radius: 12px; margin: 0 2px; color: {base_ink}; text-shadow: {cap_shadow}; }}
  .footer-brand {{ position: absolute; left: 0; right: 0; bottom: 182px; text-align: center; font-size: 25px; font-weight: 700; color: {f_col}; letter-spacing: 0.03em; z-index: 82; }}
  .footer-yepzhi {{ color: {f_y}; font-weight: 800; }}
  .demo-badge {{ position: absolute; top: 132px; left: 54px; padding: 6px 16px; border-radius: 999px; background: {"rgba(31,26,22,0.12)" if light_theme else "rgba(56,189,248,0.14)"}; border: 1.5px solid {"rgba(31,26,22,0.28)" if light_theme else "rgba(56,189,248,0.45)"}; font-size: 16px; font-weight: 800; letter-spacing: 0.1em; color: {"#4a3f35" if light_theme else "#7dd3fc"}; z-index: 92; text-transform: uppercase; }}
  .cta-scene {{ position: absolute; inset: 0; z-index: 60; opacity: 0; background: radial-gradient(960px 840px at 50% 40%, #1d4ed8 0%, #0f172a 58%, #04070f 100%); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 215px 52px 460px; text-align: center; color: #f8fafc; }}
  .cta-halo {{ width: 148px; height: 148px; border-radius: 999px; margin-bottom: 16px; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle, rgba(250,204,21,0.28), rgba(56,189,248,0.08)); border: 3px solid #facc15; box-shadow: 0 0 56px rgba(250,204,21,0.34); }}
  .cta-scene h2 {{ font-size: 54px; font-weight: 900; margin-bottom: 10px; }}
  .cta-scene p {{ font-size: 27px; color: #dbeafe; margin-bottom: 22px; max-width: 780px; }}
  .cta-pill {{ display: inline-block; background: #facc15; color: #070b14; font-size: 40px; font-weight: 900; padding: 18px 46px; border-radius: 22px; box-shadow: 0 20px 52px rgba(250,204,21,0.38); }}
  .ig-tag {{ margin-top: 18px; font-size: 26px; font-weight: 700; color: #fff; }}
  .align-badges {{ margin-top: 14px; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; }}
  .align-chip {{ display: inline-flex; padding: 8px 18px; border-radius: 14px; font-size: 22px; font-weight: 800; border: 2px solid; }}
  .align-chip.b {{ background: rgba(250,204,21,0.16); border-color: rgba(250,204,21,0.82); color: #fde047; }}
  .align-chip.n {{ background: rgba(56,189,248,0.18); border-color: rgba(56,189,248,0.82); color: #7dd3fc; }}
  .align-chip.c {{ background: rgba(167,139,250,0.18); border-color: rgba(167,139,250,0.82); color: #d8b4fe; }}
  .align-chip.s {{ background: rgba(52,211,153,0.18); border-color: rgba(52,211,153,0.82); color: #6ee7b7; }}
  .cta-credit {{ margin-top: 16px; display: inline-block; padding: 8px 24px; border-radius: 999px; background: rgba(56,189,248,0.16); border: 1.5px solid rgba(96,239,255,0.72); font-size: 24px; font-weight: 800; color: #60efff; }}
  .yt-scene {{ position: absolute; inset: 0; z-index: 50; opacity: 0; background: radial-gradient(920px 760px at 42% 34%, #4f1d2e 0%, #170d1f 58%, #05060e 100%); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 255px 62px 460px; text-align: center; color: #fff; }}
  .dyt-card {{ width: 880px; background: rgba(10,18,36,0.86); border-radius: 40px; padding: 54px 42px; border: 2.5px solid rgba(255,107,94,0.45); display: flex; flex-direction: column; align-items: center; gap: 22px; }}
  .dyt-pill {{ padding: 13px 32px; border-radius: 999px; background: rgba(255,107,94,0.18); border: 2px solid rgba(255,107,94,0.55); color: #fecaca; font-size: 28px; font-weight: 800; }}
"""


def shared_hud_markup(badge_label: str, timer_nodes: str, cap_nodes: str, light_theme: bool = False) -> str:
    arc_col = "#c8442a" if light_theme else "#facc15"
    ring_bg = "rgba(243,235,220,0.75)" if light_theme else "rgba(7,11,20,0.66)"
    ring_trk = "rgba(31,26,22,0.18)" if light_theme else "rgba(255,255,255,0.18)"
    return f"""
  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>
  <div class="demo-badge">{html.escape(badge_label)}</div>
  <div class="hud-top">
    <div class="hud-pill">MÓDULO {MOD_ID} · {MOD_TITLE}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="{ring_bg}" stroke="{ring_trk}" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="{arc_col}" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{timer_nodes}<span class="timer-unit">s</span></div>
    </div>
  </div>
  <section class="yt-scene" id="scene-yt">
    <div class="dyt-card">
      <div>{_svg_youtube_dark()}</div>
      <h2 style="font-size:58px;font-weight:900;">Sigue explorando</h2>
      <div class="dyt-pill">Módulo completo en YouTube</div>
    </div>
  </section>
  <section class="cta-scene" id="scene-cta">
    <div class="cta-halo" id="cta-diploma">{_svg_diploma_dark()}</div>
    <h2>Certifícate como JovenSTEM</h2>
    <p>Valida lo que aprendiste hoy con el tutor de IA gratis</p>
    <div class="cta-pill" id="cta-pill">jovenesstem.com ↗</div>
    <div class="ig-tag">Síguenos en Instagram · @jovenesstem</div>
    <div class="align-badges">
      <span class="align-chip b">Bluebook · Alberto Yépiz</span>
      <span class="align-chip n">NGSS</span>
      <span class="align-chip c">CSTA</span>
      <span class="align-chip s">SEP CONOCER</span>
    </div>
    <div class="cta-credit">Creado por yepzhi.com</div>
  </section>
  <div class="captions-box">{cap_nodes}</div>
  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>
"""


def write_base_page(proj: Path, dur: float, badge: str, body_html: str, extra_css: str, extra_js: str, cues, beats: list[float], t_yt: float, t_cta: float, light_theme: bool = False):
    if proj.exists():
        shutil.rmtree(proj)
    proj.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, proj / "gsap.min.js")
    t_nodes, t_tweens, c_nodes, c_tweens, base_ink, cap_shadow = build_shared_hud_and_captions(cues, dur, light_theme=light_theme)
    doc = f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="./gsap.min.js"></script>
<style>
{shared_shell_css(base_ink, cap_shadow, light_theme=light_theme)}
{extra_css}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
{body_html}
{shared_hud_markup(badge, t_nodes, c_nodes, light_theme=light_theme)}
</div>
<script>
  const BEATS = {json.dumps(beats)};
  const DUR = {dur:.3f};
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: DUR, ease: "none" }}, 0);
  tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: DUR, ease: "none" }}, 0);
  {chr(10).join("  " + x for x in t_tweens)}
  {chr(10).join("  " + x for x in c_tweens)}
  tl.fromTo("#scene-yt", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.65, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});
  tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.80, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});
  tl.fromTo("#cta-diploma", {{ scale: 0.35, rotation: -12 }}, {{ scale: 1, rotation: 0, duration: 0.68, ease: "back.out(1.6)" }}, {t_cta + 0.18:.2f});
  tl.fromTo("#cta-pill", {{ scale: 0.84, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.55, ease: "power2.out" }}, {t_cta + 0.38:.2f});
  {extra_js}
  window.__timelines["main"] = tl;
  tl.seek(0);
</script></body></html>"""
    (proj / "index.html").write_text(doc, encoding="utf-8")


# ═══════════════════════ V1: MANIM 3BLUE1BROWN + LIBROSA ═══════════════════════
def build_v1_manim(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v1_manim_3b1b.mp4"
    t_yt, t_cta = 37.04, 40.09
    timing_json = WORK_ROOT / "manim_timing.json"
    timing_json.write_text(json.dumps({
        "t_dual": 6.60, "t_etica": 13.75, "t_limite": 23.22, "t_pregunta": 29.01, "t_yt": t_yt + 0.5
    }), encoding="utf-8")

    manim_env = os.environ.copy()
    manim_env["MANIM_TIMING_JSON"] = str(timing_json)
    m_dir = WORK_ROOT / "manim_media"
    run(
        [str(MOTION_PY), "-m", "manim", "--media_dir", str(m_dir), "-r", "1080,1920", "--fps", str(FPS),
         str(ROOT / "engine" / "scenes" / "manim_05_reel1.py"), "EthicsManimReel"],
        "V1 Manim v0.22.1 render vertical 1080×1920",
        env=manim_env,
    )
    manim_mp4 = next(m_dir.rglob("EthicsManimReel.mp4"))

    # Transparent overlay con HUD + subtítulos 42-52px + YouTube + CTA
    proj = WORK_ROOT / "hf_v1_hud"
    if proj.exists():
        shutil.rmtree(proj)
    proj.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, proj / "gsap.min.js")
    t_nodes, t_tweens, c_nodes, c_tweens, base_ink, cap_shadow = build_shared_hud_and_captions(cues, dur, light_theme=False)
    doc = f"""<!doctype html><html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="./gsap.min.js"></script><style>
{shared_shell_css(base_ink, cap_shadow, light_theme=False)}
html, body, #root {{ background: transparent !important; }}
.scrim-t {{ position:absolute; top:0; left:0; right:0; height:290px; background:linear-gradient(180deg, rgba(5,9,20,0.72), transparent); z-index:5; }}
.scrim-b {{ position:absolute; bottom:0; left:0; right:0; height:430px; background:linear-gradient(0deg, rgba(5,9,20,0.88), rgba(5,9,20,0.35) 60%, transparent); z-index:5; }}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
<div class="scrim-t"></div><div class="scrim-b"></div>
{shared_hud_markup("V1 · MANIM 3BLUE1BROWN + LIBROSA", t_nodes, c_nodes, light_theme=False)}
</div><script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.2f}, ease: "none" }}, 0);
tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur:.2f}, ease: "none" }}, 0);
{chr(10).join(t_tweens)}
{chr(10).join(c_tweens)}
tl.fromTo("#scene-yt", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.65, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});
tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.80, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});
tl.fromTo("#cta-diploma", {{ scale: 0.35, rotation: -12 }}, {{ scale: 1, rotation: 0, duration: 0.68, ease: "back.out(1.6)" }}, {t_cta + 0.18:.2f});
tl.fromTo("#cta-pill", {{ scale: 0.84, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.55, ease: "power2.out" }}, {t_cta + 0.38:.2f});
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    (proj / "index.html").write_text(doc, encoding="utf-8")
    hud_mov = WORK_ROOT / "v1_hud.mov"
    hf_render(proj, hud_mov, fmt="mov")

    comp_mp4 = WORK_ROOT / "v1_comp.mp4"
    run(
        ["ffmpeg", "-y", "-i", str(manim_mp4), "-i", str(hud_mov),
         "-filter_complex", f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=12,trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[bg];[1:v]fps={FPS},trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[hd];[bg][hd]overlay=0:0:shortest=1,format=yuv420p[v]",
         "-map", "[v]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", str(comp_mp4)],
        "Componiendo V1 Manim + HUD transparente",
    )
    sfx = [{"t": 0.1, "type": "pop", "vol": 0.2}, {"t": 6.6, "type": "whoosh", "vol": 0.22},
           {"t": 13.75, "type": "whoosh", "vol": 0.22}, {"t": 23.22, "type": "laser", "vol": 0.2},
           {"t": 29.01, "type": "pop", "vol": 0.22}, {"t": 37.04, "type": "whoosh", "vol": 0.22},
           {"t": 40.09, "type": "chime", "vol": 0.30}]
    mux_sfx_audio(comp_mp4, out_final, dur, sfx, beats)


# ═══════════════════════ V2: LEMO-OPUSCAR LIDAR SURVEY ═══════════════════════
def build_v2_lidar(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v2_lemo_lidar.mp4"
    t_yt, t_cta = 37.04, 40.09
    proj = WORK_ROOT / "hf_v2_lidar"
    css = """
  #root { background: #05080a; }
  canvas#lidar { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
  .lidar-readout { position: absolute; right: 54px; top: 320px; text-align: right; z-index: 20; font-family: monospace; color: #d4fff0; }
  .lidar-readout .lbl { font-size: 20px; letter-spacing: 0.14em; color: #83c495; }
  .lidar-readout .num { font-size: 62px; font-weight: 800; color: #ffb347; line-height: 1.05; }
  .lidar-title { position: absolute; left: 54px; top: 320px; z-index: 20; max-width: 580px; }
  .lidar-title .k { font-family: monospace; font-size: 20px; color: #ffb347; letter-spacing: 0.14em; margin-bottom: 8px; }
  .lidar-title h1 { font-size: 54px; font-weight: 900; line-height: 1.06; color: #e2f3dc; text-shadow: 0 8px 28px rgba(0,0,0,0.8); }
  .lidar-spec { position: absolute; left: 54px; right: 54px; bottom: 420px; display: flex; justify-content: space-between; font-family: monospace; font-size: 19px; color: rgba(212,255,240,0.72); border-top: 1px solid rgba(212,255,240,0.22); padding-top: 12px; z-index: 20; }
"""
    body = """
  <canvas id="lidar" width="1080" height="1920"></canvas>
  <div class="lidar-title"><div class="k" id="lk">ESCANEO 01 · DUALIDAD</div><h1 id="lh">Una fórmula.<br/>Dos destinos.</h1></div>
  <div class="lidar-readout"><div class="lbl" id="lr-lbl">RETORNO</div><div class="num" id="lr-num">14,200</div></div>
  <div class="lidar-spec"><span id="ls-l">SCAN: NH3-FIELD</span><span id="ls-r">LIBROSA SYNC · LIDAR</span></div>
"""
    js = r"""
  const cv = document.getElementById("lidar");
  const ctx = cv.getContext("2d");
  // Deterministic 2,600 LiDAR points (seeded LCG)
  let seed = 4207;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const PTS = [];
  for (let i = 0; i < 2400; i++) {
    const u = (rnd() - 0.5) * 2.0; // -1..1
    const v = (rnd() - 0.5) * 2.0;
    const dist = Math.hypot(u, v);
    const wave = Math.sin(u * 3.8) * Math.cos(v * 3.2) * 0.42 + Math.exp(-dist * dist * 2.2) * 0.55;
    PTS.push({ x: u, y: wave, z: v, i: rnd() });
  }
  function beatPulse(t) {
    let best = 0;
    for (let k = 0; k < BEATS.length; k++) {
      const d = t - BEATS[k];
      if (d >= 0 && d < 0.28) best = Math.max(best, Math.exp(-d * 14));
    }
    return best;
  }
  function renderLidar(t) {
    ctx.fillStyle = "#05080a";
    ctx.fillRect(0, 0, 1080, 1920);
    const bp = beatPulse(t);
    const rot = t * 0.22;
    const ca = Math.cos(rot), sa = Math.sin(rot);
    const scanX = Math.sin(t * 0.52) * 1.15;
    const dualMode = t < 13.75;
    const ethMode = t >= 13.75 && t < 29.01;

    // Hairline measurement rings
    ctx.strokeStyle = "rgba(212,255,240,0.10)";
    ctx.lineWidth = 1.5;
    for (const r of [240, 380, 500]) {
      ctx.beginPath(); ctx.ellipse(540, 960, r, r * 0.42, 0, 0, Math.PI * 2); ctx.stroke();
    }
    for (let k = 0; k < PTS.length; k++) {
      const p = PTS[k];
      const rx = p.x * ca - p.z * sa;
      const rz = p.x * sa + p.z * ca;
      const depth = 2.8 + rz;
      if (depth <= 0.4) continue;
      const sc = 1040 / depth;
      const sx = 540 + rx * sc;
      const sy = 1000 - (p.y + (ethMode ? Math.exp(-(p.x*p.x+p.z*p.z)*2.4)*0.35 : 0)) * sc * 0.92 + rz * 130;
      const onFront = Math.abs(p.x - scanX) < 0.085;
      let col;
      if (onFront) col = "#d4fff0";
      else if (dualMode) col = p.x < scanX ? `rgba(92,184,132,${0.48 + p.i*0.48})` : `rgba(255,92,108,${0.42 + p.i*0.48})`;
      else if (ethMode) col = (Math.hypot(p.x, p.z) < 0.62) ? `rgba(255,179,71,${0.55 + p.i*0.4})` : `rgba(92,154,122,${0.36 + p.i*0.38})`;
      else col = `rgba(212,255,240,${0.40 + p.i*0.50})`;
      ctx.fillStyle = col;
      const rad = onFront ? 3.8 + bp * 2.2 : (1.7 + p.i * 1.4 + bp * 0.6);
      ctx.fillRect(sx - rad/2, sy - rad/2, rad, rad);
    }
    // Sweeping vertical cool-white scan seam
    const seamX = 540 + scanX * 360;
    const grad = ctx.createLinearGradient(seamX - 60, 0, seamX + 60, 0);
    grad.addColorStop(0, "rgba(212,255,240,0)");
    grad.addColorStop(0.5, `rgba(212,255,240,${0.30 + bp*0.25})`);
    grad.addColorStop(1, "rgba(212,255,240,0)");
    ctx.fillStyle = grad;
    ctx.fillRect(seamX - 60, 480, 120, 960);

    // Hairline target crosshair + leader
    ctx.strokeStyle = "#ffb347";
    ctx.lineWidth = 2;
    const tx = 540 + Math.sin(t * 0.8) * 140, ty = 940 + Math.cos(t * 0.6) * 55;
    ctx.beginPath(); ctx.arc(tx, ty, 22 + bp * 10, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(tx + 24, ty); ctx.lineTo(tx + 120, ty - 60); ctx.lineTo(tx + 230, ty - 60); ctx.stroke();
    ctx.fillStyle = "#ffb347"; ctx.font = "bold 20px monospace";
    ctx.fillText(dualMode ? (scanX > 0 ? "RIESGO" : "VIDA") : (ethMode ? "LÍMITE ÉTICO" : "¿DEBE?"), tx + 124, ty - 70);

    // Copy updates
    const lk = document.getElementById("lk"), lh = document.getElementById("lh"), lrl = document.getElementById("lr-lbl"), lrn = document.getElementById("lr-num");
    if (t < 6.6) { lk.textContent = "NATURALEZA DUAL"; lh.innerHTML = "Una fórmula.<br/>Dos destinos."; lrl.textContent = "MODO"; lrn.textContent = "DUAL"; }
    else if (t < 13.75) { lk.textContent = "MÉTODO NEUTRAL"; lh.innerHTML = "La ciencia<br/>no decide."; lrl.textContent = "SESGO"; lrn.textContent = "0.00"; }
    else if (t < 23.22) { lk.textContent = "CÓDIGO MORAL"; lh.innerHTML = "Ética en<br/>la ciencia."; lrl.textContent = "PUNTOS"; lrn.textContent = (2400 + Math.round(bp*140)).toLocaleString(); }
    else if (t < 29.01) { lk.textContent = "BIÓSFERA"; lh.innerHTML = "Sin límite,<br/>hay daño."; lrl.textContent = "ALERTA"; lrn.textContent = "ALTA"; }
    else { lk.textContent = "INTELIGENCIA TÉCNICA"; lh.innerHTML = "¿Debe hacerse?<br/>¿A qué costo?"; lrl.textContent = "CRITERIO"; lrn.textContent = "ÉTICA"; }
  }
  const driver = { t: 0 };
  tl.to(driver, { t: DUR, duration: DUR, ease: "none", onUpdate: () => renderLidar(driver.t) }, 0);
  renderLidar(0);
"""
    write_base_page(proj, dur, "V2 · LEMO-OPUSCAR LIDAR SURVEY + LIBROSA", body, css, js, cues, beats, t_yt, t_cta, light_theme=False)
    raw = WORK_ROOT / "v2_raw.mp4"
    hf_render(proj, raw)
    sfx = [{"t": 0.1, "type": "laser", "vol": 0.18}, {"t": 6.6, "type": "whoosh", "vol": 0.22},
           {"t": 13.75, "type": "whoosh", "vol": 0.22}, {"t": 23.22, "type": "impact", "vol": 0.20},
           {"t": 29.01, "type": "sparkle", "vol": 0.20}, {"t": 37.04, "type": "whoosh", "vol": 0.22},
           {"t": 40.09, "type": "chime", "vol": 0.30}]
    mux_sfx_audio(raw, out_final, dur, sfx, beats)


# ═══════════════════════ V3: PIXELFX 16-BIT ARCADE ═══════════════════════
def build_v3_pixelfx(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v3_pixelfx_arcade.mp4"
    t_yt, t_cta = 37.04, 40.09
    proj = WORK_ROOT / "hf_v3_pixelfx"
    fx_map = {
        "heal": ("holy", "heal-aoe"),
        "fire": ("fire", "flame-pillar"),
        "tesla": ("lightning", "tesla-coil"),
        "shield": ("holy", "divine-shield"),
        "plasma": ("lightning", "plasma-ball"),
        "sun": ("holy", "sunburst"),
    }
    fx_meta = {}
    if proj.exists():
        shutil.rmtree(proj)
    proj.mkdir(parents=True, exist_ok=True)
    for k, (cat, name) in fx_map.items():
        png = PIXELFX_RECORDS / cat / name / f"{name}.png"
        jsn = PIXELFX_RECORDS / cat / name / f"{name}.json"
        shutil.copy2(png, proj / f"fx_{k}.png")
        meta = json.loads(jsn.read_text(encoding="utf-8"))
        fr0 = meta["frames"][0]["frame"]
        fx_meta[k] = {
            "src": f"./fx_{k}.png",
            "frames": [{"x": f["frame"]["x"], "y": f["frame"]["y"], "w": f["frame"]["w"], "h": f["frame"]["h"]} for f in meta["frames"]],
            "w": fr0["w"], "h": fr0["h"], "n": len(meta["frames"]),
        }

    css = """
  #root { background: #090616; }
  canvas#px { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; image-rendering: pixelated; }
  .px-scan { position: absolute; inset: 0; pointer-events: none; z-index: 4; background: repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0 2px, transparent 2px 6px); opacity: 0.45; }
  .px-head { position: absolute; top: 310px; left: 60px; right: 60px; text-align: center; z-index: 15; }
  .px-k { display: inline-block; padding: 8px 22px; background: #1e1336; border: 3px solid #facc15; color: #facc15; font-family: monospace; font-size: 24px; font-weight: 900; letter-spacing: 0.12em; margin-bottom: 16px; }
  .px-h { font-size: 56px; font-weight: 900; line-height: 1.08; color: #fff; text-shadow: 0 5px 0 #1a0b2e, 0 0 28px rgba(168,85,247,0.55); }
  .px-tags { position: absolute; left: 64px; right: 64px; bottom: 430px; display: flex; justify-content: center; gap: 22px; z-index: 15; font-family: monospace; font-size: 26px; font-weight: 900; }
  .px-tag { padding: 12px 24px; border: 3px solid; background: rgba(9,6,22,0.86); }
"""
    body = """
  <canvas id="px" width="540" height="960"></canvas>
  <div class="px-scan"></div>
  <div class="px-head"><div class="px-k" id="pxk">LVL 01 · NATURALEZA DUAL</div><div class="px-h" id="pxh">¿Fertilizantes o armas?</div></div>
  <div class="px-tags"><span class="px-tag" id="pxt1" style="border-color:#34d399;color:#34d399;">+ VIDA</span><span class="px-tag" id="pxt2" style="border-color:#ff5c6c;color:#ff5c6c;">! RIESGO</span></div>
"""
    js = f"""
  const FX_META = {json.dumps(fx_meta)};
  const IMGS = {{}};
  for (const [k, m] of Object.entries(FX_META)) {{
    const im = new Image(); im.src = m.src; IMGS[k] = im;
  }}
  const cv = document.getElementById("px");
  const ctx = cv.getContext("2d");
  ctx.imageSmoothingEnabled = false;
  function drawSprite(key, t, cx, cy, scale) {{
    const im = IMGS[key], m = FX_META[key];
    if (!im || !im.complete || !m || !m.frames.length) return;
    const idx = Math.floor(t * 24) % m.frames.length;
    const f = m.frames[idx];
    const dw = Math.round(f.w * scale), dh = Math.round(f.h * scale);
    ctx.drawImage(im, f.x, f.y, f.w, f.h, Math.round(cx - dw/2), Math.round(cy - dh/2), dw, dh);
  }}
  function renderPx(t) {{
    // Retro pixel grid background
    ctx.fillStyle = "#090616"; ctx.fillRect(0, 0, 540, 960);
    ctx.strokeStyle = "rgba(124,58,237,0.18)"; ctx.lineWidth = 1;
    for (let x = 0; x < 540; x += 27) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 960); ctx.stroke(); }}
    const offY = (t * 24) % 27;
    for (let y = offY; y < 960; y += 27) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(540, y); ctx.stroke(); }}

    // Glow halo
    const g = ctx.createRadialGradient(270, 500, 10, 270, 500, 260);
    g.addColorStop(0, "rgba(124,58,237,0.28)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(0, 200, 540, 620);

    const kEl = document.getElementById("pxk"), hEl = document.getElementById("pxh");
    const t1 = document.getElementById("pxt1"), t2 = document.getElementById("pxt2");
    if (t < 6.6) {{
      drawSprite("heal", t, 145, 535, 1.35);
      drawSprite("fire", t, 395, 495, 1.25);
      kEl.textContent = "LVL 01 · NATURALEZA DUAL"; hEl.textContent = "¿Fertilizantes o armas?";
      t1.textContent = "+ VIDA"; t1.style.borderColor = "#34d399"; t1.style.color = "#34d399";
      t2.textContent = "! RIESGO"; t2.style.borderColor = "#ff5c6c"; t2.style.color = "#ff5c6c";
    }} else if (t < 13.75) {{
      drawSprite("tesla", t, 270, 505, 1.95);
      kEl.textContent = "LVL 02 · MÉTODO NEUTRAL"; hEl.textContent = "Poder sin juicio moral";
      t1.textContent = "MÉTODO = NEUTRAL"; t1.style.borderColor = "#38bdf8"; t1.style.color = "#38bdf8";
      t2.textContent = "USO = HUMANO"; t2.style.borderColor = "#facc15"; t2.style.color = "#facc15";
    }} else if (t < 23.22) {{
      drawSprite("shield", t, 270, 505, 3.0);
      kEl.textContent = "LVL 03 · ÉTICA ACTIVA"; hEl.textContent = "Código moral estricto";
      t1.textContent = "DISEÑA"; t1.style.borderColor = "#facc15"; t1.style.color = "#facc15";
      t2.textContent = "COMUNICA"; t2.style.borderColor = "#38bdf8"; t2.style.color = "#38bdf8";
    }} else if (t < 29.01) {{
      drawSprite("plasma", t, 270, 500, 2.45);
      kEl.textContent = "LVL 04 · SIN LÍMITE"; hEl.textContent = "Proteger la biósfera";
      t1.textContent = "DERECHOS"; t1.style.borderColor = "#38bdf8"; t1.style.color = "#38bdf8";
      t2.textContent = "PLANETA"; t2.style.borderColor = "#34d399"; t2.style.color = "#34d399";
    }} else {{
      drawSprite("sun", t, 270, 500, 2.55);
      kEl.textContent = "BOSS · INTELIGENCIA TÉCNICA"; hEl.textContent = "¿DEBE hacerse?";
      t1.textContent = "¿PUEDE?"; t1.style.borderColor = "#94a3b8"; t1.style.color = "#94a3b8";
      t2.textContent = "¿DEBE? ★"; t2.style.borderColor = "#facc15"; t2.style.color = "#facc15";
    }}
  }}
  const drv = {{ t: 0 }};
  tl.to(drv, {{ t: DUR, duration: DUR, ease: "none", onUpdate: () => renderPx(drv.t) }}, 0);
  renderPx(0);
"""
    # Keep our copied spritesheets inside proj!
    shutil.copy2(GSAP_VENDOR, proj / "gsap.min.js")
    t_nodes, t_tweens, c_nodes, c_tweens, base_ink, cap_shadow = build_shared_hud_and_captions(cues, dur, light_theme=False)
    doc = f"""<!doctype html><html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="./gsap.min.js"></script><style>
{shared_shell_css(base_ink, cap_shadow, light_theme=False)}
{css}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
{body}
{shared_hud_markup("V3 · PIXELFX 16-BIT REAL + LIBROSA", t_nodes, c_nodes, light_theme=False)}
</div><script>
const BEATS = {json.dumps(beats)};
const DUR = {dur:.3f};
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: DUR, ease: "none" }}, 0);
tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: DUR, ease: "none" }}, 0);
{chr(10).join(t_tweens)}
{chr(10).join(c_tweens)}
tl.fromTo("#scene-yt", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.65, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});
tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.80, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});
tl.fromTo("#cta-diploma", {{ scale: 0.35, rotation: -12 }}, {{ scale: 1, rotation: 0, duration: 0.68, ease: "back.out(1.6)" }}, {t_cta + 0.18:.2f});
tl.fromTo("#cta-pill", {{ scale: 0.84, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.55, ease: "power2.out" }}, {t_cta + 0.38:.2f});
{js}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    (proj / "index.html").write_text(doc, encoding="utf-8")
    raw = WORK_ROOT / "v3_raw.mp4"
    hf_render(proj, raw)
    sfx = [{"t": 0.1, "type": "pop", "vol": 0.22}, {"t": 6.6, "type": "laser", "vol": 0.24},
           {"t": 13.75, "type": "sparkle", "vol": 0.24}, {"t": 23.22, "type": "impact", "vol": 0.22},
           {"t": 29.01, "type": "sparkle", "vol": 0.25}, {"t": 37.04, "type": "whoosh", "vol": 0.22},
           {"t": 40.09, "type": "chime", "vol": 0.30}]
    mux_sfx_audio(raw, out_final, dur, sfx, beats)


# ═══════════════════════ V4: RAPIER 3D RIGID-BODY PHYSICS + THREE.JS ═══════════════════════
def build_v4_rapier(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v4_rapier_physics.mp4"
    t_yt, t_cta = 37.04, 40.09
    sim_json = WORK_ROOT / "rapier_05_frames.json"
    run(["node", str(ROOT / "engine" / "simulate_rapier_05.mjs"), str(sim_json), f"{t_yt + 0.5:.2f}"], "V4 Simulando física real Rapier3D")
    sim_data = json.loads(sim_json.read_text(encoding="utf-8"))

    proj = WORK_ROOT / "hf_v4_rapier"
    if proj.exists():
        shutil.rmtree(proj)
    proj.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, proj / "gsap.min.js")
    shutil.copy2(RAPIER_THREE, proj / "three.module.js")
    # Also copy three.core.js if present (Three r170+ split!)
    tcore = RAPIER_THREE.parent / "three.core.js"
    if tcore.exists():
        shutil.copy2(tcore, proj / "three.core.js")
    shutil.copy2(sim_json, proj / "rapier_data.json")

    css = """
  #root { background: radial-gradient(920px 840px at 50% 42%, #0f2448 0%, #060b18 65%, #03060d 100%); }
  canvas#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
  .rp-head { position: absolute; top: 300px; left: 60px; right: 60px; text-align: center; z-index: 20; }
  .rp-k { display: inline-block; padding: 8px 22px; border-radius: 999px; border: 2px solid #38bdf8; color: #38bdf8; background: rgba(6,11,24,0.72); font-size: 20px; font-weight: 900; letter-spacing: 0.12em; margin-bottom: 14px; }
  .rp-h { font-size: 52px; font-weight: 900; color: #fff; text-shadow: 0 8px 24px rgba(0,0,0,0.8); line-height: 1.08; }
  .rp-leg { position: absolute; bottom: 430px; left: 60px; right: 60px; display: flex; justify-content: space-around; font-size: 22px; font-weight: 800; z-index: 20; }
  .rp-chip { padding: 8px 20px; border-radius: 999px; background: rgba(6,11,24,0.78); border: 2px solid; }
"""
    body = """
  <canvas id="gl" width="1080" height="1920"></canvas>
  <div class="rp-head"><div class="rp-k" id="rpk">FÍSICA REAL · RAPIER 3D</div><div class="rp-h" id="rph">Progreso vs. Riesgo</div></div>
  <div class="rp-leg">
    <span class="rp-chip" style="border-color:#34d399;color:#34d399;">● Progreso</span>
    <span class="rp-chip" style="border-color:#ff5c6c;color:#ff5c6c;">■ Riesgo</span>
    <span class="rp-chip" style="border-color:#facc15;color:#facc15;">◆ Ética</span>
  </div>
"""
    # Inline simulation data as JS module constant to avoid fetch CORS issues on file://
    sim_inline = json.dumps(sim_data)
    t_nodes, t_tweens, c_nodes, c_tweens, base_ink, cap_shadow = build_shared_hud_and_captions(cues, dur, light_theme=False)
    doc = f"""<!doctype html><html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="./gsap.min.js"></script><style>
{shared_shell_css(base_ink, cap_shadow, light_theme=False)}
{css}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
{body}
{shared_hud_markup("V4 · RAPIER 3D PHYSICS + THREE.JS", t_nodes, c_nodes, light_theme=False)}
</div>
<script type="module">
import * as THREE from "./three.module.js";
const SIM = {sim_inline};
const cv = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({{ canvas: cv, antialias: true, alpha: true }});
renderer.setSize(1080, 1920, false);
renderer.setPixelRatio(1);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, 1080 / 1920, 0.1, 80);
camera.position.set(0, 1.5, 11.8);
camera.lookAt(0, 0.1, 0);

scene.add(new THREE.AmbientLight(0xb8d0ff, 0.85));
const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(5, 8, 7); scene.add(key);
const rim = new THREE.DirectionalLight(0x38bdf8, 1.6); rim.position.set(-6, 3, -4); scene.add(rim);
const goldL = new THREE.PointLight(0xfacc15, 2.4, 18); goldL.position.set(0, 4.5, 4); scene.add(goldL);

// Fulcrum pedestal (obsidian + gold tip)
const base = new THREE.Mesh(
  new THREE.CylinderGeometry(1.4, 1.8, 0.5, 32),
  new THREE.MeshStandardMaterial({{ color: 0x0f172a, metalness: 0.4, roughness: 0.28 }})
);
base.position.set(0, -4.1, 0); scene.add(base);
const pillar = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.34, 3.6, 24),
  new THREE.MeshStandardMaterial({{ color: 0xd4a43a, metalness: 0.85, roughness: 0.24 }})
);
pillar.position.set(0, -2.15, 0); scene.add(pillar);
const pivotBall = new THREE.Mesh(
  new THREE.SphereGeometry(0.32, 24, 16),
  new THREE.MeshStandardMaterial({{ color: 0xfacc15, metalness: 0.9, roughness: 0.2 }})
);
pivotBall.position.set(0, -0.3, 0); scene.add(pivotBall);

// Tilting beam
const beamMesh = new THREE.Mesh(
  new THREE.BoxGeometry(6.2, 0.28, 1.1),
  new THREE.MeshStandardMaterial({{ color: 0x1e293b, metalness: 0.65, roughness: 0.28 }})
);
scene.add(beamMesh);
const endL = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.7, 1.1), new THREE.MeshStandardMaterial({{ color: 0x34d399, emissive: 0x0a3d2e }}));
endL.position.set(-3.05, 0.25, 0); beamMesh.add(endL);
const endR = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.7, 1.1), new THREE.MeshStandardMaterial({{ color: 0xff5c6c, emissive: 0x450a14 }}));
endR.position.set(3.05, 0.25, 0); beamMesh.add(endR);

// Dynamic body meshes
const meshes = {{}};
for (const s of SIM.spawns) {{
  let geo;
  if (s.kind === "sphere") geo = new THREE.SphereGeometry(s.r, 24, 16);
  else if (s.kind === "box") geo = new THREE.BoxGeometry(s.r * 2, s.r * 2, s.r * 2);
  else geo = new THREE.OctahedronGeometry(s.r * 1.12, 0);
  const mat = new THREE.MeshStandardMaterial({{
    color: new THREE.Color(s.color),
    metalness: s.kind === "box" ? 0.55 : 0.35,
    roughness: 0.22,
    emissive: new THREE.Color(s.color),
    emissiveIntensity: 0.28
  }});
  const m = new THREE.Mesh(geo, mat);
  m.visible = false;
  scene.add(m);
  meshes[s.id] = m;
}}

function renderRapier(t) {{
  const fi = Math.max(0, Math.min(SIM.frames.length - 1, Math.round(t * SIM.fps)));
  const fr = SIM.frames[fi];
  beamMesh.position.set(fr.beam[0], fr.beam[1], fr.beam[2]);
  beamMesh.quaternion.set(fr.beam[3], fr.beam[4], fr.beam[5], fr.beam[6]);
  for (const s of SIM.spawns) {{
    const m = meshes[s.id];
    const st = fr.objs[s.id];
    if (st) {{
      m.visible = true;
      m.position.set(st[0], st[1], st[2]);
      m.quaternion.set(st[3], st[4], st[5], st[6]);
    }} else {{
      m.visible = false;
    }}
  }}
  camera.position.x = Math.sin(t * 0.24) * 1.25;
  camera.lookAt(0, 0.05, 0);
  renderer.render(scene, camera);

  const rk = document.getElementById("rpk"), rh = document.getElementById("rph");
  if (t < 6.6) {{ rk.textContent = "FÍSICA REAL · RAPIER 3D"; rh.textContent = "Progreso vs. Riesgo"; }}
  else if (t < 13.75) {{ rk.textContent = "MÉTODO NEUTRAL"; rh.textContent = "La gravedad inclina la balanza"; }}
  else if (t < 23.22) {{ rk.textContent = "CONTRAPESO ÉTICO"; rh.textContent = "El código moral estabiliza"; }}
  else if (t < 29.01) {{ rk.textContent = "LÍMITES REALES"; rh.textContent = "Derechos y biósfera"; }}
  else {{ rk.textContent = "EQUILIBRIO"; rh.textContent = "¿DEBE hacerse?"; }}
}}

window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.2f}, ease: "none" }}, 0);
tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur:.2f}, ease: "none" }}, 0);
{chr(10).join(t_tweens)}
{chr(10).join(c_tweens)}
const drv = {{ t: 0 }};
tl.to(drv, {{ t: {dur:.2f}, duration: {dur:.2f}, ease: "none", onUpdate: () => renderRapier(drv.t) }}, 0);
tl.fromTo("#scene-yt", {{ opacity: 1, clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.65, ease: "power2.inOut" }}, {t_yt - 0.14:.2f});
tl.fromTo("#scene-cta", {{ opacity: 1, clipPath: "circle(0% at 50% 45%)" }}, {{ clipPath: "circle(138% at 50% 45%)", duration: 0.80, ease: "power2.inOut" }}, {t_cta - 0.12:.2f});
tl.fromTo("#cta-diploma", {{ scale: 0.35, rotation: -12 }}, {{ scale: 1, rotation: 0, duration: 0.68, ease: "back.out(1.6)" }}, {t_cta + 0.18:.2f});
tl.fromTo("#cta-pill", {{ scale: 0.84, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.55, ease: "power2.out" }}, {t_cta + 0.38:.2f});
renderRapier(0);
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    (proj / "index.html").write_text(doc, encoding="utf-8")
    raw = WORK_ROOT / "v4_raw.mp4"
    hf_render(proj, raw)
    sfx = [{"t": 0.6, "type": "pop", "vol": 0.16}, {"t": 4.5, "type": "impact", "vol": 0.24},
           {"t": 5.8, "type": "impact", "vol": 0.22}, {"t": 14.0, "type": "boom", "vol": 0.26},
           {"t": 23.8, "type": "sparkle", "vol": 0.20}, {"t": 30.2, "type": "chime", "vol": 0.24},
           {"t": 37.04, "type": "whoosh", "vol": 0.22}, {"t": 40.09, "type": "chime", "vol": 0.30}]
    mux_sfx_audio(raw, out_final, dur, sfx, beats)


# ═══════════════════════ V5: BLENDER 5.0.1 + VIDEO SHOTCRAFT 2.5D UI ═══════════════════════
def build_v5_blender_shotcraft(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v5_blender_shotcraft.mp4"
    t_split, t_yt, t_cta = 13.75, 37.04, 40.09

    # Render clean Blender 5.0.1 Acto 1 (Part 1 + Part 2)
    b_parts = []
    for p, fc in [("1", 212), ("2", 212)]:
        sp = WORK_ROOT / f"b05_p{p}.json"
        out_png = WORK_ROOT / f"b05_p{p}.png"
        fdir = WORK_ROOT / f"b05_p{p}"
        if fdir.exists():
            shutil.rmtree(fdir)
        fdir.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps({"frame_count": fc}), encoding="utf-8")
        run(["blender", "-b", "--factory-startup", "--python", str(ROOT / "engine" / "scenes" / "r05_1_intro3d.py"),
             "--", "--spec", str(sp), "--out", str(out_png), "--fps", str(FPS), "--samples", "16", "--res-scale", "67", "--part", p],
            f"V5 Blender 5.0.1 Acto 1 parte {p}")
        pmp4 = WORK_ROOT / f"b05_p{p}.mp4"
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(fdir / "frame_%04d.png"),
             "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,vignette=angle=PI/6",
             "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", str(pmp4)],
            f"Empaquetando Blender parte {p}")
        b_parts.append(pmp4)

    intro_clean = WORK_ROOT / "v5_intro3d_clean.mp4"
    run(["ffmpeg", "-y", "-i", str(b_parts[0]), "-i", str(b_parts[1]),
         "-filter_complex", "[0:v][1:v]xfade=transition=fade:duration=0.25:offset=6.817,format=yuv420p[v]",
         "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", str(intro_clean)],
        "Uniendo Blender 5.0.1 intro 3D limpio")

    # Shotcraft 2.5D UI Motion body (Acto 2 + CTA)
    proj = WORK_ROOT / "hf_v5_shotcraft"
    css = """
  #root { background: radial-gradient(960px 800px at 50% 35%, #18326b 0%, #070e1f 62%, #03060d 100%); perspective: 1300px; }
  .sc-stage { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; padding: 260px 58px 440px; transform-style: preserve-3d; z-index: 12; }
  .sc-card { position: absolute; width: 880px; border-radius: 34px; padding: 44px; background: linear-gradient(155deg, rgba(16,28,54,0.92), rgba(7,12,26,0.95)); border: 2px solid rgba(56,189,248,0.52); box-shadow: 0 40px 90px rgba(0,0,0,0.72), inset 0 1px 0 rgba(255,255,255,0.22); opacity: 0; transform-style: preserve-3d; }
  .sc-chrome { display: flex; align-items: center; gap: 10px; margin-bottom: 26px; padding-bottom: 18px; border-bottom: 1px solid rgba(148,163,184,0.22); }
  .sc-dot { width: 14px; height: 14px; border-radius: 50%; }
  .sc-url { margin-left: 14px; padding: 6px 18px; border-radius: 999px; background: rgba(7,11,20,0.78); color: #38bdf8; font-family: monospace; font-size: 20px; font-weight: 700; }
  .sc-k { font-size: 22px; font-weight: 900; color: #facc15; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 12px; }
  .sc-h { font-size: 54px; font-weight: 900; line-height: 1.08; color: #fff; margin-bottom: 18px; }
  .sc-p { font-size: 30px; color: #cbd5e1; line-height: 1.32; }
  .sc-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; margin-top: 26px; }
  .sc-mini { padding: 20px 14px; border-radius: 20px; background: rgba(56,189,248,0.12); border: 2px solid rgba(56,189,248,0.38); text-align: center; font-size: 24px; font-weight: 800; color: #e0f2fe; }
"""
    body = """
  <div class="sc-stage">
    <div class="sc-card" id="sc-a">
      <div class="sc-chrome"><span class="sc-dot" style="background:#ff6b5e"></span><span class="sc-dot" style="background:#facc15"></span><span class="sc-dot" style="background:#34d399"></span><span class="sc-url">jovenesstem.com/etica</span></div>
      <div class="sc-k">Shotcraft 2.5D · Código Moral</div>
      <div class="sc-h">Ética en la Ciencia</div>
      <div class="sc-p">Reglas claras que guían cada paso del laboratorio al mundo real.</div>
      <div class="sc-grid">
        <div class="sc-mini" style="border-color:#38bdf8;color:#38bdf8;">Diseña</div>
        <div class="sc-mini" style="border-color:#facc15;color:#facc15;">Realiza</div>
        <div class="sc-mini" style="border-color:#34d399;color:#34d399;">Comunica</div>
      </div>
    </div>
    <div class="sc-card" id="sc-b" style="border-color:rgba(255,92,108,0.65);">
      <div class="sc-chrome"><span class="sc-dot" style="background:#ff6b5e"></span><span class="sc-dot" style="background:#facc15"></span><span class="sc-dot" style="background:#34d399"></span><span class="sc-url">alerta.biosfera</span></div>
      <div class="sc-k" style="color:#ff5c6c;">Sin Límites Éticos</div>
      <div class="sc-h">¿A qué costo?</div>
      <div class="sc-p">El ingenio humano sin responsabilidad puede atropellar derechos humanos y dañar la biósfera.</div>
    </div>
    <div class="sc-card" id="sc-c" style="border-color:rgba(250,204,21,0.72);">
      <div class="sc-chrome"><span class="sc-dot" style="background:#ff6b5e"></span><span class="sc-dot" style="background:#facc15"></span><span class="sc-dot" style="background:#34d399"></span><span class="sc-url">jovenesstem.com/tutor-ia</span></div>
      <div class="sc-k" style="color:#34d399;">Tutor IA Socrático · Gratis</div>
      <div class="sc-h">¿Debe hacerse?</div>
      <div class="sc-p">Practica criterio científico y desbloquea tu certificado JovenSTEM en línea.</div>
    </div>
  </div>
"""
    js = f"""
  tl.set("#sc-a", {{ opacity: 1, rotateY: -18, rotateX: 8, z: -80 }}, {t_split:.2f});
  tl.to("#sc-a", {{ rotateY: 6, rotateX: -3, z: 40, duration: 4.5, ease: "power2.inOut" }}, {t_split:.2f});
  tl.to("#sc-a", {{ opacity: 0, rotateY: 22, x: -160, duration: 0.65, ease: "power2.in" }}, 22.8);
  tl.fromTo("#sc-b", {{ opacity: 0, rotateY: -24, rotateX: 10, x: 180 }}, {{ opacity: 1, rotateY: 4, rotateX: -4, x: 0, duration: 0.75, ease: "power2.out" }}, 23.1);
  tl.to("#sc-b", {{ rotateY: -6, duration: 5.0, ease: "sine.inOut" }}, 23.85);
  tl.to("#sc-b", {{ opacity: 0, y: -90, rotateX: 18, duration: 0.6, ease: "power2.in" }}, 28.6);
  tl.fromTo("#sc-c", {{ opacity: 0, scale: 0.86, rotateX: -14, y: 120 }}, {{ opacity: 1, scale: 1, rotateX: 0, rotateY: -5, y: 0, duration: 0.80, ease: "power2.out" }}, 29.0);
  tl.to("#sc-c", {{ rotateY: 7, duration: 7.2, ease: "sine.inOut" }}, 29.8);
"""
    write_base_page(proj, dur, "V5 · BLENDER 5.0 + SHOTCRAFT 2.5D", body, css, js, cues, beats, t_yt, t_cta, light_theme=False)
    body_mp4 = WORK_ROOT / "v5_body.mp4"
    hf_render(proj, body_mp4)

    # Transparent HUD over Blender Acto 1
    hud_proj = WORK_ROOT / "hf_v5_hud"
    if hud_proj.exists():
        shutil.rmtree(hud_proj)
    hud_proj.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, hud_proj / "gsap.min.js")
    t_nodes, t_tweens, c_nodes, c_tweens, base_ink, cap_shadow = build_shared_hud_and_captions(cues, dur, light_theme=False)
    hdoc = f"""<!doctype html><html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="./gsap.min.js"></script><style>
{shared_shell_css(base_ink, cap_shadow, light_theme=False)}
html, body, #root {{ background: transparent !important; }}
.st {{ position:absolute; top:0; left:0; right:0; height:290px; background:linear-gradient(180deg, rgba(4,7,15,0.72), transparent); }}
.sb {{ position:absolute; bottom:0; left:0; right:0; height:430px; background:linear-gradient(0deg, rgba(4,7,15,0.86), transparent); }}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{t_split + 0.30:.2f}" data-width="1080" data-height="1920">
<div class="st"></div><div class="sb"></div>
{shared_hud_markup("V5 · BLENDER 5.0 + SHOTCRAFT 2.5D", t_nodes, c_nodes, light_theme=False)}
</div><script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: {(t_split+0.3)/dur:.4f}, duration: {t_split+0.3:.2f}, ease: "none" }}, 0);
tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {314.16*(t_split+0.3)/dur:.2f}, duration: {t_split+0.3:.2f}, ease: "none" }}, 0);
{chr(10).join(t_tweens[:int(t_split)+4])}
{chr(10).join(c_tweens)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>"""
    (hud_proj / "index.html").write_text(hdoc, encoding="utf-8")
    hud_mov = WORK_ROOT / "v5_hud.mov"
    hf_render(hud_proj, hud_mov, fmt="mov")

    comp_mp4 = WORK_ROOT / "v5_comp.mp4"
    t_act1 = t_split + 0.28
    fc = (
        f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=rgba[bg1];"
        f"[1:v]fps={FPS},trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=rgba[hd1];"
        f"[bg1][hd1]overlay=0:0:shortest=1,format=yuv420p[a1];"
        f"[2:v]fps={FPS},trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p[a2];"
        f"[a1][a2]xfade=transition=fade:duration=0.28:offset={t_split:.3f},format=yuv420p[v]"
    )
    run(["ffmpeg", "-y", "-i", str(intro_clean), "-i", str(hud_mov), "-i", str(body_mp4),
         "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", str(comp_mp4)],
        "Componiendo V5 Blender 3D + Shotcraft 2.5D")
    sfx = [{"t": 0.1, "type": "pop", "vol": 0.2}, {"t": 6.8, "type": "whoosh", "vol": 0.22},
           {"t": 13.75, "type": "whoosh", "vol": 0.24}, {"t": 23.1, "type": "impact", "vol": 0.2},
           {"t": 29.0, "type": "sparkle", "vol": 0.22}, {"t": 37.04, "type": "whoosh", "vol": 0.22},
           {"t": 40.09, "type": "chime", "vol": 0.30}]
    mux_sfx_audio(comp_mp4, out_final, dur, sfx, beats)


# ═══════════════════════ V6: LEMO-OPUSCAR WATERCOLOR NOTEBOOK ═══════════════════════
def build_v6_watercolor(cues, dur: float, beats: list[float]):
    out_final = EXPORT_DIR / "0.5_reel1_v6_lemo_watercolor.mp4"
    t_yt, t_cta = 37.04, 40.09
    proj = WORK_ROOT / "hf_v6_watercolor"
    css = """
  #root { background: #f3ebdc; }
  canvas#wc { position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 2; }
  .wc-head { position: absolute; top: 300px; left: 74px; right: 74px; z-index: 20; text-align: center; }
  .wc-k { font-family: monospace; font-size: 20px; letter-spacing: 0.16em; color: #c8442a; font-weight: 800; margin-bottom: 10px; }
  .wc-h { font-family: Georgia, serif; font-size: 62px; font-style: italic; font-weight: 700; color: #1f1a16; line-height: 1.08; }
  .wc-note { position: absolute; bottom: 420px; left: 90px; right: 90px; text-align: center; font-family: Georgia, serif; font-style: italic; font-size: 30px; color: #544638; z-index: 20; }
"""
    body = """
  <canvas id="wc" width="1080" height="1920"></canvas>
  <div class="wc-head"><div class="wc-k" id="wck">CUADERNO NATURALISTA</div><div class="wc-h" id="wch">Naturaleza dual</div></div>
  <div class="wc-note" id="wcn">Lámina I · De la química al criterio ético</div>
"""
    js = r"""
  tl.to(".footer-brand", { color: "#e2e8f0", duration: 0.2 }, 36.9);
  const cv = document.getElementById("wc");
  const ctx = cv.getContext("2d");
  // Pre-generate fibrous warm cotton paper once (Lemo-Opuscar watercolor grammar)
  const paper = document.createElement("canvas");
  paper.width = 1080; paper.height = 1920;
  const pc = paper.getContext("2d");
  pc.fillStyle = "#f3ebdc"; pc.fillRect(0, 0, 1080, 1920);
  let s = 1337;
  const rn = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  for (let i = 0; i < 4200; i++) {
    const x = rn() * 1080, y = rn() * 1920, a = rn() * Math.PI * 2, len = 6 + rn() * 16;
    pc.strokeStyle = rn() > 0.5 ? "rgba(120,96,70,0.065)" : "rgba(255,250,240,0.12)";
    pc.lineWidth = 1;
    pc.beginPath(); pc.moveTo(x, y); pc.lineTo(x + Math.cos(a)*len, y + Math.sin(a)*len); pc.stroke();
  }
  const vig = pc.createRadialGradient(540, 960, 260, 540, 960, 1180);
  vig.addColorStop(0, "rgba(0,0,0,0)"); vig.addColorStop(1, "rgba(110,85,58,0.22)");
  pc.fillStyle = vig; pc.fillRect(0, 0, 1080, 1920);

  function washBlob(cx, cy, r, rgba, seedVal, prog) {
    if (prog <= 0.01) return;
    ctx.save(); ctx.globalAlpha = Math.min(1, prog);
    for (let pass = 0; pass < 3; pass++) {
      ctx.fillStyle = rgba;
      ctx.beginPath();
      for (let i = 0; i <= 28; i++) {
        const a = (i / 28) * Math.PI * 2;
        const wob = 1 + 0.14 * Math.sin(a * 3 + seedVal + pass * 1.4) + 0.07 * Math.cos(a * 5 - pass);
        const rr = r * wob * Math.min(1, prog * 1.15);
        const px = cx + Math.cos(a) * rr, py = cy + Math.sin(a) * rr;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  function inkStroke(x1, y1, x2, y2, col, w, prog) {
    if (prog <= 0.01) return;
    const p = Math.min(1, prog);
    ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x1 + (x2-x1)*p, y1 + (y2-y1)*p); ctx.stroke();
  }

  function renderWc(t) {
    ctx.drawImage(paper, 0, 0);
    const wk = document.getElementById("wck"), wh = document.getElementById("wch"), wn = document.getElementById("wcn");
    if (t < 13.75) {
      const p1 = Math.min(1, t / 2.6);
      const p2 = Math.min(1, Math.max(0, (t - 2.4) / 2.6));
      washBlob(330, 960, 210, "rgba(78,110,60,0.22)", 1.1, p1);
      washBlob(750, 960, 210, "rgba(200,68,42,0.20)", 2.7, p2);
      // Botanical stem left
      inkStroke(330, 1140, 330, 770, "#2f4725", 7, p1);
      for (let i = 0; i < 4; i++) {
        const lp = Math.max(0, (p1 - i * 0.16) * 1.4);
        washBlob(330 + (i%2?-55:55), 1040 - i*65, 38, "rgba(114,148,84,0.34)", i*2.1, lp);
      }
      // Vermilion warning wash & ink cross right
      washBlob(750, 940, 120, "rgba(200,68,42,0.24)", 5.2, p2);
      inkStroke(680, 870, 820, 1010, "#8f2c1b", 7, p2);
      inkStroke(820, 870, 680, 1010, "#8f2c1b", 7, p2);
      // Dividing ink rule
      inkStroke(540, 690, 540, 1210, "rgba(31,26,22,0.35)", 2, Math.min(1, t/1.5));
      wk.textContent = t < 6.6 ? "LÁMINA I · NATURALEZA DUAL" : "LÁMINA II · MÉTODO NEUTRAL";
      wh.textContent = t < 6.6 ? "Vida y riesgo" : "La ciencia no decide";
      wn.textContent = t < 6.6 ? "Fertilizantes frente a armas" : "El propósito lo elige la humanidad";
    } else if (t < 29.01) {
      const p = Math.min(1, (t - 13.75) / 2.2);
      const tilt = Math.sin((t - 13.75) * 1.1) * Math.exp(-(t - 13.75) * 0.25) * 48;
      washBlob(540, 950, 310, "rgba(196,158,76,0.16)", 3.3, p);
      inkStroke(540, 1180, 540, 820, "#3b2f24", 8, p);
      inkStroke(410, 1180, 670, 1180, "#3b2f24", 8, p);
      inkStroke(240, 820 + tilt, 840, 820 - tilt, "#3b2f24", 8, p);
      washBlob(280, 960 + tilt, 95, "rgba(78,110,60,0.30)", 1.9, p);
      washBlob(800, 960 - tilt, 95, "rgba(200,68,42,0.28)", 4.4, p);
      wk.textContent = t < 23.22 ? "LÁMINA III · CÓDIGO MORAL" : "LÁMINA IV · BIÓSFERA";
      wh.textContent = t < 23.22 ? "Ética en equilibrio" : "Cuidar los límites";
      wn.textContent = t < 23.22 ? "Diseñar · Realizar · Comunicar" : "Derechos humanos y planeta";
    } else {
      const p = Math.min(1, (t - 29.01) / 2.0);
      washBlob(540, 940, 290, "rgba(196,158,76,0.26)", 6.1, p);
      ctx.save(); ctx.strokeStyle = "#8f2c1b"; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(540, 940, 210 * p, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
      ctx.fillStyle = "#1f1a16"; ctx.font = "italic bold 66px Georgia, serif"; ctx.textAlign = "center";
      ctx.globalAlpha = p; ctx.fillText("¿Debe hacerse?", 540, 962); ctx.globalAlpha = 1;
      wk.textContent = "CONCLUSIÓN · CRITERIO";
      wh.textContent = "Inteligencia técnica";
      wn.textContent = "El valor real de saber preguntar a qué costo";
    }
  }
  const drv = { t: 0 };
  tl.to(drv, { t: DUR, duration: DUR, ease: "none", onUpdate: () => renderWc(drv.t) }, 0);
  renderWc(0);
"""
    write_base_page(proj, dur, "V6 · LEMO-OPUSCAR WATERCOLOR + LIBROSA", body, css, js, cues, beats, t_yt, t_cta, light_theme=True)
    raw = WORK_ROOT / "v6_raw.mp4"
    hf_render(proj, raw)
    sfx = [{"t": 0.1, "type": "soft_bell", "vol": 0.22}, {"t": 6.6, "type": "pencil_write", "vol": 0.22},
           {"t": 13.75, "type": "whoosh", "vol": 0.18}, {"t": 23.22, "type": "soft_bell", "vol": 0.20},
           {"t": 29.01, "type": "chime", "vol": 0.24}, {"t": 37.04, "type": "whoosh", "vol": 0.20},
           {"t": 40.09, "type": "chime", "vol": 0.28}]
    mux_sfx_audio(raw, out_final, dur, sfx, beats)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--only", default="", help="Ej. v1,v3 o vacío para todas (v1..v6)")
    args = p.parse_args()
    targets = {x.strip() for x in args.only.split(",") if x.strip()} if args.only else {"v1", "v2", "v3", "v4", "v5", "v6"}

    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    cues = _parse_vtt_cues(VTT_FILE)
    dur = round(get_dur(AUDIO_MP3), 2)
    beats = load_beats()
    print(f"==> Audio 0.5_reel1: {dur:.2f}s | {len(beats)} beats Librosa | targets={sorted(targets)}", flush=True)

    builders = {
        "v1": build_v1_manim,
        "v2": build_v2_lidar,
        "v3": build_v3_pixelfx,
        "v4": build_v4_rapier,
        "v5": build_v5_blender_shotcraft,
        "v6": build_v6_watercolor,
    }
    for k in ["v1", "v2", "v3", "v4", "v5", "v6"]:
        if k in targets:
            builders[k](cues, dur, beats)

    print("\nALL_DEMOS_DONE", flush=True)
    for f in sorted(EXPORT_DIR.glob("0.5_reel1_v*.mp4")):
        print(f"  {f.name} ({f.stat().st_size / (1024*1024):.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
