#!/usr/bin/env python3
"""
Descargador automático de librería CC0 (Poly Haven API pública — cero API keys, 100% libre de derechos).
Guarda HDRIs 2K y texturas PBR 1K en engine/assets/ para iluminación realista, cielos nocturnos,
reflejos metálicos de estudio y superficies rocosas/cráteres en Blender EEVEE Next.
"""
import json
import urllib.request
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
HDRI_DIR = ASSETS_DIR / "hdris"
TEX_DIR = ASSETS_DIR / "textures"

UA = "YepzhiReels/1.0 (+https://jovenesstem.com)"

HDRI_TARGETS = {
    "night_sky.hdr": ["dikhololo_night", "rogland_clear_night", "moonless_golf"],
    "studio_gold.hdr": ["studio_small_09", "studio_small_08", "studio_small_03"],
    "twilight_clouds.hdr": ["kloppenheim_02_puresky", "belfast_sunset_puresky", "kloppenheim_06_puresky"],
}

TEX_TARGETS = {
    "moon_diff.jpg": (["rock_boulder_dry", "aerial_rocks_04", "rock_face_03"], "Diffuse"),
    "moon_nor.jpg": (["rock_boulder_dry", "aerial_rocks_04", "rock_face_03"], "nor_gl"),
    "metal_rough.jpg": (["metal_plate", "brushed_concrete"], "Rough"),
}


def _fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def _download(url: str, dest: Path) -> bool:
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if len(data) < 4096:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(data)
    tmp.replace(dest)
    return True


def _pick_hdri_url(asset_id: str, res: str = "2k") -> str | None:
    meta = _fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    hdri_node = meta.get("hdri") or {}
    for rk in (res, "1k", "4k"):
        fmt = (hdri_node.get(rk) or {}).get("hdr")
        if fmt and fmt.get("url"):
            return str(fmt["url"])
    return None


def _pick_tex_url(asset_id: str, channel: str, res: str = "1k") -> str | None:
    meta = _fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    ch_node = meta.get(channel) or {}
    if not ch_node and channel == "nor_gl":
        ch_node = meta.get("nor_dx") or {}
    for rk in (res, "2k"):
        rnode = ch_node.get(rk) or {}
        for fmt in ("jpg", "png"):
            if fmt in rnode and rnode[fmt].get("url"):
                return str(rnode[fmt]["url"])
    return None


def ensure_assets(verbose: bool = True) -> dict[str, Path]:
    HDRI_DIR.mkdir(parents=True, exist_ok=True)
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    resolved: dict[str, Path] = {}

    for fname, candidates in HDRI_TARGETS.items():
        dest = HDRI_DIR / fname
        if dest.exists() and dest.stat().st_size > 100_000:
            resolved[fname] = dest
            if verbose:
                print(f"  [OK cache] {fname} ({dest.stat().st_size // 1024} KB)")
            continue
        for cid in candidates:
            try:
                url = _pick_hdri_url(cid, res="2k")
                if url and _download(url, dest):
                    resolved[fname] = dest
                    if verbose:
                        print(f"  [DESCARGADO] {fname} <- {cid} ({dest.stat().st_size // 1024} KB)")
                    break
            except Exception as exc:
                if verbose:
                    print(f"  [AVISO] {cid} fallo para {fname}: {exc}")

    for fname, (candidates, channel) in TEX_TARGETS.items():
        dest = TEX_DIR / fname
        if dest.exists() and dest.stat().st_size > 10_000:
            resolved[fname] = dest
            if verbose:
                print(f"  [OK cache] {fname} ({dest.stat().st_size // 1024} KB)")
            continue
        for cid in candidates:
            try:
                url = _pick_tex_url(cid, channel=channel, res="1k")
                if url and _download(url, dest):
                    resolved[fname] = dest
                    if verbose:
                        print(f"  [DESCARGADO] {fname} <- {cid}/{channel} ({dest.stat().st_size // 1024} KB)")
                    break
            except Exception as exc:
                if verbose:
                    print(f"  [AVISO] {cid}/{channel} fallo para {fname}: {exc}")

    return resolved


if __name__ == "__main__":
    print("==> Verificando/descargando librería CC0 Poly Haven en engine/assets/...")
    res = ensure_assets(verbose=True)
    print(f"LISTO: {len(res)}/6 assets CC0 disponibles en {ASSETS_DIR}")
