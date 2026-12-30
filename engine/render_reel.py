#!/usr/bin/env python3
"""
Renderiza un reel vertical 1080×1920 estilo viral (inspirado en tus 3 referencias):
- Fondo oscuro tech-grid con aurora/spotlight animado (azul/índigo/cian)
- Pill amarillo superior + título principal + tarjeta de concepto animada
- Barra de progreso superior animada en vivo
- Cero errores de ortografía: usa subtítulos EXACTOS del guion via Edge TTS --write-subtitles
  (evita los errores fonéticos de Whisper base como 'inata'/'Tienza'/'ya')
- Captions de alto contraste: blanco + palabra clave en amarillo #facc15
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from hyperframes_builder import build_hyperframes_project, parse_vtt_chunks, parse_vtt_sentences
from sfx_engine import mix_audio_with_sfx
from tts_utils import normalize_subtitle_text, prepare_tts_text

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"


def run(cmd: list[str], label: str):
    print(f"==> {label}...", flush=True)
    subprocess.run(cmd, check=True)


def vtt_to_srt_and_ass(vtt_path: Path, srt_path: Path, ass_path: Path, data: dict, total_dur: float):
    """Convierte VTT exacto de Edge TTS a SRT limpio + ASS estilo viral (blanco + amarillo #facc15)."""
    raw = vtt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())
    entries = []
    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        idx = lines.index(tline)
        txt = normalize_subtitle_text(" ".join(lines[idx + 1:]).strip())
        if not txt:
            continue
        m = re.match(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", tline)
        if not m:
            continue
        s, e = m.group(1).replace(".", ","), m.group(2).replace(".", ",")
        entries.append((s, e, txt))

    # Write clean SRT
    srt_lines = []
    for i, (s, e, txt) in enumerate(entries, 1):
        srt_lines.append(f"{i}\n{s} --> {e}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Convert timestamp to ASS H:MM:SS.cs
    def to_ass_time(ts: str) -> str:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        cs = int(round(int(ms) / 10))
        if cs == 100:
            cs = 99
        return f"{int(hh)}:{mm}:{ss}.{cs:02d}"

    def to_sec(ts: str) -> float:
        hh, mm, rest = ts.split(":")
        ss, ms = rest.replace(",", ".").split(".")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0

    def esc_ass(text: str) -> str:
        return text.replace("{", "(").replace("}", ")")

    mod_id = str(data.get("module_id") or "")
    title = esc_ass(str(data.get("title") or "JóvenesSTEM").strip())
    hook = esc_ass(str(data.get("hook") or "").strip())
    end_ass = to_ass_time(f"00:{int(total_dur//60):02d}:{int(total_dur%60):02d},{int((total_dur%1)*1000):03d}")

    # Split long sentences into punchy 4-6 word viral chunks
    chunks = []
    for s, e, txt in entries:
        words = txt.split()
        if len(words) <= 6:
            chunks.append((to_sec(s), to_sec(e), words))
        else:
            s_sec, e_sec = to_sec(s), to_sec(e)
            dur = max(0.3, e_sec - s_sec)
            group_size = 5
            groups = [words[i:i + group_size] for i in range(0, len(words), group_size)]
            total_w = len(words)
            cur = s_sec
            for g in groups:
                g_dur = dur * (len(g) / total_w)
                chunks.append((cur, min(e_sec, cur + g_dur), g))
                cur += g_dur

    def sec_to_ass(t: float) -> str:
        hh = int(t // 3600)
        mm = int((t % 3600) // 60)
        ss = int(t % 60)
        cs = int(round((t - int(t)) * 100))
        if cs >= 100:
            cs = 99
        return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"

    def highlight_chunk(words: list[str]) -> str:
        if not words:
            return ""
        # Highlight key word (longest >= 4 chars or last word) in bright yellow #facc15 (ASS &H0015CCFA&)
        best_i = len(words) - 1
        best_len = 0
        for i, w in enumerate(words):
            clean = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9]", "", w)
            if len(clean) >= best_len and len(clean) >= 4:
                best_len = len(clean)
                best_i = i
        out = []
        for i, w in enumerate(words):
            ew = esc_ass(w)
            if i == best_i:
                out.append(r"{\c&H0015CCFA&\b1}" + ew + r"{\c&H00FFFFFF&}")
            else:
                out.append(ew)
        return " ".join(out)

    # Extract 3 short concept labels for rotating middle card
    raw_sentences = [s.strip() for s in re.split(r"[.!?]+", str(data.get("script") or "")) if len(s.strip()) > 12]
    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Pill,Noto Sans,32,&H000F172A,&H000F172A,&H0015CCFA,&H0015CCFA,-1,0,0,0,100,100,1.5,0,3,16,0,8,80,80,150,1",
        "Style: Title,Noto Sans,62,&H00FFFFFF,&H00FFFFFF,&H000A0F1F,&H80000000,-1,0,0,0,100,100,0,0,1,3,3,8,70,70,255,1",
        "Style: SubHook,Noto Sans,34,&H0038BDF8,&H0038BDF8,&H000A0F1F,&H80000000,0,-1,0,0,100,100,0,0,1,2,2,8,90,90,460,1",
        "Style: Card,Noto Sans,42,&H00E2E8F0,&H00E2E8F0,&H001E293B,&HCC0F172A,-1,0,0,0,100,100,0,0,3,26,0,5,110,110,0,1",
        "Style: Caption,Noto Sans,56,&H00FFFFFF,&H00FFFFFF,&H00090D16,&H99000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,360,1",
        "Style: Brand,Noto Sans,28,&H0094A3B8,&H0094A3B8,&H00090D16,&H00000000,0,0,0,0,100,100,2,0,1,2,0,2,70,70,120,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,0:00:00.00,{end_ass},Pill,,0,0,0,,  JÓVENESSTEM · MÓDULO {esc_ass(mod_id)}  ",
        f"Dialogue: 2,0:00:00.00,{end_ass},Title,,0,0,0,,{title}",
        f"Dialogue: 1,0:00:00.00,{end_ass},Brand,,0,0,0,,jovenesstem.com  ·  creado por yepzhi.com",
    ]

    if hook:
        ass.append(f"Dialogue: 2,0:00:00.00,0:00:04.20,SubHook,,0,0,0,,{{\\fad(180,300)}}{hook[:95]}")

    # Rotating glass-style concept card in center (every ~8s)
    if raw_sentences:
        seg_dur = total_dur / len(raw_sentences)
        for idx, sent in enumerate(raw_sentences):
            st = idx * seg_dur
            en = min(total_dur, (idx + 1) * seg_dur)
            short = esc_ass(" ".join(sent.split()[:10]))
            if len(sent.split()) > 10:
                short += "…"
            ass.append(
                f"Dialogue: 1,{sec_to_ass(st)},{sec_to_ass(en)},Card,,0,0,0,,{{\\fad(220,220)}}{short}"
            )

    # Kinetic word-highlighted captions
    for st, en, words in chunks:
        if en <= st:
            en = st + 0.4
        ass.append(
            f"Dialogue: 3,{sec_to_ass(st)},{sec_to_ass(en)},Caption,,0,0,0,,{{\\fad(60,60)}}{highlight_chunk(words)}"
        )

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def get_audio_duration(audio_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio_path)],
        capture_output=True, text=True, check=True
    )
    return float(res.stdout.strip())


