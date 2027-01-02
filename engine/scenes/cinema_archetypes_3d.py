#!/usr/bin/env python3
"""
engine/scenes/cinema_archetypes_3d.py — Motor modular de 8 Arquetipos Cinematográficos 3D PBR
para Blender 5.0.1 (EEVEE Next + Raytracing + Motion Blur + AgX Punchy).

Soporta TANTO Reels 9:16 (1080×1920) COMO YouTube 16:9 (1920×1080) y sincroniza el giro
visual (luces, transformación, revelación) al `pivot_u` real extraído del VTT del audio.

Los 8 arquetipos:
  1. 01_data_ai_corridor  — Corredor de datos PBR + racks + pantallas 2K + Ente IA + tormenta
  2. 02_deep_cosmos       — Espacio profundo volumétrico (expansión, agujero negro, telaraña, CMB, estrella)
  3. 03_quantum_atom_lab  — Laboratorio cuántico oscuro + orbitales/ondas + haces láser + espectrómetro 2K
  4. 04_warm_study_desk   — Escritorio cálido con lámpara + laptop 3D + pantalla 2K + proyección holográfica
  5. 05_prototype_vault   — Línea de inspección / bóveda de patentes + 3 arcos láser con etiquetas 2K + prototipo
  6. 06_global_network    — Globo PBR + arcos de fibra óptica entre continentes + 3 portales luminosos 2K
  7. 07_ocean_earth_epic  — Océano dinámico / horizonte planetario + nubes volumétricas + brújula/monolito vivo
  8. 08_bio_nanolab       — Cámara macro bio-nano + doble hélice ADN PBR + células translúcidas + telemetría 2K
"""
import hashlib
import json
import math
import random
import re
from pathlib import Path

try:
    import bpy
    from mathutils import Vector
    import common as cm
    import r06_1_intro3d as r061
except ImportError:
    bpy = None
    Vector = None
    cm = None
    r061 = None

ROOT = Path(__file__).resolve().parent.parent.parent
GUIDES_JSON = ROOT / "engine" / "gold_guides_cap0_cap1.json"

ARCHETYPES = (
    "01_data_ai_corridor",
    "02_deep_cosmos",
    "03_quantum_atom_lab",
    "04_warm_study_desk",
    "05_prototype_vault",
    "06_global_network",
    "07_ocean_earth_epic",
    "08_bio_nanolab",
)

ACCENT_HEX_RGBA = {
    "cyan": ((56, 189, 248), (0.14, 0.82, 1.0, 1.0)),
    "gold": ((250, 204, 21), (1.0, 0.78, 0.20, 1.0)),
    "emerald": ((52, 211, 153), (0.16, 0.88, 0.60, 1.0)),
    "violet": ((167, 139, 250), (0.64, 0.44, 1.0, 1.0)),
    "cosmic": ((129, 140, 248), (0.48, 0.46, 1.0, 1.0)),
    "amber": ((251, 146, 60), (1.0, 0.56, 0.20, 1.0)),
    "crimson": ((251, 113, 133), (1.0, 0.24, 0.38, 1.0)),
}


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


