#!/usr/bin/env python3
"""
engine/render_07_reel1_human_demo.py — Demo comparativa *HyperFrames Editorial Premium Humano*
(`exportar/0.7_reel1_humano.mp4`, 1080×1920 @ 60 fps nativos, ~2 min render).

Características del nuevo estilo humano y cálido:
  - Guion conversacional de tú a tú (con términos técnicos clave: sesgo de confirmación,
    razonamiento motivado, brújula metodológica).
  - Voz natural Edge TTS `es-MX-DaliaNeural` a `+3%` (`0.7_reel1_humano.mp3` + `.vtt`,
    sin sobrescribir `0.7_reel1.mp3`).
  - Paleta cálida de cuarto de noche: medianoche cálido (#0b1120) + ámbar de lámpara (#f59e0b / #fde68a)
    + grano fílmico SVG sutil + 4 escenas cotidianas animadas con GSAP sincronizadas al VTT:
      1. Teléfono scrolleando en la noche (feed real con likes/notificaciones y resplandor cálido)
      2. Sobrecarga + burbujas tipo WhatsApp ("Me lo mandaron hoy", "100% real, compártelo")
      3. Simulación clara del *Razonamiento Motivado* (Filtro del Ego + medidores Sesgo vs. Claridad)
      4. *Depura cómo piensas* — 3 preguntas reales con checks táctiles cálidos
  - Mismo HUD, subtítulos +30% (68/60/54 px @ bottom: 340px), márgenes -10%, tarjeta YouTube
    `youtube.com/@jovenesstem`, CTA click 3D colorido, foto circular y 4 estándares.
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
BRAND_HERO = ROOT / "engine" / "brand_assets" / "jovenesstem_hero.jpg"
BRAND_PORTRAIT = ROOT / "engine" / "brand_assets" / "alberto_portrait.jpg"

sys.path.insert(0, str(ROOT / "engine"))
from dark_editorial_hybrid_builder import _chunk_vtt_bold, _svg_youtube_dark
from light_editorial_builder import _parse_vtt_cues
from sfx_engine import mix_audio_with_sfx
from tts_utils import prepare_tts_text

FPS = 60

HUMAN_SCRIPT = (
    "Seguro te ha pasado: son las once de la noche, estás viendo tu celular y te sale "
    "un video viral que suena demasiado lógico para dudarlo. "
    "Hoy tenemos más información que nunca, pero eso no significa que tengamos más claridad. "
    "Entre cadenas de WhatsApp, titulares alarmistas y algoritmos hechos para retenerte, "
    "caemos en una trampa silenciosa llamada razonamiento motivado. "
    "Es ese sesgo de confirmación que nos hace creer solo lo que ya pensábamos y defender "
    "nuestro ego antes que la verdad. "
    "Por eso, antes de confiar en un dato o programar una máquina, depura tu forma de pensar "
    "con una brújula metodológica: pregunta quién lo dice, qué evidencia real tiene y si tú "
    "mismo podrías comprobarlo. "
    "Escucha este módulo completo en YouTube. "
    "Valida lo que aprendiste hoy y certifícate como JovenSTEM con el tutor de IA en jovenesstem.com."
)


def run(cmd: list[str], label: str, env=None):
    print(f"\n==> {label}", flush=True)
    subprocess.run(cmd, check=True, env=env)


def get_dur(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def find_cue_time(cues: list, keywords: list[str], fallback: float) -> float:
    kws = [k.lower() for k in keywords]
    for c in cues:
        if isinstance(c, dict):
            st, txt = float(c.get("start", 0.0)), str(c.get("text") or "").lower()
        elif isinstance(c, (tuple, list)) and len(c) >= 3:
            st, txt = float(c[0]), str(c[2] or "").lower()
        else:
            continue
        if any(k in txt for k in kws):
            return st
    return fallback


def ensure_tts(audio_mp3: Path, vtt_file: Path, rate: str = "+3%", force: bool = False):
    if not force and audio_mp3.exists() and vtt_file.exists():
        return
    venv_edge = ROOT / ".venv" / "bin" / "edge-tts"
    edge_bin = str(venv_edge) if venv_edge.exists() else "edge-tts"
    run(
        [
            edge_bin, "--voice", "es-MX-DaliaNeural", f"--rate={rate}",
            "--text", prepare_tts_text(HUMAN_SCRIPT),
            "--write-media", str(audio_mp3),
            "--write-subtitles", str(vtt_file),
        ],
        f"Generando voz humana conversacional ({rate}) para 0.7_reel1_humano",
    )


def main():
    parser = argparse.ArgumentParser(description="Demo HyperFrames Editorial Premium Humano @ 60fps")
    parser.add_argument("--rate", default="+3%")
    parser.add_argument("--regen-tts", action="store_true")
    args = parser.parse_args()

    audio_mp3 = EXPORT_DIR / "0.7_reel1_humano.mp3"
    vtt_file = EXPORT_DIR / "0.7_reel1_humano.vtt"
    beats_file = EXPORT_DIR / "0.7_reel1_humano_beats.json"
    work_dir = EXPORT_DIR / "_hf_07_r1_humano"
    out_final = EXPORT_DIR / "0.7_reel1_humano.mp4"

    ensure_tts(audio_mp3, vtt_file, rate=args.rate, force=args.regen_tts)
    cues = _parse_vtt_cues(vtt_file)
    dur = round(get_dur(audio_mp3), 2)

    t_s2 = find_cue_time(cues, ["más información", "mas informacion", "cadenas"], max(7.0, dur * 0.21))
    t_s3 = find_cue_time(cues, ["razonamiento", "trampa silenciosa"], max(t_s2 + 6.0, dur * 0.43))
    t_s4 = find_cue_time(cues, ["antes de confiar", "depura", "brújula"], max(t_s3 + 6.0, dur * 0.65))
    t_yt = find_cue_time(cues, ["youtube", "módulo completo"], max(t_s4 + 4.0, dur - 10.0))
    t_cta = find_cue_time(cues, ["valida", "certifícate", "jovenesstem"], max(t_yt + 2.6, dur - 6.7))
    t_click = round(t_cta + 1.55, 2)
    print(
        f"==> Timings 0.7_reel1_humano ({dur:.2f}s): s2={t_s2:.2f} s3={t_s3:.2f} "
        f"s4={t_s4:.2f} yt={t_yt:.2f} cta={t_cta:.2f}",
        flush=True,
    )

    if work_dir.exists():
        shutil.rmtree(work_dir)
    hf_dir = work_dir / "hf"
    hf_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, hf_dir / "gsap.min.js")
    shutil.copy2(BRAND_HERO, hf_dir / "jovenesstem_hero.jpg")
    shutil.copy2(BRAND_PORTRAIT, hf_dir / "alberto_portrait.jpg")

    if (args.regen_tts or not beats_file.exists()) and MOTION_PY.exists():
        run(
            [str(MOTION_PY), str(ROOT / "engine" / "librosa_beats.py"), "--audio", str(audio_mp3), "--dur", str(dur), "--out", str(beats_file)],
            "Extrayendo beats Librosa para 0.7_reel1_humano",
        )
    beats = list(json.loads(beats_file.read_text(encoding="utf-8")).get("beats") or []) if beats_file.exists() else []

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
    cap_shadow = "0 3px 0 rgba(4,7,15,0.95), 0 6px 16px rgba(0,0,0,0.92)"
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

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="./gsap.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #0b1120;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden; perspective: 1300px;
    background: radial-gradient(960px 840px at 78% 18%, rgba(245, 158, 11, 0.22) 0%, transparent 62%),
                radial-gradient(880px 820px at 18% 72%, rgba(56, 189, 248, 0.14) 0%, transparent 58%),
                linear-gradient(175deg, #101628 0%, #0b1120 55%, #070b14 100%);
  }}
  /* Grano fílmico cálido sutil */
  .grain {{
    position: absolute; inset: 0; z-index: 4; pointer-events: none; opacity: 0.07;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.8'/%3E%3C/svg%3E");
  }}
  .warm-lamp {{
    position: absolute; top: -120px; right: -140px; width: 760px; height: 760px; border-radius: 50%;
    background: radial-gradient(circle, rgba(253, 230, 138, 0.24) 0%, rgba(245, 158, 11, 0.10) 42%, transparent 72%);
    filter: blur(28px); pointer-events: none; z-index: 2;
  }}
  .scrim-t {{ position: absolute; top: 0; left: 0; right: 0; height: 390px; pointer-events: none; z-index: 12; background: linear-gradient(180deg, rgba(7,11,20,0.72) 0%, rgba(7,11,20,0.18) 60%, transparent 100%); }}
  .scrim-b {{ position: absolute; bottom: 0; left: 0; right: 0; height: 580px; pointer-events: none; z-index: 12; background: linear-gradient(0deg, rgba(7,11,20,0.88) 0%, rgba(7,11,20,0.36) 58%, transparent 100%); }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.12); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #fde68a, #f59e0b, #38bdf8); }}
  .hud-top {{ position: absolute; top: 252px; left: 54px; right: 54px; display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90; }}
  .hud-pill {{
    padding: 12px 26px; border-radius: 999px; background: rgba(11, 17, 32, 0.78);
    border: 2.5px solid rgba(250, 204, 21, 0.85);
    box-shadow: 0 8px 26px rgba(0,0,0,0.55), 0 0 18px rgba(245,158,11,0.24);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em; white-space: nowrap;
  }}
  .hud-mod {{ color: #fde047; margin-right: 4px; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}

  /* Escenas cotidianas editoriales */
  .stage-scene {{
    position: absolute; inset: 0; z-index: 10; opacity: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 365px 62px 540px;
  }}
  .kicker {{
    padding: 9px 24px; border-radius: 999px; font-size: 22px; font-weight: 900; letter-spacing: 0.09em;
    text-transform: uppercase; margin-bottom: 18px;
    background: rgba(245, 158, 11, 0.16); border: 2px solid rgba(253, 230, 138, 0.65); color: #fde68a;
  }}
  .headline {{
    font-size: 52px; font-weight: 900; text-align: center; line-height: 1.12; letter-spacing: -0.02em;
    margin-bottom: 34px; max-width: 900px; text-shadow: 0 8px 30px rgba(0,0,0,0.45);
  }}
  .hl-amber {{ color: #fde047; }}
  .hl-coral {{ color: #fb7185; }}
  .hl-mint {{ color: #34d399; }}

  /* Escena 1: Teléfono nocturno scrolleando */
  .phone-wrap {{ position: relative; width: 470px; height: 740px; transform-style: preserve-3d; }}
  .phone-glow {{
    position: absolute; inset: -34px; border-radius: 70px;
    background: radial-gradient(circle at 50% 45%, rgba(251, 191, 36, 0.34), rgba(244, 63, 94, 0.16) 52%, transparent 74%);
    filter: blur(26px); z-index: 0;
  }}
  .phone {{
    position: relative; z-index: 2; width: 100%; height: 100%; border-radius: 52px;
    background: #111827; border: 5px solid rgba(253, 230, 138, 0.35);
    box-shadow: 0 40px 80px rgba(0,0,0,0.68); overflow: hidden; padding: 24px 20px;
    display: flex; flex-direction: column; gap: 16px;
  }}
  .phone-top {{ display: flex; justify-content: space-between; align-items: center; padding: 0 8px 8px; border-bottom: 1px solid rgba(255,255,255,0.10); }}
  .phone-time {{ font-size: 24px; font-weight: 900; color: #fde68a; }}
  .phone-badge {{ font-size: 16px; font-weight: 800; padding: 4px 12px; border-radius: 999px; background: rgba(244,63,94,0.22); color: #fda4af; border: 1.5px solid #fb7185; }}
  .feed-track {{ display: flex; flex-direction: column; gap: 18px; }}
  .feed-post {{
    border-radius: 24px; padding: 22px; background: linear-gradient(155deg, rgba(30,41,59,0.96), rgba(15,23,42,0.96));
    border: 2px solid rgba(255,255,255,0.12); box-shadow: 0 14px 30px rgba(0,0,0,0.35);
  }}
  .feed-post.hot {{ border-color: rgba(251, 113, 133, 0.72); background: linear-gradient(155deg, rgba(64,20,38,0.96), rgba(24,14,28,0.96)); }}
  .fp-tag {{ font-size: 16px; font-weight: 900; color: #fde047; margin-bottom: 8px; letter-spacing: 0.04em; }}
  .fp-title {{ font-size: 26px; font-weight: 900; line-height: 1.22; color: #fff; margin-bottom: 12px; }}
  .fp-meta {{ display: flex; justify-content: space-between; font-size: 18px; font-weight: 700; color: #cbd5e1; }}
  .notif-float {{
    position: absolute; z-index: 6; padding: 14px 22px; border-radius: 22px;
    background: rgba(15, 23, 42, 0.94); border: 2px solid rgba(251, 191, 36, 0.65);
    box-shadow: 0 18px 42px rgba(0,0,0,0.58); font-size: 22px; font-weight: 800; color: #fef3c7; white-space: nowrap;
  }}

  /* Escena 2: Burbujas reales tipo WhatsApp / chat */
  .chat-stack {{ width: 880px; display: flex; flex-direction: column; gap: 22px; }}
  .chat-bubble {{
    max-width: 760px; padding: 26px 32px; border-radius: 30px;
    font-size: 32px; font-weight: 700; line-height: 1.28;
    box-shadow: 0 22px 48px rgba(0,0,0,0.45);
  }}
  .chat-left {{
    align-self: flex-start; border-bottom-left-radius: 8px;
    background: linear-gradient(145deg, #1f2937, #111827); border: 2px solid rgba(253,230,138,0.28); color: #f8fafc;
  }}
  .chat-right {{
    align-self: flex-end; border-bottom-right-radius: 8px;
    background: linear-gradient(145deg, #78350f, #451a03); border: 2px solid rgba(251,191,36,0.72); color: #fef3c7;
  }}
  .chat-meta {{ font-size: 18px; font-weight: 800; color: #94a3b8; margin-top: 8px; display: block; }}
  .myth-pill {{
    margin-top: 26px; padding: 20px 36px; border-radius: 26px; text-align: center;
    background: rgba(244, 63, 94, 0.16); border: 2.5px solid rgba(251, 113, 133, 0.72);
    font-size: 36px; font-weight: 900; color: #ffe4e6;
  }}

  /* Escena 3: Filtro del Ego + Sesgo vs Claridad */
  .bias-stage {{ width: 880px; display: flex; flex-direction: column; align-items: center; gap: 22px; }}
  .caps-row {{ width: 100%; display: flex; justify-content: space-between; gap: 16px; min-height: 120px; }}
  .b-cap {{
    flex: 1; padding: 18px 16px; border-radius: 22px; text-align: center; font-size: 24px; font-weight: 900;
    box-shadow: 0 14px 32px rgba(0,0,0,0.42);
  }}
  .b-cap.ok {{ background: rgba(120, 53, 15, 0.85); border: 2.5px solid #fbbf24; color: #fef3c7; }}
  .b-cap.no {{ background: rgba(12, 74, 110, 0.85); border: 2.5px solid #38bdf8; color: #e0f2fe; }}
  .ego-bar {{
    width: 100%; padding: 24px 32px; border-radius: 26px; text-align: center;
    background: linear-gradient(90deg, rgba(88,28,135,0.88), rgba(159,18,57,0.88));
    border: 3px solid rgba(244,114,182,0.85); font-size: 30px; font-weight: 900; letter-spacing: 0.04em;
    box-shadow: 0 18px 46px rgba(159,18,57,0.40);
  }}
  .meter-box {{ width: 100%; background: rgba(15, 23, 42, 0.86); border-radius: 24px; padding: 24px 28px; border: 2px solid rgba(255,255,255,0.12); display: flex; flex-direction: column; gap: 18px; }}
  .m-row {{ display: flex; flex-direction: column; gap: 8px; }}
  .m-head {{ display: flex; justify-content: space-between; font-size: 22px; font-weight: 900; }}
  .m-track {{ width: 100%; height: 26px; border-radius: 999px; background: rgba(255,255,255,0.08); overflow: hidden; }}
  .m-fill {{ height: 100%; border-radius: 999px; transform-origin: left center; }}

  /* Escena 4: 3 preguntas reales (brújula metodológica) */
  .check-stack {{ width: 880px; display: flex; flex-direction: column; gap: 24px; }}
  .chk-card {{
    display: flex; align-items: center; gap: 26px; padding: 28px 32px; border-radius: 28px;
    background: linear-gradient(145deg, rgba(20, 29, 48, 0.94), rgba(11, 17, 32, 0.96));
    border: 2.5px solid rgba(253, 230, 138, 0.32); box-shadow: 0 22px 48px rgba(0,0,0,0.46);
  }}
  .chk-icon {{
    width: 78px; height: 78px; border-radius: 22px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 38px; font-weight: 900; background: rgba(245,158,11,0.18); border: 2.5px solid #fbbf24; color: #fde047;
  }}
  .chk-title {{ font-size: 34px; font-weight: 900; color: #fff; margin-bottom: 4px; }}
  .chk-sub {{ font-size: 25px; font-weight: 600; color: #cbd5e1; }}

  /* Cierre YouTube & CTA 3D oficial (idéntico a gold_standard_v4_final) */
  .yt-scene {{
    position: absolute; inset: 0; z-index: 50; opacity: 0;
    background: radial-gradient(920px 760px at 42% 34%, #4f1d2e 0%, #170d1f 58%, #05060e 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 310px 62px 460px; text-align: center; perspective: 1300px;
  }}
  .dyt-card {{
    width: 880px; background: rgba(10,18,36,0.88); border-radius: 38px; padding: 54px 42px;
    border: 2.5px solid rgba(255,107,94,0.48); box-shadow: 0 36px 80px rgba(0,0,0,0.68);
    display: flex; flex-direction: column; align-items: center; gap: 22px; transform-style: preserve-3d;
  }}
  .dyt-kicker {{ padding: 8px 24px; border-radius: 999px; border: 2px solid #ff6b5e; color: #ff8a80; font-size: 21px; font-weight: 900; letter-spacing: 0.12em; margin-bottom: 18px; }}
  .dyt-pill {{ padding: 13px 32px; border-radius: 999px; background: rgba(255,107,94,0.18); border: 2px solid rgba(255,107,94,0.55); color: #fecaca; font-size: 28px; font-weight: 800; }}
  .dyt-channel {{ font-size: 30px; font-weight: 900; color: #ffffff; letter-spacing: 0.02em; padding: 10px 28px; border-radius: 999px; background: rgba(255,255,255,0.09); border: 1.5px solid rgba(255,255,255,0.28); }}
  .cta-scene {{
    position: absolute; inset: 0; z-index: 60; opacity: 0;
    background: radial-gradient(960px 840px at 50% 40%, #1d4ed8 0%, #0f172a 58%, #04070f 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 310px 46px 430px; text-align: center; perspective: 1300px;
  }}
  .site-stage {{ position: relative; width: 840px; margin-bottom: 22px; transform-style: preserve-3d; }}
  .site-glow {{ position: absolute; inset: -16px; border-radius: 34px; z-index: 0; pointer-events: none; background: linear-gradient(135deg, #38bdf8, #a78bfa, #f472b6, #facc15, #34d399); filter: blur(26px); opacity: 0.34; transform: translateZ(-24px); }}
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
  .click-cursor {{ position: absolute; left: -8px; top: -6px; width: 64px; height: 64px; opacity: 0; transform-origin: 8px 6px; filter: drop-shadow(0 8px 14px rgba(0,0,0,0.72)) drop-shadow(0 0 12px rgba(56,189,248,0.75)); }}
  .founder-avatar-wrap {{ position: absolute; right: -22px; bottom: -32px; width: 156px; height: 156px; border-radius: 999px; padding: 5px; background: linear-gradient(135deg, #facc15 0%, #38bdf8 52%, #f472b6 100%); box-shadow: 0 18px 44px rgba(0,0,0,0.82), 0 0 36px rgba(56,189,248,0.48), 0 0 22px rgba(250,204,21,0.45); z-index: 12; }}
  .founder-avatar-inner {{ width: 100%; height: 100%; border-radius: 999px; overflow: hidden; background: #0f172a; }}
  .founder-avatar {{ width: 100%; height: 100%; object-fit: cover; object-position: 54% 22%; display: block; }}
  .cta-scene h2 {{ font-size: 52px; font-weight: 900; margin-top: 10px; margin-bottom: 8px; letter-spacing: -0.02em; }}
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
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.2f}" data-width="1080" data-height="1920">
  <div class="warm-lamp" id="warm-lamp"></div>
  <div class="grain"></div>
  <div class="scrim-t"></div>
  <div class="scrim-b"></div>
  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>

  <div class="hud-top">
    <div class="hud-pill"><span class="hud-mod">MÓDULO 0.7</span> · Neosys Aeon</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.66)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>

  <!-- ESCENA 1: Cuarto de noche · Teléfono real scrolleando -->
  <section class="stage-scene" id="scene-1">
    <div class="kicker">11:00 PM · TU PANTALLA</div>
    <div class="headline">Suena demasiado <span class="hl-amber">lógico</span> para dudarlo…</div>
    <div class="phone-wrap" id="phone-wrap">
      <div class="phone-glow"></div>
      <div class="phone">
        <div class="phone-top"><span class="phone-time">23:04</span><span class="phone-badge">● EN TENDENCIA</span></div>
        <div class="feed-track" id="feed-track">
          <div class="feed-post hot">
            <div class="fp-tag">🔥 VIRAL · SIN FUENTE</div>
            <div class="fp-title">“Esto explica TODO lo que te pasó este año…”</div>
            <div class="fp-meta"><span>♥ 248K</span><span>↻ 62K compartidos</span></div>
          </div>
          <div class="feed-post">
            <div class="fp-tag">⚠ CADENA REENVIADA</div>
            <div class="fp-title">“Confirman que es 100% real, pásalo hoy”</div>
            <div class="fp-meta"><span>♥ 94K</span><span>💬 12K</span></div>
          </div>
          <div class="feed-post hot">
            <div class="fp-tag">📈 ALGORITMO PARA TI</div>
            <div class="fp-title">“Nadie te quiere contar esta verdad”</div>
            <div class="fp-meta"><span>♥ 512K</span><span>↻ 110K</span></div>
          </div>
        </div>
      </div>
      <div class="notif-float" id="notif-a" style="top:110px; left:-180px;">🔔 18 mensajes nuevos</div>
      <div class="notif-float" id="notif-b" style="bottom:140px; right:-180px; border-color:#fb7185;">🔥 Se volvió viral</div>
    </div>
  </section>

  <!-- ESCENA 2: Chats cotidianos & sobrecarga -->
  <section class="stage-scene" id="scene-2">
    <div class="kicker">RUIDO DIARIO</div>
    <div class="headline">Más información <span class="hl-coral">≠</span> más claridad</div>
    <div class="chat-stack">
      <div class="chat-bubble chat-left" id="chat-1">
        “Oye, me lo mandaron en el grupo de la familia… dicen que ya es oficial 👀”
        <span class="chat-meta">Reenviado muchas veces · 22:51</span>
      </div>
      <div class="chat-bubble chat-right" id="chat-2">
        “Sí, yo también vi un TikTok igualito. Tiene 1 millón de likes, seguro es cierto.”
        <span class="chat-meta">Leído ✓✓ · 22:52</span>
      </div>
      <div class="myth-pill" id="myth-pill">Likes y prisas no son evidencia</div>
    </div>
  </section>

  <!-- ESCENA 3: Razonamiento Motivado / Sesgo de confirmación -->
  <section class="stage-scene" id="scene-3">
    <div class="kicker">TRAMPA SILENCIOSA</div>
    <div class="headline">Razonamiento <span class="hl-amber">motivado</span></div>
    <div class="bias-stage">
      <div class="caps-row">
        <div class="b-cap ok" id="bcap-1">“Yo ya lo decía”</div>
        <div class="b-cap no" id="bcap-2">Dato comprobable</div>
        <div class="b-cap ok" id="bcap-3">“Confirma mi idea”</div>
      </div>
      <div class="ego-bar" id="ego-bar">🛡 FILTRO DEL EGO · SESGO DE CONFIRMACIÓN</div>
      <div class="meter-box">
        <div class="m-row">
          <div class="m-head"><span style="color:#fda4af;">Defender mi ego</span><span style="color:#fb7185;">92%</span></div>
          <div class="m-track"><div class="m-fill" id="m-bias" style="background:linear-gradient(90deg,#f59e0b,#f43f5e); transform:scaleX(0.18);"></div></div>
        </div>
        <div class="m-row">
          <div class="m-head"><span style="color:#7dd3fc;">Claridad real</span><span style="color:#38bdf8;">18%</span></div>
          <div class="m-track"><div class="m-fill" id="m-clarity" style="background:linear-gradient(90deg,#38bdf8,#34d399); transform:scaleX(0.84);"></div></div>
        </div>
      </div>
    </div>
  </section>

  <!-- ESCENA 4: Depura cómo piensas (brújula metodológica) -->
  <section class="stage-scene" id="scene-4">
    <div class="kicker">BRÚJULA METODOLÓGICA</div>
    <div class="headline">Depura tu forma de <span class="hl-mint">pensar</span></div>
    <div class="check-stack">
      <div class="chk-card" id="chk-1">
        <div class="chk-icon">01</div>
        <div><div class="chk-title">¿Quién lo dice?</div><div class="chk-sub">Revisa la fuente original, no el reenvío</div></div>
      </div>
      <div class="chk-card" id="chk-2">
        <div class="chk-icon">02</div>
        <div><div class="chk-title">¿Qué evidencia real tiene?</div><div class="chk-sub">Datos medibles, no solo opiniones virales</div></div>
      </div>
      <div class="chk-card" id="chk-3">
        <div class="chk-icon">03</div>
        <div><div class="chk-title">¿Lo podrías comprobar?</div><div class="chk-sub">La verdad siempre resiste buenas preguntas</div></div>
      </div>
    </div>
  </section>

  <!-- Cierre YouTube & CTA 3D oficial -->
  <section class="yt-scene" id="scene-yt">
    <div class="dyt-kicker">CLASE COMPLETA</div>
    <div class="dyt-card" id="yt-card">
      <div>{_svg_youtube_dark()}</div>
      <h2 style="font-size:58px;font-weight:900;">Sigue explorando</h2>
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
  <div class="footer-brand">jovenesstem.com · <span class="footer-yepzhi">creado por yepzhi.com</span></div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.2f}, ease: "none" }}, 0);
  tl.fromTo("#timer-arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 314.16, duration: {dur:.2f}, ease: "none" }}, 0);
  tl.to("#warm-lamp", {{ x: -80, y: 40, scale: 1.15, duration: {dur * 0.5:.2f}, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
  {chr(10).join("  " + x for x in timer_tweens)}
  {chr(10).join("  " + x for x in cap_tweens)}

  // Escena 1: Teléfono nocturno scrolleando
  tl.fromTo("#scene-1", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, 0.05);
  tl.fromTo("#phone-wrap", {{ rotateY: -10, rotateX: 6, scale: 0.92 }}, {{ rotateY: 4, rotateX: -2, scale: 1, duration: 1.2, ease: "power2.out" }}, 0.12);
  tl.fromTo("#feed-track", {{ y: 0 }}, {{ y: -230, duration: {max(2.5, t_s2 - 0.8):.2f}, ease: "power1.inOut" }}, 0.85);
  tl.fromTo("#notif-a", {{ x: -40, opacity: 0, scale: 0.85 }}, {{ x: 0, opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.7)" }}, 1.35);
  tl.fromTo("#notif-b", {{ x: 40, opacity: 0, scale: 0.85 }}, {{ x: 0, opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.7)" }}, 2.85);
  tl.to("#scene-1", {{ opacity: 0, y: -32, scale: 0.96, duration: 0.42, ease: "power2.in" }}, {max(0.5, t_s2 - 0.35):.2f});

  // Escena 2: Chats cotidianos
  tl.fromTo("#scene-2", {{ opacity: 0, y: 34 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {t_s2:.2f});
  tl.fromTo("#chat-1", {{ x: -60, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.58, ease: "power3.out" }}, {t_s2 + 0.35:.2f});
  tl.fromTo("#chat-2", {{ x: 60, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.58, ease: "power3.out" }}, {t_s2 + 1.95:.2f});
  tl.fromTo("#myth-pill", {{ scale: 0.84, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.8)" }}, {t_s2 + 3.45:.2f});
  tl.to("#scene-2", {{ opacity: 0, x: -40, duration: 0.4, ease: "power2.in" }}, {max(t_s2 + 1.0, t_s3 - 0.32):.2f});

  // Escena 3: Filtro del Ego + Medidores
  tl.fromTo("#scene-3", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.48, ease: "power2.out" }}, {t_s3:.2f});
  tl.fromTo("#ego-bar", {{ scale: 0.88, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.5)" }}, {t_s3 + 0.28:.2f});
  tl.fromTo("#bcap-1", {{ y: -40, opacity: 0 }}, {{ y: 120, opacity: 1, duration: 0.9, ease: "power2.inOut" }}, {t_s3 + 0.85:.2f});
  tl.fromTo("#bcap-2", {{ y: -40, opacity: 0 }}, {{ y: -46, x: 30, rotation: 10, opacity: 0.34, duration: 0.95, ease: "power2.out" }}, {t_s3 + 1.45:.2f});
  tl.fromTo("#bcap-3", {{ y: -40, opacity: 0 }}, {{ y: 120, opacity: 1, duration: 0.9, ease: "power2.inOut" }}, {t_s3 + 2.05:.2f});
  tl.to("#m-bias", {{ scaleX: 0.92, duration: 1.05, ease: "power2.out" }}, {t_s3 + 2.65:.2f});
  tl.to("#m-clarity", {{ scaleX: 0.18, duration: 1.05, ease: "power2.out" }}, {t_s3 + 2.65:.2f});
  tl.to("#scene-3", {{ opacity: 0, y: -32, duration: 0.42, ease: "power2.in" }}, {max(t_s3 + 1.0, t_s4 - 0.32):.2f});

  // Escena 4: 3 preguntas reales
  tl.fromTo("#scene-4", {{ opacity: 0, y: 32 }}, {{ opacity: 1, y: 0, duration: 0.48, ease: "power2.out" }}, {t_s4:.2f});
  tl.fromTo("#chk-1", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.52, ease: "power3.out" }}, {t_s4 + 0.35:.2f});
  tl.fromTo("#chk-2", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.52, ease: "power3.out" }}, {t_s4 + 1.45:.2f});
  tl.fromTo("#chk-3", {{ x: -45, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.52, ease: "power3.out" }}, {t_s4 + 2.55:.2f});

  // Cierre YouTube + CTA 3D oficial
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
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    (hf_dir / "index.html").write_text(html_doc, encoding="utf-8")

    raw_mp4 = work_dir / "video_raw.mp4"
    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    run(
        ["npx", "--yes", "hyperframes", "render", str(hf_dir), "-o", str(raw_mp4), "-f", str(FPS), "-q", "standard"],
        "HyperFrames Editorial Premium Humano @ 60fps",
        env=hf_env,
    )

    sfx = [
        {"t": 0.10, "type": "pop", "vol": 0.18},
        {"t": 1.35, "type": "tick", "vol": 0.16},
        {"t": 2.85, "type": "tick", "vol": 0.16},
        {"t": t_s2, "type": "whoosh", "vol": 0.20},
        {"t": t_s3, "type": "whoosh", "vol": 0.22},
        {"t": t_s4, "type": "chime", "vol": 0.20},
        {"t": t_yt, "type": "whoosh", "vol": 0.22},
        {"t": t_cta, "type": "chime", "vol": 0.28},
        {"t": t_click, "type": "pop", "vol": 0.28},
        {"t": round(t_click + 0.07, 2), "type": "chime", "vol": 0.22},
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
        f"Empaquetando demo humana -> {out_final.name} @ 60fps",
    )
    print(f"HUMAN_DEMO_07_OK: {out_final} ({out_final.stat().st_size / (1024*1024):.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
