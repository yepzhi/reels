#!/usr/bin/env python3
"""
engine/scenes/r06_2_intro3d.py — Intro SUPER-3D fotorrealista para `0.6_reel2` (Blender 5.0.1).

Sincronizado con el guion de `0.6_reel2`:
  "Si quieres resolver crisis reales con ciencia y tecnología, el talento teórico no basta.
   Un agente de cambio STEM necesita cuatro pilares concretos en su día a día."

Escenario: taller real de prototipado STEM con muro de yeso PBR, mesa de roble,
lámpara arquitectónica cálida con haz volumétrico, plano técnico 2K (Pillow),
prototipo físico de micro-turbina eólica / sensor solar en aluminio cepillado,
PCB verde con componentes SMD, lupa de latón y cuaderno de diseño abierto.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy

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


def _generate_blueprint_tex(out_png: Path) -> Path:
    """Genera un plano técnico 2K real (micro-turbina + circuito + 4 pilares)."""
    from PIL import Image, ImageDraw

    out_png.parent.mkdir(parents=True, exist_ok=True)
    W, H = 2048, 1280
    img = Image.new("RGB", (W, H), (10, 42, 86))
    d = ImageDraw.Draw(img)
    grid_minor = (22, 68, 124)
    grid_major = (44, 108, 178)
    line_hi = (210, 240, 255)
    line_gold = (250, 204, 21)
    line_cyan = (96, 220, 255)

    for x in range(0, W, 32):
        d.line((x, 0, x, H), fill=grid_major if x % 160 == 0 else grid_minor, width=2 if x % 160 == 0 else 1)
    for y in range(0, H, 32):
        d.line((0, y, W, y), fill=grid_major if y % 160 == 0 else grid_minor, width=2 if y % 160 == 0 else 1)

    d.rectangle((48, 48, W - 48, H - 48), outline=line_hi, width=5)
    d.rectangle((66, 66, W - 66, H - 66), outline=line_cyan, width=2)

    f_title = r061._load_font(54)
    f_sub = r061._load_font(34)
    f_sm = r061._load_font(26)

    d.text((100, 96), "PROTOTIPO STEM 0.6 — MICRO-TURBINA + SENSOR", fill=line_hi, font=f_title)
    d.line((100, 168, 1500, 168), fill=line_gold, width=4)

    # Esquema frontal de turbina
    cx, cy = 540, 620
    d.ellipse((cx - 260, cy - 260, cx + 260, cy + 260), outline=line_cyan, width=3)
    d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), outline=line_hi, width=5)
    for ang in (0, 120, 240):
        a = math.radians(ang - 90)
        x1 = cx + math.cos(a) * 48
        y1 = cy + math.sin(a) * 48
        x2 = cx + math.cos(a) * 290
        y2 = cy + math.sin(a) * 290
        d.line((x1, y1, x2, y2), fill=line_hi, width=10)
    d.line((cx - 20, cy + 48, cx - 32, 1020), fill=line_hi, width=5)
    d.line((cx + 20, cy + 48, cx + 32, 1020), fill=line_hi, width=5)
    d.rectangle((cx - 95, 1020, cx + 95, 1068), outline=line_gold, width=4)
    d.text((400, 1090), "VISTA A · ROTOR Ø 180 mm", fill=line_cyan, font=f_sm)

    # Diagrama de 4 bloques (los 4 pilares del guion)
    boxes = [
        (1060, 260, "01 · RESILIENCIA", "Diseño iterativo"),
        (1520, 260, "02 · SISTÉMICO", "Piezas conectadas"),
        (1060, 560, "03 · EMPRENDIMIENTO", "Impacto sostenible"),
        (1520, 560, "04 · ESCALABLE", "Fabricación masiva"),
    ]
    for bx, by, t1, t2 in boxes:
        d.rounded_rectangle((bx, by, bx + 410, by + 200), radius=20, outline=line_gold, width=4)
        d.text((bx + 26, by + 50), t1, fill=line_gold, font=f_sub)
        d.text((bx + 26, by + 112), t2, fill=line_hi, font=f_sm)
    d.line((1470, 360, 1520, 360), fill=line_cyan, width=4)
    d.line((1725, 460, 1725, 560), fill=line_cyan, width=4)
    d.line((1520, 660, 1470, 660), fill=line_cyan, width=4)

    # Cajetín inferior
    d.rectangle((1060, 910, 1930, 1140), outline=line_hi, width=3)
    d.text((1095, 945), "JÓVENES STEM · REV 4.0", fill=line_hi, font=f_sub)
    d.text((1095, 1005), "ESCALA 1:2 · MATERIAL: AL 6061 / PCB FR4", fill=line_cyan, font=f_sm)
    d.text((1095, 1060), "ESTADO: DEL AULA A SOLUCIONES REALES", fill=line_gold, font=f_sm)

    img.save(str(out_png), quality=95)
    return out_png


def _build_workshop_scene(f_count: int, out_dir: Path):
    # Mundo interior tenue con studio_gold.hdr para reflejos metálicos
    world = bpy.data.worlds.new("WorkshopWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.22
    if cm.HDRI_STUDIO.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(cm.HDRI_STUDIO), check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.04, 0.06, 0.11, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Bruma volumétrica sutil para haz de la lámpara de taller
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.2, 1.6))
    haze = bpy.context.active_object
    haze.scale = (9.0, 9.0, 5.0)
    hmat = bpy.data.materials.new("R062_VolHaze")
    hmat.use_nodes = True
    hnt = hmat.node_tree
    hnt.nodes.clear()
    hout = hnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = hnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.94, 0.90, 0.84, 1.0)
    pvol.inputs["Density"].default_value = 0.013
    pvol.inputs["Anisotropy"].default_value = 0.62
    hnt.links.new(pvol.outputs["Volume"], hout.inputs["Volume"])
    cm.assign_mat(haze, hmat)

    wall_mat = r061._make_plaster_wall_mat()
    oak_mat = cm.make_rich_oak_desk_mat("R062_WorkbenchOak")
    alu_mat = cm.make_pbr_mat("R062_BrushedAlu", (0.80, 0.84, 0.88, 1.0), metallic=0.92, roughness=0.22)
    brass_mat = cm.make_pbr_mat("R062_Brass", (0.88, 0.66, 0.26, 1.0), metallic=0.94, roughness=0.24)
    dark_steel = cm.make_pbr_mat("R062_DarkSteel", (0.10, 0.11, 0.14, 1.0), metallic=0.88, roughness=0.34)
    pcb_mat = cm.make_pbr_mat("R062_PCBGreen", (0.04, 0.24, 0.13, 1.0), metallic=0.10, roughness=0.26, coat=0.45)
    chip_mat = cm.make_pbr_mat("R062_SMDChip", (0.06, 0.07, 0.08, 1.0), roughness=0.36)
    led_cyan = cm.make_pbr_mat("R062_LEDCyan", (0.18, 0.86, 1.0, 1.0), emission=(0.18, 0.86, 1.0, 1.0), emission_strength=6.5)

    def add_box(name, loc, scale, mat, bevel=0.0, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = name
        o.scale = scale
        cm.assign_mat(o, mat)
        if bevel > 0.0:
            r061._add_bevel(o, width=bevel, segments=2)
        return o

    # Muro trasero y banco de trabajo de roble
    add_box("WorkshopBackWall", (0.0, 2.35, 2.1), (10.5, 0.25, 5.0), wall_mat)
    bench_z = 0.0
    add_box("WorkbenchTop", (0.0, 0.0, bench_z - 0.05), (4.6, 2.15, 0.10), oak_mat, bevel=0.015)

    # Plano técnico 2K extendido sobre el banco
    bp_png = _generate_blueprint_tex(out_dir / "blueprint_06_2_2k.png")
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-0.18, -0.05, bench_z + 0.004), rotation=(0.0, 0.0, math.radians(-5.0)))
    bp = bpy.context.active_object
    bp.scale = (1.92, 1.20, 1.0)
    bp_mat = bpy.data.materials.new("R062_BlueprintMat")
    bp_mat.use_nodes = True
    bnt = bp_mat.node_tree
    bsdf = bnt.nodes.get("Principled BSDF")
    tex = bnt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(bp_png), check_existing=True)
    bnt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.72)
    cm.assign_mat(bp, bp_mat)

    # Prototipo héroe: micro-turbina eólica en aluminio cepillado girando suavemente
    proto_root = bpy.data.objects.new("MicroTurbineProto", None)
    bpy.context.collection.objects.link(proto_root)
    proto_root.location = (0.34, 0.26, bench_z)
    proto_root.rotation_euler = (0.0, 0.0, math.radians(-24.0))

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.26, depth=0.055, location=(0, 0, 0.028))
    pbase = bpy.context.active_object
    pbase.parent = proto_root
    r061._add_bevel(pbase, width=0.01, segments=2)
    cm.assign_mat(pbase, dark_steel)

    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.055, radius2=0.028, depth=0.92, location=(0, 0, 0.50))
    pmast = bpy.context.active_object
    pmast.parent = proto_root
    cm.smooth(pmast)
    cm.assign_mat(pmast, alu_mat)

    nac = add_box("ProtoNacelle", (0.0, 0.02, 0.96), (0.11, 0.24, 0.10), alu_mat, bevel=0.02)
    nac.parent = proto_root

    hub = bpy.data.objects.new("ProtoHub", None)
    bpy.context.collection.objects.link(hub)
    hub.parent = proto_root
    hub.location = (0.0, -0.12, 0.96)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.052, radius2=0.012, depth=0.10,
                                    location=(0, -0.04, 0), rotation=(-math.pi / 2, 0, 0))
    spin = bpy.context.active_object
    spin.parent = hub
    cm.smooth(spin)
    cm.assign_mat(spin, brass_mat)
    for bi, bang in enumerate((0, 120, 240)):
        r061._build_airfoil_blade(f"ProtoBlade_{bi}", length=0.52, mat=alu_mat, parent=hub, angle_deg=bang)
    hub.rotation_euler = (0.0, 0.0, 0.0)
    hub.keyframe_insert(data_path="rotation_euler", frame=1)
    hub.rotation_euler = (0.0, math.radians(320.0), 0.0)
    hub.keyframe_insert(data_path="rotation_euler", frame=f_count)
    cm.set_bezier_ease(hub, "LINEAR", "AUTO")

    # Placa PCB real con microcontrolador, pines y LED cian de encendido
    pcb_x, pcb_y = -0.36, -0.34
    add_box("ProtoPCB", (pcb_x, pcb_y, bench_z + 0.012), (0.36, 0.25, 0.016), pcb_mat, bevel=0.004, rot=(0, 0, math.radians(14)))
    add_box("PCBChip", (pcb_x - 0.02, pcb_y, bench_z + 0.028), (0.09, 0.09, 0.016), chip_mat, bevel=0.003, rot=(0, 0, math.radians(14)))
    for i in range(3):
        add_box(f"PCBCap_{i}", (pcb_x + 0.09, pcb_y - 0.06 + i * 0.06, bench_z + 0.028), (0.032, 0.032, 0.022), alu_mat, bevel=0.004)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.014, location=(pcb_x - 0.12, pcb_y + 0.07, bench_z + 0.026))
    cm.assign_mat(bpy.context.active_object, led_cyan)

    # Mini panel solar de pruebas al costado izquierdo
    add_box("BenchSolarFrame", (-0.64, 0.22, bench_z + 0.12), (0.42, 0.56, 0.028), alu_mat, bevel=0.006, rot=(math.radians(22), 0, math.radians(18)))
    add_box("BenchSolarCell", (-0.64, 0.22, bench_z + 0.13), (0.38, 0.52, 0.018), r061._make_solar_cell_mat(), rot=(math.radians(22), 0, math.radians(18)))

    # Lupa de latón descansando sobre el plano
    mag_root = bpy.data.objects.new("BrassMagnifier", None)
    bpy.context.collection.objects.link(mag_root)
    mag_root.location = (0.14, -0.44, bench_z + 0.024)
    mag_root.rotation_euler = (0.0, 0.0, math.radians(38.0))
    bpy.ops.mesh.primitive_torus_add(major_segments=42, minor_segments=12, major_radius=0.11, minor_radius=0.014)
    mring = bpy.context.active_object
    mring.parent = mag_root
    cm.smooth(mring)
    cm.assign_mat(mring, brass_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.10, depth=0.012)
    mlens = bpy.context.active_object
    mlens.parent = mag_root
    cm.assign_mat(mlens, r061._make_glass_mat("R062_MagGlass"))
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.016, depth=0.22, location=(0.20, 0.0, 0.0), rotation=(0.0, math.pi / 2, 0.0))
    mhand = bpy.context.active_object
    mhand.parent = mag_root
    cm.smooth(mhand)
    cm.assign_mat(mhand, oak_mat)

    # Lámpara de arquitecto proyectando haz cálido sobre el prototipo + relleno frío
    cm.add_light("ArchitectSpot", "SPOT", (-1.35, -0.85, 2.35), 4200, (1.0, 0.86, 0.62),
                 size=0.18, target=(0.15, 0.12, 0.45), spot_deg=48)
    cm.add_light("RimCool", "AREA", (1.6, 1.4, 1.65), 320, (0.48, 0.78, 1.0),
                 size=1.8, target=(0.18, 0.15, 0.55))
    cm.add_light("SoftFront", "AREA", (0.2, -2.0, 1.4), 140, (0.78, 0.86, 1.0),
                 size=2.4, target=(0.0, 0.0, 0.35), glossy=False)

    # Cámara 42mm f/2.6: Dolly In + Orbit suave desde plano/PCB hacia micro-turbina girando
    cam, tgt = cm.make_camera(lens=42.0, fstop=2.6, loc=(-0.82, -1.78, 1.06), target=(0.04, 0.06, 0.34))
    cm.kf_loc(cam, 1, (-0.88, -1.86, 1.12))
    cm.kf_loc(cam, f_count, (0.24, -1.52, 0.88))
    cm.kf_loc(tgt, 1, (-0.08, -0.02, 0.24))
    cm.kf_loc(tgt, f_count, (0.22, 0.20, 0.58))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 280)))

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
    _build_workshop_scene(f_count, Path(args.out).parent)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