def _safe_slug(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", str(s or "item")).strip("_")[:48] or "item"


def _make_2k_panel_texture(
    cache_key: str,
    kicker: str,
    headline: str,
    bullets: list[str],
    accent_rgb=(56, 189, 248),
    secondary_rgb=(250, 204, 21),
    badge: str = "STEM · LIVE",
) -> Path:
    """Genera una pantalla holográfica 2K (1280×768) nítida con Pillow para cualquier módulo/reel."""
    from PIL import Image, ImageDraw

    gen_dir = cm.GEN_DIR / "archetypes"
    gen_dir.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha1(
        json.dumps([kicker, headline, bullets, accent_rgb, secondary_rgb, badge], ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:10]
    out_p = gen_dir / f"panel_{_safe_slug(cache_key)}_{sig}.png"
    if out_p.exists():
        return out_p

    W, H = 1280, 768
    img = Image.new("RGB", (W, H), (6, 13, 28))
    d = ImageDraw.Draw(img)

    # Rejilla fina técnica
    grid_c = (max(8, accent_rgb[0] // 7), max(16, accent_rgb[1] // 6), max(28, accent_rgb[2] // 5))
    for gx in range(0, W, 64):
        d.line([(gx, 0), (gx, H)], fill=grid_c, width=1)
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=grid_c, width=1)

    # Marco principal brillante
    d.rounded_rectangle([20, 20, W - 20, H - 20], radius=28, outline=accent_rgb, width=6)
    d.rounded_rectangle([42, 42, 560, 114], radius=16, fill=(10, 28, 54), outline=accent_rgb, width=3)

    f_kicker = _load_font(30, True)
    f_head = _load_font(54, True)
    f_bul = _load_font(34, True)
    f_sm = _load_font(24, False)

    d.text((68, 58), str(kicker or "JÓVENES STEM").upper()[:28], fill=accent_rgb, font=f_kicker)
    d.rounded_rectangle([W - 350, 44, W - 44, 112], radius=16, fill=(24, 20, 10), outline=secondary_rgb, width=3)
    d.text((W - 322, 60), str(badge or "LIVE")[:18], fill=secondary_rgb, font=f_kicker)

    # Titular principal envuelto en máximo 2 líneas
    words = str(headline or "Ciencia en acción").split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= 28:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    for li, ln in enumerate(lines):
        d.text((54, 148 + li * 66), ln, fill=(248, 250, 252), font=f_head)

    # Panel izquierdo: bullets limpios
    d.rounded_rectangle([46, 304, 820, 668], radius=22, fill=(8, 20, 42), outline=(36, 72, 114), width=3)
    clean_bullets = [str(b).strip() for b in (bullets or []) if str(b).strip()][:3]
    if not clean_bullets:
        clean_bullets = ["Observación y evidencia", "Modelo verificable", "Aplicación real STEM"]
    for bi, bt in enumerate(clean_bullets):
        by = 338 + bi * 106
        col = accent_rgb if bi % 2 == 0 else secondary_rgb
        d.rounded_rectangle([72, by + 6, 134, by + 60], radius=12, fill=(col[0] // 4, col[1] // 4, col[2] // 4), outline=col, width=3)
        d.text((86, by + 16), f"0{bi + 1}", fill=col, font=f_kicker)
        d.text((156, by + 14), bt[:32], fill=(226, 232, 240), font=f_bul)

    # Panel derecho: onda + barras de telemetría
    d.rounded_rectangle([846, 304, W - 46, 668], radius=22, fill=(8, 20, 42), outline=(36, 72, 114), width=3)
    pts = []
    for i in range(44):
        x = 874 + i * 8.1
        y = 435 - math.sin(i * 0.28 + len(headline) * 0.2) * 58 - math.cos(i * 0.13) * 24
        pts.append((x, y))
    d.line(pts, fill=accent_rgb, width=6)
    pts2 = [(x, y + 32) for x, y in pts]
    d.line(pts2, fill=secondary_rgb, width=4)

    for bi, val in enumerate((0.88, 0.72, 0.94)):
        by = 532 + bi * 38
        d.rounded_rectangle([876, by, W - 76, by + 20], radius=8, fill=(18, 36, 64))
        d.rounded_rectangle([876, by, int(876 + (W - 952) * val), by + 20], radius=8, fill=accent_rgb if bi != 1 else secondary_rgb)

    # Footer técnico
    d.text((56, H - 64), "JÓVENESSTEM · GOLD V4 · REAL-TIME TELEMETRY", fill=(148, 163, 184), font=f_sm)
    img.save(out_p)
    return out_p


def _make_gate_banner_texture(cache_key: str, num: str, label: str, sub: str, accent_rgb) -> Path:
    """Genera textura 2K panorámica (1024×256) para arcos láser y portales 3D."""
    from PIL import Image, ImageDraw

    gen_dir = cm.GEN_DIR / "archetypes"
    gen_dir.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha1(f"{num}|{label}|{sub}|{accent_rgb}".encode("utf-8")).hexdigest()[:10]
    out_p = gen_dir / f"gate_{_safe_slug(cache_key)}_{sig}.png"
    if out_p.exists():
        return out_p

    W, H = 1024, 256
    img = Image.new("RGB", (W, H), (8, 14, 30))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([12, 12, W - 12, H - 12], radius=24, fill=(10, 20, 40), outline=accent_rgb, width=7)
    f_num = _load_font(84, True)
    f_lbl = _load_font(56, True)
    f_sub = _load_font(30, True)
    d.rounded_rectangle([38, 42, 202, H - 42], radius=18, fill=(accent_rgb[0] // 4, accent_rgb[1] // 4, accent_rgb[2] // 4), outline=accent_rgb, width=4)
    d.text((66, 76), str(num)[:3], fill=accent_rgb, font=f_num)
    d.text((236, 56), str(label).upper()[:22], fill=(255, 255, 255), font=f_lbl)
    d.text((238, 142), str(sub)[:36], fill=accent_rgb, font=f_sub)
    img.save(out_p)
    return out_p


def _make_screen_mat(name: str, img_path: Path, emission_strength: float = 2.8):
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


def _make_pivot_emissive_mat(name: str, f_count: int, pivot_f: int, c_before, c_after, strength_a=5.2, strength_b=8.6):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.16)

    def kf(sock, frame: int, val):
        sock.default_value = val
        sock.keyframe_insert(data_path="default_value", frame=max(1, min(f_count, int(frame))))

    for sname in ("Base Color", "Emission Color"):
        if sname in bsdf.inputs:
            sk = bsdf.inputs[sname]
            kf(sk, 1, c_before)
            kf(sk, max(2, pivot_f - 10), c_before)
            kf(sk, min(f_count, pivot_f + 14), c_after)
            kf(sk, f_count, c_after)
    if "Emission Strength" in bsdf.inputs:
        es = bsdf.inputs["Emission Strength"]
        kf(es, 1, strength_a)
        kf(es, max(2, pivot_f - 8), strength_a)
        kf(es, min(f_count, pivot_f + 14), strength_b)
        kf(es, f_count, strength_b)
    return mat


def _add_volumetric_fog(f_count: int, pivot_f: int, col_a, col_b, d_a=0.014, d_b=0.022):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 5.0, 3.0))
    fog = bpy.context.active_object
    fog.name = "CinemaArchVolFog"
    fog.scale = (20.0, 26.0, 11.0)
    mat = bpy.data.materials.new("CinemaArchVolFogMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Anisotropy"].default_value = 0.56

    def kf(sock, frame: int, val):
        sock.default_value = val
        sock.keyframe_insert(data_path="default_value", frame=max(1, min(f_count, int(frame))))

    kf(pv.inputs["Density"], 1, d_a)
    kf(pv.inputs["Density"], max(2, pivot_f - 6), d_a)
    kf(pv.inputs["Density"], min(f_count, pivot_f + 14), d_b)
    kf(pv.inputs["Density"], f_count, d_a * 0.9)
    kf(pv.inputs["Color"], 1, col_a)
    kf(pv.inputs["Color"], max(2, pivot_f - 6), col_a)
    kf(pv.inputs["Color"], min(f_count, pivot_f + 16), col_b)
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    cm.assign_mat(fog, mat)


def _add_floating_particles(f_count: int, mat, count=42, seed=42, spread=(4.5, 6.0, 4.0), center=(0.0, 3.5, 2.0)):
    rng = random.Random(seed)
    root = bpy.data.objects.new(f"Particles_{seed}", None)
    bpy.context.collection.objects.link(root)
    for _ in range(count):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=8, ring_count=6,
            radius=rng.uniform(0.016, 0.044),
            location=(
                center[0] + rng.uniform(-spread[0], spread[0]),
                center[1] + rng.uniform(-spread[1], spread[1]),
                center[2] + rng.uniform(-spread[2] * 0.5, spread[2] * 0.5),
            ),
        )
        p = bpy.context.active_object
        p.parent = root
        cm.assign_mat(p, mat)
    cm.kf_loc(root, 1, (0.0, 0.0, -0.30))
    cm.kf_loc(root, f_count, (0.24, -0.35, 0.58))
    cm.set_bezier_ease(root, "BEZIER", "EASE_IN_OUT")


def _setup_dark_world(color=(0.008, 0.015, 0.036, 1.0), strength=0.85):
    world = bpy.data.worlds.new("CinemaArchWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = color
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_shift_light(name, loc, target, f_count, pivot_f, col_a, col_b, en_a=480.0, en_b=640.0, size=3.4):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.size = size
    obj = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for fk, en in [(1, en_a), (max(2, pivot_f - 8), en_a), (min(f_count, pivot_f + 16), en_b), (f_count, en_b * 0.92)]:
        ld.energy = en
        ld.keyframe_insert(data_path="energy", frame=fk)
    for fk, col in [(1, col_a), (max(2, pivot_f - 8), col_a), (min(f_count, pivot_f + 16), col_b), (f_count, col_b)]:
        ld.color = col
        ld.keyframe_insert(data_path="color", frame=fk)
    return obj


def _reflective_floor(name="ArchObsidianFloor", z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=48.0, location=(0.0, 6.0, z))
    fl = bpy.context.active_object
    fmat = cm.make_pbr_mat(name, (0.010, 0.016, 0.032, 1.0), metallic=0.46, roughness=0.09, coat=0.86)
    nt = fmat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 5.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    cm.assign_mat(fl, fmat)
    return fl


def _cam_dolly(f_count: int, pivot_f: int, is_wide: bool, p_start, p_mid, p_end, t_start, t_end, lens_v=32.0, lens_w=30.0):
    lens = lens_w if is_wide else lens_v
    if is_wide:
        # En 16:9 acercamos ligeramente la cámara en Y para llenar el encuadre panorámico
        p_start = (p_start[0] * 1.15, p_start[1] * 0.88, p_start[2])
        p_mid = (p_mid[0] * 1.15, p_mid[1] * 0.88, p_mid[2])
        p_end = (p_end[0] * 1.15, p_end[1] * 0.88, p_end[2])
    cam, tgt = cm.make_camera(lens=lens, fstop=2.6, loc=p_start, target=t_start)
    cm.kf_loc(cam, 1, p_start)
    cm.kf_loc(cam, pivot_f, p_mid)
    cm.kf_loc(cam, f_count, p_end)
    cm.kf_loc(tgt, 1, t_start)
    cm.kf_loc(tgt, f_count, t_end)
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")
    return cam, tgt


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 1: 01_data_ai_corridor
# ─────────────────────────────────────────────────────────────────────────────
def _build_01_data_ai_corridor(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    _setup_dark_world((0.008, 0.015, 0.038, 1.0), 0.9)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["cyan"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    alert_rgba = (1.0, 0.20, 0.36, 1.0) if cfg.get("variant") == "alert" else gold_rgba

    led_mat = _make_pivot_emissive_mat("A01_LED", f_count, pivot_f, acc_rgba, alert_rgba, 5.8, 8.8)
    _reflective_floor("A01_Floor", 0.0)
    for rx in (-1.35, -0.52, 0.52, 1.35):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 6.2, 0.018))
        r = bpy.context.active_object
        r.scale = (0.045, 22.0, 0.018)
        cm.assign_mat(r, led_mat)

    chassis_mat = cm.make_pbr_mat("A01_Rack", (0.045, 0.055, 0.082, 1.0), metallic=0.84, roughness=0.28, coat=0.30)
    for side in (-1.0, 1.0):
        for ry in (0.6, 3.8, 7.0):
            rx = side * (3.7 if is_wide else 3.1)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, ry, 2.3))
            b = bpy.context.active_object
            b.scale = (1.1, 1.8, 4.6)
            cm.assign_mat(b, chassis_mat)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx - side * 0.58, ry - 0.82, 2.3))
            vl = bpy.context.active_object
            vl.scale = (0.03, 0.05, 4.4)
            cm.assign_mat(vl, led_mat)

    # 2 pantallas 2K personalizadas con texto del módulo/reel
    p_tex1 = _make_2k_panel_texture(
        f"{cfg['key']}_s1", cfg["kicker"], cfg["screen_title"], cfg["screen_bullets"], acc_rgb, gold_rgb, cfg["badge"]
    )
    p_tex2 = _make_2k_panel_texture(
        f"{cfg['key']}_s2", cfg["kicker2"], cfg["screen_title2"], cfg["screen_bullets2"], gold_rgb, acc_rgb, "GOLD V4"
    )
    m1 = _make_screen_mat("A01_Scr1", p_tex1, 2.8)
    m2 = _make_screen_mat("A01_Scr2", p_tex2, 2.8)
    screen_specs = [
        (-1.85 if is_wide else -1.52, 2.0, 2.15, math.radians(24), m1, 2.05),
        (1.85 if is_wide else 1.52, 2.8, 2.55, math.radians(-24), m2, 2.05),
        (-2.05 if is_wide else -1.68, 5.8, 2.65, math.radians(18), m2, 2.15),
        (2.05 if is_wide else 1.68, 6.4, 2.05, math.radians(-18), m1, 2.15),
    ]
    for si, (sx, sy, sz, yaw, smat, sc) in enumerate(screen_specs):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(sx, sy, sz), rotation=(math.pi / 2, 0.0, yaw))
        pl = bpy.context.active_object
        pl.scale = (sc, sc * 0.60, 1.0)
        cm.assign_mat(pl, smat)
        for fi in (1, pivot_f, f_count):
            dz = math.sin(si * 1.4 + (fi / float(f_count)) * math.pi * 2.0) * 0.14
            cm.kf_loc(pl, fi, (sx, sy, sz + dz))
        cm.set_bezier_ease(pl, "BEZIER", "EASE_IN_OUT")

    # Núcleo Ente IA / Prisma central animado (versión esbelta y luminosa)
    ai_root = bpy.data.objects.new("A01_AICore", None)
    bpy.context.collection.objects.link(ai_root)
    ai_root.location = (0.0, 5.2, 2.10)
    shell_mat = cm.make_pbr_mat("A01_AIShell", (0.76, 0.82, 0.90, 1.0), metallic=0.82, roughness=0.18, coat=0.80)
    visor_mat = cm.make_pbr_mat("A01_AIVisor", (0.01, 0.015, 0.028, 1.0), metallic=0.92, roughness=0.04, coat=1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=24, radius=0.52, location=(0.0, 0.0, 0.55))
    head = bpy.context.active_object
    head.parent = ai_root
    cm.smooth(head)
    cm.assign_mat(head, shell_mat)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=20, radius=0.46, location=(0.0, -0.14, 0.55))
    vis = bpy.context.active_object
    vis.scale = (0.96, 0.84, 0.54)
    vis.parent = ai_root
    cm.smooth(vis)
    cm.assign_mat(vis, visor_mat)
    for sx in (-0.15, 0.15):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.068, location=(sx, -0.49, 0.56))
        eye = bpy.context.active_object
        eye.scale = (1.6, 0.34, 0.52)
        eye.parent = ai_root
        cm.smooth(eye)
        cm.assign_mat(eye, led_mat)

    # Prisma hexagonal flotante debajo (escudo de filtrado)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.72, depth=0.95, location=(0.0, 0.0, -0.45))
    prism = bpy.context.active_object
    prism.parent = ai_root
    cm.assign_mat(prism, cm.make_pbr_mat("A01_Prism", (0.05, 0.08, 0.14, 1.0), metallic=0.84, roughness=0.18, coat=0.85))
    for ri, rad in enumerate((1.38, 1.72)):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=64, minor_segments=12, major_radius=rad, minor_radius=0.018,
            location=(0.0, 0.0, 0.18), rotation=(math.radians(66 - ri * 24), math.radians(22 * (-1) ** ri), 0.0),
        )
        rg = bpy.context.active_object
        rg.parent = ai_root
        cm.smooth(rg)
        cm.assign_mat(rg, led_mat)
        cm.kf_rot(rg, 1, tuple(rg.rotation_euler))
        cm.kf_rot(rg, f_count, (rg.rotation_euler[0], rg.rotation_euler[1], math.radians(150 * (-1) ** ri)))

    cm.kf_loc(ai_root, 1, (0.0, 5.2, 1.98))
    cm.kf_loc(ai_root, pivot_f, (0.0, 5.2, 2.24))
    cm.kf_loc(ai_root, f_count, (0.0, 5.2, 2.08))
    cm.kf_rot(ai_root, 1, (0.0, 0.0, math.radians(-14)))
    cm.kf_rot(ai_root, pivot_f, (0.0, 0.0, math.radians(12)))
    cm.kf_rot(ai_root, f_count, (0.0, 0.0, 0.0))
    cm.set_bezier_ease(ai_root, "BEZIER", "EASE_IN_OUT")

    _add_volumetric_fog(f_count, pivot_f, (0.14, 0.44, 0.80, 1.0), (0.85, 0.62, 0.24, 1.0), 0.014, 0.024)
    _add_floating_particles(f_count, led_mat, 38, seed=101 + cfg["seed"])
    _add_shift_light("A01_KeyL", (-2.8, 1.4, 3.8), (0.0, 5.2, 2.1), f_count, pivot_f, acc_rgba[:3], alert_rgba[:3], 480, 620)
    _add_shift_light("A01_KeyR", (2.8, 3.8, 3.8), (0.0, 5.2, 2.1), f_count, pivot_f, (0.52, 0.44, 1.0), (1.0, 0.82, 0.36), 420, 580)
    _cam_dolly(f_count, pivot_f, is_wide, (0.22, -4.6, 1.92), (-0.18, -0.8, 2.12), (0.0, 1.4, 2.20), (0.0, 5.2, 2.10), (0.0, 5.2, 2.15))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 2: 02_deep_cosmos
