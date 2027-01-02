#!/usr/bin/env python3
"""
Servidor API ligero de Yepzhi Reels para la Mini PC (yzai-local).
Lee/escribe directamente en ~/reels/exportar/ y ~/reels/ESTILO.md (SSD local)
y lanza generación (Qwen), análisis de referencias y render (HyperFrames/FFmpeg)
en segundo plano con telemetría y progreso @hf-progress en vivo.
Sin dependencias externas (solo librería estándar de Python 3).
"""
import html
import json
import mimetypes
import os
import queue
import re
import shutil
import socket
import subprocess
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from ig_caption_utils import build_ig_caption

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
PUBLISHED_PATH = EXPORT_DIR / "_published.json"
VALID_PLATFORMS = ("ig", "yt", "tk")
PUBLISHED_LOCK = threading.Lock()
STORYBOARDS_DIR = ROOT / "engine" / "youtube_storyboards"
STYLE_PATH = ROOT / "ESTILO.md"
CATALOG_PATH = ROOT / "public" / "jsweb_catalog.json"
VENV_PY = ROOT / ".venv" / "bin" / "python3"
PYTHON_BIN = str(VENV_PY) if VENV_PY.exists() else "python3"

HOST = os.environ.get("REELS_HOST", "0.0.0.0")
PORT = int(os.environ.get("REELS_PORT", "8790"))
API_TOKEN = os.environ.get("REELS_API_TOKEN", "").strip()

ALLOWED_ORIGINS = {
    "https://yepzhi.com",
    "https://www.yepzhi.com",
    "http://localhost:8787",
    "http://127.0.0.1:8787",
}

SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9._-]+$")
SAFE_MOD_RE = re.compile(r"^[0-9]+(\.[0-9]+)?$")
SAFE_KEY_RE = re.compile(r"^[0-9]+(\.[0-9]+)?_(reel[1-9]\d*|youtube)$")
SAFE_SLOT_RE = re.compile(r"^[1-9]\d*$")
SAFE_RATE_RE = re.compile(r"^[+-]\d{1,2}%$")
HF_PROGRESS_RE = re.compile(r"@hf-progress\s+(\{.*\})")

JOBS_LOCK = threading.Lock()
JOBS = []  # recent jobs (max 30)
RENDER_QUEUE: "queue.Queue[tuple[dict, list[str]]]" = queue.Queue()
_WORKER_LOCK = threading.Lock()
_WORKER_STARTED = False


def _render_worker():
    while True:
        job, cmd = RENDER_QUEUE.get()
        try:
            with JOBS_LOCK:
                job["status"] = "running"
                job["stage"] = "iniciando"
            _run_job(job, cmd)
        finally:
            RENDER_QUEUE.task_done()


def _enqueue_job(job: dict, cmd: list[str]):
    global _WORKER_STARTED
    with _WORKER_LOCK:
        if not _WORKER_STARTED:
            threading.Thread(target=_render_worker, name="reels-render-worker", daemon=True).start()
            _WORKER_STARTED = True
    RENDER_QUEUE.put((job, cmd))


def _record_job(kind: str, target: str, cmd: list[str] = None) -> dict:
    job = {
        "id": f"job_{int(time.time()*1000)}",
        "kind": kind,
        "target": target,
        "cmd": " ".join(cmd) if cmd else "",
        "model": "Guiones curados (Qwen deshabilitado)",
        "status": "queued",
        "progress": 0,
        "stage": "en cola",
        "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "finishedAt": None,
        "log": [],
        "error": None,
    }
    with JOBS_LOCK:
        JOBS.insert(0, job)
        del JOBS[30:]
    return job


_CPU_PREV: tuple[int, int] | None = None