def build_blender3d_overlay_ass(vtt_path: Path, ass_path: Path, data: dict, total_dur: float, acts: list[float]) -> None:
    """Genera overlay tipográfico broadcast minimalista (cero cajas estorbando el 3D) + subtítulos palabra-por-palabra."""
    def sec_to_ass(t: float) -> str:
        t = max(0.0, float(t))
        hh = int(t // 3600)
        mm = int((t % 3600) // 60)
        ss = int(t % 60)
        cs = int(round((t - int(t)) * 100))
        if cs >= 100:
            cs = 99
        return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"

    def esc(s: str) -> str:
        return str(s or "").replace("{", "(").replace("}", ")").replace("\n", " ")

    mod_id = esc(str(data.get("module_id") or "0.4"))
    title = esc(str(data.get("title") or "JóvenesSTEM").strip())
    end_ass = sec_to_ass(total_dur)
    t1 = float(acts[1]) if len(acts) > 1 else total_dur * 0.30
    t2 = float(acts[2]) if len(acts) > 2 else total_dur * 0.58
    t_cta = float(acts[3]) if len(acts) > 3 else total_dur * 0.84

    chunks = parse_vtt_chunks(vtt_path, group_size=4)
    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: HudPill,Noto Sans,24,&H0015CCFA&,&H0015CCFA&,&H00070B14&,&H99070B14&,-1,0,0,0,100,100,2.5,0,3,12,0,8,60,60,175,1",
        "Style: ActLabel,Noto Sans,30,&H00FFFFFF&,&H00FFFFFF&,&H00070B14&,&H00000000&,-1,0,0,0,100,100,4,0,1,3,2,8,70,70,255,1",
        "Style: HookTitle,Noto Sans,56,&H00FFFFFF&,&H00FFFFFF&,&H00070B14&,&H99000000&,-1,0,0,0,100,100,0,0,1,5,3,8,72,72,315,1",
        "Style: Caption,Noto Sans,54,&H00FFFFFF&,&H00FFFFFF&,&H00070B14&,&HCC000000&,-1,0,0,0,100,100,0,0,1,5,3,2,66,66,355,1",
        "Style: CtaTitle,Noto Sans,58,&H00FFFFFF&,&H00FFFFFF&,&H00070B14&,&HCC000000&,-1,0,0,0,100,100,0,0,1,5,3,5,70,70,0,1",
        "Style: CtaUrl,Noto Sans,40,&H00070B14&,&H00070B14&,&H0015CCFA&,&H0015CCFA&,-1,0,0,0,100,100,1,0,3,16,0,2,80,80,710,1",
        "Style: CtaMeta,Noto Sans,25,&H00E2E8F0&,&H00E2E8F0&,&H00070B14&,&H00000000&,-1,0,0,0,100,100,1,0,1,3,2,2,60,60,615,1",
        "Style: Brand,Noto Sans,25,&H00E2E8F0&,&H00E2E8F0&,&H00070B14&,&H00000000&,-1,0,0,0,100,100,1.2,0,1,3,2,2,60,60,185,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 2,0:00:00.00,{end_ass},HudPill,,0,0,0,,  JÓVENESSTEM · MÓDULO {mod_id}  ",
        f"Dialogue: 2,0:00:00.00,{end_ass},Brand,,0,0,0,,jovenesstem.com · {{\\c&H00FFE660&}}creado por yepzhi.com",
        # Acto 1: Hook editorial
        f"Dialogue: 2,0:00:00.15,{sec_to_ass(min(4.8, t1))},HookTitle,,0,0,0,,{{\\fad(260,320)}}{title[:68]}",
        f"Dialogue: 2,0:00:00.15,{sec_to_ass(t1 - 0.1)},ActLabel,,0,0,0,,{{\\fad(220,220)\\c&H0015CCFA&}}01 · LA BRÚJULA",
        f"Dialogue: 2,{sec_to_ass(t1)},{sec_to_ass(t2 - 0.1)},ActLabel,,0,0,0,,{{\\fad(220,220)\\c&H00F8BD38&}}02 · MÉTODO CIENTÍFICO",
        f"Dialogue: 2,{sec_to_ass(t2)},{sec_to_ass(t_cta - 0.1)},ActLabel,,0,0,0,,{{\\fad(220,220)\\c&H0099D334&}}03 · VERDAD VS. RUMOR",
        # CTA Finale
        f"Dialogue: 3,{sec_to_ass(t_cta)},{end_ass},CtaTitle,,0,0,0,,{{\\fad(300,150)\\pos(540,940)}}Certifícate como\\N{{\\c&H0015CCFA&}}JovenSTEM",
        f"Dialogue: 3,{sec_to_ass(t_cta + 0.15)},{end_ass},CtaUrl,,0,0,0,,{{\\fad(280,150)}}  jovenesstem.com ↗  ",
        f"Dialogue: 3,{sec_to_ass(t_cta + 0.25)},{end_ass},CtaMeta,,0,0,0,,{{\\fad(280,150)}}@jovenesstem · Bluebook · NGSS · CSTA · SEP CONOCER\\N{{\\c&H00FFE660&}}Creado por yepzhi.com",
    ]

    # Subtítulos cinéticos palabra por palabra (la palabra activa salta en dorado #facc15)
    for ch in chunks:
        st = max(0.0, min(total_dur - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(total_dur, float(ch["end"])))
        words = list(ch["words"])
        if not words:
            continue
        total_chars = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            w_dur = span * (max(2, len(w)) / total_chars)
            w_en = en if wi == len(words) - 1 else min(en, w_cur + w_dur)
            parts = []
            for j, tok in enumerate(words):
                et = esc(tok)
                if j == wi:
                    parts.append(r"{\c&H0015CCFA&\fscx114\fscy114\b1}" + et + r"{\c&H00FFFFFF&\fscx100\fscy100}")
                else:
                    parts.append(et)
            ass.append(
                f"Dialogue: 4,{sec_to_ass(w_cur)},{sec_to_ass(max(w_cur + 0.06, w_en))},Caption,,0,0,0,,{' '.join(parts)}"
            )
            w_cur += w_dur

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True, help="Ruta al JSON del guion, ej. exportar/0.4_reel1.json")
    parser.add_argument("--rate", default="+0%", help="Velocidad Edge TTS (fija: +0%% Normal)")
    parser.add_argument("--fps", type=int, default=30, help="FPS de salida (30 fps Blender 3D / 60 fps HyperFrames)")
    parser.add_argument("--engine", choices=["blender3d", "hyperframes", "ffmpeg"], default="blender3d", help="Motor de render")
    parser.add_argument("--samples", type=int, default=32, help="Muestras EEVEE Next TAA (blender3d)")
    parser.add_argument("--hybrid", action="store_true", help="Modo híbrido rápido: GPU 67%% @ 24fps/16TAA + 24 hilos CPU Lanczos upscale 1080p")
    parser.add_argument("--out-name", default="", help="Nombre base de salida en exportar/ (ej. 0.4_reel1_hibrido)")
    parser.add_argument("--blender-script", default="engine/blender_cinema.py", help="Script Blender Python a usar")
    parser.add_argument("--reuse-audio", action="store_true", help="Reutiliza audio/VTT existentes si ya fueron generados")
    parser.add_argument("--profile", default="", help="Override opcional de visual_profile en memoria (ej. dark_editorial_hybrid_v1)")
    args = parser.parse_args()

    script_path = Path(args.script)
    if not script_path.is_absolute():
        script_path = ROOT / script_path
    if not script_path.exists():
        print(f"No existe {script_path}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(script_path.read_text(encoding="utf-8"))
    if args.profile:
        data["visual_profile"] = args.profile.strip()
    stem = script_path.stem
    out_stem = str(args.out_name or "").strip() or stem
    if not re.match(r"^[a-zA-Z0-9._-]+$", out_stem):
        print(f"--out-name inválido: {out_stem}", file=sys.stderr)
        sys.exit(1)
    text = str(data.get("script") or "").strip()
    if not text:
        print("El JSON no contiene texto en 'script'.", file=sys.stderr)
        sys.exit(1)

    voice = "es-MX-DaliaNeural"
    audio_mp3 = EXPORT_DIR / f"{stem}.mp3"
    vtt_file = EXPORT_DIR / f"{stem}.vtt"
    srt_file = EXPORT_DIR / f"{stem}.srt"
    ass_file = EXPORT_DIR / f"{stem}.ass"
    out_mp4 = EXPORT_DIR / f"{out_stem}.mp4"

    # Resolver edge-tts dentro de .venv/bin (funciona incluso desde systemd sin PATH de venv)
    venv_edge = ROOT / ".venv" / "bin" / "edge-tts"
    edge_tts_bin = str(venv_edge) if venv_edge.exists() else "edge-tts"

    tts_text = prepare_tts_text(text)

    # 1. Edge TTS con subtítulos EXACTOS del guion (cero errores fonéticos de Whisper base)
    if args.reuse_audio and audio_mp3.exists() and vtt_file.exists():
        print(f"==> Reutilizando audio/VTT existentes: {audio_mp3.name} + {vtt_file.name}", flush=True)
    else:
        run(
            [
                edge_tts_bin,
                "--voice", voice,
                f"--rate={args.rate}",
                "--text", tts_text,
                "--write-media", str(audio_mp3),
                "--write-subtitles", str(vtt_file),
            ],
            f"Generando voz + subtítulos exactos con Edge TTS ({voice})"
        )

    total_dur = get_audio_duration(audio_mp3)
    print(f"==> Duración de audio: {total_dur:.2f}s", flush=True)

    # 2. Construir SRT limpio + ASS estilo viral (respaldo FFmpeg)
    vtt_to_srt_and_ass(vtt_file, srt_file, ass_file, data, total_dur)

    # 3. Render 3D Raytraced Cinema (Blender 5.0.1 Cycles CPU + OIDN) o HyperFrames
    rendered_ok = False
    if args.engine == "blender3d" and shutil.which("blender"):
        b3d_dir = EXPORT_DIR / f"_b3d_{out_stem}"
        if b3d_dir.exists():
            shutil.rmtree(b3d_dir)
        b3d_dir.mkdir(parents=True, exist_ok=True)
        vtt_sents = parse_vtt_sentences(vtt_file)
        t_cta = None
        for st_s, _en_s, s_txt in vtt_sents:
            if re.search(r"escucha este m[oó]dulo|valida lo que aprendiste|certif[ií]cate como", s_txt, re.IGNORECASE):
                t_cta = round(float(st_s), 2)
                break
        if t_cta is None or t_cta < total_dur * 0.55 or t_cta > total_dur - 2.0:
            t_cta = round(total_dur * 0.84, 2)
        t1 = round(t_cta * 0.34, 2)
        t2 = round(t_cta * 0.68, 2)
        acts = [0.0, t1, t2, t_cta]
        b3d_fps = 24 if args.hybrid else (30 if args.fps > 30 else args.fps)
        b3d_samples = 16 if args.hybrid else args.samples
        b3d_res_scale = 67 if args.hybrid else 100

        sfx_events = [
            {"t": 0.04, "type": "boom", "vol": 0.62},
            {"t": round(max(0.1, t1 - 0.14), 3), "type": "whoosh", "vol": 0.42},
            {"t": round(t1, 3), "type": "laser", "vol": 0.36},
            {"t": round(max(0.1, t2 - 0.14), 3), "type": "whoosh", "vol": 0.42},
            {"t": round(t2, 3), "type": "sparkle", "vol": 0.38},
            {"t": round(t2 + 0.1, 3), "type": "impact", "vol": 0.40},
            {"t": round(max(0.1, t_cta - 0.55), 3), "type": "riser", "vol": 0.36},
            {"t": round(t_cta, 3), "type": "boom", "vol": 0.52},
            {"t": round(t_cta + 0.18, 3), "type": "chime", "vol": 0.44},
            {"t": round(t_cta + 0.36, 3), "type": "sparkle", "vol": 0.32},
        ]
        spec_path = b3d_dir / "spec.json"
        spec_path.write_text(json.dumps({
            "module_id": str(data.get("module_id") or "0.4"),
            "title": str(data.get("title") or ""),
            "duration": round(total_dur, 3),
            "fps": b3d_fps,
            "hybrid": bool(args.hybrid),
            "acts": acts,
            "events": sfx_events,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        raw_3d = b3d_dir / "raw_3d.mp4"
        if not (ROOT / "engine" / "assets" / "hdris" / "night_sky.hdr").exists():
            try:
                from fetch_assets import ensure_assets
                ensure_assets(verbose=True)
            except Exception as exc:
                print(f"==> AVISO: no se pudieron descargar assets CC0 ({exc}); usando fallback procedural.", flush=True)
        mode_lbl = "HÍBRIDO GPU 67% + CPU 24h Lanczos" if args.hybrid else "FULL 1080p"
        print(f"==> Renderizando 3D Cinema [{mode_lbl}] ({b3d_samples} TAA @ {b3d_fps}fps) -> {out_mp4.name}...", flush=True)
        b_script = (ROOT / args.blender_script).resolve()
        if not b_script.exists():
            b_script = ROOT / "engine" / "blender_cinema.py"
        b_cmd = [
            "blender", "-b", "--factory-startup",
            "--python", str(b_script),
            "--",
            "--spec", str(spec_path),
            "--out", str(raw_3d),
            "--fps", str(b3d_fps),
            "--samples", str(b3d_samples),
            "--res-scale", str(b3d_res_scale),
        ]
        b_proc = subprocess.run(b_cmd)
        frames_dir = raw_3d.with_suffix("")
        source_video_args: list[str] = []
        if b_proc.returncode == 0 and raw_3d.exists() and raw_3d.stat().st_size > 50000:
            source_video_args = ["-i", str(raw_3d)]
        elif b_proc.returncode == 0 and frames_dir.exists() and any(frames_dir.glob("frame_*.png")):
            source_video_args = ["-framerate", str(b3d_fps), "-i", str(frames_dir / "frame_%04d.png")]

        if source_video_args:
            overlay_ass = b3d_dir / "overlay.ass"
            build_blender3d_overlay_ass(vtt_file, overlay_ass, data, total_dur, acts)
            mixed_m4a = EXPORT_DIR / f"{out_stem}_mix.m4a"
            final_audio = mix_audio_with_sfx(audio_mp3, sfx_events, mixed_m4a, total_dur)
            pre_scale = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0," if args.hybrid else ""
            run(
                [
                    "ffmpeg", "-y",
                    *source_video_args,
                    "-i", str(final_audio),
                    "-filter_complex", f"[0:v]{pre_scale}format=gbrp,split[v1][v2];[v2]curves=all='0/0 0.58/0 1/1',gblur=sigma=20[gl];[v1][gl]blend=all_mode=screen:all_opacity=0.45,format=yuv420p,vignette=angle=PI/5,ass={overlay_ass}[vout]",
                    "-map", "[vout]", "-map", "1:a:0",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "copy" if final_audio == mixed_m4a else "aac",
                    *([] if final_audio == mixed_m4a else ["-b:a", "192k"]),
                    "-shortest",
                    str(out_mp4),
                ],
                f"Componiendo 3D Cinema [{mode_lbl}] + tipografía cinética + Heavy SFX"
            )
            mixed_m4a.unlink(missing_ok=True)
            shutil.rmtree(b3d_dir, ignore_errors=True)
            rendered_ok = True
            print(f"LISTO (Blender 3D Cinema): {out_mp4}", flush=True)
        else:
            print(f"==> AVISO: Blender salió con código {b_proc.returncode}; cayendo a HyperFrames.", flush=True)

    if not rendered_ok and args.engine in ("hyperframes", "blender3d"):
        hf_dir = EXPORT_DIR / f"_hf_{out_stem}"
        print(f"==> Construyendo composición HyperFrames en {hf_dir}...", flush=True)
        build_hyperframes_project(hf_dir, data, audio_mp3, vtt_file, total_dur, fps=args.fps)
        hf_env = os.environ.copy()
        hf_env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
        hf_env.setdefault("HYPERFRAMES_BROWSER_PATH", "/usr/bin/google-chrome")
        hf_cmd = [
            "npx", "--yes", "hyperframes", "render", str(hf_dir),
            "-o", str(out_mp4),
            "-f", str(args.fps),
            "-q", "standard",
        ]
        print(f"==> Ejecutando HyperFrames: {' '.join(hf_cmd)}", flush=True)
        hf_proc = subprocess.run(hf_cmd, env=hf_env)
        if hf_proc.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 10000:
            # gold_standard_v2: si existe intro3d_clean.mp4 + intro_hud.html, renderizar HUD transparente
            # y componer Acto 1 (3D real limpio + HUD/subtítulos uniformes) -> xfade -> Acto 2 (cartas oscuras)
            intro_meta_path = hf_dir / "intro_meta.json"
            if intro_meta_path.exists():
                meta = json.loads(intro_meta_path.read_text(encoding="utf-8"))
                intro_clean_p = Path(str(meta.get("intro3d_clean") or ""))
                hud_html_name = str(meta.get("intro_hud_html") or "intro_hud.html")
                t_split = float(meta.get("t_split") or 0.0)
                xf = float(meta.get("xfade") or 0.24)
                if intro_clean_p.exists() and intro_clean_p.stat().st_size > 50000 and t_split > 1.0:
                    hud_mov = hf_dir / "intro_hud.mov"
                    hud_cmd = [
                        "npx", "--yes", "hyperframes", "render", str(hf_dir),
                        "-c", hud_html_name,
                        "-o", str(hud_mov),
                        "-f", str(args.fps),
                        "--format", "mov",
                        "-q", "standard",
                    ]
                    print(f"==> Renderizando HUD transparente unificado (Acto 1): {' '.join(hud_cmd)}", flush=True)
                    hud_proc = subprocess.run(hud_cmd, env=hf_env)
                    if hud_proc.returncode != 0 or not hud_mov.exists() or hud_mov.stat().st_size < 10000:
                        print("==> ERROR: no se pudo renderizar intro_hud.mov con transparencia.", file=sys.stderr)
                        sys.exit(1)
                    t_act1 = t_split + xf
                    tmp_comp = EXPORT_DIR / f"{out_stem}_comp.mp4"
                    fc = (
                        f"[0:v]fps={args.fps},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                        f"tpad=stop_mode=clone:stop_duration=2,trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=rgba[bg1];"
                        f"[1:v]fps={args.fps},trim=0:{t_act1:.3f},setpts=PTS-STARTPTS,format=rgba[hud1];"
                        f"[bg1][hud1]overlay=0:0:shortest=1,format=yuv420p[act1];"
                        f"[2:v]fps={args.fps},trim=start={t_split:.3f},setpts=PTS-STARTPTS,format=yuv420p[act2];"
                        f"[act1][act2]xfade=transition=fade:duration={xf:.3f}:offset={t_split:.3f},format=yuv420p[vout]"
                    )
                    run(
                        [
                            "ffmpeg", "-y",
                            "-i", str(intro_clean_p),
                            "-i", str(hud_mov),
                            "-i", str(out_mp4),
                            "-filter_complex", fc,
                            "-map", "[vout]",
                            "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart",
                            str(tmp_comp),
                        ],
                        f"Componiendo Acto 1 3D limpio + HUD unificado ({t_split:.2f}s) -> Acto 2 cartas"
                    )
                    tmp_comp.replace(out_mp4)

            # Mezcla broadcast v3 Pro: Voz procesada + cama STEM con sidechain + SFX sincronizados
            events_path = hf_dir / "scene_events.json"
            sfx_events = []
            if events_path.exists():
                try:
                    sfx_events = json.loads(events_path.read_text(encoding="utf-8")).get("events") or []
                except Exception:
                    sfx_events = []
            mixed_m4a = EXPORT_DIR / f"{out_stem}_mix.m4a"
            final_audio = mix_audio_with_sfx(audio_mp3, sfx_events, mixed_m4a, total_dur)
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(out_mp4)],
                capture_output=True, text=True
            )
            if final_audio != audio_mp3 and final_audio.exists():
                print("==> Muxing video HyperFrames + audio broadcast SFX...", flush=True)
                tmp_mux = EXPORT_DIR / f"{out_stem}_mux.mp4"
                run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(out_mp4),
                        "-i", str(final_audio),
                        "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "copy",
                        "-movflags", "+faststart",
                        "-shortest",
                        str(tmp_mux),
                    ],
                    "Mezclando audio broadcast final"
                )
                tmp_mux.replace(out_mp4)
                final_audio.unlink(missing_ok=True)
            elif not probe.stdout.strip():
                print("==> HyperFrames MP4 sin audio; mezclando voz Edge TTS con FFmpeg...", flush=True)
                tmp_mux = EXPORT_DIR / f"{out_stem}_mux.mp4"
                run(
                    [
                        "ffmpeg", "-y",
                        "-i", str(out_mp4),
                        "-i", str(audio_mp3),
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart",
                        "-shortest",
                        str(tmp_mux),
                    ],
                    "Mezclando audio final"
                )
                tmp_mux.replace(out_mp4)
            rendered_ok = True
            shutil.rmtree(hf_dir, ignore_errors=True)
            print(f"LISTO (HyperFrames v3 Pro): {out_mp4}", flush=True)
        else:
            print(f"==> AVISO: HyperFrames salió con código {hf_proc.returncode}; usando fallback FFmpeg.", flush=True)

    if not rendered_ok:
        dur_safe = max(1.0, total_dur)
        filter_complex = (
            f"color=c=#090d16:s=1080x1920:r={args.fps}:d={dur_safe:.2f},"
            "drawgrid=w=64:h=64:t=1:c=0x1e293b@0.55,"
            "drawbox=x=0:y=0:w=1080:h=10:color=0x0f172a@0.9:t=fill,"
            f"drawbox=x=0:y=0:w='iw*t/{dur_safe:.2f}':h=10:color=0xfacc15@1.0:t=fill,"
            f"drawbox=x='120+80*sin(t*0.7)':y=620:w=840:h=4:color=0x38bdf8@0.35:t=fill,"
            f"drawbox=x='120-80*sin(t*0.7)':y=1300:w=840:h=4:color=0x6366f1@0.35:t=fill,"
            "vignette=angle=PI/4,"
            f"ass={ass_file}"
        )

        run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"color=c=#090d16:s=1080x1920:r={args.fps}:d={dur_safe:.2f}",
                "-i", str(audio_mp3),
                "-vf", filter_complex.split(",", 1)[1],
                "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                "-shortest",
                str(out_mp4),
            ],
            f"Renderizando reel viral 1080×1920 @ {args.fps}fps con FFmpeg (fallback)"
        )
        print(f"LISTO (FFmpeg): {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
