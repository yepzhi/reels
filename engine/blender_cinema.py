#!/usr/bin/env python3
"""
Blender 5.0.1 3D Cinema Builder — EEVEE Next (Radeon 890M) + Poly Haven CC0 HDRIs/PBR (1080×1920 vertical).
Construye 4 mundos 3D PBR reales a lo largo del eje Y y anima un vuelo cinematográfico de cámara
con profundidad de campo (DoF), iluminación HDRI real nocturna/estudio, océano con micro-ondas de ruido,
luna con textura rocosa de cráteres, brújula de oro cepillado y cristal transparente, núcleo holográfico
con neones saturados (sin clippear a blanco), prisma de cristal biselado y emblema dorado JovenSTEM.

Uso:
  blender -b --factory-startup --python engine/blender_cinema.py -- \
    --spec /ruta/spec.json --out /ruta/raw_3d.mp4 --fps 30 --samples 32 [--test-frame 45]
"""
import argparse
import json
import math
import random
import sys
import warnings
from pathlib import Path

import bpy
from mathutils import Vector

warnings.filterwarnings("ignore", category=DeprecationWarning)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "engine" / "assets"
HDRI_NIGHT = ASSETS_DIR / "hdris" / "night_sky.hdr"
HDRI_STUDIO = ASSETS_DIR / "hdris" / "studio_gold.hdr"
TEX_MOON_DIFF = ASSETS_DIR / "textures" / "moon_diff.jpg"
TEX_MOON_NOR = ASSETS_DIR / "textures" / "moon_nor.jpg"
TEX_METAL_ROUGH = ASSETS_DIR / "textures" / "metal_rough.jpg"


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--res-scale", type=int, default=100)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_bsdf_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def make_pbr_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.35,
                 transmission=0.0, ior=1.45, emission=None, emission_strength=0.0,
                 alpha=1.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, ["Base Color"], color)
        set_bsdf_input(bsdf, ["Metallic"], metallic)
        set_bsdf_input(bsdf, ["Roughness"], roughness)
        set_bsdf_input(bsdf, ["IOR"], ior)
        set_bsdf_input(bsdf, ["Transmission Weight", "Transmission"], transmission)
        set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], coat)
        set_bsdf_input(bsdf, ["Alpha"], alpha)
        if emission is not None and emission_strength > 0.0:
            set_bsdf_input(bsdf, ["Emission Color", "Emission"], emission)
            set_bsdf_input(bsdf, ["Emission Strength"], emission_strength)
    if alpha < 0.99:
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            if hasattr(mat, attr):
                try:
                    setattr(mat, attr, val)
                except Exception:
                    pass
    return mat


