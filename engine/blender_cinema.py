#!/usr/bin/env python3
"""
Blender 5.0.1 3D Raytraced Cinema Builder — Cycles CPU + OpenImageDenoise (1080×1920 vertical).
Construye 4 mundos 3D PBR reales a lo largo del eje Y y anima un vuelo cinematográfico de cámara
con profundidad de campo (DoF), iluminación volumétrica simulada, reflejos de océano, nubes 3D,
refracción de cristal y metal cepillado oro/titanio:

  World 1 (y =   0): Océano 3D nocturno animado + nubes 3D + luna + brújula de oro y cristal
  World 2 (y =  36): Núcleo Holográfico Científico (3 giroscopios neón + 4 nodos orbitales)
  World 3 (y =  72): Prisma de Cristal Refractivo (Caos rojo vs. rayos láser cian/oro/esmeralda)
  World 4 (y = 108): Emblema Dorado JovenSTEM con halo de luz y partículas bokeh 3D

Uso:
  blender -b --factory-startup --python engine/blender_cinema.py -- \
    --spec /ruta/spec.json --out /ruta/raw_3d.mp4 --fps 30 --samples 20 [--test-frame 45]
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=20)
    p.add_argument("--res-scale", type=int, default=100, help="Porcentaje de 1080x1920")
    p.add_argument("--test-frame", type=int, default=-1, help="Renderiza solo 1 frame PNG para QA")
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_bsdf_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def make_pbr_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.35,
                 transmission=0.0, ior=1.45, emission=None, emission_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, ["Base Color"], color)
        set_bsdf_input(bsdf, ["Metallic"], metallic)
        set_bsdf_input(bsdf, ["Roughness"], roughness)
        set_bsdf_input(bsdf, ["IOR"], ior)
        set_bsdf_input(bsdf, ["Transmission Weight", "Transmission"], transmission)
        set_bsdf_input(bsdf, ["Alpha"], alpha)
        if emission is not None and emission_strength > 0.0:
            set_bsdf_input(bsdf, ["Emission Color", "Emission"], emission)
            set_bsdf_input(bsdf, ["Emission Strength"], emission_strength)
    return mat


def make_emission_mat(name, color=(0.2, 0.8, 1.0, 1.0), strength=12.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_cloud_mat(name, color=(0.55, 0.68, 0.92, 1.0), alpha=0.22):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = 0.72
    mix.inputs["Fac"].default_value = alpha
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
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


def add_light(name, ltype, loc, energy, color=(1, 1, 1), size=2.0, target=None, spot_deg=45.0):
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
        ld.spot_blend = 0.45
    lo = bpy.data.objects.new(name=name, object_data=ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    if target is not None:
        direction = Vector(target) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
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
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.008, 0.018, 0.048, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.002, 0.004, 0.016, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def setup_render(scene, fps, samples, res_scale, out_path, test_frame=-1):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.transparent_max_bounces = 6

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = res_scale
    scene.render.fps = fps

    # Color management cinematográfico AgX / Filmic
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - High Contrast'
    except Exception:
        try:
            scene.view_settings.view_transform = 'Filmic'
            scene.view_settings.look = 'High Contrast'
        except Exception:
            pass
    scene.view_settings.exposure = 0.35

    # Compositor Glare (Bloom suave cinematográfico, guarded para API Blender 5.0)
    try:
        scene.use_nodes = True
        nt = getattr(scene, "node_tree", None)
        if nt is not None:
            nt.nodes.clear()
            rl = nt.nodes.new("CompositorNodeRLayers")
            glare = nt.nodes.new("CompositorNodeGlare")
            try:
                glare.glare_type = 'FOG_GLOW'
                glare.quality = 'MEDIUM'
                glare.threshold = 1.6
                glare.size = 7
                glare.mix = -0.35
            except Exception:
                pass
            comp = nt.nodes.new("CompositorNodeComposite")
            nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
            nt.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception:
        pass

    if test_frame >= 0:
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str(out_path)
    else:
        # Verificar si FFMPEG está disponible en este build de Blender
        try:
            scene.render.image_settings.file_format = 'FFMPEG'
            scene.render.ffmpeg.format = 'MPEG4'
            scene.render.ffmpeg.codec = 'H264'
            scene.render.ffmpeg.constant_rate_factor = 'HIGH'
            scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
            scene.render.filepath = str(out_path)
        except Exception:
            # Fallback limpio: carpeta de PNGs para muxing con FFmpeg
            frames_dir = Path(out_path).with_suffix("") / "frame_"
            frames_dir.parent.mkdir(parents=True, exist_ok=True)
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = str(frames_dir)


def build_world_1_ocean_compass(total_frames, f_end, rng):
    """World 1 (y=0): Océano 3D con olas animadas + luna + nubes 3D + brújula de oro y cristal."""
    # Océano subdividido con textura Clouds animada via Empty
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=56, size=48, location=(0, 4.0, -2.5))
    ocean = bpy.context.active_object
    ocean.name = "Ocean3D"
    ocean_mat = make_pbr_mat(
        "OceanWaterMat",
        color=(0.012, 0.055, 0.145, 1.0),
        metallic=0.28,
        roughness=0.06,
        ior=1.333,
    )
    assign_mat(ocean, ocean_mat)
    smooth(ocean)

    tex = bpy.data.textures.new("OceanWaveTex", type='CLOUDS')
    tex.noise_scale = 2.6
    tex.noise_depth = 3
    wave_ctrl = bpy.data.objects.new("WaveController", None)
    bpy.context.collection.objects.link(wave_ctrl)
    wave_ctrl.location = (0, 0, 0)
    disp = ocean.modifiers.new(name="Waves", type='DISPLACE')
    disp.texture = tex
    disp.texture_coords = 'OBJECT'
    disp.texture_coords_object = wave_ctrl
    disp.strength = 0.68
    keyframe_loc(wave_ctrl, 1, (0, 0, 0))
    keyframe_loc(wave_ctrl, max(2, f_end), (9.5, -5.0, 2.2))

    # Luna llena cálida reflejada en el océano
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=2.9, location=(-2.4, 21.0, 8.2))
    moon = bpy.context.active_object
    moon.name = "Moon3D"
    assign_mat(moon, make_emission_mat("MoonMat", (1.0, 0.92, 0.72, 1.0), strength=15.0))
    smooth(moon)

    # Nubes 3D translúcidas en capas en el cielo nocturno
    cloud_mat = make_cloud_mat("CloudPuffMat", (0.24, 0.42, 0.78, 1.0), alpha=0.20)
    for ci in range(14):
        cx = rng.uniform(-14.0, 14.0)
        cy = rng.uniform(10.0, 22.0)
        cz = rng.uniform(2.8, 11.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(cx, cy, cz))
        cl = bpy.context.active_object
        cl.name = f"Cloud_{ci}"
        cl.scale = (rng.uniform(2.4, 5.2), rng.uniform(1.0, 1.9), rng.uniform(0.55, 1.15))
        assign_mat(cl, cloud_mat)
        smooth(cl)
        keyframe_loc(cl, 1, (cx, cy, cz))
        keyframe_loc(cl, max(2, f_end), (cx + rng.uniform(2.2, 5.5), cy, cz))

    # Estrellas 3D sutiles
    star_mat = make_emission_mat("StarMat", (0.85, 0.94, 1.0, 1.0), strength=6.5)
    for si in range(38):
        sx = rng.uniform(-18.0, 18.0)
        sy = rng.uniform(16.0, 26.0)
        sz = rng.uniform(3.0, 18.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.05, 0.13), location=(sx, sy, sz))
        st = bpy.context.active_object
        assign_mat(st, star_mat)

    # Brújula 3D de oro cepillado, obsidiana y cristal sobre el agua
    gold_mat = make_pbr_mat("BrushedGold", color=(0.98, 0.76, 0.24, 1.0), metallic=1.0, roughness=0.18)
    obs_mat = make_pbr_mat("ObsidianDial", color=(0.018, 0.025, 0.055, 1.0), metallic=0.6, roughness=0.22)
    glass_mat = make_pbr_mat("CompassCrystal", color=(0.88, 0.96, 1.0, 1.0), metallic=0.0, roughness=0.03, transmission=0.92, ior=1.52)
    ruby_mat = make_emission_mat("RubyNeedle", (1.0, 0.18, 0.22, 1.0), strength=7.5)
    plat_mat = make_pbr_mat("PlatinumNeedle", color=(0.88, 0.92, 0.98, 1.0), metallic=1.0, roughness=0.12)
    cyan_glow = make_emission_mat("CompassCyanGlow", (0.14, 0.78, 1.0, 1.0), strength=11.0)

    root = bpy.data.objects.new("CompassHeroRoot", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 1.15)
    keyframe_rot(root, 1, (math.radians(66), math.radians(-12), math.radians(-16)))
    keyframe_rot(root, max(2, f_end // 2), (math.radians(74), math.radians(6), math.radians(8)))
    keyframe_rot(root, max(3, f_end), (math.radians(68), math.radians(10), math.radians(24)))
    keyframe_loc(root, 1, (0.0, 0.0, 0.95))
    keyframe_loc(root, max(2, f_end // 2), (0.0, 0.0, 1.42))
    keyframe_loc(root, max(3, f_end), (0.0, 0.0, 1.18))

    # Aro exterior de oro biselado
    bpy.ops.mesh.primitive_torus_add(major_radius=1.82, minor_radius=0.22, major_segments=64, minor_segments=24, location=(0, 0, 0))
    bezel = bpy.context.active_object
    bezel.parent = root
    assign_mat(bezel, gold_mat)
    smooth(bezel)

    # Aro interior luminoso cian
    bpy.ops.mesh.primitive_torus_add(major_radius=1.56, minor_radius=0.045, major_segments=64, minor_segments=12, location=(0, 0, 0.14))
    glow_ring = bpy.context.active_object
    glow_ring.parent = root
    assign_mat(glow_ring, cyan_glow)
    smooth(glow_ring)

    # Base obsidiana
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.74, depth=0.34, location=(0, 0, -0.10))
    dial = bpy.context.active_object
    dial.parent = root
    assign_mat(dial, obs_mat)
    smooth(dial)

    # 4 pilares cardinales luminosos
    for ai, ang in enumerate((0, 90, 180, 270)):
        rad = math.radians(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.sin(rad) * 1.24, math.cos(rad) * 1.24, 0.16))
        mark = bpy.context.active_object
        mark.scale = (0.08, 0.26, 0.08) if ai == 0 else (0.06, 0.18, 0.06)
        mark.rotation_euler = (0, 0, -rad)
        mark.parent = root
        assign_mat(mark, make_emission_mat("NorthGold" if ai == 0 else "CardCyan", (1.0, 0.80, 0.12, 1.0) if ai == 0 else (0.2, 0.78, 1.0, 1.0), 10.0))

    # Aguja magnética animada con oscilación real amortiguada
    needle_piv = bpy.data.objects.new("CompassNeedlePivot", None)
    bpy.context.collection.objects.link(needle_piv)
    needle_piv.parent = root
    needle_piv.location = (0, 0, 0.20)
    for ang_f, deg in [(1, -78), (int(f_end * 0.22), 34), (int(f_end * 0.42), -18), (int(f_end * 0.65), 8), (max(5, f_end), 0)]:
        keyframe_rot(needle_piv, max(1, ang_f), (0, 0, math.radians(deg)))

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.22, depth=1.28, location=(0, 0.64, 0), rotation=(-math.pi / 2, 0, 0))
    n_north = bpy.context.active_object
    n_north.scale = (1.0, 0.35, 1.0)
    n_north.parent = needle_piv
    assign_mat(n_north, ruby_mat)

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.22, depth=1.28, location=(0, -0.64, 0), rotation=(math.pi / 2, 0, 0))
    n_south = bpy.context.active_object
    n_south.scale = (1.0, 0.35, 1.0)
    n_south.parent = needle_piv
    assign_mat(n_south, plat_mat)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, 0.04))
    cap = bpy.context.active_object
    cap.parent = needle_piv
    assign_mat(cap, gold_mat)
    smooth(cap)

    # Tapa de cristal refractivo
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.60, depth=0.04, location=(0, 0, 0.30))
    lens = bpy.context.active_object
    lens.parent = root
    assign_mat(lens, glass_mat)
    smooth(lens)

    # Iluminación dramática tres puntos
    add_light("W1_MoonKey", 'AREA', (-4.2, 8.0, 7.5), 950, (1.0, 0.90, 0.68), size=4.0, target=(0, 0, 1.2))
    add_light("W1_CyanRim", 'AREA', (4.8, -3.5, 4.2), 620, (0.20, 0.78, 1.0), size=3.2, target=(0, 0, 1.2))
    add_light("W1_WarmFill", 'POINT', (-3.2, -4.5, 1.4), 190, (1.0, 0.72, 0.28), size=1.5)


def build_world_2_science_core(y_base, f_start, f_end, rng):
    """World 2 (y=36): Núcleo Holográfico Científico — giroscopios neón y 4 nodos orbitales."""
    core_mat = make_pbr_mat("CoreGlass", color=(0.12, 0.68, 1.0, 1.0), metallic=0.15, roughness=0.05, transmission=0.88, ior=1.50,
                            emission=(0.08, 0.52, 1.0, 1.0), emission_strength=2.2)
    gold_em = make_emission_mat("GyroGold", (1.0, 0.78, 0.14, 1.0), strength=9.0)
    cyan_em = make_emission_mat("GyroCyan", (0.14, 0.85, 1.0, 1.0), strength=10.0)
    violet_em = make_emission_mat("GyroViolet", (0.62, 0.35, 1.0, 1.0), strength=8.5)
    green_em = make_emission_mat("NodeGreen", (0.20, 0.95, 0.62, 1.0), strength=9.5)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.05, location=(0, y_base, 1.8))
    core = bpy.context.active_object
    assign_mat(core, core_mat)
    smooth(core)
    keyframe_scale(core, f_start, (0.92, 0.92, 0.92))
    keyframe_scale(core, (f_start + f_end) // 2, (1.12, 1.12, 1.12))
    keyframe_scale(core, f_end, (0.96, 0.96, 0.96))

    ring_specs = [
        (1.85, 0.08, cyan_em, (0.5, 0.2, 0), (3.8, 2.2, 1.4)),
        (2.42, 0.065, gold_em, (1.1, -0.4, 0.3), (-2.6, 3.1, 1.8)),
        (3.02, 0.055, violet_em, (-0.8, 0.9, 0.2), (1.9, -2.5, 3.6)),
    ]
    for rad, minor, mat, r0, r1 in ring_specs:
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=minor, major_segments=72, minor_segments=16, location=(0, y_base, 1.8))
        rg = bpy.context.active_object
        assign_mat(rg, mat)
        smooth(rg)
        keyframe_rot(rg, f_start, r0)
        keyframe_rot(rg, f_end, (r0[0] + r1[0], r0[1] + r1[1], r0[2] + r1[2]))

    # 4 nodos orbitales de ciencia (Observación, Hipótesis, Experimentación, Validación)
    orb_piv = bpy.data.objects.new("ScienceNodesPivot", None)
    bpy.context.collection.objects.link(orb_piv)
    orb_piv.location = (0, y_base, 1.8)
    keyframe_rot(orb_piv, f_start, (0.15, 0.0, 0.0))
    keyframe_rot(orb_piv, f_end, (0.28, 0.12, math.pi * 1.4))

    for i, nm in enumerate((cyan_em, gold_em, green_em, violet_em)):
        ang = i * (math.pi / 2.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.32, location=(math.cos(ang) * 2.6, math.sin(ang) * 2.6, math.sin(ang * 2) * 0.45))
        nd = bpy.context.active_object
        nd.parent = orb_piv
        assign_mat(nd, nm)
        smooth(nd)

    # 34 partículas luminosas 3D flotando
    p_mat = make_emission_mat("SparkMat2", (0.45, 0.88, 1.0, 1.0), strength=8.0)
    for pi in range(34):
        px = rng.uniform(-5.2, 5.2)
        py = y_base + rng.uniform(-4.0, 5.0)
        pz = rng.uniform(-1.0, 5.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.04, 0.11), location=(px, py, pz))
        sp = bpy.context.active_object
        assign_mat(sp, p_mat if pi % 3 != 0 else gold_em)
        keyframe_loc(sp, f_start, (px, py, pz))
        keyframe_loc(sp, f_end, (px + rng.uniform(-0.8, 0.8), py, pz + rng.uniform(1.0, 2.8)))

    add_light("W2_Key", 'AREA', (-5, y_base - 6, 5.5), 720, (0.35, 0.82, 1.0), size=4.0, target=(0, y_base, 1.8))
    add_light("W2_Rim", 'AREA', (5, y_base + 5, 4.0), 680, (1.0, 0.78, 0.25), size=3.5, target=(0, y_base, 1.8))


def build_world_3_crystal_prism(y_base, f_start, f_end, rng):
    """World 3 (y=72): Prisma de cristal refractivo separando caos rojo de verdad cian/oro/verde."""
    prism_mat = make_pbr_mat("PrismGlass", color=(0.88, 0.96, 1.0, 1.0), metallic=0.0, roughness=0.02,
                             transmission=0.95, ior=1.54)
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=1.95, depth=3.6, location=(0, y_base, 1.8), rotation=(math.pi / 2, 0, math.pi / 6))
    prism = bpy.context.active_object
    assign_mat(prism, prism_mat)
    keyframe_rot(prism, f_start, (math.pi / 2, -0.3, math.pi / 6))
    keyframe_rot(prism, f_end, (math.pi / 2, 0.35, math.pi / 6 + 1.2))

    # Caos rojo (izquierda)
    chaos_mat = make_pbr_mat("ChaosRed", color=(0.95, 0.14, 0.20, 1.0), metallic=0.5, roughness=0.28,
                             emission=(1.0, 0.12, 0.16, 1.0), emission_strength=3.6)
    for ci in range(10):
        lx = rng.uniform(-5.4, -2.0)
        ly = y_base + rng.uniform(-1.8, 1.8)
        lz = rng.uniform(0.3, 3.6)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.18, 0.36), location=(lx, ly, lz))
        co = bpy.context.active_object
        assign_mat(co, chaos_mat)
        keyframe_rot(co, f_start, (0, 0, 0))
        keyframe_rot(co, f_end, (rng.uniform(2, 5), rng.uniform(2, 5), 0))
        keyframe_loc(co, f_start, (lx, ly, lz))
        keyframe_loc(co, f_end, (lx + 0.6, ly, lz + rng.uniform(-0.8, 0.8)))

    # 3 rayos láser alineados (derecha): oro, cian y esmeralda
    beam_specs = [
        ((1.0, 0.80, 0.12, 1.0), 0.72),
        ((0.14, 0.85, 1.0, 1.0), 0.0),
        ((0.20, 0.96, 0.62, 1.0), -0.72),
    ]
    for col, z_off in beam_specs:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.09, depth=5.8, location=(3.6, y_base, 1.8 + z_off), rotation=(0, math.pi / 2, 0))
        bm = bpy.context.active_object
        assign_mat(bm, make_emission_mat(f"Beam_{z_off}", col, strength=14.0))
        smooth(bm)

    add_light("W3_Spot", 'SPOT', (-3.5, y_base - 5.5, 6.2), 1400, (1.0, 0.94, 0.85), size=1.4, target=(0, y_base, 1.8), spot_deg=48)
    add_light("W3_CyanRim", 'AREA', (4.5, y_base - 4.0, 2.5), 620, (0.20, 0.84, 1.0), size=3.0, target=(0, y_base, 1.8))


def build_world_4_gold_finale(y_base, f_start, f_end, rng):
    """World 4 (y=108): Emblema dorado JovenSTEM flotante con partículas bokeh cálidas."""
    gold_mat = make_pbr_mat("FinaleGold", color=(1.0, 0.78, 0.22, 1.0), metallic=1.0, roughness=0.14)
    cyan_em = make_emission_mat("FinaleCyan", (0.16, 0.86, 1.0, 1.0), strength=11.0)
    gold_em = make_emission_mat("FinaleGoldEm", (1.0, 0.82, 0.26, 1.0), strength=9.0)

    emblem_piv = bpy.data.objects.new("FinaleEmblem", None)
    bpy.context.collection.objects.link(emblem_piv)
    emblem_piv.location = (0, y_base, 2.4)
    keyframe_rot(emblem_piv, f_start, (math.radians(78), 0, -0.5))
    keyframe_rot(emblem_piv, f_end, (math.radians(82), 0, 1.25))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.22, major_segments=64, minor_segments=24, location=(0, 0, 0))
    t1 = bpy.context.active_object
    t1.parent = emblem_piv
    assign_mat(t1, gold_mat)
    smooth(t1)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.35, minor_radius=0.06, major_segments=6, minor_segments=16, location=(0, 0, 0))
    t2 = bpy.context.active_object
    t2.parent = emblem_piv
    assign_mat(t2, cyan_em)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.68, location=(0, 0, 0))
    gem = bpy.context.active_object
    gem.parent = emblem_piv
    assign_mat(gem, gold_mat)

    for bi in range(28):
        bx = rng.uniform(-4.8, 4.8)
        by = y_base + rng.uniform(-3.0, 5.0)
        bz = rng.uniform(-1.0, 6.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.06, 0.16), location=(bx, by, bz))
        bk = bpy.context.active_object
        assign_mat(bk, gold_em if bi % 2 == 0 else cyan_em)
        smooth(bk)
        keyframe_loc(bk, f_start, (bx, by, bz))
        keyframe_loc(bk, f_end, (bx, by, bz + rng.uniform(1.2, 3.0)))

    add_light("W4_Key", 'AREA', (-4.0, y_base - 6.0, 6.0), 1100, (1.0, 0.88, 0.62), size=4.0, target=(0, y_base, 2.4))
    add_light("W4_Rim", 'AREA', (4.5, y_base + 4.5, 4.0), 750, (0.20, 0.84, 1.0), size=3.5, target=(0, y_base, 2.4))


def aim_camera(cam, target_empty, frame, cam_loc, target_loc):
    keyframe_loc(cam, frame, cam_loc)
    keyframe_loc(target_empty, frame, target_loc)


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    dur = max(6.0, float(spec.get("duration", 48.0)))
    fps = int(args.fps or spec.get("fps", 30))
    total_frames = max(2, int(round(dur * fps)))

    # Act timestamps (defaults gracefully if omitted)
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

    # Construir los 4 mundos 3D reales
    build_world_1_ocean_compass(total_frames, f_a1, rng)
    build_world_2_science_core(36.0, f_a1, f_a2, rng)
    build_world_3_crystal_prism(72.0, f_a2, f_cta, rng)
    build_world_4_gold_finale(108.0, f_cta, total_frames, rng)

    # Cámara principal con Depth of Field real + Tracking Constraint
    cam_data = bpy.data.cameras.new("CinemaCam")
    cam_data.lens = 34.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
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

    # Vuelo cinematográfico por los 4 mundos (cortes limpios usando CONSTANT/LINEAR/BEZIER)
    # Acto 1: Océano 3D -> close-up hero de la Brújula
    aim_camera(cam, target, 1, (-1.8, -11.5, 0.25), (0.0, 2.0, 1.35))
    aim_camera(cam, target, max(2, f_a1 // 2), (1.1, -7.8, 2.35), (0.0, 0.0, 1.32))
    aim_camera(cam, target, f_a1 - 1, (2.4, -6.9, 1.95), (0.0, 0.0, 1.25))

    # Acto 2: Núcleo Holográfico Científico
    aim_camera(cam, target, f_a1, (-5.2, 36.0 - 8.6, 2.9), (0.0, 36.0, 1.8))
    aim_camera(cam, target, (f_a1 + f_a2) // 2, (0.4, 36.0 - 7.8, 1.6), (0.0, 36.0, 1.8))
    aim_camera(cam, target, f_a2 - 1, (5.4, 36.0 - 8.2, 2.8), (0.0, 36.0, 1.8))

    # Acto 3: Prisma Refractivo Verdad vs. Rumor
    aim_camera(cam, target, f_a2, (-3.8, 72.0 - 9.8, 2.5), (0.0, 72.0, 1.8))
    aim_camera(cam, target, f_cta - 1, (2.2, 72.0 - 8.4, 2.1), (0.2, 72.0, 1.8))

    # Acto 4: Emblema Dorado Finale
    aim_camera(cam, target, f_cta, (0.0, 108.0 - 9.2, 1.9), (0.0, 108.0, 2.4))
    aim_camera(cam, target, total_frames, (0.6, 108.0 - 7.6, 2.4), (0.0, 108.0, 2.4))

    # Forzar interpolación CONSTANT justo antes de cada salto de mundo para evitar vuelos borrosos entre mundos
    for obj in (cam, target):
        ad = obj.animation_data
        if ad and ad.action:
            fcurves = getattr(ad.action, "fcurves", [])
            for fc in fcurves:
                for kp in fc.keyframe_points:
                    fr = int(round(kp.co.x))
                    if fr in (f_a1 - 1, f_a2 - 1, f_cta - 1):
                        kp.interpolation = 'CONSTANT'
                    else:
                        kp.interpolation = 'BEZIER'

    if args.test_frame >= 0:
        scene.frame_set(max(1, min(total_frames, args.test_frame)))
        bpy.ops.render.render(write_still=True)
        print(f"TEST_FRAME_OK: {args.out}")
    else:
        bpy.ops.render.render(animation=True)
        print(f"BLENDER_RENDER_OK: {args.out}")


if __name__ == "__main__":
    main()