# ─────────────────────────────────────────────────────────────────────────────
def _build_02_deep_cosmos(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    cm.setup_world_night(bg_strength=0.40, refl_strength=0.38)
    cm.add_starfield_sky(155, y_min=16.0, y_max=36.0, z_min=-4.0, z_max=16.0)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["cosmic"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    variant = cfg.get("variant", "expansion")

    core_mat = _make_pivot_emissive_mat("A02_Core", f_count, pivot_f, acc_rgba, gold_rgba, 5.0, 10.5)
    root = bpy.data.objects.new("A02_CosmosRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 4.5, 2.0)

    if variant == "blackhole":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=56, ring_count=32, radius=1.05, location=(0.0, 0.0, 0.0))
        bh = bpy.context.active_object
        bh.parent = root
        cm.smooth(bh)
        cm.assign_mat(bh, cm.make_pbr_mat("A02_BH", (0.002, 0.002, 0.004, 1.0), metallic=0.0, roughness=0.04))
        for ri, (rad, mr, scz) in enumerate(((1.95, 0.34, 0.14), (2.75, 0.22, 0.08))):
            bpy.ops.mesh.primitive_torus_add(
                major_segments=96, minor_segments=24, major_radius=rad, minor_radius=mr,
                location=(0.0, 0.0, 0.0), rotation=(math.radians(76), math.radians(-14), 0.0),
            )
            dk = bpy.context.active_object
            dk.scale = (1.0, 1.0, scz)
            dk.parent = root
            cm.smooth(dk)
            cm.assign_mat(dk, core_mat if ri == 0 else cm.make_pbr_mat("A02_DiskOuter", (1.0, 0.45, 0.14, 1.0), emission=(1.0, 0.45, 0.14, 1.0), emission_strength=4.2))
            cm.kf_rot(dk, 1, (math.radians(76), math.radians(-14), 0.0))
            cm.kf_rot(dk, f_count, (math.radians(76), math.radians(-14), math.radians(160 * (1 if ri == 0 else -1))))
        # Chorro relativista vertical
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.14, depth=7.2, location=(0.0, 0.0, 0.0))
        jet = bpy.context.active_object
        jet.parent = root
        cm.smooth(jet)
        cm.assign_mat(jet, _make_pivot_emissive_mat("A02_Jet", f_count, pivot_f, (0.35, 0.78, 1.0, 1.0), (1.0, 0.84, 0.42, 1.0), 3.2, 7.5))
    elif variant == "cosmic_web":
        rng = random.Random(202 + cfg["seed"])
        pts = [(rng.uniform(-2.6, 2.6), rng.uniform(-2.0, 2.0), rng.uniform(-1.9, 1.9)) for _ in range(18)]
        for pi, pt in enumerate(pts):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=rng.uniform(0.08, 0.22), location=pt)
            nd = bpy.context.active_object
            nd.parent = root
            cm.smooth(nd)
            cm.assign_mat(nd, core_mat if pi % 2 == 0 else cm.make_pbr_mat("A02_WebNode", acc_rgba, emission=acc_rgba, emission_strength=6.5))
        # Filamentos luminosos conectando nodos vecinos
        fil_mat = cm.make_pbr_mat("A02_Filament", (0.48, 0.56, 1.0, 1.0), emission=(0.48, 0.56, 1.0, 1.0), emission_strength=2.8)
        for i in range(len(pts)):
            for j in range(i + 1, min(len(pts), i + 4)):
                v1, v2 = Vector(pts[i]), Vector(pts[j])
                dist = (v2 - v1).length
                if dist < 3.6:
                    mid_p = (v1 + v2) * 0.5
                    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=dist, location=mid_p)
                    cyl = bpy.context.active_object
                    cyl.rotation_euler = (v2 - v1).to_track_quat("Z", "Y").to_euler()
                    cyl.parent = root
                    cm.assign_mat(cyl, fil_mat)
        cm.kf_rot(root, 1, (0.0, 0.0, math.radians(-18)))
        cm.kf_rot(root, f_count, (math.radians(10), 0.0, math.radians(38)))
    else:
        # Expansión estelar / planeta PBR con ondas de espacio-tiempo y núcleo en ignición
        bpy.ops.mesh.primitive_uv_sphere_add(segments=56, ring_count=32, radius=1.18, location=(0.0, 0.0, 0.0))
        body = bpy.context.active_object
        body.parent = root
        cm.smooth(body)
        pmat = cm.make_pbr_mat("A02_CosmicSphere", (0.12, 0.28, 0.65, 1.0), roughness=0.35, coat=0.45)
        nt = pmat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 4.2
        noise.inputs["Detail"].default_value = 8.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.26
        ramp.color_ramp.elements[0].color = (0.04, 0.08, 0.24, 1.0)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = acc_rgba
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if variant in ("star_forge", "expansion"):
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
            cm.set_bsdf_input(bsdf, ["Emission Strength"], 3.8)
        cm.assign_mat(body, pmat)

        # Anillos de espacio-tiempo expandiéndose al llegar a pivot_f
        for ri, rad in enumerate((1.72, 2.22, 2.75)):
            bpy.ops.mesh.primitive_torus_add(
                major_segments=84, minor_segments=14, major_radius=rad, minor_radius=0.026,
                location=(0.0, 0.0, 0.0), rotation=(math.radians(74 - ri * 12), math.radians(-16 + ri * 14), 0.0),
            )
            ring = bpy.context.active_object
            ring.parent = root
            cm.smooth(ring)
            cm.assign_mat(ring, core_mat)
            cm.kf_scale(ring, 1, (0.72, 0.72, 0.72))
            cm.kf_scale(ring, pivot_f, (1.02, 1.02, 1.02))
            cm.kf_scale(ring, f_count, (1.28, 1.28, 1.28))
            cm.kf_rot(ring, 1, tuple(ring.rotation_euler))
            cm.kf_rot(ring, f_count, (ring.rotation_euler[0], ring.rotation_euler[1], math.radians(110 * (-1) ** ri)))
            cm.set_bezier_ease(ring, "BEZIER", "EASE_IN_OUT")
        cm.kf_rot(body, 1, (0.0, 0.0, 0.0))
        cm.kf_rot(body, f_count, (0.0, 0.0, math.radians(72)))

    # Pantalla 2K astrofísica flotante en segundo plano lateral
    p_tex = _make_2k_panel_texture(
        f"{cfg['key']}_cos", cfg["kicker"], cfg["screen_title"], cfg["screen_bullets"], acc_rgb, gold_rgb, cfg["badge"]
    )
    sx = 2.65 if is_wide else 1.48
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(sx, 5.4, 3.25 if not is_wide else 2.45), rotation=(math.pi / 2, 0.0, math.radians(-22)))
    hud = bpy.context.active_object
    hud.scale = (2.15, 1.28, 1.0)
    cm.assign_mat(hud, _make_screen_mat("A02_HUD", p_tex, 2.5))

    _add_volumetric_fog(f_count, pivot_f, (0.12, 0.20, 0.56, 1.0), (0.68, 0.42, 0.16, 1.0), 0.022 if variant == "cmb_fog" else 0.014, 0.010)
    _add_floating_particles(f_count, core_mat, 54, seed=202 + cfg["seed"], spread=(5.5, 6.5, 4.8), center=(0.0, 4.5, 2.0))
    _add_shift_light("A02_Key", (-3.5, 0.5, 4.2), (0.0, 4.5, 2.0), f_count, pivot_f, acc_rgba[:3], gold_rgba[:3], 640, 880)
    _add_shift_light("A02_Rim", (3.8, 7.2, 3.2), (0.0, 4.5, 2.0), f_count, pivot_f, (0.35, 0.68, 1.0), (1.0, 0.72, 0.28), 520, 740)
    _cam_dolly(f_count, pivot_f, is_wide, (0.65, -3.4, 1.65), (-0.42, -1.2, 2.15), (0.28, -2.2, 2.55), (0.0, 4.5, 2.0), (0.0, 4.5, 2.05))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 3: 03_quantum_atom_lab
