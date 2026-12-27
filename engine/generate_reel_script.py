#!/usr/bin/env python3
"""
Genera guiones de reel para una lectura de JSweb usando Qwen en la Mini PC (yzai).
- Sin --slot: genera Reel 1 (gancho conceptual) y Reel 2 (aplicación/dato).
- Con --slot N (1..20): genera un reel extra único evitando repetir ángulos/títulos existentes.
Incluye ig_caption corto y directo con @yepzhi, @jovenesstem y hashtags.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib import request

from ig_caption_utils import build_ig_caption

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "public" / "jsweb_catalog.json"
FULL_DATA_PATH = ROOT / "data" / "modules_full.json"
STYLE_PATH = ROOT / "ESTILO.md"
EXPORT_DIR = ROOT / "exportar"

QWEN_BASE = os.environ.get("YZAI_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
QWEN_MODEL = os.environ.get("YZAI_MODEL", "qwen3.6-35b-a3b")
QWEN_KEY = os.environ.get("YZAI_API_KEY", "local-yzai")


def call_qwen(prompt: str) -> dict:
    payload = {
        "model": QWEN_MODEL,
        "temperature": 0.6,
        "max_tokens": 1800,
        "messages": [
            {"role": "system", "content": "Responde únicamente con JSON válido sin bloques markdown extra."},
            {"role": "user", "content": prompt},
        ],
    }
    req = request.Request(
        f"{QWEN_BASE}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {QWEN_KEY}",
        },
        method="POST",
    )
    with request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        raw = data["choices"][0]["message"]["content"].strip()
        start = raw.find("{")
        end = raw.rfind("}")
        if start == -1 or end == -1:
            raise ValueError(f"Respuesta no JSON de Qwen: {raw[:200]}")
        return json.loads(raw[start:end + 1])


def _load_full_excerpt(mod_id: str) -> str:
    if not FULL_DATA_PATH.exists():
        return ""
    try:
        raw = json.loads(FULL_DATA_PATH.read_text(encoding="utf-8"))
        for ch in raw.get("chapters", []):
            for m in ch.get("modules", []):
                if str(m.get("id")) == str(mod_id):
                    txt = str(m.get("fullText") or m.get("content") or "")
                    txt = re.sub(r"\s+", " ", txt).strip()
                    return txt[:3200]
    except Exception:
        pass
    return ""


def _existing_reels_summary(mod_id: str) -> list[dict]:
    items = []
    if not EXPORT_DIR.exists():
        return items
    for p in sorted(EXPORT_DIR.glob(f"{mod_id}_reel*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            items.append({
                "slot": d.get("slot"),
                "title": d.get("title", ""),
                "hook": d.get("hook", ""),
            })
        except Exception:
            pass
    return items


def _sanitize_ig(caption: str, mod_id: str, title: str, hook: str, slot: int) -> str:
    cap = str(caption or "").strip()
    if not cap or "stemos" in cap.lower():
        return build_ig_caption(mod_id, title, hook, slot)
    if "@yepzhi" not in cap.lower():
        cap = f"{cap}\n\nCreado por @yepzhi · Síguenos en @jovenesstem"
    return cap


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", required=True, help="ID del módulo JSweb, ej. 0.1")
    parser.add_argument("--voice", default="es-MX-DaliaNeural", help="Voz de Edge TTS")
    parser.add_argument("--slot", type=int, default=None, help="Opcional: generar un único Reel N (1..20) sin sobrescribir los demás")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    mod = next((m for m in catalog.get("modules", []) if str(m.get("id")) == str(args.module)), None)
    if not mod:
        print(f"No existe el módulo '{args.module}' en {CATALOG_PATH}", file=sys.stderr)
        sys.exit(1)

    style_md = STYLE_PATH.read_text(encoding="utf-8") if STYLE_PATH.exists() else ""
    full_excerpt = _load_full_excerpt(mod["id"])
    EXPORT_DIR.mkdir(exist_ok=True)

    if args.slot is not None:
        slot = max(1, min(20, int(args.slot)))
        existing = _existing_reels_summary(mod["id"])
        existing_txt = json.dumps(existing, ensure_ascii=False)
        prompt = f"""
Siguiendo estrictamente esta hoja de estilo:
{style_md[:2200]}

