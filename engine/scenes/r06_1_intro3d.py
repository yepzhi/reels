#!/usr/bin/env python3
"""
engine/scenes/r06_1_intro3d.py — Revamp cinematográfico fotorrealista para `0.6_reel1` (Blender 5.0.1).

Sincronizado con el guion exacto de 0.6_reel1.vtt:
  --part 1 (0.00 -> 8.85 s):
      "En la escuela tradicional es fácil caer en una trampa: creer que la ciencia
       solo sirve para llenar pizarrones o encerrarse en laboratorios lejanos."
      → Salón de clases arquitectónico con muro de yeso PBR, ventana alta con rayos
        de luz volumétricos (god-rays), pizarrón de pizarra real 2K lleno de fórmulas
        y diagramas de tiza, escritorio de roble con matraz Erlenmeyer y vaso de
        precipitados en vidrio borosilicato, gradilla con 4 tubos de ensayo con
        reactivos, libro abierto, lápiz hexagonal y motas de polvo flotando.

  --part 2 (8.54 -> 17.90 s):
      "Sin embargo, afuera hay crisis reales que piden acción lógica: el calentamiento
       atmosférico, la falta de agua limpia y la energía sostenible."
      → Exterior dramático al atardecer con cielo HDRI `twilight_clouds.hdr`,
        5 bancos de nubes volumétricas 3D reales con dispersión dorada, océano de
        alta resolución (`Ocean Modifier` res 16 + espuma real + micro-ondas PBR),
        cordillera costera esculpida (`64×64` + `SUBSURF`), 3 aerogeneradores de
        alta precisión con aspas perfiladas en rotación continua (Motion Blur) y
        arreglo de 6 paneles solares monocristalinos reflejando el sol.
"""
import argparse
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm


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
    p.add_argument("--part", choices=["1", "2"], default="1")
    return p.parse_args(argv)


def _configure_cinema_eevee(scene, fps: int, samples: int, res_scale: int,
                            out_path: str, test_frame: int):
    cm.configure_render(
        scene,
        fps=fps,
        samples=samples,
        res_scale=res_scale,
        out_path=out_path,
        test_frame=test_frame,
        motion_blur=True,
        width=1080,
        height=1920,
    )
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (
            ("taa_render_samples", max(8, samples)),
            ("use_raytracing", True),
            ("use_shadows", True),
            ("use_volumetric_shadows", True),
            ("volumetric_tile_size", "2"),
            ("volumetric_samples", 48),
            ("volumetric_end", 90.0),
        ):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = 0.18

    # Glare cinematográfico sutil (protegido contra cambios de API en Blender 5.0)
    try:
        scene.use_nodes = True
        nt = getattr(scene, "node_tree", None)
        if nt is not None:
            nt.nodes.clear()
            rl = nt.nodes.new("CompositorNodeRLayers")
            glare = nt.nodes.new("CompositorNodeGlare")
            for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "MEDIUM"),
                              ("threshold", 1.35), ("mix", -0.65), ("size", 6)):
                if hasattr(glare, attr):
                    try:
                        setattr(glare, attr, val)
                    except Exception:
                        pass
            comp = nt.nodes.new("CompositorNodeComposite")
            nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
            nt.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception:
        pass


def _load_font(size: int):
    from PIL import ImageFont
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _generate_chalkboard_tex(out_png: Path) -> Path:
    """Genera textura 2K de pizarrón de pizarra verde oscura con polvo y fórmulas reales."""
    from PIL import Image, ImageDraw, ImageFilter

    out_png.parent.mkdir(parents=True, exist_ok=True)
    W, H = 2048, 1024
    img = Image.new("RGB", (W, H), (22, 42, 36))
    rng = random.Random(601)

    # Manchas sutiles de polvo de gis y pasadas de borrador
    dust = Image.new("L", (W, H), 0)
    dd = ImageDraw.Draw(dust)
    for _ in range(180):
        x0 = rng.randint(-120, W)
        y0 = rng.randint(0, H)
        rw = rng.randint(140, 480)
        rh = rng.randint(36, 130)
        val = rng.randint(10, 34)
        dd.ellipse((x0, y0, x0 + rw, y0 + rh), fill=val)
    for _ in range(42):
        y = rng.randint(80, H - 80)
        dd.line((rng.randint(0, 300), y, rng.randint(W - 300, W), y + rng.randint(-30, 30)),
                fill=rng.randint(12, 26), width=rng.randint(18, 48))
    dust = dust.filter(ImageFilter.GaussianBlur(radius=34))
    chalk_layer = Image.new("RGB", (W, H), (204, 214, 206))
    img = Image.composite(chalk_layer, img, dust.point(lambda v: min(105, v)))

    draw = ImageDraw.Draw(img)
    f_title = _load_font(66)
    f_eq = _load_font(54)
    f_sm = _load_font(36)
    chalk = (228, 234, 226)
    chalk_dim = (176, 192, 182)
    chalk_gold = (242, 220, 148)
    chalk_cyan = (156, 218, 236)

    # Título superior y subrayado manual
    draw.text((110, 74), "Física & Química — Unidad 0.6", fill=chalk_gold, font=f_title)
    draw.line((108, 158, 1080, 154), fill=chalk_gold, width=5)

    # Columna izquierda: ecuaciones clásicas
    eqs = [
        (115, 225, "F = m · a", chalk),
        (115, 345, "E = m · c²", chalk),
        (115, 465, "P · V = n · R · T", chalk_cyan),
        (115, 585, "ΔG = ΔH - T · ΔS", chalk),
        (115, 705, "v = λ · f      pH = -log[H⁺]", chalk_dim),
        (115, 835, "CO₂ + H₂O  →  C₆H₁₂O₆ + O₂", chalk_gold),
    ]
    for x, y, txt, col in eqs:
        draw.text((x, y), txt, fill=col, font=f_eq)

    # Divisor vertical tenue
    draw.line((1095, 195, 1098, 910), fill=(110, 134, 124), width=3)

    # Columna derecha arriba: integral + ejes con onda senoidal
    draw.text((1165, 195), "∫ f(x) dx = F(b) - F(a)", fill=chalk, font=f_eq)
    ax_x0, ax_y0, ax_x1, ax_y1 = 1170, 520, 1900, 320
    draw.line((ax_x0, ax_y0, ax_x1, ax_y0), fill=chalk_dim, width=4)
    draw.line((ax_x0 + 30, ax_y0 + 75, ax_x0 + 30, ax_y1), fill=chalk_dim, width=4)
    pts = []
    for i in range(110):
        u = i / 109.0
        px = ax_x0 + 30 + u * 680
        py = ax_y0 - math.sin(u * math.pi * 3.2) * 78
        pts.append((px, py))
    draw.line(pts, fill=chalk_cyan, width=6)
    draw.text((1840, 535), "t (s)", fill=chalk_dim, font=f_sm)
    draw.text((1160, 290), "y", fill=chalk_dim, font=f_sm)

    # Columna derecha abajo: anillo de benceno + orbital atómico
    cx, cy, rad = 1350, 790, 92
    hex_pts = [(cx + math.cos(math.radians(60 * k - 30)) * rad,
                cy + math.sin(math.radians(60 * k - 30)) * rad) for k in range(7)]
    draw.line(hex_pts, fill=chalk, width=6)
    draw.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), outline=chalk_gold, width=4)
    draw.text((1268, 900), "C₆H₆", fill=chalk_dim, font=f_sm)

    # Orbitales atómicos
    acx, acy = 1715, 780
    draw.ellipse((acx - 14, acy - 14, acx + 14, acy + 14), fill=chalk_gold)
    for rx, ry in [(115, 42), (44, 112), (96, 96)]:
        draw.ellipse((acx - rx, acy - ry, acx + rx, acy + ry), outline=chalk_cyan, width=3)
    draw.text((1635, 900), "Átomo (Bohr)", fill=chalk_dim, font=f_sm)

    # Micro textura de grano sutil
    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    img.save(str(out_png), quality=95)
    return out_png


