#!/usr/bin/env python3
"""
engine/render_reel_gold_v4.py — Renderizador UNIVERSAL oficial `gold_standard_v4_final` (60 FPS reales)
para CUALQUIER Reel de JóvenesSTEM (`exportar/<module>_reel<slot>.mp4`).

Garantiza por arquitectura que ningún reel vuelva a caer a tarjetas básicas:
  1. TTS Edge (`es-MX-DaliaNeural`) + VTT + beats Librosa.
  2. Acto 1 3D PBR (`Blender 5.0.1` `1080×1920 @ 24 spp` + Motion Blur):
       - Auto-detecta escena dedicada `engine/scenes/r<slug>_<slot>_intro3d.py` (ej. `r07_1_intro3d.py`).
       - Si no existe, usa `engine/scenes/reel_intro3d_generic.py` leyendo `gold_guides_cap0_cap1.json`.
  3. Interpolación óptica real 30→60 fps (`minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`).
  4. Acto 2 Manim v0.22.1 3Blue1Brown @ 60 fps:
       - Auto-detecta escena dedicada `engine/scenes/manim_<slug>_reel<slot>.py` (ej. `manim_07_reel1.py`).
       - Si no existe, usa `engine/scenes/manim_reel_generic.py` con los beats de `gold_guides_cap0_cap1.json`.
  5. Capa única HyperFrames `gold_standard_v4_final` @ 60 fps:
       - Subtítulos +30%: `68 / 60 / 54 px` (`bottom: 340px; height: 190px;`)
       - Márgenes −10% extra: `hud-top: 252px`, `footer: 248px`, `scrim-t: 390px`, `scrim-b: 580px`
       - Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA click 3D colorido en `jovenesstem.com` +
         foto circular de Alberto + 4 estándares.
"""
import argparse
import hashlib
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
PREFILLED = ROOT / "public" / "prefilled_scripts_all.json"
GUIDES_JSON = ROOT / "engine" / "gold_guides_cap0_cap1.json"

sys.path.insert(0, str(ROOT / "engine"))
from dark_editorial_hybrid_builder import _chunk_vtt_bold, _svg_youtube_dark
from light_editorial_builder import _parse_vtt_cues
from sfx_engine import mix_audio_with_sfx
from tts_utils import prepare_tts_text

FPS = 60
BLENDER_FPS = 30


def run(cmd: list[str], label: str, env=None):
    print(f"\n==> {label}", flush=True)
    subprocess.run(cmd, check=True, env=env)