def _get_lan_ip() -> str:
    """Devuelve la IPv4 LAN activa de la Mini PC (inmune a cambios DHCP, 0 subprocesos)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 80))
            ip = s.getsockname()[0]
            if ip and not ip.startswith(("127.", "169.254.", "172.17.", "172.18.")):
                return ip
    except Exception:
        pass
    return "yzai.local"


def _is_cf_request(headers) -> bool:
    return bool(headers.get("CF-Connecting-IP") or headers.get("CF-Ray"))


def _read_hw_metrics() -> dict:
    """Lee GPU%, CPU%, RAM y Temp directo de /sys y /proc (0 subprocesos, <0.2 ms)."""
    global _CPU_PREV
    out: dict = {}
    # GPU busy % (AMD Radeon 890M)
    try:
        g = Path("/sys/class/drm/card0/device/gpu_busy_percent").read_text().strip()
        out["gpu"] = int(g)
    except Exception:
        pass
    # CPU % delta instantáneo desde /proc/stat
    try:
        line = Path("/proc/stat").read_text().splitlines()[0].split()
        vals = [int(x) for x in line[1:9]]
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        total = sum(vals)
        if _CPU_PREV is not None:
            dt = total - _CPU_PREV[0]
            di = idle - _CPU_PREV[1]
            if dt > 0:
                out["cpu"] = round(max(0.0, min(100.0, 100.0 * (1.0 - di / dt))), 1)
        _CPU_PREV = (total, idle)
    except Exception:
        pass
    # RAM usada / total
    try:
        mem = {}
        for ln in Path("/proc/meminfo").read_text().splitlines():
            if ln.startswith("MemTotal:") or ln.startswith("MemAvailable:"):
                k, v = ln.split(":", 1)
                mem[k] = int(v.strip().split()[0])
        if "MemTotal" in mem and "MemAvailable" in mem:
            tot_gb = mem["MemTotal"] / (1024 * 1024)
            used_gb = (mem["MemTotal"] - mem["MemAvailable"]) / (1024 * 1024)
            out["ramGb"] = round(used_gb, 1)
            out["ramTot"] = round(tot_gb, 1)
            out["ramPct"] = round(100.0 * used_gb / max(0.1, tot_gb), 0)
    except Exception:
        pass
    # Temperatura CPU/GPU (k10temp o amdgpu)
    try:
        hwmon = Path("/sys/class/hwmon")
        if hwmon.exists():
            for d in sorted(hwmon.iterdir()):
                name_p = d / "name"
                t_p = d / "temp1_input"
                if name_p.exists() and t_p.exists():
                    nm = name_p.read_text().strip().lower()
                    if nm in ("k10temp", "amdgpu", "zenpower"):
                        out["tempC"] = round(int(t_p.read_text().strip()) / 1000.0)
                        break
    except Exception:
        pass
    # Espacio libre SSD
    try:
        du = shutil.disk_usage(ROOT)
        out["ssdFree"] = round(du.free / (1024 ** 3), 1)
        out["ssdTot"] = round(du.total / (1024 ** 3))
    except Exception:
        pass
    return out


_CLI_RE_GOLD_SCRIPT = re.compile(r"render_(\d+)_reel(\d+)_gold\.py")
_CLI_RE_GOLD_V4 = re.compile(r"render_reel_gold_v4\.py.*--module\s+([0-9]+(?:\.[0-9]+)?).*--slot\s+([0-9]+)")
_CLI_RE_YT_MOD = re.compile(r"render_youtube\.py.*--module\s+([0-9]+(?:\.[0-9]+)?)")
_CLI_RE_HF_DEMO = re.compile(r"render_07_reel1_human_demo\.py")
_CLI_RE_HF_SUITE = re.compile(r"render_07_reel1_showcase_suite\.py")
_RE_HF_VARIANT = re.compile(r"==> HyperFrames\s+([^\s]+)\.mp4")
_RE_SAVED_FRAME = re.compile(r"Saved:\s+'.*frame_(\d+)\.png'")
_RE_FFMPEG_TIME = re.compile(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)")
_RE_TIMINGS_DUR = re.compile(r"==> Timings\s+\S+\s+\((\d+(?:\.\d+)?)s\)")
_RE_AUDIO_DUR = re.compile(r"==> Audio(?:\s+\S+)?\s*(?:completo)?:\s*(\d+(?:\.\d+)?)s|==> Duración de audio:\s*(\d+(?:\.\d+)?)s")
_RE_REEL_BLENDER = re.compile(r"Blender 5\.0\.1[^(\n]*\((\d+)\s+frames")
_RE_YT_BLENDER = re.compile(r"Blender 5\.0\.1 YouTube 16:9\s+\((\d+)\s+frames\s+·\s+(\d+(?:\.\d+)?)s")
_RE_MANIM_PCT = re.compile(r"\b(\d{1,3})%\|")


def _parse_mod_from_gold_digits(digits: str) -> str:
    """Convierte dígitos compactos del script (ej. '06' -> '0.6', '129' -> '1.29')."""
    if len(digits) >= 2 and "." not in digits:
        return f"{digits[0]}.{digits[1:]}"
    return digits


def _find_active_cli_render() -> dict | None:
    """Inspecciona /proc/[0-9]*/cmdline en memoria (0 subprocesos) para detectar renders activos."""
    proc_root = Path("/proc")
    if not proc_root.exists():
        return None
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            raw = (entry / "cmdline").read_bytes()
        except Exception:
            continue
        if not raw:
            continue
        argv = [a.decode("utf-8", errors="ignore") for a in raw.split(b"\x00") if a]
        if not argv:
            continue
        exe_name = Path(argv[0]).name.lower()
        if not exe_name.startswith("python"):
            continue
        cmd = " ".join(argv)
        m_gold = _CLI_RE_GOLD_SCRIPT.search(cmd)
        if m_gold:
            digits, slot = m_gold.group(1), m_gold.group(2)
            mod_id = _parse_mod_from_gold_digits(digits)
            return {
                "kind": "reel_gold",
                "target": f"{mod_id}_reel{slot}",
                "digits": digits,
                "slot": slot,
                "work_dir": EXPORT_DIR / f"_gold_{digits}_r{slot}",
            }
        m_v4 = _CLI_RE_GOLD_V4.search(cmd)
        if m_v4:
            mod_id, slot = m_v4.group(1), m_v4.group(2)
            digits = mod_id.replace(".", "")
            return {
                "kind": "reel_gold",
                "target": f"{mod_id}_reel{slot}",
                "digits": digits,
                "slot": slot,
                "work_dir": EXPORT_DIR / f"_gold_{digits}_r{slot}",
            }
        m_yt = _CLI_RE_YT_MOD.search(cmd)
        if m_yt:
            mod_id = m_yt.group(1)
            return {
                "kind": "youtube",
                "target": f"{mod_id}_youtube",
                "mod_id": mod_id,
            }
        if _CLI_RE_HF_DEMO.search(cmd):
            return {
                "kind": "hf_demo",
                "target": "0.7_reel1_humano",
                "log_name": "demo_07_humano.log",
                "hf_index": EXPORT_DIR / "_hf_07_r1_humano" / "hf" / "index.html",
            }
        if _CLI_RE_HF_SUITE.search(cmd):
            return {
                "kind": "hf_suite",
                "target": "0.7_reel1_suite",
                "log_name": "demo_07_suite.log",
            }
    return None


def _find_active_blender_spec() -> tuple[Path | None, Path | None]:
    """Busca un proceso blender activo en /proc y devuelve (--spec, --out)."""
    proc_root = Path("/proc")
    if not proc_root.exists():
        return None, None
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            raw = (entry / "cmdline").read_bytes()
        except Exception:
            continue
        if not raw:
            continue
        argv = [a.decode("utf-8", errors="ignore") for a in raw.split(b"\x00") if a]
        if not argv or not Path(argv[0]).name.lower().startswith("blender"):
            continue
        spec_p = None
        out_p = None
        for i, tok in enumerate(argv[:-1]):
            if tok == "--spec":
                spec_p = Path(argv[i + 1])
            elif tok == "--out":
                out_p = Path(argv[i + 1])
        return spec_p, out_p
    return None, None


def _read_recent_batch_log(max_age_sec: float = 120.0, preferred_name: str | None = None) -> tuple[str, float] | tuple[None, None]:
    """Lee hasta 256 KB del final del log preferido o más reciente si fue actualizado recientemente."""
    logs_dir = ROOT / "logs"
    if not logs_dir.exists():
        return None, None
    now = time.time()
    path = None
    mtime = None
    if preferred_name:
        cand = logs_dir / preferred_name
        try:
            if cand.exists():
                st = cand.stat()
                if (now - st.st_mtime) <= max_age_sec:
                    path, mtime = cand, st.st_mtime
        except Exception:
            pass
    if path is None:
        candidates = []
        for p in logs_dir.glob("*.log"):
            try:
                st = p.stat()
                if (now - st.st_mtime) <= max_age_sec:
                    candidates.append((st.st_mtime, p))
            except Exception:
                continue
        if not candidates:
            return None, None
        candidates.sort(key=lambda x: x[0], reverse=True)
        mtime, path = candidates[0]
    try:
        with path.open("rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - 262144))
            text = fh.read().decode("utf-8", errors="ignore")
        return text.replace("\r", "\n"), mtime
    except Exception:
        return None, None


def _parse_hf_progress_metrics(log_text: str | None, ref_index: Path | None, mux_extra_sec: int = 25) -> tuple[float | None, int | None, int | None, int | None]:
    """Devuelve (hf_ratio 0..1, done, total, eta_sec) reales desde el último @hf-progress."""
    if not log_text:
        return None, None, None, None
    pms = list(HF_PROGRESS_RE.finditer(log_text))
    if not pms:
        return None, None, None, None
    try:
        evt = json.loads(pms[-1].group(1))
    except Exception:
        return None, None, None, None
    done = evt.get("done")
    total = evt.get("total")
    hf_pct = evt.get("pct")
    ratio = None
    if isinstance(done, (int, float)) and isinstance(total, (int, float)) and total > 0:
        done = int(done)
        total = int(total)
        ratio = max(0.0, min(1.0, done / float(total)))
    elif hf_pct is not None:
        try:
            ratio = max(0.0, min(1.0, float(hf_pct) / 100.0))
        except Exception:
            ratio = None
        done = None
        total = None
    else:
        done = None
        total = None

    eta_sec = None
    if done and total and total > done and ref_index is not None and ref_index.exists():
        try:
            elapsed = max(1.0, time.time() - ref_index.stat().st_mtime)
            fps_real = max(0.5, done / elapsed)
            eta_sec = int(max(0, (total - done) / fps_real) + mux_extra_sec)
        except Exception:
            pass
    elif ratio is not None and ratio >= 0.03 and ref_index is not None and ref_index.exists():
        try:
            elapsed = max(1.0, time.time() - ref_index.stat().st_mtime)
            eta_sec = int(max(0, (1.0 - ratio) * (elapsed / ratio)) + mux_extra_sec)
        except Exception:
            pass
    return ratio, done, total, eta_sec


def _estimate_cli_progress(info: dict) -> dict:
    """Calcula progreso %, etapa, frames y ETA reales para un render CLI/systemd activo."""
    target = info["target"]
    kind = info["kind"]
    pref_log = info.get("log_name")
    if kind == "reel_gold" and not pref_log:
        pref_log = f"reel_{info['digits']}_{info['slot']}.log"
    log_text, _ = _read_recent_batch_log(max_age_sec=120.0, preferred_name=pref_log)

    if kind in ("hf_demo", "hf_suite"):
        hf_index: Path | None = info.get("hf_index")
        if kind == "hf_suite" and log_text:
            vm = list(_RE_HF_VARIANT.finditer(log_text))
            if vm:
                vname = vm[-1].group(1)
                target = vname
                for vk in ("v3", "v4", "v5", "v6"):
                    if f"_{vk}_" in vname:
                        hf_index = EXPORT_DIR / f"_hf_07_r1_{vk}" / "hf" / "index.html"
                        break
        seg = log_text or ""
        if target and f"==> HyperFrames {target}.mp4" in seg:
            seg = seg.split(f"==> HyperFrames {target}.mp4")[-1]
        pct = 3.0
        stage = "HyperFrames (iniciando)"
        done_f = None
        total_f = None
        eta_sec = None
        if "==> Empaquetando ->" in seg:
            tail_m = seg.split("==> Empaquetando ->")[-1]
            tms = list(_RE_FFMPEG_TIME.finditer(tail_m))
            expected_dur = 52.0
            if log_text:
                m_d = re.search(r"\((\d+(?:\.\d+)?)s\):", log_text)
                if m_d:
                    expected_dur = max(10.0, float(m_d.group(1)))
            if tms:
                cur_sec = int(tms[-1].group(1)) * 3600 + int(tms[-1].group(2)) * 60 + float(tms[-1].group(3))
                r = max(0.0, min(1.0, cur_sec / expected_dur))
                pct = round(95.0 + r * 4.5, 1)
                done_f = int(round(cur_sec * 60))
                total_f = int(round(expected_dur * 60))
                stage = f"Mux final 60fps ({int(r * 100)}%)"
                eta_sec = int(max(3, (1.0 - r) * 20))
            else:
                pct = 95.0
                stage = "Mux final 60fps"
                eta_sec = 15
        else:
            hf_r, done_f, total_f, eta_sec = _parse_hf_progress_metrics(seg, hf_index, mux_extra_sec=15)
            if hf_r is not None:
                pct = round(4.0 + hf_r * 90.0, 1)
                if done_f is not None and total_f is not None:
                    stage = f"HyperFrames 60fps ({done_f}/{total_f})"
                else:
                    stage = f"HyperFrames 60fps ({int(round(hf_r * 100))}%)"
        return {
            "ok": True,
            "active": True,
            "target": target,
            "stage": stage,
            "pct": pct,
            "doneFrames": done_f,
            "totalFrames": total_f,
            "etaSec": eta_sec,
            "hw": _read_hw_metrics(),
            "source": "cli",
        }

    if kind == "reel_gold":
        work_dir: Path = info["work_dir"]
        p1_json = work_dir / "p1.json"
        p1_dir = work_dir / "p1"
        p1_mp4 = work_dir / "p1.mp4"
        base_mp4 = work_dir / f"base_{info['digits']}_r{info['slot']}.mp4"
        hud_mov = work_dir / "hud_cta.mov"
        hf_index = work_dir / "hf_overlay" / "index.html"
        manim_dir = work_dir / "manim_media"

        total_b_frames = None
        if p1_json.exists():
            try:
                total_b_frames = int(json.loads(p1_json.read_text(encoding="utf-8")).get("frame_count") or 0) or None
            except Exception:
                pass
        p1_dur_sec = (total_b_frames / 30.0) if total_b_frames else 20.0
        expected_dur = None
        if log_text:
            for m in _RE_TIMINGS_DUR.finditer(log_text):
                expected_dur = float(m.group(1))
            if expected_dur is None:
                for m in _RE_AUDIO_DUR.finditer(log_text):
                    expected_dur = float(m.group(1) or m.group(2))

        pct = 3.0
        stage = "TTS + Librosa"
        done_f = None
        total_f = total_b_frames
        eta_sec = None

        # Detectar etapa más avanzada a partir del filesystem y el log reciente
        if log_text and "==> Componiendo versión final" in log_text and hud_mov.exists():
            stage = "Mux final 60fps"
            pct = 95.0
            done_f = None
            total_f = None
            seg = log_text.split("==> Componiendo versión final")[-1]
            tms = list(_RE_FFMPEG_TIME.finditer(seg))
            if tms and expected_dur:
                cur_sec = int(tms[-1].group(1)) * 3600 + int(tms[-1].group(2)) * 60 + float(tms[-1].group(3))
                r = max(0.0, min(1.0, cur_sec / max(1.0, expected_dur)))
                pct = round(95.0 + r * 4.5, 1)
                done_f = int(round(cur_sec * 60))
                total_f = int(round(expected_dur * 60))
                try:
                    elapsed_m = max(1.0, time.time() - hud_mov.stat().st_mtime)
                    eta_sec = int(max(2, (1.0 - r) * (elapsed_m / max(0.03, r))))
                except Exception:
                    eta_sec = int(max(3, (1.0 - r) * 30))
                stage = f"Mux final 60fps ({int(r * 100)}%)"
        elif hf_index.exists() or (log_text and ("==> HyperFrames HUD" in log_text or "@hf-progress" in log_text)):
            pct = 82.0
            stage = "HUD + CTA 3D"
            done_f = None
            total_f = None
            eta_sec = None
            hf_r, done_f, total_f, eta_sec = _parse_hf_progress_metrics(log_text, hf_index, mux_extra_sec=25)
            if hf_r is not None:
                pct = round(82.0 + hf_r * 13.0, 1)
                if done_f is not None and total_f is not None:
                    stage = f"HUD + CTA 3D ({done_f}/{total_f})"
                else:
                    stage = f"HUD + CTA 3D ({int(round(hf_r * 100))}%)"
        elif base_mp4.exists() or (log_text and "==> Uniendo Intro 3D + Manim" in log_text):
            pct = 80.5
            stage = "Uniendo 3D + Manim"
            done_f = None
            total_f = None
            eta_sec = 100
        elif manim_dir.exists() or (log_text and "==> Manim v0.22.1" in log_text):
            pct = 73.0
            stage = "Manim 60fps"
            done_f = None
            total_f = None
            eta_sec = 150
            if log_text and "==> Manim v0.22.1" in log_text:
                seg = log_text.split("==> Manim v0.22.1")[-1]
                mps = list(_RE_MANIM_PCT.finditer(seg))
                if mps:
                    mp = max(0, min(100, int(mps[-1].group(1))))
                    pct = round(73.0 + (mp / 100.0) * 7.0, 1)
                    stage = f"Manim 60fps ({mp}%)"
                    eta_sec = int(max(100, (1.0 - mp / 100.0) * 60 + 100))
        elif p1_mp4.exists() and (log_text and ("Empaquetando Intro 3D" in log_text or "interpolación óptica" in log_text)):
            pct = 58.0
            stage = "Flujo óptico 60fps"
            seg = log_text.split("interpolación óptica")[-1] if "interpolación óptica" in log_text else log_text.split("Empaquetando Intro 3D")[-1]
            tms = list(_RE_FFMPEG_TIME.finditer(seg))
            if tms:
                cur_sec = int(tms[-1].group(1)) * 3600 + int(tms[-1].group(2)) * 60 + float(tms[-1].group(3))
                r = max(0.0, min(1.0, cur_sec / max(1.0, p1_dur_sec)))
                pct = round(58.0 + r * 15.0, 1)
                done_f = int(round(cur_sec * 60))
                total_f = int(round(p1_dur_sec * 60))
                stage = f"Flujo óptico 60fps ({int(r * 100)}%)"
                # ~3.2 fps reales para minterpolate 1080x1920
                rem_frames = max(0, total_f - done_f)
                eta_sec = int(rem_frames / 3.2 + 180)
            else:
                eta_sec = int(p1_dur_sec * 60 / 3.2 + 180)
        elif p1_dir.exists():
            pngs = list(p1_dir.glob("frame_*.png"))
            done_f = len(pngs)
            total_f = total_b_frames
            if total_b_frames and done_f > 0:
                r = min(1.0, done_f / total_b_frames)
                pct = round(5.0 + r * 53.0, 1)
                stage = f"Blender 3D ({done_f}/{total_b_frames})"
                if done_f >= 2:
                    mtimes = [f.stat().st_mtime for f in pngs]
                    elapsed = max(0.5, max(mtimes) - min(mtimes))
                    spf = elapsed / max(1, done_f - 1)
                    eta_sec = int(max(0, (total_b_frames - done_f) * spf) + 390)
                else:
                    eta_sec = int((total_b_frames - done_f) * 1.6 + 390)
            else:
                stage = "Blender 3D (iniciando)"
                pct = 5.0
                eta_sec = int((total_b_frames or 600) * 1.6 + 390)

        return {
            "ok": True,
            "active": True,
            "target": target,
            "stage": stage,
            "pct": pct,
            "doneFrames": done_f,
            "totalFrames": total_f,
            "etaSec": eta_sec,
            "hw": _read_hw_metrics(),
            "source": "cli",
        }

    # Kind == "youtube": priorizar proceso Blender activo (--spec/--out) y luego log reciente
    pct = 3.0
    stage = "Edge TTS"
    done_f = None
    total_f = None
    eta_sec = None
    seg = ""
    if log_text:
        seg = log_text.split(f"=== START {target}")[-1] if f"=== START {target}" in log_text else log_text
    spec_p, out_p = _find_active_blender_spec()
    if spec_p is not None:
        yt_b_frames = 540
        try:
            if spec_p.exists():
                yt_b_frames = int(json.loads(spec_p.read_text(encoding="utf-8")).get("frame_count") or 540)
        except Exception:
            pass
        pngs = []
        if out_p is not None:
            cand_dir = out_p.parent / out_p.stem
            if cand_dir.is_dir():
                pngs = list(cand_dir.glob("frame_*.png"))
            elif out_p.parent.is_dir():
                pngs = list(out_p.parent.glob("frame_*.png"))
        done_f = len(pngs)
        total_f = yt_b_frames
        if done_f == 0 and seg:
            sms = list(_RE_SAVED_FRAME.finditer(seg))
            if sms:
                done_f = int(sms[-1].group(1))
        if done_f > 0:
            r = min(1.0, done_f / max(1, yt_b_frames))
            pct = round(8.0 + r * 34.0, 1)
            stage = f"Intro 3D 16:9 ({done_f}/{yt_b_frames})"
            if len(pngs) >= 2:
                mtimes = [f.stat().st_mtime for f in pngs]
                elapsed = max(0.5, max(mtimes) - min(mtimes))
                spf = elapsed / max(1, len(pngs) - 1)
                eta_sec = int(max(0, (yt_b_frames - done_f) * spf) + 420)
            else:
                eta_sec = int(max(0, (yt_b_frames - done_f) * 1.8) + 420)
        else:
            pct = 8.0
            stage = f"Intro 3D 16:9 (0/{yt_b_frames})"
            eta_sec = int(yt_b_frames * 1.8 + 420)
    elif seg:
        expected_dur = None
        for m in _RE_AUDIO_DUR.finditer(seg):
            expected_dur = float(m.group(1) or m.group(2))
        yt_b_frames = None
        yt_b_dur = 18.0
        for m in _RE_YT_BLENDER.finditer(seg):
            yt_b_frames = int(m.group(1))
            yt_b_dur = float(m.group(2))
        if "==> Componiendo YouTube" in seg or "==> Renderizando YouTube" in seg:
            tail_s = seg.split("==> Componiendo YouTube")[-1] if "==> Componiendo YouTube" in seg else seg.split("==> Renderizando YouTube")[-1]
            tms = list(_RE_FFMPEG_TIME.finditer(tail_s))
            if tms and expected_dur:
                cur_sec = int(tms[-1].group(1)) * 3600 + int(tms[-1].group(2)) * 60 + float(tms[-1].group(3))
                r = max(0.0, min(1.0, cur_sec / max(1.0, expected_dur)))
                pct = round(68.0 + r * 31.0, 1)
                stage = f"YouTube compose ({int(cur_sec)}s/{int(expected_dur)}s)"
                eta_sec = int(max(5, (1.0 - r) * max(60.0, expected_dur * 0.45)))
            else:
                pct = 68.0
                stage = "YouTube compose 60fps"
        elif "==> Renderizando cierre YouTube 16:9 con click 3D" in seg:
            tail_s = seg.split("==> Renderizando cierre YouTube 16:9 con click 3D")[-1]
            pms = list(HF_PROGRESS_RE.finditer(tail_s))
            pct = 60.0
            stage = "Cierre CTA 3D 16:9"
            if pms:
                try:
                    hf_pct = max(0.0, min(100.0, float(json.loads(pms[-1].group(1)).get("pct", 0))))
                    pct = round(60.0 + (hf_pct / 100.0) * 8.0, 1)
                    stage = f"Cierre CTA 3D ({int(round(hf_pct))}%)"
                except Exception:
                    pass
        elif "==> Construyendo studio HyperFrames" in seg:
            tail_s = seg.split("==> Construyendo studio HyperFrames")[-1]
            pms = list(HF_PROGRESS_RE.finditer(tail_s))
            pct = 52.0
            stage = "Studio loop"
            if pms:
                try:
                    hf_pct = max(0.0, min(100.0, float(json.loads(pms[-1].group(1)).get("pct", 0))))
                    pct = round(52.0 + (hf_pct / 100.0) * 8.0, 1)
                    stage = f"Studio loop ({int(round(hf_pct))}%)"
                except Exception:
                    pass
        elif "==> Interpolando Intro 3D YouTube" in seg:
            tail_s = seg.split("==> Interpolando Intro 3D YouTube")[-1]
            tms = list(_RE_FFMPEG_TIME.finditer(tail_s))
            pct = 42.0
            stage = "Flujo óptico 16:9"
            if tms:
                cur_sec = int(tms[-1].group(1)) * 3600 + int(tms[-1].group(2)) * 60 + float(tms[-1].group(3))
                r = max(0.0, min(1.0, cur_sec / max(1.0, yt_b_dur)))
                pct = round(42.0 + r * 10.0, 1)
                done_f = int(round(cur_sec * 60))
                total_f = int(round(yt_b_dur * 60))
                stage = f"Flujo óptico 16:9 ({int(r * 100)}%)"
                eta_sec = int(max(0, (total_f - done_f) / 3.2) + 240)
        elif "==> Blender 5.0.1 YouTube 16:9" in seg or "==> Renderizando intro 3D Blender 5.0.1 16:9" in seg:
            tail_s = seg.split("==> Blender 5.0.1 YouTube 16:9")[-1] if "==> Blender 5.0.1 YouTube 16:9" in seg else seg.split("==> Renderizando intro 3D Blender 5.0.1 16:9")[-1]
            sms = list(_RE_SAVED_FRAME.finditer(tail_s))
            total_f = yt_b_frames or 540
            if sms:
                done_f = int(sms[-1].group(1))
                r = min(1.0, done_f / max(1, total_f))
                pct = round(8.0 + r * 34.0, 1)
                stage = f"Intro 3D 16:9 ({done_f}/{total_f})"
                eta_sec = int(max(0, (total_f - done_f) * 2.0) + 420)
            else:
                pct = 8.0
                stage = "Intro 3D 16:9 (iniciando)"
                pct = 8.0
                stage = "Intro 3D 16:9 (iniciando)"
        elif "==> Renderizando intro Manim" in seg:
            tail_s = seg.split("==> Renderizando intro Manim")[-1]
            mps = list(_RE_MANIM_PCT.finditer(tail_s))
            pct = 8.0
            stage = "Manim 16:9"
            if mps:
                mp = max(0, min(100, int(mps[-1].group(1))))
                pct = round(8.0 + (mp / 100.0) * 22.0, 1)
                stage = f"Manim 16:9 ({mp}%)"
        else:
            tm_segs = list(re.finditer(r"==> Edge TTS segmento (\d+)/(\d+)", seg))
            if tm_segs:
                i = int(tm_segs[-1].group(1))
                tot = max(1, int(tm_segs[-1].group(2)))
                pct = round(1.0 + (i / tot) * 7.0, 1)
                stage = f"Edge TTS ({i}/{tot})"

    return {
        "ok": True,
        "active": True,
        "target": target,
        "stage": stage,
        "pct": pct,
        "doneFrames": done_f,
        "totalFrames": total_f,
        "etaSec": eta_sec,
        "hw": _read_hw_metrics(),
        "source": "cli",
    }


def _detect_live_progress() -> dict:
    """Devuelve progreso compacto + telemetría HW solo mientras hay render activo."""
    queued_count = 0
    with JOBS_LOCK:
        running = next((j for j in JOBS if j.get("status") == "running"), None)
        queued_count = sum(1 for j in JOBS if j.get("status") == "queued")
        if running:
            return {
                "ok": True,
                "active": True,
                "target": str(running.get("target") or ""),
                "stage": str(running.get("stage") or "procesando"),
                "pct": round(float(running.get("progress") or 0), 1),
                "doneFrames": running.get("doneFrames"),
                "totalFrames": running.get("totalFrames"),
                "etaSec": running.get("etaSec"),
                "queued": queued_count,
                "hw": _read_hw_metrics(),
                "source": "job",
            }

    # Detectar renders CLI/systemd activos (render_*_gold.py o render_youtube.py) sin falsos positivos
    cli_info = _find_active_cli_render()
    if cli_info is not None:
        try:
            payload = _estimate_cli_progress(cli_info)
            payload["queued"] = queued_count
            return payload
        except Exception:
            return {
                "ok": True,
                "active": True,
                "target": cli_info.get("target", ""),
                "stage": "procesando (CLI)",
                "pct": 5.0,
                "doneFrames": None,
                "totalFrames": None,
                "etaSec": None,
                "queued": queued_count,
                "hw": _read_hw_metrics(),
                "source": "cli",
            }

    return {"ok": True, "active": False, "queued": queued_count}


def _run_job(job: dict, cmd: list[str]):
    t0 = time.time()
    is_youtube = (job.get("kind") == "youtube")
    expected_dur_sec = None
    last_ffmpeg_log_ts = 0.0
    in_yt_studio_hf = False
    in_yt_cta_hf = False
    in_yt_minterpolate = False
    in_yt_manim = False
    in_yt_compose = False
    in_reel_minterpolate = False
    in_reel_manim = False
    in_reel_hud_hf = False
    in_reel_final_mux = False
    stage_t0 = t0
    blender_t0 = None
    yt_blender_part = 1
    yt_part_frames = 0
    yt_intro_dur_sec = 18.0
    p1_dur_sec = 20.0
    blender_total_frames = 600
    re_audio_dur = _RE_AUDIO_DUR
    re_timings_dur = _RE_TIMINGS_DUR
    re_ffmpeg_time = _RE_FFMPEG_TIME
    re_blender_frame = _RE_SAVED_FRAME
    re_reel_blender = _RE_REEL_BLENDER
    re_yt_blender = _RE_YT_BLENDER
    re_manim_pct = _RE_MANIM_PCT
    re_tts_seg = re.compile(r"==> Edge TTS segmento (\d+)/(\d+)")
    re_yt_b3d_part = re.compile(r"==> Blender 3D YouTube 16:9 limpio:.*parte\s+(\d+)\s+\((\d+)\s+frames")

    def append_log(msg: str):
        ts = time.strftime("%H:%M:%S")
        with JOBS_LOCK:
            job["log"].append(f"[{ts}] {msg}")
            if len(job["log"]) > 250:
                job["log"] = job["log"][-250:]

    append_log(f"INICIO ({job['kind']}) target={job['target']}")
    append_log(f"CMD: {' '.join(cmd)}")
    try:
        env = os.environ.copy()
        venv_bin = str(ROOT / ".venv" / "bin")
        env["PATH"] = f"{venv_bin}:{env.get('PATH', '')}"
        env["PYTHONUNBUFFERED"] = "1"
        proc = subprocess.Popen(
            cmd,
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in proc.stdout:
            clean = line.rstrip()
            if not clean:
                continue
            # Parse live HyperFrames progress events scaled to the active stage
            pm = HF_PROGRESS_RE.search(clean)
            if pm:
                try:
                    evt = json.loads(pm.group(1))
                    if "pct" in evt:
                        hf_pct = max(0.0, min(100.0, float(evt["pct"])))
                        elapsed_hf = max(0.5, time.time() - stage_t0)
                        ratio_hf = hf_pct / 100.0
                        rem_hf = int(max(0, (1.0 - ratio_hf) * (elapsed_hf / max(0.02, ratio_hf)))) if ratio_hf >= 0.03 else None
                        with JOBS_LOCK:
                            if is_youtube and in_yt_studio_hf:
                                pct = round(52.0 + ratio_hf * 8.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Studio loop ({int(round(hf_pct))}%)"
                                job["doneFrames"] = None
                                job["totalFrames"] = None
                                if rem_hf is not None:
                                    job["etaSec"] = rem_hf + 240
                            elif is_youtube and in_yt_cta_hf:
                                pct = round(60.0 + ratio_hf * 8.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Cierre CTA 3D ({int(round(hf_pct))}%)"
                                job["doneFrames"] = None
                                job["totalFrames"] = None
                                if rem_hf is not None:
                                    job["etaSec"] = rem_hf + 180
                            elif (not is_youtube) and in_reel_hud_hf:
                                pct = round(82.0 + ratio_hf * 12.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"HUD + CTA 3D ({int(round(hf_pct))}%)"
                                job["doneFrames"] = None
                                job["totalFrames"] = None
                                if rem_hf is not None:
                                    job["etaSec"] = rem_hf + 35
                            elif not is_youtube:
                                pct = round(10.0 + ratio_hf * 72.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                if "code" in evt:
                                    job["stage"] = str(evt["code"])
                except Exception:
                    pass
                continue

            # Audio duration & timings
            tm_dur = re_timings_dur.search(clean)
            if tm_dur:
                try:
                    expected_dur_sec = float(tm_dur.group(1))
                    if not is_youtube:
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), 4.0)
                except Exception:
                    pass
            am = re_audio_dur.search(clean)
            if am:
                try:
                    expected_dur_sec = float(am.group(1) or am.group(2))
                    if is_youtube:
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), 8.0)
                    else:
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), 3.0)
                except Exception:
                    pass

            # YouTube stage markers (gold_standard_v4_final)
            if is_youtube:
                tm_seg = re_tts_seg.search(clean)
                if tm_seg:
                    try:
                        seg_i = int(tm_seg.group(1))
                        seg_tot = max(1, int(tm_seg.group(2)))
                        pct = round(1.0 + (seg_i / seg_tot) * 7.0, 1)
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), pct)
                            job["stage"] = f"Edge TTS ({seg_i}/{seg_tot})"
                            job["doneFrames"] = None
                            job["totalFrames"] = None
                            job["etaSec"] = None
                    except Exception:
                        pass
                ym_new = re_yt_blender.search(clean)
                if ym_new:
                    try:
                        blender_total_frames = max(1, int(ym_new.group(1)))
                        yt_intro_dur_sec = max(1.0, float(ym_new.group(2)))
                        yt_part_frames = 0
                        blender_t0 = time.time()
                        stage_t0 = blender_t0
                        in_yt_manim = False
                        in_yt_minterpolate = False
                        with JOBS_LOCK:
                            job["stage"] = f"Intro 3D 16:9 (0/{blender_total_frames})"
                            job["progress"] = max(float(job["progress"]), 8.0)
                            job["doneFrames"] = 0
                            job["totalFrames"] = blender_total_frames
                    except Exception:
                        pass
                elif "==> Interpolando Intro 3D YouTube" in clean:
                    in_yt_minterpolate = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Flujo óptico 16:9 (0%)"
                        job["progress"] = max(float(job["progress"]), 42.0)
                        job["doneFrames"] = 0
                        job["totalFrames"] = int(round(yt_intro_dur_sec * 60))
                elif "==> Renderizando intro Manim" in clean:
                    in_yt_manim = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Manim 16:9"
                        job["progress"] = max(float(job["progress"]), 8.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                elif "==> Construyendo studio HyperFrames" in clean:
                    in_yt_minterpolate = False
                    in_yt_manim = False
                    in_yt_studio_hf = True
                    in_yt_cta_hf = False
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Studio loop"
                        job["progress"] = max(float(job["progress"]), 52.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                elif "==> Studio loop listo" in clean or "==> Usando studio loop animado en caché" in clean:
                    in_yt_studio_hf = False
                    with JOBS_LOCK:
                        job["progress"] = max(float(job["progress"]), 60.0)
                elif "==> Renderizando cierre YouTube 16:9 con click 3D" in clean:
                    in_yt_studio_hf = False
                    in_yt_cta_hf = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Cierre CTA 3D 16:9"
                        job["progress"] = max(float(job["progress"]), 60.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                ypm = re_yt_b3d_part.search(clean)
                if ypm:
                    try:
                        yt_blender_part = int(ypm.group(1))
                        yt_part_frames = max(1, int(ypm.group(2)))
                        blender_total_frames = yt_part_frames * 2
                        if yt_blender_part == 1 or blender_t0 is None:
                            blender_t0 = time.time()
                        with JOBS_LOCK:
                            job["stage"] = f"Intro 3D {yt_blender_part}/2 (0/{blender_total_frames})"
                            job["doneFrames"] = (yt_blender_part - 1) * yt_part_frames
                            job["totalFrames"] = blender_total_frames
                    except Exception:
                        pass
                elif "==> Reutilizando intro 3D YouTube limpio" in clean or "YT_INTRO_CLEAN_OK:" in clean:
                    in_yt_minterpolate = False
                    with JOBS_LOCK:
                        job["progress"] = max(float(job["progress"]), 52.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                        job["etaSec"] = None
            else:
                # Reels gold_standard_v4_final stage markers
                if "==> Generando voz" in clean:
                    with JOBS_LOCK:
                        job["stage"] = "edge-tts"
                        job["progress"] = max(float(job["progress"]), 1.5)
                elif "==> Extrayendo beats Librosa" in clean:
                    with JOBS_LOCK:
                        job["stage"] = "Librosa beats"
                        job["progress"] = max(float(job["progress"]), 3.5)
                rm_b = re_reel_blender.search(clean)
                if rm_b:
                    try:
                        blender_total_frames = max(1, int(rm_b.group(1)))
                        p1_dur_sec = max(1.0, blender_total_frames / 30.0)
                        blender_t0 = time.time()
                        stage_t0 = blender_t0
                        in_reel_minterpolate = False
                        in_reel_manim = False
                        in_reel_hud_hf = False
                        in_reel_final_mux = False
                        with JOBS_LOCK:
                            job["stage"] = f"Blender 3D (0/{blender_total_frames})"
                            job["progress"] = max(float(job["progress"]), 5.0)
                            job["doneFrames"] = 0
                            job["totalFrames"] = blender_total_frames
                    except Exception:
                        pass
                elif "==> Empaquetando Intro 3D" in clean or "interpolación óptica" in clean:
                    in_reel_minterpolate = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Flujo óptico 60fps (0%)"
                        job["progress"] = max(float(job["progress"]), 58.0)
                        job["doneFrames"] = 0
                        job["totalFrames"] = int(round(p1_dur_sec * 60))
                elif "==> Manim v0.22.1" in clean:
                    in_reel_minterpolate = False
                    in_reel_manim = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Manim 60fps"
                        job["progress"] = max(float(job["progress"]), 73.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                        job["etaSec"] = 180
                elif "==> Uniendo Intro 3D + Manim" in clean:
                    in_reel_manim = False
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Uniendo 3D + Manim"
                        job["progress"] = max(float(job["progress"]), 80.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                        job["etaSec"] = 100
                elif "==> Construyendo composición HyperFrames" in clean:
                    with JOBS_LOCK:
                        job["stage"] = "hyperframes"
                        job["progress"] = max(float(job["progress"]), 10.0)
                elif "==> HyperFrames HUD" in clean or "==> Renderizando HUD transparente unificado" in clean:
                    in_reel_manim = False
                    in_reel_hud_hf = True
                    in_reel_final_mux = False
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "HUD + CTA 3D"
                        job["progress"] = max(float(job["progress"]), 82.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                elif "==> Componiendo versión final" in clean or "==> Componiendo Acto 1 3D limpio" in clean or "==> Mezclando audio broadcast final" in clean:
                    in_reel_hud_hf = False
                    in_reel_final_mux = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "Mux final 60fps"
                        job["progress"] = max(float(job["progress"]), 94.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                        job["etaSec"] = 35

            # Manim tqdm percentage
            if (is_youtube and in_yt_manim) or ((not is_youtube) and in_reel_manim):
                mm = re_manim_pct.search(clean)
                if mm:
                    try:
                        mp = max(0, min(100, int(mm.group(1))))
                        with JOBS_LOCK:
                            if is_youtube:
                                pct = round(8.0 + (mp / 100.0) * 22.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Manim 16:9 ({mp}%)"
                            else:
                                pct = round(73.0 + (mp / 100.0) * 7.0, 1)
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Manim 60fps ({mp}%)"
                                elapsed_m = max(0.5, time.time() - stage_t0)
                                rem_m = int(max(0, (1.0 - mp / 100.0) * (elapsed_m / max(0.05, mp / 100.0)))) if mp >= 5 else 60
                                job["etaSec"] = rem_m + 100
                    except Exception:
                        pass

            # Blender per-frame progress
            bm = re_blender_frame.search(clean)
            if bm:
                try:
                    fn = int(bm.group(1))
                    if is_youtube and yt_part_frames > 0:
                        global_done = min(blender_total_frames, ((yt_blender_part - 1) * yt_part_frames) + fn)
                        ratio = min(1.0, global_done / max(1, blender_total_frames))
                        pct = round(8.0 + ratio * 34.0, 1)
                        elapsed_b = max(0.5, time.time() - (blender_t0 or t0))
                        eta = int(max(0, (blender_total_frames - global_done) * (elapsed_b / max(1, global_done))) + 420) if global_done >= 2 else None
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), pct)
                            job["stage"] = f"Intro 3D {yt_blender_part}/2 ({global_done}/{blender_total_frames})"
                            job["doneFrames"] = global_done
                            job["totalFrames"] = blender_total_frames
                            job["etaSec"] = eta
                    elif is_youtube:
                        ratio = min(1.0, fn / max(1, blender_total_frames))
                        pct = round(8.0 + ratio * 34.0, 1)
                        elapsed_b = max(0.5, time.time() - (blender_t0 or t0))
                        eta = int(max(0, (blender_total_frames - fn) * (elapsed_b / max(1, fn))) + 420) if fn >= 2 else None
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), pct)
                            job["stage"] = f"Intro 3D 16:9 ({fn}/{blender_total_frames})"
                            job["doneFrames"] = fn
                            job["totalFrames"] = blender_total_frames
                            job["etaSec"] = eta
                    else:
                        ratio = min(1.0, fn / max(1, blender_total_frames))
                        pct = round(min(58.0, 5.0 + ratio * 53.0), 1)
                        elapsed_b = max(0.5, time.time() - (blender_t0 or t0))
                        eta = int(max(0, (blender_total_frames - fn) * (elapsed_b / max(1, fn))) + 390) if fn >= 2 else None
                        with JOBS_LOCK:
                            job["progress"] = max(float(job["progress"]), pct)
                            job["stage"] = f"Blender 3D ({fn}/{blender_total_frames})"
                            job["doneFrames"] = fn
                            job["totalFrames"] = blender_total_frames
                            job["etaSec"] = eta
                except Exception:
                    pass
                now_ts = time.time()
                if now_ts - last_ffmpeg_log_ts < 4.0:
                    continue
                last_ffmpeg_log_ts = now_ts

            if "==> Renderizando reel viral" in clean or "==> Componiendo YouTube" in clean or "==> Renderizando YouTube" in clean:
                if is_youtube:
                    in_yt_minterpolate = False
                    in_yt_studio_hf = False
                    in_yt_cta_hf = False
                    in_yt_compose = True
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "YouTube compose 60fps"
                        job["progress"] = max(float(job["progress"]), 68.0)
                        job["doneFrames"] = None
                        job["totalFrames"] = None
                        job["etaSec"] = None
                else:
                    stage_t0 = time.time()
                    with JOBS_LOCK:
                        job["stage"] = "ffmpeg"
                        job["progress"] = max(float(job["progress"]), 45.0)

            if clean.startswith("frame=") or " time=" in clean:
                tm = re_ffmpeg_time.search(clean)
                if tm:
                    cur_sec = int(tm.group(1)) * 3600 + int(tm.group(2)) * 60 + float(tm.group(3))
                    if is_youtube:
                        if in_yt_minterpolate:
                            ratio = min(1.0, cur_sec / max(1.0, yt_intro_dur_sec))
                            pct = round(42.0 + ratio * 10.0, 1)
                            elapsed_c = max(0.5, time.time() - stage_t0)
                            eta = int(max(0, (1.0 - ratio) * (elapsed_c / max(0.02, ratio))) + 240) if ratio >= 0.03 else None
                            with JOBS_LOCK:
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Flujo óptico 16:9 ({int(ratio * 100)}%)"
                                job["doneFrames"] = int(round(cur_sec * 60))
                                job["totalFrames"] = int(round(yt_intro_dur_sec * 60))
                                job["etaSec"] = eta
                        elif in_yt_compose and expected_dur_sec and expected_dur_sec > 0:
                            ratio = min(1.0, cur_sec / expected_dur_sec)
                            pct = round(68.0 + ratio * 31.0, 1)
                            elapsed_c = max(0.5, time.time() - stage_t0)
                            eta = int(max(0, (1.0 - ratio) * (elapsed_c / max(0.01, ratio)))) if ratio >= 0.02 else None
                            with JOBS_LOCK:
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"YouTube compose ({int(cur_sec)}s/{int(expected_dur_sec)}s)"
                                job["etaSec"] = eta
                    else:
                        if in_reel_minterpolate:
                            ratio = min(1.0, cur_sec / max(1.0, p1_dur_sec))
                            pct = round(58.0 + ratio * 15.0, 1)
                            elapsed_c = max(0.5, time.time() - stage_t0)
                            eta = int(max(0, (1.0 - ratio) * (elapsed_c / max(0.02, ratio))) + 180) if ratio >= 0.03 else None
                            with JOBS_LOCK:
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Flujo óptico 60fps ({int(ratio * 100)}%)"
                                job["doneFrames"] = int(round(cur_sec * 60))
                                job["totalFrames"] = int(round(p1_dur_sec * 60))
                                job["etaSec"] = eta
                        elif in_reel_final_mux and expected_dur_sec and expected_dur_sec > 0:
                            ratio = min(1.0, cur_sec / expected_dur_sec)
                            pct = round(94.0 + ratio * 5.0, 1)
                            elapsed_c = max(0.5, time.time() - stage_t0)
                            eta = int(max(0, (1.0 - ratio) * (elapsed_c / max(0.02, ratio)))) if ratio >= 0.03 else None
                            with JOBS_LOCK:
                                job["progress"] = max(float(job["progress"]), pct)
                                job["stage"] = f"Mux final 60fps ({int(ratio * 100)}%)"
                                job["doneFrames"] = int(round(cur_sec * 60))
                                job["totalFrames"] = int(round(expected_dur_sec * 60))
                                job["etaSec"] = eta
                        elif expected_dur_sec and expected_dur_sec > 0:
                            pct = 45 + int(min(1.0, cur_sec / expected_dur_sec) * 53)
                            with JOBS_LOCK:
                                job["progress"] = max(float(job["progress"]), float(pct))
                                job["stage"] = f"ffmpeg ({int(cur_sec)}s/{int(expected_dur_sec)}s)"
                now_ts = time.time()
                if now_ts - last_ffmpeg_log_ts < 3.0:
                    continue
                last_ffmpeg_log_ts = now_ts
            append_log(clean)
        rc = proc.wait()
        dt = round(time.time() - t0, 2)
        with JOBS_LOCK:
            job["status"] = "done" if rc == 0 else "error"
            job["progress"] = 100 if rc == 0 else job["progress"]
            job["stage"] = "listo" if rc == 0 else "error"
            job["durationSec"] = dt
            if rc != 0:
                job["error"] = f"Exit code {rc}"
            job["finishedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        append_log(f"FIN status={job['status']} exit={rc} duracion={dt}s")
    except Exception as exc:
        dt = round(time.time() - t0, 2)
        append_log(f"ERROR: {exc}")
        with JOBS_LOCK:
            job["status"] = "error"
            job["stage"] = "error"
            job["durationSec"] = dt
            job["error"] = str(exc)
            job["finishedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _delete_reel_files(key: str) -> list[str]:
    removed = []
    if not SAFE_KEY_RE.match(key):
        raise ValueError("key inválido (ej. 0.1_reel1 o 0.1_youtube)")
    export_resolved = EXPORT_DIR.resolve()
    for p in list(EXPORT_DIR.iterdir()):
        if p.is_file() and (p.name.startswith(f"{key}.") or p.name == f"{key}_mux.mp4" or p.name == f"{key}_meta.json"):
            rp = p.resolve()
            if rp.parent == export_resolved:
                rp.unlink(missing_ok=True)
                removed.append(p.name)
    hf_dir = (EXPORT_DIR / f"_hf_{key}").resolve()
    if hf_dir.exists() and hf_dir.parent == export_resolved and hf_dir.is_dir():
        shutil.rmtree(hf_dir, ignore_errors=True)
        removed.append(f"_hf_{key}/")
    return removed


def _load_published() -> dict:
    if not PUBLISHED_PATH.exists():
        return {}
    try:
        raw = json.loads(PUBLISHED_PATH.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


def _save_published(data: dict):
    EXPORT_DIR.mkdir(exist_ok=True)
    tmp = PUBLISHED_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(PUBLISHED_PATH)


def _list_generated(summary: bool = False) -> list[dict]:
    EXPORT_DIR.mkdir(exist_ok=True)
    grouped = {}
    meta_paths: dict[str, Path] = {}
    for p in sorted(EXPORT_DIR.iterdir()):
        if not p.is_file() or p.name.startswith("."):
            continue
        m_yt = re.match(r"^(.+)_youtube(?:_meta)?\.(mp4|mp3|srt|json)$", p.name)
        m_r = re.match(r"^(.+)_reel([1-9]\d*)\.(mp4|mp3|srt|json)$", p.name)
        if m_yt:
            mod_id, slot_val, ext = m_yt.group(1), "youtube", m_yt.group(2)
            key = f"{mod_id}_youtube"
            if p.name.endswith("_meta.json"):
                ext = "meta"
        elif m_r:
            mod_id, slot_val, ext = m_r.group(1), int(m_r.group(2)), m_r.group(3)
            key = f"{mod_id}_reel{slot_val}"
        else:
            continue
        st = p.stat()
        if summary:
            entry = grouped.setdefault(key, {
                "key": key,
                "moduleId": mod_id,
                "slot": slot_val,
                "files": {},
                "updatedAt": st.st_mtime,
            })
        else:
            entry = grouped.setdefault(key, {
                "key": key,
                "moduleId": mod_id,
                "slot": slot_val,
                "title": "",
                "hook": "",
                "script": "",
                "visuals": "",
                "description": "",
                "tags": [],
                "durationSec": None,
                "voice": "es-MX-DaliaNeural",
                "angle": "",
                "igCaption": "",
                "files": {},
                "updatedAt": st.st_mtime,
            })
        if st.st_mtime > entry["updatedAt"]:
            entry["updatedAt"] = st.st_mtime
        entry["files"][ext] = {
            "name": p.name,
            "size": st.st_size,
            "url": f"/api/file/{p.name}",
        }
        if ext in ("json", "meta"):
            meta_paths[key] = p

    items = list(grouped.values())
    pub_map = _load_published()
    for it in items:
        key = it["key"]
        p_pub = pub_map.get(key, {}) if isinstance(pub_map.get(key), dict) else {}
        it["published"] = {plat: bool(p_pub.get(plat)) for plat in VALID_PLATFORMS}
        has_mp4 = "mp4" in it["files"]
        if summary and not has_mp4:
            continue
        mp = meta_paths.get(key)
        if mp is not None:
            try:
                j = json.loads(mp.read_text(encoding="utf-8"))
                it["title"] = str(j.get("title", "") or "")
                it["hook"] = str(j.get("hook", "") or "")
                it["igCaption"] = str(j.get("ig_caption") or j.get("igCaption") or "").strip()
                it["durationSec"] = j.get("durationSec")
                if it["slot"] == "youtube" or not summary:
                    it["description"] = str(j.get("description", "") or "")
                if not summary:
                    it["script"] = str(j.get("script", "") or "")
                    it["visuals"] = str(j.get("visuals", "") or "")
                    it["tags"] = j.get("tags", []) if isinstance(j.get("tags"), list) else []
                    it["voice"] = str(j.get("voice", "es-MX-DaliaNeural") or "es-MX-DaliaNeural")
                    it["angle"] = str(j.get("angle", "") or "")
            except Exception:
                pass
        if not it.get("igCaption"):
            it["igCaption"] = build_ig_caption(it["moduleId"], it.get("title", ""), it.get("hook", ""), it["slot"])
    items.sort(key=lambda x: x["updatedAt"], reverse=True)
    return items


def _render_local_repo_html() -> bytes:
    """Página local LAN/Tailscale para descargar MP4 directo de la SSD sin pasar por Cloudflare."""
    EXPORT_DIR.mkdir(exist_ok=True)
    files = []
    for p in EXPORT_DIR.iterdir():
        if p.is_file() and p.suffix.lower() == ".mp4" and SAFE_NAME_RE.match(p.name):
            st = p.stat()
            stem = p.stem
            mod_id, slot_val, title, hook, ig_cap = "", 1, stem, "", ""
            m_yt = re.match(r"^(.+)_youtube$", stem)
            m_r = re.match(r"^(.+)_reel([1-9]\d*)$", stem)
            if m_yt:
                mod_id, slot_val = m_yt.group(1), "youtube"
            elif m_r:
                mod_id, slot_val = m_r.group(1), int(m_r.group(2))
            for cand in (EXPORT_DIR / f"{stem}.json", EXPORT_DIR / f"{stem}_meta.json"):
                if cand.exists():
                    try:
                        j = json.loads(cand.read_text(encoding="utf-8"))
                        title = str(j.get("title") or title).strip()
                        hook = str(j.get("hook") or "").strip()
                        ig_cap = str(j.get("ig_caption") or j.get("igCaption") or "").strip()
                        break
                    except Exception:
                        pass
            if not ig_cap and mod_id:
                ig_cap = build_ig_caption(mod_id, title, hook, slot_val)
            files.append((st.st_mtime, p.name, st.st_size, title, ig_cap))
    files.sort(key=lambda x: x[0], reverse=True)

    cards = []
    count_reel = 0
    count_yt = 0
    for mtime, name, size, title, ig_cap in files:
        mb = f"{size / (1024 * 1024):.2f} MB"
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(mtime))
        enc = html.escape(name)
        enc_title = html.escape(title)
        enc_cap = html.escape(ig_cap or f"{title} — https://jovenesstem.com")
        is_yt = name.lower().endswith("_youtube.mp4")
        if is_yt:
            count_yt += 1
        else:
            count_reel += 1
        kind_cls = "yt" if is_yt else "reel"
        kind_lbl = "YOUTUBE" if is_yt else "REEL"
        search_val = html.escape(f"{name} {title}".lower())
        cards.append(f"""
        <article class="card" data-kind="{kind_cls}" data-mtime="{mtime:.3f}" data-search="{search_val}">
          <div class="meta">
            <div class="row">
              <span class="kind-pill {kind_cls}">{kind_lbl}</span>
              <strong class="fname">{enc}</strong>
              <span class="badge">{mb} · {ts}</span>
            </div>
            <div class="subtitle">{enc_title}</div>
          </div>
          <div class="actions">
            <button class="btn ghost preview-btn" type="button" data-src="/api/file/{enc}" data-name="{enc}" data-title="{enc_title}" data-kind="{kind_cls}">▶ Preview</button>
            <a class="btn primary" href="/api/file/{enc}?download=1" download="{enc}">Descargar MP4</a>
            <div class="copy-wrap">
              <button class="btn ghost copy-btn" type="button" data-copy="{enc_cap}">Copy</button>
              <div class="copy-tip">{enc_cap}</div>
            </div>
          </div>
        </article>""")

    disk = shutil.disk_usage(ROOT)
    free_gb = disk.free / (1024 ** 3)
    total_gb = disk.total / (1024 ** 3)
    body_cards = "".join(cards) or '<p class="muted empty-msg">No hay archivos MP4 aún.</p>'
    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Repo local · Yepzhi Reels SSD (LAN)</title>
<style>
  * {{ box-sizing: border-box; }}
  :root {{
    --bg-top: #f8f0dd;
    --bg-mid: #f1e3c4;
    --bg-bot: #ead7b0;
    --card: #fcf8ee;
    --card-hover: #fffdf7;
    --ink: #2a1e10;
    --ink-soft: #6b563a;
    --ink-muted: #8b7352;
    --border: rgba(148, 108, 48, 0.22);
    --border-strong: rgba(196, 134, 24, 0.55);
    --gold-a: #d89218;
    --gold-b: #b66e08;
    --shadow-sm: 0 8px 24px rgba(82, 56, 18, 0.08);
    --shadow-md: 0 14px 34px rgba(82, 56, 18, 0.14);
  }}
  html {{ min-height: 100%; }}
  body {{
    margin: 0;
    min-height: 100vh;
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
    color: var(--ink);
    background:
      radial-gradient(960px 420px at 18% -6%, rgba(235, 179, 66, 0.28), transparent 65%),
      radial-gradient(760px 380px at 88% 4%, rgba(214, 152, 54, 0.20), transparent 60%),
      linear-gradient(160deg, var(--bg-top) 0%, var(--bg-mid) 52%, var(--bg-bot) 100%);
    background-attachment: fixed;
    padding: 26px 20px calc(32px + env(safe-area-inset-bottom, 0px));
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  .hero {{
    background: rgba(252, 248, 238, 0.78);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 20px 22px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 16px;
  }}
  .top {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; }}
  .top h1 {{
    margin: 0;
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--ink);
  }}
  .top-right {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 7px 14px; border-radius: 999px;
    background: #fef3c7;
    border: 1px solid rgba(182, 110, 8, 0.36);
    color: #854d0e;
    font-size: 12.5px; font-weight: 700;
    letter-spacing: 0.01em;
    white-space: nowrap;
  }}
  .pill.ssd {{
    background: #f5e6c4;
    border-color: rgba(148, 108, 48, 0.34);
    color: #5c3d12;
  }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
    margin-top: 16px; padding-top: 14px;
    border-top: 1px solid rgba(148, 108, 48, 0.16);
  }}
  .search-input {{
    flex: 1; min-width: 220px;
    background: #fffdf7;
    color: var(--ink);
    border: 1px solid rgba(148, 108, 48, 0.28);
    border-radius: 12px;
    padding: 10px 14px;
    font-size: 14px;
    font-family: inherit;
    outline: none;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }}
  .search-input::placeholder {{ color: var(--ink-muted); }}
  .search-input:focus {{
    border-color: var(--border-strong);
    box-shadow: 0 0 0 3px rgba(216, 146, 24, 0.18);
  }}
  .filter-count {{ font-size: 12.5px; font-weight: 600; color: var(--ink-muted); white-space: nowrap; }}
  .filter-group {{
    display: inline-flex; align-items: center; gap: 4px;
    background: rgba(176, 128, 52, 0.12);
    border: 1px solid rgba(148, 108, 48, 0.24);
    border-radius: 12px;
    padding: 3px;
  }}
  .filter-btn {{
    cursor: pointer; border: none; background: transparent;
    color: var(--ink-soft); font-family: inherit;
    font-size: 12.5px; font-weight: 700;
    padding: 7px 12px; border-radius: 9px;
    transition: background 0.14s ease, color 0.14s ease, box-shadow 0.14s ease;
    white-space: nowrap;
  }}
  .filter-btn:hover {{ color: var(--ink); background: rgba(255, 253, 247, 0.55); }}
  .filter-btn.active {{
    background: linear-gradient(135deg, var(--gold-a), var(--gold-b));
    color: #fffdf7;
    box-shadow: 0 3px 10px rgba(182, 110, 8, 0.26);
  }}
  .sort-btn {{ white-space: nowrap; }}
  .preview-modal {{
    width: min(92vw, 880px);
    max-width: 92vw;
    padding: 0;
    border: 1px solid var(--border-strong);
    border-radius: 20px;
    background: var(--card);
    color: var(--ink);
    box-shadow: 0 28px 70px rgba(40, 28, 15, 0.42);
    overflow: hidden;
  }}
  .preview-modal.is-reel {{ width: min(92vw, 440px); }}
  .preview-modal::backdrop {{
    background: rgba(34, 23, 11, 0.62);
    backdrop-filter: blur(5px);
    -webkit-backdrop-filter: blur(5px);
  }}
  .preview-head {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 14px 18px;
    background: #f7ecd4;
    border-bottom: 1px solid var(--border);
  }}
  .preview-meta {{ min-width: 0; }}
  .preview-meta strong {{ display: block; font-size: 15px; color: var(--ink); }}
  .preview-meta span {{ display: block; font-size: 12.5px; color: var(--ink-soft); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .preview-body {{
    background: #1a1209;
    display: flex; align-items: center; justify-content: center;
    padding: 8px;
  }}
  .preview-body video {{
    display: block;
    max-width: 100%;
    max-height: 76vh;
    width: 100%;
    border-radius: 12px;
    background: #000;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12.5px;
    background: #efe0be;
    color: #7c4a08;
    padding: 3px 8px;
    border-radius: 7px;
    word-break: break-all;
  }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; }}
  .grid.compact {{ grid-template-columns: 1fr; gap: 10px; }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 14px 18px;
    display: flex; flex-direction: column; gap: 10px;
    position: relative;
    box-shadow: var(--shadow-sm);
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease, background 0.16s ease;
  }}
  .card:hover {{
    transform: translateY(-2px);
    background: var(--card-hover);
    border-color: var(--border-strong);
    box-shadow: var(--shadow-md);
  }}
  .grid.compact .card {{ flex-direction: row; align-items: center; justify-content: space-between; padding: 13px 18px; }}
  .meta {{ display: flex; flex-direction: column; gap: 4px; min-width: 0; flex: 1; }}
  .row {{ display: flex; justify-content: flex-start; gap: 9px; align-items: center; flex-wrap: wrap; }}
  .kind-pill {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.06em;
  }}
  .kind-pill.reel {{
    background: #fef3c7;
    color: #92400e;
    border: 1px solid rgba(180, 83, 9, 0.25);
  }}
  .kind-pill.yt {{
    background: #fde8d7;
    color: #9a3412;
    border: 1px solid rgba(154, 52, 18, 0.24);
  }}
  .fname {{ font-size: 15px; font-weight: 800; color: var(--ink); letter-spacing: -0.01em; }}
  .subtitle {{ font-size: 13px; color: var(--ink-soft); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .badge {{
    font-size: 12px; font-weight: 600; color: var(--ink-muted);
    background: rgba(176, 128, 52, 0.10);
    padding: 2px 9px; border-radius: 999px; white-space: nowrap;
  }}
  .actions {{ display: flex; gap: 8px; flex-wrap: nowrap; align-items: center; flex-shrink: 0; }}
  .btn {{
    text-decoration: none; cursor: pointer;
    border: none; border-radius: 11px;
    padding: 9px 15px; font-size: 13px; font-weight: 700;
    font-family: inherit;
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    transition: transform 0.14s ease, filter 0.14s ease, background 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease;
  }}
  .btn.primary {{
    background: linear-gradient(135deg, var(--gold-a), var(--gold-b));
    color: #fffdf7;
    box-shadow: 0 6px 16px rgba(182, 110, 8, 0.26);
  }}
  .btn.primary:hover {{ filter: brightness(1.06); transform: translateY(-1px); box-shadow: 0 8px 20px rgba(182, 110, 8, 0.34); }}
  .btn.ghost {{
    background: rgba(176, 128, 52, 0.11);
    color: #3b2a14;
    border: 1px solid rgba(148, 108, 48, 0.30);
  }}
  .btn.ghost:hover {{
    background: rgba(196, 134, 24, 0.19);
    border-color: rgba(182, 110, 8, 0.52);
    color: #261808;
    transform: translateY(-1px);
  }}
  .btn.ok {{
    background: #e4f0d8 !important;
    border-color: #65a30d !important;
    color: #365314 !important;
  }}
  .copy-wrap {{ position: relative; display: inline-flex; }}
  .copy-tip {{
    position: absolute; bottom: calc(100% + 10px); left: 50%; transform: translateX(-50%) translateY(4px);
    width: 330px; max-width: 78vw; padding: 11px 13px; border-radius: 12px;
    background: #281c0f; color: #faf2e1;
    border: 1px solid rgba(216, 146, 24, 0.55);
    font-size: 12px; line-height: 1.45; white-space: pre-wrap;
    box-shadow: 0 18px 42px rgba(40, 28, 15, 0.38);
    opacity: 0; visibility: hidden; pointer-events: none; z-index: 40;
    transition: opacity 0.16s ease, transform 0.16s ease;
  }}
  @media (hover: hover) and (pointer: fine) {{
    .copy-wrap:hover .copy-tip, .copy-wrap:focus-within .copy-tip {{ opacity: 1; visibility: visible; transform: translateX(-50%) translateY(0); }}
  }}
  .muted {{ color: var(--ink-muted); }}
  .live-bar {{
    background: linear-gradient(135deg, #fff9e8, #f7e6bd);
    border: 1.5px solid rgba(196, 134, 24, 0.58);
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-sm);
  }}
  .live-bar[hidden] {{ display: none; }}
  .live-head {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; margin-bottom: 9px; font-size: 13.5px; color: #3b2a14; }}
  .live-title {{ display: inline-flex; align-items: center; gap: 8px; font-weight: 800; }}
  .live-dot {{ width: 9px; height: 9px; border-radius: 999px; background: #d97706; box-shadow: 0 0 0 4px rgba(217, 119, 6, 0.22); animation: pulseLive 1.4s ease-in-out infinite; }}
  @keyframes pulseLive {{ 0%,100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.45; transform: scale(0.85); }} }}
  .live-meta {{ font-weight: 700; color: #7c4a08; font-size: 12.5px; }}
  .live-track {{ width: 100%; height: 11px; border-radius: 999px; background: rgba(148, 108, 48, 0.18); overflow: hidden; }}
  .live-fill {{ height: 100%; width: 0%; border-radius: 999px; background: linear-gradient(90deg, #f59e0b, #d97706, #b45309); transition: width 0.5s ease; }}
  .live-sub {{ margin-top: 7px; font-size: 12px; font-weight: 600; color: var(--ink-soft); display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; }}
  .live-hw {{ margin-top: 9px; padding-top: 8px; border-top: 1px dashed rgba(148, 108, 48, 0.24); display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .hw-chip {{ font-size: 11.5px; font-weight: 700; color: #5c3d12; background: rgba(255, 253, 247, 0.72); border: 1px solid rgba(148, 108, 48, 0.24); border-radius: 999px; padding: 3px 10px; white-space: nowrap; }}
  .hw-chip.gpu {{ color: #92400e; background: #fef3c7; border-color: rgba(180, 83, 9, 0.34); }}
  .empty-msg {{ text-align: center; padding: 28px; background: var(--card); border: 1px dashed var(--border); border-radius: 16px; }}
  .card.hidden {{ display: none !important; }}
  @media (max-width: 680px) {{
    body {{ padding: 14px 12px calc(24px + env(safe-area-inset-bottom, 0px)); }}
    .hero {{ padding: 16px; border-radius: 16px; }}
    .top h1 {{ font-size: 20px; }}
    .top-right {{ width: 100%; justify-content: flex-start; gap: 8px; }}
    .top-right .btn {{ flex: 1 1 auto; }}
    .pill {{ flex: 1 1 auto; justify-content: center; font-size: 12px; padding: 8px 11px; }}
    .btn {{ min-height: 44px; }}
    .search-input {{ min-height: 44px; width: 100%; font-size: 16px; }}
    .grid.compact .card {{ flex-direction: column; align-items: stretch; gap: 11px; padding: 14px; }}
    .subtitle {{ white-space: normal; }}
    .actions {{ width: 100%; flex-wrap: wrap; }}
    .actions .preview-btn {{ flex: 1 1 100%; }}
    .actions .btn.primary {{ flex: 1.3; }}
    .copy-wrap {{ flex: 0.9; }}
    .copy-wrap .copy-btn {{ width: 100%; }}
    .filter-group {{ width: 100%; justify-content: space-between; }}
    .filter-btn {{ flex: 1; min-height: 44px; text-align: center; padding: 8px 6px; }}
    .sort-btn {{ flex: 1 1 auto; min-height: 44px; }}
    .filter-count {{ width: 100%; text-align: right; }}
    .preview-modal, .preview-modal.is-reel {{ width: calc(100vw - 20px); max-width: calc(100vw - 20px); max-height: 90dvh; border-radius: 16px; }}
    .preview-head {{ padding: 12px 14px; }}
    .preview-head .btn {{ min-height: 44px; flex-shrink: 0; }}
    .preview-body video {{ max-height: 68dvh; }}
    .copy-tip {{ left: auto; right: 0; transform: translateY(4px); width: min(300px, 86vw); }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div class="top">
      <h1>Repo local · Mini PC yzai</h1>
      <div class="top-right">
        <span class="pill ssd"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="2.5"/><path d="M7 14h.01M11 14h.01M15 14h2"/></svg><span id="ssd-pill-txt">{free_gb:.1f} GB libres / {total_gb:.0f} GB</span></span>
        <span class="pill">● LAN directo · 0 MB Cloudflare</span>
        <button class="btn ghost" type="button" onclick="location.reload()">↻ Actualizar</button>
      </div>
    </div>
    <div class="toolbar">
      <input class="search-input" id="search-box" type="search" placeholder="Buscar módulo o archivo (ej. 0.4, youtube, reel2)…" autocomplete="off" />
      <div class="filter-group" role="group" aria-label="Filtrar por tipo">
        <button class="filter-btn active" type="button" data-filter="reel">Reels ({count_reel})</button>
        <button class="filter-btn" type="button" data-filter="yt">YouTube ({count_yt})</button>
        <button class="filter-btn" type="button" data-filter="all">Todos ({len(files)})</button>
      </div>
      <button class="btn ghost sort-btn" id="sort-btn" type="button" data-sort="desc">↓ Más recientes</button>
      <span class="filter-count" id="filter-count">{count_reel} de {len(files)} visibles</span>
    </div>
  </header>
  <section class="live-bar" id="live-progress-card" hidden>
    <div class="live-head">
      <span class="live-title"><span class="live-dot"></span><span id="live-title-txt">Renderizando…</span></span>
      <span class="live-meta" id="live-pct-txt">0%</span>
    </div>
    <div class="live-track"><div class="live-fill" id="live-fill"></div></div>
    <div class="live-sub">
      <span id="live-stage-txt">Etapa: iniciando</span>
      <span id="live-eta-txt"></span>
    </div>
    <div class="live-hw" id="live-hw-row" hidden></div>
  </section>
  <div class="grid compact" id="repo-grid">{body_cards}</div>
</div>
<dialog id="preview-modal" class="preview-modal">
  <div class="preview-head">
    <div class="preview-meta">
      <strong id="preview-name"></strong>
      <span id="preview-title"></span>
    </div>
    <button class="btn ghost" id="preview-close" type="button">✕ Cerrar</button>
  </div>
  <div class="preview-body">
    <video id="preview-video" controls playsinline webkit-playsinline preload="none"></video>
  </div>
</dialog>
<script>
  function copyText(text, btn) {{
    const done = (ok) => {{
      const prev = btn.dataset.prevLabel || btn.textContent;
      btn.dataset.prevLabel = prev;
      btn.textContent = ok ? '¡Copiado!' : 'No se pudo copiar';
      if (ok) btn.classList.add('ok');
      setTimeout(() => {{ btn.textContent = prev; btn.classList.remove('ok'); }}, 1500);
    }};
    const fallback = () => {{
      let ok = false;
      try {{
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.contentEditable = 'true';
        ta.readOnly = false;
        ta.style.position = 'fixed';
        ta.style.top = '0';
        ta.style.left = '-9999px';
        ta.style.fontSize = '16px';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.focus({{ preventScroll: true }});
        const sel = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(ta);
        if (sel) {{
          sel.removeAllRanges();
          sel.addRange(range);
        }}
        ta.select();
        ta.setSelectionRange(0, text.length);
        ok = document.execCommand('copy');
        if (sel) sel.removeAllRanges();
        ta.remove();
      }} catch (e) {{}}
      done(ok);
    }};
    if (window.isSecureContext && navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(text).then(() => done(true)).catch(fallback);
    }} else {{
      fallback();
    }}
  }}
  document.querySelectorAll('.copy-btn').forEach(btn => {{
    btn.addEventListener('click', () => copyText(btn.dataset.copy || '', btn));
  }});
  const searchBox = document.getElementById('search-box');
  const filterCount = document.getElementById('filter-count');
  const sortBtn = document.getElementById('sort-btn');
  const repoGrid = document.getElementById('repo-grid');
  const filterBtns = Array.from(document.querySelectorAll('.filter-btn'));
  const cards = Array.from(document.querySelectorAll('#repo-grid .card'));
  const totalCards = cards.length;
  let activeFilter = 'reel';
  let sortDir = 'desc';

  function applyFilters() {{
    const q = (searchBox ? searchBox.value : '').trim().toLowerCase();
    let shown = 0;
    cards.forEach(c => {{
      const matchKind = activeFilter === 'all' || c.dataset.kind === activeFilter;
      const matchText = !q || (c.dataset.search || '').includes(q);
      const visible = matchKind && matchText;
      c.classList.toggle('hidden', !visible);
      if (visible) shown += 1;
    }});
    if (filterCount) filterCount.textContent = shown + ' de ' + totalCards + ' visibles';
  }}

  function applySort() {{
    if (!repoGrid) return;
    cards.sort((a, b) => {{
      const ta = parseFloat(a.dataset.mtime || '0');
      const tb = parseFloat(b.dataset.mtime || '0');
      return sortDir === 'desc' ? (tb - ta) : (ta - tb);
    }});
    cards.forEach(c => repoGrid.appendChild(c));
    if (sortBtn) {{
      sortBtn.dataset.sort = sortDir;
      sortBtn.textContent = sortDir === 'desc' ? '↓ Más recientes' : '↑ Más antiguos';
    }}
  }}

  if (searchBox) searchBox.addEventListener('input', applyFilters);
  filterBtns.forEach(btn => {{
    btn.addEventListener('click', () => {{
      activeFilter = btn.dataset.filter || 'all';
      filterBtns.forEach(b => b.classList.toggle('active', b === btn));
      applyFilters();
    }});
  }});
  if (sortBtn) {{
    sortBtn.addEventListener('click', () => {{
      sortDir = sortDir === 'desc' ? 'asc' : 'desc';
      applySort();
      applyFilters();
    }});
  }}
  applyFilters();

  // On-demand Preview modal (0 bytes fetched until user clicks ▶ Preview)
  const previewModal = document.getElementById('preview-modal');
  const previewVideo = document.getElementById('preview-video');
  const previewName = document.getElementById('preview-name');
  const previewTitle = document.getElementById('preview-title');
  const previewClose = document.getElementById('preview-close');

  function closePreview() {{
    if (previewVideo) {{
      previewVideo.pause();
      previewVideo.removeAttribute('src');
      previewVideo.load();
    }}
    if (previewModal && previewModal.open) previewModal.close();
  }}

  document.querySelectorAll('.preview-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      if (!previewModal || !previewVideo) return;
      const isReel = btn.dataset.kind === 'reel';
      previewModal.classList.toggle('is-reel', isReel);
      if (previewName) previewName.textContent = btn.dataset.name || '';
      if (previewTitle) previewTitle.textContent = btn.dataset.title || '';
      previewVideo.src = btn.dataset.src || '';
      previewModal.showModal();
      previewVideo.play().catch(() => {{}});
    }});
  }});
  if (previewClose) previewClose.addEventListener('click', closePreview);
  if (previewModal) {{
    previewModal.addEventListener('close', () => {{
      if (previewVideo) {{
        previewVideo.pause();
        previewVideo.removeAttribute('src');
        previewVideo.load();
      }}
    }});
    previewModal.addEventListener('click', (e) => {{
      if (e.target === previewModal) closePreview();
    }});
  }}

  // Live render progress poller (ultra-light ~180 bytes; pauses when tab hidden)
  const liveCard = document.getElementById('live-progress-card');
  const liveTitle = document.getElementById('live-title-txt');
  const livePct = document.getElementById('live-pct-txt');
  const liveFill = document.getElementById('live-fill');
  const liveStage = document.getElementById('live-stage-txt');
  const liveEta = document.getElementById('live-eta-txt');
  const liveHw = document.getElementById('live-hw-row');
  const ssdPillTxt = document.getElementById('ssd-pill-txt');
  let _wasLiveActive = false;
  let _lastTarget = '';
  let _errStreak = 0;
  let _idleGraceDone = false;
  let _liveTimer = null;

  function isVideoPlaying() {{
    const vs = document.querySelectorAll('video');
    for (let i = 0; i < vs.length; i++) {{
      if (!vs[i].paused && !vs[i].ended) return true;
    }}
    return false;
  }}

  function fmtEta(sec) {{
    if (sec == null || !isFinite(sec) || sec <= 0) return '';
    const m = Math.floor(sec / 60);
    const s = Math.round(sec % 60);
    return m > 0 ? ('ETA ~' + m + 'm ' + (s < 10 ? '0' : '') + s + 's') : ('ETA ~' + s + 's');
  }}

  function renderHwChips(hw) {{
    if (ssdPillTxt && hw && hw.ssdFree != null && hw.ssdTot != null) {{
      ssdPillTxt.textContent = hw.ssdFree.toFixed(1) + ' GB libres / ' + hw.ssdTot + ' GB';
    }}
    if (!liveHw) return;
    if (!hw || typeof hw !== 'object') {{ liveHw.hidden = true; return; }}
    const chips = [];
    if (hw.gpu != null) chips.push('<span class="hw-chip gpu">GPU ' + hw.gpu + '%</span>');
    if (hw.cpu != null) chips.push('<span class="hw-chip">CPU ' + hw.cpu + '%</span>');
    if (hw.ramGb != null && hw.ramTot != null) chips.push('<span class="hw-chip">RAM ' + hw.ramGb + '/' + hw.ramTot + ' GB</span>');
    if (hw.tempC != null) chips.push('<span class="hw-chip">' + hw.tempC + '°C</span>');
    liveHw.innerHTML = chips.join('');
    liveHw.hidden = chips.length === 0;
  }}

  async function pollLiveLocal() {{
    clearTimeout(_liveTimer);
    _liveTimer = null;
    if (document.hidden) return;
    let ctrl = null;
    let abortId = null;
    let nextDelay = 0;
    try {{
      ctrl = new AbortController();
      abortId = setTimeout(() => ctrl.abort(), 4000);
      const r = await fetch('/api/live-progress', {{ cache: 'no-store', signal: ctrl.signal }});
      clearTimeout(abortId);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const d = await r.json();
      _errStreak = 0;
      const active = Boolean(d.active);
      if (active && liveCard) {{
        _idleGraceDone = false;
        const curTarget = String(d.target || '');
        if (_lastTarget && curTarget && curTarget !== _lastTarget && !isVideoPlaying()) {{
          location.reload();
          return;
        }}
        _lastTarget = curTarget;
        _wasLiveActive = true;
        liveCard.hidden = false;
        const pct = Math.max(1, Math.min(100, Number(d.pct || 0)));
        if (liveTitle) liveTitle.textContent = 'Renderizando: ' + curTarget + (d.queued ? ' (+' + d.queued + ' en cola)' : '');
        if (livePct) livePct.textContent = pct.toFixed(1) + '%';
        if (liveFill) liveFill.style.width = pct + '%';
        if (liveStage) liveStage.textContent = 'Etapa: ' + (d.stage || 'procesando') + (d.totalFrames ? (' · frame ' + (d.doneFrames || 0) + '/' + d.totalFrames) : '');
        if (liveEta) liveEta.textContent = fmtEta(d.etaSec);
        renderHwChips(d.hw);
        nextDelay = 1000;
      }} else if (liveCard) {{
        if (_wasLiveActive && !_idleGraceDone) {{
          _idleGraceDone = true;
          nextDelay = 2000;
        }} else {{
          liveCard.hidden = true;
          if (liveHw) liveHw.hidden = true;
          if (_wasLiveActive && !isVideoPlaying()) {{
            location.reload();
            return;
          }}
          _wasLiveActive = false;
          _lastTarget = '';
        }}
      }}
    }} catch (e) {{
      if (abortId) clearTimeout(abortId);
      // Si había render activo y ocurrió un micro-corte Wi-Fi o timeout, reintentar automáticamente
      if (_wasLiveActive && _errStreak < 15) {{
        _errStreak += 1;
        nextDelay = 2000;
      }}
    }}
    // 1 s mientras hay render activo (2 s al reintentar) — 0 polling en reposo
    if (nextDelay > 0 && !document.hidden) {{
      _liveTimer = setTimeout(pollLiveLocal, nextDelay);
    }}
  }}
  pollLiveLocal();
  document.addEventListener('visibilitychange', () => {{
    if (!document.hidden) {{ clearTimeout(_liveTimer); pollLiveLocal(); }}
    else clearTimeout(_liveTimer);
  }});
</script>
</body>
</html>"""
    return page.encode("utf-8")


