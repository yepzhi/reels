#!/usr/bin/env python3
"""
engine/fetch_reel04_assets.py — Prepara y documenta todos los assets CC0/generados/propios
para el rediseño documental de Reel 0.4 ("La brújula", escenas A–K).

Genera:
  1. Texturas PBR CC0 2K de Poly Haven (mesa madera, pizarra) en engine/assets/textures/
  2. Gráficos documentales 2K con Pillow en engine/assets/generated/
  3. Captura real de jovenesstem.com (Chrome headless) para tutor_ia_real.png
  4. Biblioteca reusable hero_props.blend (14 colecciones 3D detalladas) via Blender 5.0.1
  5. Manifiesto engine/assets.json (escena A–K -> archivo, escala, fuente, licencia)
"""
import json
import math
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "engine" / "assets"
TEX_DIR = ASSETS_DIR / "textures"
GEN_DIR = ASSETS_DIR / "generated"
MODELS_DIR = ASSETS_DIR / "models"
HERO_BLEND = MODELS_DIR / "hero_props.blend"
MANIFEST = ROOT / "engine" / "assets.json"
LOGO_PATH = ROOT / "exportar" / "logos" / "jovenesstem_yt_logo_v2.png"
THUMB_PATH = ROOT / "exportar" / "miniaturas" / "0.4_youtube_thumb.png"
UA = "YepzhiReels/1.0 (+https://jovenesstem.com)"

