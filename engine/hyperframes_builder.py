#!/usr/bin/env python3
"""
Genera una composición HyperFrames v0.10.x (HTML + CSS + SVG + GSAP paused timeline)
1080×1920 siguiendo el contrato oficial:
  - `#root` con data-composition-id="main" data-start="0" data-duration="<dur>"
  - `window.__timelines["main"] = tl` (GSAP paused timeline)
  - Todas las escenas, barra de progreso, anillo SVG, mascota y captions
    animados directamente sobre `tl` (determinista frame-a-frame)
"""
import html
import json
import re
import shutil
from pathlib import Path


def parse_vtt_chunks(vtt_path: Path) -> list[dict]:
    """Parsea VTT exacto de Edge TTS y divide en bloques cortos de 4–5 palabras."""
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())
    entries = []

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        idx = lines.index(tline)
        txt = " ".join(lines[idx + 1:]).strip()
        if not txt:
            continue
        m = re.match(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", tline)
        if not m:
            continue
        s_sec, e_sec = to_sec(m.group(1)), to_sec(m.group(2))
        words = txt.split()
        if len(words) <= 5:
            entries.append({"start": round(s_sec, 3), "end": round(e_sec, 3), "words": words})
        else:
            dur = max(0.3, e_sec - s_sec)
            groups = [words[i:i + 5] for i in range(0, len(words), 5)]
            total_w = len(words)
            cur = s_sec
            for g in groups:
                g_dur = dur * (len(g) / total_w)
                entries.append({"start": round(cur, 3), "end": round(min(e_sec, cur + g_dur), 3), "words": g})
                cur += g_dur
    return entries


def _highlight_words_html(words: list[str]) -> str:
    if not words:
        return ""
    best_i = len(words) - 1
    best_len = 0
    for i, w in enumerate(words):
        clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
        if len(clean) >= best_len and len(clean) >= 4:
            best_len = len(clean)
            best_i = i
    out = []
    for i, w in enumerate(words):
        safe = html.escape(w)
        if i == best_i:
            out.append(f'<span class="hi">{safe}</span>')
        else:
            out.append(safe)
    return " ".join(out)


def build_hyperframes_project(
    project_dir: Path,
    data: dict,
    audio_mp3: Path,
    vtt_file: Path,
    total_dur: float,
    fps: int = 30,
) -> Path:
    """Escribe index.html autocontenido listo para `npx --yes hyperframes render`."""
    if project_dir.exists():
        shutil.rmtree(project_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    chunks = parse_vtt_chunks(vtt_file)
    dur = round(max(5.0, float(total_dur)), 2)

    mod_id = html.escape(str(data.get("module_id") or "0.1"))
    title = html.escape(str(data.get("title") or "JóvenesSTEM"))
    hook = html.escape(str(data.get("hook") or ""))
    script_text = str(data.get("script") or "")
    sentences = [s.strip() for s in re.split(r"[.!?]+", script_text) if len(s.strip()) > 16]

    card1 = html.escape((sentences[0] if len(sentences) > 0 else title)[:86])
    card2 = html.escape((sentences[2] if len(sentences) > 2 else "Ciencia, Tecnología y Código conectados.")[:86])
    card3 = html.escape((sentences[4] if len(sentences) > 4 else "Aprende gratis en español e inglés.")[:86])

    t1 = round(dur * 0.24, 2)
    t2 = round(dur * 0.56, 2)
    t3 = round(dur * 0.84, 2)

    # Copy audio into project dir so relative src works in headless Chrome
    audio_rel = audio_mp3.name
    shutil.copy2(audio_mp3, project_dir / audio_rel)

    # Pre-render caption chunk DOM nodes (animated strictly via opacity/y on GSAP timeline)
    caption_nodes = []
    caption_tweens = []
    for i, ch in enumerate(chunks):
        st = max(0.0, min(dur - 0.1, float(ch["start"])))
        en = max(st + 0.15, min(dur, float(ch["end"])))
        inner = _highlight_words_html(ch["words"])
        caption_nodes.append(
            f'<div class="caption-text" id="cap-{i}">{inner}</div>'
        )
        fade_in = min(0.09, (en - st) * 0.25)
        fade_out = min(0.08, (en - st) * 0.2)
        caption_tweens.append(
            f'tl.fromTo("#cap-{i}", {{ opacity: 0, y: 18, scale: 0.96 }}, '
            f'{{ opacity: 1, y: 0, scale: 1, duration: {fade_in:.3f}, ease: "power2.out" }}, {st:.3f});'
        )
        caption_tweens.append(
            f'tl.to("#cap-{i}", {{ opacity: 0, y: -8, duration: {fade_out:.3f} }}, {max(st + fade_in, en - fade_out):.3f});'
        )

    # Pre-render countdown second spans (deterministic, zero onUpdate dependency)
    total_int = max(1, int(round(dur)))
    timer_nodes = []
    timer_tweens = []
    for sec_left in range(total_int, -1, -1):
        show_t = round(max(0.0, dur - sec_left), 2)
        hide_t = round(min(dur + 0.2, show_t + 1.0), 2)
        timer_nodes.append(f'<span class="timer-num" id="tsec-{sec_left}">{sec_left}</span>')
        timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 1 }}, {show_t:.2f});')
        if sec_left > 0:
            timer_tweens.append(f'tl.set("#tsec-{sec_left}", {{ opacity: 0 }}, {hide_t:.2f});')

    # Mascot float/wave/blink loops (written directly as deterministic tweens on tl)
    mascot_tweens = []
    s = 0.0
    while s + 2.4 <= dur:
        mascot_tweens.append(f'tl.to("#mascot", {{ y: -16, duration: 1.2, ease: "sine.inOut" }}, {s:.2f});')
        mascot_tweens.append(f'tl.to("#mascot", {{ y: 0, duration: 1.2, ease: "sine.inOut" }}, {s + 1.2:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: -14, duration: 0.7, ease: "sine.inOut" }}, {s:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-arm", {{ rotation: 6, duration: 0.7, ease: "sine.inOut" }}, {s + 0.7:.2f});')
        s += 2.4

    b = 3.0
    while b + 0.2 < dur:
        mascot_tweens.append(f'tl.to("#mascot-eyes", {{ scaleY: 0.1, duration: 0.08 }}, {b:.2f});')
        mascot_tweens.append(f'tl.to("#mascot-eyes", {{ scaleY: 1, duration: 0.10 }}, {b + 0.08:.2f});')
        b += 4.2

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #090d16;
    font-family: "Inter", "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background-color: #090d16;
    background-image:
      linear-gradient(rgba(148,163,184,0.09) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.09) 1px, transparent 1px);
    background-size: 64px 64px;
    overflow: hidden;
  }}
  .glow {{
    position: absolute;
    border-radius: 9999px;
    filter: blur(110px);
    opacity: 0.45;
    pointer-events: none;
  }}
  .glow-1 {{ width: 700px; height: 700px; left: -140px; top: 120px; background: #2563eb; }}
  .glow-2 {{ width: 640px; height: 640px; right: -160px; top: 740px; background: #7c3aed; }}
  .glow-3 {{ width: 560px; height: 560px; left: 160px; bottom: 160px; background: #0ea5e9; opacity: 0.3; }}

  /* Top progress bar */
  .top-bar {{
    position: absolute; top: 0; left: 0; width: 1080px; height: 12px;
    background: rgba(255,255,255,0.1); z-index: 30;
  }}
  .top-bar-fill {{
    height: 100%; width: 100%;
    transform-origin: left center;
    transform: scaleX(0);
    background: linear-gradient(90deg, #facc15, #38bdf8);
  }}

  /* Header: yellow pill + countdown ring */
  .header {{
    position: absolute; top: 88px; left: 64px; right: 64px;
    display: flex; align-items: center; justify-content: space-between;
    z-index: 20;
  }}
  .pill {{
    background: #facc15;
    color: #090d16;
    font-weight: 800;
    font-size: 28px;
    letter-spacing: 0.06em;
    padding: 14px 28px;
    border-radius: 16px;
    box-shadow: 0 14px 36px rgba(250, 204, 21, 0.32);
  }}
  .timer-wrap {{
    position: relative; width: 118px; height: 118px;
    display: flex; align-items: center; justify-content: center;
  }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 80px; height: 60px; text-align: center; }}
  .timer-num {{
    position: absolute; left: 0; right: 0; top: 2px;
    font-size: 34px; font-weight: 800; color: #ffffff;
    opacity: 0;
  }}
  .timer-unit {{
    position: absolute; left: 0; right: 0; bottom: 0;
    font-size: 16px; color: #94a3b8; font-weight: 600;
  }}

  /* Main headline */
  .headline {{
    position: absolute; top: 244px; left: 64px; right: 64px;
    text-align: center; z-index: 15;
  }}
  .headline h1 {{
    font-size: 62px; font-weight: 900; line-height: 1.1;
    letter-spacing: -0.025em;
    text-shadow: 0 10px 30px rgba(0,0,0,0.45);
  }}
  .headline .sub {{
    margin-top: 16px; font-size: 29px; color: #38bdf8; font-style: italic; font-weight: 500;
  }}

  /* Stage for 4 animated scenes */
  .stage {{
    position: absolute; top: 470px; left: 64px; right: 64px; height: 790px;
    z-index: 12;
  }}
  .scene {{
    position: absolute; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    opacity: 0;
  }}

  /* Scene 1: Browser window mockup */
  .browser {{
    width: 920px; border-radius: 28px; overflow: hidden;
    background: #ffffff; color: #0f172a;
    box-shadow: 0 36px 90px rgba(0,0,0,0.55), 0 0 0 2px rgba(255,255,255,0.16);
  }}
  .browser-top {{
    height: 76px; background: #e2e8f0; padding: 0 26px;
    display: flex; align-items: center; gap: 14px;
  }}
  .dot {{ width: 18px; height: 18px; border-radius: 50%; }}
  .dot.r {{ background: #ef4444; }} .dot.y {{ background: #facc15; }} .dot.g {{ background: #22c55e; }}
  .url-bar {{
    margin-left: 14px; flex: 1; background: #fff; border-radius: 12px;
    padding: 11px 20px; font-family: monospace; font-size: 24px; color: #334155;
  }}
  .browser-body {{
    padding: 46px;
    background: linear-gradient(135deg, #f8fafc, #e0f2fe);
  }}
  .step-bubble {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 66px; height: 66px; border-radius: 50%;
    background: #facc15; color: #0f172a; font-weight: 900; font-size: 34px;
    margin-bottom: 24px; box-shadow: 0 10px 24px rgba(250,204,21,0.42);
  }}
  .browser-body h2 {{ font-size: 40px; line-height: 1.24; color: #0f172a; margin-bottom: 22px; }}
  .code-chip {{
    display: inline-block; background: #0f172a; color: #38bdf8;
    font-family: monospace; font-size: 26px; padding: 14px 22px; border-radius: 14px;
  }}

  /* Scene 2: 3 Kinetic STEM Concept Cards */
  .cards-stack {{ width: 920px; display: flex; flex-direction: column; gap: 24px; }}
  .concept-card {{
    background: rgba(15, 23, 42, 0.9);
    border: 2px solid rgba(56, 189, 248, 0.42);
    border-radius: 26px; padding: 30px 34px;
    display: flex; align-items: center; gap: 26px;
    box-shadow: 0 24px 54px rgba(0,0,0,0.45);
  }}
  .concept-icon {{
    width: 82px; height: 82px; border-radius: 20px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center; font-size: 42px;
    background: linear-gradient(135deg, #0ea5e9, #6366f1);
  }}
  .concept-card h3 {{ font-size: 30px; color: #facc15; margin-bottom: 6px; }}
  .concept-card p {{ font-size: 26px; color: #e2e8f0; line-height: 1.3; }}

  /* Scene 3: Comparison & Animated Bar Chart */
  .chart-panel {{
    width: 920px; background: rgba(15, 23, 42, 0.92);
    border: 2px solid rgba(129, 140, 248, 0.46);
    border-radius: 28px; padding: 40px;
    box-shadow: 0 30px 70px rgba(0,0,0,0.5);
  }}
  .compare-row {{
    display: flex; justify-content: space-between; gap: 20px; margin-bottom: 36px;
  }}
  .badge-no, .badge-yes {{
    flex: 1; text-align: center; padding: 18px; border-radius: 16px;
    font-size: 28px; font-weight: 800;
  }}
  .badge-no {{ background: rgba(239,68,68,0.22); border: 2px solid #ef4444; color: #fca5a5; }}
  .badge-yes {{ background: rgba(34,197,94,0.22); border: 2px solid #22c55e; color: #86efac; }}
  .bars {{
    display: flex; align-items: flex-end; justify-content: space-around;
    height: 320px; padding-top: 24px; border-bottom: 2px solid rgba(148,163,184,0.28);
  }}
  .bar-col {{ display: flex; flex-direction: column; align-items: center; gap: 14px; width: 170px; }}
  .bar {{
    width: 112px; height: 0px; border-radius: 18px 18px 4px 4px;
    background: linear-gradient(180deg, #38bdf8, #6366f1);
  }}
  .bar.gold {{ background: linear-gradient(180deg, #facc15, #f59e0b); }}
  .bar.green {{ background: linear-gradient(180deg, #34d399, #059669); }}
  .bar-lbl {{ font-size: 24px; font-weight: 700; color: #cbd5e1; }}

  /* Scene 4: CTA Finale */
  .cta-box {{
    width: 900px; text-align: center; padding: 56px 44px;
    border-radius: 34px;
    background: linear-gradient(145deg, rgba(14,165,233,0.25), rgba(99,102,241,0.32));
    border: 2px solid rgba(56,189,248,0.6);
    box-shadow: 0 36px 90px rgba(14,165,233,0.28);
  }}
  .cta-box h2 {{ font-size: 56px; font-weight: 900; margin-bottom: 20px; }}
  .cta-box p {{ font-size: 31px; color: #cbd5e1; margin-bottom: 34px; line-height: 1.3; }}
  .cta-pill {{
    display: inline-block; background: #facc15; color: #090d16;
    font-size: 36px; font-weight: 900; padding: 20px 44px; border-radius: 20px;
  }}

  /* Animated SVG Mascot ("Monito JóvenesSTEM") */
  .mascot {{
    position: absolute; right: 28px; bottom: 20px; width: 320px; height: 360px;
    z-index: 25; pointer-events: none;
  }}
  #mascot-arm {{ transform-origin: 58px 232px; }}
  #mascot-eyes {{ transform-origin: 130px 142px; }}

  /* Kinetic Subtitles */
  .captions-box {{
    position: absolute; left: 54px; right: 54px; bottom: 390px;
    height: 170px; z-index: 28;
  }}
  .caption-text {{
    position: absolute; left: 0; right: 0; top: 50%;
    transform: translateY(-50%);
    text-align: center;
    font-size: 52px; font-weight: 900; line-height: 1.22;
    color: #ffffff;
    paint-order: stroke fill;
    -webkit-text-stroke: 3px #090d16;
    text-shadow: 0 6px 0 #090d16, 0 12px 28px rgba(0,0,0,0.85);
    opacity: 0;
  }}
  .caption-text .hi {{
    color: #facc15;
  }}

  .footer-brand {{
    position: absolute; left: 64px; bottom: 52px;
    font-size: 26px; font-weight: 700; color: #94a3b8; letter-spacing: 0.04em;
    z-index: 24;
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
  <audio id="voice" src="./{audio_rel}" data-start="0" data-duration="{dur}" data-track-index="0" data-volume="1"></audio>

  <div class="glow glow-1" id="glow-1"></div>
  <div class="glow glow-2" id="glow-2"></div>
  <div class="glow glow-3" id="glow-3"></div>

  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>

  <div class="header">
    <div class="pill">JÓVENESSTEM · MÓDULO {mod_id}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(15,23,42,0.85)" stroke="rgba(255,255,255,0.16)" stroke-width="8"/>
        <circle id="ring-prog" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">
        {"".join(timer_nodes)}
        <span class="timer-unit">seg</span>
      </div>
    </div>
  </div>

  <div class="headline" id="headline">
    <h1>{title}</h1>
    <div class="sub">{hook}</div>
  </div>

  <div class="stage">
    <!-- SCENE 1: Browser / Hook Card -->
    <div class="scene" id="scene-1">
      <div class="browser">
        <div class="browser-top">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <div class="url-bar">jovenesstem.com/modulo/{mod_id}</div>
        </div>
        <div class="browser-body">
          <div class="step-bubble">1</div>
          <h2>{card1}</h2>
          <div class="code-chip">&gt; init_stem_future({mod_id}) ✓</div>
        </div>
      </div>
    </div>

    <!-- SCENE 2: 3 Kinetic STEM Concept Cards -->
    <div class="scene" id="scene-2">
      <div class="cards-stack">
        <div class="concept-card" id="c-card-1">
          <div class="concept-icon">&#x1F52C;</div>
          <div><h3>Ciencia</h3><p>{card1}</p></div>
        </div>
        <div class="concept-card" id="c-card-2">
          <div class="concept-icon">&#x26A1;</div>
          <div><h3>Tecnología</h3><p>{card2}</p></div>
        </div>
        <div class="concept-card" id="c-card-3">
          <div class="concept-icon">&#x1F4BB;</div>
          <div><h3>Código e Innovación</h3><p>{card3}</p></div>
        </div>
      </div>
    </div>

    <!-- SCENE 3: Comparison & Animated Bar Chart -->
    <div class="scene" id="scene-3">
      <div class="chart-panel">
        <div class="compare-row">
          <div class="badge-no">Memorizar ✕</div>
          <div class="badge-yes">Crear con STEM ✓</div>
        </div>
        <div class="bars">
          <div class="bar-col"><div class="bar" id="bar-1"></div><span class="bar-lbl">Ciencia</span></div>
          <div class="bar-col"><div class="bar green" id="bar-2"></div><span class="bar-lbl">Código</span></div>
          <div class="bar-col"><div class="bar gold" id="bar-3"></div><span class="bar-lbl">IA &amp; Futuro</span></div>
        </div>
      </div>
    </div>

    <!-- SCENE 4: CTA Finale -->
    <div class="scene" id="scene-4">
      <div class="cta-box">
        <h2>Domínalo paso a paso</h2>
        <p>234 lecturas bilingües + tutor socrático IA 100% gratis</p>
        <div class="cta-pill">jovenesstem.com ↗</div>
      </div>
    </div>
  </div>

  <!-- Pre-rendered Kinetic Subtitles -->
  <div class="captions-box">
    {"".join(caption_nodes)}
  </div>

  <!-- Animated SVG Mascot ("Monito JóvenesSTEM") -->
  <div class="mascot" id="mascot">
    <svg viewBox="0 0 260 300" width="320" height="360">
      <path d="M55 295 C55 215, 205 215, 205 295 Z" fill="#1e293b" stroke="#38bdf8" stroke-width="4"/>
      <path d="M105 225 L130 275 L155 225 Z" fill="#f8fafc"/>
      <g id="mascot-arm">
        <path d="M58 232 C36 208, 32 170, 42 140" fill="none" stroke="#1e293b" stroke-width="26" stroke-linecap="round"/>
        <circle cx="42" cy="134" r="15" fill="#f5c6a5"/>
        <path d="M42 124 L42 104" stroke="#f5c6a5" stroke-width="8" stroke-linecap="round"/>
      </g>
      <circle cx="130" cy="140" r="64" fill="#f5c6a5"/>
      <path d="M68 128 C66 64, 194 64, 192 128 C178 96, 152 88, 130 92 C104 88, 82 100, 68 128 Z" fill="#0f172a"/>
      <path d="M64 142 C60 66, 200 66, 196 142" fill="none" stroke="#38bdf8" stroke-width="10"/>
      <rect x="52" y="124" width="18" height="38" rx="9" fill="#0ea5e9"/>
      <rect x="190" y="124" width="18" height="38" rx="9" fill="#0ea5e9"/>
      <circle cx="106" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <circle cx="154" cy="142" r="18" fill="rgba(56,189,248,0.14)" stroke="#0f172a" stroke-width="4"/>
      <line x1="124" y1="142" x2="136" y2="142" stroke="#0f172a" stroke-width="4"/>
      <g id="mascot-eyes">
        <circle cx="106" cy="142" r="5" fill="#0f172a"/>
        <circle cx="154" cy="142" r="5" fill="#0f172a"/>
      </g>
      <path d="M112 168 Q130 184 148 168" fill="none" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
    </svg>
  </div>

  <div class="footer-brand">jovenesstem.com · creado por yepzhi.com</div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});

  // Ambient spotlights & progress bar
  tl.fromTo("#glow-1", {{ x: 0, y: 0 }}, {{ x: 180, y: 90, duration: {dur}, ease: "sine.inOut" }}, 0);
  tl.fromTo("#glow-2", {{ x: 0, y: 0 }}, {{ x: -150, y: -120, duration: {dur}, ease: "sine.inOut" }}, 0);
  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
  tl.fromTo("#headline", {{ y: -36, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.65, ease: "power3.out" }}, 0);

  // Countdown numbers
  {chr(10).join("  " + ln for ln in timer_tweens)}

  // Mascot motion
  {chr(10).join("  " + ln for ln in mascot_tweens)}

  // SCENE 1 (0 -> {t1}s)
  tl.fromTo("#scene-1", {{ opacity: 0, y: 40, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.4)" }}, 0.15);
  tl.to("#scene-1", {{ opacity: 0, y: -30, scale: 0.95, duration: 0.4 }}, {max(0.8, t1 - 0.45):.2f});

  // SCENE 2 ({t1}s -> {t2}s)
  tl.fromTo("#scene-2", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, {t1:.2f});
  tl.fromTo("#c-card-1", {{ x: -90, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, {t1 + 0.1:.2f});
  tl.fromTo("#c-card-2", {{ x: 90, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, {t1 + 0.65:.2f});
  tl.fromTo("#c-card-3", {{ x: -90, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, {t1 + 1.2:.2f});
  tl.to("#scene-2", {{ opacity: 0, y: -30, duration: 0.4 }}, {max(t1 + 1.8, t2 - 0.45):.2f});

  // SCENE 3 ({t2}s -> {t3}s)
  tl.fromTo("#scene-3", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4 }}, {t2:.2f});
  tl.fromTo("#bar-1", {{ height: 0 }}, {{ height: 175, duration: 0.9, ease: "power3.out" }}, {t2 + 0.25:.2f});
  tl.fromTo("#bar-2", {{ height: 0 }}, {{ height: 245, duration: 0.9, ease: "power3.out" }}, {t2 + 0.45:.2f});
  tl.fromTo("#bar-3", {{ height: 0 }}, {{ height: 300, duration: 1.0, ease: "back.out(1.4)" }}, {t2 + 0.65:.2f});
  tl.to("#scene-3", {{ opacity: 0, y: -30, duration: 0.4 }}, {max(t2 + 1.8, t3 - 0.45):.2f});

  // SCENE 4 ({t3}s -> {dur}s)
  tl.fromTo("#scene-4", {{ opacity: 0, y: 40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.5)" }}, {t3:.2f});

  // Kinetic captions synced to Edge TTS VTT
  {chr(10).join("  " + ln for ln in caption_tweens)}

  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    out_html = project_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    return out_html
