#!/usr/bin/env python3
"""
engine/scenes/r07_1_intro3d.py — Intro SUPER-3D fotorrealista rediseñada para `0.7_reel1` (Blender 5.0.1).

Concepto visual claro, cinematográfico y rico en shaders:
  "Pasillo de Datos e IA → Tormenta Viral de Desinformación → Lente de Claridad"

  - Primera mitad (0 → ~9s, "datos masivos, algoritmos acelerados y modelos predictivos"):
      Corredor de centro de datos con piso de obsidiana-vidrio reflectivo (micro-bump PBR),
      rieles de fibra óptica luminosos, 8 racks de servidores 3D PBR con LEDs cian y
      6 pantallas holográficas con texturas 2K generadas con Pillow (dashboards de IA y grafos).
  - Segunda mitad (~9s → ~18.4s, "más información no produce claridad... desinformación algorítmica"):
      Las luces y LEDs viran de cian limpio a carmesí/magenta saturado, sube la niebla volumétrica,
      irrumpe una tormenta orbital de 26 tarjetas 3D de redes sociales virales (sin fuente)
      cerrándose alrededor de un lente óptico de latón/titanio y cristal refractivo.
      En los últimos ~3s un haz dorado cálido atraviesa el lente y disipa el ruido.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm
import r06_1_intro3d as r061


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--res-scale", type=int, default=100)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def _load_font(size: int, bold: bool = True):
    from PIL import ImageFont
    cands = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for fp in cands:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _generate_textures() -> dict[str, Path]:
    """Genera texturas 2K/HD nítidas con Pillow para dashboards de IA y tarjetas virales."""
    from PIL import Image, ImageDraw

    gen_dir = cm.GEN_DIR
    gen_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # 1. Dashboard holográfico: MODELOS PREDICTIVOS / BIG DATA
    p_ai = gen_dir / "r07_1_screen_ai.png"
    W, H = 1024, 640
    img = Image.new("RGB", (W, H), (5, 13, 30))
    d = ImageDraw.Draw(img)
    # Rejilla sutil
    for gx in range(0, W, 64):
        d.line([(gx, 0), (gx, H)], fill=(12, 34, 62), width=1)
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=(12, 34, 62), width=1)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=24, outline=(56, 189, 248), width=5)
    d.rounded_rectangle([38, 38, 430, 102], radius=14, fill=(10, 44, 78), outline=(56, 189, 248), width=2)
    f_lg = _load_font(38, True)
    f_md = _load_font(28, True)
    f_sm = _load_font(22, False)
    d.text((62, 50), "MODELOS PREDICTIVOS", fill=(125, 211, 252), font=f_md)
    d.text((710, 44), "99.4%", fill=(250, 204, 21), font=f_lg)
    d.text((712, 92), "14.2 TB/s · LIVE", fill=(52, 211, 153), font=f_sm)

    # Curvas suavizadas cian y dorada
    pts_c, pts_g = [], []
    for i in range(60):
        x = 56 + i * 10.6
        yc = 340 - math.sin(i * 0.21) * 95 - math.cos(i * 0.09) * 35
        yg = 355 - math.sin(i * 0.16 + 0.9) * 78 - i * 1.15
        pts_c.append((x, max(150, min(430, yc))))
        pts_g.append((x, max(150, min(430, yg))))
    d.rounded_rectangle([42, 134, 700, 456], radius=18, fill=(7, 20, 42), outline=(30, 74, 118), width=3)
    d.line(pts_c, fill=(56, 189, 248), width=6)
    d.line(pts_g, fill=(250, 204, 21), width=5)

    # Barras de telemetría a la derecha
    d.rounded_rectangle([722, 134, W - 40, 456], radius=18, fill=(7, 20, 42), outline=(30, 74, 118), width=3)
    bar_vals = [("L1", 0.86, (56, 189, 248)), ("L2", 0.64, (52, 211, 153)), ("L3", 0.94, (250, 204, 21)), ("L4", 0.72, (167, 139, 250))]
    for bi, (lbl, val, col) in enumerate(bar_vals):
        by = 166 + bi * 70
        d.text((744, by), lbl, fill=(203, 213, 225), font=f_sm)
        d.rounded_rectangle([786, by + 4, 964, by + 30], radius=8, fill=(18, 38, 68))
        d.rounded_rectangle([786, by + 4, int(786 + 178 * val), by + 30], radius=8, fill=col)

    # Franja inferior tipo código/matriz
    d.rounded_rectangle([42, 480, W - 40, H - 38], radius=16, fill=(8, 22, 46), outline=(56, 189, 248), width=2)
    d.text((66, 502), "WEIGHTS [0.91, -0.42, 0.78, 0.63]  //  TOKENS: 1,284,090  //  GPU CLUSTER", fill=(125, 211, 252), font=f_sm)
    d.text((66, 544), "FEED_STREAM -> RANK_SCORE -> ENGAGEMENT_LOOP -> OPTIMIZE(clicks)", fill=(250, 204, 21), font=f_sm)
    img.save(p_ai)
    paths["screen_ai"] = p_ai

    # 2. Grafo holográfico: ALGORITMOS ACELERADOS
    p_net = gen_dir / "r07_1_screen_net.png"
    img2 = Image.new("RGB", (W, H), (8, 12, 34))
    d2 = ImageDraw.Draw(img2)
    for gx in range(0, W, 64):
        d2.line([(gx, 0), (gx, H)], fill=(22, 28, 66), width=1)
    for gy in range(0, H, 64):
        d2.line([(0, gy), (W, gy)], fill=(22, 28, 66), width=1)
    d2.rounded_rectangle([18, 18, W - 18, H - 18], radius=24, outline=(167, 139, 250), width=5)
    d2.text((52, 46), "ALGORITMOS ACELERADOS", fill=(196, 181, 253), font=f_lg)
    d2.text((52, 98), "GRAFO DE RECOMENDACIÓN · x1000", fill=(56, 189, 248), font=f_sm)

    nodes = [
        (160, 260, (56, 189, 248)), (320, 195, (167, 139, 250)), (310, 390, (52, 211, 153)),
        (515, 285, (250, 204, 21)), (540, 455, (56, 189, 248)), (720, 220, (167, 139, 250)),
        (735, 390, (251, 113, 133)), (885, 305, (250, 204, 21)),
    ]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (3, 6), (4, 6), (5, 7), (6, 7), (1, 5)]
    for a, b in edges:
        d2.line([(nodes[a][0], nodes[a][1]), (nodes[b][0], nodes[b][1])], fill=(96, 165, 250), width=4)
    for nx, ny, col in nodes:
        d2.ellipse([nx - 26, ny - 26, nx + 26, ny + 26], fill=(12, 24, 52), outline=col, width=6)
        d2.ellipse([nx - 10, ny - 10, nx + 10, ny + 10], fill=col)

    d2.rounded_rectangle([52, 515, W - 52, 588], radius=14, fill=(22, 18, 54), outline=(167, 139, 250), width=3)
    d2.text((78, 536), "FLOW: DATA_INGEST  >>>  VIRAL_BOOST  >>>  ECHO_CHAMBER", fill=(226, 232, 240), font=f_md)
    img2.save(p_net)
    paths["screen_net"] = p_net

    # 3. Tarjetas realistas de redes sociales / desinformación viral
    viral_specs = [
        ("viral_1", "VIRAL · 2.4M VISTAS", '"¡100% CONFIRMADO!"', "SIN FUENTE VERIFICADA", (244, 63, 94), (251, 113, 133)),
        ("viral_2", "ALERTA · 980K SHARES", '"TODOS LO SABEN"', "OPINIÓN != EVIDENCIA", (249, 115, 22), (250, 204, 21)),
        ("viral_3", "TENDENCIA · #1 HOY", '"LO BORRAN EN 5 MIN"', "SESGO ALGORÍTMICO", (192, 38, 211), (244, 114, 182)),
    ]
    CW, CH = 640, 380
    fc_tag = _load_font(24, True)
    fc_head = _load_font(40, True)
    fc_sub = _load_font(24, True)
    rng = random.Random(712)
    for key, tag, headline, sub, bcol, tcol in viral_specs:
        pv = gen_dir / f"r07_1_card_{key}.png"
        cv = Image.new("RGB", (CW, CH), (22, 8, 26))
        dv = ImageDraw.Draw(cv)
        # Ruido cromático sutil
        for _ in range(18):
            ry = rng.randint(10, CH - 10)
            rx = rng.randint(10, CW - 120)
            dv.rectangle([rx, ry, rx + rng.randint(40, 130), ry + 3], fill=(bcol[0] // 2, bcol[1] // 2, bcol[2] // 2))
        dv.rounded_rectangle([10, 10, CW - 10, CH - 10], radius=24, fill=(30, 12, 32), outline=bcol, width=7)
        # Barra superior de alerta
        dv.rounded_rectangle([32, 32, CW - 32, 92], radius=14, fill=(bcol[0] // 3, bcol[1] // 4, bcol[2] // 3), outline=bcol, width=2)
        dv.ellipse([50, 48, 78, 76], fill=bcol)
        dv.text((94, 48), tag, fill=(255, 241, 242), font=fc_tag)
        # Titular grande legible
        dv.text((40, 128), headline, fill=(255, 255, 255), font=fc_head)
        # Líneas simulando post
        dv.rounded_rectangle([40, 200, CW - 76, 220], radius=8, fill=(92, 54, 88))
        dv.rounded_rectangle([40, 236, CW - 140, 256], radius=8, fill=(76, 44, 74))
        # Footer de advertencia + likes falsos
        dv.rounded_rectangle([32, 290, 405, 344], radius=14, fill=(58, 12, 30), outline=tcol, width=3)
        dv.text((52, 304), sub, fill=tcol, font=fc_sub)
        dv.text((442, 304), "♥ 84K   ↻ 19K", fill=(254, 205, 211), font=fc_sub)
        cv.save(pv)
        paths[key] = pv

    return paths


def _make_image_screen_mat(name: str, img_path: Path, emission_strength: float = 2.6,
                           tint=(1.0, 1.0, 1.0, 1.0)):
    """Shader PBR de pantalla holográfica emisiva con vidrio y ligera reflexión."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    cm.set_bsdf_input(bsdf, ["Emission Strength"], emission_strength)
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.14)
    cm.set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], 0.65)
    return mat


