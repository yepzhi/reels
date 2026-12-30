#!/usr/bin/env python3
"""
engine/scenes/f_metodo.py — Escena F:
  "observación, hipótesis, experimentación y validación"
  Un MISMO ejemplo recorre las 4 estaciones sobre la mesa de laboratorio:
  "¿Las plantas crecen más con música?"
    1. OBSERVACIÓN: lupa sobre una planta
    2. HIPÓTESIS: cuaderno "Si las plantas escuchan música, entonces crecerán más."
    3. EXPERIMENTACIÓN: dos macetas (con y sin bocina, misma luz y agua = grupo de control)
    4. VALIDACIÓN: regla + tabla de datos + gráfica "MEDIR Y COMPARAR" + flecha de ciclo regreso
  Cada estación entra en el cuadro exacto del VTT (Audio-Synced Staggered Reveal) con Whip Pan.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as cm


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def _add_card_plane(name, w, h, loc, rot, img_path):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v1 = bm.verts.new((-w / 2, -h / 2, 0))
    v2 = bm.verts.new((w / 2, -h / 2, 0))
    v3 = bm.verts.new((w / 2, h / 2, 0))
    v4 = bm.verts.new((-w / 2, h / 2, 0))
    f = bm.faces.new((v1, v2, v3, v4))
    uvl = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uvl].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    cm.assign_mat(o, cm.make_image_mat(f"{name}_Mat", img_path, roughness=0.62))
    return o


def _make_station_col(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _pop_station(obj, f_in, target_scale=1.0):
    f0 = max(1, int(f_in))
    s0 = target_scale
    if f0 > 1:
        cm.kf_scale(obj, 1, (0.001, 0.001, 0.001))
    cm.kf_scale(obj, f0, (0.001, 0.001, 0.001))
    cm.kf_scale(obj, f0 + 10, (s0, s0, s0))
    cm.set_bezier_ease(obj, 'BEZIER', 'EASE_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(24, int(spec.get("frame_count", 112)))
    cues = spec.get("local_cues") or {}
    f_obs = max(1, int(cues.get("observacion", 4)))
    f_hip = max(f_obs + 8, int(cues.get("hipotesis", int(f_count * 0.25))))
    f_exp = max(f_hip + 8, int(cues.get("experimentacion", int(f_count * 0.50))))
    f_val = max(f_exp + 8, int(cues.get("validacion", int(f_count * 0.72))))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_studio_warm()
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    # Mesa de laboratorio escolar madera roble claro miel PBR
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.15))
    table = bpy.context.active_object
    table.scale = (14.0, 6.5, 0.30)
    t_mat = cm.make_pbr_mat("F_WoodTable", (0.78, 0.58, 0.36, 1.0), roughness=0.40, coat=0.20)
    diff = cm.TEX_DIR / "wood_table_diff.jpg"
    if diff.exists():
        nt = t_mat.node_tree
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(str(diff), check_existing=True)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MIX'
        tint.inputs["Factor"].default_value = 0.52
        tint.inputs["B"].default_value = (0.86, 0.68, 0.44, 1.0)
        nt.links.new(td.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], nt.nodes.get("Principled BSDF").inputs["Base Color"])
    cm.assign_mat(table, t_mat)

    # 4 estaciones en línea para Whip Pan nítido y un plano limpio 50-70% de ancho
    xs = [-3.9, -1.3, 1.3, 3.9]

    # 1. OBSERVACIÓN: planta + lupa + monito curioso + libros + lápiz (más pequeños, doble densidad!)
    c1 = _make_station_col("Station_1_Observacion")
    r1 = bpy.data.objects.new("S1_Root", None)
    c1.objects.link(r1)
    r1.location = (xs[0], 0.0, 0.0)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_PottedPlant", parent=r1, loc=(0.12, 0.0, 0.0), scale=0.92)
    mag, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Magnifier", parent=r1, loc=(-0.22, -0.52, 0.62), scale=0.72)
    mag.rotation_euler = (math.radians(52), 0.12, -0.35)
    cm.kf_loc(mag, f_obs, (-0.30, -0.58, 0.70))
    cm.kf_loc(mag, f_hip, (-0.12, -0.44, 0.56))
    cm.set_bezier_ease(mag, 'BEZIER', 'EASE_IN_OUT')
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_BookStack", parent=r1, loc=(-0.72, 0.35, 0.0), scale=0.66)
    p1, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Pencil", parent=r1, loc=(0.66, -0.42, 0.0), scale=0.65)
    p1.rotation_euler = (0, 0, 0.45)
    k1, k1c = cm.load_blend_collection(cm.HERO_BLEND, "Prop_StemKid", parent=r1, loc=(-0.58, -0.18, 0.0), scale=0.76)
    k1.rotation_euler = (0, 0, math.radians(-26))
    kh1 = cm.find_obj_by_prefix(k1c, "Kid_Head")
    if kh1:
        for fi in range(f_obs, f_hip + 4, 10):
            cm.kf_rot(kh1, fi, (0.14 if (fi // 10) % 2 else -0.05, 0, 0))
    _pop_station(r1, f_obs, 1.0)

    # 2. HIPÓTESIS: cuaderno + lápiz escribiendo + MiniBot + modelo de átomo
    c2 = _make_station_col("Station_2_Hipotesis")
    r2 = bpy.data.objects.new("S2_Root", None)
    c2.objects.link(r2)
    r2.location = (xs[1], 0.0, 0.0)
    nb, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Notebook", parent=r2, loc=(0.0, 0.0, 0.0), scale=1.08)
    nb.rotation_euler = (math.radians(22), 0, 0)
    pen, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Pencil", parent=nb, loc=(-0.32, 0.05, 0.30), scale=0.72)
    pen.rotation_euler = (0, math.radians(52), -0.35)
    cm.kf_loc(pen, f_hip, (-0.34, 0.02, 0.32))
    cm.kf_loc(pen, min(f_count, f_hip + 18), (0.38, 0.02, 0.32))
    cm.set_bezier_ease(pen, 'BEZIER', 'EASE_IN_OUT')
    at2, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_AtomModel", parent=r2, loc=(-0.82, 0.42, 0.0), scale=0.62)
    cm.kf_rot(at2, 1, (0, 0, 0)); cm.kf_rot(at2, f_count, (0, 0, math.pi * 2.5))
    b2, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", parent=r2, loc=(0.76, 0.25, 0.65), scale=0.68)
    b2.rotation_euler = (0, 0, math.radians(22))
    for fi in range(f_hip, f_exp + 4, 12):
        cm.kf_loc(b2, fi, (0.76, 0.25, 0.65 + math.sin(fi / 6.0) * 0.08))
    # Write-on bevel curve subrayando "Si..., entonces..."
    cd = bpy.data.curves.new("HypWriteOn", type='CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = 0.016
    spl = cd.splines.new('POLY')
    spl.points.add(1)
    spl.points[0].co = (-0.36, -0.02, 0.16, 1)
    spl.points[1].co = (0.36, -0.02, 0.16, 1)
    cd.bevel_factor_end = 0.0
    cd.keyframe_insert(data_path="bevel_factor_end", frame=f_hip)
    cd.bevel_factor_end = 1.0
    cd.keyframe_insert(data_path="bevel_factor_end", frame=min(f_count, f_hip + 16))
    wo = bpy.data.objects.new("HypUnderline", cd)
    wo.parent = nb
    c2.objects.link(wo)
    cm.assign_mat(wo, cm.make_pbr_mat("RedPen", (0.78, 0.16, 0.16, 1.0), roughness=0.4))
    _pop_station(r2, f_hip, 1.0)

    # 3. EXPERIMENTACIÓN: dos macetas + bocina + ondas sonoras + 3 notas musicales ♪ + gradilla tubos
    c3 = _make_station_col("Station_3_Experimentacion")
    r3 = bpy.data.objects.new("S3_Root", None)
    c3.objects.link(r3)
    r3.location = (xs[2], 0.0, 0.0)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_PottedPlant", parent=r3, loc=(-0.44, 0.0, 0.0), scale=0.84)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_PottedPlant", parent=r3, loc=(0.36, 0.0, 0.0), scale=0.84)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_TestTubeRack", parent=r3, loc=(-0.82, 0.42, 0.0), scale=0.68)
    spk, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Speaker", parent=r3, loc=(0.82, 0.12, 0.0), scale=0.72)
    spk.rotation_euler = (0, 0, math.radians(-38))
    for ni in range(3):
        nt_o, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MusicalNote", parent=r3, loc=(0.64 - ni * 0.18, -0.05, 0.56 + ni * 0.14), scale=0.40)
        for fi in range(f_exp, f_count + 1, 14):
            phase = ((fi - f_exp) + ni * 5) % 28
            cm.kf_loc(nt_o, fi, (0.64 - ni * 0.18, -0.05, 0.52 + ni * 0.12 + math.sin(phase / 4.5) * 0.10))
    # 3 ondas sonoras pulsantes (cian/amarillo) saliendo de la bocina hacia la planta con música
    wave_mats = [
        cm.make_pbr_mat("WaveCyan", (0.04, 0.86, 1.0, 1.0), emission=(0.04, 0.86, 1.0, 1.0), emission_strength=2.2),
        cm.make_pbr_mat("WaveYellow", (0.98, 0.82, 0.10, 1.0), emission=(0.98, 0.82, 0.10, 1.0), emission_strength=2.2),
    ]
    for wi in range(3):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.18 + wi * 0.12, minor_radius=0.018,
            major_segments=28, minor_segments=10,
            location=(0.68 - wi * 0.08, -0.02, 0.36),
            rotation=(0, math.pi / 2, math.radians(-38)),
        )
        wv = bpy.context.active_object
        wv.parent = r3
        cm.assign_mat(wv, wave_mats[wi % 2])
        for fc in range(f_exp, f_count + 1, 14):
            phase = ((fc - f_exp) + wi * 5) % 28
            sc = 0.65 + 0.55 * (phase / 27.0)
            cm.kf_scale(wv, fc, (sc, sc, sc))
    _pop_station(r3, f_exp, 1.0)

    # 4. VALIDACIÓN: regla + tabla + gráfica + monito celebrando + MiniBot + flecha ciclo regreso
    c4 = _make_station_col("Station_4_Validacion")
    r4 = bpy.data.objects.new("S4_Root", None)
    c4.objects.link(r4)
    r4.location = (xs[3], 0.0, 0.0)
    rl, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Ruler", parent=r4, loc=(0.0, -0.52, 0.01), scale=0.86)
    rl.rotation_euler = (0, 0, 0.04)
    k4, k4c = cm.load_blend_collection(cm.HERO_BLEND, "Prop_StemKid", parent=r4, loc=(-0.86, -0.18, 0.0), scale=0.72)
    k4.rotation_euler = (0, 0, math.radians(-22))
    for nm_a, deg_a in (("Kid_ArmL", 130), ("Kid_ArmR", -130)):
        ka = cm.find_obj_by_prefix(k4c, nm_a)
        if ka:
            for fi in range(f_val, f_count + 1, 10):
                cm.kf_rot(ka, fi, (0, 0, math.radians(deg_a + (18 if (fi // 10) % 2 else -18))))
    b4, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", parent=r4, loc=(0.94, 0.18, 0.72), scale=0.62)
    for fi in range(f_val, f_count + 1, 10):
        cm.kf_loc(b4, fi, (0.94, 0.18, 0.72 + math.sin(fi / 5.0) * 0.10))
    dt_p = _add_card_plane("DataTableCard", 1.00, 0.70, (-0.30, 0.25, 0.45), (math.radians(52), 0, 0.06), cm.GEN_DIR / "plant_data_table_2k.png")
    dt_p.parent = r4
    ct_p = _add_card_plane("ChartCard", 0.94, 0.66, (0.38, 0.34, 0.56), (math.radians(52), 0, -0.10), cm.GEN_DIR / "plant_chart_2k.png")
    ct_p.parent = r4
    # Flecha curva de regreso: Validación -> Hipótesis (el método es un ciclo)
    cyc = bpy.data.curves.new("CycleBackArrow", type='CURVE')
    cyc.dimensions = '3D'
    cyc.bevel_depth = 0.025
    cs = cyc.splines.new('BEZIER')
    cpts = [(xs[3], 0.65, 1.08), (1.3, 1.1, 1.65), (xs[1], 0.65, 1.08)]
    cs.bezier_points.add(len(cpts) - 1)
    for bp, p in zip(cs.bezier_points, cpts):
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    cyc.bevel_factor_end = 0.0
    cyc.keyframe_insert(data_path="bevel_factor_end", frame=min(f_count - 2, f_val + 8))
    cyc.bevel_factor_end = 1.0
    cyc.keyframe_insert(data_path="bevel_factor_end", frame=f_count)
    cyc_obj = bpy.data.objects.new("CycleArrowObj", cyc)
    c4.objects.link(cyc_obj)
    cm.assign_mat(cyc_obj, cm.make_pbr_mat("CycleGold", (0.96, 0.76, 0.16, 1.0), roughness=0.3, emission=(0.96, 0.76, 0.16, 1.0), emission_strength=0.6))
    _pop_station(r4, f_val, 1.0)

    cm.setup_lighting_warm(center=(0.0, 0.0, 0.5), scale=1.45)

    # Cámara con Whip Pan corto sincronizado a las 4 estaciones
    cam, tgt = cm.make_camera(lens=42.0, fstop=4.5, loc=(xs[0], -3.6, 2.2), target=(xs[0], 0.0, 0.42))
    stops = [
        (1, xs[0], -3.55, 2.15, 0.42),
        (max(2, f_hip - 5), xs[0], -3.45, 2.05, 0.42),
        (f_hip + 2, xs[1], -3.35, 2.25, 0.35),
        (max(f_hip + 4, f_exp - 5), xs[1], -3.25, 2.15, 0.35),
        (f_exp + 2, xs[2] + 0.1, -3.75, 1.95, 0.42),
        (max(f_exp + 4, f_val - 5), xs[2] + 0.1, -3.65, 1.90, 0.42),
        (f_val + 2, xs[3], -3.85, 2.05, 0.48),
        (f_count, 0.35, -7.8, 3.65, 0.55),  # Plano amplio mostrando las 4 estaciones + ciclo regreso
    ]
    for f, cx, cy, cz, tz in stops:
        cm.kf_loc(cam, f, (cx, cy, cz))
        cm.kf_loc(tgt, f, (cx if f < f_count else 1.1, 0.0, tz))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
