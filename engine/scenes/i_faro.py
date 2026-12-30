#!/usr/bin/env python3
"""
engine/scenes/i_faro.py — Escena I:
  "para no perderse en la oscuridad de los rumores y suposiciones"
  Barco de vela real entre niebla rodeado de globos de mensaje con '?';
  el haz giratorio del faro los disipa (dissolve con Noise Texture) y revela la costa.
  Crane Up final.
"""
import argparse
import json
import math
import random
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


def make_dissolve_bubble_mat(name, img_path, f_start, f_end):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    cm.set_bsdf_input(bsdf, ["Roughness"], 0.65)
    cm.set_bsdf_input(bsdf, ["Emission Strength"], 0.65)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])

    # Noise dissolve multiplicado por el alfa del globo
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.08
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[0].keyframe_insert(data_path="position", frame=f_start)
    ramp.color_ramp.elements[0].position = 0.92
    ramp.color_ramp.elements[0].keyframe_insert(data_path="position", frame=f_end)

    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
    nt.links.new(ramp.outputs["Color"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        if hasattr(mat, attr):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
    return mat


def _uv_bubble(name, sz, loc, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v1 = bm.verts.new((-sz / 2, -sz / 2, 0))
    v2 = bm.verts.new((sz / 2, -sz / 2, 0))
    v3 = bm.verts.new((sz / 2, sz / 2, 0))
    v4 = bm.verts.new((-sz / 2, sz / 2, 0))
    f = bm.faces.new((v1, v2, v3, v4))
    uvl = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uvl].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.collection.objects.link(o)
    cm.assign_mat(o, mat)
    return o


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 118)))
    rng = random.Random(404)

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.setup_world_night(bg_strength=0.38, refl_strength=0.22)
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)

    # Mar oscuro con Ocean Modifier ligero
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 8.0, 0.0))
    sea = bpy.context.active_object
    om = sea.modifiers.new("Ocean", type='OCEAN')
    om.geometry_mode = 'GENERATE'
    om.resolution = 8
    om.spatial_size = 34
    om.choppiness = 0.9
    om.wave_scale = 0.65
    om.time = 2.0
    om.keyframe_insert(data_path="time", frame=1)
    om.time = 5.0
    om.keyframe_insert(data_path="time", frame=f_count)
    cm.assign_mat(sea, cm.make_pbr_mat("I_DarkSea", (0.004, 0.016, 0.044, 1.0), metallic=0.14, roughness=0.12))

    # Campo estelar nocturno + 2 islotes costeros con luces cálidas
    cm.add_starfield_sky(90, y_min=18.0, y_max=32.0, z_min=2.5, z_max=16.0)
    rk_mat = cm.make_pbr_mat("IsletRock", (0.12, 0.15, 0.20, 1.0), roughness=0.88)
    cb_glow = cm.make_pbr_mat("CabinLight", (1.0, 0.82, 0.40, 1.0), emission=(1.0, 0.82, 0.40, 1.0), emission_strength=2.6)
    for ix, iy, isz in [(-5.4, 14.0, 1.4), (6.2, 13.5, 1.2)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=isz, location=(ix, iy, -0.4))
        il = bpy.context.active_object; il.scale = (1.6, 1.1, 0.72); cm.assign_mat(il, rk_mat)
        bpy.ops.mesh.primitive_cube_add(size=0.22, location=(ix, iy - 0.2, 0.58))
        cb = bpy.context.active_object; cm.assign_mat(cb, cb_glow)

    # Barco de vela mecido suavemente con monito STEMKid en cubierta
    boat, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Sailboat", loc=(-0.55, 0.0, 0.0), scale=0.96)
    cm.load_blend_collection(cm.HERO_BLEND, "Prop_StemKid", parent=boat, loc=(0.0, -0.45, 0.36), scale=0.62)
    for fi in range(1, f_count + 1, 14):
        t = fi / float(args.fps)
        cm.kf_rot(boat, fi, (math.sin(t * 1.4) * 0.05, math.cos(t * 1.1) * 0.07, 0.32))

    # Faro real sobre roca al fondo a la derecha
    lh, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Lighthouse", loc=(3.2, 8.2, 0.0), scale=1.05)
    beam_piv = bpy.data.objects.new("LighthouseSweep", None)
    bpy.context.collection.objects.link(beam_piv)
    beam_piv.location = (3.2, 8.2, 4.55)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.10, radius2=1.85, depth=13.0, location=(-6.5, 0, 0), rotation=(0, -math.pi / 2, 0))
    bm = bpy.context.active_object
    bm.parent = beam_piv
    cm.assign_mat(bm, cm.make_pbr_mat("LH_VolCone", (1.0, 0.88, 0.48, 1.0), alpha=0.16, emission=(1.0, 0.86, 0.44, 1.0), emission_strength=2.2))
    cm.kf_rot(beam_piv, 1, (0, 0, math.radians(-12)))
    cm.kf_rot(beam_piv, f_count // 2, (0, 0, math.radians(38)))
    cm.kf_rot(beam_piv, f_count, (0, 0, math.radians(22)))
    cm.set_bezier_ease(beam_piv, 'BEZIER', 'EASE_IN_OUT')

    # Spot Light cálido real saliendo del faro hacia el barco
    cm.add_light("LH_RealSpot", 'SPOT', (3.2, 8.2, 4.55), 14000, (1.0, 0.88, 0.56), size=0.6, target=(-0.55, 0.0, 1.2), spot_deg=34)

    # 14 globos de rumor '?' más pequeños que flotan con drift y se disuelven por Noise Texture
    bub_img = cm.GEN_DIR / "rumor_bubble_q.png"
    for bi in range(14):
        bx = rng.uniform(-2.8, 2.0)
        by = rng.uniform(-0.8, 3.8)
        bz = rng.uniform(0.9, 4.0)
        f_dis = max(8, int(f_count * (0.22 + bi * 0.048)))
        bmat = make_dissolve_bubble_mat(f"RumorBub_{bi}", bub_img, f_dis, min(f_count, f_dis + 16))
        bo = _uv_bubble(f"Rumor_{bi}", rng.uniform(0.55, 0.85), (bx, by, bz), bmat)
        cm.kf_loc(bo, 1, (bx, by, bz))
        cm.kf_loc(bo, f_count, (bx + rng.uniform(-0.4, 0.4), by + 0.3, bz + rng.uniform(0.3, 0.9)))
        cm.set_bezier_ease(bo, 'BEZIER', 'EASE_IN_OUT')

    cm.setup_lighting_cool(center=(0.2, 2.0, 1.4), scale=1.2)
    cam, tgt = cm.make_camera(lens=35.0, fstop=3.6, loc=(-1.2, -7.8, 1.9), target=(0.4, 2.0, 1.6))
    # Crane Up final revelando la costa y el faro
    cm.kf_loc(cam, 1, (-1.2, -7.8, 1.9))
    cm.kf_loc(cam, f_count, (-0.4, -8.8, 5.2))
    cm.kf_loc(tgt, f_count, (0.8, 4.5, 2.1))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')

    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
