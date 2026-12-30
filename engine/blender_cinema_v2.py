#!/usr/bin/env python3
"""
Blender 5.0.1 3D Didactic Cinema Builder v2 — EEVEE Next (Radeon 890M) + Poly Haven CC0 HDRIs/PBR.
Versión constructiva y didáctica: en vez de figuras genéricas estáticas, CADA mundo se construye
pieza por pieza frente a la cámara con objetos STEM reconocibles, pisos reflejantes con sombra
de contacto, engranajes metálicos en movimiento y shaders cinematográficos ricos:

  World 1 (x =   0): Océano 3D + luna con cráteres + faro en el horizonte +
                     BRÚJULA CONSTRUIDA PIEZA A PIEZA (carcasa oro, 3 engranajes latón,
                     12 marcas cardinales en cascada, aguja rubí + haz láser cian)
  World 2 (x =  80): 4 ESTACIONES DIDÁCTICAS DEL MÉTODO CIENTÍFICO sobre piso reflejante:
                     1) Microscopio escaneando cristal  2) Bombilla de hipótesis + cubos blueprint
                     3) Matraces con líquido brillante y burbujas + engranaje
                     4) Escudo dorado de validación + puente energético uniendo las 4 estaciones
  World 3 (x = 160): CÁMARA DE FILTRADO 3D sobre piso reflejante:
                     Fragmentos caos rojos -> Prisma cristal + 2 anillos escáner ->
                     6 torres/bloques de conocimiento creciendo en secuencia bajo haces láser
  World 4 (x = 240): ENSAMBLAJE DEL EMBLEMA JOVENSTEM sobre pedestal oscuro reflejante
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
TEX_METAL_ROUGH = ASSETS_DIR / "textures" / "metal_rough.jpg"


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


def make_brushed_metal_mat(name, base_color=(0.98, 0.72, 0.16, 1.0), rough_min=0.10, rough_max=0.28):
    mat = make_pbr_mat(name, color=base_color, metallic=1.0, roughness=0.18, coat=0.25)
    if TEX_METAL_ROUGH.exists():
        try:
            nt = mat.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            img_node = nt.nodes.new("ShaderNodeTexImage")
            img = bpy.data.images.load(str(TEX_METAL_ROUGH), check_existing=True)
            img.colorspace_settings.name = 'Non-Color'
            img_node.image = img
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = rough_min
            mr.inputs["To Max"].default_value = rough_max
            nt.links.new(img_node.outputs["Color"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        except Exception:
            pass
    return mat


def make_studio_floor(name, x_base, y_pos=0.0, z_pos=-0.6, size=46.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(x_base, y_pos, z_pos))
    fl = bpy.context.active_object
    fl.name = name
    mat = bpy.data.materials.new(name=f"{name}_Mat")
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(bsdf, ["Base Color"], (0.005, 0.011, 0.026, 1.0))
    set_bsdf_input(bsdf, ["Metallic"], 0.16)
    set_bsdf_input(bsdf, ["Roughness"], 0.16)
    set_bsdf_input(bsdf, ["IOR"], 1.48)
    set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], 0.25)
    set_bsdf_input(bsdf, ["Specular IOR Level"], 0.42)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 5.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.09
    mr.inputs["To Max"].default_value = 0.24
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Soft radial fade into midnight sky (eliminates harsh flat horizon bar)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    math_x = nt.nodes.new("ShaderNodeMath")
    math_x.operation = 'MULTIPLY'
    math_y = nt.nodes.new("ShaderNodeMath")
    math_y.operation = 'MULTIPLY'
    math_add = nt.nodes.new("ShaderNodeMath")
    math_add.operation = 'ADD'
    math_sqrt = nt.nodes.new("ShaderNodeMath")
    math_sqrt.operation = 'SQRT'
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 4.2
    fade.inputs["From Max"].default_value = 12.5
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    fade.clamp = True
    nt.links.new(sep.outputs["X"], math_x.inputs[0])
    nt.links.new(sep.outputs["X"], math_x.inputs[1])
    nt.links.new(sep.outputs["Y"], math_y.inputs[0])
    nt.links.new(sep.outputs["Y"], math_y.inputs[1])
    nt.links.new(math_x.outputs["Value"], math_add.inputs[0])
    nt.links.new(math_y.outputs["Value"], math_add.inputs[1])
    nt.links.new(math_add.outputs["Value"], math_sqrt.inputs[0])
    nt.links.new(math_sqrt.outputs["Value"], fade.inputs["Value"])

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
    assign_mat(fl, mat)
    return fl


def make_ocean_mat():
    mat = make_pbr_mat("OceanWaterMat", color=(0.002, 0.012, 0.042, 1.0), metallic=0.14, roughness=0.11, ior=1.333, coat=0.28)
    set_bsdf_input(mat.node_tree.nodes.get("Principled BSDF"), ["Specular IOR Level"], 0.45)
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
    bump.inputs["Strength"].default_value = 0.28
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


def add_light(name, ltype, loc, energy, color=(1, 1, 1), size=2.5, target=None, spot_deg=48.0, glossy=True):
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
    if not glossy:
        try:
            lo.visible_glossy = False
        except Exception:
            pass
    if target is not None:
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo


def kf_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=max(1, int(frame)))


def kf_rot(obj, frame, rot):
    obj.rotation_euler = rot
    obj.keyframe_insert(data_path="rotation_euler", frame=max(1, int(frame)))


def kf_scale(obj, frame, scale):
    obj.scale = scale
    obj.keyframe_insert(data_path="scale", frame=max(1, int(frame)))


def animate_pop_in(obj, f_start, f_dur=14, target_scale=(1.0, 1.0, 1.0)):
    """Construcción elástica limpia: 0 -> overshoot -> escala final."""
    f0 = max(1, int(f_start))
    f1 = f0 + max(4, int(f_dur * 0.72))
    f2 = f0 + max(6, int(f_dur))
    if f0 > 1:
        kf_scale(obj, 1, (0.001, 0.001, 0.001))
    kf_scale(obj, f0, (0.001, 0.001, 0.001))
    kf_scale(obj, f1, (target_scale[0] * 1.12, target_scale[1] * 1.12, target_scale[2] * 1.12))
    kf_scale(obj, f2, target_scale)


def build_gear(name, radius, thickness, teeth, mat, parent=None, loc=(0, 0, 0)):
    """Construye un engranaje 3D metálico con dientes reales."""
    piv = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(piv)
    piv.location = loc
    if parent is not None:
        piv.parent = parent
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=radius * 0.84, depth=thickness, location=(0, 0, 0))
    body = bpy.context.active_object
    body.parent = piv
    assign_mat(body, mat)
    smooth(body)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius * 0.42, minor_radius=thickness * 0.42, major_segments=24, minor_segments=10, location=(0, 0, thickness * 0.1))
    hub = bpy.context.active_object
    hub.parent = piv
    assign_mat(hub, mat)
    smooth(hub)
    tw = (2.0 * math.pi * radius) / (teeth * 2.5)
    for ti in range(teeth):
        ang = (2.0 * math.pi * ti) / teeth
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang) * radius * 0.94, math.sin(ang) * radius * 0.94, 0))
        tooth = bpy.context.active_object
        tooth.scale = (radius * 0.18, tw * 0.55, thickness * 0.48)
        tooth.rotation_euler = (0, 0, ang)
        tooth.parent = piv
        assign_mat(tooth, mat)
    return piv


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

    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Strength"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    grad = nt.nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].position = 0.0
    grad.color_ramp.elements[0].color = (0.015, 0.052, 0.132, 1.0)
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
    neb.color_ramp.elements[1].color = (0.06, 0.18, 0.36, 1.0)

    add_sky = nt.nodes.new("ShaderNodeMix")
    add_sky.data_type = 'RGBA'
    add_sky.blend_type = 'ADD'
    add_sky.inputs["Factor"].default_value = 0.88
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], grad.inputs["Fac"])
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], neb.inputs["Fac"])
    nt.links.new(grad.outputs["Color"], add_sky.inputs["A"])
    nt.links.new(neb.outputs["Color"], add_sky.inputs["B"])
    nt.links.new(add_sky.outputs["Result"], bg_cam.inputs["Color"])

    bg_refl = nt.nodes.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = 0.24
    hdri_path = HDRI_STUDIO if HDRI_STUDIO.exists() else HDRI_NIGHT
    if hdri_path.exists():
        try:
            env = nt.nodes.new("ShaderNodeTexEnvironment")
            env.image = bpy.data.images.load(str(hdri_path), check_existing=True)
            tint = nt.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.inputs["Factor"].default_value = 0.85
            tint.inputs["B"].default_value = (0.28, 0.42, 0.72, 1.0)
            nt.links.new(env.outputs["Color"], tint.inputs["A"])
            nt.links.new(tint.outputs["Result"], bg_refl.inputs["Color"])
        except Exception:
            bg_refl.inputs["Color"].default_value = (0.04, 0.10, 0.22, 1.0)
    else:
        bg_refl.inputs["Color"].default_value = (0.04, 0.10, 0.22, 1.0)

    nt.links.new(lp.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    nt.links.new(bg_refl.outputs["Background"], mix_cam.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])


def setup_render(scene, fps, samples, res_scale, out_path, test_frame=-1):
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (("taa_render_samples", max(12, samples)), ("use_raytracing", True), ("use_shadows", True)):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_scale
    scene.render.fps = fps
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    scene.view_settings.exposure = 0.18

    if test_frame >= 0:
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str(out_path)
    else:
        frames_dir = Path(out_path).with_suffix("") / "frame_"
        frames_dir.parent.mkdir(parents=True, exist_ok=True)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str(frames_dir)


def build_world_1_ocean_compass(f_end, rng):
    """World 1 (x=0): Océano 3D + faro en el horizonte + brújula que se CONSTRUYE pieza a pieza."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=56, size=56, location=(0, 6.0, -2.5))
    ocean = bpy.context.active_object
    ocean_mat, ocean_mp = make_ocean_mat()
    assign_mat(ocean, ocean_mat)
    smooth(ocean)
    ocean_mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    ocean_mp.inputs["Location"].keyframe_insert(data_path="default_value", frame=1)
    ocean_mp.inputs["Location"].default_value = (3.8, -2.4, 0.6)
    ocean_mp.inputs["Location"].keyframe_insert(data_path="default_value", frame=max(2, f_end))

    tex = bpy.data.textures.new("OceanWaveTex", type='CLOUDS')
    tex.noise_scale = 2.8
    tex.noise_depth = 3
    wctrl = bpy.data.objects.new("WaveCtrl", None)
    bpy.context.collection.objects.link(wctrl)
    disp = ocean.modifiers.new("Waves", type='DISPLACE')
    disp.texture = tex
    disp.texture_coords = 'OBJECT'
    disp.texture_coords_object = wctrl
    disp.strength = 0.68
    kf_loc(wctrl, 1, (0, 0, 0))
    kf_loc(wctrl, max(2, f_end), (9.0, -4.8, 2.0))

    # Luna con textura rocosa de cráteres
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=2.65, location=(-2.4, 21.5, 8.6))
    assign_mat(bpy.context.active_object, make_moon_mat())
    smooth(bpy.context.active_object)

    # Faro lejano en el horizonte (escala y profundidad narrativa)
    gold_glow = make_emission_mat("BeaconGold", (1.0, 0.78, 0.14, 1.0), strength=3.4)
    cyan_glow = make_emission_mat("NavCyan", (0.0, 0.82, 1.0, 1.0), strength=3.0)
    ruby_mat = make_emission_mat("RubyNeedle", (1.0, 0.09, 0.16, 1.0), strength=3.4)
    stone_mat = make_pbr_mat("RockDark", (0.06, 0.08, 0.12, 1.0), roughness=0.82)
    gold_mat = make_brushed_metal_mat("BrushedGold", (0.98, 0.72, 0.16, 1.0))
    brass_mat = make_brushed_metal_mat("BrassGear", (0.86, 0.58, 0.18, 1.0), 0.14, 0.34)
    plat_mat = make_brushed_metal_mat("PlatinumNeedle", (0.88, 0.92, 0.98, 1.0), 0.08, 0.22)
    obs_mat = make_pbr_mat("ObsidianDial", (0.015, 0.028, 0.068, 1.0), metallic=0.68, roughness=0.20, coat=0.45)
    glass_mat = make_pbr_mat("CompassCrystal", (0.76, 0.92, 1.0, 1.0), roughness=0.04, alpha=0.14, coat=0.9)

    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=1.15, depth=1.8, location=(5.4, 12.2, -1.7))
    assign_mat(bpy.context.active_object, stone_mat)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.42, radius2=0.20, depth=3.4, location=(5.4, 12.2, 0.85))
    assign_mat(bpy.context.active_object, make_pbr_mat("TowerMat", (0.72, 0.78, 0.88, 1.0), roughness=0.45))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.26, location=(5.4, 12.2, 2.7))
    assign_mat(bpy.context.active_object, gold_glow)
    lh_piv = bpy.data.objects.new("LighthouseBeamPiv", None)
    bpy.context.collection.objects.link(lh_piv)
    lh_piv.location = (5.4, 12.2, 2.7)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.08, radius2=0.85, depth=6.2, location=(-3.1, 0.0, 0.0), rotation=(0, -math.pi / 2, 0))
    lh_beam = bpy.context.active_object
    lh_beam.parent = lh_piv
    assign_mat(lh_beam, make_pbr_mat("LHBeamMat", (1.0, 0.84, 0.34, 1.0), alpha=0.14, emission=(1.0, 0.84, 0.34, 1.0), emission_strength=2.6))
    kf_rot(lh_piv, 1, (0, 0, -0.35))
    kf_rot(lh_piv, max(2, f_end), (0, 0, 0.85))

    # Estrellas finas de profundidad
    star_mat = make_emission_mat("StarMat", (0.76, 0.90, 1.0, 1.0), strength=2.4)
    for _ in range(52):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=rng.uniform(0.022, 0.056),
                                             location=(rng.uniform(-16.0, 16.0), rng.uniform(16.0, 26.0), rng.uniform(2.5, 16.0)))
        assign_mat(bpy.context.active_object, star_mat)

    # Brújula constructiva pieza-por-pieza
    root = bpy.data.objects.new("CompassHeroRoot", None)
    bpy.context.collection.objects.link(root)
    kf_rot(root, 1, (math.radians(66), math.radians(-10), math.radians(-14)))
    kf_rot(root, max(2, f_end // 2), (math.radians(72), math.radians(5), math.radians(6)))
    kf_rot(root, max(3, f_end), (math.radians(68), math.radians(8), math.radians(18)))
    kf_loc(root, 1, (0.0, 0.0, 0.95))
    kf_loc(root, max(2, f_end // 2), (0.0, 0.0, 1.38))
    kf_loc(root, max(3, f_end), (0.0, 0.0, 1.15))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.84, minor_radius=0.22, major_segments=64, minor_segments=24)
    bezel = bpy.context.active_object
    bezel.parent = root
    assign_mat(bezel, gold_mat)
    smooth(bezel)
    animate_pop_in(bezel, 1, 20)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.74, depth=0.34, location=(0, 0, -0.10))
    dial = bpy.context.active_object
    dial.parent = root
    assign_mat(dial, obs_mat)
    smooth(dial)
    animate_pop_in(dial, 4, 18)

    # 3 engranajes metálicos de latón girando dentro de la brújula
    gear_defs = [(-0.55, -0.45, 0.04, 0.42, 10, 1.0), (0.28, -0.62, 0.04, 0.34, 8, -1.25), (0.58, 0.25, 0.04, 0.28, 7, 1.5)]
    for gi, (gx, gy, gz, gr, gt, spd) in enumerate(gear_defs):
        gp = build_gear(f"CompGear_{gi}", gr, 0.06, gt, brass_mat, parent=root, loc=(gx, gy, gz))
        animate_pop_in(gp, 16 + gi * 7, 14)
        kf_rot(gp, 1, (0, 0, 0))
        kf_rot(gp, max(2, f_end), (0, 0, math.pi * 2.2 * spd))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.56, minor_radius=0.046, major_segments=64, minor_segments=14, location=(0, 0, 0.14))
    glow_ring = bpy.context.active_object
    glow_ring.parent = root
    assign_mat(glow_ring, cyan_glow)
    smooth(glow_ring)
    animate_pop_in(glow_ring, 24, 16)

    # 12 marcas cardinales apareciendo en cascada
    for ai in range(12):
        rad = math.radians(ai * 30)
        is_north = ai == 0
        is_card = ai % 3 == 0
        r_pos = 1.24 if is_card else 1.34
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.sin(rad) * r_pos, math.cos(rad) * r_pos, 0.16))
        mk = bpy.context.active_object
        mk.scale = (0.09, 0.30, 0.08) if is_north else ((0.065, 0.22, 0.06) if is_card else (0.035, 0.10, 0.04))
        mk.rotation_euler = (0, 0, -rad)
        mk.parent = root
        assign_mat(mk, gold_glow if is_north else cyan_glow)
        animate_pop_in(mk, 26 + ai * 2, 10, target_scale=tuple(mk.scale))

    # Aguja magnética + cono láser guía hacia el Norte
    needle_piv = bpy.data.objects.new("CompassNeedlePivot", None)
    bpy.context.collection.objects.link(needle_piv)
    needle_piv.parent = root
    needle_piv.location = (0, 0, 0.23)
    animate_pop_in(needle_piv, 36, 14)
    for ang_f, deg in [(1, -80), (int(f_end * 0.26), 30), (int(f_end * 0.46), -14), (int(f_end * 0.68), 6), (max(5, f_end), 0)]:
        kf_rot(needle_piv, max(1, ang_f), (0, 0, math.radians(deg)))

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, depth=1.32, location=(0, 0.66, 0), rotation=(-math.pi / 2, 0, 0))
    nn = bpy.context.active_object
    nn.scale = (1.0, 0.34, 1.0)
    nn.parent = needle_piv
    assign_mat(nn, ruby_mat)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, depth=1.32, location=(0, -0.66, 0), rotation=(math.pi / 2, 0, 0))
    ns = bpy.context.active_object
    ns.scale = (1.0, 0.34, 1.0)
    ns.parent = needle_piv
    assign_mat(ns, plat_mat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.20, location=(0, 0, 0.05))
    cap = bpy.context.active_object
    cap.parent = needle_piv
    assign_mat(cap, gold_mat)
    smooth(cap)

    # Haz guía cian saliendo limpiamente desde la punta de la aguja rubí hacia el norte
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.04, radius2=0.52, depth=2.8, location=(0, 2.72, 0.02), rotation=(-math.pi / 2, 0, 0))
    beam = bpy.context.active_object
    beam.parent = needle_piv
    assign_mat(beam, make_pbr_mat("NavBeamMat", (0.0, 0.82, 1.0, 1.0), alpha=0.18, emission=(0.0, 0.82, 1.0, 1.0), emission_strength=2.5))
    animate_pop_in(beam, 56, 16)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.60, depth=0.03, location=(0, 0, 0.32))
    lens = bpy.context.active_object
    lens.parent = root
    assign_mat(lens, glass_mat)
    smooth(lens)

    add_light("W1_MoonKey", 'AREA', (-4.5, 8.5, 9.0), 1100, (1.0, 0.88, 0.64), size=6.5, target=(0, 0, 1.2))
    add_light("W1_CyanRim", 'AREA', (5.0, -3.5, 5.0), 820, (0.08, 0.78, 1.0), size=5.0, target=(0, 0, 1.2))
    add_light("W1_WarmFill", 'POINT', (-3.4, -4.5, 1.6), 340, (1.0, 0.74, 0.24), size=2.4)
    add_light("W1_GoldSpec", 'AREA', (0.8, -5.8, 3.8), 680, (1.0, 0.86, 0.56), size=4.0, target=(0, 0, 1.2))