# ─────────────────────────────────────────────────────────────────────────────
def _build_03_quantum_atom_lab(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    _setup_dark_world((0.006, 0.012, 0.032, 1.0), 0.85)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["cyan"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    em_mat = _make_pivot_emissive_mat("A03_QuantumEm", f_count, pivot_f, acc_rgba, gold_rgba, 6.2, 10.2)

    _reflective_floor("A03_LabFloor", 0.0)
    # Mesa óptica hexagonal metálica
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=2.1, depth=0.22, location=(0.0, 4.5, 0.12))
    bench = bpy.context.active_object
    cm.assign_mat(bench, cm.make_pbr_mat("A03_Bench", (0.05, 0.07, 0.11, 1.0), metallic=0.88, roughness=0.22, coat=0.6))

    # Núcleo cuántico + 3 orbitales luminosos + 6 electrones en órbita
    atom = bpy.data.objects.new("A03_AtomRoot", None)
    bpy.context.collection.objects.link(atom)
    atom.location = (0.0, 4.5, 2.15)
    for pi in range(7):
        ang = (pi / 7.0) * math.pi * 2.0
        off = (math.cos(ang) * 0.16, math.sin(ang) * 0.16, ((pi % 3) - 1) * 0.13)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.16, location=off)
        nu = bpy.context.active_object
        nu.parent = atom
        cm.smooth(nu)
        cm.assign_mat(nu, em_mat if pi % 2 == 0 else cm.make_pbr_mat("A03_Neutron", (0.72, 0.80, 0.92, 1.0), metallic=0.85, roughness=0.18))

    for oi, (tilt_x, tilt_y, rad) in enumerate(((62, 18, 1.32), (62, -48, 1.56), (26, 72, 1.78))):
        op = bpy.data.objects.new(f"A03_Orb_{oi}", None)
        bpy.context.collection.objects.link(op)
        op.parent = atom
        op.rotation_euler = (math.radians(tilt_x), math.radians(tilt_y), 0.0)
        bpy.ops.mesh.primitive_torus_add(major_segments=72, minor_segments=12, major_radius=rad, minor_radius=0.018, location=(0, 0, 0))
        trk = bpy.context.active_object
        trk.parent = op
        cm.smooth(trk)
        cm.assign_mat(trk, em_mat)
        for ei in range(2):
            a = ei * math.pi
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.085, location=(math.cos(a) * rad, math.sin(a) * rad, 0.0))
            el = bpy.context.active_object
            el.parent = op
            cm.smooth(el)
            cm.assign_mat(el, cm.make_pbr_mat("A03_Elec", gold_rgba, emission=gold_rgba, emission_strength=9.5))
        cm.kf_rot(op, 1, (math.radians(tilt_x), math.radians(tilt_y), 0.0))
        cm.kf_rot(op, f_count, (math.radians(tilt_x), math.radians(tilt_y), math.radians(240 * (-1) ** oi)))

    # Haces láser gemelos que se encienden y convergen en el núcleo en pivot_f
    for sx in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.032, depth=4.6,
            location=(sx * 2.3, 4.5, 2.15), rotation=(0.0, math.pi / 2, 0.0),
        )
        bm = bpy.context.active_object
        cm.assign_mat(bm, em_mat)
        cm.kf_scale(bm, 1, (0.2, 0.2, 0.2))
        cm.kf_scale(bm, pivot_f, (1.15, 1.15, 1.0))
        cm.kf_scale(bm, f_count, (0.85, 0.85, 1.0))

    p_tex = _make_2k_panel_texture(
        f"{cfg['key']}_q", cfg["kicker"], cfg["screen_title"], cfg["screen_bullets"], acc_rgb, gold_rgb, "QUANTUM · LAB"
    )
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 7.6, 2.55), rotation=(math.pi / 2, 0.0, 0.0))
    scr = bpy.context.active_object
    scr.scale = (3.8 if is_wide else 2.8, 2.25 if is_wide else 1.70, 1.0)
    cm.assign_mat(scr, _make_screen_mat("A03_Spec", p_tex, 2.5))

    _add_volumetric_fog(f_count, pivot_f, (0.12, 0.42, 0.78, 1.0), (0.88, 0.68, 0.22, 1.0), 0.015, 0.022)
    _add_floating_particles(f_count, em_mat, 40, seed=303 + cfg["seed"])
    _add_shift_light("A03_Key", (-3.2, 1.2, 3.8), (0.0, 4.5, 2.15), f_count, pivot_f, acc_rgba[:3], gold_rgba[:3], 520, 760)
    _add_shift_light("A03_Rim", (3.2, 5.8, 3.5), (0.0, 4.5, 2.15), f_count, pivot_f, (0.48, 0.42, 1.0), (0.28, 0.92, 0.76), 440, 620)
    _cam_dolly(f_count, pivot_f, is_wide, (-0.55, -2.2, 1.95), (0.18, 0.25, 2.25), (0.65, 0.95, 2.05), (0.0, 4.5, 2.15), (0.0, 4.5, 2.20))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 4: 04_warm_study_desk
