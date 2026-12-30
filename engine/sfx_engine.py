#!/usr/bin/env python3
"""
Motor procedural de SFX libres de derechos + mezcla broadcast para Reels v3 Pro.
- Sintetiza y cachea archivos WAV 48 kHz estéreo en engine/sfx/ usando solo stdlib
  (sin dependencias pip adicionales).
- Mezcla voz Edge TTS con cadena broadcast (highpass + compressor + limiter),
  cama musical STEM ambient con sidechain ducking bajo la voz, y SFX sincronizados
  a las transiciones y apariciones de tarjetas.
"""
import math
import random
import struct
import subprocess
import wave
from pathlib import Path

SFX_DIR = Path(__file__).resolve().parent / "sfx"
SR = 48000


def _write_stereo_wav(path: Path, left: list[float], right: list[float] | None = None) -> None:
    if right is None:
        right = left
    n = min(len(left), len(right))
    buf = bytearray(n * 4)
    for i in range(n):
        lv = max(-0.98, min(0.98, left[i]))
        rv = max(-0.98, min(0.98, right[i]))
        struct.pack_into("<hh", buf, i * 4, int(lv * 32767.0), int(rv * 32767.0))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(buf))


def _gen_whoosh(path: Path) -> None:
    """Barrido suave de ruido filtrado (~0.32 s) para transiciones de escena."""
    dur = 0.32
    n = int(SR * dur)
    rng = random.Random(42)
    lp_l, lp_r = 0.0, 0.0
    hp_l, hp_r = 0.0, 0.0
    left, right = [], []
    for i in range(n):
        t = i / max(1, n - 1)
        env = math.sin(math.pi * t) ** 1.6
        # Frecuencia de corte sube y baja suavemente (simula paso de aire)
        alpha = 0.02 + 0.16 * (math.sin(math.pi * t) ** 1.3)
        nl = rng.uniform(-1.0, 1.0)
        nr = rng.uniform(-1.0, 1.0)
        lp_l += alpha * (nl - lp_l)
        lp_r += alpha * (nr - lp_r)
        hp_l += 0.008 * (lp_l - hp_l)
        hp_r += 0.008 * (lp_r - hp_r)
        body = math.sin(2.0 * math.pi * (95.0 + 180.0 * t) * (i / SR)) * 0.12
        left.append(((lp_l - hp_l) * 0.72 + body) * env * 0.55)
        right.append(((lp_r - hp_r) * 0.72 + body) * env * 0.55)
    _write_stereo_wav(path, left, right)


