#!/usr/bin/env python3
"""
Genera 2 guiones de reel (Reel 1: gancho conceptual, Reel 2: aplicación/dato)
para una lectura de JSweb usando Qwen en la Mini PC (yzai).
"""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "public" / "jsweb_catalog.json"
STYLE_PATH = ROOT / "ESTILO.md"
EXPORT_DIR = ROOT / "exportar"

QWEN_BASE = os.environ.get("YZAI_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
QWEN_MODEL = os.environ.get("YZAI_MODEL", "qwen3.6-35b-a3b")
QWEN_KEY = os.environ.get("YZAI_API_KEY", "local-yzai")


def call_qwen(prompt: str) -> dict:
    payload = {
        "model": QWEN_MODEL,
        "temperature": 0.55,
        "max_tokens": 1600,
        "messages": [
            {"role": "system", "content": "Responde únicamente con JSON válido sin bloques markdown extra."},
            {"role": "user", "content": prompt}
        ]
    }
    req = request.Request(
        f"{QWEN_BASE}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {QWEN_KEY}"
        },
        method="POST"
    )
    with request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        raw = data["choices"][0]["message"]["content"].strip()
        start = raw.find("{")
        end = raw.rfind("}")
        if start == -1 or end == -1:
            raise ValueError(f"Respuesta no JSON de Qwen: {raw[:200]}")
        return json.loads(raw[start:end + 1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="ID del módulo JSweb, ej. 0-1")
    parser.add_argument("--voice", default="es-MX-DaliaNeural", help="Voz de Edge TTS")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    mod = next((m for m in catalog.get("modules", []) if str(m.get("id")) == str(args.module)), None)
    if not mod:
        print(f"No existe el módulo '{args.module}' en {CATALOG_PATH}", file=sys.stderr)
        sys.exit(1)

    style_md = STYLE_PATH.read_text(encoding="utf-8") if STYLE_PATH.exists() else ""
    prompt = f"""
Siguiendo estrictamente esta hoja de estilo:
{style_md[:2500]}

Lectura fuente de JóvenesSTEM (JSweb):
- ID: {mod['id']}
- Capítulo: {mod.get('chapterTitle', '')}
- Título: {mod['title']}
- Resumen: {mod.get('excerpt', '')}
- Puntos clave: {json.dumps(mod.get('keyPoints', []), ensure_ascii=False)}

Genera 2 reels distintos en español mexicano (45–55 seg, 110–140 palabras cada uno) con títulos muy llamativos y llenos de curiosidad.
Regla de marca obligatoria: Nunca menciones stemos.org, stemOS ni yepzhi.com en el audio hablado. Cierra ambos reels con: "Escucha este módulo completo en YouTube o regístrate gratis en jovenesstem.com y sigue tu camino de aprendizaje."
Devuelve SOLO un JSON con esta forma exacta:
{{
  "module_id": "{mod['id']}",
  "title": "{mod['title']}",
  "reel1": {{
    "angle": "gancho_conceptual",
    "hook": "...",
    "script": "...",
    "visuals": "..."
  }},
  "reel2": {{
    "angle": "aplicacion_dato",
    "hook": "...",
    "script": "...",
    "visuals": "..."
  }}
}}
"""
    print(f"==> Generando Reel 1 y Reel 2 para {mod['id']} ({mod['title']}) con Qwen...")
    result = call_qwen(prompt)

    EXPORT_DIR.mkdir(exist_ok=True)
    for slot in ("1", "2"):
        r = result.get(f"reel{slot}", {})
        out = {
            "module_id": mod["id"],
            "slot": int(slot),
            "title": mod["title"],
            "voice": args.voice,
            "hook": r.get("hook", ""),
            "script": r.get("script", ""),
            "visuals": r.get("visuals", ""),
            "angle": r.get("angle", "")
        }
        out_file = EXPORT_DIR / f"{mod['id']}_reel{slot}.json"
        out_file.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK: {out_file}")


if __name__ == "__main__":
    main()