def build_world_2_science_stations(x_base, f_start, f_end, rng):
    """World 2 (x=80): 4 ESTACIONES DIDÁCTICAS del método científico construyéndose sobre piso reflejante."""
    make_studio_floor("W2_Floor", x_base, z_pos=-0.6)
    gold_mat = make_brushed_metal_mat("W2_Gold", (0.98, 0.72, 0.16, 1.0))
    steel_mat = make_brushed_metal_mat("W2_Steel", (0.76, 0.82, 0.90, 1.0), 0.12, 0.28)
    cyan_em = make_emission_mat("W2_Cyan", (0.0, 0.84, 1.0, 1.0), strength=2.8)
    gold_em = make_emission_mat("W2_GoldEm", (1.0, 0.72, 0.04, 1.0), strength=2.9)
    emerald_em = make_emission_mat("W2_Emerald", (0.06, 0.92, 0.50, 1.0), strength=2.8)
    violet_em = make_emission_mat("W2_Violet", (0.60, 0.22, 1.0, 1.0), strength=2.7)
    glass_mat = make_pbr_mat("W2_Glass", (0.72, 0.92, 1.0, 1.0), roughness=0.05, alpha=0.28, coat=1.0)

    span = max(12, f_end - f_start)
    # 4 posiciones compactas en arco + ligero escalonamiento vertical para 9:16 (las 4 siempre en cuadro)
    pos_list = [
        (x_base - 1.56, -0.55, 0.0),   # 1. Observación (Microscopio)
        (x_base - 0.54, 0.92, 0.32),   # 2. Hipótesis (Bombilla)
        (x_base + 0.54, 0.92, 0.32),   # 3. Experimentación (Matraces + engranaje)
        (x_base + 1.56, -0.55, 0.0),   # 4. Validación (Escudo dorado)
    ]

    # Aro base sutil bajo el diorama
    bpy.ops.mesh.primitive_torus_add(major_radius=2.35, minor_radius=0.022, major_segments=64, minor_segments=10, location=(x_base, 0.18, -0.58))
    assign_mat(bpy.context.active_object, make_emission_mat("W2_StageRing", (0.0, 0.62, 0.95, 1.0), strength=1.6))

    # Puentes luminosos conectando estación i -> i+1
    for bi in range(3):
        p0 = Vector(pos_list[bi]) + Vector((0, 0, -0.48))
        p1 = Vector(pos_list[bi + 1]) + Vector((0, 0, -0.48))
        mid = (p0 + p1) * 0.5
        diff = p1 - p0
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.055, depth=diff.length, location=mid)
        br = bpy.context.active_object
        br.rotation_euler = diff.to_track_quat('Z', 'Y').to_euler()
        assign_mat(br, cyan_em if bi % 2 == 0 else gold_em)
        animate_pop_in(br, f_start + int(span * (0.18 + bi * 0.20)), 14)

    # Pedestales cilíndricos iluminados
    peds = []
    for si, (px, py, pz) in enumerate(pos_list):
        st_f = f_start + int(span * (0.04 + si * 0.19))
        piv = bpy.data.objects.new(f"Station_{si}", None)
        bpy.context.collection.objects.link(piv)
        piv.location = (px, py, pz)
        animate_pop_in(piv, st_f, 18)
        peds.append((piv, st_f))
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.68, depth=0.22, location=(0, 0, -0.49))
        pd = bpy.context.active_object
        pd.parent = piv
        assign_mat(pd, steel_mat)
        smooth(pd)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.69, minor_radius=0.03, major_segments=48, minor_segments=12, location=(0, 0, -0.38))
        pr = bpy.context.active_object
        pr.parent = piv
        assign_mat(pr, [cyan_em, gold_em, emerald_em, violet_em][si])

    # Estación 1: Microscopio 3D escaneando gema cristal
    p0, _ = peds[0]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.25))
    b1 = bpy.context.active_object
    b1.scale = (0.48, 0.36, 0.12)
    b1.parent = p0
    assign_mat(b1, steel_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.08, depth=0.95, location=(-0.22, 0, 0.25))
    arm = bpy.context.active_object
    arm.parent = p0
    assign_mat(arm, steel_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.12, depth=0.82, location=(0.02, 0, 0.68), rotation=(0, 0.36, 0))
    tube = bpy.context.active_object
    tube.parent = p0
    assign_mat(tube, gold_mat)
    smooth(tube)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.18, location=(0.14, 0, 0.08))
    spec = bpy.context.active_object
    spec.parent = p0
    assign_mat(spec, cyan_em)
    kf_rot(spec, f_start, (0, 0, 0))
    kf_rot(spec, f_end, (0, 0, math.pi * 2.5))

    # Estación 2: Bombilla de hipótesis con filamento dorado + 2 cubos blueprint orbitando
    p1, _ = peds[1]
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.22, depth=0.34, location=(0, 0, -0.18))
    sk = bpy.context.active_object
    sk.parent = p1
    assign_mat(sk, steel_mat)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.46, location=(0, 0, 0.42))
    bulb = bpy.context.active_object
    bulb.parent = p1
    assign_mat(bulb, glass_mat)
    smooth(bulb)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.04, major_segments=24, minor_segments=10, location=(0, 0, 0.40), rotation=(math.pi / 2, 0, 0))
    fil = bpy.context.active_object
    fil.parent = p1
    assign_mat(fil, gold_em)
    for ci, off in enumerate(((-0.48, 0.15, 0.85), (0.48, -0.12, 0.92))):
        bpy.ops.mesh.primitive_cube_add(size=0.22, location=off)
        cb = bpy.context.active_object
        cb.parent = p1
        assign_mat(cb, cyan_em if ci == 0 else violet_em)
        kf_rot(cb, f_start, (0, 0, 0))
        kf_rot(cb, f_end, (3.2, 2.6, 1.4))

    # Estación 3: Matraz Erlenmeyer con líquido esmeralda brillante + burbujas + engranaje
    p2, _ = peds[2]
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.44, radius2=0.14, depth=0.88, location=(-0.10, 0, 0.12))
    flk = bpy.context.active_object
    flk.parent = p2
    assign_mat(flk, glass_mat)
    smooth(flk)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.39, radius2=0.25, depth=0.42, location=(-0.10, 0, -0.09))
    liq = bpy.context.active_object
    liq.parent = p2
    assign_mat(liq, emerald_em)
    smooth(liq)
    for bi in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.055, location=(-0.12 + (bi % 2) * 0.08, 0, 0.05))
        bub = bpy.context.active_object
        bub.parent = p2
        assign_mat(bub, cyan_em)
        kf_loc(bub, f_start, (-0.14 + bi * 0.04, 0, -0.08))
        kf_loc(bub, f_end, (-0.14 + bi * 0.04, 0, 1.05 + bi * 0.12))
    gp2 = build_gear("LabGear", 0.34, 0.07, 9, gold_mat, parent=p2, loc=(0.38, 0.1, 0.34))
    gp2.rotation_euler = (math.pi / 2, 0, 0)
    kf_rot(gp2, f_start, (math.pi / 2, 0, 0))
    kf_rot(gp2, f_end, (math.pi / 2, 0, math.pi * 2.5))

    # Estación 4: Escudo / Sello Dorado de Validación + aro expansivo
    p3, st3 = peds[3]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.50, minor_radius=0.07, major_segments=48, minor_segments=16, location=(0, 0, 0.42), rotation=(math.pi / 2, 0, 0))
    seal = bpy.context.active_object
    seal.parent = p3
    assign_mat(seal, gold_mat)
    smooth(seal)
    # Checkmark 3D (✓ orientado correctamente)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.12, 0, 0.36), rotation=(0, -0.68, 0))
    c1 = bpy.context.active_object
    c1.scale = (0.08, 0.06, 0.24)
    c1.parent = p3
    assign_mat(c1, emerald_em)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.11, 0, 0.45), rotation=(0, 0.66, 0))
    c2 = bpy.context.active_object
    c2.scale = (0.08, 0.06, 0.46)
    c2.parent = p3
    assign_mat(c2, emerald_em)

    add_light("W2_Key", 'AREA', (x_base - 4.0, -7.0, 6.2), 1150, (0.35, 0.85, 1.0), size=5.5, target=(x_base, 0.2, 0.2))
    add_light("W2_Warm", 'AREA', (x_base + 5.0, -5.0, 5.0), 980, (1.0, 0.80, 0.28), size=4.8, target=(x_base, 0.2, 0.2))
    add_light("W2_Rim", 'AREA', (x_base, 5.5, 4.5), 520, (0.45, 0.72, 1.0), size=6.0, target=(x_base, 0.2, 0.2), glossy=False)