# ─────────────────────────────────────────────────────────────────────────────
def _build_04_warm_study_desk(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    _setup_dark_world((0.012, 0.016, 0.032, 1.0), 0.75)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["cyan"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    em_mat = _make_pivot_emissive_mat("A04_HoloEm", f_count, pivot_f, acc_rgba, gold_rgba, 4.8, 7.6)

    # Escritorio de madera roble miel cálido PBR
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.5, 0.0))
    desk = bpy.context.active_object
    desk.scale = (12.0, 6.5, 0.24)
    cm.assign_mat(desk, cm.make_rich_oak_desk_mat("A04_WarmOakDesk"))

    # Laptop moderna 3D PBR al centro
    alu_mat = cm.make_pbr_mat("A04_Alu", (0.22, 0.25, 0.30, 1.0), metallic=0.92, roughness=0.22, coat=0.55)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.2, 0.16))
    lbase = bpy.context.active_object
    lbase.scale = (2.10, 1.42, 0.07)
    cm.assign_mat(lbase, alu_mat)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.92, 0.88), rotation=(math.radians(-16), 0.0, 0.0))
    llid = bpy.context.active_object
    llid.scale = (2.10, 0.06, 1.38)
    cm.assign_mat(llid, alu_mat)

    p_tex1 = _make_2k_panel_texture(
        f"{cfg['key']}_lap", cfg["kicker"], cfg["screen_title"], cfg["screen_bullets"], acc_rgb, gold_rgb, cfg["badge"]
    )
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 3.88, 0.88), rotation=(math.radians(74), 0.0, 0.0))
    lscr = bpy.context.active_object
    lscr.scale = (1.96, 1.22, 1.0)
    cm.assign_mat(lscr, _make_screen_mat("A04_LaptopScreen", p_tex1, 3.0))

    # Proyección holográfica 2K que se eleva desde la laptop en pivot_f
    p_tex2 = _make_2k_panel_texture(
        f"{cfg['key']}_holo", cfg["kicker2"], cfg["screen_title2"], cfg["screen_bullets2"], gold_rgb, acc_rgb, "STEM_OS"
    )
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 3.55, 2.38), rotation=(math.pi / 2, 0.0, 0.0))
    holo = bpy.context.active_object
    cm.assign_mat(holo, _make_screen_mat("A04_HoloProj", p_tex2, 3.1))
    cm.kf_scale(holo, 1, (0.01, 0.01, 1.0))
    cm.kf_scale(holo, max(2, pivot_f - 10), (0.01, 0.01, 1.0))
    cm.kf_scale(holo, min(f_count, pivot_f + 16), (2.75 if is_wide else 2.25, 1.65 if is_wide else 1.35, 1.0))
    cm.kf_scale(holo, f_count, (2.90 if is_wide else 2.36, 1.74 if is_wide else 1.42, 1.0))
    cm.set_bezier_ease(holo, "BEZIER", "EASE_IN_OUT")

    # Lámpara de escritorio cálida de latón a la izquierda + cuaderno/smartphone a la derecha
    brass_mat = cm.make_pbr_mat("A04_LampBrass", (0.90, 0.70, 0.28, 1.0), metallic=0.92, roughness=0.24)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.34, depth=0.08, location=(-2.15, 3.65, 0.16))
    cm.assign_mat(bpy.context.active_object, brass_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=1.65, location=(-2.15, 3.65, 0.96), rotation=(0.0, math.radians(14), 0.0))
    cm.assign_mat(bpy.context.active_object, brass_mat)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.42, radius2=0.14, depth=0.42, location=(-1.82, 3.55, 1.72), rotation=(0.0, math.radians(-38), 0.0))
    cm.assign_mat(bpy.context.active_object, brass_mat)

    # Smartphone y pila de cuadernos en el escritorio (o desde hero_props)
    try:
        cm.load_blend_collection(cm.HERO_BLEND, "Prop_BookStack", loc=(2.05, 3.85, 0.14), scale=0.88)
        cm.load_blend_collection(cm.HERO_BLEND, "Prop_Smartphone", loc=(1.55, 2.72, 0.16), scale=0.65)
    except Exception:
        pass

    # Luz cálida de lámpara de estudio + relleno azul noche ventana
    cm.add_light("A04_DeskLampWarm", "SPOT", (-1.75, 3.45, 1.56), 950, (1.0, 0.76, 0.42), size=0.45, target=(0.0, 3.3, 0.35), spot_deg=68)
    _add_shift_light("A04_WindowCool", (3.6, 0.8, 3.4), (0.0, 3.4, 1.2), f_count, pivot_f, (0.28, 0.64, 1.0), acc_rgba[:3], 320, 480)
    _add_volumetric_fog(f_count, pivot_f, (0.45, 0.34, 0.22, 1.0), (0.22, 0.48, 0.76, 1.0), 0.012, 0.016)
    _add_floating_particles(f_count, em_mat, 30, seed=404 + cfg["seed"], spread=(3.2, 2.4, 2.2), center=(0.0, 3.5, 1.5))
    _cam_dolly(f_count, pivot_f, is_wide, (-0.85, -0.65, 1.55), (0.22, 0.35, 1.75), (0.0, 0.55, 2.05), (0.0, 3.55, 1.10), (0.0, 3.55, 1.85))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 5: 05_prototype_vault
