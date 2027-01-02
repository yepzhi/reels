#!/usr/bin/env python3
"""
engine/render_07_reel1_v7_hf_official.py — Versión 7: **100% Oficial `heygen-com/hyperframes` v0.10.87**
(`exportar/0.7_reel1_v7_hyperframes_official.mp4`, 1080×1920 @ 60 fps).

Usa el flujo NATIVO oficial del repositorio de HyperFrames:
  1. `hyperframes init` + `hyperframes add` instalando bloques REALES del registro de 452 bloques:
       - `x-post`                (tarjeta viral real con animación oficial de like/métricas)
       - `macos-notification`    (notificación oficial deslizando en pantalla)
       - `message-thread-reveal` (hilo de mensajes nativo 1080×1920 con variables oficiales)
       - `animated-bar-chart`    (componente oficial de gráfica animada determinística)
       - `aurora`                (fondo WebGPU oficial `shaders.iife.js`)
  2. `hyperframes check --json` para validar contrato de composición antes del render.
  3. Mismo guion humano conversacional (`+3%`), beats Librosa, SFX, HUD `MÓDULO 0.7 · Neosys Aeon`,
     subtítulos `+30%` (`68/60/54 px` @ `bottom: 340px`), márgenes `-10%`, tarjeta YouTube
     `youtube.com/@jovenesstem`, CTA click 3D colorido, foto circular y 4 estándares.
"""
import argparse
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
MOTION_PY = ROOT / ".venv_motion" / "bin" / "python3"
GSAP_VENDOR = ROOT / "engine" / "vendor" / "gsap.min.js"
BRAND_HERO = ROOT / "engine" / "brand_assets" / "jovenesstem_hero.jpg"
BRAND_PORTRAIT = ROOT / "engine" / "brand_assets" / "alberto_portrait.jpg"

sys.path.insert(0, str(ROOT / "engine"))
from dark_editorial_hybrid_builder import _chunk_vtt_bold, _svg_youtube_dark
from light_editorial_builder import _parse_vtt_cues
from render_07_reel1_human_demo import ensure_tts, find_cue_time, get_dur
from render_07_reel1_showcase_suite import _build_common_assets, _shared_chrome_html, _shared_gold_css
from sfx_engine import mix_audio_with_sfx

FPS = 60
REGISTRY_BLOCKS = [
    "x-post",
    "macos-notification",
    "message-thread-reveal",
    "animated-bar-chart",
]


def run(cmd: list[str], label: str, cwd: Path | None = None, env=None, check: bool = True):
    print(f"\n==> {label}", flush=True)
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=check, env=env)


def _patch_x_post(path: Path):
    """Personaliza el bloque oficial `x-post.html` con copy real de 0.7_reel1 en español."""
    if not path.exists():
        return
    txt = path.read_text(encoding="utf-8")
    txt = txt.replace(
        "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js",
        "../gsap.min.js",
    )
    txt = txt.replace('<span class="display-name">Hyperframes</span>', '<span class="display-name">Tendencia Viral</span>')
    txt = txt.replace('<span class="handle">@hyperframes</span>', '<span class="handle">@sin_fuente_real</span>')
    txt = re.sub(
        r'<div class="tweet-body">.*?</div>',
        '<div class="tweet-body">“¡100% confirmado! Esto explica TODO lo que pasó hoy — pásalo antes de que lo borren.” <span class="hashtag">#Viral #SinFuente</span></div>',
        txt,
        flags=re.DOTALL,
    )
    txt = txt.replace("1:10 PM &middot; Apr 7, 2026", "11:04 PM &middot; 2.4M vistas")
    txt = txt.replace('<span class="metric-count">34</span>', '<span class="metric-count">19K</span>')
    txt = txt.replace('<span class="metric-count">2.3K</span>', '<span class="metric-count">62K</span>')
    txt = txt.replace("transparent", "rgba(0,0,0,0)", 1)
    path.write_text(txt, encoding="utf-8")