def build_world_3_filter_towers(x_base, f_start, f_end, rng):
    """World 3 (x=160): Fragmentos de caos rojo -> Prisma + escáner -> 6 torres de conocimiento creciendo."""
    make_studio_floor("W3_Floor", x_base, z_pos=-0.6)
    gold_mat = make_brushed_metal_mat("W3_Gold", (0.98, 0.72, 0.16, 1.0))
    cyan_em = make_emission_mat("W3_Cyan", (0.0, 0.84, 1.0, 1.0), strength=3.0)
    gold_em = make_emission_mat("W3_GoldEm", (1.0, 0.74, 0.04, 1.0), strength=3.0)
    em_em = make_emission_mat("W3_Emerald", (0.06, 0.94, 0.50, 1.0), strength=2.9)
    prism_mat = make_pbr_mat("W3_Prism", (0.55, 0.88, 1.0, 1.0), metallic=0.18, roughness=0.04, alpha=0.42, ior=1.54, coat=1.0)
    chaos_mat = make_pbr_mat("W3_Chaos", (0.95, 0.08, 0.14, 1.0), metallic=0.65, roughness=0.22,
                             emission=(1.0, 0.06, 0.12, 1.0), emission_strength=2.2)

    # Prisma central + 2 anillos escáner contrarrotatorios
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=1.55, depth=2.6, location=(x_base, 0.0, 1.4), rotation=(math.pi / 2, 0, math.pi / 6))
    prism = bpy.context.active_object
    bev = prism.modifiers.new("Bevel", type='BEVEL')
    bev.width = 0.07
    bev.segments = 3
    assign_mat(prism, prism_mat)
    smooth(prism)
    kf_rot(prism, f_start, (math.pi / 2, -0.35, math.pi / 6))
    kf_rot(prism, f_end, (math.pi / 2, 0.35, math.pi / 6 + 1.15))

    for ri, (rad, mat, dir_s) in enumerate(((2.15, cyan_em, 1.0), (2.48, gold_em, -1.0))):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.042, major_segments=64, minor_segments=12, location=(x_base, 0.0, 1.4))
        sr = bpy.context.active_object
        assign_mat(sr, mat)
        kf_rot(sr, f_start, (0.4 * dir_s, 0.2, 0))
        kf_rot(sr, f_end, (0.4 * dir_s, 0.2, math.pi * 2.2 * dir_s))

    # Fragmentos de caos/rumores a la izquierda (compactos dentro del encuadre)
    for _ in range(12):
        lx = x_base + rng.uniform(-2.95, -1.45)
        ly = rng.uniform(-1.3, 1.3)
        lz = rng.uniform(0.25, 2.75)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.14, 0.26), location=(lx, ly, lz))
        co = bpy.context.active_object
        assign_mat(co, chaos_mat)
        kf_loc(co, f_start, (lx - 0.35, ly, lz))
        kf_loc(co, f_end, (lx + 0.55, ly, lz + rng.uniform(-0.35, 0.35)))
        kf_rot(co, f_start, (0, 0, 0))
        kf_rot(co, f_end, (3.6, 2.8, 1.2))

    # 3 haces láser filtrados terminando exactamente en el clúster de torres
    for col_mat, z_off in ((gold_em, 0.65), (cyan_em, 0.0), (em_em, -0.65)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.068, depth=2.9, location=(x_base + 1.55, 0.0, 1.4 + z_off), rotation=(0, math.pi / 2, 0))
        bm = bpy.context.active_object
        assign_mat(bm, col_mat)
        smooth(bm)

    # 6 torres/bloques de conocimiento firmemente apoyados en z=-0.6 creciendo hacia arriba
    span = max(12, f_end - f_start)
    heights = [1.0, 1.5, 2.0, 2.5, 3.0, 3.6]
    for ti, h in enumerate(heights):
        tx = x_base + 1.45 + (ti % 3) * 0.72
        ty = -0.48 if ti < 3 else 0.48
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, ty, -0.6))
        twr = bpy.context.active_object
        assign_mat(twr, [cyan_em, gold_mat, em_em][ti % 3] if ti % 2 == 0 else gold_mat)
        f0 = f_start + int(span * (0.14 + ti * 0.10))
        kf_scale(twr, 1, (0.36, 0.36, 0.001))
        kf_loc(twr, 1, (tx, ty, -0.6))
        kf_scale(twr, f0, (0.36, 0.36, 0.001))
        kf_loc(twr, f0, (tx, ty, -0.6))
        kf_scale(twr, f0 + 18, (0.36, 0.36, h))
        kf_loc(twr, f0 + 18, (tx, ty, -0.6 + h / 2.0))

    # Plataforma luminosa bajo las 6 torres
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x_base + 2.17, 0.0, -0.57))
    tpad = bpy.context.active_object
    tpad.scale = (2.35, 1.65, 0.06)
    assign_mat(tpad, make_pbr_mat("TowerPadMat", (0.02, 0.06, 0.12, 1.0), metallic=0.6, roughness=0.2, emission=(0.0, 0.55, 0.9, 1.0), emission_strength=0.45))

    add_light("W3_Spot", 'SPOT', (x_base - 3.5, -6.5, 6.2), 1650, (1.0, 0.92, 0.82), size=2.4, target=(x_base, 0.0, 1.4), spot_deg=54)
    add_light("W3_CyanRim", 'AREA', (x_base + 5.2, -5.0, 3.2), 920, (0.08, 0.82, 1.0), size=4.0, target=(x_base + 1.5, 0.0, 1.4))