# ─────────────────────────────────────────────────────────────────────────────
def _build_05_prototype_vault(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    _setup_dark_world((0.008, 0.012, 0.026, 1.0), 0.85)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["gold"])
    cyan_rgb, cyan_rgba = ACCENT_HEX_RGBA["cyan"]
    em_mat = _make_pivot_emissive_mat("A05_Laser", f_count, pivot_f, cyan_rgba, acc_rgba, 6.2, 9.2)
    _reflective_floor("A05_VaultFloor", 0.0)

    # Riel central iluminado
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 5.5, 0.06))
    track = bpy.context.active_object
    track.scale = (1.15, 16.0, 0.12)
    cm.assign_mat(track, cm.make_pbr_mat("A05_Track", (0.08, 0.10, 0.14, 1.0), metallic=0.86, roughness=0.25))
    for rx in (-0.62, 0.62):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, 5.5, 0.13))
        rl = bpy.context.active_object
        rl.scale = (0.04, 16.0, 0.03)
        cm.assign_mat(rl, em_mat)

    # 3 arcos láser de inspección con banners 2K sincronizados
    gates = cfg.get("gate_labels") or [
        ("01", "NOVEDAD", "INVENCIÓN ORIGINAL", (56, 189, 248)),
        ("02", "NO OBVIO", "SALTO CREATIVO", (167, 139, 250)),
        ("03", "FABRICABLE", "IMPACTO INDUSTRIAL", (250, 204, 21)),
    ]
    arch_mat = cm.make_pbr_mat("A05_ArchMetal", (0.14, 0.17, 0.24, 1.0), metallic=0.90, roughness=0.22, coat=0.50)
    for gi, (num, lbl, sub, col_rgb) in enumerate(gates[:3]):
        gy = 2.2 + gi * 3.0
        col_rgba = (col_rgb[0] / 255.0, col_rgb[1] / 255.0, col_rgb[2] / 255.0, 1.0)
        g_em = cm.make_pbr_mat(f"A05_GateEm_{gi}", col_rgba, emission=col_rgba, emission_strength=6.8)
        for sx in (-1.75, 1.75):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, gy, 1.75))
            pil = bpy.context.active_object
            pil.scale = (0.22, 0.28, 3.5)
            cm.assign_mat(pil, arch_mat)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * 0.92, gy, 1.75))
            lp = bpy.context.active_object
            lp.scale = (0.04, 0.08, 3.3)
            cm.assign_mat(lp, g_em)
        gtex = _make_gate_banner_texture(f"{cfg['key']}_g{gi}", num, lbl, sub, col_rgb)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, gy - 0.12, 3.45), rotation=(math.pi / 2, 0.0, 0.0))
        bn = bpy.context.active_object
        bn.scale = (3.4, 0.85, 1.0)
        cm.assign_mat(bn, _make_screen_mat(f"A05_Banner_{gi}", gtex, 3.1))

    # Prototipo hero (microchip / dron / bóveda cristalina) avanzando por los 3 filtros
    proto = bpy.data.objects.new("A05_Prototype", None)
    bpy.context.collection.objects.link(proto)
    gold_mat = cm.make_pbr_mat("A05_ProtoGold", (0.96, 0.78, 0.26, 1.0), metallic=0.95, roughness=0.16, coat=0.65)
    dark_mat = cm.make_pbr_mat("A05_ProtoDark", (0.05, 0.07, 0.11, 1.0), metallic=0.82, roughness=0.20, coat=0.75)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    chip = bpy.context.active_object
    chip.scale = (1.10, 1.10, 0.20)
    chip.parent = proto
    cm.assign_mat(chip, dark_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.38, depth=0.26, location=(0.0, 0.0, 0.06))
    core = bpy.context.active_object
    core.parent = proto
    cm.assign_mat(core, gold_mat)
    # 4 rotores/esquinas luminosas
    for sx in (-0.64, 0.64):
        for sy in (-0.64, 0.64):
            bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=10, major_radius=0.24, minor_radius=0.025, location=(sx, sy, 0.04))
            rt = bpy.context.active_object
            rt.parent = proto
            cm.smooth(rt)
            cm.assign_mat(rt, em_mat)
    # Cúpula de cristal protectora (propiedad intelectual) que aparece en pivot_f
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1.05, location=(0.0, 0.0, 0.12))
    dome = bpy.context.active_object
    dome.parent = proto
    cm.smooth(dome)
    cm.assign_mat(dome, cm.make_pbr_mat("A05_CrystalVault", (0.94, 0.98, 1.0, 1.0), metallic=0.0, roughness=0.05, transmission=0.88, ior=1.48, coat=0.9))
    cm.kf_scale(dome, 1, (0.01, 0.01, 0.01))
    cm.kf_scale(dome, max(2, pivot_f - 8), (0.01, 0.01, 0.01))
    cm.kf_scale(dome, min(f_count, pivot_f + 16), (1.0, 1.0, 1.0))

    cm.kf_loc(proto, 1, (0.0, 1.4, 1.15))
    cm.kf_loc(proto, pivot_f, (0.0, 5.2, 1.45))
    cm.kf_loc(proto, f_count, (0.0, 8.2, 1.55))
    cm.kf_rot(proto, 1, (math.radians(12), 0.0, math.radians(-20)))
    cm.kf_rot(proto, f_count, (math.radians(8), 0.0, math.radians(42)))
    cm.set_bezier_ease(proto, "BEZIER", "EASE_IN_OUT")

    _add_volumetric_fog(f_count, pivot_f, (0.14, 0.36, 0.72, 1.0), (0.85, 0.65, 0.22, 1.0), 0.014, 0.018)
    _add_floating_particles(f_count, em_mat, 36, seed=505 + cfg["seed"])
    _add_shift_light("A05_Key", (-2.6, 0.5, 4.2), (0.0, 5.2, 1.4), f_count, pivot_f, cyan_rgba[:3], acc_rgba[:3], 520, 740)
    _add_shift_light("A05_Back", (2.6, 10.5, 4.4), (0.0, 5.2, 1.4), f_count, pivot_f, (0.64, 0.44, 1.0), (1.0, 0.80, 0.28), 640, 920)
    _cam_dolly(f_count, pivot_f, is_wide, (0.35, -3.2, 1.85), (-0.25, 0.8, 2.05), (0.12, 3.8, 2.15), (0.0, 2.2, 1.55), (0.0, 8.2, 1.95))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 6: 06_global_network
# ─────────────────────────────────────────────────────────────────────────────
def _build_06_global_network(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    cm.setup_world_night(bg_strength=0.34, refl_strength=0.40)
    cm.add_starfield_sky(120, y_min=18.0, y_max=34.0, z_min=-2.0, z_max=14.0)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["cyan"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    arc_mat = _make_pivot_emissive_mat("A06_ArcEm", f_count, pivot_f, acc_rgba, gold_rgba, 5.8, 9.2)

    globe_root = bpy.data.objects.new("A06_GlobeRoot", None)
    bpy.context.collection.objects.link(globe_root)
    globe_root.location = (0.0, 5.0, 1.95)

    # Globo PBR oscuro con continentes procedurales brillantes
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.55, location=(0.0, 0.0, 0.0))
    gl = bpy.context.active_object
    gl.parent = globe_root
    cm.smooth(gl)
    gmat = cm.make_pbr_mat("A06_Earth", (0.02, 0.08, 0.22, 1.0), metallic=0.25, roughness=0.28, coat=0.72)
    nt = gmat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 7.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.012, 0.045, 0.14, 1.0)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.12, 0.42, 0.56, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    cm.assign_mat(gl, gmat)

    # 3 anillos de fibra óptica globales + nodos de ciudades
    for ri, (rx, ry, rad) in enumerate(((72, 18, 1.88), (58, -32, 2.08), (82, 42, 2.28))):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=72, minor_segments=10, major_radius=rad, minor_radius=0.016,
            location=(0.0, 0.0, 0.0), rotation=(math.radians(rx), math.radians(ry), 0.0),
        )
        rg = bpy.context.active_object
        rg.parent = globe_root
        cm.smooth(rg)
        cm.assign_mat(rg, arc_mat)
        cm.kf_rot(rg, 1, tuple(rg.rotation_euler))
        cm.kf_rot(rg, f_count, (rg.rotation_euler[0], rg.rotation_euler[1], math.radians(120 * (-1) ** ri)))
    cm.kf_rot(globe_root, 1, (0.0, 0.0, math.radians(-20)))
    cm.kf_rot(globe_root, f_count, (0.0, 0.0, math.radians(48)))

    # 3 portales / tarjetas 2K en perspectiva alrededor del globo
    gates = cfg.get("gate_labels") or [
        ("01", "DOCS & API", "PRIMERA MANO", (56, 189, 248)),
        ("02", "OPEN SOURCE", "CÓDIGO GLOBAL", (52, 211, 153)),
        ("03", "PAPERS", "CIENCIA ORIGINAL", (250, 204, 21)),
    ]
    portal_locs = [
        (-2.25 if is_wide else -1.42, 2.2, 2.75, math.radians(24)),
        (2.25 if is_wide else 1.42, 3.4, 2.20, math.radians(-24)),
        (0.0, 6.8, 3.75 if not is_wide else 3.35, 0.0),
    ]
    for gi, ((num, lbl, sub, col_rgb), (px, py, pz, yaw)) in enumerate(zip(gates[:3], portal_locs)):
        gtex = _make_gate_banner_texture(f"{cfg['key']}_p{gi}", num, lbl, sub, col_rgb)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(px, py, pz), rotation=(math.pi / 2, 0.0, yaw))
        pl = bpy.context.active_object
        pl.scale = (2.35, 0.62, 1.0)
        cm.assign_mat(pl, _make_screen_mat(f"A06_Port_{gi}", gtex, 3.0))

    _add_volumetric_fog(f_count, pivot_f, (0.10, 0.34, 0.68, 1.0), (0.18, 0.56, 0.52, 1.0), 0.012, 0.016)
    _add_floating_particles(f_count, arc_mat, 42, seed=606 + cfg["seed"])
    _add_shift_light("A06_Key", (-3.8, 0.8, 4.0), (0.0, 5.0, 1.95), f_count, pivot_f, acc_rgba[:3], gold_rgba[:3], 620, 820)
    _add_shift_light("A06_Rim", (3.8, 7.6, 3.4), (0.0, 5.0, 1.95), f_count, pivot_f, (0.20, 0.84, 0.66), (0.35, 0.78, 1.0), 500, 680)
    _cam_dolly(f_count, pivot_f, is_wide, (0.52, -3.2, 2.05), (-0.28, -0.8, 2.15), (0.0, 0.65, 2.30), (0.0, 5.0, 1.95), (0.0, 5.0, 2.15))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 7: 07_ocean_earth_epic