def get_dur(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def find_cue_time(cues: list, keywords: list[str] | str, fallback: float) -> float:
    """Soporta tuplas `(start, end, text)` o dicts."""
    kws = [keywords] if isinstance(keywords, str) else list(keywords)
    kws_low = [k.lower() for k in kws if k]
    for c in cues:
        if isinstance(c, dict):
            st = float(c.get("start", 0.0))
            txt = str(c.get("text") or "").lower()
        elif isinstance(c, (tuple, list)) and len(c) >= 3:
            st = float(c[0])
            txt = str(c[2] or "").lower()
        else:
            continue
        if any(kw in txt for kw in kws_low):
            return st
    return fallback


def _load_reel_entry(mod_id: str, slot: int) -> dict:
    """Lee el guion de `exportar/<id>_reel<slot>.json` con fallback a `prefilled_scripts_all.json`."""
    script_json = EXPORT_DIR / f"{mod_id}_reel{slot}.json"
    if script_json.exists():
        data = json.loads(script_json.read_text(encoding="utf-8"))
        if data.get("script"):
            return data
    if PREFILLED.exists():
        pf = json.loads(PREFILLED.read_text(encoding="utf-8"))
        for r in pf:
            if str(r.get("module_id")) == str(mod_id) and int(r.get("slot") or 0) == int(slot):
                return r
    raise FileNotFoundError(f"No se encontró guion para {mod_id}_reel{slot}")


def _load_guide_meta(mod_id: str, slot: int) -> tuple[str, list[dict], dict]:
    """Devuelve (hud_label, act2_cards, reel_guide_dict) desde `gold_guides_cap0_cap1.json`."""
    hud_label = f'<span class="hud-mod">MÓDULO {html.escape(mod_id)}</span> · JóvenesSTEM'
    cards: list[dict] = []
    r_data: dict = {}
    if not GUIDES_JSON.exists():
        return hud_label, cards, r_data
    try:
        raw = json.loads(GUIDES_JSON.read_text(encoding="utf-8"))
        mod = (raw.get("modules") or {}).get(str(mod_id)) or {}
        ht = str(mod.get("hud_title") or "").strip()
        if "·" in ht:
            _, title_short = ht.split("·", 1)
            hud_label = f'<span class="hud-mod">MÓDULO {html.escape(mod_id)}</span> · {html.escape(title_short.strip())}'
        elif mod.get("title"):
            title_short = str(mod["title"]).strip()[:28]
            hud_label = f'<span class="hud-mod">MÓDULO {html.escape(mod_id)}</span> · {html.escape(title_short)}'
        r_data = mod.get(f"reel{slot}") or {}
        if isinstance(r_data.get("act2_cards"), list):
            cards = r_data["act2_cards"]
    except Exception:
        pass
    return hud_label, cards, r_data


def _compute_pivot_u(cues: list, act1_dur: float, pivot_keywords: list[str] | None = None) -> float:
    """Calcula el ratio normalizado [0.25..0.78] del pivote narrativo real en el VTT."""
    kws = list(pivot_keywords or []) + [
        "pero", "sin embargo", "ocean cleanup", "millones", "neosys", "sistema operativo",
        "segunda puerta", "open source", "propiedad intelectual", "segundo", "actividad inventiva",
        "verdad", "siguientes cinco", "evidencia", "en realidad", "por eso", "hoy",
    ]
    low_t = max(2.0, act1_dur * 0.25)
    high_t = max(low_t + 1.0, act1_dur * 0.80)
    for kw in kws:
        t_hit = find_cue_time(cues, [kw], -1.0)
        if low_t <= t_hit <= high_t:
            return round(max(0.25, min(0.78, t_hit / max(1.0, act1_dur))), 3)
    return 0.48


def _detect_manim_scene_class(py_path: Path) -> str:
    """Encuentra el primer nombre de clase `class Foo(Scene):` en un script Manim."""
    txt = py_path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"class\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(\s*Scene\s*\)", txt)
    if m:
        return m.group(1)
    raise ValueError(f"No se encontró clase Scene en {py_path}")