POLYHAVEN_TEX = {
    "wood_table_diff.jpg": (["wood_table_001", "fine_grained_wood", "dark_wooden_planks"], "Diffuse"),
    "wood_table_rough.jpg": (["wood_table_001", "fine_grained_wood", "dark_wooden_planks"], "Rough"),
    "wood_table_nor.jpg": (["wood_table_001", "fine_grained_wood", "dark_wooden_planks"], "nor_gl"),
    "slate_diff.jpg": (["slate_driveway", "black_painted_planks", "rock_face_03"], "Diffuse"),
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


def fetch_cc0_textures() -> dict:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    found = {}
    for fname, (cands, ch) in POLYHAVEN_TEX.items():
        dest = TEX_DIR / fname
        if dest.exists() and dest.stat().st_size > 15_000:
            found[fname] = f"cached:{dest.name}"
            print(f"  [OK cache] {fname}")
            continue
        for cid in cands:
            try:
                meta = _fetch_json(f"https://api.polyhaven.com/files/{cid}")
                cnode = meta.get(ch) or (meta.get("nor_dx") if ch == "nor_gl" else {}) or {}
                url = None
                for rk in ("2k", "1k"):
                    rnode = cnode.get(rk) or {}
                    for fmt in ("jpg", "png"):
                        if fmt in rnode and rnode[fmt].get("url"):
                            url = str(rnode[fmt]["url"])
                            break
                    if url:
                        break
                if url and _download(url, dest):
                    found[fname] = f"PolyHaven:{cid} (CC0)"
                    print(f"  [DESCARGADO] {fname} <- {cid} ({dest.stat().st_size // 1024} KB)")
                    break
            except Exception as exc:
                print(f"  [AVISO] {cid}/{ch} -> {exc}")
    # NASA CGI Moon Kit 2K attempt (gracefully falls back to existing moon_diff.jpg)
    moon_nasa = TEX_DIR / "moon_nasa_2k.jpg"
    if not (moon_nasa.exists() and moon_nasa.stat().st_size > 50_000):
        for url in (
            "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_2k.jpg",
            "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_1k.jpg",
        ):
            try:
                if _download(url, moon_nasa):
                    found["moon_nasa_2k.jpg"] = "NASA CGI Moon Kit (Public Domain)"
                    print(f"  [DESCARGADO] moon_nasa_2k.jpg ({moon_nasa.stat().st_size // 1024} KB)")
                    break
            except Exception as exc:
                print(f"  [AVISO] NASA moon -> {exc}")
    else:
        found["moon_nasa_2k.jpg"] = "NASA CGI Moon Kit (Public Domain, cached)"
    return found


def _load_font(size: int, bold: bool = False):
    from PIL import ImageFont
    cands = (
        [
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    )
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_pillow_assets():
    from PIL import Image, ImageDraw
    GEN_DIR.mkdir(parents=True, exist_ok=True)
    NAVY = (14, 24, 48)
    NIGHT = (10, 18, 36)
    CREAM = (242, 232, 208)
    PARCHMENT = (228, 212, 178)
    INK = (26, 32, 48)
    BRASS = (188, 142, 52)
    ACCENT = (245, 194, 42)
    RED = (178, 44, 48)
    TEAL = (24, 118, 132)
    GREEN = (36, 132, 86)

    # 1. Compass Rose 2K (Scene C & E)
    sz = 1024
    im = Image.new("RGBA", (sz, sz), CREAM + (255,))
    dr = ImageDraw.Draw(im)
    cx = cy = sz // 2
    for r in (485, 455, 360, 345, 120):
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=5 if r > 400 else 3)
    for deg in range(0, 360, 2):
        rad = math.radians(deg - 90)
        is_maj = deg % 30 == 0
        is_mid = deg % 10 == 0
        r0 = 408 if is_maj else (428 if is_mid else 440)
        r1 = 454
        dr.line(
            (cx + math.cos(rad) * r0, cy + math.sin(rad) * r0,
             cx + math.cos(rad) * r1, cy + math.sin(rad) * r1),
            fill=INK, width=5 if is_maj else (3 if is_mid else 2),
        )
    # 8-point compass star
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        r_tip = 325 if i % 2 == 0 else 225
        a_l = ang - math.radians(15)
        a_r = ang + math.radians(15)
        p_tip = (cx + math.cos(ang) * r_tip, cy + math.sin(ang) * r_tip)
        p_l = (cx + math.cos(a_l) * 65, cy + math.sin(a_l) * 65)
        p_r = (cx + math.cos(a_r) * 65, cy + math.sin(a_r) * 65)
        c1 = RED if i == 0 else (INK if i % 2 == 0 else BRASS)
        c2 = (220, 108, 92) if i == 0 else (PARCHMENT if i % 2 == 0 else CREAM)
        dr.polygon([(cx, cy), p_l, p_tip], fill=c1, outline=INK)
        dr.polygon([(cx, cy), p_tip, p_r], fill=c2, outline=INK)
    f_card = _load_font(62, bold=True)
    for lbl, dx, dy, col in [("N", 0, -395, RED), ("S", 0, 395, INK), ("E", 395, 0, INK), ("O", -395, 0, INK)]:
        bb = dr.textbbox((0, 0), lbl, font=f_card)
        dr.text((cx + dx - (bb[2] - bb[0]) / 2, cy + dy - (bb[3] - bb[1]) / 2 - 6), lbl, fill=col, font=f_card)
    f_deg = _load_font(24, bold=True)
    for deg in (30, 60, 120, 150, 210, 240, 300, 330):
        rad = math.radians(deg - 90)
        txt = str(deg)
        bb = dr.textbbox((0, 0), txt, font=f_deg)
        dr.text((cx + math.cos(rad) * 380 - (bb[2] - bb[0]) / 2,
                 cy + math.sin(rad) * 380 - (bb[3] - bb[1]) / 2), txt, fill=INK, font=f_deg)
    im.convert("RGB").save(GEN_DIR / "compass_rose_2k.png", quality=95)

    # 2. Nautical Chart 2K (Scene D)
    cw, ch = 1280, 1920
    chart = Image.new("RGB", (cw, ch), PARCHMENT)
    dr = ImageDraw.Draw(chart)
    # Subtle rhumb lines + grid
    for x in range(80, cw, 160):
        dr.line((x, 0, x, ch), fill=(186, 168, 134), width=2)
    for y in range(80, ch, 160):
        dr.line((0, y, cw, y), fill=(186, 168, 134), width=2)
    # Subtle coastline silhouettes (south & top-right fogged destination)
    dr.polygon([(0, 1920), (0, 1520), (220, 1480), (410, 1590), (540, 1740), (720, 1920)], fill=(192, 174, 138), outline=(112, 92, 62))
    dr.polygon([(780, 0), (1280, 0), (1280, 560), (1120, 480), (960, 340), (830, 170)], fill=(188, 172, 144), outline=(118, 98, 68))
    # Rhumb star at bottom-left
    rx, ry = 310, 1280
    for i in range(16):
        rad = math.radians(i * 22.5)
        dr.line((rx, ry, rx + math.cos(rad) * 1400, ry + math.sin(rad) * 1400), fill=(172, 152, 118), width=2)
    dr.ellipse((rx - 95, ry - 95, rx + 95, ry + 95), outline=INK, width=4)
    dr.text((rx - 18, ry - 128), "N", fill=RED, font=_load_font(42, bold=True))
    # Fog gradient masking upper destination
    fog = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fdr = ImageDraw.Draw(fog)
    for y in range(0, 780):
        a = int(215 * (1.0 - y / 780.0) ** 1.4)
        fdr.line((0, y, cw, y), fill=(214, 222, 232, a))
    chart = Image.alpha_composite(chart.convert("RGBA"), fog).convert("RGB")
    dr = ImageDraw.Draw(chart)
    dr.text((780, 190), "DESTINO", fill=(78, 86, 102), font=_load_font(48, bold=True))
    dr.text((810, 250), "(oculto en niebla)", fill=(98, 106, 122), font=_load_font(28))
    chart.save(GEN_DIR / "nautical_chart_2k.png", quality=95)

    # 3. Notebook Hypothesis Page (Scene F2)
    nb = Image.new("RGB", (1024, 1360), CREAM)
    dr = ImageDraw.Draw(nb)
    dr.line((110, 0, 110, 1360), fill=(208, 116, 110), width=4)
    for y in range(180, 1300, 66):
        dr.line((40, y, 984, y), fill=(182, 196, 214), width=3)
    dr.text((140, 70), "HIPÓTESIS", fill=NAVY, font=_load_font(68, bold=True))
    dr.text((140, 200), "Pregunta:", fill=TEAL, font=_load_font(44, bold=True))
    dr.text((140, 266), "¿Las plantas crecen", fill=INK, font=_load_font(48))
    dr.text((140, 332), "más con música?", fill=INK, font=_load_font(48))
    dr.text((140, 480), "Si las plantas escuchan", fill=INK, font=_load_font(50, bold=True))
    dr.text((140, 546), "música cada día,", fill=INK, font=_load_font(50, bold=True))
    dr.text((140, 612), "entonces crecerán", fill=RED, font=_load_font(50, bold=True))
    dr.text((140, 678), "más rápido.", fill=RED, font=_load_font(50, bold=True))
    dr.text((140, 860), "Control: misma luz,", fill=(72, 82, 98), font=_load_font(38))
    dr.text((140, 926), "misma agua, misma tierra.", fill=(72, 82, 98), font=_load_font(38))
    nb.save(GEN_DIR / "notebook_hypothesis_2k.png", quality=95)

    # 4. Data Table & Comparison Chart (Scene F4 — sin inventar resultado!)
    dt = Image.new("RGB", (1024, 720), CREAM)
    dr = ImageDraw.Draw(dt)
    dr.rectangle((20, 20, 1004, 700), outline=INK, width=5)
    dr.rectangle((20, 20, 1004, 128), fill=NAVY)
    dr.text((54, 46), "TABLA · MEDIR Y COMPARAR", fill=ACCENT, font=_load_font(46, bold=True))
    cols = [20, 260, 632, 1004]
    for x in cols:
        dr.line((x, 128, x, 700), fill=INK, width=4)
    rows = [("Día", "Sin música", "Con música"), ("Día 1", "___ cm", "___ cm"),
            ("Día 7", "___ cm", "___ cm"), ("Día 14", "___ cm", "___ cm")]
    for ri, row in enumerate(rows):
        y0 = 128 + ri * 140
        if ri == 0:
            dr.rectangle((22, y0, 1002, y0 + 138), fill=(214, 204, 182))
        dr.line((20, y0, 1004, y0), fill=INK, width=3)
        fnt = _load_font(42, bold=(ri == 0))
        for ci, txt in enumerate(row):
            dr.text((cols[ci] + 34, y0 + 44), txt, fill=INK, font=fnt)
    dt.save(GEN_DIR / "plant_data_table_2k.png", quality=95)

    ct = Image.new("RGB", (1024, 720), CREAM)
    dr = ImageDraw.Draw(ct)
    dr.rectangle((20, 20, 1004, 700), outline=INK, width=5)
    dr.text((64, 52), "GRÁFICA · COMPARAR ALTURA (cm)", fill=NAVY, font=_load_font(42, bold=True))
    dr.line((150, 580, 920, 580), fill=INK, width=6)
    dr.line((150, 180, 150, 580), fill=INK, width=6)
    for gy in (260, 340, 420, 500):
        dr.line((150, gy, 920, gy), fill=(198, 188, 168), width=2)
    # Neutral dashed outline bars ("?" — no invented winner)
    for bx, lbl, col in [(290, "Control", TEAL), (620, "Música", BRASS)]:
        dr.rectangle((bx, 310, bx + 160, 578), fill=(228, 220, 202), outline=col, width=7)
        dr.text((bx + 54, 405), "?", fill=col, font=_load_font(92, bold=True))
        dr.text((bx + 12, 600), lbl, fill=INK, font=_load_font(42, bold=True))
    ct.save(GEN_DIR / "plant_chart_2k.png", quality=95)

    # 5. Ruler texture (Scene F4)
    rl = Image.new("RGB", (1200, 200), (218, 184, 126))
    dr = ImageDraw.Draw(rl)
    f_rl = _load_font(36, bold=True)
    for mm in range(0, 101):
        x = 60 + int(mm * 10.8)
        h = 75 if mm % 10 == 0 else (50 if mm % 5 == 0 else 28)
        dr.line((x, 0, x, h), fill=INK, width=4 if mm % 10 == 0 else 2)
        if mm % 10 == 0:
            dr.text((x - 12, 92), str(mm // 10), fill=INK, font=f_rl)
    rl.save(GEN_DIR / "ruler_2k.png", quality=95)

    # 6. Scene G Split Screen cards (1080×1920)
    def _make_split_card(fname: str, tag: str, bg, accent, title: str, lines: list[str], badge: str):
        card = Image.new("RGB", (1080, 1920), bg)
        dr = ImageDraw.Draw(card)
        dr.rectangle((60, 290, 1020, 1360), fill=CREAM if bg == NAVY else (246, 236, 214), outline=accent, width=10)
        dr.rectangle((60, 290, 1020, 445), fill=accent)
        dr.text((100, 328), tag, fill=NIGHT if accent == ACCENT else CREAM, font=_load_font(62, bold=True))
        dr.text((105, 505), title, fill=INK, font=_load_font(54, bold=True))
        y = 630
        for ln in lines:
            dr.text((105, y), ln, fill=(52, 60, 78), font=_load_font(44))
            y += 76
        dr.rectangle((105, 1145, 975, 1285), fill=NIGHT)
        dr.text((145, 1185), badge, fill=ACCENT if accent == ACCENT else (248, 128, 128), font=_load_font(42, bold=True))
        card.save(GEN_DIR / fname, quality=95)

    _make_split_card(
        "split_parece.png", "PARECE", (36, 24, 34), RED,
        "Mensaje reenviado",
        ["«Me dijeron que poner", " música hace que todas", " las plantas crezcan el", " doble de rápido…»", "", "Sin datos · Sin control"],
        "SOLO RUMOR / OPINIÓN",
    )
    _make_split_card(
        "split_comprueba.png", "SE COMPRUEBA", NAVY, ACCENT,
        "Registro controlado",
        ["• 2 macetas (control + música)", "• Misma luz, agua y tierra", "• Medir altura día 1, 7 y 14", "• Comparar con tabla", "  y gráfica real"],
        "MEDIR Y COMPARAR",
    )

    # 7. Scene H Chalkboard + 4 Step Cards
    cb = Image.new("RGB", (1280, 820), (24, 52, 44))
    dr = ImageDraw.Draw(cb)
    dr.rectangle((22, 22, 1258, 798), outline=(146, 108, 62), width=18)
    dr.text((90, 75), "PASOS PARA MEMORIZAR:", fill=(228, 232, 220), font=_load_font(54, bold=True))
    cb.save(GEN_DIR / "chalkboard_steps.png", quality=95)

    for idx, word in enumerate(["1. Observar", "2. Hipótesis", "3. Experimentar", "4. Validar"], 1):
        sc = Image.new("RGB", (512, 220), CREAM)
        dr = ImageDraw.Draw(sc)
        dr.rectangle((8, 8, 504, 212), outline=INK, width=6)
        dr.text((38, 78), word, fill=INK, font=_load_font(52, bold=True))
        sc.save(GEN_DIR / f"card_step_{idx}.png", quality=95)

    # 8. Scene I Rumor Speech Bubble with "?"
    rb = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rb)
    dr.rounded_rectangle((36, 70, 476, 360), radius=64, fill=(32, 40, 58, 238), outline=(228, 120, 112, 255), width=10)
    dr.polygon([(190, 355), (270, 355), (165, 445)], fill=(32, 40, 58, 238), outline=(228, 120, 112, 255))
    dr.text((196, 118), "?", fill=(248, 232, 210, 255), font=_load_font(192, bold=True))
    rb.save(GEN_DIR / "rumor_bubble_q.png")

    # 9. Scene K Certificate ("MUESTRA")
    cert = Image.new("RGB", (1400, 990), CREAM)
    dr = ImageDraw.Draw(cert)
    dr.rectangle((28, 28, 1372, 962), outline=NAVY, width=14)
    dr.rectangle((56, 56, 1344, 934), outline=BRASS, width=6)
    if LOGO_PATH.exists():
        lg = Image.open(LOGO_PATH).convert("RGBA")
        lg.thumbnail((170, 170))
        cert.paste(lg, (615, 92), lg)
    dr.text((335, 290), "JÓVENESSTEM", fill=NAVY, font=_load_font(88, bold=True))
    dr.text((390, 410), "Certificado de Dominio · Módulo 0.4", fill=TEAL, font=_load_font(38, bold=True))
    dr.line((260, 565, 1140, 565), fill=INK, width=4)
    dr.text((465, 495), "Nombre del Estudiante", fill=(108, 114, 128), font=_load_font(44))
    dr.text((345, 615), "La brújula · Método científico", fill=INK, font=_load_font(48, bold=True))
    dr.text((485, 735), "jovenesstem.com", fill=BRASS, font=_load_font(46, bold=True))
    # Watermark "MUESTRA"
    wm = Image.new("RGBA", cert.size, (0, 0, 0, 0))
    wdr = ImageDraw.Draw(wm)
    wdr.text((295, 360), "MUESTRA", fill=(182, 48, 48, 72), font=_load_font(176, bold=True))
    wm = wm.rotate(18, resample=Image.BICUBIC)
    Image.alpha_composite(cert.convert("RGBA"), wm).convert("RGB").save(GEN_DIR / "certificado_muestra.png", quality=95)

    print(f"  [OK Pillow] Gráficos documentales 2K listos en {GEN_DIR}")


def capture_tutor_real():
    """Intenta capturar jovenesstem.com con Chrome headless; si no hay red, genera vista limpia."""
    out = GEN_DIR / "tutor_ia_real.png"
    GEN_DIR.mkdir(parents=True, exist_ok=True)
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if chrome:
        try:
            subprocess.run(
                [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                 "--hide-scrollbars", "--window-size=1080,1920",
                 f"--screenshot={out}", "https://jovenesstem.com"],
                timeout=35, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if out.exists() and out.stat().st_size > 25_000:
                print(f"  [OK Chrome] Captura real jovenesstem.com ({out.stat().st_size // 1024} KB)")
                return "Chrome headless screenshot (jovenesstem.com)"
        except Exception as exc:
            print(f"  [AVISO Chrome] No se pudo capturar en vivo ({exc}); usando respaldo Pillow.")
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1080, 1920), (14, 24, 48))
    dr = ImageDraw.Draw(im)
    dr.rectangle((64, 180, 1016, 1540), fill=(244, 236, 218), outline=(188, 142, 52), width=8)
    dr.rectangle((64, 180, 1016, 310), fill=(14, 24, 48))
    dr.text((112, 218), "STEMBot · Tutor de IA", fill=(245, 194, 42), font=_load_font(52, bold=True))
    dr.text((112, 370), "Módulo 0.4 · La brújula", fill=(26, 32, 48), font=_load_font(46, bold=True))
    dr.rounded_rectangle((112, 480, 968, 690), radius=24, fill=(226, 218, 198))
    dr.text((146, 522), "¿Cómo diseñarías una prueba", fill=(26, 32, 48), font=_load_font(42))
    dr.text((146, 586), "con grupo de control?", fill=(26, 32, 48), font=_load_font(42))
    dr.rounded_rectangle((112, 740, 968, 920), radius=24, fill=(18, 48, 82))
    dr.text((146, 795), "«Dos macetas, misma luz y agua.»", fill=(244, 236, 218), font=_load_font(40))
    dr.text((112, 1410), "jovenesstem.com", fill=(188, 142, 52), font=_load_font(48, bold=True))
    im.save(out, quality=95)
    return "Generated Pillow UI (offline fallback)"


def build_hero_props_blend():
    """Invoca Blender 5.0.1 para generar hero_props.blend con 14 colecciones nombradas."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    builder_py = ROOT / "engine" / "_build_hero_props.py"
    blender = shutil.which("blender")
    if not blender:
        print("  [AVISO] blender no está en PATH local; hero_props.blend se generará en yzai-local.")
        return "pending_blender"
    subprocess.run(
        [blender, "-b", "--factory-startup", "--python", str(builder_py), "--", "--out", str(HERO_BLEND)],
        check=True,
    )
    if HERO_BLEND.exists() and HERO_BLEND.stat().st_size > 20_000:
        print(f"  [OK Blender] {HERO_BLEND.name} ({HERO_BLEND.stat().st_size // 1024} KB)")
        return f"hero_props.blend ({HERO_BLEND.stat().st_size // 1024} KB)"
    raise RuntimeError("No se generó hero_props.blend")


def write_manifest(tex_info: dict, tutor_src: str, hero_src: str):
    manifest = {
        "reel": "0.4_reel1",
        "title": "La brújula",
        "fps": 24,
        "scenes": {
            "A": {
                "desc": "Océano medianoche, silueta joven, luna NASA/cráteres",
                "assets": [
                    {"file": "engine/assets/hdris/night_sky.hdr", "scale": 1.0, "source": "Poly Haven", "license": "CC0"},
                    {"file": "engine/assets/textures/moon_nasa_2k.jpg" if (TEX_DIR / "moon_nasa_2k.jpg").exists() else "engine/assets/textures/moon_diff.jpg", "scale": 1.0, "source": tex_info.get("moon_nasa_2k.jpg", "Poly Haven"), "license": "PD/CC0"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_YouthSilhouette", "scale": 1.0, "source": hero_src, "license": "Original"},
                ],
            },
            "B": {
                "desc": "Niebla volumétrica borra horizonte",
                "assets": [
                    {"file": "engine/assets/hdris/night_sky.hdr", "scale": 1.0, "source": "Poly Haven", "license": "CC0"},
                ],
            },
            "C": {
                "desc": "Mano con brújula náutica de latón y tapa articulada",
                "assets": [
                    {"file": "engine/assets/models/hero_props.blend#Prop_HandWithCompass", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/generated/compass_rose_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                    {"file": "engine/assets/textures/metal_rough.jpg", "scale": 1.0, "source": "Poly Haven", "license": "CC0"},
                ],
            },
            "D": {
                "desc": "Carta náutica cenital con rumbo punteado y destino en niebla",
                "assets": [
                    {"file": "engine/assets/generated/nautical_chart_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Compass", "scale": 0.85, "source": hero_src, "license": "Original"},
                ],
            },
            "E": {
                "desc": "Rosa de los vientos → mesa de laboratorio de madera",
                "assets": [
                    {"file": "engine/assets/textures/wood_table_diff.jpg", "scale": 1.0, "source": tex_info.get("wood_table_diff.jpg", "Procedural"), "license": "CC0"},
                    {"file": "engine/assets/generated/compass_rose_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                ],
            },
            "F": {
                "desc": "4 etapas: plantas con música (lupa, cuaderno, control, tabla/gráfica)",
                "assets": [
                    {"file": "engine/assets/models/hero_props.blend#Prop_Magnifier", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_PottedPlant", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Notebook", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Speaker", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Ruler", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/generated/notebook_hypothesis_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                    {"file": "engine/assets/generated/plant_data_table_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                    {"file": "engine/assets/generated/plant_chart_2k.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                ],
            },
            "G": {
                "desc": "Split screen Wipe: PARECE vs SE COMPRUEBA",
                "assets": [
                    {"file": "engine/assets/generated/split_parece.png", "scale": 1.0, "source": "Pillow 1080×1920", "license": "Original"},
                    {"file": "engine/assets/generated/split_comprueba.png", "scale": 1.0, "source": "Pillow 1080×1920", "license": "Original"},
                ],
            },
            "H": {
                "desc": "Pizarrón con pasos → microscopio, telescopio, matraz",
                "assets": [
                    {"file": "engine/assets/generated/chalkboard_steps.png", "scale": 1.0, "source": "Pillow 2K", "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Microscope", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Telescope", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Erlenmeyer", "scale": 1.0, "source": hero_src, "license": "Original"},
                ],
            },
            "I": {
                "desc": "Barco en niebla + rumores '?' + haz de faro",
                "assets": [
                    {"file": "engine/assets/models/hero_props.blend#Prop_Sailboat", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/models/hero_props.blend#Prop_Lighthouse", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "engine/assets/generated/rumor_bubble_q.png", "scale": 1.0, "source": "Pillow RGBA", "license": "Original"},
                ],
            },
            "J": {
                "desc": "Teléfono con miniatura real de YouTube módulo 0.4",
                "assets": [
                    {"file": "engine/assets/models/hero_props.blend#Prop_Smartphone", "scale": 1.0, "source": hero_src, "license": "Original"},
                    {"file": "exportar/miniaturas/0.4_youtube_thumb.png", "scale": 1.0, "source": "Repo", "license": "Original"},
                ],
            },
            "K": {
                "desc": "Tutor IA real → Certificado MUESTRA → URL única",
                "assets": [
                    {"file": "engine/assets/generated/tutor_ia_real.png", "scale": 1.0, "source": tutor_src, "license": "Original"},
                    {"file": "engine/assets/generated/certificado_muestra.png", "scale": 1.0, "source": "Pillow + Logo", "license": "Original"},
                ],
            },
        },
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  [OK Manifest] {MANIFEST}")


def main():
    print("==> 1. Descargando texturas CC0 (Poly Haven / NASA)...")
    tex_info = fetch_cc0_textures()
    print("==> 2. Generando gráficos documentales 2K con Pillow...")
    generate_pillow_assets()
    print("==> 3. Capturando pantalla real del Tutor / jovenesstem.com...")
    tutor_src = capture_tutor_real()
    print("==> 4. Construyendo biblioteca hero_props.blend en Blender 5.0.1...")
    hero_src = build_hero_props_blend()
    print("==> 5. Escribiendo engine/assets.json...")
    write_manifest(tex_info, tutor_src, hero_src)
    print("ASSETS_READY")


if __name__ == "__main__":
    main()