def make_emission_mat(name, color=(0.0, 0.83, 1.0, 1.0), strength=2.8):
    mat = bpy.data.materials.new(name=name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_brushed_gold_mat(name="BrushedGold"):
    mat = make_pbr_mat(name, color=(0.98, 0.72, 0.16, 1.0), metallic=1.0, roughness=0.16, coat=0.25)
    if TEX_METAL_ROUGH.exists():
        try:
            nt = mat.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            img_node = nt.nodes.new("ShaderNodeTexImage")
            img = bpy.data.images.load(str(TEX_METAL_ROUGH), check_existing=True)
            img.colorspace_settings.name = 'Non-Color'
            img_node.image = img
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = 0.09
            mr.inputs["To Max"].default_value = 0.28
            nt.links.new(img_node.outputs["Color"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        except Exception:
            pass
    return mat


def make_ocean_mat():
    mat = make_pbr_mat("OceanWaterMat", color=(0.008, 0.042, 0.115, 1.0), metallic=0.32, roughness=0.075, ior=1.333, coat=0.4)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.58
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat, mp


def make_moon_mat():
    mat = make_pbr_mat("MoonMat", color=(0.94, 0.87, 0.72, 1.0), metallic=0.0, roughness=0.88,
                       emission=(1.0, 0.89, 0.66, 1.0), emission_strength=1.9)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.15

    if TEX_MOON_DIFF.exists():
        try:
            d_img = nt.nodes.new("ShaderNodeTexImage")
            d_img.image = bpy.data.images.load(str(TEX_MOON_DIFF), check_existing=True)
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (0.28, 0.25, 0.22, 1.0)
            ramp.color_ramp.elements[1].color = (1.0, 0.92, 0.76, 1.0)
            nt.links.new(d_img.outputs["Color"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
            nt.links.new(d_img.outputs["Color"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat
        except Exception:
            pass

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 6.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.34, 0.31, 0.27, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 0.91, 0.73, 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def smooth(obj):
    try:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()
    except Exception:
        pass


def add_light(name, ltype, loc, energy, color=(1, 1, 1), size=2.5, target=None, spot_deg=48.0):
    ld = bpy.data.lights.new(name=name, type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == 'AREA':
        ld.size = size
    elif ltype == 'POINT':
        ld.shadow_soft_size = size
    elif ltype == 'SPOT':
        ld.shadow_soft_size = size
        ld.spot_size = math.radians(spot_deg)
        ld.spot_blend = 0.55
    lo = bpy.data.objects.new(name=name, object_data=ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    if target is not None:
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo


def keyframe_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)


def keyframe_rot(obj, frame, rot):
    obj.rotation_euler = rot
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def keyframe_scale(obj, frame, scale):
    obj.scale = scale
    obj.keyframe_insert(data_path="scale", frame=frame)


def setup_world():
    world = bpy.data.worlds.new("CinemaWorld")
    bpy.context.scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    mix_cam = nt.nodes.new("ShaderNodeMixShader")
    lp = nt.nodes.new("ShaderNodeLightPath")

    # Background visible para cámara: cielo nocturno profundo + nebulosas/nubes suaves (CERO árboles)
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Strength"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    grad = nt.nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].position = 0.0
    grad.color_ramp.elements[0].color = (0.015, 0.048, 0.125, 1.0)
    grad.color_ramp.elements[1].position = 0.58
    grad.color_ramp.elements[1].color = (0.003, 0.009, 0.032, 1.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.8
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.60
    neb = nt.nodes.new("ShaderNodeValToRGB")
    neb.color_ramp.elements[0].position = 0.48
    neb.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    neb.color_ramp.elements[1].position = 0.82
    neb.color_ramp.elements[1].color = (0.06, 0.17, 0.36, 1.0)

    add_sky = nt.nodes.new("ShaderNodeMix")
    add_sky.data_type = 'RGBA'
    add_sky.blend_type = 'ADD'
    add_sky.inputs["Factor"].default_value = 0.85

    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], grad.inputs["Fac"])
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], neb.inputs["Fac"])
    nt.links.new(grad.outputs["Color"], add_sky.inputs["A"])
    nt.links.new(neb.outputs["Color"], add_sky.inputs["B"])
    nt.links.new(add_sky.outputs["Result"], bg_cam.inputs["Color"])

    # Background de reflejos (HDRI real CC0 para brillo metálico de lujo en oro, cristal y agua)
    bg_refl = nt.nodes.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = 0.65
    hdri_path = HDRI_STUDIO if HDRI_STUDIO.exists() else HDRI_NIGHT
    if hdri_path.exists():
        try:
            env = nt.nodes.new("ShaderNodeTexEnvironment")
            env.image = bpy.data.images.load(str(hdri_path), check_existing=True)
            nt.links.new(env.outputs["Color"], bg_refl.inputs["Color"])
        except Exception:
            bg_refl.inputs["Color"].default_value = (0.08, 0.18, 0.35, 1.0)
    else:
        bg_refl.inputs["Color"].default_value = (0.08, 0.18, 0.35, 1.0)

    nt.links.new(lp.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    nt.links.new(bg_refl.outputs["Background"], mix_cam.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])


def setup_render(scene, fps, samples, res_scale, out_path, test_frame=-1):
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (
            ("taa_render_samples", max(16, samples)),
            ("use_raytracing", True),
            ("use_shadows", True),
            ("use_bloom", True),
        ):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_scale
    scene.render.fps = fps

    # Color management AgX equilibrado para que el neón se vea saturado y NO blanco
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        try:
            scene.view_settings.view_transform = 'Filmic'
            scene.view_settings.look = 'High Contrast'
        except Exception:
            pass
    scene.view_settings.exposure = 0.15

    if test_frame >= 0:
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str(out_path)
    else:
        try:
            scene.render.image_settings.file_format = 'FFMPEG'
            scene.render.ffmpeg.format = 'MPEG4'
            scene.render.ffmpeg.codec = 'H264'
            scene.render.ffmpeg.constant_rate_factor = 'HIGH'
            scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
            scene.render.filepath = str(out_path)
        except Exception:
            frames_dir = Path(out_path).with_suffix("") / "frame_"
            frames_dir.parent.mkdir(parents=True, exist_ok=True)
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = str(frames_dir)


def build_world_1_ocean_compass(total_frames, f_end, rng):
    """World 1 (y=0): Océano 3D con olas animadas + luna texturizada + brújula de oro y cristal."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=64, size=56, location=(0, 5.0, -2.5))
    ocean = bpy.context.active_object
    ocean.name = "Ocean3D"
    ocean_mat, ocean_mp = make_ocean_mat()
    assign_mat(ocean, ocean_mat)
    smooth(ocean)

    # Animar micro-ondas en el shader del océano
    ocean_mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    ocean_mp.inputs["Location"].keyframe_insert(data_path="default_value", frame=1)
    ocean_mp.inputs["Location"].default_value = (3.8, -2.4, 0.6)
    ocean_mp.inputs["Location"].keyframe_insert(data_path="default_value", frame=max(2, f_end))

    tex = bpy.data.textures.new("OceanWaveTex", type='CLOUDS')
    tex.noise_scale = 2.8
    tex.noise_depth = 3
    wave_ctrl = bpy.data.objects.new("WaveController", None)
    bpy.context.collection.objects.link(wave_ctrl)
    disp = ocean.modifiers.new(name="Waves", type='DISPLACE')
    disp.texture = tex
    disp.texture_coords = 'OBJECT'
    disp.texture_coords_object = wave_ctrl
    disp.strength = 0.72
    keyframe_loc(wave_ctrl, 1, (0, 0, 0))
    keyframe_loc(wave_ctrl, max(2, f_end), (9.0, -4.8, 2.0))

    # Luna llena con textura rocosa de cráteres (sin ser disco blanco quemado)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=2.75, location=(-2.3, 21.5, 8.4))
    moon = bpy.context.active_object
    assign_mat(moon, make_moon_mat())
    smooth(moon)

    # Estrellas 3D sutiles
    star_mat = make_emission_mat("StarMat", (0.76, 0.90, 1.0, 1.0), strength=2.6)
    for _ in range(44):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=rng.uniform(0.04, 0.095),
                                             location=(rng.uniform(-16.0, 16.0), rng.uniform(16.0, 26.0), rng.uniform(2.5, 16.0)))
        assign_mat(bpy.context.active_object, star_mat)

    # Brújula hero 3D
    gold_mat = make_brushed_gold_mat("BrushedGold")
    obs_mat = make_pbr_mat("ObsidianDial", color=(0.015, 0.028, 0.068, 1.0), metallic=0.65, roughness=0.22, coat=0.4)
    glass_mat = make_pbr_mat("CompassCrystal", color=(0.76, 0.92, 1.0, 1.0), metallic=0.0, roughness=0.04, alpha=0.16, coat=0.9)
    ruby_mat = make_emission_mat("RubyNeedle", (1.0, 0.09, 0.16, 1.0), strength=3.4)
    plat_mat = make_pbr_mat("PlatinumNeedle", color=(0.86, 0.91, 0.98, 1.0), metallic=1.0, roughness=0.14)
    cyan_glow = make_emission_mat("CompassCyanGlow", (0.0, 0.80, 1.0, 1.0), strength=3.0)
    gold_glow = make_emission_mat("CompassGoldGlow", (1.0, 0.72, 0.04, 1.0), strength=3.2)

    root = bpy.data.objects.new("CompassHeroRoot", None)
    bpy.context.collection.objects.link(root)
    keyframe_rot(root, 1, (math.radians(66), math.radians(-10), math.radians(-14)))
    keyframe_rot(root, max(2, f_end // 2), (math.radians(74), math.radians(6), math.radians(6)))
    keyframe_rot(root, max(3, f_end), (math.radians(68), math.radians(10), math.radians(20)))
    keyframe_loc(root, 1, (0.0, 0.0, 0.85))
    keyframe_loc(root, max(2, f_end // 2), (0.0, 0.0, 1.38))
    keyframe_loc(root, max(3, f_end), (0.0, 0.0, 1.12))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.84, minor_radius=0.22, major_segments=64, minor_segments=28)
    bezel = bpy.context.active_object
    bezel.parent = root
    assign_mat(bezel, gold_mat)
    smooth(bezel)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.56, minor_radius=0.048, major_segments=64, minor_segments=16, location=(0, 0, 0.14))
    glow_ring = bpy.context.active_object
    glow_ring.parent = root
    assign_mat(glow_ring, cyan_glow)
    smooth(glow_ring)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.74, depth=0.34, location=(0, 0, -0.10))
    dial = bpy.context.active_object
    dial.parent = root
    assign_mat(dial, obs_mat)
    smooth(dial)

    # 12 marcas cardinales / rosa de los vientos
    for ai in range(12):
        rad = math.radians(ai * 30)
        is_north = ai == 0
        is_card = ai % 3 == 0
        r_pos = 1.24 if is_card else 1.34
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.sin(rad) * r_pos, math.cos(rad) * r_pos, 0.16))
        mark = bpy.context.active_object
        mark.scale = (0.09, 0.30, 0.08) if is_north else ((0.065, 0.22, 0.06) if is_card else (0.035, 0.10, 0.04))
        mark.rotation_euler = (0, 0, -rad)
        mark.parent = root
        assign_mat(mark, gold_glow if is_north else cyan_glow)

    needle_piv = bpy.data.objects.new("CompassNeedlePivot", None)
    bpy.context.collection.objects.link(needle_piv)
    needle_piv.parent = root
    needle_piv.location = (0, 0, 0.22)
    for ang_f, deg in [(1, -78), (int(f_end * 0.22), 34), (int(f_end * 0.42), -18), (int(f_end * 0.65), 8), (max(5, f_end), 0)]:
        keyframe_rot(needle_piv, max(1, ang_f), (0, 0, math.radians(deg)))

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, depth=1.30, location=(0, 0.65, 0), rotation=(-math.pi / 2, 0, 0))
    nn = bpy.context.active_object
    nn.scale = (1.0, 0.34, 1.0)
    nn.parent = needle_piv
    assign_mat(nn, ruby_mat)

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, depth=1.30, location=(0, -0.65, 0), rotation=(math.pi / 2, 0, 0))
    ns = bpy.context.active_object
    ns.scale = (1.0, 0.34, 1.0)
    ns.parent = needle_piv
    assign_mat(ns, plat_mat)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.20, location=(0, 0, 0.05))
    cap = bpy.context.active_object
    cap.parent = needle_piv
    assign_mat(cap, gold_mat)
    smooth(cap)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.60, depth=0.03, location=(0, 0, 0.32))
    lens = bpy.context.active_object
    lens.parent = root
    assign_mat(lens, glass_mat)
    smooth(lens)

    add_light("W1_MoonKey", 'AREA', (-4.5, 8.5, 9.0), 820, (1.0, 0.88, 0.64), size=6.5, target=(0, 0, 1.2))
    add_light("W1_CyanRim", 'AREA', (5.0, -3.5, 5.0), 540, (0.08, 0.78, 1.0), size=5.0, target=(0, 0, 1.2))
    add_light("W1_WarmFill", 'POINT', (-3.4, -4.5, 1.6), 180, (1.0, 0.70, 0.22), size=2.4)


def build_world_2_science_core(x_base, f_start, f_end, rng):
    """World 2 (x=80): Núcleo Holográfico Científico aislado con neón saturado."""
    core_mat = make_pbr_mat("CoreGlass", color=(0.04, 0.45, 0.95, 1.0), metallic=0.35, roughness=0.10, coat=1.0,
                            emission=(0.02, 0.60, 1.0, 1.0), emission_strength=1.9)
    gold_em = make_emission_mat("GyroGold", (1.0, 0.68, 0.02, 1.0), strength=2.8)
    cyan_em = make_emission_mat("GyroCyan", (0.0, 0.82, 1.0, 1.0), strength=3.0)
    violet_em = make_emission_mat("GyroViolet", (0.58, 0.16, 1.0, 1.0), strength=2.8)
    green_em = make_emission_mat("NodeGreen", (0.06, 0.92, 0.48, 1.0), strength=2.8)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.02, location=(x_base, 0.0, 1.8))
    core = bpy.context.active_object
    assign_mat(core, core_mat)
    smooth(core)
    keyframe_scale(core, f_start, (0.92, 0.92, 0.92))
    keyframe_scale(core, (f_start + f_end) // 2, (1.10, 1.10, 1.10))
    keyframe_scale(core, f_end, (0.96, 0.96, 0.96))

    ring_specs = [
        (1.86, 0.085, cyan_em, (0.5, 0.2, 0), (3.8, 2.2, 1.4)),
        (2.46, 0.070, gold_em, (1.1, -0.4, 0.3), (-2.6, 3.1, 1.8)),
        (3.08, 0.060, violet_em, (-0.8, 0.9, 0.2), (1.9, -2.5, 3.6)),
    ]
    for rad, minor, mat, r0, r1 in ring_specs:
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=minor, major_segments=72, minor_segments=20, location=(x_base, 0.0, 1.8))
        rg = bpy.context.active_object
        assign_mat(rg, mat)
        smooth(rg)
        keyframe_rot(rg, f_start, r0)
        keyframe_rot(rg, f_end, (r0[0] + r1[0], r0[1] + r1[1], r0[2] + r1[2]))

    orb_piv = bpy.data.objects.new("ScienceNodesPivot", None)
    bpy.context.collection.objects.link(orb_piv)
    orb_piv.location = (x_base, 0.0, 1.8)
    keyframe_rot(orb_piv, f_start, (0.15, 0.0, 0.0))
    keyframe_rot(orb_piv, f_end, (0.28, 0.12, math.pi * 1.4))

    for i, nm in enumerate((cyan_em, gold_em, green_em, violet_em)):
        ang = i * (math.pi / 2.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.30,
                                             location=(math.cos(ang) * 2.6, math.sin(ang) * 2.6, math.sin(ang * 2) * 0.45))
        nd = bpy.context.active_object
        nd.parent = orb_piv
        assign_mat(nd, nm)
        smooth(nd)

    for pi in range(34):
        px = x_base + rng.uniform(-5.0, 5.0)
        py = rng.uniform(-3.8, 5.0)
        pz = rng.uniform(-1.0, 5.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.04, 0.095), location=(px, py, pz))
        sp = bpy.context.active_object
        assign_mat(sp, cyan_em if pi % 3 != 0 else gold_em)
        smooth(sp)
        keyframe_loc(sp, f_start, (px, py, pz))
        keyframe_loc(sp, f_end, (px + rng.uniform(-0.8, 0.8), py, pz + rng.uniform(1.0, 2.8)))

    add_light("W2_Key", 'AREA', (x_base - 5, -6.0, 5.5), 620, (0.20, 0.80, 1.0), size=4.5, target=(x_base, 0.0, 1.8))
    add_light("W2_Rim", 'AREA', (x_base + 5, 5.0, 4.0), 580, (1.0, 0.72, 0.18), size=4.0, target=(x_base, 0.0, 1.8))


def build_world_3_crystal_prism(x_base, f_start, f_end, rng):
    """World 3 (x=160): Prisma de cristal biselado aislado separando caos rojo de 3 haces neón."""
    prism_mat = make_pbr_mat("PrismGlass", color=(0.55, 0.88, 1.0, 1.0), metallic=0.18, roughness=0.04,
                             alpha=0.40, ior=1.54, coat=1.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=1.90, depth=3.2, location=(x_base, 0.0, 1.8), rotation=(math.pi / 2, 0, math.pi / 6))
    prism = bpy.context.active_object
    bev = prism.modifiers.new("Bevel", type='BEVEL')
    bev.width = 0.07
    bev.segments = 3
    assign_mat(prism, prism_mat)
    smooth(prism)
    keyframe_rot(prism, f_start, (math.pi / 2, -0.35, math.pi / 6))
    keyframe_rot(prism, f_end, (math.pi / 2, 0.40, math.pi / 6 + 1.15))

    chaos_mat = make_pbr_mat("ChaosRed", color=(0.95, 0.08, 0.14, 1.0), metallic=0.65, roughness=0.24,
                             emission=(1.0, 0.06, 0.12, 1.0), emission_strength=2.2)
    for _ in range(10):
        lx = x_base + rng.uniform(-5.4, -2.1)
        ly = rng.uniform(-1.8, 1.8)
        lz = rng.uniform(0.3, 3.6)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.18, 0.34), location=(lx, ly, lz))
        co = bpy.context.active_object
        assign_mat(co, chaos_mat)
        smooth(co)
        keyframe_rot(co, f_start, (0, 0, 0))
        keyframe_rot(co, f_end, (rng.uniform(2, 5), rng.uniform(2, 5), 0))
        keyframe_loc(co, f_start, (lx, ly, lz))
        keyframe_loc(co, f_end, (lx + 0.5, ly, lz + rng.uniform(-0.7, 0.7)))

    beam_specs = [
        ((1.0, 0.72, 0.02, 1.0), 0.78),
        ((0.0, 0.84, 1.0, 1.0), 0.0),
        ((0.04, 0.94, 0.48, 1.0), -0.78),
    ]
    for col, z_off in beam_specs:
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.095, depth=6.2, location=(x_base + 3.8, 0.0, 1.8 + z_off), rotation=(0, math.pi / 2, 0))
        bm = bpy.context.active_object
        assign_mat(bm, make_emission_mat(f"Beam_{z_off}", col, strength=3.2))
        smooth(bm)

    add_light("W3_Spot", 'SPOT', (x_base - 3.5, -6.0, 6.2), 1200, (1.0, 0.92, 0.82), size=2.2, target=(x_base, 0.0, 1.8), spot_deg=48)
    add_light("W3_CyanRim", 'AREA', (x_base + 4.8, -4.5, 2.5), 540, (0.08, 0.82, 1.0), size=3.5, target=(x_base, 0.0, 1.8))


def build_world_4_gold_finale(x_base, f_start, f_end, rng):
    """World 4 (x=240): Emblema dorado JovenSTEM aislado con reflejos de estudio."""
    gold_mat = make_brushed_gold_mat("FinaleGold")
    cyan_em = make_emission_mat("FinaleCyan", (0.0, 0.84, 1.0, 1.0), strength=3.0)
    gold_em = make_emission_mat("FinaleGoldEm", (1.0, 0.72, 0.06, 1.0), strength=2.6)

    emblem_piv = bpy.data.objects.new("FinaleEmblem", None)
    bpy.context.collection.objects.link(emblem_piv)
    emblem_piv.location = (x_base, 0.0, 2.4)
    keyframe_rot(emblem_piv, f_start, (math.radians(78), 0, -0.5))
    keyframe_rot(emblem_piv, f_end, (math.radians(82), 0, 1.25))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.88, minor_radius=0.22, major_segments=64, minor_segments=28)
    t1 = bpy.context.active_object
    t1.parent = emblem_piv
    assign_mat(t1, gold_mat)
    smooth(t1)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.36, minor_radius=0.065, major_segments=6, minor_segments=16)
    t2 = bpy.context.active_object
    t2.parent = emblem_piv
    assign_mat(t2, cyan_em)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.68)
    gem = bpy.context.active_object
    gem.parent = emblem_piv
    assign_mat(gem, gold_mat)

    for bi in range(28):
        bx = x_base + rng.uniform(-4.8, 4.8)
        by = rng.uniform(-3.0, 5.0)
        bz = rng.uniform(-1.0, 6.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=rng.uniform(0.06, 0.14), location=(bx, by, bz))
        bk = bpy.context.active_object
        assign_mat(bk, gold_em if bi % 2 == 0 else cyan_em)
        smooth(bk)
        keyframe_loc(bk, f_start, (bx, by, bz))
        keyframe_loc(bk, f_end, (bx, by, bz + rng.uniform(1.2, 3.0)))

    add_light("W4_Key", 'AREA', (x_base - 4.2, -6.0, 6.2), 950, (1.0, 0.88, 0.62), size=5.0, target=(x_base, 0.0, 2.4))
    add_light("W4_Rim", 'AREA', (x_base + 4.8, 4.5, 4.2), 680, (0.08, 0.82, 1.0), size=4.0, target=(x_base, 0.0, 2.4))


def aim_camera(cam, target_empty, frame, cam_loc, target_loc):
    keyframe_loc(cam, frame, cam_loc)
    keyframe_loc(target_empty, frame, target_loc)


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    dur = max(6.0, float(spec.get("duration", 48.0)))
    fps = int(args.fps or spec.get("fps", 30))
    total_frames = max(2, int(round(dur * fps)))

    acts = spec.get("acts") or [0.0, dur * 0.30, dur * 0.58, dur * 0.84]
    t1 = float(acts[1]) if len(acts) > 1 else dur * 0.30
    t2 = float(acts[2]) if len(acts) > 2 else dur * 0.58
    t_cta = float(acts[3]) if len(acts) > 3 else dur * 0.84

    f_a1 = max(2, int(round(t1 * fps)))
    f_a2 = max(f_a1 + 4, int(round(t2 * fps)))
    f_cta = max(f_a2 + 4, int(round(t_cta * fps)))

    rng = random.Random(4207)
    clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames

    setup_world()
    setup_render(scene, fps=fps, samples=args.samples, res_scale=args.res_scale,
                 out_path=args.out, test_frame=args.test_frame)

    build_world_1_ocean_compass(total_frames, f_a1, rng)
    build_world_2_science_core(80.0, f_a1, f_a2, rng)
    build_world_3_crystal_prism(160.0, f_a2, f_cta, rng)
    build_world_4_gold_finale(240.0, f_cta, total_frames, rng)

    cam_data = bpy.data.cameras.new("CinemaCam")
    cam_data.lens = 34.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("CinemaCam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    cam_data.dof.focus_object = target
    track = cam.constraints.new(type='TRACK_TO')
    track.target = target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    aim_camera(cam, target, 1, (-1.8, -11.5, 0.35), (0.0, 2.0, 1.35))
    aim_camera(cam, target, max(2, f_a1 // 2), (1.1, -7.8, 2.35), (0.0, 0.0, 1.32))
    aim_camera(cam, target, f_a1 - 1, (2.4, -6.9, 1.95), (0.0, 0.0, 1.25))

    aim_camera(cam, target, f_a1, (80.0 - 5.2, -9.4, 2.9), (80.0, 0.0, 1.8))
    aim_camera(cam, target, (f_a1 + f_a2) // 2, (80.0 + 0.4, -8.8, 1.6), (80.0, 0.0, 1.8))
    aim_camera(cam, target, f_a2 - 1, (80.0 + 5.4, -9.0, 2.8), (80.0, 0.0, 1.8))

    aim_camera(cam, target, f_a2, (160.0 - 4.4, -12.2, 2.9), (160.3, 0.0, 1.8))
    aim_camera(cam, target, f_cta - 1, (160.0 + 3.2, -11.2, 2.2), (160.5, 0.0, 1.8))

    aim_camera(cam, target, f_cta, (240.0, -9.8, 1.9), (240.0, 0.0, 2.4))
    aim_camera(cam, target, total_frames, (240.6, -8.2, 2.4), (240.0, 0.0, 2.4))

    if args.test_frame >= 0:
        scene.frame_set(max(1, min(total_frames, args.test_frame)))
        bpy.ops.render.render(write_still=True)
        print(f"TEST_FRAME_OK: {args.out}")
    else:
        bpy.ops.render.render(animation=True)
        print(f"BLENDER_RENDER_OK: {args.out}")


if __name__ == "__main__":
    main()