def build_world_4_gold_finale(x_base, f_start, f_end, rng):
    """World 4 (x=240): Ensamblaje del emblema dorado JovenSTEM sobre pedestal reflejante."""
    make_studio_floor("W4_Floor", x_base, z_pos=-0.8)
    gold_mat = make_brushed_metal_mat("FinaleGold", (1.0, 0.76, 0.18, 1.0))
    cyan_em = make_emission_mat("FinaleCyan", (0.0, 0.84, 1.0, 1.0), strength=3.0)
    gold_em = make_emission_mat("FinaleGoldEm", (1.0, 0.72, 0.06, 1.0), strength=2.6)

    emblem_piv = bpy.data.objects.new("FinaleEmblem", None)
    bpy.context.collection.objects.link(emblem_piv)
    emblem_piv.location = (x_base, 0.0, 2.2)
    kf_rot(emblem_piv, f_start, (math.radians(78), 0, -0.5))
    kf_rot(emblem_piv, f_end, (math.radians(82), 0, 1.15))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.88, minor_radius=0.22, major_segments=64, minor_segments=28)
    t1 = bpy.context.active_object
    t1.parent = emblem_piv
    assign_mat(t1, gold_mat)
    smooth(t1)
    animate_pop_in(t1, f_start, 16)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.36, minor_radius=0.065, major_segments=6, minor_segments=16)
    t2 = bpy.context.active_object
    t2.parent = emblem_piv
    assign_mat(t2, cyan_em)
    animate_pop_in(t2, f_start + 8, 16)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.68)
    gem = bpy.context.active_object
    gem.parent = emblem_piv
    assign_mat(gem, gold_mat)
    animate_pop_in(gem, f_start + 16, 16)

    # Dos aros concéntricos luminosos en el pedestal reflejante
    for r_ped, pmat in ((1.65, cyan_em), (2.45, gold_em)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r_ped, minor_radius=0.028, major_segments=64, minor_segments=12, location=(x_base, 0.0, -0.77))
        assign_mat(bpy.context.active_object, pmat)

    for bi in range(28):
        bx = x_base + rng.uniform(-4.8, 4.8)
        by = rng.uniform(-2.6, 5.2)
        bz = rng.uniform(-0.3, 6.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=rng.uniform(0.032, 0.082), location=(bx, by, bz))
        bk = bpy.context.active_object
        assign_mat(bk, gold_em if bi % 2 == 0 else cyan_em)
        smooth(bk)
        kf_loc(bk, f_start, (bx, by, bz))
        kf_loc(bk, f_end, (bx, by, bz + rng.uniform(1.0, 2.8)))

    add_light("W4_Key", 'AREA', (x_base - 4.2, -6.0, 6.2), 1450, (1.0, 0.88, 0.62), size=5.0, target=(x_base, 0.0, 2.2))
    add_light("W4_Rim", 'AREA', (x_base + 4.8, 4.5, 4.2), 1020, (0.08, 0.82, 1.0), size=4.0, target=(x_base, 0.0, 2.2), glossy=False)
    add_light("W4_Fill", 'POINT', (x_base, -4.8, 1.2), 360, (1.0, 0.82, 0.42), size=2.0)