def ensure_tts(row: dict, audio_mp3: Path, vtt_file: Path, force: bool = False,
               rate: str = "+3%", voice_audio: str = "") -> bool:
    """Genera/actualiza voz + VTT. Devuelve True si el audio fue regenerado (para refrescar beats)."""
    if voice_audio:
        va = Path(voice_audio).expanduser().resolve()
        if not va.is_file():
            raise FileNotFoundError(f"No existe --voice-audio: {va}")
        shutil.copy2(va, audio_mp3)
        if not vtt_file.exists():
            print("==> AVISO: --voice-audio copiado; conserva o genera .vtt correspondiente.", flush=True)
        return True

    text = prepare_tts_text(str(row["script"]))
    voice = str(row.get("voice") or "es-MX-DaliaNeural")
    hash_file = audio_mp3.with_name(audio_mp3.stem + "_tts.sha256")
    cur_hash = hashlib.sha256(f"{text}|{voice}|{rate}".encode("utf-8")).hexdigest()
    prev_hash = hash_file.read_text(encoding="utf-8").strip() if hash_file.exists() else ""

    if not force and audio_mp3.exists() and vtt_file.exists() and prev_hash == cur_hash:
        return False

    if prev_hash and prev_hash != cur_hash:
        print(f"==> Guion modificado detectado (SHA-256 distinto): regenerando voz + VTT ({rate})...", flush=True)

    venv_edge = ROOT / ".venv" / "bin" / "edge-tts"
    edge_bin = str(venv_edge) if venv_edge.exists() else "edge-tts"
    run(
        [
            edge_bin, "--voice", voice, f"--rate={rate}",
            "--text", text,
            "--write-media", str(audio_mp3),
            "--write-subtitles", str(vtt_file),
        ],
        f"Generando voz + VTT edge-tts ({rate}) para {row.get('module_id')}_reel{row.get('slot', 1)}",
    )
    hash_file.write_text(cur_hash + "\n", encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser(description="Renderizador universal gold_standard_v4_final @ 60fps")
    parser.add_argument("--module", required=True, help="ID del módulo (ej. 0.7)")
    parser.add_argument("--slot", type=int, default=1, help="Slot del reel (1, 2, ...)")
    parser.add_argument("--rate", default="+3%", help="Velocidad natural Edge TTS (default: +3%%)")
    parser.add_argument("--voice-audio", default="", help="Ruta opcional a nota de voz real grabada por Alberto")
    parser.add_argument("--founder-clip", default="", help="Ruta opcional a clip corto real (3-5s) o PiP de Alberto")
    parser.add_argument("--reuse-base", action="store_true")
    parser.add_argument("--regen-tts", action="store_true")
    args = parser.parse_args()

    mod_id = str(args.module).strip()
    slot = int(args.slot)
    slug = mod_id.replace(".", "")
    row = _load_reel_entry(mod_id, slot)
    hud_label, act2_cards, guide_slot = _load_guide_meta(mod_id, slot)

    audio_mp3 = EXPORT_DIR / f"{mod_id}_reel{slot}.mp3"
    vtt_file = EXPORT_DIR / f"{mod_id}_reel{slot}.vtt"
    beats_file = EXPORT_DIR / f"{mod_id}_reel{slot}_beats.json"
    work_dir = EXPORT_DIR / f"_gold_{slug}_r{slot}"
    out_final = EXPORT_DIR / f"{mod_id}_reel{slot}.mp4"
    base_mp4 = work_dir / f"base_{slug}_r{slot}.mp4"

    tts_regenerated = ensure_tts(row, audio_mp3, vtt_file, force=args.regen_tts, rate=args.rate, voice_audio=args.voice_audio)
    cues = _parse_vtt_cues(vtt_file)
    dur = round(get_dur(audio_mp3), 2)

    t_manim = max(12.5, min(19.5, round(dur * 0.36, 2)))
    t_mid = max(t_manim + 5.5, min(dur - 14.0, round(dur * 0.60, 2)))
    t_proto = find_cue_time(cues, ["prototipo", "fallas", "datos reales", "segundo", "motores"], t_mid)
    t_cierre = find_cue_time(cues, ["cuaderno", "quejas", "futuro", "conclusión", "criterio"], min(dur - 10.5, t_proto + 6.5))
    t_yt = find_cue_time(cues, ["youtube", "módulo completo", "modulo completo"], max(t_mid + 3.0, dur - 9.8))
    t_cta = find_cue_time(cues, ["valida", "certifícate", "jovenesstem"], max(t_yt + 2.6, dur - 6.6))
    t_click = round(t_cta + 1.55, 2)
    pivot_u = _compute_pivot_u(cues, t_manim, guide_slot.get("pivot_keywords"))
    print(
        f"==> Timings {mod_id}_reel{slot} ({dur:.2f}s): manim={t_manim:.2f} pivot_u={pivot_u:.2f} "
        f"mid={t_mid:.2f} yt={t_yt:.2f} cta={t_cta:.2f}",
        flush=True,
    )

    reuse_base = args.reuse_base and base_mp4.exists()
    if reuse_base:
        for stale in (work_dir / "hf_overlay", work_dir / "hud_cta.mov"):
            if stale.is_dir():
                shutil.rmtree(stale)
            elif stale.exists():
                stale.unlink()
    else:
        if work_dir.exists():
            shutil.rmtree(work_dir)
        work_dir.mkdir(parents=True, exist_ok=True)

    if (args.regen_tts or tts_regenerated or not beats_file.exists()) and MOTION_PY.exists():
        run(
            [str(MOTION_PY), str(ROOT / "engine" / "librosa_beats.py"), "--audio", str(audio_mp3), "--dur", str(dur), "--out", str(beats_file)],
            f"Extrayendo beats Librosa para {mod_id}_reel{slot}",
        )
    beats = list(json.loads(beats_file.read_text(encoding="utf-8")).get("beats") or []) if beats_file.exists() else []

    if not reuse_base:
        # Auto-descubrir escena 3D PBR dedicada o usar motor genérico de 8 Arquetipos gold_standard_v4_final
        custom_b3d = ROOT / "engine" / "scenes" / f"r{slug}_{slot}_intro3d.py"
        generic_b3d = ROOT / "engine" / "scenes" / "reel_intro3d_generic.py"
        b3d_script = custom_b3d if custom_b3d.is_file() else generic_b3d

        p1_frames = int(round((t_manim + 0.35) * BLENDER_FPS))
        p1_spec = work_dir / "p1.json"
        p1_png = work_dir / "p1.png"
        p1_dir = work_dir / "p1"
        p1_dir.mkdir(parents=True, exist_ok=True)
        p1_spec.write_text(json.dumps({
            "frame_count": p1_frames,
            "module_id": mod_id,
            "slot": slot,
            "title": str(row.get("title") or ""),
            "script": str(row.get("script") or ""),
            "pivot_u": pivot_u,
            "archetype": str(guide_slot.get("archetype") or ""),
            "variant": str(guide_slot.get("variant") or ""),
            "accent": str(guide_slot.get("accent") or ""),
        }, ensure_ascii=False), encoding="utf-8")

        b_cmd = [
            "blender", "-b", "--factory-startup",
            "--python", str(b3d_script),
            "--", "--spec", str(p1_spec), "--out", str(p1_png),
            "--fps", str(BLENDER_FPS), "--samples", "24", "--res-scale", "100",
        ]
        if b3d_script == generic_b3d:
            b_cmd.extend(["--module", mod_id, "--slot", str(slot)])
        run(
            b_cmd,
            f"Blender 5.0.1 Super-3D {mod_id}_reel{slot} ({b3d_script.name}, {p1_frames} frames @ 1080x1920)",
        )
        p1_mp4 = work_dir / "p1.mp4"
        run(
            [
                "ffmpeg", "-y", "-framerate", str(BLENDER_FPS), "-i", str(p1_dir / "frame_%04d.png"),
                "-vf",
                f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.30:5:5:0.0,vignette=angle=PI/6,"
                f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                str(p1_mp4),
            ],
            "Empaquetando Intro 3D con interpolación óptica real 30→60 fps",
        )

        # Auto-descubrir escena Manim dedicada o usar motor genérico gold_standard_v4_final
        custom_manim = ROOT / "engine" / "scenes" / f"manim_{slug}_reel{slot}.py"
        generic_manim = ROOT / "engine" / "scenes" / "manim_reel_generic.py"
        manim_script = custom_manim if custom_manim.is_file() else generic_manim
        manim_cls = _detect_manim_scene_class(manim_script)

        timing_json = work_dir / "manim_timing.json"
        timing_json.write_text(json.dumps({
            "module_id": mod_id,
            "slot": slot,
            "title": str(row.get("title") or ""),
            "hook": str(row.get("hook") or ""),
            "manim_template": str(guide_slot.get("manim_template") or ""),
            "act2_cards": act2_cards,
            "start_offset": t_manim,
            "t_mid": t_mid,
            "t_proto": t_proto,
            "t_cierre": t_cierre,
            "t_yt": t_yt + 0.6,
        }, ensure_ascii=False), encoding="utf-8")
        manim_env = os.environ.copy()
        manim_env["MANIM_TIMING_JSON"] = str(timing_json)
        m_dir = work_dir / "manim_media"
        run(
            [
                str(MOTION_PY), "-m", "manim", "--media_dir", str(m_dir),
                "-r", "1080,1920", "--fps", str(FPS),
                str(manim_script), manim_cls,
            ],
            f"Manim v0.22.1 {manim_cls} ({t_manim:.2f} -> {t_yt+0.6:.2f} s @ 60fps)",
            env=manim_env,
        )
        manim_mp4 = next(m_dir.rglob(f"{manim_cls}.mp4"))

        xf = 0.28
        fc_base = (
            f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=0:{t_manim + xf:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[a];"
            f"[1:v]fps={FPS},tpad=stop_mode=clone:stop_duration=12,trim=0:{dur - t_manim:.3f},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[b];"
            f"[a][b]xfade=transition=fade:duration={xf:.2f}:offset={t_manim:.2f},format=yuv420p[v]"
        )
        run(
            ["ffmpeg", "-y", "-i", str(p1_mp4), "-i", str(manim_mp4),
             "-filter_complex", fc_base, "-map", "[v]", "-r", str(FPS),
             "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
             str(base_mp4)],
            f"Uniendo Intro 3D + Manim {mod_id}_reel{slot} @ 60fps",
        )

    # Capa única HyperFrames `gold_standard_v4_final` @ 60fps (idéntica a 0.6_reel2)
    hf_dir = work_dir / "hf_overlay"
    hf_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GSAP_VENDOR, hf_dir / "gsap.min.js")
    shutil.copy2(BRAND_HERO, hf_dir / "jovenesstem_hero.jpg")
    shutil.copy2(BRAND_PORTRAIT, hf_dir / "alberto_portrait.jpg")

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
    background: transparent !important;
    font-family: "Noto Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f8fafc;
  }}
  #root {{ position: relative; width: 1080px; height: 1920px; background: transparent !important; overflow: hidden; perspective: 1300px; }}
  .scrim-t {{ position: absolute; top: 0; left: 0; right: 0; height: 390px; pointer-events: none; z-index: 5; background: linear-gradient(180deg, rgba(4,7,15,0.74) 0%, rgba(4,7,15,0.22) 60%, transparent 100%); }}
  .scrim-b {{ position: absolute; bottom: 0; left: 0; right: 0; height: 580px; pointer-events: none; z-index: 5; background: linear-gradient(0deg, rgba(4,7,15,0.88) 0%, rgba(4,7,15,0.38) 58%, transparent 100%); }}
  .top-bar {{ position: absolute; top: 0; left: 0; width: 1080px; height: 9px; background: rgba(255,255,255,0.12); z-index: 95; }}
  .top-bar-fill {{ height: 100%; width: 100%; transform-origin: left center; transform: scaleX(0); background: linear-gradient(90deg, #facc15, #38bdf8); }}
  .hud-top {{ position: absolute; top: 252px; left: 54px; right: 54px; display: flex; align-items: center; justify-content: space-between; gap: 20px; z-index: 90; }}
  .hud-pill {{
    padding: 12px 26px; border-radius: 999px; background: rgba(7, 11, 20, 0.78);
    border: 2.5px solid rgba(250, 204, 21, 0.85);
    box-shadow: 0 8px 26px rgba(0,0,0,0.55), 0 0 18px rgba(250,204,21,0.22);
    color: #ffffff; font-size: 27px; font-weight: 900; letter-spacing: 0.02em; white-space: nowrap;
  }}
  .hud-mod {{ color: #facc15; margin-right: 4px; }}
  .timer-wrap {{ position: relative; width: 84px; height: 84px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
  .timer-wrap svg {{ position: absolute; inset: 0; transform: rotate(-90deg); }}
  .timer-label {{ position: relative; width: 64px; height: 42px; text-align: center; }}
  .timer-num {{ position: absolute; left: 0; right: 0; top: 0; font-size: 28px; font-weight: 900; color: #fff; opacity: 0; }}
  .timer-unit {{ position: absolute; left: 0; right: 0; bottom: 0; font-size: 13px; color: #cbd5e1; font-weight: 700; }}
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
  <div class="scrim-t"></div>
  <div class="scrim-b"></div>
  <div class="top-bar"><div class="top-bar-fill" id="progress-fill"></div></div>
  <div class="hud-top">
    <div class="hud-pill">{hud_label}</div>
    <div class="timer-wrap">
      <svg viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="50" fill="rgba(7,11,20,0.66)" stroke="rgba(255,255,255,0.18)" stroke-width="8"/>
        <circle id="timer-arc" cx="60" cy="60" r="50" fill="none" stroke="#facc15" stroke-width="8" stroke-linecap="round" stroke-dasharray="314.16" stroke-dashoffset="0"/>
      </svg>
      <div class="timer-label">{"".join(timer_nodes)}<span class="timer-unit">s</span></div>
    </div>
  </div>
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
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""
    (hf_dir / "index.html").write_text(html_doc, encoding="utf-8")

    hud_mov = work_dir / "hud_cta.mov"
    hf_env = os.environ.copy()
    hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
    run(
        ["npx", "--yes", "hyperframes", "render", str(hf_dir), "-o", str(hud_mov), "-f", str(FPS), "--format", "mov", "-q", "standard"],
        "HyperFrames HUD + subtítulos +30% + CTA 3D @ 60fps",
        env=hf_env,
    )

    sfx = [
        {"t": 0.08, "type": "pop", "vol": 0.22},
        {"t": t_manim, "type": "whoosh", "vol": 0.24},
        {"t": t_mid, "type": "pop", "vol": 0.22},
        {"t": t_yt, "type": "whoosh", "vol": 0.24},
        {"t": t_cta, "type": "chime", "vol": 0.30},
        {"t": t_click, "type": "pop", "vol": 0.30},
        {"t": round(t_click + 0.07, 2), "type": "chime", "vol": 0.24},
    ]
    beat_ev = [{"t": round(b, 3), "type": "tick", "vol": 0.055} for i, b in enumerate(beats) if i % 4 == 0 and 0.5 < b < dur - 7.0]
    mixed = work_dir / "mix.m4a"
    final_audio = mix_audio_with_sfx(audio_mp3, sorted(sfx + beat_ev, key=lambda e: e["t"]), mixed, dur)

    founder_clip = Path(args.founder_clip).expanduser().resolve() if args.founder_clip else None
    if founder_clip is None or not founder_clip.is_file():
        cand_clip = EXPORT_DIR / "_founder_clips" / f"{mod_id}_reel{slot}.mp4"
        founder_clip = cand_clip if cand_clip.is_file() else None

    if founder_clip is not None:
        print(f"==> Integrando burbuja PiP circular de Alberto (--founder-clip): {founder_clip.name}", flush=True)
        fc_comp = (
            f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=12,trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[bg];"
            f"[1:v]fps={FPS},trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[hd];"
            f"[bg][hd]overlay=0:0:shortest=1[base_hud];"
            f"[3:v]fps={FPS},scale=220:220:force_original_aspect_ratio=increase,crop=220:220,format=yuva420p,"
            f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='if(lte(hypot(X-110,Y-110),106),255,0)',"
            f"setpts=PTS+{t_cta:.2f}/TB[pip];"
            f"[base_hud][pip]overlay=x=804:y=680:enable='between(t,{t_cta:.2f},{dur:.2f})':eof_action=pass,format=yuv420p[v]"
        )
        ff_cmd = [
            "ffmpeg", "-y",
            "-i", str(base_mp4),
            "-i", str(hud_mov),
            "-i", str(final_audio),
            "-stream_loop", "-1", "-i", str(founder_clip),
            "-filter_complex", fc_comp,
        ]
    else:
        ff_cmd = [
            "ffmpeg", "-y",
            "-i", str(base_mp4),
            "-i", str(hud_mov),
            "-i", str(final_audio),
            "-filter_complex",
            f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=12,trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[bg];"
            f"[1:v]fps={FPS},trim=0:{dur:.2f},setpts=PTS-STARTPTS,format=rgba[hd];"
            f"[bg][hd]overlay=0:0:shortest=1,format=yuv420p[v]",
        ]

    run(
        ff_cmd + [
            "-map", "[v]", "-map", "2:a:0", "-r", str(FPS),
            "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if final_audio == mixed else "aac",
            *([] if final_audio == mixed else ["-ar", "48000", "-b:a", "192k"]),
            "-movflags", "+faststart",
            "-shortest",
            str(out_final),
        ],
        f"Componiendo versión final -> {out_final.name} @ 60fps",
    )
    print(f"GOLD_V4_OK: {out_final} ({out_final.stat().st_size / (1024*1024):.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