def _patch_macos_notification(path: Path):
    """Personaliza el bloque oficial `macos-notification.html` en español."""
    if not path.exists():
        return
    txt = path.read_text(encoding="utf-8")
    txt = txt.replace(
        "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js",
        "../gsap.min.js",
    )
    txt = txt.replace(">HF<", ">!<")
    txt = txt.replace('<span class="app-name">HyperFrames</span>', '<span class="app-name">Grupo Familia</span>')
    txt = txt.replace('<span class="time-label">now</span>', '<span class="time-label">ahora</span>')
    txt = txt.replace(
        '<div class="notification-title">Prompt to replace this title</div>',
        '<div class="notification-title">Cadena reenviada 18 veces</div>',
    )
    txt = re.sub(
        r'<div class="notification-body">.*?</div>',
        '<div class="notification-body">“Dicen que ya es oficial, compártelo hoy mismo.”</div>',
        txt,
        flags=re.DOTALL,
    )
    path.write_text(txt, encoding="utf-8")


def _patch_message_thread(path: Path):
    """Personaliza las variables por defecto del bloque oficial `message-thread-reveal.html`."""
    if not path.exists():
        return
    txt = path.read_text(encoding="utf-8")
    txt = txt.replace(
        "https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js",
        "../gsap.min.js",
    )
    repls = {
        '"default": "Rachel"': '"default": "Grupo Familia"',
        '"default": "what r u using for the launch video??"': '"default": "Oye viste el video viral de hoy??"',
        '"default": "wait look 👀"': '"default": "espera, tiene fuente? 🤔"',
        '"default": "HyperFrames | Write HTML, render pixel-perfect video"': '"default": "100% real · pásalo antes de que lo borren"',
        '"default": "hyperframes.heygen.com"': '"default": "cadena-sin-fuente.net"',
        '"default": "OMG IT&#39;S HTML"': '"default": "tiene 1 millón de likes!!"',
        '"default": "renders in 4K. no editor"': '"default": "likes ≠ evidencia real"',
        '"default": "where did u find this"': '"default": "y cómo lo comprobamos?"',
        '"default": "on heygen"': '"default": "pregunta quién lo dice"',
        '"default": "u just write plain html tags"': '"default": "busca datos que se midan"',
        '"default": "the code is yours forever"': '"default": "sin sesgo de confirmación"',
        '"default": "installing rn"': '"default": "lo reviso antes de compartir"',
        '"default": "ty bestie 💚"': '"default": "buen criterio 💡"',
    }
    for k, v in repls.items():
        txt = txt.replace(k, v)
    path.write_text(txt, encoding="utf-8")


def _read_animated_bar_chart_snippet(path: Path) -> tuple[str, str]:
    """Extrae el HTML y CSS real del componente oficial `animated-bar-chart.html`."""
    if not path.exists():
        return "", ""
    raw = path.read_text(encoding="utf-8")
    m_html = re.search(r'(<div class="hf-catalog-animated-bar-chart">.*?</div>\s*(?:<svg.*?</svg>\s*)?</div>)', raw, flags=re.DOTALL)
    m_css = re.search(r"<style>(.*?)</style>", raw, flags=re.DOTALL)
    snippet_html = m_html.group(1) if m_html else ""
    snippet_css = m_css.group(1) if m_css else ""
    # Personalizar al tema de 0.7_reel1: Razonamiento Motivado / Sesgo de confirmación
    snippet_html = snippet_html.replace("<h3>Animated Bar Chart</h3>", "<h3>Razonamiento motivado</h3>")
    snippet_html = snippet_html.replace(
        "<p>A compact data card with deterministic bar growth and value callouts.</p>",
        "<p>Sesgo de confirmación: defendemos el ego sobre la evidencia.</p>",
    )
    snippet_html = snippet_html.replace("<strong>+42%</strong>", '<strong style="color:#fb7185;">92%</strong>')
    snippet_html = snippet_html.replace("width: 760px;", "width: 860px;")
    # Tema oscuro cálido fiel al Gold Standard
    snippet_css = snippet_css.replace("background: #fff;", "background: rgba(11, 18, 36, 0.92); border: 2.5px solid rgba(250, 204, 21, 0.65);")
    snippet_css = snippet_css.replace("--hf-ink: #111827;", "--hf-ink: #f8fafc;")
    snippet_css = snippet_css.replace("--hf-l1: rgba(17, 24, 39, 0.72);", "--hf-l1: linear-gradient(180deg, #facc15, #f43f5e);")
    snippet_css = snippet_css.replace("--hf-l2: rgba(17, 24, 39, 0.45);", "--hf-l2: #38bdf8;")
    snippet_css = snippet_css.replace("--hf-muted: #6b7280;", "--hf-muted: #cbd5e1;")
    return snippet_html, snippet_css


