#!/usr/bin/env python3
"""
engine/scenes/common.py — Utilidades compartidas para Blender 5.0.1 (EEVEE Next, 6.9 GiB RAM).
- Verifica API Blender 5.0: action.layers[0].strips[0].channelbag(action_slot).fcurves
- Rigs de iluminación Three-Point: cálida ("conocimiento") y fría ("incertidumbre")
- Carga limpia de colecciones desde hero_props.blend o modelos .glb/.gltf
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = ROOT / "engine" / "assets"
HDRI_NIGHT = ASSETS_DIR / "hdris" / "night_sky.hdr"
HDRI_STUDIO = ASSETS_DIR / "hdris" / "studio_gold.hdr"
TEX_DIR = ASSETS_DIR / "textures"
GEN_DIR = ASSETS_DIR / "generated"
MODELS_DIR = ASSETS_DIR / "models"
HERO_BLEND = MODELS_DIR / "hero_props.blend"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_bsdf_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return True
    return False


def assign_mat(obj, mat):
    if obj is None or getattr(obj, "data", None) is None or not hasattr(obj.data, "materials"):
        return
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def smooth(obj):
    if obj is None or obj.type != 'MESH':
        return
    try:
        for p in obj.data.polygons:
            p.use_smooth = True
    except Exception:
        pass


def get_fcurves_50(obj):
    """Devuelve la colección fcurves compatible con Blender 5.0 (layers/slots/channelbag)."""
    ad = getattr(obj, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    if hasattr(act, "layers") and act.layers:
        slot = getattr(ad, "action_slot", None)
        out = []
        for lyr in act.layers:
            for st in getattr(lyr, "strips", []):
                if hasattr(st, "channelbag") and slot is not None:
                    cb = st.channelbag(slot)
                    if cb and hasattr(cb, "fcurves"):
                        out.extend(list(cb.fcurves))
        return out
    return []


def set_bezier_ease(obj, interp: str = 'BEZIER', easing: str = 'EASE_IN_OUT'):
    """Aplica Bezier Ease In-Out / Ease Out a todos los keyframes (Blender 5.0 API)."""
    for fc in get_fcurves_50(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            if hasattr(kp, "easing"):
                kp.easing = easing


def kf_loc(obj, frame: int, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=max(1, int(frame)))


def kf_rot(obj, frame: int, rot):
    obj.rotation_euler = rot
    obj.keyframe_insert(data_path="rotation_euler", frame=max(1, int(frame)))


def kf_scale(obj, frame: int, scale):
    obj.scale = scale
    obj.keyframe_insert(data_path="scale", frame=max(1, int(frame)))


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def make_pbr_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.38,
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


def make_image_mat(name, img_path: Path, roughness=0.52, metallic=0.0, emit_strength=0.0,
                   alpha_blend=False):
    mat = bpy.data.materials.new(name=name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    if Path(img_path).exists():
        img = bpy.data.images.load(str(img_path), check_existing=True)
        tex.image = img
    if bsdf:
        set_bsdf_input(bsdf, ["Roughness"], roughness)
        set_bsdf_input(bsdf, ["Metallic"], metallic)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emit_strength > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            set_bsdf_input(bsdf, ["Emission Strength"], emit_strength)
        if alpha_blend:
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
                if hasattr(mat, attr):
                    try:
                        setattr(mat, attr, val)
                    except Exception:
                        pass
    return mat


def load_blend_collection(blend_path: Path, col_name: str, parent=None, loc=(0, 0, 0), scale=1.0):
    """Importa una colección nombrada desde un .blend usando bpy.data.libraries.load."""
    bp = Path(blend_path)
    if not bp.exists():
        raise FileNotFoundError(f"No existe biblioteca .blend: {bp}")
    with bpy.data.libraries.load(str(bp), link=False) as (data_from, data_to):
        if col_name not in data_from.collections:
            raise KeyError(f"Colección '{col_name}' no encontrada en {bp.name}: {data_from.collections}")
        data_to.collections = [col_name]
    col = data_to.collections[0]
    root = bpy.data.objects.new(f"Inst_{col_name}", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    if parent is not None:
        root.parent = parent
    bpy.context.scene.collection.children.link(col)
    top_objs = [o for o in col.objects if o.parent is None]
    for o in top_objs:
        o.parent = root
    return root, col


def load_glb_asset(glb_path: Path, name: str = "GLB_Root", loc=(0, 0, 0), scale=1.0):
    """Importa un archivo .glb/.gltf bajo un Empty padre."""
    gp = Path(glb_path)
    if not gp.exists():
        raise FileNotFoundError(f"No existe GLB: {gp}")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gp))
    added = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    for o in added:
        if o.parent is None:
            o.parent = root
    return root, added


def find_obj_by_prefix(col_or_objs, prefix: str):
    objs = col_or_objs.objects if hasattr(col_or_objs, "objects") else col_or_objs
    for o in objs:
        if o.name.startswith(prefix):
            return o
    return None


def setup_world_night(bg_strength=0.45, refl_strength=0.22):
    """Cielo azul noche documental con gradiente + sutil nebulosa y HDRI atenuado para reflejos."""
    world = bpy.data.worlds.new("NightDocWorld")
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
    bg_cam.inputs["Strength"].default_value = bg_strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    grad = nt.nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].position = 0.0
    grad.color_ramp.elements[0].color = (0.018, 0.044, 0.105, 1.0)
    grad.color_ramp.elements[1].position = 0.55
    grad.color_ramp.elements[1].color = (0.004, 0.011, 0.032, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], grad.inputs["Fac"])
    nt.links.new(grad.outputs["Color"], bg_cam.inputs["Color"])

    bg_refl = nt.nodes.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = refl_strength
    hp = HDRI_STUDIO if HDRI_STUDIO.exists() else HDRI_NIGHT
    if hp.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hp), check_existing=True)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.inputs["Factor"].default_value = 0.80
        tint.inputs["B"].default_value = (0.30, 0.45, 0.72, 1.0)
        nt.links.new(env.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], bg_refl.inputs["Color"])
    else:
        bg_refl.inputs["Color"].default_value = (0.04, 0.09, 0.20, 1.0)

    nt.links.new(lp.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    nt.links.new(bg_refl.outputs["Background"], mix_cam.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])


def setup_world_studio_warm(bg_color=(0.032, 0.082, 0.21, 1.0), refl_strength=0.40):
    """Fondo juvenil EdTech azul cobalto luminoso con reflejos cálidos."""
    world = bpy.data.worlds.new("WarmDocWorld")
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
    bg_cam.inputs["Color"].default_value = bg_color
    bg_cam.inputs["Strength"].default_value = 0.85

    bg_refl = nt.nodes.new("ShaderNodeBackground")
    bg_refl.inputs["Strength"].default_value = refl_strength
    if HDRI_STUDIO.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(HDRI_STUDIO), check_existing=True)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.inputs["Factor"].default_value = 0.55
        tint.inputs["B"].default_value = (1.0, 0.88, 0.68, 1.0)
        nt.links.new(env.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], bg_refl.inputs["Color"])
    else:
        bg_refl.inputs["Color"].default_value = (0.35, 0.28, 0.18, 1.0)

    nt.links.new(lp.outputs["Is Camera Ray"], mix_cam.inputs["Fac"])
    nt.links.new(bg_refl.outputs["Background"], mix_cam.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])


def add_light(name, ltype, loc, energy, color=(1, 1, 1), size=2.0, target=None, spot_deg=45.0, glossy=True):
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
        ld.spot_blend = 0.50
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


def setup_lighting_warm(center=(0, 0, 0.5), scale=1.0):
    """Iluminación Three-Point cálida ('conocimiento')."""
    cx, cy, cz = center
    s = scale
    add_light("Key_Warm", 'AREA', (cx - 3.6 * s, cy - 4.2 * s, cz + 4.4 * s), 680 * s * s, (1.0, 0.90, 0.72), size=3.2 * s, target=center)
    add_light("Fill_Cool", 'AREA', (cx + 4.4 * s, cy - 3.4 * s, cz + 2.6 * s), 220 * s * s, (0.64, 0.80, 1.0), size=4.0 * s, target=center, glossy=False)
    add_light("Rim_Gold", 'AREA', (cx + 1.5 * s, cy + 4.2 * s, cz + 3.2 * s), 420 * s * s, (1.0, 0.82, 0.44), size=2.8 * s, target=center, glossy=False)


def setup_lighting_cool(center=(0, 0, 0.5), scale=1.0):
    """Iluminación Three-Point fría ('incertidumbre')."""
    cx, cy, cz = center
    s = scale
    add_light("Key_Moon", 'AREA', (cx - 4.5 * s, cy + 8.0 * s, cz + 7.5 * s), 720 * s * s, (0.72, 0.84, 1.0), size=5.0 * s, target=center)
    add_light("Fill_Navy", 'AREA', (cx + 5.0 * s, cy - 4.0 * s, cz + 3.0 * s), 190 * s * s, (0.36, 0.56, 0.92), size=5.0 * s, target=center, glossy=False)
    add_light("Rim_Pale", 'AREA', (cx, cy + 5.5 * s, cz + 3.5 * s), 340 * s * s, (0.94, 0.86, 0.64), size=3.5 * s, target=center, glossy=False)


def make_camera(name="DocCam", lens=42.0, fstop=3.6, focus_obj=None, loc=(0, -6, 2), target=(0, 0, 0.5)):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 200.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    bpy.context.scene.camera = cam

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = target
    cd.dof.focus_object = focus_obj if focus_obj is not None else tgt

    tr = cam.constraints.new(type='TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    return cam, tgt


def configure_render(scene, fps=24, samples=16, res_scale=67, out_path="out.png",
                     test_frame=-1, motion_blur=False, width=1080, height=1920):
    scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(scene, "eevee"):
        ee = scene.eevee
        for attr, val in (
            ("taa_render_samples", max(4, samples)),
            ("use_raytracing", True),
            ("use_shadows", True),
            ("use_volumetric_shadows", False),
            ("volumetric_tile_size", '4'),
            ("volumetric_samples", 24),
        ):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    scene.render.resolution_x = int(width)
    scene.render.resolution_y = int(height)
    scene.render.resolution_percentage = int(res_scale)
    scene.render.fps = int(fps)
    scene.render.use_motion_blur = bool(motion_blur)
    if motion_blur:
        scene.render.motion_blur_shutter = 0.35
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    scene.view_settings.exposure = 0.24

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = 'PNG'
    if test_frame >= 0:
        scene.render.filepath = str(out_p)
    else:
        scene.render.filepath = str(out_p.with_suffix("") / "frame_")
        out_p.with_suffix("").mkdir(parents=True, exist_ok=True)


def make_rich_oak_desk_mat(name="RichOakDeskMat"):
    """Madera roble miel PBR con veta real (wood_table_diff/rough/nor) + Ambient Occlusion."""
    mat = make_pbr_mat(name, color=(0.54, 0.36, 0.20, 1.0), roughness=0.42, coat=0.22)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    diff = TEX_DIR / "wood_table_diff.jpg"
    rough = TEX_DIR / "wood_table_rough.jpg"
    nor = TEX_DIR / "wood_table_nor.jpg"
    if diff.exists():
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(str(diff), check_existing=True)
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 1.18
        hsv.inputs["Value"].default_value = 2.05
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.55
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = 'RGBA'
        mix_ao.blend_type = 'MULTIPLY'
        mix_ao.inputs["Factor"].default_value = 0.45
        nt.links.new(td.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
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
        nm.inputs["Strength"].default_value = 0.72
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_lab_backdrop(width=18.0, y_wall=3.5, z_base=-0.3):
    """Pared real de salón/laboratorio STEM con estantes flotantes, pósters y libros en bokeh."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, y_wall, z_base + 4.2), rotation=(math.pi / 2, 0, 0))
    wall = bpy.context.active_object
    wall.scale = (width, 9.0, 1.0)
    w_mat = make_pbr_mat("LabWallMat", color=(0.06, 0.14, 0.30, 1.0), roughness=0.82)
    p_nor = TEX_DIR / "plaster_wall_nor.jpg"
    if p_nor.exists():
        nt = w_mat.node_tree
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(p_nor), check_existing=True)
        tn.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.55
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], nt.nodes.get("Principled BSDF").inputs["Normal"])
    assign_mat(wall, w_mat)

    # Zoclo madera cálida en la base de la pared
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_wall - 0.08, z_base + 0.55))
    wain = bpy.context.active_object
    wain.scale = (width, 0.12, 1.1)
    assign_mat(wain, make_pbr_mat("WainscotOak", (0.28, 0.18, 0.10, 1.0), roughness=0.58))

    # 2 estantes flotantes con libros, matraces y globo
    shelf_mat = make_pbr_mat("ShelfOak", (0.58, 0.38, 0.20, 1.0), roughness=0.46)
    for sx, sz in [(-3.0, z_base + 2.55), (3.0, z_base + 2.55)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, y_wall - 0.42, sz))
        sh = bpy.context.active_object
        sh.scale = (3.6, 0.72, 0.12)
        assign_mat(sh, shelf_mat)
    try:
        load_blend_collection(HERO_BLEND, "Prop_BookStack", loc=(-3.9, y_wall - 0.42, z_base + 2.61), scale=1.05)
        load_blend_collection(HERO_BLEND, "Prop_Beaker", loc=(-2.6, y_wall - 0.40, z_base + 2.61), scale=1.05)
        load_blend_collection(HERO_BLEND, "Prop_Globe", loc=(2.5, y_wall - 0.42, z_base + 2.61), scale=1.18)
        load_blend_collection(HERO_BLEND, "Prop_PottedPlant", loc=(3.8, y_wall - 0.42, z_base + 2.61), scale=1.05)
        load_blend_collection(HERO_BLEND, "Prop_FramedPoster1", loc=(-1.3, y_wall - 0.08, z_base + 4.35), scale=1.05)
        load_blend_collection(HERO_BLEND, "Prop_FramedPoster2", loc=(1.3, y_wall - 0.08, z_base + 4.35), scale=1.05)
    except Exception:
        pass
    # Luz cálida rasante iluminando el fondo del salón sin competir con el frente
    add_light("BackdropGlow", 'AREA', (0.0, y_wall - 2.0, z_base + 5.2), 380, (0.55, 0.78, 1.0), size=6.0, target=(0, y_wall, z_base + 3.2), glossy=False)