Lectura fuente de JóvenesSTEM (JSweb):
- ID: {mod['id']}
- Capítulo: {mod.get('chapterTitle', '')}
- Título del módulo: {mod['title']}
- Resumen: {mod.get('excerpt', '')}
- Puntos clave: {json.dumps(mod.get('keyPoints', []), ensure_ascii=False)}
- Texto completo (extracto): {full_excerpt}

Reels YA existentes para este módulo (NO repitas estos títulos ni estos ángulos):
{existing_txt}

Genera un NUEVO Reel #{slot} en español mexicano (45–55 seg, 110–140 palabras) con un dato curioso, historia o ángulo distinto sacado directamente de la lectura.
Regla de marca obligatoria: Nunca menciones stemos.org, stemOS ni yepzhi.com en el audio hablado.
Cierra el guion exactamente con: "Escucha este módulo completo en YouTube. Valida lo que aprendiste hoy y certifícate como JovenSTEM con el tutor de IA en jovenesstem.com."
Incluye también "ig_caption": mensaje corto y directo para Instagram (con 1 emoji, mención @yepzhi y @jovenesstem, jovenesstem.com y 5 hashtags, sin mencionar stemos).

Devuelve SOLO un JSON con esta forma exacta:
{{
  "title": "Título llamativo y curioso",
  "angle": "dato_extra",
  "hook": "...",
  "script": "...",
  "visuals": "...",
  "ig_caption": "..."
}}
"""
        print(f"==> Generando Reel {slot} adicional para {mod['id']} ({mod['title']}) con Qwen...", flush=True)
        r = call_qwen(prompt)
        r_title = str(r.get("title") or mod["title"]).strip()
        r_hook = str(r.get("hook") or "").strip()
        out = {
            "module_id": mod["id"],
            "slot": slot,
            "title": r_title,
            "voice": args.voice,
            "hook": r_hook,
            "script": str(r.get("script") or "").strip(),
            "visuals": str(r.get("visuals") or "").strip(),
            "angle": str(r.get("angle") or "dato_extra").strip(),
            "ig_caption": _sanitize_ig(r.get("ig_caption", ""), mod["id"], r_title, r_hook, slot),
        }
        out_file = EXPORT_DIR / f"{mod['id']}_reel{slot}.json"
        out_file.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK: {out_file}", flush=True)
        return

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
Regla de marca obligatoria: Nunca menciones stemos.org, stemOS ni yepzhi.com en el audio hablado. Cierra ambos reels con: "Escucha este módulo completo en YouTube. Valida lo que aprendiste hoy y certifícate como JovenSTEM con el tutor de IA en jovenesstem.com."
Incluye "ig_caption" en cada uno: corto y directo para Instagram con mención @yepzhi, @jovenesstem, jovenesstem.com y 5 hashtags (sin stemos).
Devuelve SOLO un JSON con esta forma exacta:
{{
  "module_id": "{mod['id']}",
  "title": "{mod['title']}",
  "reel1": {{
    "title": "...",
    "angle": "gancho_conceptual",
    "hook": "...",
    "script": "...",
    "visuals": "...",
    "ig_caption": "..."
  }},
  "reel2": {{
    "title": "...",
    "angle": "aplicacion_dato",
    "hook": "...",
    "script": "...",
    "visuals": "...",
    "ig_caption": "..."
  }}
}}
"""
    print(f"==> Generando Reel 1 y Reel 2 para {mod['id']} ({mod['title']}) con Qwen...", flush=True)
    result = call_qwen(prompt)

    for slot in ("1", "2"):
        r = result.get(f"reel{slot}", {})
        r_title = str(r.get("title") or mod["title"]).strip()
        r_hook = str(r.get("hook") or "").strip()
        out = {
            "module_id": mod["id"],
            "slot": int(slot),
            "title": r_title,
            "voice": args.voice,
            "hook": r_hook,
            "script": str(r.get("script") or "").strip(),
            "visuals": str(r.get("visuals") or "").strip(),
            "angle": str(r.get("angle") or ("gancho_conceptual" if slot == "1" else "aplicacion_dato")).strip(),
            "ig_caption": _sanitize_ig(r.get("ig_caption", ""), mod["id"], r_title, r_hook, int(slot)),
        }
        out_file = EXPORT_DIR / f"{mod['id']}_reel{slot}.json"
        out_file.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK: {out_file}", flush=True)


if __name__ == "__main__":
    main()