# ─────────────────────────────────────────────────────────────────────────────
def _build_07_ocean_earth_epic(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    # Sky HDRI twilight_clouds.hdr + océano dinámico + nubes volumétricas + brújula/monolito vivo
    world = bpy.data.worlds.new("A07_OceanEpicWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.32
    hp = cm.ASSETS_DIR / "hdris" / "twilight_clouds.hdr"
    if hp.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hp), check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.12, 0.22, 0.38, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("A07_Sun", type="SUN")
    sun_d.energy = 5.4
    sun_d.color = (1.0, 0.76, 0.44)
    sun_d.angle = math.radians(2.2)
    sun = bpy.data.objects.new("A07_Sun", sun_d)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(74.0), math.radians(10.0), math.radians(146.0))
    cm.add_light("A07_SkyFill", "AREA", (-6.0, -4.0, 11.0), 420, (0.58, 0.80, 1.0), size=10.0, target=(0.0, 4.5, 1.2), glossy=False)

    r061._build_real_ocean(f_count)
    r061._build_volumetric_clouds(f_count)

    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["gold"])
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    em_mat = _make_pivot_emissive_mat("A07_GlyphEm", f_count, pivot_f, acc_rgba, gold_rgba, 5.2, 9.5)

    # Brújula de cristal y latón + 10 glifos orbitales elevados sobre el océano
    hero = bpy.data.objects.new("A07_CompassHero", None)
    bpy.context.collection.objects.link(hero)
    hero.location = (0.0, 4.6, 2.35)
    try:
        cm.load_blend_collection(cm.HERO_BLEND, "Prop_Compass", parent=hero, loc=(0.0, 0.0, -0.22), scale=1.55)
    except Exception:
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=16, major_radius=0.95, minor_radius=0.09, location=(0, 0, 0))
        t0 = bpy.context.active_object
        t0.parent = hero
        cm.assign_mat(t0, cm.make_pbr_mat("A07_Brass", (0.96, 0.78, 0.26, 1.0), metallic=0.94, roughness=0.18))

    # 10 nodos/glifos luminosos orbitando alrededor (principios vivos)
    orbit = bpy.data.objects.new("A07_TenPrinciples", None)
    bpy.context.collection.objects.link(orbit)
    orbit.parent = hero
    for i in range(10):
        a = (i / 10.0) * math.pi * 2.0
        bpy.ops.mesh.primitive_octahedron_add(radius=0.11, location=(math.cos(a) * 1.85, math.sin(a) * 1.85, math.sin(a * 2.0) * 0.24)) if hasattr(bpy.ops.mesh, "primitive_octahedron_add") else bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.11, location=(math.cos(a) * 1.85, math.sin(a) * 1.85, math.sin(a * 2.0) * 0.24))
        gl = bpy.context.active_object
        gl.parent = orbit
        cm.assign_mat(gl, em_mat)
    cm.kf_rot(orbit, 1, (math.radians(64), 0.0, 0.0))
    cm.kf_rot(orbit, f_count, (math.radians(52), math.radians(16), math.radians(165)))
    cm.kf_loc(hero, 1, (0.0, 4.6, 2.15))
    cm.kf_loc(hero, pivot_f, (0.0, 4.6, 2.55))
    cm.kf_loc(hero, f_count, (0.0, 4.6, 2.38))
    cm.set_bezier_ease(hero, "BEZIER", "EASE_IN_OUT")

    _add_floating_particles(f_count, em_mat, 38, seed=707 + cfg["seed"], spread=(4.5, 4.5, 3.0), center=(0.0, 4.6, 2.4))
    _cam_dolly(f_count, pivot_f, is_wide, (-1.8, -3.4, 1.55), (0.15, -0.9, 2.35), (0.95, 0.35, 3.15), (0.0, 4.6, 2.10), (0.0, 4.6, 2.45))


# ─────────────────────────────────────────────────────────────────────────────
# ARQUETIPO 8: 08_bio_nanolab
# ─────────────────────────────────────────────────────────────────────────────
def _build_08_bio_nanolab(cfg: dict, f_count: int, pivot_f: int, is_wide: bool):
    _setup_dark_world((0.006, 0.022, 0.024, 1.0), 0.85)
    acc_rgb, acc_rgba = ACCENT_HEX_RGBA.get(cfg["accent"], ACCENT_HEX_RGBA["emerald"])
    cyan_rgb, cyan_rgba = ACCENT_HEX_RGBA["cyan"]
    gold_rgb, gold_rgba = ACCENT_HEX_RGBA["gold"]
    em1 = _make_pivot_emissive_mat("A08_DNA1", f_count, pivot_f, acc_rgba, gold_rgba, 5.2, 8.2)
    em2 = _make_pivot_emissive_mat("A08_DNA2", f_count, pivot_f, cyan_rgba, acc_rgba, 5.2, 8.2)

    dna_root = bpy.data.objects.new("A08_DNARoot", None)
    bpy.context.collection.objects.link(dna_root)
    dna_root.location = (0.0, 4.4, 2.0)

    # Doble hélice 3D PBR
    rung_mat = cm.make_pbr_mat("A08_Rung", (0.78, 0.86, 0.94, 1.0), metallic=0.65, roughness=0.22, coat=0.7)
    for i in range(20):
        z = -2.4 + i * 0.25
        a = i * 0.44
        r = 0.72
        p1 = (math.cos(a) * r, math.sin(a) * r, z)
        p2 = (-math.cos(a) * r, -math.sin(a) * r, z)
        for pt, m in ((p1, em1), (p2, em2)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.115, location=pt)
            sp = bpy.context.active_object
            sp.parent = dna_root
            cm.smooth(sp)
            cm.assign_mat(sp, m)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.036, depth=r * 1.92, location=(0.0, 0.0, z), rotation=(0.0, math.pi / 2, a))
        rg = bpy.context.active_object
        rg.parent = dna_root
        cm.smooth(rg)
        cm.assign_mat(rg, rung_mat)
    cm.kf_rot(dna_root, 1, (math.radians(10), math.radians(-12), 0.0))
    cm.kf_rot(dna_root, f_count, (math.radians(10), math.radians(-12), math.radians(180)))

    # Células translúcidas en bokeh de fondo
    cell_mat = cm.make_pbr_mat("A08_Cell", (0.20, 0.85, 0.68, 1.0), roughness=0.14, transmission=0.82, ior=1.38, coat=0.8)
    rng = random.Random(808 + cfg["seed"])
    for _ in range(12):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=24, ring_count=16, radius=rng.uniform(0.24, 0.56),
            location=(rng.uniform(-3.4, 3.4), rng.uniform(5.2, 9.2), rng.uniform(0.4, 4.0)),
        )
        c = bpy.context.active_object
        cm.smooth(c)
        cm.assign_mat(c, cell_mat)

    p_tex = _make_2k_panel_texture(
        f"{cfg['key']}_bio", cfg["kicker"], cfg["screen_title"], cfg["screen_bullets"], acc_rgb, gold_rgb, "BIO · NANO"
    )
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(2.45 if is_wide else 1.38, 6.2, 2.75), rotation=(math.pi / 2, 0.0, math.radians(-20)))
    scr = bpy.context.active_object
    scr.scale = (2.15, 1.28, 1.0)
    cm.assign_mat(scr, _make_screen_mat("A08_BioHUD", p_tex, 2.4))

    _add_volumetric_fog(f_count, pivot_f, (0.08, 0.44, 0.42, 1.0), (0.14, 0.58, 0.36, 1.0), 0.016, 0.020)
    _add_floating_particles(f_count, em1, 44, seed=808 + cfg["seed"])
    _add_shift_light("A08_Key", (-3.2, 1.0, 3.6), (0.0, 4.4, 2.0), f_count, pivot_f, acc_rgba[:3], gold_rgba[:3], 560, 740)
    _add_shift_light("A08_Rim", (3.2, 6.4, 3.2), (0.0, 4.4, 2.0), f_count, pivot_f, cyan_rgba[:3], acc_rgba[:3], 480, 640)
    _cam_dolly(f_count, pivot_f, is_wide, (-0.45, -2.2, 1.75), (0.28, 0.15, 2.05), (-0.18, 0.85, 2.35), (0.0, 4.4, 2.0), (0.0, 4.4, 2.05))


BUILDERS = {
    "01_data_ai_corridor": _build_01_data_ai_corridor,
    "02_deep_cosmos": _build_02_deep_cosmos,
    "03_quantum_atom_lab": _build_03_quantum_atom_lab,
    "04_warm_study_desk": _build_04_warm_study_desk,
    "05_prototype_vault": _build_05_prototype_vault,
    "06_global_network": _build_06_global_network,
    "07_ocean_earth_epic": _build_07_ocean_earth_epic,
    "08_bio_nanolab": _build_08_bio_nanolab,
}


