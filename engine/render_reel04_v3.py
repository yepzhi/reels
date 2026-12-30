#!/usr/bin/env python3
"""
engine/render_reel04_v3.py — Orquestador modular para Reel 0.4 "La brújula" (Rediseño A–K).
Modos:
  --mode animatic : Benchmark rápido de Escena F (tiempo + RAM pico) + 1 cuadro baja res
                    por cada escena A–K (animatic_A.png .. animatic_K.png) para aprobación.
  --mode full     : Renderiza cada escena A–K por separado (híbrido 67% @ 24fps/16TAA + Lanczos 24h),
                    une con transiciones suaves, mezcla audio documental (olas, clic brújula,
                    lápiz, campana suave) + subtítulos ASS en zona segura (sin URL duplicada).
"""
import argparse
import json
import re
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
SCENES_DIR = ROOT / "engine" / "scenes"
sys.path.insert(0, str(ROOT / "engine"))

from hyperframes_builder import parse_vtt_chunks
from sfx_engine import mix_audio_with_sfx
from timing import compute_reel04_timeline

SCENE_SCRIPTS = {
    "A": ("a_oceano.py", []),
    "B": ("a_oceano.py", []),
    "C": ("c_brujula.py", ["--part", "C"]),
    "D": ("c_brujula.py", ["--part", "D"]),
    "E": ("e_mesa.py", []),
    "F": ("f_metodo.py", []),
    "G": ("g_split.py", []),
    "H": ("h_instrumentos.py", []),
    "I": ("i_faro.py", []),
    "J": ("j_telefono.py", []),
    "K": ("k_cierre.py", []),
}


def run_scene_cmd(sid: str, spec_path: Path, out_path: Path, fps: int, samples: int,
                  res_scale: int, test_frame: int = -1, extra: list[str] | None = None) -> float:
    script, default_extra = SCENE_SCRIPTS[sid]
    sp = SCENES_DIR / script
    if sid == "G":
        cmd = [sys.executable, str(sp), "--spec", str(spec_path), "--out", str(out_path),
               "--fps", str(fps), "--test-frame", str(test_frame)]
    else:
        cmd = [
            "blender", "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(sp), "--",
            "--spec", str(spec_path), "--out", str(out_path),
            "--fps", str(fps), "--samples", str(samples), "--res-scale", str(res_scale),
            "--test-frame", str(test_frame), *default_extra, *(extra or []),
        ]
    t0 = time.time()
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"Escena {sid} falló con código {proc.returncode}")
    return time.time() - t0


def _mem_info_gb():
    try:
        txt = Path("/proc/meminfo").read_text()
        vals = {}
        for ln in txt.splitlines():
            p = ln.split(":")
            if len(p) == 2:
                vals[p[0].strip()] = int(p[1].strip().split()[0]) / (1024 * 1024)
        tot = vals.get("MemTotal", 0.0)
        avail = vals.get("MemAvailable", 0.0)
        return round(tot - avail, 2), round(tot, 2)
    except Exception:
        return 0.0, 0.0