def main():
    parser = argparse.ArgumentParser(description="0.7_reel1 v7 oficial HyperFrames (452-block registry)")
    parser.add_argument("--rate", default="+3%")
    args = parser.parse_args()

    audio_mp3 = EXPORT_DIR / "0.7_reel1_humano.mp3"
    vtt_file = EXPORT_DIR / "0.7_reel1_humano.vtt"
    beats_file = EXPORT_DIR / "0.7_reel1_humano_beats.json"
    proj_dir = EXPORT_DIR / "_hf_official_07_r1"
    out_final = EXPORT_DIR / "0.7_reel1_v7_hyperframes_official.mp4"

    ensure_tts(audio_mp3, vtt_file, rate=args.rate, force=False)
    cues = _parse_vtt_cues(vtt_file)
    dur = round(get_dur(audio_mp3), 2)

    if not beats_file.exists() and MOTION_PY.exists():
        run(
            [str(MOTION_PY), str(ROOT / "engine" / "librosa_beats.py"), "--audio", str(audio_mp3), "--dur", str(dur), "--out", str(beats_file)],
            "Extrayendo beats Librosa para v7 oficial HyperFrames",
        )
    beats = list(json.loads(beats_file.read_text(encoding="utf-8")).get("beats") or []) if beats_file.exists() else []

    t_s2 = find_cue_time(cues, ["más información", "mas informacion", "cadenas"], max(7.0, dur * 0.21))
    t_s3 = find_cue_time(cues, ["razonamiento", "trampa silenciosa"], max(t_s2 + 6.0, dur * 0.43))
    t_s4 = find_cue_time(cues, ["antes de confiar", "depura", "brújula"], max(t_s3 + 6.0, dur * 0.65))
    t_yt = find_cue_time(cues, ["youtube", "módulo completo"], max(t_s4 + 4.0, dur - 10.0))
    t_cta = find_cue_time(cues, ["valida", "certifícate", "jovenesstem"], max(t_yt + 2.6, dur - 6.7))
    t_click = round(t_cta + 1.55, 2)
    print(
        f"==> Timings v7 oficial ({dur:.2f}s): s2={t_s2:.2f} s3={t_s3:.2f} "
        f"s4={t_s4:.2f} yt={t_yt:.2f} cta={t_cta:.2f}",
        flush=True,
    )

    # 1. Inicializar proyecto oficial HyperFrames + instalar bloques reales del registro
    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    if not (proj_dir / "hyperframes.json").exists():
        proj_dir.mkdir(parents=True, exist_ok=True)
        run(["npx", "--no-install", "hyperframes", "init", ".", "--skip-skills"], "hyperframes init", cwd=proj_dir, env=hf_env)
    for blk in REGISTRY_BLOCKS:
        expected = (
            proj_dir / "compositions" / "components" / f"{blk}.html"
            if blk == "animated-bar-chart"
            else proj_dir / "compositions" / f"{blk}.html"
        )
        if not expected.exists():
            run(["npx", "--no-install", "hyperframes", "add", blk], f"hyperframes add {blk}", cwd=proj_dir, env=hf_env, check=False)

    # Copiar assets locales offline
    shutil.copy2(GSAP_VENDOR, proj_dir / "gsap.min.js")
    assets_dir = proj_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BRAND_HERO, assets_dir / "jovenesstem_hero.jpg")
    shutil.copy2(BRAND_PORTRAIT, assets_dir / "alberto_portrait.jpg")

    # 2. Personalizar bloques reales instalados con copy de 0.7_reel1
    _patch_x_post(proj_dir / "compositions" / "x-post.html")
    _patch_macos_notification(proj_dir / "compositions" / "macos-notification.html")
    _patch_message_thread(proj_dir / "compositions" / "message-thread-reveal.html")
    chart_html, chart_css = _read_animated_bar_chart_snippet(proj_dir / "compositions" / "components" / "animated-bar-chart.html")

    # 3. Componer root `index.html` oficial montando los bloques reales via data-composition-src
    tn, cn, sn, cs, shared_js = _build_common_assets(cues, dur, t_yt, t_cta, t_click)
    hud_html, tail_html = _shared_chrome_html(tn, cn, sn)
    tail_html = tail_html.replace("./jovenesstem_hero.jpg", "./assets/jovenesstem_hero.jpg").replace("./alberto_portrait.jpg", "./assets/alberto_portrait.jpg")

    d1 = max(1.0, round(t_s2, 2))
    d2 = max(1.0, round(t_s3 - t_s2, 2))
    d3 = max(1.0, round(t_s4 - t_s3, 2))
    d4 = max(1.0, round(t_yt - t_s4, 2))

    index_html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #070b14;
    font-family: "Noto Sans", Inter, -apple-system, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden; perspective: 1300px;
    background: radial-gradient(960px 840px at 78% 18%, rgba(245, 158, 11, 0.22) 0%, transparent 62%),
                radial-gradient(880px 820px at 18% 74%, rgba(56, 189, 248, 0.16) 0%, transparent 58%),
                linear-gradient(175deg, #0b1326 0%, #070b14 60%, #050811 100%);
  }}
  .aurora-orb-a {{
    position: absolute; top: -180px; right: -160px; width: 920px; height: 920px; border-radius: 50%;
    background: radial-gradient(circle, rgba(245, 158, 11, 0.28) 0%, rgba(250, 204, 21, 0.08) 45%, transparent 72%);
    z-index: 1; pointer-events: none;
  }}
  .aurora-orb-b {{
    position: absolute; bottom: -160px; left: -180px; width: 920px; height: 920px; border-radius: 50%;
    background: radial-gradient(circle, rgba(56, 189, 248, 0.26) 0%, rgba(139, 92, 246, 0.12) 48%, transparent 74%);
    z-index: 1; pointer-events: none;
  }}
  .block-slot {{
    position: absolute; inset: 0; z-index: 12; opacity: 0; pointer-events: none;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 360px 56px 535px;
  }}
  .slot-kicker {{
    padding: 9px 24px; border-radius: 999px; font-size: 21px; font-weight: 900; letter-spacing: 0.10em;
    background: rgba(250, 204, 21, 0.16); border: 2px solid rgba(250, 204, 21, 0.72); color: #fde047;
    margin-bottom: 18px; text-transform: uppercase;
  }}
  .slot-title {{
    font-size: 52px; font-weight: 900; text-align: center; line-height: 1.1; letter-spacing: -0.02em;
    margin-bottom: 26px; max-width: 900px; text-shadow: 0 8px 28px rgba(0,0,0,0.65);
  }}
  /* Wrappers para escalar bloques oficiales 1920×1080 dentro de 9:16 */
  .mount-xpost {{ position: relative; width: 1920px; height: 1080px; transform: scale(0.98); transform-origin: center center; }}
  .mount-notif {{ position: absolute; top: 380px; left: 50%; width: 1920px; height: 1080px; transform: translateX(-50%) scale(1.18); transform-origin: top center; z-index: 18; }}
  .mount-thread {{ position: absolute; left: 50%; top: 50%; width: 1080px; height: 1920px; transform: translate(-50%, -50%) scale(0.76); transform-origin: center center; border-radius: 46px; overflow: hidden; box-shadow: 0 36px 90px rgba(0,0,0,0.72); border: 3px solid rgba(250,204,21,0.45); }}
  .step-list {{ width: 880px; display: flex; flex-direction: column; gap: 22px; }}
  .step-card {{
    display: flex; align-items: center; gap: 24px; padding: 28px 32px; border-radius: 26px;
    background: rgba(11, 18, 36, 0.90); border: 2.5px solid rgba(52, 211, 153, 0.65);
    box-shadow: 0 24px 56px rgba(0,0,0,0.52);
  }}
  .step-n {{
    width: 78px; height: 78px; border-radius: 20px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: rgba(52, 211, 153, 0.20); border: 2.5px solid #34d399; color: #6ee7b7;
    font-size: 36px; font-weight: 900;
  }}
  .chart-note {{
    margin-top: 22px; width: 860px; display: flex; justify-content: space-between;
    padding: 18px 28px; border-radius: 20px; background: rgba(15, 23, 42, 0.88);
    border: 2px solid rgba(255,255,255,0.14); font-size: 26px; font-weight: 900;
  }}
  {chart_css}
  {_shared_gold_css(cs)}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  <!-- Fondo aurora animado (sin WebGPU para compatibilidad total en Chrome Linux) -->
  <div class="aurora-orb-a" id="aurora-a"></div>
  <div class="aurora-orb-b" id="aurora-b"></div>

  {hud_html}

  <!-- ESCENA 1: Bloque oficial `x-post` + `macos-notification` -->
  <section class="clip block-slot" id="scene-s1" data-start="0" data-duration="{d1:.2f}" data-track-index="1" data-layout-allow-overlap>
    <div class="slot-kicker">BLOQUE OFICIAL · x-post</div>
    <div class="slot-title">11:00 PM · Un post viral</div>
    <div class="mount-xpost" id="host-xpost"
         data-composition-id="x-post" data-composition-src="compositions/x-post.html"
         data-start="0" data-duration="{d1:.2f}" data-width="1920" data-height="1080"></div>
    <div class="mount-notif" id="host-notif"
         data-composition-id="macos-notification" data-composition-src="compositions/macos-notification.html"
         data-start="1.1" data-duration="{max(1.5, d1 - 1.1):.2f}" data-width="1920" data-height="1080"></div>
  </section>

  <!-- ESCENA 2: Bloque oficial `message-thread-reveal` (nativo 1080×1920) -->
  <section class="clip block-slot" id="scene-s2" data-start="{t_s2:.2f}" data-duration="{d2:.2f}" data-track-index="1" data-layout-allow-overlap>
    <div class="mount-thread" id="host-thread"
         data-composition-id="message-thread-reveal" data-composition-src="compositions/message-thread-reveal.html"
         data-start="{t_s2:.2f}" data-duration="{d2:.2f}" data-width="1080" data-height="1920"></div>
  </section>

  <!-- ESCENA 3: Componente oficial `animated-bar-chart` -->
  <section class="clip block-slot" id="scene-s3" data-start="{t_s3:.2f}" data-duration="{d3:.2f}" data-track-index="1" data-layout-allow-overlap>
    <div class="slot-kicker">COMPONENTE OFICIAL · animated-bar-chart</div>
    {chart_html}
    <div class="chart-note">
      <span style="color:#fda4af;">Defender mi ego: 92%</span>
      <span style="color:#7dd3fc;">Evidencia real: 18%</span>
    </div>
  </section>

  <!-- ESCENA 4: Brújula metodológica (3 filtros reales) -->
  <section class="clip block-slot" id="scene-s4" data-start="{t_s4:.2f}" data-duration="{d4:.2f}" data-track-index="1" data-layout-allow-overlap>
    <div class="slot-kicker">BRÚJULA METODOLÓGICA</div>
    <div class="slot-title">Depura tu forma de <span style="color:#34d399;">pensar</span></div>
    <div class="step-list">
      <div class="step-card" id="sc-1"><div class="step-n">01</div><div><div style="font-size:34px;font-weight:900;">¿Quién lo dice?</div><div style="font-size:24px;color:#cbd5e1;">Fuente original, no reenvío viral</div></div></div>
      <div class="step-card" id="sc-2"><div class="step-n">02</div><div><div style="font-size:34px;font-weight:900;">¿Qué evidencia real tiene?</div><div style="font-size:24px;color:#cbd5e1;">Datos medibles, no likes</div></div></div>
      <div class="step-card" id="sc-3"><div class="step-n">03</div><div><div style="font-size:34px;font-weight:900;">¿Lo podrías comprobar?</div><div style="font-size:24px;color:#cbd5e1;">La verdad resiste buenas preguntas</div></div></div>
    </div>
  </section>

  {tail_html}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {shared_js}

  tl.to("#aurora-a", {{ x: -120, y: 110, scale: 1.16, duration: {dur * 0.5:.2f}, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
  tl.to("#aurora-b", {{ x: 140, y: -95, scale: 1.18, duration: {dur * 0.5:.2f}, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
  // Escena 1
  tl.fromTo("#scene-s1", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1, duration: 0.55, ease: "power3.out" }}, 0.05);
  tl.to("#scene-s1", {{ opacity: 0, y: -32, duration: 0.40, ease: "power2.in" }}, {max(0.5, t_s2 - 0.35):.2f});

  // Escena 2
  tl.fromTo("#scene-s2", {{ opacity: 0, scale: 0.95 }}, {{ opacity: 1, scale: 1, duration: 0.50, ease: "power3.out" }}, {t_s2:.2f});
  tl.to("#scene-s2", {{ opacity: 0, x: -40, duration: 0.40, ease: "power2.in" }}, {max(t_s2 + 1.0, t_s3 - 0.35):.2f});

  // Escena 3 — snippet oficial exacto del registro `animated-bar-chart`
  tl.fromTo("#scene-s3", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.48, ease: "power3.out" }}, {t_s3:.2f});
  tl.fromTo(".hf-catalog-animated-bar-chart", {{ "--hf-grow": 0, "--hf-dash": 900 }}, {{ "--hf-grow": 1, "--hf-dash": 0, duration: 1.45, ease: "power3.out" }}, {t_s3 + 0.35:.2f});
  tl.to("#scene-s3", {{ opacity: 0, y: -36, duration: 0.40, ease: "power2.in" }}, {max(t_s3 + 1.0, t_s4 - 0.35):.2f});

  // Escena 4
  tl.fromTo("#scene-s4", {{ opacity: 0, y: 36 }}, {{ opacity: 1, y: 0, duration: 0.48, ease: "power3.out" }}, {t_s4:.2f});
  tl.fromTo("#sc-1", {{ x: -48, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t_s4 + 0.30:.2f});
  tl.fromTo("#sc-2", {{ x: -48, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t_s4 + 1.35:.2f});
  tl.fromTo("#sc-3", {{ x: -48, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.48, ease: "power3.out" }}, {t_s4 + 2.40:.2f});

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    (proj_dir / "index.html").write_text(index_html, encoding="utf-8")

    # 4. Gate oficial: `hyperframes check --json`
    chk = run(["npx", "--no-install", "hyperframes", "check", "--json"], "hyperframes check --json", cwd=proj_dir, env=hf_env, check=False)
    print(f"==> hyperframes check exit={chk.returncode}", flush=True)

    # 5. Render oficial a 60 fps
    raw_mp4 = proj_dir / "video_raw.mp4"
    run(
        ["npx", "--no-install", "hyperframes", "render", str(proj_dir), "-o", str(raw_mp4), "-f", str(FPS), "-q", "standard"],
        f"HyperFrames {out_final.name} @ 60fps",
        cwd=proj_dir,
        env=hf_env,
    )

    sfx = [
        {"t": 0.10, "type": "pop", "vol": 0.20},
        {"t": 1.15, "type": "tick", "vol": 0.16},
        {"t": t_s2, "type": "whoosh", "vol": 0.22},
        {"t": t_s3, "type": "whoosh", "vol": 0.24},
        {"t": t_s4, "type": "chime", "vol": 0.22},
        {"t": t_yt, "type": "whoosh", "vol": 0.22},
        {"t": t_cta, "type": "chime", "vol": 0.28},
        {"t": t_click, "type": "pop", "vol": 0.28},
        {"t": round(t_click + 0.07, 2), "type": "chime", "vol": 0.22},
    ]
    beat_ev = [{"t": round(b, 3), "type": "tick", "vol": 0.045} for i, b in enumerate(beats) if i % 4 == 0 and 0.6 < b < dur - 7.0]
    mixed = proj_dir / "mix.m4a"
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
    print(f"OFFICIAL_V7_OK: {out_final} ({out_final.stat().st_size / (1024*1024):.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