class ReelsHandler(BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
        else:
            self.send_header("Access-Control-Allow-Origin", "https://yepzhi.com")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Reels-Token")
        self.send_header("Access-Control-Expose-Headers", "Content-Range, Accept-Ranges, Content-Length")

    def _authorized(self) -> bool:
        if not API_TOKEN:
            return True
        tok = self.headers.get("X-Reels-Token", "")
        if not tok:
            auth = self.headers.get("Authorization", "")
            if auth.startswith("Bearer "):
                tok = auth[7:].strip()
        return tok == API_TOKEN

    def _json(self, data, status=200):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self._cors()
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/local", "/local/"):
            if _is_cf_request(self.headers):
                msg = b"Solo disponible en tu red local (LAN)."
                self.send_response(403)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(msg)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(msg)
                return
            raw = _render_local_repo_html()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/health":
            disk = shutil.disk_usage(ROOT)
            load = os.getloadavg() if hasattr(os, "getloadavg") else (0, 0, 0)
            lan_ip = _get_lan_ip()
            tools = {
                "ffmpeg": bool(shutil.which("ffmpeg")),
                "edge-tts": (ROOT / ".venv" / "bin" / "edge-tts").exists() or bool(shutil.which("edge-tts")),
                "whisper": (ROOT / ".venv" / "bin" / "whisper").exists() or bool(shutil.which("whisper")),
                "chrome": bool(shutil.which("google-chrome") or shutil.which("chromium")),
                "node": bool(shutil.which("node")),
                "npx": bool(shutil.which("npx")),
            }
            return self._json({
                "ok": True,
                "service": "yepzhi-reels-minipc",
                "storage": str(EXPORT_DIR),
                "model": "Deshabilitado (guiones curados)",
                "qwenEndpoint": "deshabilitado",
                "diskFreeGb": round(disk.free / (1024 ** 3), 1),
                "diskTotalGb": round(disk.total / (1024 ** 3), 1),
                "loadAvg": [round(x, 2) for x in load],
                "pid": os.getpid(),
                "queueLength": RENDER_QUEUE.qsize(),
                "lanIp": lan_ip,
                "localUrl": f"http://{lan_ip}:{PORT}/local",
                "tools": tools,
            })

        if path == "/api/files":
            qs = parse_qs(parsed.query or "")
            summary = qs.get("summary", ["0"])[0].lower() in ("1", "true", "yes")
            return self._json({"ok": True, "summary": summary, "items": _list_generated(summary=summary)})

        if path.startswith("/api/script/"):
            key = unquote(path[len("/api/script/"):]).strip()
            if not SAFE_KEY_RE.match(key):
                return self._json({"ok": False, "error": "key inválido"}, 400)
            fname = f"{key}_meta.json" if key.endswith("_youtube") else f"{key}.json"
            fpath = (EXPORT_DIR / fname).resolve()
            if fpath.parent != EXPORT_DIR.resolve():
                return self._json({"ok": False, "error": "Ruta inválida"}, 400)
            if not fpath.exists():
                return self._json({"ok": True, "key": key, "exists": False, "data": None})
            try:
                data = json.loads(fpath.read_text(encoding="utf-8"))
                return self._json({"ok": True, "key": key, "exists": True, "updatedAt": fpath.stat().st_mtime, "data": data})
            except Exception as exc:
                return self._json({"ok": False, "error": f"JSON inválido: {exc}"}, 500)

        if path == "/api/live-progress":
            return self._json(_detect_live_progress())

        if path == "/api/jobs":
            with JOBS_LOCK:
                jobs_copy = list(JOBS)
            lp = _detect_live_progress()
            if lp.get("active") and lp.get("source") == "cli":
                if not any(j.get("status") == "running" and j.get("target") == lp.get("target") for j in jobs_copy):
                    jobs_copy.insert(0, {
                        "id": f"cli_{lp.get('target')}",
                        "kind": "reel-3d",
                        "target": lp.get("target"),
                        "status": "running",
                        "progress": lp.get("pct") or 0,
                        "stage": lp.get("stage") or "blender3d",
                        "doneFrames": lp.get("doneFrames"),
                        "totalFrames": lp.get("totalFrames"),
                        "etaSec": lp.get("etaSec"),
                        "log": [f"Blender 3D EEVEE Next: {lp.get('doneFrames')}/{lp.get('totalFrames')} frames ({lp.get('pct')}%)"],
                    })
            return self._json({"ok": True, "jobs": jobs_copy})

        if path == "/api/style":
            content = STYLE_PATH.read_text(encoding="utf-8") if STYLE_PATH.exists() else ""
            updated_at = STYLE_PATH.stat().st_mtime if STYLE_PATH.exists() else None
            return self._json({"ok": True, "content": content, "updatedAt": updated_at})

        if path.startswith("/api/storyboard/"):
            mod_id = unquote(path[len("/api/storyboard/"):]).strip()
            if not SAFE_MOD_RE.match(mod_id):
                return self._json({"ok": False, "error": "moduleId inválido"}, 400)
            sb_path = (STORYBOARDS_DIR / f"{mod_id}.json").resolve()
            if sb_path.parent != STORYBOARDS_DIR.resolve():
                return self._json({"ok": False, "error": "Ruta inválida"}, 400)
            if sb_path.exists():
                try:
                    sb = json.loads(sb_path.read_text(encoding="utf-8"))
                    return self._json({"ok": True, "moduleId": mod_id, "exists": True, "storyboard": sb})
                except Exception as exc:
                    return self._json({"ok": False, "error": f"JSON inválido en disco: {exc}"}, 500)
            return self._json({"ok": True, "moduleId": mod_id, "exists": False, "storyboard": {"module_id": mod_id, "scenes": []}})

        if path.startswith("/api/preview-3d/"):
            rest = unquote(path[len("/api/preview-3d/"):]).strip("/")
            parts = rest.split("/")
            if len(parts) != 2 or not SAFE_KEY_RE.match(parts[0]) or not re.match(r"^f[123]\.png$", parts[1]):
                return self._json({"ok": False, "error": "Ruta preview inválida"}, 400)
            pdir = (EXPORT_DIR / "_preview3d" / parts[0]).resolve()
            fpath = (pdir / parts[1]).resolve()
            if fpath.parent != pdir or not fpath.is_file():
                return self._json({"ok": False, "error": "Preview no encontrado"}, 404)
            self._serve_file_with_range(fpath)
            return

        if path.startswith("/api/file/"):
            fname = unquote(path[len("/api/file/"):])
            if not SAFE_NAME_RE.match(fname):
                return self._json({"ok": False, "error": "Invalid filename"}, 400)
            fpath = (EXPORT_DIR / fname).resolve()
            if fpath.parent != EXPORT_DIR.resolve() or not fpath.exists():
                return self._json({"ok": False, "error": "File not found"}, 404)
            self._serve_file_with_range(fpath)
            return

        return self._json({"ok": False, "error": "Not found"}, 404)

    def _serve_file_with_range(self, fpath: Path):
        total = fpath.stat().st_size
        ctype = mimetypes.guess_type(fpath.name)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        download = "download=1" in (urlparse(self.path).query or "")

        start, end = 0, total - 1
        status = 200
        if rng and rng.startswith("bytes="):
            try:
                spec = rng.replace("bytes=", "").split(",")[0].strip()
                s_str, e_str = spec.split("-")
                if s_str:
                    start = int(s_str)
                if e_str:
                    end = min(total - 1, int(e_str))
                if start <= end < total:
                    status = 206
                else:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{total}")
                    self._cors()
                    self.end_headers()
                    return
            except Exception:
                pass

        length = end - start + 1
        try:
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass
        self.send_response(status)
        self.send_header("Content-Type", "application/octet-stream" if download else ctype)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{fpath.name}"')
        self._cors()
        self.end_headers()
        try:
            self.wfile.flush()
        except Exception:
            return

        with fpath.open("rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(262144, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, TimeoutError, OSError):
                    break
                remaining -= len(chunk)

    def do_DELETE(self):
        if not self._authorized():
            return self._json({"ok": False, "error": "Unauthorized"}, 401)
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/reel/"):
            key = unquote(parsed.path[len("/api/reel/"):]).strip()
            try:
                removed = _delete_reel_files(key)
                return self._json({"ok": True, "key": key, "removed": removed})
            except ValueError as exc:
                return self._json({"ok": False, "error": str(exc)}, 400)
        return self._json({"ok": False, "error": "Not found"}, 404)

    def do_POST(self):
        if not self._authorized():
            return self._json({"ok": False, "error": "Unauthorized"}, 401)
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or "0")
        body = {}
        if length > 0:
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except Exception:
                return self._json({"ok": False, "error": "Invalid JSON"}, 400)

        if parsed.path == "/api/style":
            content = str(body.get("content") or "")
            if len(content.strip()) < 10:
                return self._json({"ok": False, "error": "ESTILO.md demasiado corto"}, 400)
            STYLE_PATH.write_text(content.rstrip() + "\n", encoding="utf-8")
            return self._json({"ok": True, "updatedAt": STYLE_PATH.stat().st_mtime})

        if parsed.path == "/api/storyboard":
            mod_id = str(body.get("moduleId") or "").strip()
            if not SAFE_MOD_RE.match(mod_id):
                return self._json({"ok": False, "error": "moduleId inválido"}, 400)
            sb = body.get("storyboard")
            if not isinstance(sb, dict) or not isinstance(sb.get("scenes"), list):
                return self._json({"ok": False, "error": "storyboard debe ser un objeto con lista 'scenes'"}, 400)
            sb_clean = dict(sb)
            sb_clean["module_id"] = mod_id
            STORYBOARDS_DIR.mkdir(parents=True, exist_ok=True)
            sb_path = (STORYBOARDS_DIR / f"{mod_id}.json").resolve()
            if sb_path.parent != STORYBOARDS_DIR.resolve():
                return self._json({"ok": False, "error": "Ruta inválida"}, 400)
            sb_path.write_text(json.dumps(sb_clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            vis_cache = (EXPORT_DIR / "_cache" / f"_vis_{mod_id}").resolve()
            if vis_cache.exists() and vis_cache.is_dir() and vis_cache.parent == (EXPORT_DIR / "_cache").resolve():
                shutil.rmtree(vis_cache, ignore_errors=True)
            return self._json({"ok": True, "moduleId": mod_id, "sceneCount": len(sb_clean["scenes"])})

        if parsed.path == "/api/analyze":
            return self._json({
                "ok": False,
                "error": "Qwen está deshabilitado: el análisis automático y la regeneración de guiones están bloqueados.",
            }, 403)

        if parsed.path == "/api/script":
            mod_id = str(body.get("moduleId") or "").strip()
            slot = str(body.get("slot") or "1").strip()
            if not SAFE_MOD_RE.match(mod_id) or not SAFE_SLOT_RE.match(slot) or int(slot) > 20:
                return self._json({"ok": False, "error": "moduleId o slot inválido (1..20)"}, 400)
            script_text = str(body.get("script") or "").strip()
            if not script_text:
                return self._json({"ok": False, "error": "El guion no puede estar vacío"}, 400)
            EXPORT_DIR.mkdir(exist_ok=True)
            out_file = EXPORT_DIR / f"{mod_id}_reel{slot}.json"
            prev_script = ""
            if out_file.exists():
                try:
                    prev_script = str(json.loads(out_file.read_text(encoding="utf-8")).get("script") or "").strip()
                except Exception:
                    prev_script = ""
            s_title = str(body.get("title") or "").strip()
            s_hook = str(body.get("hook") or "").strip()
            s_ig = str(body.get("igCaption") or body.get("ig_caption") or "").strip()
            if not s_ig:
                s_ig = build_ig_caption(mod_id, s_title, s_hook, int(slot))
            payload = {
                "module_id": mod_id,
                "slot": int(slot),
                "title": s_title,
                "voice": "es-MX-DaliaNeural",
                "hook": s_hook,
                "script": script_text,
                "visuals": str(body.get("visuals") or "").strip(),
                "angle": "gancho_conceptual" if slot == "1" else ("aplicacion_dato" if slot == "2" else "dato_extra"),
                "ig_caption": s_ig,
            }
            out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            tts_invalidated = False
            if prev_script and prev_script != script_text:
                for stale in (
                    EXPORT_DIR / f"{mod_id}_reel{slot}.mp3",
                    EXPORT_DIR / f"{mod_id}_reel{slot}.vtt",
                    EXPORT_DIR / f"{mod_id}_reel{slot}_beats.json",
                    EXPORT_DIR / f"{mod_id}_reel{slot}_tts.sha256",
                ):
                    try:
                        if stale.exists():
                            stale.unlink()
                            tts_invalidated = True
                    except Exception:
                        pass
            return self._json({"ok": True, "file": out_file.name, "ttsInvalidated": tts_invalidated, "data": payload})

        if parsed.path == "/api/published":
            key = str(body.get("key") or "").strip()
            platform = str(body.get("platform") or "").strip().lower()
            val = bool(body.get("published"))
            if not SAFE_KEY_RE.match(key):
                return self._json({"ok": False, "error": "key inválido (ej. 0.1_reel1 o 0.1_youtube)"}, 400)
            if platform not in VALID_PLATFORMS:
                return self._json({"ok": False, "error": "platform inválido (ig, yt, tk)"}, 400)
            with PUBLISHED_LOCK:
                data = _load_published()
                cur = data.get(key) if isinstance(data.get(key), dict) else {}
                entry = {plat: bool(cur.get(plat)) for plat in VALID_PLATFORMS}
                entry[platform] = val
                data[key] = entry
                _save_published(data)
            return self._json({"ok": True, "key": key, "published": entry})

        if parsed.path == "/api/reel/delete":
            key = str(body.get("key") or "").strip()
            try:
                removed = _delete_reel_files(key)
                return self._json({"ok": True, "key": key, "removed": removed})
            except ValueError as exc:
                return self._json({"ok": False, "error": str(exc)}, 400)

        if parsed.path == "/api/generate":
            return self._json({
                "ok": False,
                "error": "Qwen está deshabilitado: los 468 guiones curados están protegidos y no se regeneran.",
            }, 403)

        if parsed.path == "/api/preview-3d":
            mod_id = str(body.get("moduleId") or "").strip()
            slot = str(body.get("slot") or "1").strip()
            mode = str(body.get("mode") or "reel").strip().lower()
            if mode not in ("reel", "youtube"):
                mode = "reel"
            if not SAFE_MOD_RE.match(mod_id) or (mode == "reel" and (not SAFE_SLOT_RE.match(slot) or int(slot) > 20)):
                return self._json({"ok": False, "error": "Parámetros inválidos"}, 400)
            lp = _detect_live_progress()
            if lp.get("active"):
                return self._json({
                    "ok": False,
                    "error": f"GPU ocupada renderizando {lp.get('target')} ({lp.get('stage')}). Intenta el Preview 3D al terminar.",
                }, 409)
            blender_bin = shutil.which("blender")
            if not blender_bin:
                return self._json({"ok": False, "error": "Blender 5.0.1 no está instalado en la Mini PC"}, 500)

            slug = mod_id.replace(".", "")
            slug_u = mod_id.replace(".", "_")
            key = f"{mod_id}_youtube" if mode == "youtube" else f"{mod_id}_reel{slot}"
            pdir = EXPORT_DIR / "_preview3d" / key
            pdir.mkdir(parents=True, exist_ok=True)

            # Resolver escena 3D real (dedicada o 8 Arquetipos Cinema 3D)
            if mode == "youtube":
                cand = ROOT / "engine" / "scenes" / f"yt_{slug_u}_intro3d.py"
                scene_script = cand if cand.is_file() else (ROOT / "engine" / "scenes" / "yt_intro3d_generic.py")
                extra_cli = ["--module", mod_id] if scene_script.name == "yt_intro3d_generic.py" else []
                spec_payload = {"frame_count": 360, "width": 1920, "height": 1080, "module_id": mod_id, "pivot_u": 0.48}
            else:
                cand = ROOT / "engine" / "scenes" / f"r{slug}_{slot}_intro3d.py"
                scene_script = cand if cand.is_file() else (ROOT / "engine" / "scenes" / "reel_intro3d_generic.py")
                extra_cli = ["--module", mod_id, "--slot", slot] if scene_script.name == "reel_intro3d_generic.py" else []
                script_data = {}
                sf = EXPORT_DIR / f"{mod_id}_reel{slot}.json"
                if sf.exists():
                    try:
                        script_data = json.loads(sf.read_text(encoding="utf-8"))
                    except Exception:
                        script_data = {}
                spec_payload = {
                    "frame_count": 480,
                    "module_id": mod_id,
                    "slot": int(slot),
                    "title": str(script_data.get("title") or ""),
                    "script": str(script_data.get("script") or ""),
                    "pivot_u": 0.48,
                }

            spec_path = pdir / "spec.json"
            spec_path.write_text(json.dumps(spec_payload, ensure_ascii=False), encoding="utf-8")
            fc = int(spec_payload["frame_count"])
            sample_frames = [
                ("f1.png", "Inicio (15%)", max(1, int(fc * 0.15))),
                ("f2.png", "Giro VTT (55%)", max(2, int(fc * 0.55))),
                ("f3.png", "Clímax (90%)", max(3, int(fc * 0.90))),
            ]
            archetype_info = scene_script.name
            try:
                sys.path.insert(0, str(ROOT / "engine" / "scenes"))
                import cinema_archetypes_3d as arch3d
                rcfg = arch3d.resolve_archetype_config(mod_id, slot=int(slot if mode == "reel" else 1), mode=mode, spec=spec_payload)
                if scene_script.name in ("reel_intro3d_generic.py", "yt_intro3d_generic.py"):
                    archetype_info = f"{rcfg['archetype']} ({rcfg['variant']})"
                else:
                    archetype_info = f"Dedicada: {scene_script.name}"
            except Exception:
                pass

            out_frames = []
            ts = int(time.time())
            try:
                for fn, lbl, fnum in sample_frames:
                    out_png = pdir / fn
                    subprocess.run(
                        [
                            blender_bin, "-b", "--factory-startup",
                            "--python", str(scene_script),
                            "--", "--spec", str(spec_path), "--out", str(out_png),
                            "--fps", "30", "--samples", "8", "--res-scale", "45",
                            "--test-frame", str(fnum), *extra_cli,
                        ],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.PIPE,
                        timeout=60,
                    )
                    out_frames.append({"label": lbl, "frame": fnum, "url": f"/api/preview-3d/{key}/{fn}?t={ts}"})
            except Exception as exc:
                return self._json({"ok": False, "error": f"Falló Preview 3D: {exc}"}, 500)

            return self._json({
                "ok": True,
                "key": key,
                "mode": mode,
                "engine": archetype_info,
                "frames": out_frames,
            })

        if parsed.path == "/api/render":
            mod_id = str(body.get("moduleId") or "").strip()
            slot = str(body.get("slot") or "1").strip()
            # Locked Reel render settings (gold_standard_v4_final · 60fps permanente · Dalia MX +3%)
            if not SAFE_MOD_RE.match(mod_id) or not SAFE_SLOT_RE.match(slot) or int(slot) > 20:
                return self._json({"ok": False, "error": "Parámetros inválidos"}, 400)
            script_rel = f"exportar/{mod_id}_reel{slot}.json"
            if not (ROOT / script_rel).exists():
                return self._json({"ok": False, "error": f"Primero genera o guarda el guion ({script_rel})"}, 400)
            cmd = [
                PYTHON_BIN, str(ROOT / "engine" / "render_reel_gold_v4.py"),
                "--module", mod_id,
                "--slot", slot,
            ]
            job = _record_job("render", f"{mod_id}_reel{slot}", cmd)
            _enqueue_job(job, cmd)
            return self._json({"ok": True, "job": job, "queueLength": RENDER_QUEUE.qsize()}, 202)

        if parsed.path == "/api/render-youtube":
            mod_id = str(body.get("moduleId") or "").strip()
            voice = "es-MX-DaliaNeural"
            rate = str(body.get("rate") or "+6%").strip()
            fps = int(body.get("fps") or 60)
            if not SAFE_MOD_RE.match(mod_id):
                return self._json({"ok": False, "error": "moduleId inválido (ej. 0.1)"}, 400)
            if fps not in (24, 30, 60):
                fps = 60
            if not SAFE_RATE_RE.match(rate):
                rate = "+6%"
            cmd = [
                PYTHON_BIN, str(ROOT / "engine" / "render_youtube.py"),
                "--module", mod_id,
                "--voice", voice,
                "--rate", rate,
                "--fps", str(fps),
            ]
            job = _record_job("youtube", f"{mod_id}_youtube", cmd)
            _enqueue_job(job, cmd)
            return self._json({"ok": True, "job": job, "queueLength": RENDER_QUEUE.qsize()}, 202)

        return self._json({"ok": False, "error": "Not found"}, 404)

    def log_message(self, fmt, *args):
        print(f"[reels-server] {self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    EXPORT_DIR.mkdir(exist_ok=True)
    print(f"Yepzhi Reels SSD Server escuchando en http://{HOST}:{PORT} (exportar: {EXPORT_DIR})", flush=True)
    ThreadingHTTPServer((HOST, PORT), ReelsHandler).serve_forever()