def build_safe_zone_ass(vtt_path: Path, ass_path: Path, tl: dict):
    """
    Subtítulos palabra-por-palabra en ZONA SEGURA (subidos: MarginV=430, MarginR=135),
    etiquetas grandes >= 38 px (máximo 1 etiqueta limpia por escena), y UNA SOLA URL grande en K.
    """
    def sec_to_ass(t: float) -> str:
        t = max(0.0, float(t))
        hh = int(t // 3600)
        mm = int((t % 3600) // 60)
        ss = int(t % 60)
        cs = min(99, int(round((t - int(t)) * 100)))
        return f"{hh}:{mm:02d}:{ss:02d}.{cs:02d}"

    def esc(s: str) -> str:
        return str(s or "").replace("{", "(").replace("}", ")").replace("\n", " ")

    sc = tl["scenes"]
    fc = tl["cues"]["F"]
    t_url_start = max(sc["K"]["start_sec"] + 3.8, tl["cues"]["K"]["url"])
    end_ass = sec_to_ass(tl["total_dur"])

    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: TagCyan,Noto Sans,42,&H00080C18&,&H00080C18&,&H00D4B606&,&H00D4B606&,-1,0,0,0,100,100,2,0,3,16,0,8,70,130,210,1",
        "Style: TagYellow,Noto Sans,42,&H00080C18&,&H00080C18&,&H0015CCFA&,&H0015CCFA&,-1,0,0,0,100,100,2,0,3,16,0,8,70,130,210,1",
        "Style: TagCoral,Noto Sans,42,&H00FFFFFF&,&H00FFFFFF&,&H005E3FF4&,&H005E3FF4&,-1,0,0,0,100,100,2,0,3,16,0,8,70,130,210,1",
        "Style: TagMint,Noto Sans,42,&H00080C18&,&H00080C18&,&H0081B910&,&H0081B910&,-1,0,0,0,100,100,2,0,3,16,0,8,70,130,210,1",
        "Style: TitleBig,Noto Sans,56,&H00FFFFFF&,&H00FFFFFF&,&H00080C18&,&H80000000,-1,0,0,0,100,100,1,0,1,5,3,8,70,130,200,1",
        "Style: Caption,Noto Sans,52,&H00FFFFFF&,&H00FFFFFF&,&H00080C18&,&HBB000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,135,445,1",
        "Style: CtaTitle,Noto Sans,58,&H00FFFFFF&,&H00FFFFFF&,&H00070B14&,&HCC000000,-1,0,0,0,100,100,0,0,1,5,3,5,70,70,0,1",
        "Style: CtaUrl,Noto Sans,42,&H00070B14&,&H00070B14&,&H0015CCFA&,&H0015CCFA&,-1,0,0,0,100,100,1,0,3,18,0,2,80,80,710,1",
        "Style: CtaMeta,Noto Sans,25,&H00E2E8F0&,&H00E2E8F0&,&H00070B14&,&H00000000&,-1,0,0,0,100,100,1,0,1,3,2,2,60,60,615,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        # Etiqueta escolar colorida por etapa (1 a la vez, >= 42 px)
        f"Dialogue: 2,{sec_to_ass(sc['E']['start_sec'])},{sec_to_ass(sc['E']['end_sec'])},TitleBig,,0,0,0,,{{\\fad(200,200)}}MÉTODO CIENTÍFICO",
        f"Dialogue: 2,{sec_to_ass(fc['observacion'])},{sec_to_ass(fc['hipotesis'] - 0.05)},TagCyan,,0,0,0,,{{\\fad(120,120)}}  1 · OBSERVACIÓN  ",
        f"Dialogue: 2,{sec_to_ass(fc['hipotesis'])},{sec_to_ass(fc['experimentacion'] - 0.05)},TagYellow,,0,0,0,,{{\\fad(120,120)}}  2 · HIPÓTESIS  ",
        f"Dialogue: 2,{sec_to_ass(fc['experimentacion'])},{sec_to_ass(fc['validacion'] - 0.05)},TagCoral,,0,0,0,,{{\\fad(120,120)}}  3 · EXPERIMENTACIÓN  ",
        f"Dialogue: 2,{sec_to_ass(fc['validacion'])},{sec_to_ass(sc['F']['end_sec'])},TagMint,,0,0,0,,{{\\fad(120,120)}}  4 · VALIDACIÓN  ",
        # Cierre favorito restaurado (sin footer duplicado debajo)
        f"Dialogue: 3,{sec_to_ass(sc['K']['start_sec'])},{end_ass},CtaTitle,,0,0,0,,{{\\fad(300,150)\\pos(540,940)}}Certifícate como\\N{{\\c&H0015CCFA&}}JovenSTEM",
        f"Dialogue: 3,{sec_to_ass(sc['K']['start_sec'] + 0.15)},{end_ass},CtaUrl,,0,0,0,,{{\\fad(280,150)}}  jovenesstem.com ↗  ",
        f"Dialogue: 3,{sec_to_ass(sc['K']['start_sec'] + 0.25)},{end_ass},CtaMeta,,0,0,0,,{{\\fad(280,150)}}@jovenesstem · Bluebook · NGSS · CSTA · SEP CONOCER\\N{{\\c&H00FFE660&}}Creado por yepzhi.com",
    ]

    for ch in parse_vtt_chunks(vtt_path, group_size=4):
        st = max(0.0, min(tl["total_dur"] - 0.1, float(ch["start"])))
        en = max(st + 0.16, min(tl["total_dur"], float(ch["end"])))
        words = list(ch["words"])
        if not words:
            continue
        tot_c = max(1, sum(max(2, len(w)) for w in words))
        w_cur = st
        span = max(0.16, en - st)
        for wi, w in enumerate(words):
            w_dur = span * (max(2, len(w)) / tot_c)
            w_en = en if wi == len(words) - 1 else min(en, w_cur + w_dur)
            parts = []
            for j, tok in enumerate(words):
                et = esc(tok)
                if j == wi:
                    parts.append(r"{\c&H0015CCFA&\fscx112\fscy112\b1}" + et + r"{\c&H00FFFFFF&\fscx100\fscy100}")
                else:
                    parts.append(et)
            ass.append(f"Dialogue: 4,{sec_to_ass(w_cur)},{sec_to_ass(max(w_cur + 0.06, w_en))},Caption,,0,0,0,,{' '.join(parts)}")
            w_cur += w_dur

    ass_path.write_text("\n".join(ass) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["animatic", "full"], default="animatic")
    p.add_argument("--vtt", default=str(EXPORT_DIR / "0.4_reel1.vtt"))
    p.add_argument("--audio", default=str(EXPORT_DIR / "0.4_reel1.mp3"))
    p.add_argument("--out", default=str(EXPORT_DIR / "0.4_reel1_v3_redesign.mp4"))
    p.add_argument("--work-dir", default=str(EXPORT_DIR / "_v3_reel04"))
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--only", default="", help="Coma-separado de escenas ej. F,G")
    args = p.parse_args()

    vtt = Path(args.vtt)
    audio = Path(args.audio)
    work = Path(args.work_dir)
    work.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio)],
        capture_output=True, text=True, check=True,
    )
    total_dur = float(res.stdout.strip())
    tl = compute_reel04_timeline(vtt, total_dur=total_dur, fps=args.fps)
    (work / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build combined A+B spec
    sc = tl["scenes"]
    ab_spec = {
        "frame_count": sc["A"]["frame_count"] + sc["B"]["frame_count"],
        "split_local_frame": sc["A"]["frame_count"],
    }
    only = {s.strip().upper() for s in args.only.split(",") if s.strip()} if args.only else set("ABCDEFGHIJK")

    if args.mode == "animatic":
        anim_dir = work / "animatic"
        anim_dir.mkdir(parents=True, exist_ok=True)
        print("==> MODO ANIMATIC (baja res 540×960 @ 8 TAA) — benchmark Escena F primero")
        order = ["F", "G", "A", "B", "C", "D", "E", "H", "I", "J", "K"]
        for sid in order:
            if sid not in only:
                continue
            sp_json = work / f"spec_{sid}.json"
            if sid in ("A", "B"):
                sp_json.write_text(json.dumps(ab_spec), encoding="utf-8")
                tf = max(4, sc["A"]["frame_count"] // 2) if sid == "A" else sc["A"]["frame_count"] + max(4, sc["B"]["frame_count"] // 2)
            elif sid == "F":
                fc = tl["cues"]["F"]
                t0 = sc["F"]["start_sec"]
                local_cues = {k: max(1, int(round((v - t0) * args.fps))) for k, v in fc.items()}
                sp_json.write_text(json.dumps({"frame_count": sc["F"]["frame_count"], "local_cues": local_cues}), encoding="utf-8")
                # Show final wide shot of ALL 4 stations + cycle-back arrow
                tf = sc["F"]["frame_count"]
            else:
                sp_json.write_text(json.dumps(sc[sid]), encoding="utf-8")
                tf = max(6, int(sc[sid]["frame_count"] * 0.62))
                if sid == "K":
                    tf = max(10, int(sc[sid]["frame_count"] * 0.72))  # Muestra certificado tras flip
            out_png = anim_dir / f"animatic_{sid}.png"
            dt = run_scene_cmd(sid, sp_json, out_png, args.fps, samples=8, res_scale=50, test_frame=tf)
            used_gb, tot_gb = _mem_info_gb()
            print(f"  [OK] {out_png.name} · {dt:.1f}s · RAM sistema {used_gb}/{tot_gb} GiB", flush=True)
        print(f"ANIMATIC_READY: {anim_dir}")
        return

    # === MODO FULL ===
    segs_dir = work / "segments"
    segs_dir.mkdir(parents=True, exist_ok=True)
    seg_list: list[Path] = []
    # Combined A+B clip, then C..K
    render_plan = [("AB", "A"), ("C", "C"), ("D", "D"), ("E", "E"), ("F", "F"),
                   ("G", "G"), ("H", "H"), ("I", "I"), ("J", "J"), ("K", "K")]
    for seg_id, sid in render_plan:
        mp4 = segs_dir / f"seg_{seg_id}.mp4"
        seg_list.append(mp4)
        if mp4.exists() and mp4.stat().st_size > 40_000 and seg_id not in only and sid not in only:
            print(f"  [CACHE] {mp4.name}")
            continue
        sp_json = work / f"spec_{seg_id}.json"
        if seg_id == "AB":
            sp_json.write_text(json.dumps(ab_spec), encoding="utf-8")
        elif sid == "F":
            fc = tl["cues"]["F"]
            t0 = sc["F"]["start_sec"]
            local_cues = {k: max(1, int(round((v - t0) * args.fps))) for k, v in fc.items()}
            sp_json.write_text(json.dumps({"frame_count": sc["F"]["frame_count"], "local_cues": local_cues}), encoding="utf-8")
        else:
            sp_json.write_text(json.dumps(sc[sid]), encoding="utf-8")

        if sid == "G":
            run_scene_cmd("G", sp_json, mp4, args.fps, args.samples, args.res_scale, test_frame=-1)
        else:
            seq_base = work / f"png_{seg_id}"
            if seq_base.exists():
                shutil.rmtree(seq_base)
            dt = run_scene_cmd(sid, sp_json, seq_base.with_suffix(".png"), args.fps, args.samples, args.res_scale, test_frame=-1)
            used_gb, tot_gb = _mem_info_gb()
            print(f"  [BLENDER OK] {seg_id} · {dt:.1f}s · RAM {used_gb}/{tot_gb} GiB", flush=True)
            # Upscale Lanczos + subtle unsharp -> segment MP4
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-framerate", str(args.fps),
                    "-i", str(seq_base / "frame_%04d.png"),
                    "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,format=yuv420p",
                    "-c:v", "libx264", "-crf", "17", "-preset", "fast",
                    str(mp4),
                ],
                check=True,
            )
            shutil.rmtree(seq_base, ignore_errors=True)

    # Concat all 10 segments seamlessly
    concat_txt = work / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_list) + "\n", encoding="utf-8")
    raw_concat = work / "raw_concat.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_concat)],
        check=True,
    )

    # Build documentary SFX events (olas/viento, clic brújula, lápiz, campana suave — menos booms!)
    sfx_events = [
        {"t": 0.05, "type": "ocean_wind", "vol": 0.34},
        {"t": 5.5, "type": "ocean_wind", "vol": 0.28},
        {"t": round(tl["cues"]["C_click"], 3), "type": "compass_click", "vol": 0.65},
        {"t": round(sc["D"]["start_sec"], 3), "type": "whoosh", "vol": 0.28},
        {"t": round(sc["E"]["start_sec"], 3), "type": "whoosh", "vol": 0.26},
        {"t": round(tl["cues"]["F"]["observacion"], 3), "type": "tick", "vol": 0.32},
        {"t": round(tl["cues"]["F"]["hipotesis"], 3), "type": "pencil_write", "vol": 0.48},
        {"t": round(tl["cues"]["F"]["experimentacion"], 3), "type": "pop", "vol": 0.30},
        {"t": round(tl["cues"]["F"]["validacion"], 3), "type": "soft_bell", "vol": 0.52},
        {"t": round(sc["G"]["start_sec"], 3), "type": "whoosh", "vol": 0.26},
        {"t": round(sc["G"]["start_sec"] + 1.4, 3), "type": "soft_bell", "vol": 0.40},
        {"t": round(sc["H"]["start_sec"] + 0.8, 3), "type": "whoosh", "vol": 0.30},
        {"t": round(sc["I"]["start_sec"], 3), "type": "ocean_wind", "vol": 0.22},
        {"t": round(sc["J"]["start_sec"], 3), "type": "pop", "vol": 0.32},
        {"t": round(sc["K"]["start_sec"] + 2.5, 3), "type": "soft_bell", "vol": 0.50},
    ]
    mixed_m4a = work / "audio_doc_mix.m4a"
    final_audio = mix_audio_with_sfx(audio, sfx_events, mixed_m4a, total_dur, pad_vol=0.055)

    # Safe-zone ASS subtitles + labels + single URL
    ass_path = work / "overlay_v3.ass"
    build_safe_zone_ass(vtt, ass_path, tl)

    out_mp4 = Path(args.out)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_concat), "-i", str(final_audio),
            "-filter_complex",
            f"[0:v]format=gbrp,split[v1][v2];[v2]curves=all='0/0 0.65/0 1/1',gblur=sigma=16[gl];"
            f"[v1][gl]blend=all_mode=screen:all_opacity=0.22,format=yuv420p,vignette=angle=PI/6,ass={ass_path}[vout]",
            "-map", "[vout]", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "copy" if final_audio == mixed_m4a else "aac",
            "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    print(f"REEL04_V3_OK: {out_mp4}")

    # Create ~10 MB 2-pass copy automatically
    out_10 = out_mp4.with_name(out_mp4.stem + "_10mb.mp4")
    log_p = work / "ff2pass_v3"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-c:v", "libx264", "-preset", "slow",
         "-b:v", "1460k", "-maxrate", "2200k", "-bufsize", "3000k", "-pix_fmt", "yuv420p",
         "-pass", "1", "-passlogfile", str(log_p), "-an", "-f", "mp4", "/dev/null"],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-c:v", "libx264", "-preset", "slow",
         "-b:v", "1460k", "-maxrate", "2200k", "-bufsize", "3000k", "-pix_fmt", "yuv420p",
         "-pass", "2", "-passlogfile", str(log_p), "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", str(out_10)],
        check=True,
    )
    print(f"REEL04_V3_10MB_OK: {out_10}")


if __name__ == "__main__":
    main()
