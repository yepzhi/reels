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
    "fabric_diff.jpg": (["fabric_pattern_07", "denim_fabric_02", "grey_canvas"], "Diffuse"),
    "fabric_nor.jpg": (["fabric_pattern_07", "denim_fabric_02", "grey_canvas"], "nor_gl"),
    "plaster_wall_diff.jpg": (["blue_painted_plaster", "painted_plaster_wall", "concrete_wall_003"], "Diffuse"),
    "plaster_wall_nor.jpg": (["blue_painted_plaster", "painted_plaster_wall", "concrete_wall_003"], "nor_gl"),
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
    NAVY = (15, 29, 64)
    NIGHT = (11, 22, 52)
    COBALT = (29, 78, 216)
    CYAN = (6, 182, 212)
    MINT = (16, 185, 129)
    CORAL = (244, 63, 94)
    PURPLE = (124, 58, 237)
    YELLOW = (250, 204, 21)
    HIGHLIGHT = (254, 240, 138)
    CREAM = (254, 252, 232)
    WHITE = (255, 255, 255)
    INK = (23, 32, 56)
    GOLD = (217, 154, 28)

    # 1. Compass Rose 2K (Scene C & E — vibrante escolar)
    sz = 1024
    im = Image.new("RGBA", (sz, sz), CREAM + (255,))
    dr = ImageDraw.Draw(im)
    cx = cy = sz // 2
    dr.ellipse((cx - 492, cy - 492, cx + 492, cy + 492), fill=(224, 242, 254, 255), outline=COBALT, width=10)
    dr.ellipse((cx - 455, cy - 455, cx + 455, cy + 455), fill=CREAM + (255,), outline=NAVY, width=6)
    for r in (362, 344, 126):
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), outline=CYAN if r == 344 else NAVY, width=4)
    for deg in range(0, 360, 2):
        rad = math.radians(deg - 90)
        is_maj = deg % 30 == 0
        is_mid = deg % 10 == 0
        r0 = 406 if is_maj else (428 if is_mid else 440)
        dr.line(
            (cx + math.cos(rad) * r0, cy + math.sin(rad) * r0,
             cx + math.cos(rad) * 454, cy + math.sin(rad) * 454),
            fill=CORAL if deg == 0 else (COBALT if is_maj else NAVY),
            width=7 if is_maj else (3 if is_mid else 2),
        )
    for i in range(8):
        ang = math.radians(i * 45 - 90)
        r_tip = 328 if i % 2 == 0 else 230
        a_l = ang - math.radians(15)
        a_r = ang + math.radians(15)
        p_tip = (cx + math.cos(ang) * r_tip, cy + math.sin(ang) * r_tip)
        p_l = (cx + math.cos(a_l) * 68, cy + math.sin(a_l) * 68)
        p_r = (cx + math.cos(a_r) * 68, cy + math.sin(a_r) * 68)
        c1 = CORAL if i == 0 else (COBALT if i % 2 == 0 else GOLD)
        c2 = (253, 164, 175) if i == 0 else (CYAN if i % 2 == 0 else HIGHLIGHT)
        dr.polygon([(cx, cy), p_l, p_tip], fill=c1, outline=NAVY)
        dr.polygon([(cx, cy), p_tip, p_r], fill=c2, outline=NAVY)
    f_card = _load_font(64, bold=True)
    for lbl, dx, dy, col in [("N", 0, -395, CORAL), ("S", 0, 395, COBALT), ("E", 395, 0, MINT), ("O", -395, 0, GOLD)]:
        bb = dr.textbbox((0, 0), lbl, font=f_card)
        dr.text((cx + dx - (bb[2] - bb[0]) / 2, cy + dy - (bb[3] - bb[1]) / 2 - 6), lbl, fill=col, font=f_card)
    f_deg = _load_font(24, bold=True)
    for deg in (30, 60, 120, 150, 210, 240, 300, 330):
        rad = math.radians(deg - 90)
        txt = str(deg)
        bb = dr.textbbox((0, 0), txt, font=f_deg)
        dr.text((cx + math.cos(rad) * 380 - (bb[2] - bb[0]) / 2,
                 cy + math.sin(rad) * 380 - (bb[3] - bb[1]) / 2), txt, fill=NAVY, font=f_deg)
    im.convert("RGB").save(GEN_DIR / "compass_rose_2k.png", quality=95)

    # 2. Nautical Chart 2K (Scene D — mapa de aventura turquesa y menta)
    cw, ch = 1280, 1920
    chart = Image.new("RGB", (cw, ch), (186, 230, 253))
    dr = ImageDraw.Draw(chart)
    for x in range(80, cw, 160):
        dr.line((x, 0, x, ch), fill=(125, 211, 252), width=3)
    for y in range(80, ch, 160):
        dr.line((0, y, cw, y), fill=(125, 211, 252), width=3)
    dr.polygon([(0, 1920), (0, 1500), (220, 1450), (420, 1560), (560, 1730), (740, 1920)], fill=(110, 231, 183), outline=(5, 150, 105), width=6)
    dr.polygon([(780, 0), (1280, 0), (1280, 560), (1120, 480), (960, 340), (830, 170)], fill=(167, 243, 208), outline=(16, 185, 129), width=6)
    rx, ry = 310, 1280
    for i in range(16):
        rad = math.radians(i * 22.5)
        dr.line((rx, ry, rx + math.cos(rad) * 1400, ry + math.sin(rad) * 1400), fill=(56, 189, 248), width=2)
    dr.ellipse((rx - 95, ry - 95, rx + 95, ry + 95), fill=CREAM, outline=COBALT, width=6)
    dr.text((rx - 18, ry - 128), "N", fill=CORAL, font=_load_font(44, bold=True))
    # Friendly cloud fog over destination
    fog = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fdr = ImageDraw.Draw(fog)
    for y in range(0, 760):
        a = int(218 * (1.0 - y / 760.0) ** 1.35)
        fdr.line((0, y, cw, y), fill=(240, 249, 255, a))
    for cx_c, cy_c, r_c in [(880, 170, 140), (1040, 220, 130), (1180, 150, 125), (960, 310, 110)]:
        fdr.ellipse((cx_c - r_c, cy_c - r_c, cx_c + r_c, cy_c + r_c), fill=(255, 255, 255, 195))
    chart = Image.alpha_composite(chart.convert("RGBA"), fog).convert("RGB")
    dr = ImageDraw.Draw(chart)
    dr.rounded_rectangle((740, 155, 1190, 295), radius=24, fill=COBALT)
    dr.text((810, 175), "DESTINO", fill=YELLOW, font=_load_font(52, bold=True))
    dr.text((815, 236), "(oculto en niebla)", fill=WHITE, font=_load_font(28, bold=True))
    chart.save(GEN_DIR / "nautical_chart_2k.png", quality=95)

    # 3. Notebook Hypothesis Page (Scene F2 — cuaderno escolar con resaltador amarillo!)
    nb = Image.new("RGB", (1024, 1360), CREAM)
    dr = ImageDraw.Draw(nb)
    # Spiral rings on left margin
    for ry in range(70, 1320, 88):
        dr.ellipse((14, ry, 58, ry + 44), fill=(203, 213, 225), outline=NAVY, width=4)
        dr.rectangle((42, ry + 14, 96, ry + 30), fill=COBALT)
    dr.line((118, 0, 118, 1360), fill=CORAL, width=5)
    for y in range(210, 1300, 68):
        dr.line((88, y, 988, y), fill=(191, 219, 254), width=3)
    # Colored badge header
    dr.rounded_rectangle((144, 62, 590, 162), radius=26, fill=COBALT)
    dr.text((186, 80), "HIPÓTESIS", fill=YELLOW, font=_load_font(62, bold=True))
    dr.text((146, 210), "Pregunta:", fill=CYAN, font=_load_font(44, bold=True))
    dr.text((146, 276), "¿Las plantas crecen", fill=INK, font=_load_font(48, bold=True))
    dr.text((146, 344), "más con música?", fill=INK, font=_load_font(48, bold=True))
    # Yellow highlighter bar behind the hypothesis!
    dr.rounded_rectangle((136, 476, 940, 748), radius=20, fill=HIGHLIGHT)
    dr.text((156, 492), "Si las plantas escuchan", fill=NAVY, font=_load_font(50, bold=True))
    dr.text((156, 560), "música cada día,", fill=NAVY, font=_load_font(50, bold=True))
    dr.text((156, 628), "entonces crecerán", fill=CORAL, font=_load_font(50, bold=True))
    dr.text((156, 692), "más rápido.", fill=CORAL, font=_load_font(50, bold=True))
    dr.rounded_rectangle((146, 854, 916, 1002), radius=20, fill=(209, 250, 229), outline=MINT, width=5)
    dr.text((178, 876), "Control: misma luz,", fill=(6, 95, 70), font=_load_font(40, bold=True))
    dr.text((178, 934), "misma agua y tierra.", fill=(6, 95, 70), font=_load_font(40, bold=True))
    nb.save(GEN_DIR / "notebook_hypothesis_2k.png", quality=95)

    # 4. Data Table & Comparison Chart (Scene F4 — EdTech interactivo color-coded, sin resultado inventado!)
    dt = Image.new("RGB", (1024, 720), WHITE)
    dr = ImageDraw.Draw(dt)
    dr.rounded_rectangle((18, 18, 1006, 702), radius=28, fill=CREAM, outline=COBALT, width=8)
    dr.rounded_rectangle((18, 18, 1006, 134), radius=28, fill=COBALT)
    dr.rectangle((18, 90, 1006, 134), fill=COBALT)
    dr.text((54, 48), "TABLA · MEDIR Y COMPARAR", fill=YELLOW, font=_load_font(46, bold=True))
    cols = [22, 265, 634, 1002]
    dr.rectangle((265, 134, 634, 694), fill=(224, 242, 254))
    dr.rectangle((634, 134, 1002, 694), fill=(254, 249, 195))
    for x in cols:
        dr.line((x, 134, x, 698), fill=COBALT, width=4)
    rows = [("Día", "Sin música", "Con música"), ("Día 1", "___ cm", "___ cm"),
            ("Día 7", "___ cm", "___ cm"), ("Día 14", "___ cm", "___ cm")]
    for ri, row in enumerate(rows):
        y0 = 134 + ri * 140
        if ri == 0:
            dr.rectangle((22, y0, 1002, y0 + 136), fill=(219, 234, 254))
        dr.line((22, y0, 1002, y0), fill=COBALT, width=3)
        fnt = _load_font(42, bold=True if ri == 0 else False)
        for ci, txt in enumerate(row):
            col = NAVY if ci == 0 else (COBALT if ci == 1 else (180, 83, 9))
            dr.text((cols[ci] + 32, y0 + 44), txt, fill=col, font=fnt)
    dt.save(GEN_DIR / "plant_data_table_2k.png", quality=95)

    ct = Image.new("RGB", (1024, 720), WHITE)
    dr = ImageDraw.Draw(ct)
    dr.rounded_rectangle((18, 18, 1006, 702), radius=28, fill=CREAM, outline=MINT, width=8)
    dr.rounded_rectangle((18, 18, 1006, 126), radius=28, fill=MINT)
    dr.rectangle((18, 86, 1006, 126), fill=MINT)
    dr.text((54, 44), "GRÁFICA · COMPARAR ALTURA (cm)", fill=NAVY, font=_load_font(42, bold=True))
    dr.line((150, 580, 920, 580), fill=NAVY, width=6)
    dr.line((150, 180, 150, 580), fill=NAVY, width=6)
    for gy in (260, 340, 420, 500):
        dr.line((150, gy, 920, gy), fill=(203, 213, 225), width=2)
    for bx, lbl, fill_c, rim_c in [(275, "Control", (224, 242, 254), COBALT), (610, "Música", (254, 240, 138), CORAL)]:
        dr.rounded_rectangle((bx, 290, bx + 175, 578), radius=18, fill=fill_c, outline=rim_c, width=8)
        dr.text((bx + 62, 392), "?", fill=rim_c, font=_load_font(96, bold=True))
        dr.text((bx + 18, 598), lbl, fill=NAVY, font=_load_font(42, bold=True))
    ct.save(GEN_DIR / "plant_chart_2k.png", quality=95)

    # 5. Ruler texture (Scene F4 — regla escolar amarilla vibrante!)
    rl = Image.new("RGB", (1200, 200), YELLOW)
    dr = ImageDraw.Draw(rl)
    dr.rectangle((0, 0, 1200, 200), outline=NAVY, width=6)
    f_rl = _load_font(38, bold=True)
    for mm in range(0, 101):
        x = 60 + int(mm * 10.8)
        h = 78 if mm % 10 == 0 else (52 if mm % 5 == 0 else 28)
        dr.line((x, 0, x, h), fill=NAVY, width=5 if mm % 10 == 0 else 2)
        if mm % 10 == 0:
            dr.text((x - 14, 96), str(mm // 10), fill=NAVY, font=f_rl)
    rl.save(GEN_DIR / "ruler_2k.png", quality=95)

    # 6. Scene G Split Screen cards (1080×1920 — chat juvenil vs checklist científico)
    def _make_split_card(fname: str, tag: str, bg, accent, title: str, lines: list[str], badge: str, is_good: bool):
        card = Image.new("RGB", (1080, 1920), bg)
        dr = ImageDraw.Draw(card)
        dr.rounded_rectangle((56, 270, 1024, 1380), radius=42, fill=CREAM, outline=accent, width=12)
        dr.rounded_rectangle((56, 270, 1024, 440), radius=42, fill=accent)
        dr.rectangle((56, 390, 1024, 440), fill=accent)
        dr.text((104, 318), tag, fill=NAVY if accent == YELLOW else WHITE, font=_load_font(64, bold=True))
        dr.text((104, 496), title, fill=NAVY, font=_load_font(54, bold=True))
        if not is_good:
            dr.rounded_rectangle((96, 595, 984, 1010), radius=32, fill=(255, 228, 230), outline=CORAL, width=5)
            y = 635
            for ln in lines:
                dr.text((130, y), ln, fill=INK, font=_load_font(44, bold=False))
                y += 72
        else:
            y = 615
            for idx_ln, ln in enumerate(lines, 1):
                dr.rounded_rectangle((100, y - 8, 980, y + 70), radius=20, fill=(209, 250, 229))
                dr.ellipse((118, y + 14, 154, y + 50), fill=MINT)
                dr.text((170, y + 4), ln, fill=(6, 78, 59), font=_load_font(40, bold=True))
                y += 96
        dr.rounded_rectangle((104, 1140, 976, 1295), radius=28, fill=NAVY if is_good else CORAL)
        dr.text((146, 1185), badge, fill=YELLOW if is_good else WHITE, font=_load_font(44, bold=True))
        card.save(GEN_DIR / fname, quality=95)

    _make_split_card(
        "split_parece.png", "PARECE", (64, 18, 42), CORAL,
        "Chat reenviado",
        ["«Me dijeron que poner", "música hace que todas", "las plantas crezcan el", "doble de rápido…»", "Sin datos · Sin control"],
        "SOLO RUMOR / OPINIÓN", False,
    )
    _make_split_card(
        "split_comprueba.png", "SE COMPRUEBA", (12, 34, 82), MINT,
        "Prueba controlada",
        ["1. 2 macetas (control + música)", "2. Misma luz, agua y tierra", "3. Medir días 1, 7 y 14", "4. Comparar tabla y gráfica"],
        "MEDIR Y COMPARAR", True,
    )

    # 7. Scene H Chalkboard + 4 Flashcards de colores!
    cb = Image.new("RGB", (1280, 820), (16, 78, 68))
    dr = ImageDraw.Draw(cb)
    dr.rounded_rectangle((18, 18, 1262, 802), radius=28, outline=(245, 194, 42), width=18)
    dr.text((88, 72), "PASOS PARA MEMORIZAR:", fill=YELLOW, font=_load_font(56, bold=True))
    cb.save(GEN_DIR / "chalkboard_steps.png", quality=95)

    flash_colors = [
        ("1. Observar", (253, 224, 71), NAVY),
        ("2. Hipótesis", (103, 232, 249), NAVY),
        ("3. Experimentar", (110, 231, 183), NAVY),
        ("4. Validar", (253, 164, 175), NAVY),
    ]
    for idx, (word, bg_c, fg_c) in enumerate(flash_colors, 1):
        sc = Image.new("RGB", (512, 220), bg_c)
        dr = ImageDraw.Draw(sc)
        dr.rounded_rectangle((8, 8, 504, 212), radius=26, outline=NAVY, width=8)
        dr.text((34, 78), word, fill=fg_c, font=_load_font(50, bold=True))
        sc.save(GEN_DIR / f"card_step_{idx}.png", quality=95)

    # 8. Scene I Rumor Speech Bubble (morado/coral moderno)
    rb = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rb)
    dr.rounded_rectangle((36, 70, 476, 360), radius=68, fill=(88, 28, 135, 242), outline=(244, 63, 94, 255), width=12)
    dr.polygon([(190, 355), (270, 355), (165, 445)], fill=(88, 28, 135, 242), outline=(244, 63, 94, 255))
    dr.text((196, 114), "?", fill=(254, 240, 138, 255), font=_load_font(196, bold=True))
    rb.save(GEN_DIR / "rumor_bubble_q.png")

    # 9. Scene K Certificate ("MUESTRA" — mantenido para compatibilidad)
    cert = Image.new("RGB", (1400, 990), CREAM)
    dr = ImageDraw.Draw(cert)
    dr.rectangle((24, 24, 1376, 966), outline=COBALT, width=18)
    dr.rectangle((56, 56, 1344, 934), outline=YELLOW, width=8)
    if LOGO_PATH.exists():
        lg = Image.open(LOGO_PATH).convert("RGBA")
        lg.thumbnail((170, 170))
        cert.paste(lg, (615, 92), lg)
    dr.text((335, 290), "JÓVENESSTEM", fill=NAVY, font=_load_font(88, bold=True))
    dr.text((390, 410), "Certificado de Dominio · Módulo 0.4", fill=COBALT, font=_load_font(38, bold=True))
    dr.line((260, 565, 1140, 565), fill=CYAN, width=5)
    dr.text((465, 495), "Nombre del Estudiante", fill=(100, 116, 139), font=_load_font(44))
    dr.text((345, 615), "La brújula · Método científico", fill=NAVY, font=_load_font(48, bold=True))
    dr.text((485, 735), "jovenesstem.com", fill=GOLD, font=_load_font(46, bold=True))
    wm = Image.new("RGBA", cert.size, (0, 0, 0, 0))
    wdr = ImageDraw.Draw(wm)
    wdr.text((295, 360), "MUESTRA", fill=(244, 63, 94, 72), font=_load_font(176, bold=True))
    wm = wm.rotate(18, resample=Image.BICUBIC)
    Image.alpha_composite(cert.convert("RGBA"), wm).convert("RGB").save(GEN_DIR / "certificado_muestra.png", quality=95)

    # 10. Classroom STEM Wall Posters (Latin-1 safe, zero tofu glyphs!)
    p1 = Image.new("RGB", (760, 1020), CREAM)
    dr = ImageDraw.Draw(p1)
    dr.rectangle((16, 16, 744, 1004), outline=COBALT, width=14)
    dr.rectangle((16, 16, 744, 170), fill=COBALT)
    dr.text((76, 62), "EL ATOMO Y LA CIENCIA", fill=YELLOW, font=_load_font(48, bold=True))
    cx_p, cy_p = 380, 510
    for ang_d in (0, 60, 120):
        ov = Image.new("RGBA", (760, 1020), (0, 0, 0, 0))
        odr = ImageDraw.Draw(ov)
        odr.ellipse((cx_p - 210, cy_p - 75, cx_p + 210, cy_p + 75), outline=CYAN + (255,), width=12)
        ov = ov.rotate(ang_d, center=(cx_p, cy_p), resample=Image.BICUBIC)
        p1 = Image.alpha_composite(p1.convert("RGBA"), ov).convert("RGB")
    dr = ImageDraw.Draw(p1)
    dr.ellipse((cx_p - 52, cy_p - 52, cx_p + 52, cy_p + 52), fill=YELLOW, outline=CORAL, width=8)
    for px, py, pc in [(200, 440, CORAL), (556, 560, MINT), (390, 315, COBALT)]:
        dr.ellipse((px - 20, py - 20, px + 20, py + 20), fill=pc)
    dr.rounded_rectangle((70, 770, 690, 920), radius=24, fill=(219, 234, 254))
    dr.text((104, 800), "OBSERVA  ·  PREGUNTA", fill=NAVY, font=_load_font(40, bold=True))
    dr.text((146, 855), "PRUEBA  ·  COMPARA", fill=COBALT, font=_load_font(38, bold=True))
    p1.save(GEN_DIR / "poster_stem_1.png", quality=95)

    p2 = Image.new("RGB", (760, 1020), NAVY)
    dr = ImageDraw.Draw(p2)
    dr.rectangle((16, 16, 744, 1004), outline=YELLOW, width=14)
    dr.text((112, 62), "EXPLORA EL COSMOS", fill=YELLOW, font=_load_font(48, bold=True))
    sx, sy = 380, 520
    for r_orb in (130, 210, 290):
        dr.ellipse((sx - r_orb, sy - r_orb, sx + r_orb, sy + r_orb), outline=(56, 189, 248), width=4)
    dr.ellipse((sx - 66, sy - 66, sx + 66, sy + 66), fill=YELLOW, outline=(249, 115, 22), width=8)
    for (ox, oy, rr, col) in [(sx + 130, sy - 20, 22, CORAL), (sx - 150, sy + 146, 32, MINT), (sx + 210, sy + 200, 36, CYAN)]:
        dr.ellipse((ox - rr, oy - rr, ox + rr, oy + rr), fill=col)
    dr.rounded_rectangle((90, 860, 670, 955), radius=22, fill=COBALT)
    dr.text((168, 886), "JOVENESSTEM.COM", fill=YELLOW, font=_load_font(40, bold=True))
    p2.save(GEN_DIR / "poster_stem_2.png", quality=95)

    print(f"  [OK Pillow] Gráficos juveniles didácticos 2K + posters listos en {GEN_DIR}")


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