def add_starfield_sky(count=110, y_min=20.0, y_max=34.0, z_min=3.0, z_max=19.0):
    """Campo estelar fino variado para escenas nocturnas oceánicas."""
    import random as _rnd
    rng = _rnd.Random(909)
    sm = make_pbr_mat("SkyStar", (0.86, 0.94, 1.0, 1.0), emission=(0.86, 0.94, 1.0, 1.0), em_str=2.6, use_ao=False) if False else bpy.data.materials.new("SkyStar")
    sm.use_nodes = True
    nt = sm.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.84, 0.92, 1.0, 1.0)
    em.inputs["Strength"].default_value = 2.6
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    for _ in range(count):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=4, radius=rng.uniform(0.025, 0.075),
                                             location=(rng.uniform(-18.0, 18.0), rng.uniform(y_min, y_max), rng.uniform(z_min, z_max)))
        assign_mat(bpy.context.active_object, sm)


def finish_render(scene, test_frame: int, out_path: str):
    if test_frame >= 0:
        f = max(scene.frame_start, min(scene.frame_end, int(test_frame)))
        scene.frame_set(f)
        bpy.ops.render.render(write_still=True)
        print(f"TEST_FRAME_OK: {out_path} (f={f})", flush=True)
    else:
        bpy.ops.render.render(animation=True)
        print(f"SCENE_RENDER_OK: {out_path}", flush=True)