def _infer_archetype_from_text(mod_id: str, slot: int, title: str, script: str) -> tuple[str, str, str]:
    """Elige arquetipo, variante y acento de forma semántica (diferenciando Reel 1 vs Reel 2)."""
    text = f"{title} {script}".lower()
    ch = str(mod_id).split(".", 1)[0]

    # Reglas semánticas de alta precisión (prioriza lo específico antes de lo general)
    if any(k in text for k in ("patente", "propiedad intelectual", "invento", "novedad", "prototipo", "ingeniería", "fábrica")):
        return "05_prototype_vault", ("vault" if slot == 1 else "gates"), "gold"
    if any(k in text for k in ("inglés", "english", "documentación", "open source", "literatura científica", "idioma")):
        return ("04_warm_study_desk", "os", "cyan") if slot == 1 else ("06_global_network", "portals", "emerald")
    if any(k in text for k in ("adn", "célula", "celular", "biología", "genética", "genoma", "bacteria", "nanobio", "proteína", "fotosíntesis", "microbio", "organismo")):
        return "08_bio_nanolab", ("dna" if slot == 1 else "cells"), "emerald"
    if any(k in text for k in ("agujero negro", "cuásar", "acreción", "horizonte de eventos")):
        return "02_deep_cosmos", "blackhole", "amber"
    if any(k in text for k in ("telaraña", "galaxias", "materia oscura", "zeldóvich")):
        return "02_deep_cosmos", "cosmic_web", "cosmic"
    if any(k in text for k in ("niebla opaca", "380,000", "eco del big bang", "fondo cósmico", "microondas")):
        return "02_deep_cosmos", "cmb_fog", "amber"
    if any(k in text for k in ("antimateria", "protón", "quark", "átomo", "cuántic", "electrón", "fotón", "dirac", "fusión nuclear", "partícula", "semiconductor")):
        return "03_quantum_atom_lab", ("orbitals" if slot == 1 else "collider"), "cyan"
    if any(k in text for k in ("algoritmo", "inteligencia artificial", "sesgo", "neosys", "desinformación", "código", "software", "programación", "computadora")):
        return ("01_data_ai_corridor", "alert" if slot == 1 else "clarity", "violet" if "neosys" in text else "cyan")
    if any(k in text for k in ("océano", "brújula", "clima", "decálogo", "mandamientos", "ecolog", "agua líquida", "atmósfera")):
        return "07_ocean_earth_epic", ("compass" if slot == 1 else "dawn"), "gold"
    if any(k in text for k in ("big bang", "estrellas", "cosmos", "universo", "planeta", "polvo de estrellas", "supernova", "nebulosa", "órbita")):
        return ("02_deep_cosmos", "expansion" if slot == 1 else "star_forge", "gold" if slot == 2 else "cosmic")
    if any(k in text for k in ("país", "economía", "global", "internet", "comunicación", "satélite")):
        return "06_global_network", ("arcs" if slot == 1 else "portals"), "cyan"

    # Fallbacks variados por capítulo y slot (nunca repite mismo look en slot 1 y 2)
    ch_map = {
        "0": (("07_ocean_earth_epic", "compass", "gold"), ("04_warm_study_desk", "os", "cyan")),
        "1": (("02_deep_cosmos", "expansion", "cosmic"), ("03_quantum_atom_lab", "orbitals", "gold")),
        "2": (("03_quantum_atom_lab", "orbitals", "emerald"), ("04_warm_study_desk", "lab", "cyan")),
        "3": (("08_bio_nanolab", "dna", "emerald"), ("07_ocean_earth_epic", "dawn", "gold")),
        "4": (("03_quantum_atom_lab", "collider", "amber"), ("05_prototype_vault", "gates", "gold")),
        "5": (("01_data_ai_corridor", "clarity", "cyan"), ("04_warm_study_desk", "os", "violet")),
        "6": (("06_global_network", "arcs", "gold"), ("05_prototype_vault", "vault", "emerald")),
    }
    pair = ch_map.get(ch, ch_map["0"])
    return pair[0 if int(slot) % 2 == 1 else 1]


def resolve_archetype_config(mod_id: str, slot: int = 1, mode: str = "reel", spec: dict | None = None) -> dict:
    """Construye la configuración completa del arquetipo 3D desde guías + spec del reel/YouTube."""
    spec = dict(spec or {})
    title = str(spec.get("title") or f"Módulo {mod_id}").strip()
    script = str(spec.get("script") or "").strip()
    key_points = [str(k).strip() for k in (spec.get("key_points") or []) if str(k).strip()]

    guide_mod = {}
    guide_slot = {}
    if GUIDES_JSON.exists():
        try:
            raw = json.loads(GUIDES_JSON.read_text(encoding="utf-8"))
            guide_mod = (raw.get("modules") or {}).get(str(mod_id)) or {}
            guide_slot = guide_mod.get(f"reel{slot}" if mode == "reel" else "youtube_intro_3d") or {}
        except Exception:
            pass

    arch = str(spec.get("archetype") or guide_slot.get("archetype") or "").strip()
    variant = str(spec.get("variant") or guide_slot.get("variant") or "").strip()
    accent = str(spec.get("accent") or guide_slot.get("accent") or "").strip()
    if arch not in BUILDERS:
        inf_arch, inf_var, inf_acc = _infer_archetype_from_text(mod_id, slot, title or str(guide_mod.get("title") or ""), script)
        arch = inf_arch
        variant = variant or inf_var
        accent = accent or inf_acc
    if accent not in ACCENT_HEX_RGBA:
        accent = "cyan"

    cards = guide_slot.get("act2_cards") if isinstance(guide_slot.get("act2_cards"), list) else []
    bullets = [str(c.get("label") or "").strip() for c in cards if isinstance(c, dict) and "youtube" not in str(c.get("label", "")).lower()]
    if not bullets:
        bullets = key_points[:3]
    if not bullets:
        bullets = ["Observación con método", "Evidencia verificable", "Aplicación real STEM"]

    gate_labels = spec.get("gate_labels") or guide_slot.get("gate_labels")
    seed_int = int(hashlib.md5(f"{mod_id}:{slot}:{mode}".encode("utf-8")).hexdigest()[:6], 16)

    return {
        "key": f"{mod_id}_{'yt' if mode == 'youtube' else f'r{slot}'}",
        "module_id": str(mod_id),
        "slot": int(slot),
        "mode": mode,
        "archetype": arch,
        "variant": variant or "default",
        "accent": accent,
        "pivot_u": max(0.25, min(0.78, float(spec.get("pivot_u") or 0.48))),
        "kicker": f"MÓDULO {mod_id}",
        "kicker2": "CLAVE STEM",
        "badge": "CLASE 16:9" if mode == "youtube" else f"REEL {mod_id}",
        "screen_title": str(spec.get("screen_title") or guide_slot.get("screen_title") or title or guide_mod.get("title") or "JóvenesSTEM")[:48],
        "screen_title2": str(spec.get("screen_title2") or guide_slot.get("screen_title2") or (bullets[0] if bullets else title))[:48],
        "screen_bullets": list(spec.get("screen_bullets") or guide_slot.get("screen_bullets") or bullets[:3]),
        "screen_bullets2": list(spec.get("screen_bullets2") or guide_slot.get("screen_bullets2") or (bullets[1:4] or bullets[:3])),
        "gate_labels": gate_labels,
        "seed": seed_int % 997,
    }


def render_archetype_scene(
    mod_id: str,
    slot: int,
    mode: str,
    spec: dict,
    out_path: str,
    fps: int = 30,
    samples: int = 24,
    res_scale: int = 100,
    test_frame: int = -1,
):
    """Construye y renderiza cualquiera de los 8 Arquetipos Cinematográficos en 9:16 o 16:9."""
    is_wide = (mode == "youtube") or int(spec.get("width", 1080)) > int(spec.get("height", 1920))
    width = int(spec.get("width", 1920 if is_wide else 1080))
    height = int(spec.get("height", 1080 if is_wide else 1920))
    f_count = max(18, int(spec.get("frame_count", 360 if is_wide else 480)))

    cfg = resolve_archetype_config(mod_id, slot=slot, mode=mode, spec=spec)
    pivot_f = max(12, min(f_count - 12, int(round(f_count * cfg["pivot_u"]))))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count

    if is_wide:
        cm.configure_render(
            scene, fps=fps, samples=samples, res_scale=res_scale,
            out_path=out_path, test_frame=test_frame, motion_blur=True, width=width, height=height,
        )
        if hasattr(scene, "eevee"):
            ee = scene.eevee
            for attr, val in (("taa_render_samples", max(8, samples)), ("use_raytracing", True), ("use_shadows", True), ("volumetric_samples", 48)):
                if hasattr(ee, attr):
                    try:
                        setattr(ee, attr, val)
                    except Exception:
                        pass
    else:
        r061._configure_cinema_eevee(
            scene, fps=fps, samples=samples, res_scale=res_scale, out_path=out_path, test_frame=test_frame,
        )

    builder = BUILDERS[cfg["archetype"]]
    print(
        f"==> CinemaArchetype3D [{cfg['archetype']}:{cfg['variant']}] "
        f"mod={mod_id} slot={slot} mode={mode} {width}x{height} pivot={pivot_f}/{f_count} ({cfg['pivot_u']:.2f})",
        flush=True,
    )
    builder(cfg, f_count, pivot_f, is_wide)
    cm.finish_render(scene, test_frame, out_path)
    return cfg
