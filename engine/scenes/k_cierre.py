#!/usr/bin/env python3
"""
engine/scenes/k_cierre.py — Escena K (RESTAURADO del v2 favorito del usuario):
  Ensamblaje del emblema dorado/cian JovenSTEM sobre piso obsidiana oscuro reflejante
  con fundido radial al cielo nebuloso azul noche, 2 aros concéntricos luminosos en el
  pedestal y 28 esferas bokeh doradas y cian flotando suavemente.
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


def _make_emission(name, color, strength=3.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def _make_fading_floor(z_pos=-0.8):
    bpy.ops.mesh.primitive_plane_add(size=46.0, location=(0, 0, z_pos))
    fl = bpy.context.active_object
    mat = bpy.data.materials.new("K_ObsidianFloor")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    cm.set_bsdf_input(bsdf, ["Base Color"], (0.005, 0.011, 0.026, 1.0))
    cm.set_bsdf_input(bsdf, ["Metallic"], 0.16)
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.16)
    cm.set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], 0.25)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MULTIPLY'
    my = nt.nodes.new("ShaderNodeMath"); my.operation = 'MULTIPLY'
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'ADD'
    ms = nt.nodes.new("ShaderNodeMath"); ms.operation = 'SQRT'
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 4.2
    fade.inputs["From Max"].default_value = 12.5
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    fade.clamp = True
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], mx.inputs[0]); nt.links.new(sep.outputs["X"], mx.inputs[1])
    nt.links.new(sep.outputs["Y"], my.inputs[0]); nt.links.new(sep.outputs["Y"], my.inputs[1])
    nt.links.new(mx.outputs["Value"], ma.inputs[0]); nt.links.new(my.outputs["Value"], ma.inputs[1])
    nt.links.new(ma.outputs["Value"], ms.inputs[0]); nt.links.new(ms.outputs["Value"], fade.inputs["Value"])
    nt.links.new(fade.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        if hasattr(mat, attr):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
    cm.assign_mat(fl, mat)


def _pop_in(obj, f0, dur=16):
    f0 = max(1, int(f0))
    if f0 > 1:
        cm.kf_scale(obj, 1, (0.001, 0.001, 0.001))
    cm.kf_scale(obj, f0, (0.001, 0.001, 0.001))
    cm.kf_scale(obj, f0 + int(dur * 0.72), (1.12, 1.12, 1.12))
    cm.kf_scale(obj, f0 + dur, (1.0, 1.0, 1.0))
    cm.set_bezier_ease(obj, 'BEZIER', 'EASE_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(24, int(spec.get("frame_count", 162)))
    rng = random.Random(4207)

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_night(bg_strength=0.68, refl_strength=0.28)
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    _make_fading_floor(z_pos=-0.8)

    gold_mat = cm.make_pbr_mat("FinaleGold", (1.0, 0.76, 0.18, 1.0), metallic=1.0, roughness=0.16, coat=0.28)
    metal_rough = cm.TEX_DIR / "metal_rough.jpg"
    if metal_rough.exists():
        nt = gold_mat.node_tree
        im = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(metal_rough), check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        im.image = img
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.10
        mr.inputs["To Max"].default_value = 0.28
        nt.links.new(im.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], nt.nodes.get("Principled BSDF").inputs["Roughness"])
    cyan_em = _make_emission("FinaleCyan", (0.0, 0.84, 1.0, 1.0), 3.0)
    gold_em = _make_emission("FinaleGoldEm", (1.0, 0.72, 0.06, 1.0), 2.6)

    # Emblema dorado/cian JovenSTEM ensamblándose
    emblem_piv = bpy.data.objects.new("FinaleEmblem", None)
    bpy.context.collection.objects.link(emblem_piv)
    emblem_piv.location = (0.0, 0.0, 2.2)
    cm.kf_rot(emblem_piv, 1, (math.radians(78), 0, -0.5))
    cm.kf_rot(emblem_piv, f_count, (math.radians(82), 0, 1.15))
    cm.set_bezier_ease(emblem_piv, 'BEZIER', 'EASE_IN_OUT')

    bpy.ops.mesh.primitive_torus_add(major_radius=1.88, minor_radius=0.22, major_segments=64, minor_segments=28)
    t1 = bpy.context.active_object
    t1.parent = emblem_piv
    cm.assign_mat(t1, gold_mat); cm.smooth(t1); _pop_in(t1, 1, 16)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.36, minor_radius=0.065, major_segments=6, minor_segments=16)
    t2 = bpy.context.active_object
    t2.parent = emblem_piv
    cm.assign_mat(t2, cyan_em); _pop_in(t2, 9, 16)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.68)
    gem = bpy.context.active_object
    gem.parent = emblem_piv
    cm.assign_mat(gem, gold_mat); _pop_in(gem, 17, 16)

    # 2 aros concéntricos luminosos en el pedestal oscuro
    for r_ped, pmat in ((1.65, cyan_em), (2.45, gold_em)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r_ped, minor_radius=0.028, major_segments=64, minor_segments=12, location=(0.0, 0.0, -0.77))
        cm.assign_mat(bpy.context.active_object, pmat)

    # 28 bokeh esferas doradas y cian flotando
    for bi in range(28):
        bx = rng.uniform(-4.8, 4.8)
        by = rng.uniform(-2.6, 5.2)
        bz = rng.uniform(-0.3, 6.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=rng.uniform(0.032, 0.082), location=(bx, by, bz))
        bk = bpy.context.active_object
        cm.assign_mat(bk, gold_em if bi % 2 == 0 else cyan_em)
        cm.smooth(bk)
        cm.kf_loc(bk, 1, (bx, by, bz))
        cm.kf_loc(bk, f_count, (bx, by, bz + rng.uniform(1.0, 2.8)))

    cm.add_light("W4_Key", 'AREA', (-4.2, -6.0, 6.2), 1450, (1.0, 0.88, 0.62), size=5.0, target=(0, 0, 2.2))
    cm.add_light("W4_Rim", 'AREA', (4.8, 4.5, 4.2), 1020, (0.08, 0.82, 1.0), size=4.0, target=(0, 0, 2.2), glossy=False)
    cm.add_light("W4_Fill", 'POINT', (0, -4.8, 1.2), 360, (1.0, 0.82, 0.42), size=2.0)

    cam, tgt = cm.make_camera(lens=34.0, fstop=3.2, loc=(0.0, -11.2, 1.55), target=(0.0, 0.0, 1.45))
    cm.kf_loc(cam, 1, (0.0, -11.2, 1.55))
    cm.kf_loc(cam, f_count, (0.6, -9.8, 2.05))
    cm.kf_loc(tgt, f_count, (0.0, 0.0, 1.55))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