def _make_shifting_led_mat(name: str, f_count: int):
    """LEDs que cambian suavemente de cian limpio → rojo carmesí alerta → dorado."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    mid = max(20, int(f_count * 0.48))
    end_clear = max(mid + 20, int(f_count * 0.84))
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.2)
    cm.set_bsdf_input(bsdf, ["Emission Strength"], 6.8)

    def kf_col(sock, frame: int, rgba):
        sock.default_value = rgba
        sock.keyframe_insert(data_path="default_value", frame=frame)

    for sname in ("Base Color", "Emission Color"):
        if sname in bsdf.inputs:
            sk = bsdf.inputs[sname]
            kf_col(sk, 1, (0.12, 0.82, 1.0, 1.0))
            kf_col(sk, mid - 12, (0.12, 0.82, 1.0, 1.0))
            kf_col(sk, mid + 18, (1.0, 0.12, 0.28, 1.0))
            kf_col(sk, end_clear, (1.0, 0.18, 0.34, 1.0))
            kf_col(sk, f_count, (1.0, 0.78, 0.24, 1.0))
    return mat


def _build_reflective_floor_and_rails(led_mat):
    """Piso de obsidiana-vidrio reflectivo PBR con micro-bump + rieles de fibra óptica."""
    bpy.ops.mesh.primitive_plane_add(size=48.0, location=(0.0, 6.0, 0.0))
    floor = bpy.context.active_object
    fmat = cm.make_pbr_mat(
        "R071_GlassObsidianFloor", (0.010, 0.016, 0.032, 1.0),
        metallic=0.45, roughness=0.09, coat=0.88,
    )
    nt = fmat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    cm.assign_mat(floor, fmat)

    # Rieles luminosos de fibra óptica convergiendo hacia el lente
    for rx in (-1.35, -0.52, 0.52, 1.35):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 6.5, 0.018))
        rail = bpy.context.active_object
        rail.scale = (0.045, 22.0, 0.018)
        cm.assign_mat(rail, led_mat)


def _build_server_corridor(led_mat):
    """8 racks de servidores 3D PBR formando un corredor tecnológico profundo."""
    chassis_mat = cm.make_pbr_mat(
        "R071_RackMetal", (0.045, 0.055, 0.082, 1.0), metallic=0.82, roughness=0.30, coat=0.25
    )
    bezel_mat = cm.make_pbr_mat(
        "R071_RackBezel", (0.09, 0.11, 0.15, 1.0), metallic=0.68, roughness=0.38
    )
    for side in (-1.0, 1.0):
        for ri, ry in enumerate((0.4, 3.6, 6.8, 10.0)):
            rx = side * 3.15
            # Cuerpo principal del rack
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, ry, 2.35))
            body = bpy.context.active_object
            body.scale = (1.15, 1.85, 4.7)
            cm.assign_mat(body, chassis_mat)

            # Bahías horizontales frontales
            face_x = rx - side * 0.60
            for bi in range(9):
                bz = 0.48 + bi * 0.46
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(face_x, ry, bz))
                bay = bpy.context.active_object
                bay.scale = (0.06, 1.56, 0.28)
                cm.assign_mat(bay, bezel_mat)
                # Tira LED en cada bahía
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(face_x - side * 0.035, ry - 0.50 + (ri % 2) * 0.15, bz))
                led = bpy.context.active_object
                led.scale = (0.015, 0.48, 0.045)
                cm.assign_mat(led, led_mat)

            # Tira LED vertical de borde
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(face_x - side * 0.03, ry - 0.88, 2.35))
            vled = bpy.context.active_object
            vled.scale = (0.025, 0.045, 4.55)
            cm.assign_mat(vled, led_mat)


def _build_holographic_screens(tex_paths: dict[str, Path], f_count: int):
    """6 pantallas holográficas flotando en perspectiva con dashboards 2K reales."""
    mat_ai = _make_image_screen_mat("R071_MatScreenAI", tex_paths["screen_ai"], emission_strength=2.9)
    mat_net = _make_image_screen_mat("R071_MatScreenNet", tex_paths["screen_net"], emission_strength=2.9)
    frame_mat = cm.make_pbr_mat("R071_ScreenFrame", (0.14, 0.20, 0.30, 1.0), metallic=0.88, roughness=0.22)

    specs = [
        (-1.68, 1.6, 2.05, math.radians(24), mat_ai, 1.85),
        (1.68, 2.4, 2.55, math.radians(-24), mat_net, 1.90),
        (-1.82, 5.2, 2.85, math.radians(18), mat_net, 2.05),
        (1.76, 6.0, 1.95, math.radians(-20), mat_ai, 1.95),
        (-1.55, 8.8, 2.15, math.radians(15), mat_ai, 2.10),
        (1.55, 9.4, 2.95, math.radians(-15), mat_net, 2.10),
    ]
    for si, (sx, sy, sz, yaw, smat, sc) in enumerate(specs):
        bpy.ops.mesh.primitive_plane_add(
            size=1.0, location=(sx, sy, sz), rotation=(math.pi / 2, 0.0, yaw)
        )
        pl = bpy.context.active_object
        pl.scale = (sc, sc * 0.625, 1.0)
        cm.assign_mat(pl, smat)

        # Marco fino metálico
        bpy.ops.mesh.primitive_cube_add(
            size=1.0, location=(sx, sy + 0.03, sz), rotation=(0.0, 0.0, yaw)
        )
        fr = bpy.context.active_object
        fr.scale = (sc * 1.04, 0.035, sc * 0.625 * 1.06)
        cm.assign_mat(fr, frame_mat)

        # Flotación sutil
        for fi in (1, f_count // 2, f_count):
            dz = math.sin(si * 1.3 + (fi / float(f_count)) * math.pi * 2.0) * 0.14
            cm.kf_loc(pl, fi, (sx, sy, sz + dz))
            cm.kf_loc(fr, fi, (sx, sy + 0.03, sz + dz))
        cm.set_bezier_ease(pl, "BEZIER", "EASE_IN_OUT")
        cm.set_bezier_ease(fr, "BEZIER", "EASE_IN_OUT")


def _build_viral_card_storm(tex_paths: dict[str, Path], f_count: int):
    """26 tarjetas 3D de posts virales que irrumpen y orbitan alrededor del lente óptico."""
    mats = [
        _make_image_screen_mat("R071_Viral1", tex_paths["viral_1"], emission_strength=3.2),
        _make_image_screen_mat("R071_Viral2", tex_paths["viral_2"], emission_strength=3.2),
        _make_image_screen_mat("R071_Viral3", tex_paths["viral_3"], emission_strength=3.2),
    ]
    mid = max(24, int(f_count * 0.44))
    rng = random.Random(719)
    orbit_root = bpy.data.objects.new("ViralStormRoot", None)
    bpy.context.collection.objects.link(orbit_root)
    orbit_root.location = (0.0, 5.2, 2.25)

    for i in range(26):
        ang = (i / 26.0) * math.pi * 2.0 + rng.uniform(-0.18, 0.18)
        rad = rng.uniform(1.65, 3.65)
        lz = rng.uniform(-1.35, 1.85)
        px = math.cos(ang) * rad
        py = math.sin(ang) * rad * 0.85

        bpy.ops.mesh.primitive_plane_add(
            size=1.0,
            location=(px, py, lz),
            rotation=(math.pi / 2 + rng.uniform(-0.22, 0.22), rng.uniform(-0.16, 0.16), ang + math.pi / 2),
        )
        card = bpy.context.active_object
        card.parent = orbit_root
        w = rng.uniform(1.05, 1.52)
        h = w * (380.0 / 640.0)
        cm.assign_mat(card, mats[i % len(mats)])

        st_f = max(1, mid - 8 + int(rng.uniform(0, 28)))
        cm.kf_scale(card, 1, (0.001, 0.001, 0.001))
        cm.kf_scale(card, st_f, (0.001, 0.001, 0.001))
        cm.kf_scale(card, min(f_count, st_f + 16), (w, h, 1.0))
        cm.kf_scale(card, max(st_f + 22, int(f_count * 0.86)), (w * 1.06, h * 1.06, 1.0))
        cm.kf_scale(card, f_count, (w * 0.55, h * 0.55, 1.0))
        cm.set_bezier_ease(card, "BEZIER", "EASE_IN_OUT")

    cm.kf_rot(orbit_root, mid, (0.0, 0.0, 0.0))
    cm.kf_rot(orbit_root, f_count, (0.0, 0.0, math.radians(82)))
    cm.set_bezier_ease(orbit_root, "BEZIER", "EASE_IN_OUT")


def _build_optical_clarity_lens(f_count: int):
    """Lente óptico de precisión PBR (anillos de latón/titanio + cristal refractivo) al fondo."""
    lens_root = bpy.data.objects.new("OpticalClarityLens", None)
    bpy.context.collection.objects.link(lens_root)
    lens_root.location = (0.0, 5.2, 2.25)

    brass_mat = cm.make_pbr_mat("R071_LensBrass", (0.96, 0.76, 0.26, 1.0), metallic=0.94, roughness=0.20, coat=0.45)
    titanium_mat = cm.make_pbr_mat("R071_LensTi", (0.34, 0.40, 0.48, 1.0), metallic=0.90, roughness=0.26)
    glass_mat = cm.make_pbr_mat(
        "R071_LensGlass", (0.92, 0.97, 1.0, 1.0),
        metallic=0.0, roughness=0.04, transmission=0.94, ior=1.52, coat=0.80,
        emission=(1.0, 0.86, 0.42, 1.0), emission_strength=0.35,
    )

    # Anillo exterior biselado de latón
    bpy.ops.mesh.primitive_torus_add(
        major_segments=84, minor_segments=24, major_radius=1.18, minor_radius=0.11,
        location=(0.0, 0.0, 0.0), rotation=(math.pi / 2, 0.0, 0.0),
    )
    outer = bpy.context.active_object
    outer.parent = lens_root
    cm.smooth(outer)
    cm.assign_mat(outer, brass_mat)

    # Anillo medio de titanio
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=18, major_radius=1.34, minor_radius=0.048,
        location=(0.0, 0.0, 0.0), rotation=(math.pi / 2, 0.0, 0.0),
    )
    mid_ring = bpy.context.active_object
    mid_ring.parent = lens_root
    cm.smooth(mid_ring)
    cm.assign_mat(mid_ring, titanium_mat)

    # Cristal central biconvexo
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.08, location=(0.0, 0.0, 0.0))
    glass = bpy.context.active_object
    glass.scale = (1.0, 0.24, 1.0)
    glass.parent = lens_root
    cm.smooth(glass)
    cm.assign_mat(glass, glass_mat)

    # Rotación gimbal elegante
    cm.kf_rot(mid_ring, 1, (math.pi / 2, 0.0, 0.0))
    cm.kf_rot(mid_ring, f_count, (math.pi / 2, math.radians(160), math.radians(38)))
    cm.set_bezier_ease(mid_ring, "BEZIER", "EASE_IN_OUT")
    cm.kf_scale(lens_root, 1, (0.86, 0.86, 0.86))
    cm.kf_scale(lens_root, int(f_count * 0.5), (1.02, 1.02, 1.02))
    cm.kf_scale(lens_root, f_count, (1.16, 1.16, 1.16))
    cm.set_bezier_ease(lens_root, "BEZIER", "EASE_IN_OUT")


def _build_volumetric_fog(f_count: int):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 6.0, 3.0))
    fog = bpy.context.active_object
    fog.name = "CorridorVolFog"
    fog.scale = (16.0, 26.0, 9.0)
    mat = bpy.data.materials.new("R071_CorridorFog")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    mid = max(20, int(f_count * 0.48))
    end_clear = max(mid + 20, int(f_count * 0.82))
    pv.inputs["Anisotropy"].default_value = 0.62

    def kf(sock, frame, val):
        sock.default_value = val
        sock.keyframe_insert(data_path="default_value", frame=frame)

    kf(pv.inputs["Density"], 1, 0.015)
    kf(pv.inputs["Density"], mid, 0.022)
    kf(pv.inputs["Density"], int(f_count * 0.68), 0.042)
    kf(pv.inputs["Density"], f_count, 0.012)
    kf(pv.inputs["Color"], 1, (0.14, 0.46, 0.82, 1.0))
    kf(pv.inputs["Color"], mid + 14, (0.78, 0.14, 0.36, 1.0))
    kf(pv.inputs["Color"], end_clear, (0.64, 0.16, 0.34, 1.0))
    kf(pv.inputs["Color"], f_count, (1.0, 0.78, 0.32, 1.0))
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    cm.assign_mat(fog, mat)


def _build_scene(f_count: int):
    tex_paths = _generate_textures()
    mid = max(20, int(f_count * 0.48))
    end_clear = max(mid + 20, int(f_count * 0.82))

    # Mundo oscuro limpio
    world = bpy.data.worlds.new("R071_DataCorridorWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.008, 0.016, 0.042, 1.0)
    bg.inputs["Strength"].default_value = 0.9
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    led_mat = _make_shifting_led_mat("R071_ShiftLED", f_count)
    _build_reflective_floor_and_rails(led_mat)
    _build_server_corridor(led_mat)
    _build_holographic_screens(tex_paths, f_count)
    _build_optical_clarity_lens(f_count)
    _build_viral_card_storm(tex_paths, f_count)
    _build_volumetric_fog(f_count)

    # Luces dramáticas del corredor: cian limpio → carmesí desinformación → dorado claridad
    def add_shift_area(name, loc, target, energy_vals, color_vals, size=3.4):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.size = size
        obj = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        for f_k, en in energy_vals:
            ld.energy = en
            ld.keyframe_insert(data_path="energy", frame=f_k)
        for f_k, col in color_vals:
            ld.color = col
            ld.keyframe_insert(data_path="color", frame=f_k)
        return obj

    add_shift_area(
        "CorridorKeyL", (-2.6, 1.8, 3.8), (0.0, 5.2, 2.2),
        [(1, 460), (mid, 520), (f_count, 320)],
        [(1, (0.20, 0.78, 1.0)), (mid - 10, (0.20, 0.78, 1.0)), (mid + 16, (1.0, 0.16, 0.34)), (f_count, (1.0, 0.76, 0.30))],
    )
    add_shift_area(
        "CorridorKeyR", (2.6, 4.2, 3.8), (0.0, 5.2, 2.2),
        [(1, 440), (mid, 500), (f_count, 300)],
        [(1, (0.58, 0.40, 1.0)), (mid - 10, (0.58, 0.40, 1.0)), (mid + 16, (0.98, 0.24, 0.62)), (f_count, (0.42, 0.84, 1.0))],
    )

    # Haz dorado volumétrico atravesando el lente óptico al final
    beam_d = bpy.data.lights.new("GoldenClarityBeam", type="SPOT")
    beam_d.color = (1.0, 0.82, 0.34)
    beam_d.spot_size = math.radians(32.0)
    beam_d.spot_blend = 0.50
    beam = bpy.data.objects.new("GoldenClarityBeam", beam_d)
    bpy.context.collection.objects.link(beam)
    beam.location = (0.0, 10.6, 2.35)
    beam.rotation_euler = (Vector((0.0, 1.5, 1.8)) - Vector(beam.location)).to_track_quat("-Z", "Y").to_euler()
    for f_k, en in [(1, 240), (mid, 380), (end_clear, 2600), (f_count, 5600)]:
        beam_d.energy = en
        beam_d.keyframe_insert(data_path="energy", frame=f_k)

    # Cámara 30mm f/2.4: Dolly In inmersivo por el pasillo hacia el lente óptico
    cam, tgt = cm.make_camera(lens=30.0, fstop=2.4, loc=(0.0, -4.6, 1.95), target=(0.0, 5.2, 2.25))
    cm.kf_loc(cam, 1, (0.18, -4.8, 1.85))
    cm.kf_loc(cam, mid, (-0.16, -0.95, 2.05))
    cm.kf_loc(cam, int(f_count * 0.78), (0.35, 0.65, 2.18))
    cm.kf_loc(cam, f_count, (0.0, 1.65, 2.22))
    cm.kf_loc(tgt, 1, (0.0, 5.2, 2.20))
    cm.kf_loc(tgt, f_count, (0.0, 5.2, 2.25))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 480)))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    r061._configure_cinema_eevee(
        scene,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        out_path=args.out,
        test_frame=args.test_frame,
    )
    _build_scene(f_count)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