def _gen_pop(path: Path) -> None:
    """Impacto cálido descendente 520 Hz -> 180 Hz (~0.14 s) para tarjetas/cifras."""
    dur = 0.14
    n = int(SR * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        freq = 180.0 + 340.0 * math.exp(-tn * 9.0)
        phase += 2.0 * math.pi * freq / SR
        att = min(1.0, t / 0.004)
        dec = math.exp(-tn * 8.5)
        sig = (math.sin(phase) + 0.18 * math.sin(2.0 * phase)) * att * dec * 0.42
        out.append(sig)
    _write_stereo_wav(path, out)


def _gen_tick(path: Path) -> None:
    """Click UI tecnológico ultra sutil (~0.06 s) para elementos en cascada."""
    dur = 0.06
    n = int(SR * dur)
    phase = 0.0
    out = []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        freq = 900.0 + 700.0 * math.exp(-tn * 16.0)
        phase += 2.0 * math.pi * freq / SR
        att = min(1.0, t / 0.002)
        dec = math.exp(-tn * 14.0)
        out.append(math.sin(phase) * att * dec * 0.24)
    _write_stereo_wav(path, out)


def _gen_riser(path: Path) -> None:
    """Swell armónico ascendente suave (~0.55 s) previo al CTA final."""
    dur = 0.55
    n = int(SR * dur)
    rng = random.Random(101)
    p1 = p2 = 0.0
    lp = 0.0
    left, right = [], []
    for i in range(n):
        tn = i / max(1, n - 1)
        f1 = 220.0 + 440.0 * (tn ** 1.7)
        f2 = f1 * 1.5
        p1 += 2.0 * math.pi * f1 / SR
        p2 += 2.0 * math.pi * f2 / SR
        env = (tn ** 1.9) * math.sin(math.pi * min(1.0, (1.0 - tn) * 14.0)) if tn > 0.928 else (tn ** 1.9)
        lp += (0.015 + 0.09 * tn) * (rng.uniform(-1.0, 1.0) - lp)
        base = (math.sin(p1) * 0.45 + math.sin(p2) * 0.25) * env * 0.28
        left.append(base + lp * env * 0.14)
        right.append(base * 0.96 - lp * env * 0.11)
    _write_stereo_wav(path, left, right)


def _gen_chime(path: Path) -> None:
    """Acorde brillante maj9 (C5 + E5 + G5 + D6, ~0.45 s) para insignia CTA."""
    dur = 0.45
    n = int(SR * dur)
    freqs = [(523.25, 0.30, 0.0), (659.25, 0.24, 0.03), (783.99, 0.22, 0.06), (1174.66, 0.16, 0.09)]
    left, right = [], []
    for i in range(n):
        t = i / SR
        sl = sr_val = 0.0
        for idx, (f, amp, delay) in enumerate(freqs):
            td = t - delay
            if td < 0.0:
                continue
            env = min(1.0, td / 0.008) * math.exp(-td * 7.2)
            v = (math.sin(2.0 * math.pi * f * td) + 0.12 * math.sin(4.0 * math.pi * f * td)) * env * amp
            pan = -0.35 + (idx / 3.0) * 0.7
            sl += v * (0.5 - pan * 0.4)
            sr_val += v * (0.5 + pan * 0.4)
        left.append(sl * 0.55)
        right.append(sr_val * 0.55)
    _write_stereo_wav(path, left, right)


def _gen_bg_stem_pad(path: Path) -> None:
    """Pad synth dark-ambient STEM en loop perfecto de 32 s (Dm -> F -> C -> Am)."""
    dur = 32.0
    n = int(SR * dur)
    # Progresión suave 4 acordes x 8s (frecuencias exactas en Hz múltiplos suaves de ciclo)
    chords = [
        (146.83, 220.00, 261.63, 329.63),  # Dm7
        (174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (130.81, 196.00, 246.94, 293.66),  # Cmaj9
        (110.00, 164.81, 196.00, 261.63),  # Am7
    ]
    seg_n = n // len(chords)
    fade_n = int(SR * 2.2)
    left = [0.0] * n
    right = [0.0] * n

    def _tri(phase: float) -> float:
        return (2.0 / math.pi) * math.asin(math.sin(phase))

    for ci, chord in enumerate(chords):
        start_i = ci * seg_n
        # Extiende para crossfade circular limpio entre acordes
        total_seg = seg_n + fade_n
        for k in range(total_seg):
            idx = (start_i + k) % n
            t = k / SR
            if k < fade_n:
                env = 0.5 - 0.5 * math.cos(math.pi * (k / fade_n))
            elif k >= seg_n:
                env = 0.5 + 0.5 * math.cos(math.pi * ((k - seg_n) / fade_n))
            else:
                env = 1.0
            lfo = 0.78 + 0.22 * math.sin(2.0 * math.pi * (t / 8.0))
            sl = sr_val = 0.0
            for fi, f in enumerate(chord):
                det = 1.0 + (0.0018 if fi % 2 == 0 else -0.0018)
                w1 = math.sin(2.0 * math.pi * f * t)
                w2 = _tri(2.0 * math.pi * (f * det) * t)
                # Suave sub-armónico solo en la tónica
                sub = math.sin(2.0 * math.pi * (f * 0.5) * t) * 0.28 if fi == 0 else 0.0
                v = (w1 * 0.62 + w2 * 0.20 + sub) * (0.28 / len(chord))
                sl += v * (1.05 if fi % 2 == 0 else 0.85)
                sr_val += v * (0.85 if fi % 2 == 0 else 1.05)
            left[idx] += sl * env * lfo
            right[idx] += sr_val * env * lfo

    # Suavizado paso-bajo simple (1-polo) para calidez sedosa sin asperezas
    lp_l = lp_r = 0.0
    alpha = 0.08
    for i in range(n):
        lp_l += alpha * (left[i] - lp_l)
        lp_r += alpha * (right[i] - lp_r)
        left[i] = lp_l * 0.72
        right[i] = lp_r * 0.72

    _write_stereo_wav(path, left, right)


def _gen_impact(path: Path) -> None:
    """Sub-bass cinematográfico suave (~0.38 s) para Hook y transiciones clave."""
    dur = 0.38
    n = int(SR * dur)
    rng = random.Random(77)
    phase = 0.0
    lp = 0.0
    out = []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        freq = 42.0 + 78.0 * math.exp(-tn * 10.5)
        phase += 2.0 * math.pi * freq / SR
        att = min(1.0, t / 0.005)
        dec = math.exp(-tn * 6.2)
        sub = math.sin(phase) * 0.72 + math.sin(phase * 0.5) * 0.16
        # Transiente de aire muy breve en los primeros 40 ms
        nz = rng.uniform(-1.0, 1.0)
        lp += 0.12 * (nz - lp)
        hit = lp * math.exp(-tn * 28.0) * 0.24
        out.append((sub + hit) * att * dec * 0.62)
    _write_stereo_wav(path, out)


def _gen_boom(path: Path) -> None:
    """Sub-drop cinematográfico de tráiler (~0.75 s): 95 Hz -> 32 Hz + saturación cálida."""
    dur = 0.75
    n = int(SR * dur)
    rng = random.Random(303)
    phase = 0.0
    lp = 0.0
    out = []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        freq = 32.0 + 63.0 * math.exp(-tn * 6.8)
        phase += 2.0 * math.pi * freq / SR
        att = min(1.0, t / 0.008)
        dec = math.exp(-tn * 3.8)
        raw_sub = math.sin(phase) * 0.95 + math.sin(phase * 2.0) * 0.22
        sat = math.tanh(raw_sub * 1.45)
        nz = rng.uniform(-1.0, 1.0)
        lp += 0.08 * (nz - lp)
        air = lp * math.exp(-tn * 14.0) * 0.26
        out.append((sat * 0.80 + air) * att * dec * 0.78)
    _write_stereo_wav(path, out)


def _gen_laser(path: Path) -> None:
    """Barrido sci-fi resonante (~0.36 s): 2400 Hz -> 260 Hz con amplitud estéreo."""
    dur = 0.36
    n = int(SR * dur)
    p_l = p_r = 0.0
    left, right = [], []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        f = 260.0 + 2140.0 * math.exp(-tn * 7.2)
        p_l += 2.0 * math.pi * f / SR
        p_r += 2.0 * math.pi * (f * 1.012) / SR
        env = min(1.0, t / 0.005) * math.exp(-tn * 5.8)
        vl = (math.sin(p_l) * 0.65 + math.sin(2.0 * p_l) * 0.20) * env * 0.34
        vr = (math.sin(p_r) * 0.65 + math.sin(2.0 * p_r) * 0.20) * env * 0.34
        left.append(vl)
        right.append(vr)
    _write_stereo_wav(path, left, right)


def _gen_sparkle(path: Path) -> None:
    """Arpegio cristalino brillante (~0.52 s): C6 E6 G6 B6 D7."""
    dur = 0.52
    n = int(SR * dur)
    notes = [
        (1046.50, 0.00, 0.24),
        (1318.51, 0.04, 0.22),
        (1567.98, 0.08, 0.20),
        (1975.53, 0.12, 0.18),
        (2349.32, 0.16, 0.16),
    ]
    left, right = [], []
    for i in range(n):
        t = i / SR
        sl = sr_v = 0.0
        for idx, (f, dly, amp) in enumerate(notes):
            td = t - dly
            if td < 0.0:
                continue
            env = min(1.0, td / 0.005) * math.exp(-td * 8.4)
            v = (math.sin(2.0 * math.pi * f * td) + 0.16 * math.sin(4.0 * math.pi * f * td)) * env * amp
            pan = -0.5 + (idx / 4.0) * 1.0
            sl += v * (0.5 - pan * 0.38)
            sr_v += v * (0.5 + pan * 0.38)
        left.append(sl * 0.62)
        right.append(sr_v * 0.62)
    _write_stereo_wav(path, left, right)


def _gen_ocean_wind(path: Path) -> None:
    """Ambiente suave de olas rompiendo + viento nocturno (~6.0 s loopable)."""
    dur = 6.0
    n = int(SR * dur)
    rng = random.Random(512)
    lp_l = lp_r = 0.0
    b_l = b_r = 0.0
    left, right = [], []
    for i in range(n):
        t = i / SR
        swell = 0.48 + 0.52 * (0.5 - 0.5 * math.cos(2.0 * math.pi * (t / 6.0)))
        swell2 = 0.72 + 0.28 * math.sin(2.0 * math.pi * (t / 2.9 + 0.6))
        nl = rng.uniform(-1.0, 1.0)
        nr = rng.uniform(-1.0, 1.0)
        # Brownish low ocean body
        b_l = 0.985 * b_l + 0.035 * nl
        b_r = 0.985 * b_r + 0.035 * nr
        # Soft wind hiss
        alpha = 0.015 + 0.045 * swell
        lp_l += alpha * (nl - lp_l)
        lp_r += alpha * (nr - lp_r)
        env = min(1.0, t / 0.35, (dur - t) / 0.45)
        left.append((b_l * 1.15 * swell2 + lp_l * 0.28 * swell) * env * 0.58)
        right.append((b_r * 1.15 * swell2 + lp_r * 0.28 * swell) * env * 0.58)
    _write_stereo_wav(path, left, right)


def _gen_compass_click(path: Path) -> None:
    """Clic metálico nítido de tapa/seguro de brújula de latón (~0.12 s)."""
    dur = 0.12
    n = int(SR * dur)
    rng = random.Random(707)
    out = []
    for i in range(n):
        t = i / SR
        tn = i / max(1, n - 1)
        # Transiente metálico doble (pestillo + bisagra)
        c1 = (math.sin(2.0 * math.pi * 2480.0 * t) * 0.45 + math.sin(2.0 * math.pi * 3920.0 * t) * 0.30) * math.exp(-t * 95.0)
        t2 = max(0.0, t - 0.022)
        c2 = (math.sin(2.0 * math.pi * 1720.0 * t2) * 0.35 + math.sin(2.0 * math.pi * 3140.0 * t2) * 0.22) * math.exp(-t2 * 70.0) if t >= 0.022 else 0.0
        nz = rng.uniform(-1.0, 1.0) * math.exp(-tn * 36.0) * 0.18
        out.append((c1 + c2 + nz) * 0.65)
    _write_stereo_wav(path, out)


def _gen_pencil_write(path: Path) -> None:
    """Trazos suaves de lápiz sobre papel de cuaderno (~0.65 s)."""
    dur = 0.65
    n = int(SR * dur)
    rng = random.Random(818)
    hp = lp = 0.0
    left, right = [], []
    # 3 trazos cortos de escritura
    strokes = [(0.02, 0.18), (0.23, 0.40), (0.44, 0.62)]
    for i in range(n):
        t = i / SR
        env = 0.0
        for s0, s1 in strokes:
            if s0 <= t <= s1:
                u = (t - s0) / (s1 - s0)
                env = max(env, math.sin(math.pi * u) ** 0.75)
        nz = rng.uniform(-1.0, 1.0)
        hp = 0.72 * (hp + nz - (lp))
        lp = nz
        grain = 0.65 + 0.35 * math.sin(2.0 * math.pi * 24.0 * t)
        sig = hp * env * grain * 0.22
        left.append(sig * 0.92)
        right.append(sig * 1.04)
    _write_stereo_wav(path, left, right)


def _gen_soft_bell(path: Path) -> None:
    """Campana cálida académica (~1.15 s) para validación y cierre documental."""
    dur = 1.15
    n = int(SR * dur)
    partials = [(587.33, 0.42, 3.2), (1174.66, 0.22, 4.8), (1760.0, 0.10, 6.8), (2349.32, 0.05, 8.5)]
    left, right = [], []
    for i in range(n):
        t = i / SR
        att = min(1.0, t / 0.006)
        sl = sr_v = 0.0
        for idx, (f, amp, dec) in enumerate(partials):
            v = math.sin(2.0 * math.pi * f * t) * math.exp(-t * dec) * amp * att
            sl += v * (1.0 if idx % 2 == 0 else 0.90)
            sr_v += v * (0.90 if idx % 2 == 0 else 1.0)
        left.append(sl * 0.58)
        right.append(sr_v * 0.58)
    _write_stereo_wav(path, left, right)


def ensure_sfx_assets() -> dict[str, Path]:
    """Garantiza que existan los 14 WAV 48 kHz estéreo cacheados en engine/sfx/."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    generators = {
        "whoosh": _gen_whoosh,
        "pop": _gen_pop,
        "tick": _gen_tick,
        "riser": _gen_riser,
        "chime": _gen_chime,
        "impact": _gen_impact,
        "boom": _gen_boom,
        "laser": _gen_laser,
        "sparkle": _gen_sparkle,
        "bg_stem_pad": _gen_bg_stem_pad,
        "ocean_wind": _gen_ocean_wind,
        "compass_click": _gen_compass_click,
        "pencil_write": _gen_pencil_write,
        "soft_bell": _gen_soft_bell,
    }
    paths: dict[str, Path] = {}
    for name, fn in generators.items():
        p = SFX_DIR / f"{name}.wav"
        if not p.exists() or p.stat().st_size < 1024:
            fn(p)
        paths[name] = p
    return paths


def _has_sidechain_filter() -> bool:
    try:
        res = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, timeout=5)
        return "sidechaincompress" in (res.stdout or "")
    except Exception:
        return False


def mix_audio_with_sfx(
    voice_mp3: Path,
    events: list[dict],
    out_m4a: Path,
    total_dur: float,
    pad_vol: float = 0.105,
) -> Path:
    """
    Mezcla voz Edge TTS + pad ambiental duckeado + SFX sincronizados a eventos.
    Devuelve out_m4a si tiene éxito; en caso de fallo, devuelve voice_mp3 sin abortar el render.
    """
    try:
        assets = ensure_sfx_assets()
        dur = max(2.0, float(total_dur))
        allowed = (
            "whoosh", "pop", "tick", "riser", "chime", "impact", "boom", "laser", "sparkle",
            "ocean_wind", "compass_click", "pencil_write", "soft_bell",
        )
        valid_events = []
        for ev in events or []:
            etype = str(ev.get("type") or "").strip().lower()
            if etype not in allowed:
                continue
            t = float(ev.get("t", 0.0))
            if t < 0.0 or t > dur - 0.05:
                continue
            vol = max(0.05, min(0.95, float(ev.get("vol", 0.42))))
            valid_events.append((t, etype, vol))
        # Ordenar y limitar a 24 eventos para mantener FFmpeg rápido y limpio
        valid_events.sort(key=lambda x: x[0])
        valid_events = valid_events[:24]

        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(voice_mp3)]
        cmd.extend(["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(assets["bg_stem_pad"])])
        for _t, etype, _vol in valid_events:
            cmd.extend(["-i", str(assets[etype])])

        fade_out_st = max(0.5, dur - 1.2)
        filters = [
            "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            "highpass=f=80,"
            "acompressor=threshold=-18dB:ratio=3:attack=8:release=120,"
            "alimiter=limit=0.95,"
            "asplit=2[v_main][v_sc]"
        ]

        if _has_sidechain_filter():
            filters.append(
                f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"volume={pad_vol:.3f},afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=1.2[bg_raw]"
            )
            filters.append(
                "[bg_raw][v_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=20:release=260[bg_duck]"
            )
        else:
            filters.append(
                f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"volume={pad_vol * 0.65:.3f},afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=1.2[bg_duck]"
            )
            filters.append("[v_sc]anullsink")

        mix_inputs = ["[v_main]", "[bg_duck]"]
        for i, (t, _etype, vol) in enumerate(valid_events):
            inp_idx = 2 + i
            ms = int(round(t * 1000.0))
            label = f"[sfx{i}]"
            filters.append(
                f"[{inp_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"adelay={ms}|{ms},volume={vol:.3f}{label}"
            )
            mix_inputs.append(label)

        filters.append(
            f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0,"
            f"alimiter=limit=0.96[aout]"
        )

        cmd.extend([
            "-filter_complex", ";".join(filters),
            "-map", "[aout]",
            "-t", f"{dur:.3f}",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
            "-ac", "2",
            str(out_m4a),
        ])

        subprocess.run(cmd, check=True)
        if out_m4a.exists() and out_m4a.stat().st_size > 10000:
            print(f"==> Audio broadcast mezclado ({len(valid_events)} SFX + pad con sidechain): {out_m4a.name}", flush=True)
            return out_m4a
    except Exception as exc:
        print(f"==> AVISO: fallo mezcla SFX ({exc}); usando voz limpia.", flush=True)
    return voice_mp3
