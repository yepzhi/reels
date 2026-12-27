#!/usr/bin/env python3
"""
Servidor API ligero de Yepzhi Reels para la Mini PC (yzai-local).
Lee/sirve archivos directamente desde ~/reels/exportar/ (SSD local)
y lanza generación (Qwen) + render (Edge TTS + Whisper + FFmpeg) en segundo plano.
Sin dependencias externas (solo librería estándar de Python 3).
"""
import json
import mimetypes
import os
import re
import shutil
import subprocess
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "exportar"
CATALOG_PATH = ROOT / "public" / "jsweb_catalog.json"
VENV_PY = ROOT / ".venv" / "bin" / "python3"
PYTHON_BIN = str(VENV_PY) if VENV_PY.exists() else "python3"

HOST = os.environ.get("REELS_HOST", "127.0.0.1")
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

JOBS_LOCK = threading.Lock()
JOBS = []  # recent jobs (max 30)


def _record_job(kind: str, target: str, cmd: list[str] = None) -> dict:
    job = {
        "id": f"job_{int(time.time()*1000)}",
        "kind": kind,
        "target": target,
        "cmd": " ".join(cmd) if cmd else "",
        "model": os.environ.get("YZAI_MODEL", "qwen3.6-35b-a3b"),
        "status": "running",
        "startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "finishedAt": None,
        "log": [],
        "error": None,
    }
    with JOBS_LOCK:
        JOBS.insert(0, job)
        del JOBS[30:]
    return job


def _run_job(job: dict, cmd: list[str]):
    t0 = time.time()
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
            if clean:
                append_log(clean)
        rc = proc.wait()
        dt = round(time.time() - t0, 2)
        with JOBS_LOCK:
            job["status"] = "done" if rc == 0 else "error"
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
            job["durationSec"] = dt
            job["error"] = str(exc)
            job["finishedAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _list_generated() -> list[dict]:
    EXPORT_DIR.mkdir(exist_ok=True)
    grouped = {}
    for p in sorted(EXPORT_DIR.iterdir()):
        if not p.is_file() or p.name.startswith("."):
            continue
        m = re.match(r"^(.+)_reel([12])\.(mp4|mp3|srt|json)$", p.name)
        if not m:
            continue
        mod_id, slot, ext = m.group(1), m.group(2), m.group(3)
        key = f"{mod_id}_reel{slot}"
        st = p.stat()
        entry = grouped.setdefault(key, {
            "key": key,
            "moduleId": mod_id,
            "slot": int(slot),
            "title": "",
            "hook": "",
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
        if ext == "json":
            try:
                j = json.loads(p.read_text(encoding="utf-8"))
                entry["title"] = j.get("title", "")
                entry["hook"] = j.get("hook", "")
                entry["voice"] = j.get("voice", "")
            except Exception:
                pass
    items = list(grouped.values())
    items.sort(key=lambda x: x["updatedAt"], reverse=True)
    return items


class ReelsHandler(BaseHTTPRequestHandler):
    def _cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
        else:
            self.send_header("Access-Control-Allow-Origin", "https://yepzhi.com")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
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

        if path == "/api/health":
            disk = shutil.disk_usage(ROOT)
            load = os.getloadavg() if hasattr(os, "getloadavg") else (0, 0, 0)
            tools = {
                "ffmpeg": bool(shutil.which("ffmpeg")),
                "edge-tts": (ROOT / ".venv" / "bin" / "edge-tts").exists() or bool(shutil.which("edge-tts")),
                "whisper": (ROOT / ".venv" / "bin" / "whisper").exists() or bool(shutil.which("whisper")),
                "node": bool(shutil.which("node")),
                "npx": bool(shutil.which("npx")),
            }
            return self._json({
                "ok": True,
                "service": "yepzhi-reels-minipc",
                "storage": str(EXPORT_DIR),
                "model": os.environ.get("YZAI_MODEL", "qwen3.6-35b-a3b"),
                "qwenEndpoint": os.environ.get("YZAI_BASE_URL", "http://127.0.0.1:8080/v1"),
                "diskFreeGb": round(disk.free / (1024 ** 3), 1),
                "diskTotalGb": round(disk.total / (1024 ** 3), 1),
                "loadAvg": [round(x, 2) for x in load],
                "pid": os.getpid(),
                "tools": tools,
            })

        if path == "/api/files":
            return self._json({"ok": True, "items": _list_generated()})

        if path == "/api/jobs":
            with JOBS_LOCK:
                return self._json({"ok": True, "jobs": list(JOBS)})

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
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{fpath.name}"')
        self._cors()
        self.end_headers()

        with fpath.open("rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(65536, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except BrokenPipeError:
                    break
                remaining -= len(chunk)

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

        if parsed.path == "/api/generate":
            mod_id = str(body.get("moduleId") or "").strip()
            voice = str(body.get("voice") or "es-MX-DaliaNeural").strip()
            if not SAFE_MOD_RE.match(mod_id):
                return self._json({"ok": False, "error": "moduleId inválido (ej. 0.1)"}, 400)
            cmd = [PYTHON_BIN, str(ROOT / "engine" / "generate_reel_script.py"), "--module", mod_id, "--voice", voice]
            job = _record_job("generate", mod_id, cmd)
            threading.Thread(target=_run_job, args=(job, cmd), daemon=True).start()
            return self._json({"ok": True, "job": job}, 202)

        if parsed.path == "/api/render":
            mod_id = str(body.get("moduleId") or "").strip()
            slot = str(body.get("slot") or "1").strip()
            if not SAFE_MOD_RE.match(mod_id) or slot not in ("1", "2"):
                return self._json({"ok": False, "error": "Parámetros inválidos"}, 400)
            script_rel = f"exportar/{mod_id}_reel{slot}.json"
            if not (ROOT / script_rel).exists():
                return self._json({"ok": False, "error": f"Primero genera el guion ({script_rel})"}, 400)
            cmd = [PYTHON_BIN, str(ROOT / "engine" / "render_reel.py"), "--script", script_rel]
            job = _record_job("render", f"{mod_id}_reel{slot}", cmd)
            threading.Thread(target=_run_job, args=(job, cmd), daemon=True).start()
            return self._json({"ok": True, "job": job}, 202)

        return self._json({"ok": False, "error": "Not found"}, 404)

    def log_message(self, fmt, *args):
        print(f"[reels-server] {self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    EXPORT_DIR.mkdir(exist_ok=True)
    print(f"Yepzhi Reels SSD Server escuchando en http://{HOST}:{PORT} (exportar: {EXPORT_DIR})", flush=True)
    ThreadingHTTPServer((HOST, PORT), ReelsHandler).serve_forever()
