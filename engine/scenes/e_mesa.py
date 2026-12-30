#!/usr/bin/env python3
"""
engine/scenes/e_mesa.py — Escena E:
  "En el mundo del conocimiento, esa brújula es el método científico."
  La rosa de los vientos se asienta sobre una mesa de laboratorio de madera PBR cálida
  mientras emergen las 4 estaciones del ciclo y la cámara orbita 30° alrededor de un Empty pivote.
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


def make_wood_table_mat():
    mat = cm.make_pbr_mat("LabWoodTable", (0.76, 0.56, 0.34, 1.0), roughness=0.40, coat=0.20)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    diff = cm.TEX_DIR / "wood_table_diff.jpg"
    rough = cm.TEX_DIR / "wood_table_rough.jpg"
    nor = cm.TEX_DIR / "wood_table_nor.jpg"
    if diff.exists():
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(str(diff), check_existing=True)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MIX'
        tint.inputs["Factor"].default_value = 0.52
        tint.inputs["B"].default_value = (0.86, 0.68, 0.44, 1.0)
        nt.links.new(td.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], bsdf.inputs["Base Color"])
    if rough.exists():
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = bpy.data.images.load(str(rough), check_existing=True)
        tr.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    if nor.exists():
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(nor), check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.5
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _add_rose_disc(name, r, z, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs = 48
    vs = [bm.verts.new((math.cos(2 * math.pi * i / segs) * r, math.sin(2 * math.pi * i / segs) * r, 0)) for i in range(segs)]
    f = bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new("UVMap")
    for lp in f.loops:
        co = lp.vert.co
        lp[uvl].uv = (0.5 + co.x / (2 * r), 0.5 + co.y / (2 * r))
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = (0, 0, z)
    bpy.context.collection.objects.link(o)
    cm.assign_mat(o, mat)
    return o


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 116)))
    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_studio_warm()
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    # Mesa de laboratorio de madera roble miel PBR + fondo real de salón STEM
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.15))
    table = bpy.context.active_object
    table.scale = (10.5, 8.5, 0.30)
    cm.assign_mat(table, cm.make_rich_oak_desk_mat("E_OakDesk"))
    cm.add_lab_backdrop(width=18.0, y_wall=3.6, z_base=-0.2)

    # Rosa de los vientos en el centro que cede protagonismo a los 4 puntos del ciclo
    rose_mat = cm.make_image_mat("LabRoseMat", cm.GEN_DIR / "compass_rose_2k.png", roughness=0.42)
    rose = _add_rose_disc("LabCompassRose", 1.15, 0.012, rose_mat)
    cm.kf_rot(rose, 1, (0, 0, -0.35))
    cm.kf_rot(rose, f_count, (0, 0, 0.12))
    cm.set_bezier_ease(rose, 'BEZIER', 'EASE_IN_OUT')

    # Aro de ciclo de latón alrededor de la rosa
    bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.04, major_segments=64, minor_segments=14, location=(0, 0, 0.03))
    ring = bpy.context.active_object
    cm.assign_mat(ring, cm.make_pbr_mat("CycleBrass", (0.82, 0.62, 0.24, 1.0), metallic=0.95, roughness=0.22))
    cm.smooth(ring)

    # Triple de elementos (16+ props high-poly) alrededor de la rosa + 2 monitos animados!
    stations = [
        ("Prop_Magnifier", (-1.52, -0.10, 0.12), 0.62, (0, 0, 0.45)),
        ("Prop_Notebook", (-0.10, 1.60, 0.01), 0.64, (0, 0, -0.12)),
        ("Prop_PottedPlant", (1.42, 0.08, 0.01), 0.72, (0, 0, 0.0)),
        ("Prop_Ruler", (0.05, -1.86, 0.02), 0.72, (0, 0, 0.15)),
        ("Prop_BookStack", (-1.75, 1.25, 0.01), 0.72, (0, 0, 0.28)),
        ("Prop_TestTubeRack", (1.65, 1.32, 0.01), 0.82, (0, 0, -0.35)),
        ("Prop_Pencil", (-1.22, -1.45, 0.01), 0.78, (0, 0, 0.55)),
        ("Prop_AtomModel", (1.58, -1.38, 0.01), 0.66, (0, 0, 0.22)),
        ("Prop_Globe", (-2.25, -0.95, 0.01), 0.72, (0, 0, 0.30)),
        ("Prop_DeskLamp", (2.35, 0.72, 0.01), 0.88, (0, 0, 0.35)),
        ("Prop_PencilCup", (-2.15, 0.42, 0.01), 0.76, (0, 0, 0.20)),
        ("Prop_Beaker", (1.92, -0.58, 0.01), 0.72, (0, 0, -0.12)),
        ("Prop_PetriDish", (-0.82, -1.78, 0.01), 0.76, (0, 0, 0.40)),
        ("Prop_StickyCluster", (0.98, -1.72, 0.01), 0.72, (0, 0, -0.18)),
    ]
    for idx, (col_name, loc, scl, rot) in enumerate(stations):
        obj, _ = cm.load_blend_collection(cm.HERO_BLEND, col_name, loc=loc, scale=scl)
        obj.rotation_euler = rot
        f0 = 1 + int(f_count * (0.08 + idx * 0.07))
        cm.kf_scale(obj, 1, (0.001, 0.001, 0.001))
        cm.kf_scale(obj, f0, (0.001, 0.001, 0.001))
        cm.kf_scale(obj, min(f_count, f0 + 12), (scl, scl, scl))
        cm.set_bezier_ease(obj, 'BEZIER', 'EASE_OUT')

    # Monitos animados saludando desde el borde trasero de la mesa
    kid, kcol = cm.load_blend_collection(cm.HERO_BLEND, "Prop_StemKid", loc=(-0.95, 2.25, 0.01), scale=0.88)
    karm = cm.find_obj_by_prefix(kcol, "Kid_ArmR")
    if karm:
        for fi in range(1, f_count + 1, 12):
            cm.kf_rot(karm, fi, (0, 0, math.radians(-115 if (fi // 12) % 2 else -75)))
    bot, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_MiniBot", loc=(0.95, 2.15, 0.78), scale=0.76)
    for fi in range(1, f_count + 1, 16):
        cm.kf_loc(bot, fi, (0.95, 2.15, 0.78 + math.sin(fi / 8.0) * 0.10))

    cm.setup_lighting_warm(center=(0, 0, 0.3), scale=1.2)

    # Camera Orbit de 30° usando un Empty como pivote
    pivot = bpy.data.objects.new("OrbitPivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = (0, 0, 0.1)
    cam, _ = cm.make_camera(lens=35.0, fstop=4.5, loc=(0.0, -6.2, 4.9), target=(0, 0, 0.15))
    cam.parent = pivot
    cm.kf_rot(pivot, 1, (0, 0, math.radians(-15)))
    cm.kf_rot(pivot, f_count, (0, 0, math.radians(15)))
    cm.set_bezier_ease(pivot, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