def aim_camera(cam, target_empty, frame, cam_loc, target_loc):
    kf_loc(cam, frame, cam_loc)
    kf_loc(target_empty, frame, target_loc)


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    dur = max(6.0, float(spec.get("duration", 48.0)))
    fps = int(args.fps or spec.get("fps", 24))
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

    build_world_1_ocean_compass(f_a1, rng)
    build_world_2_science_stations(80.0, f_a1, f_a2, rng)
    build_world_3_filter_towers(160.0, f_a2, f_cta, rng)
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

    # World 1: Océano -> close-up ensamblaje de la brújula + engranajes
    aim_camera(cam, target, 1, (-1.9, -11.4, 0.35), (0.0, 2.0, 1.32))
    aim_camera(cam, target, max(2, f_a1 // 2), (1.0, -7.8, 2.30), (0.0, 0.0, 1.28))
    aim_camera(cam, target, f_a1 - 1, (2.2, -6.8, 1.95), (0.0, 0.0, 1.22))

    # World 2: Dolly suave encuadrando las 4 estaciones didácticas completas sobre piso oscuro reflejante
    aim_camera(cam, target, f_a1, (80.0 - 1.8, -11.8, 2.9), (80.0 - 0.2, 0.15, 0.32))
    aim_camera(cam, target, (f_a1 + f_a2) // 2, (80.0, -11.4, 2.7), (80.0, 0.2, 0.32))
    aim_camera(cam, target, f_a2 - 1, (80.0 + 1.8, -11.6, 2.9), (80.0 + 0.2, 0.15, 0.32))

    # World 3: Chaos -> Prisma escáner -> 6 torres apoyadas creciendo
    aim_camera(cam, target, f_a2, (160.0 - 1.4, -14.8, 2.9), (160.1, 0.0, 1.15))
    aim_camera(cam, target, f_cta - 1, (160.0 + 1.8, -13.6, 2.5), (160.5, 0.0, 1.25))

    # World 4: Emblema JovenSTEM ensamblándose sobre pedestal oscuro reflejante
    aim_camera(cam, target, f_cta, (240.0, -11.2, 1.55), (240.0, 0.0, 1.45))
    aim_camera(cam, target, total_frames, (240.6, -9.8, 2.05), (240.0, 0.0, 1.55))

    if args.test_frame >= 0:
        scene.frame_set(max(1, min(total_frames, args.test_frame)))
        bpy.ops.render.render(write_still=True)
        print(f"TEST_FRAME_OK: {args.out}")
    else:
        bpy.ops.render.render(animation=True)
        print(f"BLENDER_RENDER_OK: {args.out}")


if __name__ == "__main__":
    main()