def _add_bevel(obj, width=0.015, segments=3):
    mod = obj.modifiers.new("Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    cm.smooth(obj)
    return mod


def _lathe_object(name: str, profile_rz: list[tuple[float, float]], segs: int = 48,
                  location=(0, 0, 0), mat=None, solidify: float = 0.0, subsurf: int = 1):
    """Crea un sólido de revolución suave a partir de pares (radio, altura)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    # Tapa base
    if profile_rz[0][0] > 0.001:
        bm.faces.new(list(reversed(rings[0])))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    if solidify > 0.0:
        sol = obj.modifiers.new("Solidify", type="SOLIDIFY")
        sol.thickness = solidify
        sol.offset = -1.0
    if subsurf > 0:
        sub = obj.modifiers.new("Subsurf", type="SUBSURF")
        sub.levels = subsurf
        sub.render_levels = subsurf
    cm.smooth(obj)
    if mat is not None:
        cm.assign_mat(obj, mat)
    return obj


def _make_chalkboard_mat(tex_path: Path):
    mat = bpy.data.materials.new("R06_ChalkboardSlate")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    t_chalk = nt.nodes.new("ShaderNodeTexImage")
    t_chalk.image = bpy.data.images.load(str(tex_path), check_existing=True)
    nt.links.new(tc.outputs["UV"], t_chalk.inputs["Vector"])

    slate_p = cm.TEX_DIR / "slate_diff.jpg"
    if slate_p.exists():
        t_slate = nt.nodes.new("ShaderNodeTexImage")
        t_slate.image = bpy.data.images.load(str(slate_p), check_existing=True)
        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.data_type = "RGBA"
        mix_col.blend_type = "MULTIPLY"
        mix_col.inputs["Factor"].default_value = 0.28
        nt.links.new(t_chalk.outputs["Color"], mix_col.inputs["A"])
        nt.links.new(t_slate.outputs["Color"], mix_col.inputs["B"])
        nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t_chalk.outputs["Color"], bsdf.inputs["Base Color"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 26.0
    noise.inputs["Detail"].default_value = 8.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.2
    mr.inputs["From Max"].default_value = 0.8
    mr.inputs["To Min"].default_value = 0.68
    mr.inputs["To Max"].default_value = 0.90
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_plaster_wall_mat():
    mat = cm.make_pbr_mat("R06_ClassroomPlaster", (0.20, 0.24, 0.28, 1.0), roughness=0.86)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    diff = cm.TEX_DIR / "plaster_wall_diff.jpg"
    nor = cm.TEX_DIR / "plaster_wall_nor.jpg"
    if diff.exists():
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(str(diff), check_existing=True)
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.62
        hsv.inputs["Value"].default_value = 0.34
        nt.links.new(td.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    if nor.exists():
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(nor), check_existing=True)
        tn.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.65
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_glass_mat(name="R06_BorosilicateGlass"):
    return cm.make_pbr_mat(
        name,
        color=(0.94, 0.98, 1.0, 1.0),
        metallic=0.0,
        roughness=0.03,
        transmission=0.95,
        ior=1.48,
        coat=0.45,
        alpha=0.28,
    )


def _make_reagent_mat(name: str, color: tuple[float, float, float, float], emit: float = 0.14):
    return cm.make_pbr_mat(
        name,
        color=color,
        roughness=0.06,
        transmission=0.72,
        ior=1.36,
        emission=color,
        emission_strength=emit,
        alpha=0.82,
    )


def _build_part1_classroom(f_count: int, out_dir: Path):
    """Salón de clases tradicional + pizarrón real + mesa de laboratorio + god-rays volumétricos."""
    # Mundo interior tenue con studio_gold.hdr atenuado para reflejos en el vidrio
    world = bpy.data.worlds.new("ClassroomWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.20
    if cm.HDRI_STUDIO.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(cm.HDRI_STUDIO), check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.04, 0.06, 0.10, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Volumen delimitado para rayos de luz (god-rays) desde la ventana
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.2, 0.0, 2.2))
    haze = bpy.context.active_object
    haze.name = "ClassroomVolHaze"
    haze.scale = (10.5, 11.5, 6.2)
    hmat = bpy.data.materials.new("R06_ClassroomVol")
    hmat.use_nodes = True
    hnt = hmat.node_tree
    hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = hnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.94, 0.90, 0.80, 1.0)
    pvol.inputs["Density"].default_value = 0.017
    pvol.inputs["Anisotropy"].default_value = 0.64
    hnt.links.new(pvol.outputs["Volume"], hout.inputs["Volume"])
    cm.assign_mat(haze, hmat)

    wall_mat = _make_plaster_wall_mat()
    oak_mat = cm.make_rich_oak_desk_mat("R06_OakClassroom")
    floor_mat = cm.make_pbr_mat("R06_TileFloor", (0.09, 0.10, 0.12, 1.0), roughness=0.42, coat=0.14)
    steel_mat = cm.make_pbr_mat("R06_DarkSteel", (0.08, 0.09, 0.11, 1.0), metallic=0.88, roughness=0.34)

    # Muro trasero, izquierdo, suelo y techo
    def add_box(name, loc, scale, mat, bevel=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        o = bpy.context.active_object
        o.name = name
        o.scale = scale
        cm.assign_mat(o, mat)
        if bevel > 0.0:
            _add_bevel(o, width=bevel, segments=2)
        return o

    add_box("BackWall", (0.0, 2.85, 2.35), (10.5, 0.25, 5.2), wall_mat)
    add_box("LeftWall", (-4.8, -0.5, 2.35), (0.25, 10.5, 5.2), wall_mat)
    add_box("Floor", (0.0, -0.5, -0.25), (11.0, 11.5, 0.2), floor_mat)
    add_box("Ceiling", (0.0, -0.5, 4.95), (11.0, 11.5, 0.2), wall_mat)

    # Muro derecho con ventana alta empotrada real (x = 3.25)
    wx = 3.25
    add_box("RightWall_Low", (wx, -0.5, 0.48), (0.26, 10.5, 1.46), wall_mat)
    add_box("RightWall_Top", (wx, -0.5, 4.35), (0.26, 10.5, 1.2), wall_mat)
    add_box("RightWall_Back", (wx, 2.25, 2.48), (0.26, 3.3, 2.6), wall_mat)
    add_box("RightWall_Front", (wx, -3.55, 2.48), (0.26, 3.4, 2.6), wall_mat)
    # Alféizar y parteluces de roble en la ventana
    add_box("WindowSill", (wx - 0.14, -0.62, 1.22), (0.48, 2.75, 0.08), oak_mat, bevel=0.01)
    add_box("WindowMullionV", (wx - 0.02, -0.62, 2.48), (0.10, 0.09, 2.55), oak_mat, bevel=0.008)
    for wz in (1.92, 2.72):
        add_box(f"WindowMullionH_{wz:.1f}", (wx - 0.02, -0.62, wz), (0.10, 2.62, 0.07), oak_mat, bevel=0.008)
    # Panel exterior cálido simulando luz de día fuera del salón
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(wx + 0.55, -0.62, 2.52), rotation=(0.0, -math.pi / 2, 0.0))
    win_glow = bpy.context.active_object
    win_glow.scale = (3.4, 3.2, 1.0)
    cm.assign_mat(win_glow, cm.make_pbr_mat("R06_WindowSky", (1.0, 0.90, 0.72, 1.0),
                                            emission=(1.0, 0.88, 0.68, 1.0), emission_strength=4.6))

    # Pizarrón héroe de pizarra real 2K + marco biselado de roble
    chalk_png = _generate_chalkboard_tex(out_dir / "chalkboard_06_2k.png")
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-0.15, 2.62, 2.38), rotation=(math.pi / 2, 0.0, 0.0))
    board = bpy.context.active_object
    board.name = "HeroChalkboard"
    board.scale = (4.25, 2.12, 1.0)
    cm.assign_mat(board, _make_chalkboard_mat(chalk_png))

    # Marco de roble biselado
    add_box("BoardFrame_Top", (-0.15, 2.63, 3.49), (4.48, 0.14, 0.13), oak_mat, bevel=0.014)
    add_box("BoardFrame_Bot", (-0.15, 2.63, 1.27), (4.48, 0.14, 0.13), oak_mat, bevel=0.014)
    add_box("BoardFrame_L", (-2.33, 2.63, 2.38), (0.14, 0.14, 2.32), oak_mat, bevel=0.014)
    add_box("BoardFrame_R", (2.03, 2.63, 2.38), (0.14, 0.14, 2.32), oak_mat, bevel=0.014)
    add_box("ChalkTray", (-0.15, 2.50, 1.26), (4.35, 0.22, 0.05), oak_mat, bevel=0.01)

    # 5 gises suaves y borrador de fieltro + madera
    chalk_mat = cm.make_pbr_mat("R06_ChalkStick", (0.94, 0.94, 0.90, 1.0), roughness=0.92)
    for cx_off, ang in [(-1.3, 0.12), (-1.12, -0.06), (-0.42, 0.18), (0.65, -0.09), (1.18, 0.05)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.016, depth=0.14,
                                            location=(cx_off, 2.47, 1.305), rotation=(0.0, math.pi / 2, ang))
        st = bpy.context.active_object
        cm.smooth(st)
        cm.assign_mat(st, chalk_mat)
    add_box("EraserWood", (0.15, 2.46, 1.318), (0.20, 0.08, 0.036), oak_mat, bevel=0.006)
    add_box("EraserFelt", (0.15, 2.46, 1.292), (0.20, 0.082, 0.022),
            cm.make_pbr_mat("R06_EraserFelt", (0.16, 0.16, 0.17, 1.0), roughness=0.96), bevel=0.004)

    # Escritorio / mesa de laboratorio de roble en primer plano
    desk_z = 0.92
    add_box("LabDeskTop", (-0.15, -0.32, desk_z - 0.045), (3.65, 1.38, 0.09), oak_mat, bevel=0.016)
    for lx in (-1.75, 1.45):
        for ly in (-0.84, 0.20):
            add_box(f"DeskLeg_{lx}_{ly}", (lx, ly, 0.32), (0.09, 0.09, 1.18), steel_mat, bevel=0.008)

    glass_mat = _make_glass_mat()
    teal_liq = _make_reagent_mat("R06_LiqTeal", (0.12, 0.78, 0.88, 1.0), emit=0.22)
    amber_liq = _make_reagent_mat("R06_LiqAmber", (0.98, 0.62, 0.16, 1.0), emit=0.18)
    emerald_liq = _make_reagent_mat("R06_LiqEmerald", (0.18, 0.84, 0.56, 1.0), emit=0.18)
    cobalt_liq = _make_reagent_mat("R06_LiqCobalt", (0.24, 0.48, 0.96, 1.0), emit=0.20)

    # Matraz Erlenmeyer (torno multi-anillo + solidify + subsurf)
    flask_prof = [
        (0.01, 0.0), (0.13, 0.0), (0.16, 0.025), (0.155, 0.065),
        (0.06, 0.27), (0.048, 0.36), (0.056, 0.385), (0.048, 0.405),
    ]
    _lathe_object("ErlenmeyerFlask", flask_prof, segs=48, location=(-0.78, -0.30, desk_z),
                  mat=glass_mat, solidify=0.006, subsurf=1)
    flask_liq_prof = [(0.01, 0.012), (0.142, 0.012), (0.146, 0.058), (0.104, 0.155), (0.01, 0.155)]
    _lathe_object("ErlenmeyerLiquid", flask_liq_prof, segs=42, location=(-0.78, -0.30, desk_z),
                  mat=teal_liq, solidify=0.0, subsurf=1)

    # Vaso de precipitados graduado
    beaker_prof = [(0.01, 0.0), (0.095, 0.0), (0.102, 0.015), (0.102, 0.235), (0.114, 0.252)]
    _lathe_object("GraduatedBeaker", beaker_prof, segs=44, location=(-0.44, -0.44, desk_z),
                  mat=glass_mat, solidify=0.005, subsurf=1)
    b_liq_prof = [(0.01, 0.010), (0.093, 0.010), (0.093, 0.135), (0.01, 0.135)]
    _lathe_object("BeakerLiquid", b_liq_prof, segs=36, location=(-0.44, -0.44, desk_z),
                  mat=amber_liq, solidify=0.0, subsurf=0)
    mark_mat = cm.make_pbr_mat("R06_GradMark", (0.94, 0.96, 1.0, 1.0), roughness=0.4)
    for mz in (0.06, 0.10, 0.14, 0.18, 0.21):
        bpy.ops.mesh.primitive_torus_add(major_segments=36, minor_segments=6,
                                         major_radius=0.103, minor_radius=0.0018,
                                         location=(-0.44, -0.44, desk_z + mz))
        cm.assign_mat(bpy.context.active_object, mark_mat)

    # Gradilla de madera con 4 tubos de ensayo de vidrio y reactivos
    rack_x, rack_y = 0.62, -0.26
    add_box("RackBase", (rack_x, rack_y, desk_z + 0.015), (0.56, 0.14, 0.03), oak_mat, bevel=0.005)
    add_box("RackTop", (rack_x, rack_y, desk_z + 0.145), (0.56, 0.14, 0.025), oak_mat, bevel=0.005)
    for side in (-0.25, 0.25):
        add_box(f"RackPost_{side}", (rack_x + side, rack_y, desk_z + 0.08), (0.025, 0.12, 0.14), oak_mat, bevel=0.004)
    tube_mats = [teal_liq, emerald_liq, amber_liq, cobalt_liq]
    tube_heights = [0.16, 0.12, 0.19, 0.14]
    for i, (tmat, th) in enumerate(zip(tube_mats, tube_heights)):
        tx = rack_x - 0.165 + i * 0.11
        t_prof = [(0.005, 0.0), (0.024, 0.012), (0.027, 0.035), (0.027, 0.29), (0.033, 0.305)]
        _lathe_object(f"TestTube_{i}", t_prof, segs=30, location=(tx, rack_y, desk_z + 0.032),
                      mat=glass_mat, solidify=0.003, subsurf=1)
        tl_prof = [(0.004, 0.014), (0.022, 0.024), (0.022, th), (0.004, th)]
        _lathe_object(f"TubeLiq_{i}", tl_prof, segs=24, location=(tx, rack_y, desk_z + 0.032),
                      mat=tmat, solidify=0.0, subsurf=0)

    # Cuaderno abierto + lápiz hexagonal sobre la mesa
    nb_x, nb_y = 0.02, -0.52
    add_box("BookCover", (nb_x, nb_y, desk_z + 0.008), (0.58, 0.40, 0.016),
            cm.make_pbr_mat("R06_BookCover", (0.10, 0.20, 0.38, 1.0), roughness=0.62), bevel=0.004)
    paper_mat = cm.make_pbr_mat("R06_Paper", (0.94, 0.90, 0.80, 1.0), roughness=0.84)
    for sx, rot_y in [(-0.135, 0.045), (0.135, -0.045)]:
        pg = add_box(f"BookPage_{sx}", (nb_x + sx, nb_y, desk_z + 0.024), (0.265, 0.37, 0.016), paper_mat, bevel=0.004)
        pg.rotation_euler = (0.0, rot_y, 0.0)
    # Lápiz de madera hexagonal
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.009, depth=0.28,
                                        location=(0.36, -0.56, desk_z + 0.012),
                                        rotation=(0.0, math.pi / 2, math.radians(24)))
    pen = bpy.context.active_object
    cm.assign_mat(pen, cm.make_pbr_mat("R06_PencilYellow", (0.96, 0.72, 0.14, 1.0), roughness=0.38))

    # 160 motas de polvo iluminadas por el haz solar
    rng = random.Random(606)
    dust_mat = cm.make_pbr_mat("R06_DustMote", (1.0, 0.92, 0.74, 1.0),
                               emission=(1.0, 0.92, 0.72, 1.0), emission_strength=3.2, alpha=0.72)
    motes_root = bpy.data.objects.new("DustMotesRoot", None)
    bpy.context.collection.objects.link(motes_root)
    for i in range(160):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=rng.uniform(0.0035, 0.0095),
            location=(rng.uniform(-1.8, 2.7), rng.uniform(-1.5, 2.2), rng.uniform(0.95, 3.85)),
        )
        m = bpy.context.active_object
        m.parent = motes_root
        cm.assign_mat(m, dust_mat)
    cm.kf_loc(motes_root, 1, (0.0, 0.0, 0.0))
    cm.kf_loc(motes_root, f_count, (-0.18, 0.05, 0.22))
    cm.set_bezier_ease(motes_root, "BEZIER", "EASE_IN_OUT")

    # Iluminación cinematográfica: haz solar principal desde la ventana + relleno frío suave
    cm.add_light("WindowSunBeam", "SPOT", (4.6, -0.62, 3.15), 11500, (1.0, 0.85, 0.60),
                 size=0.25, target=(-0.35, 0.95, 1.65), spot_deg=42)
    cm.add_light("WindowSkyFill", "AREA", (2.8, -0.6, 2.55), 520, (0.68, 0.84, 1.0),
                 size=2.4, target=(-0.3, 1.4, 1.9), glossy=False)
    cm.add_light("BoardSoftKey", "AREA", (-1.8, -0.8, 3.6), 240, (0.78, 0.86, 1.0),
                 size=3.2, target=(-0.15, 2.6, 2.3), glossy=False)

    # Cámara 48mm f/2.6: arranca íntima cerca de la cristalería y hace Dolly Out + paneo sutil a la ventana
    cam, tgt = cm.make_camera(lens=48.0, fstop=2.6, loc=(-0.12, -2.18, 1.50), target=(-0.10, 2.35, 2.15))
    cm.kf_loc(cam, 1, (-0.22, -2.02, 1.46))
    cm.kf_loc(cam, f_count, (0.48, -3.15, 1.78))
    cm.kf_loc(tgt, 1, (-0.24, 1.85, 1.82))
    cm.kf_loc(tgt, f_count, (0.45, 2.25, 2.22))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


# ---------------------------------------------------------------------------
# PART 2 — Exterior real: nubes volumétricas, océano PBR, aerogeneradores y paneles solares
# ---------------------------------------------------------------------------

def _terrain_z(x: float, y: float) -> float:
    """Función determinista de altura para la costa y colinas (asienta turbinas y paneles sin flotar)."""
    # Océano en y < ~3 y zona izquierda frontal; costa sube hacia la derecha (x > 1) y atrás-izquierda
    right_ridge = 1.85 * math.exp(-((x - 6.8) / 7.2) ** 2 - ((y - 10.5) / 10.5) ** 2) * 3.1
    back_left = 1.15 * math.exp(-((x + 8.5) / 8.0) ** 2 - ((y - 19.0) / 8.5) ** 2) * 3.2
    terrace = 0.85 * math.exp(-((x - 2.6) / 3.2) ** 2 - ((y - 3.6) / 2.6) ** 2) * 1.45
    wave_rock = (
        0.22 * math.sin(x * 0.55 + y * 0.35)
        + 0.14 * math.cos(x * 0.9 - y * 0.6)
        + 0.07 * math.sin(x * 1.8 + y * 1.4)
    )
    base = -1.65 + right_ridge + back_left + terrace + wave_rock
    # Aplanar terraza de paneles solares alrededor de (2.6, 3.6)
    dist_t = math.hypot((x - 2.6) / 2.1, (y - 3.6) / 1.55)
    if dist_t < 1.0:
        w = 1.0 - dist_t * dist_t
        base = base * (1.0 - w * 0.82) + 0.56 * (w * 0.82)
    return base


def _build_coastal_terrain():
    nx, ny = 64, 64
    x0, x1 = -18.0, 20.0
    y0, y1 = -2.0, 32.0
    mesh = bpy.data.meshes.new("CoastalRidge")
    bm = bmesh.new()
    grid = []
    for iy in range(ny + 1):
        row = []
        y = y0 + (y1 - y0) * (iy / ny)
        for ix in range(nx + 1):
            x = x0 + (x1 - x0) * (ix / nx)
            row.append(bm.verts.new((x, y, _terrain_z(x, y))))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("CoastalRidge", mesh)
    bpy.context.collection.objects.link(obj)
    sub = obj.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    cm.smooth(obj)

    # Shader procedural mezclado por altura: roca húmeda -> roca/tierra -> pasto dorado-oliva
    mat = bpy.data.materials.new("R06_CoastalTerrainMat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    mr_h = nt.nodes.new("ShaderNodeMapRange")
    mr_h.inputs["From Min"].default_value = 0.0
    mr_h.inputs["From Max"].default_value = 3.2
    nt.links.new(sep.outputs["Z"], mr_h.inputs["Value"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = (0.04, 0.045, 0.055, 1.0)  # roca mojada oscura
    e1 = ramp.color_ramp.elements.new(0.32)
    e1.color = (0.16, 0.14, 0.12, 1.0)  # piedra costera
    ramp.color_ramp.elements[-1].position = 0.78
    ramp.color_ramp.elements[-1].color = (0.20, 0.22, 0.11, 1.0)  # pasto seco dorado-oliva
    nt.links.new(mr_h.outputs["Result"], ramp.inputs["Fac"])

    mix_tex = nt.nodes.new("ShaderNodeMix")
    mix_tex.data_type = "RGBA"
    mix_tex.blend_type = "MULTIPLY"
    mix_tex.inputs["Factor"].default_value = 0.35
    nt.links.new(ramp.outputs["Color"], mix_tex.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_tex.inputs["B"])
    nt.links.new(mix_tex.outputs["Result"], bsdf.inputs["Base Color"])

    mr_r = nt.nodes.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.0
    mr_r.inputs["From Max"].default_value = 0.55
    mr_r.inputs["To Min"].default_value = 0.28
    mr_r.inputs["To Max"].default_value = 0.86
    nt.links.new(sep.outputs["Z"], mr_r.inputs["Value"])
    nt.links.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump_mix = nt.nodes.new("ShaderNodeMath")
    bump_mix.operation = "ADD"
    nt.links.new(noise.outputs["Fac"], bump_mix.inputs[0])
    nt.links.new(vor.outputs["Distance"], bump_mix.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(bump_mix.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    cm.assign_mat(obj, mat)
    return obj


def _build_real_ocean(f_count: int):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 12.0, 0.0))
    sea = bpy.context.active_object
    sea.name = "RealOcean06"
    om = sea.modifiers.new("Ocean", type="OCEAN")
    om.geometry_mode = "GENERATE"
    om.resolution = 16
    om.spatial_size = 26
    om.choppiness = 1.15
    om.wave_scale = 0.80
    om.use_foam = True
    om.foam_layer_name = "foam"
    om.foam_coverage = 0.14
    om.time = 1.2
    om.keyframe_insert(data_path="time", frame=1)
    om.time = 6.8
    om.keyframe_insert(data_path="time", frame=f_count)

    mat = bpy.data.materials.new("R06_RealOceanMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    water_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    cm.set_bsdf_input(water_bsdf, ["Base Color"], (0.008, 0.048, 0.095, 1.0))
    cm.set_bsdf_input(water_bsdf, ["Metallic"], 0.04)
    cm.set_bsdf_input(water_bsdf, ["Roughness"], 0.045)
    cm.set_bsdf_input(water_bsdf, ["IOR"], 1.333)
    cm.set_bsdf_input(water_bsdf, ["Coat Weight", "Clearcoat"], 0.65)
    cm.set_bsdf_input(water_bsdf, ["Coat Roughness", "Clearcoat Roughness"], 0.03)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    micro = nt.nodes.new("ShaderNodeTexNoise")
    micro.inputs["Scale"].default_value = 34.0
    micro.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(tc.outputs["Object"], micro.inputs["Vector"])
    nt.links.new(micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], water_bsdf.inputs["Normal"])

    foam_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    cm.set_bsdf_input(foam_bsdf, ["Base Color"], (0.86, 0.94, 0.98, 1.0))
    cm.set_bsdf_input(foam_bsdf, ["Roughness"], 0.75)

    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "foam"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(attr.outputs["Fac"], ramp.inputs["Fac"])

    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix_s.inputs["Fac"])
    nt.links.new(water_bsdf.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(foam_bsdf.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    cm.assign_mat(sea, mat)
    return sea


def _make_vol_cloud_mat(name: str, density_peak: float = 1.65):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pvol = nt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (1.0, 0.88, 0.72, 1.0)
    pvol.inputs["Anisotropy"].default_value = 0.68

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.45
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    # Gradiente esférico radial para bordes suaves de nube
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (-1.0, -1.0, -1.0)
    mapping.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.74
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    mult1 = nt.nodes.new("ShaderNodeMath")
    mult1.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], mult1.inputs[0])
    nt.links.new(grad.outputs["Fac"], mult1.inputs[1])

    mult2 = nt.nodes.new("ShaderNodeMath")
    mult2.operation = "MULTIPLY"
    mult2.inputs[1].default_value = density_peak
    nt.links.new(mult1.outputs["Value"], mult2.inputs[0])
    nt.links.new(mult2.outputs["Value"], pvol.inputs["Density"])
    nt.links.new(pvol.outputs["Volume"], out.inputs["Volume"])
    return mat


def _build_volumetric_clouds(f_count: int):
    cloud_specs = [
        ("CloudBank_1", (-5.5, 22.0, 8.2), (6.4, 2.8, 1.65), 1.55, 1.4),
        ("CloudBank_2", (3.8, 26.5, 10.6), (7.6, 3.2, 1.95), 1.75, -1.1),
        ("CloudBank_3", (-1.0, 32.0, 12.2), (8.8, 3.4, 2.10), 1.45, 0.9),
        ("CloudBank_4", (8.8, 20.5, 7.2), (5.2, 2.5, 1.45), 1.50, -0.8),
        ("CloudBank_5", (-8.8, 28.0, 9.8), (6.2, 2.8, 1.70), 1.35, 1.2),
    ]
    for cname, loc, scl, dens, drift in cloud_specs:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.0, location=loc)
        c = bpy.context.active_object
        c.name = cname
        c.scale = scl
        cm.smooth(c)
        cm.assign_mat(c, _make_vol_cloud_mat(f"{cname}_VolMat", density_peak=dens))
        cm.kf_loc(c, 1, loc)
        cm.kf_loc(c, f_count, (loc[0] + drift, loc[1], loc[2]))
        cm.set_bezier_ease(c, "LINEAR", "AUTO")


def _build_airfoil_blade(name: str, length: float, mat, parent, angle_deg: float):
    """Construye un aspa aerodinámica perfilada y torcida con bmesh."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    stations = 14
    # Sección perfil airfoil simplificada (8 puntos)
    unit_pts = [
        (0.50, 0.00), (0.30, 0.09), (0.00, 0.14), (-0.32, 0.10),
        (-0.50, 0.00), (-0.30, -0.05), (0.00, -0.07), (0.30, -0.04),
    ]
    rings = []
    for s in range(stations):
        u = s / (stations - 1)
        z = u * length
        chord = (0.36 * (1.0 - 0.72 * u)) if u > 0.12 else (0.16 + 0.20 * (u / 0.12))
        thick = 1.65 * (1.0 - 0.62 * u)
        twist = math.radians(18.0 * (1.0 - u))
        ct, st = math.cos(twist), math.sin(twist)
        ring = []
        for px, py in unit_pts:
            x = px * chord
            y = py * chord * thick
            xr = x * ct - y * st
            yr = x * st + y * ct
            ring.append(bm.verts.new((xr, yr, z)))
        rings.append(ring)
    for s in range(stations - 1):
        r0, r1 = rings[s], rings[s + 1]
        n = len(r0)
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm.faces.new(rings[-1])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.rotation_euler = (0.0, math.radians(angle_deg), 0.0)
    sub = obj.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    cm.smooth(obj)
    cm.assign_mat(obj, mat)
    return obj


def _build_wind_turbine(name: str, x: float, y: float, scale: float, yaw_deg: float,
                        phase_deg: float, f_count: int):
    gz = _terrain_z(x, y) - 0.12
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, gz)
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    root.scale = (scale, scale, scale)

    white_mat = cm.make_pbr_mat(f"{name}_WhiteSteel", (0.90, 0.92, 0.94, 1.0),
                                metallic=0.18, roughness=0.26, coat=0.35)
    conc_mat = cm.make_pbr_mat(f"{name}_Concrete", (0.34, 0.34, 0.35, 1.0), roughness=0.88)
    seam_mat = cm.make_pbr_mat(f"{name}_Seam", (0.52, 0.56, 0.60, 1.0), metallic=0.55, roughness=0.4)
    beacon_mat = cm.make_pbr_mat(f"{name}_Beacon", (1.0, 0.14, 0.10, 1.0),
                                 emission=(1.0, 0.14, 0.10, 1.0), emission_strength=6.0)

    # Pedestal octagonal de concreto
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.58, depth=0.65, location=(0, 0, 0.12))
    plinth = bpy.context.active_object
    plinth.parent = root
    cm.assign_mat(plinth, conc_mat)

    # Torre cónica de acero de 48 segmentos
    tower_h = 6.2
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.28, radius2=0.14, depth=tower_h, location=(0, 0, tower_h / 2 + 0.32))
    tower = bpy.context.active_object
    tower.parent = root
    cm.smooth(tower)
    cm.assign_mat(tower, white_mat)

    for rz, rr in [(2.1, 0.242), (4.1, 0.196)]:
        bpy.ops.mesh.primitive_torus_add(major_segments=42, minor_segments=8, major_radius=rr, minor_radius=0.012,
                                         location=(0, 0, rz))
        ring = bpy.context.active_object
        ring.parent = root
        cm.assign_mat(ring, seam_mat)

    # Góndola (nacelle) aerodinámica biselada
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.12, tower_h + 0.42))
    nac = bpy.context.active_object
    nac.scale = (0.44, 1.12, 0.42)
    nac.parent = root
    _add_bevel(nac, width=0.09, segments=3)
    cm.assign_mat(nac, white_mat)

    # Baliza de aviación roja
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.055, location=(0.0, 0.44, tower_h + 0.72))
    bc = bpy.context.active_object
    bc.parent = root
    cm.assign_mat(bc, beacon_mat)

    # Rotor animado (rotación lineal continua con Motion Blur)
    hub_piv = bpy.data.objects.new(f"{name}_Rotor", None)
    bpy.context.collection.objects.link(hub_piv)
    hub_piv.parent = root
    hub_piv.location = (0.0, -0.52, tower_h + 0.42)

    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.22, radius2=0.04, depth=0.46,
                                    location=(0.0, -0.18, 0.0), rotation=(-math.pi / 2, 0.0, 0.0))
    spinner = bpy.context.active_object
    spinner.parent = hub_piv
    cm.smooth(spinner)
    cm.assign_mat(spinner, white_mat)

    for b_idx, ang in enumerate((0, 120, 240)):
        _build_airfoil_blade(f"{name}_Blade_{b_idx}", length=3.15, mat=white_mat, parent=hub_piv, angle_deg=ang)

    hub_piv.rotation_euler = (0.0, math.radians(phase_deg), 0.0)
    hub_piv.keyframe_insert(data_path="rotation_euler", frame=1)
    hub_piv.rotation_euler = (0.0, math.radians(phase_deg + 260.0), 0.0)
    hub_piv.keyframe_insert(data_path="rotation_euler", frame=f_count)
    cm.set_bezier_ease(hub_piv, "LINEAR", "AUTO")


