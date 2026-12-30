#!/usr/bin/env python3
"""
engine/librosa_beats.py — Detector de beats musicales con Librosa (`~/reels/.venv_motion`).
Permite sincronizar pulsos de luz, transiciones y SFX (`tick`/`pop`) al ritmo de la cama
musical, manteniendo SIEMPRE el `.vtt` de voz como reloj maestro narrativo.

Uso CLI:
  ~/reels/.venv_motion/bin/python3 engine/librosa_beats.py --audio pista.wav --dur 52.0 --out beats.json
"""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOTION_PY = ROOT / ".venv_motion" / "bin" / "python3"


def detect_beats_inline(audio_path: Path, max_dur: float | None = None) -> dict:
    """Ejecuta librosa dentro del propio proceso (usar bajo .venv_motion)."""
    import librosa
    import numpy as np

    y, sr = librosa.load(str(audio_path), sr=22050, mono=True, duration=max_dur)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    tempo_val = float(np.atleast_1d(tempo)[0])
    beats = [round(float(t), 3) for t in librosa.frames_to_time(beat_frames, sr=sr)]
    if max_dur is not None:
        beats = [b for b in beats if 0.0 <= b <= max_dur]
    return {"tempo_bpm": round(tempo_val, 2), "beats": beats, "audio": str(audio_path)}


def get_beats_subprocess(audio_path: Path, max_dur: float = 60.0, fallback_bpm: float = 96.0) -> dict:
    """Invoca .venv_motion/bin/python3 desde el venv principal; fallback determinístico si falla."""
    if audio_path.exists() and MOTION_PY.exists():
        try:
            res = subprocess.run(
                [str(MOTION_PY), str(Path(__file__).resolve()), "--audio", str(audio_path), "--dur", f"{max_dur:.2f}"],
                capture_output=True, text=True, check=True, timeout=60,
            )
            data = json.loads(res.stdout.strip().splitlines()[-1])
            if data.get("beats"):
                return data
        except Exception as exc:
            print(f"==> AVISO librosa ({exc}); usando grid {fallback_bpm} BPM.", flush=True)
    step = 60.0 / max(40.0, fallback_bpm)
    beats = []
    t = 0.25
    while t <= max_dur:
        beats.append(round(t, 3))
        t += step
    return {"tempo_bpm": fallback_bpm, "beats": beats, "audio": str(audio_path), "fallback": True}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--audio", required=True)
    p.add_argument("--dur", type=float, default=None)
    p.add_argument("--out", default="")
    args = p.parse_args()
    data = detect_beats_inline(Path(args.audio), args.dur)
    if args.out:
        Path(args.out).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data))


if __name__ == "__main__":
    main()
