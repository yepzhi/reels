#!/usr/bin/env python3
"""
engine/timing.py — Lector de VTT real -> ventanas de cuadros exactas (24 fps) para escenas A–K.
No usa segundos fijos: divide proporcionalmente por palabra dentro de cada bloque VTT
para sincronizar cada sustantivo clave (brújula, observación, hipótesis, experimentación,
validación, parece/comprobar, rumores, YouTube, tutor de IA, certificado).
"""
import json
import re
import unicodedata
from pathlib import Path


def _norm(text: str) -> str:
    s = unicodedata.normalize("NFKD", text.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def _ts_to_sec(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 3:
        hh, mm, ss = parts
        return int(hh) * 3600 + int(mm) * 60 + float(ss)
    if len(parts) == 2:
        mm, ss = parts
        return int(mm) * 60 + float(ss)
    return float(ts)


def parse_vtt_entries(vtt_path: Path) -> list[dict]:
    raw = Path(vtt_path).read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", raw.strip())
    entries = []
    for blk in blocks:
        lines = [l.strip() for l in blk.splitlines() if l.strip()]
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        m = re.match(r"(\d{1,2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[.,]\d{3})", tline)
        if not m:
            continue
        idx = lines.index(tline)
        text = " ".join(lines[idx + 1:]).strip()
        if not text:
            continue
        s = _ts_to_sec(m.group(1))
        e = _ts_to_sec(m.group(2))
        entries.append({"start": s, "end": e, "text": text, "norm": _norm(text)})
    return entries


def word_time(entry: dict, phrase: str, fallback_frac: float = 0.0) -> float:
    """Devuelve el segundo estimado donde aparece `phrase` dentro de `entry` (por peso de caracteres)."""
    words = entry["text"].split()
    if not words:
        return entry["start"]
    norm_words = [_norm(w) for w in words]
    target = _norm(phrase).split()
    hit_idx = None
    if target:
        t0 = target[0]
        for i, nw in enumerate(norm_words):
            if t0 in nw:
                hit_idx = i
                break
    dur = max(0.2, entry["end"] - entry["start"])
    if hit_idx is None:
        return round(entry["start"] + dur * fallback_frac, 3)
    weights = [max(2, len(nw)) for nw in norm_words]
    total_w = max(1, sum(weights))
    before = sum(weights[:hit_idx])
    return round(entry["start"] + dur * (before / total_w), 3)


def compute_reel04_timeline(vtt_path: Path, total_dur: float | None = None, fps: int = 24) -> dict:
    entries = parse_vtt_entries(vtt_path)
    if not entries:
        raise RuntimeError(f"VTT vacío o inválido: {vtt_path}")
    dur = float(total_dur) if total_dur else max(e["end"] for e in entries)

    def find_entry(substr: str, default_idx: int) -> dict:
        ns = _norm(substr)
        for e in entries:
            if ns in e["norm"]:
                return e
        return entries[min(default_idx, len(entries) - 1)]

    e_a = find_entry("oceano", 0)
    e_b = find_entry("termina el agua", 1)
    e_c = find_entry("brujula en tu mano", 2)
    e_e = find_entry("metodo cientifico", 3)
    e_f = find_entry("observacion", 4)
    e_h = find_entry("ritual aburrido", 5)
    e_j = find_entry("youtube", 6)
    e_k = find_entry("valida lo que aprendiste", 7)

    # Cortes exactos derivados de palabras del VTT
    t_a0 = 0.0
    t_b0 = round(e_b["start"], 3)
    t_c0 = round(e_c["start"], 3)
    t_d0 = word_time(e_c, "no revela", 0.42)
    t_e0 = round(e_e["start"], 3)
    t_f0 = round(e_f["start"], 3)
    t_g0 = word_time(e_f, "separa", 0.56)
    t_h0 = round(e_h["start"], 3)
    t_i0 = word_time(e_h, "perderse", 0.55)
    t_j0 = round(e_j["start"], 3)
    t_k0 = round(e_k["start"], 3)
    t_end = round(max(dur, e_k["end"] + 0.05), 3)

    # Cues internos de Escena F (cada etapa entra exactamente al decirse su nombre)
    f_cues = {
        "observacion": word_time(e_f, "observacion", 0.14),
        "hipotesis": word_time(e_f, "hipotesis", 0.28),
        "experimentacion": word_time(e_f, "experimentacion", 0.40),
        "validacion": word_time(e_f, "validacion", 0.50),
        "ciclo_end": t_g0,
    }
    # Cues internos de Escena G (Parece vs Se comprueba)
    g_cues = {
        "parece": word_time(e_f, "parece", 0.65),
        "comprobar": word_time(e_f, "comprobar", 0.86),
    }
    # Cues internos de Escena H / I / K
    h_cues = {
        "ritual": word_time(e_h, "ritual", 0.08),
        "herramienta": word_time(e_h, "herramienta", 0.40),
    }
    i_cues = {
        "oscuridad": word_time(e_h, "oscuridad", 0.65),
        "rumores": word_time(e_h, "rumores", 0.80),
        "suposiciones": word_time(e_h, "suposiciones", 0.90),
    }
    k_cues = {
        "tutor": word_time(e_k, "tutor", 0.52),
        "certificate": word_time(e_k, "certificate", 0.28),
        "url": word_time(e_k, "jovenes", 0.72),
    }

    bounds = [
        ("A", t_a0, t_b0, "Océano a medianoche y silueta"),
        ("B", t_b0, t_c0, "Niebla borra el horizonte"),
        ("C", t_c0, t_d0, "Mano + brújula de latón"),
        ("D", t_d0, t_e0, "Carta náutica y rumbo punteado"),
        ("E", t_e0, t_f0, "Brújula → mesa de laboratorio"),
        ("F", t_f0, t_g0, "4 etapas: plantas con música"),
        ("G", t_g0, t_h0, "Split screen: PARECE vs SE COMPRUEBA"),
        ("H", t_h0, t_i0, "Pizarrón → instrumentos reales"),
        ("I", t_i0, t_j0, "Barco, rumores y haz de faro"),
        ("J", t_j0, t_k0, "Teléfono con miniatura YouTube"),
        ("K", t_k0, t_end, "Tutor IA → Certificado MUESTRA → URL"),
    ]

    scenes = {}
    cursor = 0
    total_frames = max(11, int(round(t_end * fps)))
    for idx, (sid, ts, te, label) in enumerate(bounds):
        end_f = total_frames if idx == len(bounds) - 1 else max(cursor + 6, int(round(te * fps)))
        scenes[sid] = {
            "id": sid,
            "label": label,
            "start_sec": round(ts, 3),
            "end_sec": round(te, 3),
            "start_frame": cursor + 1,
            "end_frame": end_f,
            "frame_count": max(1, end_f - cursor),
            "duration_sec": round(max(0.25, te - ts), 3),
        }
        cursor = end_f

    return {
        "vtt": str(vtt_path),
        "fps": fps,
        "total_dur": t_end,
        "total_frames": total_frames,
        "scenes": scenes,
        "cues": {
            "F": f_cues,
            "G": g_cues,
            "H": h_cues,
            "I": i_cues,
            "K": k_cues,
            "C_click": round(t_c0 + 0.42, 3),
            "E_orbit": round(t_e0, 3),
        },
        "entries": entries,
    }


if __name__ == "__main__":
    import sys
    vp = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("exportar/0.4_reel1.vtt")
    tl = compute_reel04_timeline(vp)
    print(json.dumps({"total_dur": tl["total_dur"], "total_frames": tl["total_frames"], "scenes": tl["scenes"], "cues": tl["cues"]}, ensure_ascii=False, indent=2))