def _make_solar_cell_mat():
    mat = bpy.data.materials.new("R06_SolarMonoCell")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 9.0
    brick.inputs["Mortar Size"].default_value = 0.032
    brick.inputs["Mortar Smooth"].default_value = 0.08
    brick.inputs["Color1"].default_value = (0.015, 0.038, 0.125, 1.0)
    brick.inputs["Color2"].default_value = (0.022, 0.052, 0.155, 1.0)
    brick.inputs["Mortar"].default_value = (0.76, 0.84, 0.92, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])

    cm.set_bsdf_input(bsdf, ["Metallic"], 0.28)
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.08)
    cm.set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], 0.92)
    cm.set_bsdf_input(bsdf, ["Coat Roughness", "Clearcoat Roughness"], 0.03)
    return mat


def _build_solar_array():
    alu_mat = cm.make_pbr_mat("R06_SolarAlu", (0.78, 0.82, 0.86, 1.0), metallic=0.92, roughness=0.24)
    steel_mat = cm.make_pbr_mat("R06_RackSteel", (0.42, 0.45, 0.48, 1.0), metallic=0.84, roughness=0.38)
    cell_mat = _make_solar_cell_mat()

    positions = [
        (1.6, 2.75), (2.75, 2.75), (3.9, 2.75),
        (1.6, 4.15), (2.75, 4.15), (3.9, 4.15),
    ]
    for idx, (px, py) in enumerate(positions):
        gz = _terrain_z(px, py)
        piv = bpy.data.objects.new(f"SolarPanel_{idx}", None)
        bpy.context.collection.objects.link(piv)
        piv.location = (px, py, gz)
        piv.rotation_euler = (0.0, 0.0, math.radians(-18.0))

        # Soportes de acero galvanizado
        for lx in (-0.36, 0.36):
            bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.032, depth=0.62, location=(lx, 0.05, 0.22))
            leg = bpy.context.active_object
            leg.parent = piv
            cm.assign_mat(leg, steel_mat)

        # Marco de aluminio inclinado hacia el sol
        frame_piv = bpy.data.objects.new(f"SolarTilt_{idx}", None)
        bpy.context.collection.objects.link(frame_piv)
        frame_piv.parent = piv
        frame_piv.location = (0.0, 0.0, 0.56)
        frame_piv.rotation_euler = (math.radians(28.0), 0.0, 0.0)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
        frame = bpy.context.active_object
        frame.scale = (1.02, 1.48, 0.048)
        frame.parent = frame_piv
        _add_bevel(frame, width=0.012, segments=2)
        cm.assign_mat(frame, alu_mat)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.012))
        cells = bpy.context.active_object
        cells.scale = (0.94, 1.40, 0.032)
        cells.parent = frame_piv
        cm.assign_mat(cells, cell_mat)


