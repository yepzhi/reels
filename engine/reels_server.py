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


def _run_job(job: dict, cmd: list[str]):
    t0 = time.time()
    expected_dur_sec = None
    last_ffmpeg_log_ts = 0.0
    re_audio_dur = re.compile(r"==> Audio completo:\s*(\d+(?:\.\d+)?)s")
    re_ffmpeg_time = re.compile(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)")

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
            # Parse live HyperFrames progress events
            pm = HF_PROGRESS_RE.search(clean)
            if pm:
                try:
                    evt = json.loads(pm.group(1))
                    with JOBS_LOCK:
                        if "pct" in evt:
                            job["progress"] = max(0, min(100, int(evt["pct"])))
                        if "code" in evt:
                            job["stage"] = str(evt["code"])
                except Exception:
                    pass
                continue
            am = re_audio_dur.search(clean)
            if am:
                try:
                    expected_dur_sec = float(am.group(1))
                except Exception:
                    pass
            if "==> Generando voz" in clean:
                with JOBS_LOCK:
                    job["stage"] = "edge-tts"
                    job["progress"] = max(job["progress"], 8)
            elif "==> Construyendo composición HyperFrames" in clean:
                with JOBS_LOCK:
                    job["stage"] = "hyperframes"
                    job["progress"] = max(job["progress"], 15)
            elif "==> Renderizando reel viral" in clean or "==> Componiendo YouTube" in clean or "==> Renderizando YouTube" in clean:
                with JOBS_LOCK:
                    job["stage"] = "youtube-compose" if "YouTube" in clean else "ffmpeg"
                    job["progress"] = max(job["progress"], 45)
            if clean.startswith("frame=") or " time=" in clean:
                tm = re_ffmpeg_time.search(clean)
                if tm and expected_dur_sec and expected_dur_sec > 0:
                    cur_sec = int(tm.group(1)) * 3600 + int(tm.group(2)) * 60 + float(tm.group(3))
                    pct = 45 + int(min(1.0, cur_sec / expected_dur_sec) * 53)
                    with JOBS_LOCK:
                        job["progress"] = max(job["progress"], pct)
                        base_stage = "youtube-compose" if job["kind"] == "youtube" else "ffmpeg"
                        job["stage"] = f"{base_stage} ({int(cur_sec)}s/{int(expected_dur_sec)}s)"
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
    for mtime, name, size, title, ig_cap in files:
        mb = f"{size / (1024 * 1024):.2f} MB"
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(mtime))
        enc = html.escape(name)
        enc_title = html.escape(title)
        enc_cap = html.escape(ig_cap or f"{title} — https://jovenesstem.com")
        is_yt = "_youtube" in name
        preview = f'<video class="vid{" yt" if is_yt else ""}" controls preload="metadata" src="/api/file/{enc}"></video>'
        cards.append(f"""
        <article class="card">
          <div class="meta">
            <div class="row">
              <strong>{enc}</strong>
              <span class="badge">{mb} · {ts}</span>
            </div>
            <div class="subtitle">{enc_title}</div>
          </div>
          {preview}
          <div class="actions">
            <a class="btn" href="/api/file/{enc}?download=1">Descargar MP4</a>
            <div class="copy-wrap">
              <button class="btn ghost copy-btn" type="button" data-copy="{enc_cap}">Copy</button>
              <div class="copy-tip">{enc_cap}</div>
            </div>
          </div>
        </article>""")

    body_cards = "".join(cards) or '<p class="muted">No hay archivos MP4 aún en ~/reels/exportar/.</p>'
    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Repo local · Yepzhi Reels SSD (LAN)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Inter", sans-serif; background: #070b14; color: #f8fafc; padding: 24px; }}
  .wrap {{ max-width: 1140px; margin: 0 auto; }}
  .top {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; margin-bottom: 18px; }}
  .top-right {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .pill {{ display: inline-block; padding: 6px 14px; border-radius: 999px; background: rgba(52,211,153,0.16); border: 1px solid rgba(52,211,153,0.5); color: #6ee7b7; font-size: 13px; font-weight: 700; }}
  .cmd-details {{ background: rgba(15,23,42,0.92); border: 1px solid rgba(56,189,248,0.35); border-radius: 14px; margin-bottom: 20px; overflow: hidden; }}
  .cmd-details summary {{ cursor: pointer; padding: 12px 16px; font-size: 13px; font-weight: 700; color: #bae6fd; list-style: none; display: flex; align-items: center; justify-content: space-between; min-height: 44px; user-select: none; }}
  .cmd-details summary::-webkit-details-marker {{ display: none; }}
  .cmd-details summary::after {{ content: "▾"; color: #7dd3fc; transition: transform 0.16s ease; }}
  .cmd-details[open] summary::after {{ transform: rotate(180deg); }}
  .cmd-bar {{ padding: 14px 16px; border-top: 1px solid rgba(56,189,248,0.2); display: grid; gap: 10px; }}
  .cmd-row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; color: #7dd3fc; word-break: break-all; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }}
  .card {{ background: rgba(15,23,42,0.88); border: 1px solid rgba(148,163,184,0.22); border-radius: 16px; padding: 14px; display: flex; flex-direction: column; gap: 10px; position: relative; }}
  .meta {{ display: flex; flex-direction: column; gap: 3px; min-width: 0; }}
  .row {{ display: flex; justify-content: space-between; gap: 8px; align-items: baseline; flex-wrap: wrap; }}
  .subtitle {{ font-size: 13px; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .badge {{ font-size: 12px; color: #94a3b8; white-space: nowrap; }}
  .vid {{ width: 100%; max-height: 360px; border-radius: 10px; background: #000; }}
  .vid.yt {{ max-height: 220px; }}
  .actions {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
  .btn {{ text-decoration: none; cursor: pointer; border: none; border-radius: 10px; padding: 8px 14px; font-size: 13px; font-weight: 700; background: #38bdf8; color: #090d16; transition: transform 0.14s ease, filter 0.14s ease, background 0.14s ease; }}
  .btn:hover {{ filter: brightness(1.12); transform: translateY(-1px); }}
  .btn.ghost {{ background: rgba(148,163,184,0.16); color: #e2e8f0; border: 1px solid rgba(148,163,184,0.32); }}
  .btn.ghost:hover {{ background: rgba(56,189,248,0.2); border-color: rgba(56,189,248,0.6); color: #fff; }}
  .btn.ok {{ background: rgba(52,211,153,0.24) !important; border-color: #34d399 !important; color: #6ee7b7 !important; }}
  .copy-wrap {{ position: relative; display: inline-flex; }}
  .copy-tip {{
    position: absolute; bottom: calc(100% + 10px); left: 50%; transform: translateX(-50%) translateY(4px);
    width: 320px; max-width: 78vw; padding: 10px 12px; border-radius: 12px;
    background: rgba(9, 13, 22, 0.97); color: #e2e8f0;
    border: 1px solid rgba(56,189,248,0.45);
    font-size: 12px; line-height: 1.4; white-space: pre-wrap;
    box-shadow: 0 18px 40px rgba(0,0,0,0.6);
    opacity: 0; visibility: hidden; pointer-events: none; z-index: 40;
    transition: opacity 0.16s ease, transform 0.16s ease;
  }}
  @media (hover: hover) and (pointer: fine) {{
    .copy-wrap:hover .copy-tip, .copy-wrap:focus-within .copy-tip {{ opacity: 1; visibility: visible; transform: translateX(-50%) translateY(0); }}
  }}
  .grid.compact {{ grid-template-columns: 1fr; gap: 10px; }}
  .grid.compact .card {{ flex-direction: row; align-items: center; justify-content: space-between; padding: 12px 16px; }}
  .grid.compact .vid {{ display: none; }}
  .grid.compact .meta {{ flex: 1; }}
  .grid.compact .row {{ justify-content: flex-start; gap: 12px; }}
  .grid.compact .actions {{ flex-shrink: 0; flex-wrap: nowrap; }}
  .muted {{ color: #94a3b8; }}
  @media (max-width: 680px) {{
    body {{ padding: 14px; }}
    h1 {{ font-size: 21px !important; }}
    .top-right {{ width: 100%; }}
    .btn {{ min-height: 44px; display: inline-flex; align-items: center; justify-content: center; }}
    .grid {{ grid-template-columns: 1fr; }}
    .grid.compact .card {{ flex-direction: column; align-items: stretch; gap: 10px; }}
    .grid.compact .actions {{ width: 100%; }}
    .actions .btn {{ flex: 1; text-align: center; }}
    .copy-wrap {{ flex: 1; }}
    .copy-wrap .copy-btn {{ width: 100%; }}
    .copy-tip {{ left: auto; right: 0; transform: translateY(4px); width: min(300px, 86vw); }}
    .cmd-row {{ flex-direction: column; align-items: stretch; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <h1 style="margin:0 0 6px;font-size:26px;">Repo local · Mini PC yzai SSD</h1>
      <div class="muted">Descargas directas de <code>~/reels/exportar/</code> ({len(files)} MP4)</div>
    </div>
    <div class="top-right">
      <button class="btn ghost" type="button" onclick="location.reload()">↻ Actualizar</button>
      <button class="btn ghost" id="btn-toggle-view" type="button">Vista compacta</button>
      <span class="pill">● LAN directo · 0 MB Cloudflare</span>
    </div>
  </div>
  <details class="cmd-details">
    <summary>Comandos SSH / SFTP (Terminal / Finder)</summary>
    <div class="cmd-bar">
      <div class="cmd-row">
        <span><strong>Terminal SSH (bajar todos los MP4):</strong> <code>scp yzai-local:~/reels/exportar/*.mp4 ~/Downloads/</code></span>
        <button class="btn ghost copy-btn" type="button" data-copy="scp yzai-local:~/reels/exportar/*.mp4 ~/Downloads/">Copiar</button>
      </div>
      <div class="cmd-row">
        <span><strong>SFTP (Finder / Cyberduck):</strong> <code>sftp://yepzhi@yzai.local/home/yepzhi/reels/exportar</code></span>
        <button class="btn ghost copy-btn" type="button" data-copy="sftp://yepzhi@yzai.local/home/yepzhi/reels/exportar">Copiar</button>
      </div>
    </div>
  </details>
  <div class="grid" id="repo-grid">{body_cards}</div>
</div>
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
  document.addEventListener('play', e => {{
    if (e.target && e.target.tagName === 'VIDEO') {{
      document.querySelectorAll('video').forEach(v => {{ if (v !== e.target && !v.paused) v.pause(); }});
    }}
  }}, true);
  const grid = document.getElementById('repo-grid');
  const toggleBtn = document.getElementById('btn-toggle-view');
  function applyView(mode) {{
    const isCompact = mode === 'compact';
    grid.classList.toggle('compact', isCompact);
    toggleBtn.textContent = isCompact ? 'Vista tarjetas' : 'Vista compacta';
    try {{ localStorage.setItem('yepzhi_local_view', mode); }} catch (e) {{}}
  }}
  toggleBtn.addEventListener('click', () => {{
    applyView(grid.classList.contains('compact') ? 'cards' : 'compact');
  }});
  try {{ applyView(localStorage.getItem('yepzhi_local_view') || 'cards'); }} catch (e) {{}}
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

        if path == "/api/jobs":
            with JOBS_LOCK:
                return self._json({"ok": True, "jobs": list(JOBS)})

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
            return self._json({"ok": True, "file": out_file.name, "data": payload})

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

        if parsed.path == "/api/render":
            mod_id = str(body.get("moduleId") or "").strip()
            slot = str(body.get("slot") or "1").strip()
            # Locked Reel render settings (HyperFrames · 60fps · Normal +0% · Dalia MX)
            engine = "hyperframes"
            fps = 60
            rate = "+0%"
            if not SAFE_MOD_RE.match(mod_id) or not SAFE_SLOT_RE.match(slot) or int(slot) > 20:
                return self._json({"ok": False, "error": "Parámetros inválidos"}, 400)
            script_rel = f"exportar/{mod_id}_reel{slot}.json"
            if not (ROOT / script_rel).exists():
                return self._json({"ok": False, "error": f"Primero genera o guarda el guion ({script_rel})"}, 400)
            cmd = [
                PYTHON_BIN, str(ROOT / "engine" / "render_reel.py"),
                "--script", script_rel,
                "--engine", engine,
                "--fps", str(fps),
                "--rate", rate,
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
                fps = 30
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