def _build_part2_real_world(f_count: int):
    # Sky HDRI twilight_clouds.hdr real
    world = bpy.data.worlds.new("CrisisWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.35
    hp = cm.ASSETS_DIR / "hdris" / "twilight_clouds.hdr"
    if hp.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hp), check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.14, 0.22, 0.36, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Sol bajo dramático + relleno frío de cielo
    sun_d = bpy.data.lights.new("GoldenSun", type="SUN")
    sun_d.energy = 5.2
    sun_d.color = (1.0, 0.74, 0.44)
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("GoldenSun", sun_d)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(72.0), math.radians(12.0), math.radians(138.0))
    cm.add_light("SkyCoolFill", "AREA", (-8.0, -4.0, 12.0), 420, (0.58, 0.78, 1.0),
                 size=10.0, target=(1.0, 8.0, 2.0), glossy=False)

    _build_real_ocean(f_count)
    _build_coastal_terrain()
    _build_volumetric_clouds(f_count)
    _build_solar_array()

    # 3 aerogeneradores en 3 planos de profundidad (paralaje cinematográfico)
    _build_wind_turbine("TurbineHero", x=4.8, y=10.4, scale=1.08, yaw_deg=18.0, phase_deg=12.0, f_count=f_count)
    _build_wind_turbine("TurbineLeft", x=-5.6, y=17.5, scale=0.88, yaw_deg=26.0, phase_deg=68.0, f_count=f_count)
    _build_wind_turbine("TurbineFar", x=9.8, y=19.2, scale=0.78, yaw_deg=14.0, phase_deg=140.0, f_count=f_count)

    # Cámara 32mm f/4.2: Crane Up + Dolly Forward desde el océano con espuma hacia paneles y turbinas
    cam, tgt = cm.make_camera(lens=32.0, fstop=4.2, loc=(-2.2, -4.8, 1.35), target=(1.8, 6.2, 2.15))
    cm.kf_loc(cam, 1, (-2.6, -5.2, 1.28))
    cm.kf_loc(cam, f_count, (-0.35, -1.6, 4.95))
    cm.kf_loc(tgt, 1, (1.4, 5.2, 1.55))
    cm.kf_loc(tgt, f_count, (2.4, 12.2, 5.35))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


def main():
    import json

    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 266)))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    _configure_cinema_eevee(
        scene,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        out_path=args.out,
        test_frame=args.test_frame,
    )
    if args.part == "1":
        _build_part1_classroom(f_count, Path(args.out).parent)
    else:
        _build_part2_real_world(f_count)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
