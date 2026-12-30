#!/usr/bin/env python3
"""
engine/_build_hero_props.py — Construye la biblioteca reusable hero_props.blend (Blender 5.0.1).
Cada objeto principal vive en su propia Collection nombrada (Prop_*) para importarse desde
las escenas A–K mediante bpy.data.libraries.load.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
GEN_DIR = ROOT / "engine" / "assets" / "generated"
TEX_DIR = ROOT / "engine" / "assets" / "textures"
THUMB_PATH = ROOT / "exportar" / "miniaturas" / "0.4_youtube_thumb.png"


def parse_out():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    if "--out" in argv:
        return Path(argv[argv.index("--out") + 1])
    return ROOT / "engine" / "assets" / "models" / "hero_props.blend"


def set_bsdf(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def make_mat(name, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.4,
             coat=0.0, alpha=1.0, emission=None, em_str=0.0, rough_tex=None,
             bump_scale=0.0, bump_str=0.0, use_ao=True):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_bsdf(bsdf, ["Base Color"], color)
    set_bsdf(bsdf, ["Metallic"], metallic)
    set_bsdf(bsdf, ["Roughness"], roughness)
    set_bsdf(bsdf, ["Coat Weight", "Clearcoat"], coat)
    set_bsdf(bsdf, ["Alpha"], alpha)
    if use_ao and alpha > 0.98 and em_str == 0.0:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.28
        ao.inputs["Color"].default_value = color
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = 'RGBA'
        mix_ao.blend_type = 'MULTIPLY'
        mix_ao.inputs["Factor"].default_value = 0.36
        mix_ao.inputs["A"].default_value = color
        nt.links.new(ao.outputs["AO"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    if bump_scale > 0.0 and bump_str > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bump_scale
        nz.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    if emission is not None and em_str > 0:
        set_bsdf(bsdf, ["Emission Color", "Emission"], emission)
        set_bsdf(bsdf, ["Emission Strength"], em_str)
    if rough_tex and Path(rough_tex).exists():
        img = bpy.data.images.load(str(rough_tex), check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = img
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.08, roughness - 0.14)
        mr.inputs["To Max"].default_value = min(0.75, roughness + 0.16)
        nt.links.new(tn.outputs["Color"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    if alpha < 0.99:
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            if hasattr(mat, attr):
                try:
                    setattr(mat, attr, val)
                except Exception:
                    pass
    return mat


def make_img_mat(name, path: Path, roughness=0.48, emit=0.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_bsdf(bsdf, ["Roughness"], roughness)
    if path.exists():
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(path), check_existing=True)
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        if emit > 0:
            nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
            set_bsdf(bsdf, ["Emission Strength"], emit)
    return mat


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def assign(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
        if len(obj.data.polygons) >= 12 and "EdgeSplit" not in obj.modifiers:
            es = obj.modifiers.new("EdgeSplit", type='EDGE_SPLIT')
            es.split_angle = math.radians(38)


def new_col(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def add_uv_plane(name, w, h, loc, rot, mat, col):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v1 = bm.verts.new((-w / 2, -h / 2, 0))
    v2 = bm.verts.new((w / 2, -h / 2, 0))
    v3 = bm.verts.new((w / 2, h / 2, 0))
    v4 = bm.verts.new((-w / 2, h / 2, 0))
    face = bm.faces.new((v1, v2, v3, v4))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(face.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    assign(obj, mat)
    link_to_col(obj, col)
    return obj


def add_uv_disc(name, radius, loc, mat, col, segs=48):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((math.cos(2 * math.pi * i / segs) * radius,
                           math.sin(2 * math.pi * i / segs) * radius, 0)) for i in range(segs)]
    face = bm.faces.new(verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for lp in face.loops:
        co = lp.vert.co
        lp[uv_layer].uv = (0.5 + co.x / (2 * radius), 0.5 + co.y / (2 * radius))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    assign(obj, mat)
    link_to_col(obj, col)
    return obj


def add_bevel(obj, w=0.015, segs=2):
    m = obj.modifiers.new("Bevel", type='BEVEL')
    m.width = w
    m.segments = segs


def subsurf(obj, levels=2):
    if obj.type == 'MESH':
        m = obj.modifiers.new("Subsurf", type='SUBSURF')
        m.levels = levels
        m.render_levels = levels
        for p in obj.data.polygons:
            p.use_smooth = True


def main():
    out_path = parse_out()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    metal_rough = TEX_DIR / "metal_rough.jpg"
    m_brass = make_mat("AgedBrass", (0.94, 0.72, 0.22, 1.0), metallic=0.95, roughness=0.22, coat=0.3, rough_tex=metal_rough)
    m_brass_dark = make_mat("DarkBrass", (0.44, 0.30, 0.12, 1.0), metallic=0.90, roughness=0.32, rough_tex=metal_rough)
    m_cobalt = make_mat("SchoolCobalt", (0.11, 0.31, 0.85, 1.0), metallic=0.14, roughness=0.38, coat=0.32, bump_scale=55.0, bump_str=0.06)
    m_yellow = make_mat("SchoolYellow", (0.98, 0.80, 0.08, 1.0), metallic=0.05, roughness=0.32, coat=0.38, bump_scale=42.0, bump_str=0.04)
    m_mint = make_mat("SchoolMint", (0.06, 0.72, 0.50, 1.0), roughness=0.36, coat=0.24, bump_scale=42.0, bump_str=0.04)
    m_coral = make_mat("SchoolCoral", (0.96, 0.25, 0.37, 1.0), roughness=0.36, coat=0.24, bump_scale=42.0, bump_str=0.04)
    m_white = make_mat("ObsWhite", (0.94, 0.96, 0.99, 1.0), roughness=0.26, coat=0.50, bump_scale=35.0, bump_str=0.03)
    m_iron = make_mat("MatteIron", (0.10, 0.16, 0.28, 1.0), metallic=0.72, roughness=0.32, rough_tex=metal_rough)
    m_wood = make_mat("WalnutWood", (0.44, 0.26, 0.14, 1.0), roughness=0.42, coat=0.22, bump_scale=28.0, bump_str=0.14)
    m_wood_lt = make_mat("WarmOak", (0.98, 0.80, 0.08, 1.0), roughness=0.34, coat=0.30)
    m_cream = make_mat("PaperCream", (0.99, 0.98, 0.90, 1.0), roughness=0.72, bump_scale=90.0, bump_str=0.05)
    m_navy = m_cobalt
    m_glass = make_mat("ClearGlass", (0.84, 0.96, 1.0, 1.0), roughness=0.04, alpha=0.22, coat=1.0)
    m_liquid = make_mat("LabLiquid", (0.04, 0.78, 0.84, 1.0), roughness=0.08, coat=1.0, alpha=1.0, emission=(0.06, 0.82, 0.88, 1.0), em_str=0.85)
    m_ruby = make_mat("CompassRuby", (0.96, 0.20, 0.30, 1.0), metallic=0.35, roughness=0.22)
    m_steel = make_mat("BrushedSteel", (0.84, 0.88, 0.94, 1.0), metallic=0.95, roughness=0.20, rough_tex=metal_rough)
    m_terra = make_mat("Terracotta", (0.82, 0.36, 0.20, 1.0), roughness=0.74, bump_scale=65.0, bump_str=0.18)
    m_soil = make_mat("PottingSoil", (0.14, 0.09, 0.06, 1.0), roughness=0.94, bump_scale=80.0, bump_str=0.32)
    m_leaf = make_mat("BotanicalLeaf", (0.14, 0.64, 0.26, 1.0), roughness=0.38, coat=0.22, bump_scale=48.0, bump_str=0.10)
    m_silh = make_mat("SilhouetteDark", (0.08, 0.22, 0.52, 1.0), roughness=0.58, coat=0.14, bump_scale=85.0, bump_str=0.08)
    m_skin = make_mat("WarmSilhouetteHand", (0.56, 0.40, 0.30, 1.0), roughness=0.54)
    m_sail = make_mat("CanvasSail", (0.97, 0.97, 0.94, 1.0), roughness=0.72)
    m_red_brick = make_mat("LighthouseRed", (0.62, 0.15, 0.13, 1.0), roughness=0.68)
    m_rock = make_mat("CoastRock", (0.14, 0.15, 0.17, 1.0), roughness=0.88)
    m_beacon = make_mat("BeaconGlow", (1.0, 0.88, 0.54, 1.0), roughness=0.1, emission=(1.0, 0.86, 0.46, 1.0), em_str=3.5)
    m_ti = make_mat("DarkTitanium", (0.09, 0.10, 0.13, 1.0), metallic=0.9, roughness=0.22, coat=0.35)
    m_rose = make_img_mat("CompassRoseMat", GEN_DIR / "compass_rose_2k.png", roughness=0.35)
    m_nb_pg = make_img_mat("NotebookPageMat", GEN_DIR / "notebook_hypothesis_2k.png", roughness=0.68)
    m_ruler = make_img_mat("RulerFaceMat", GEN_DIR / "ruler_2k.png", roughness=0.46)
    m_thumb = make_img_mat("YTThumbMat", THUMB_PATH, roughness=0.22, emit=0.78)

    # 1. Prop_YouthSilhouette (~1.72m tall, grounded at z=0, HIGH-POLY young explorer w/ hoodie & backpack)
    col = new_col("Prop_YouthSilhouette")
    m_hair = make_mat("ExplorerHair", (0.12, 0.08, 0.06, 1.0), roughness=0.62)
    m_jeans = make_mat("ExplorerJeans", (0.09, 0.14, 0.28, 1.0), roughness=0.72)
    m_pack = make_mat("ExplorerPack", (0.16, 0.22, 0.36, 1.0), roughness=0.66)
    y_parts = [
        ("LegL", 'CYL', (-0.105, 0, 0.50), (0.088, 0.088, 0.90), m_jeans, 1),
        ("LegR", 'CYL', (0.105, 0, 0.50), (0.088, 0.088, 0.90), m_jeans, 1),
        ("ShoeL", 'SPH', (-0.105, 0.06, 0.06), (0.085, 0.14, 0.065), m_white, 2),
        ("ShoeR", 'SPH', (0.105, 0.06, 0.06), (0.085, 0.14, 0.065), m_white, 2),
        ("Torso", 'SPH', (0, 0, 1.08), (0.245, 0.165, 0.36), m_silh, 2),
        ("Hood", 'SPH', (0, -0.07, 1.41), (0.18, 0.12, 0.10), m_silh, 2),
        ("Pack", 'CUBE', (0, -0.18, 1.14), (0.30, 0.16, 0.38), m_pack, 2),
        ("StrapL", 'CUBE', (-0.12, -0.02, 1.24), (0.045, 0.24, 0.28), m_yellow, 1),
        ("StrapR", 'CUBE', (0.12, -0.02, 1.24), (0.045, 0.24, 0.28), m_yellow, 1),
        ("ShoulderL", 'SPH', (-0.235, 0.0, 1.32), (0.095, 0.095, 0.095), m_silh, 2),
        ("ShoulderR", 'SPH', (0.235, 0.0, 1.32), (0.095, 0.095, 0.095), m_silh, 2),
        ("ArmL", 'CYL', (-0.27, 0.01, 1.07), (0.062, 0.062, 0.48), m_silh, 1),
        ("ArmR", 'CYL', (0.27, 0.01, 1.07), (0.062, 0.062, 0.48), m_silh, 1),
        ("HandL", 'SPH', (-0.30, 0.02, 0.81), (0.055, 0.055, 0.065), m_skin, 2),
        ("HandR", 'SPH', (0.30, 0.02, 0.81), (0.055, 0.055, 0.065), m_skin, 2),
        ("Neck", 'CYL', (0, 0, 1.46), (0.056, 0.056, 0.12), m_skin, 1),
        ("Head", 'SPH', (0, 0.02, 1.61), (0.132, 0.132, 0.148), m_skin, 2),
        ("Hair", 'SPH', (0, -0.015, 1.67), (0.142, 0.145, 0.122), m_hair, 2),
    ]
    for nm, kind, loc, sz, mat, lvl in y_parts:
        if kind == 'CYL':
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=sz[0], depth=sz[2], location=loc)
        elif kind == 'CUBE':
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
            bpy.context.active_object.scale = sz
            add_bevel(bpy.context.active_object, 0.03, 2)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1.0, location=loc)
            bpy.context.active_object.scale = sz
        o = bpy.context.active_object
        o.name = f"Youth_{nm}"
        if nm == "ArmL":
            o.rotation_euler = (0.04, 0.13, 0)
        elif nm == "ArmR":
            o.rotation_euler = (0.04, -0.13, 0)
        assign(o, mat); subsurf(o, lvl); link_to_col(o, col)

    # Helper to build detailed hinged compass into any collection
    def build_compass_into(col_c, prefix="C"):
        root = bpy.data.objects.new(f"{prefix}_CompassRoot", None)
        link_to_col(root, col_c)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.46, depth=0.14, location=(0, 0, 0))
        body = bpy.context.active_object
        body.name = f"{prefix}_Body"
        add_bevel(body, 0.02, 3)
        assign(body, m_brass)
        smooth(body)
        body.parent = root
        link_to_col(body, col_c)

        bpy.ops.mesh.primitive_torus_add(major_radius=0.44, minor_radius=0.045, major_segments=48, minor_segments=16, location=(0, 0, 0.065))
        rim = bpy.context.active_object
        rim.name = f"{prefix}_Rim"
        assign(rim, m_brass_dark)
        smooth(rim)
        rim.parent = root
        link_to_col(rim, col_c)

        dial = add_uv_disc(f"{prefix}_Dial", 0.40, (0, 0, 0.080), m_rose, col_c, segs=48)
        dial.parent = root

        # Needle pivot
        npiv = bpy.data.objects.new(f"{prefix}_Compass_Needle", None)
        npiv.location = (0, 0, 0.105)
        npiv.parent = root
        link_to_col(npiv, col_c)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.055, depth=0.33, location=(0, 0.165, 0), rotation=(-math.pi / 2, 0, 0))
        nn = bpy.context.active_object
        nn.scale = (1.0, 0.25, 1.0)
        nn.parent = npiv
        assign(nn, m_ruby)
        link_to_col(nn, col_c)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.055, depth=0.33, location=(0, -0.165, 0), rotation=(math.pi / 2, 0, 0))
        ns = bpy.context.active_object
        ns.scale = (1.0, 0.25, 1.0)
        ns.parent = npiv
        assign(ns, m_steel)
        link_to_col(ns, col_c)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.042, location=(0, 0, 0.012))
        cap = bpy.context.active_object
        cap.parent = npiv
        assign(cap, m_brass)
        smooth(cap)
        link_to_col(cap, col_c)

        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.41, depth=0.015, location=(0, 0, 0.128))
        gl = bpy.context.active_object
        gl.name = f"{prefix}_Glass"
        assign(gl, m_glass)
        smooth(gl)
        gl.parent = root
        link_to_col(gl, col_c)

        # Hanging bail loop at +Y (North)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.11, minor_radius=0.018, major_segments=24, minor_segments=10, location=(0, 0.56, 0.0))
        bail = bpy.context.active_object
        bail.name = f"{prefix}_Bail"
        assign(bail, m_brass)
        smooth(bail)
        bail.parent = root
        link_to_col(bail, col_c)

        # Hinged lid pivoted cleanly at -Y edge (opens toward viewer/back)
        lpiv = bpy.data.objects.new(f"{prefix}_Compass_Lid", None)
        lpiv.location = (0, 0.45, 0.092)
        lpiv.parent = root
        link_to_col(lpiv, col_c)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.45, depth=0.045, location=(0, -0.45, 0.02))
        lid = bpy.context.active_object
        lid.name = f"{prefix}_LidMesh"
        add_bevel(lid, 0.012, 2)
        assign(lid, m_brass)
        smooth(lid)
        lid.parent = lpiv
        link_to_col(lid, col_c)
        return root

    # 2. Prop_Compass
    col = new_col("Prop_Compass")
    build_compass_into(col, prefix="Solo")

    # 3. Prop_HandWithCompass
    col = new_col("Prop_HandWithCompass")
    c_root = build_compass_into(col, prefix="Hand")
    c_root.location = (0, 0, 0.14)
    # Palm + wrist + forearm + curved fingers cradling compass
    h_parts = [
        ("Forearm", 'CYL', (0, -1.18, -0.18), (0.24, 0.24, 1.35), (math.radians(78), 0, 0)),
        ("Palm", 'CUBE', (0, -0.14, -0.05), (0.92, 0.86, 0.22), (0.05, 0, 0)),
        ("Thumb", 'CYL', (-0.54, -0.06, 0.06), (0.10, 0.10, 0.56), (math.radians(66), 0, -0.35)),
        ("Finger1", 'CYL', (-0.34, 0.36, 0.02), (0.08, 0.08, 0.44), (math.radians(64), 0, 0.12)),
        ("Finger2", 'CYL', (-0.11, 0.43, 0.02), (0.08, 0.08, 0.48), (math.radians(62), 0, 0.04)),
        ("Finger3", 'CYL', (0.13, 0.41, 0.02), (0.075, 0.075, 0.44), (math.radians(64), 0, -0.06)),
        ("Finger4", 'CYL', (0.35, 0.33, 0.02), (0.068, 0.068, 0.36), (math.radians(68), 0, -0.14)),
    ]
    for nm, kind, loc, sz, rot in h_parts:
        if kind == 'CYL':
            bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=sz[0], depth=sz[2], location=loc, rotation=rot)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
            bpy.context.active_object.scale = sz
            add_bevel(bpy.context.active_object, 0.08, 3)
        o = bpy.context.active_object
        o.name = f"Hand_{nm}"
        assign(o, m_skin if nm != "Forearm" else m_silh)
        smooth(o)
        link_to_col(o, col)

    # 4. Prop_Magnifier
    col = new_col("Prop_Magnifier")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.036, major_segments=48, minor_segments=16, location=(0, 0, 0))
    fr = bpy.context.active_object
    assign(fr, m_brass); smooth(fr); link_to_col(fr, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.32, location=(0, 0, 0))
    ln = bpy.context.active_object
    ln.scale = (1.0, 1.0, 0.14)
    assign(ln, m_glass); smooth(ln); link_to_col(ln, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.048, depth=0.14, location=(0, -0.42, 0), rotation=(math.pi / 2, 0, 0))
    fer = bpy.context.active_object
    assign(fer, m_brass_dark); smooth(fer); link_to_col(fer, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.056, depth=0.62, location=(0, -0.78, 0), rotation=(math.pi / 2, 0, 0))
    hdl = bpy.context.active_object
    assign(hdl, m_wood); smooth(hdl); link_to_col(hdl, col)

    # 5. Prop_PottedPlant (grounded at z=0, zero coplanar soil overlap)
    col = new_col("Prop_PottedPlant")
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.20, radius2=0.27, depth=0.38, location=(0, 0, 0.19))
    pot = bpy.context.active_object
    assign(pot, m_terra); smooth(pot); link_to_col(pot, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.265, minor_radius=0.032, major_segments=28, minor_segments=12, location=(0, 0, 0.39))
    pr = bpy.context.active_object
    assign(pr, m_terra); smooth(pr); link_to_col(pr, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.235, depth=0.032, location=(0, 0, 0.398))
    soil = bpy.context.active_object
    assign(soil, m_soil); link_to_col(soil, col)
    for li in range(9):
        ang = li * (2 * math.pi / 9.0) + (li % 2) * 0.18
        h_off = 0.66 + (li % 3) * 0.09
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.014, depth=0.34 + (li % 3) * 0.06,
                                            location=(math.cos(ang) * 0.06, math.sin(ang) * 0.06, 0.54),
                                            rotation=(math.sin(ang) * 0.36, -math.cos(ang) * 0.36, 0))
        st = bpy.context.active_object
        assign(st, m_leaf); smooth(st); link_to_col(st, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.145,
                                             location=(math.cos(ang) * (0.18 + (li % 2) * 0.04), math.sin(ang) * (0.18 + (li % 2) * 0.04), h_off),
                                             rotation=(0.45, 0.2, ang))
        lf = bpy.context.active_object
        lf.scale = (1.38, 0.60, 0.12)
        assign(lf, m_leaf); subsurf(lf, 1); link_to_col(lf, col)

    # 6. Prop_Notebook (grounded at z=0)
    col = new_col("Prop_Notebook")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.04))
    cv = bpy.context.active_object
    cv.scale = (0.86, 1.12, 0.08)
    add_bevel(cv, 0.012, 2)
    assign(cv, m_navy); link_to_col(cv, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.02, 0, 0.065))
    pg = bpy.context.active_object
    pg.scale = (0.78, 1.04, 0.07)
    assign(pg, m_cream); link_to_col(pg, col)
    add_uv_plane("Notebook_TopPage", 0.76, 1.02, (0.02, 0, 0.108), (0, 0, 0), m_nb_pg, col)
    # 3 colorful school index tabs sticking out the right side
    for ti, (ty, tmat) in enumerate([(0.26, m_yellow), (0.02, m_mint), (-0.22, m_coral)]):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.45, ty, 0.068))
        tab = bpy.context.active_object
        tab.scale = (0.10, 0.16, 0.018)
        assign(tab, tmat); link_to_col(tab, col)

    # 7. Prop_Speaker (grounded at z=0, moderno escolar teal + aro amarillo)
    col = new_col("Prop_Speaker")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.28))
    cab = bpy.context.active_object
    cab.scale = (0.34, 0.30, 0.56)
    add_bevel(cab, 0.025, 3)
    assign(cab, m_cobalt); link_to_col(cab, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.020, major_segments=28, minor_segments=10, location=(0, -0.155, 0.20), rotation=(math.pi / 2, 0, 0))
    wr = bpy.context.active_object
    assign(wr, m_yellow); smooth(wr); link_to_col(wr, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.095, location=(0, -0.145, 0.20))
    wc = bpy.context.active_object
    wc.scale = (1.0, 0.35, 1.0)
    assign(wc, m_iron); smooth(wc); link_to_col(wc, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.048, depth=0.03, location=(0, -0.155, 0.42), rotation=(math.pi / 2, 0, 0))
    tw = bpy.context.active_object
    assign(tw, m_brass_dark); smooth(tw); link_to_col(tw, col)

    # 8. Prop_Ruler (grounded at z=0)
    col = new_col("Prop_Ruler")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.02))
    rb = bpy.context.active_object
    rb.scale = (1.18, 0.20, 0.04)
    add_bevel(rb, 0.008, 2)
    assign(rb, m_wood_lt); link_to_col(rb, col)
    add_uv_plane("Ruler_Face", 1.16, 0.19, (0, 0, 0.047), (0, 0, 0), m_ruler, col)

    # 9. Prop_Microscope (grounded at z=0)
    col = new_col("Prop_Microscope")
    m_parts = [
        ("Base", 'CUBE', (0, 0, 0.05), (0.62, 0.78, 0.10), (0, 0, 0), m_iron),
        ("Pillar", 'CUBE', (0, 0.24, 0.46), (0.14, 0.18, 0.76), (0.18, 0, 0), m_iron),
        ("Stage", 'CUBE', (0, -0.02, 0.48), (0.46, 0.42, 0.045), (0, 0, 0), m_iron),
        ("ArmUpper", 'CUBE', (0, 0.08, 0.88), (0.14, 0.42, 0.12), (-0.35, 0, 0), m_brass),
        ("BodyTube", 'CYL', (0, -0.08, 0.94), (0.09, 0.09, 0.62), (0.34, 0, 0), m_brass),
        ("Eyepiece", 'CYL', (0, 0.02, 1.24), (0.065, 0.065, 0.20), (0.34, 0, 0), m_iron),
        ("Obj1", 'CYL', (0, -0.15, 0.63), (0.036, 0.036, 0.18), (0.34, 0, 0), m_steel),
        ("Obj2", 'CYL', (-0.07, -0.11, 0.65), (0.032, 0.032, 0.15), (0.28, 0.2, 0), m_steel),
        ("KnobL", 'CYL', (-0.11, 0.24, 0.42), (0.075, 0.075, 0.08), (0, math.pi / 2, 0), m_brass),
        ("KnobR", 'CYL', (0.11, 0.24, 0.42), (0.075, 0.075, 0.08), (0, math.pi / 2, 0), m_brass),
        ("Mirror", 'CYL', (0, -0.02, 0.22), (0.11, 0.11, 0.025), (0.65, 0, 0), m_steel),
    ]
    for nm, kind, loc, sz, rot, mat in m_parts:
        if kind == 'CUBE':
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
            bpy.context.active_object.scale = sz
            add_bevel(bpy.context.active_object, 0.014, 2)
        else:
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=sz[0], depth=sz[2], location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = f"Micro_{nm}"
        assign(o, mat); smooth(o); link_to_col(o, col)

    # 10. Prop_Telescope (grounded at z=0, tube/dew/eyepiece 100% coaxial on pivot)
    col = new_col("Prop_Telescope")
    for ti in range(3):
        ang = ti * (2 * math.pi / 3.0) + 0.3
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=14, radius=0.032, depth=1.18,
            location=(math.cos(ang) * 0.22, math.sin(ang) * 0.22, 0.52),
            rotation=(math.sin(ang) * 0.34, -math.cos(ang) * 0.34, 0),
        )
        leg = bpy.context.active_object
        assign(leg, m_wood); smooth(leg); link_to_col(leg, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.11, depth=0.18, location=(0, 0, 1.06))
    mnt = bpy.context.active_object
    assign(mnt, m_iron); smooth(mnt); link_to_col(mnt, col)
    tpiv = bpy.data.objects.new("TelescopeTubePivot", None)
    tpiv.location = (0, 0, 1.24)
    tpiv.rotation_euler = (math.radians(-64), 0, 0)
    link_to_col(tpiv, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.095, depth=1.10, location=(0, 0, 0))
    tb = bpy.context.active_object
    tb.parent = tpiv
    assign(tb, m_white); smooth(tb); link_to_col(tb, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.099, depth=0.14, location=(0, 0, 0.16))
    tband = bpy.context.active_object
    tband.parent = tpiv
    assign(tband, m_cobalt); smooth(tband); link_to_col(tband, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.12, depth=0.26, location=(0, 0, 0.56))
    dew = bpy.context.active_object
    dew.parent = tpiv
    assign(dew, m_brass); smooth(dew); link_to_col(dew, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.052, depth=0.28, location=(0, 0, -0.62))
    ep = bpy.context.active_object
    ep.parent = tpiv
    assign(ep, m_iron); smooth(ep); link_to_col(ep, col)

    # 11. Prop_Erlenmeyer (grounded at z=0)
    col = new_col("Prop_Erlenmeyer")
    bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=0.36, radius2=0.11, depth=0.68, location=(0, 0, 0.34))
    fk = bpy.context.active_object
    assign(fk, m_glass); smooth(fk); link_to_col(fk, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.108, depth=0.26, location=(0, 0, 0.78))
    nk = bpy.context.active_object
    assign(nk, m_glass); smooth(nk); link_to_col(nk, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.115, minor_radius=0.016, major_segments=32, minor_segments=12, location=(0, 0, 0.91))
    lip = bpy.context.active_object
    assign(lip, m_glass); smooth(lip); link_to_col(lip, col)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.33, radius2=0.20, depth=0.34, location=(0, 0, 0.19))
    lq = bpy.context.active_object
    assign(lq, m_liquid); smooth(lq); link_to_col(lq, col)

    # 12. Prop_Sailboat (waterline at z=0, azul cobalto + franja amarilla)
    col = new_col("Prop_Sailboat")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.18))
    hull = bpy.context.active_object
    hull.scale = (0.72, 2.25, 0.38)
    add_bevel(hull, 0.16, 3)
    assign(hull, m_cobalt); smooth(hull); link_to_col(hull, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.315))
    stripe = bpy.context.active_object
    stripe.scale = (0.75, 2.08, 0.055)
    assign(stripe, m_yellow); link_to_col(stripe, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.045, depth=2.6, location=(0, 0.05, 1.55))
    mast = bpy.context.active_object
    assign(mast, m_wood_lt); smooth(mast); link_to_col(mast, col)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.82, radius2=0.04, depth=2.05, location=(0.04, -0.58, 1.62), rotation=(0.05, math.pi / 2, 0))
    sail = bpy.context.active_object
    sail.scale = (0.95, 0.06, 0.95)
    assign(sail, m_sail); smooth(sail); link_to_col(sail, col)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.52, radius2=0.03, depth=1.65, location=(0.04, 0.52, 1.44), rotation=(-0.05, -math.pi / 2, 0))
    jib = bpy.context.active_object
    jib.scale = (0.92, 0.05, 0.92)
    assign(jib, m_sail); smooth(jib); link_to_col(jib, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.08, location=(0, 1.08, 0.52))
    lnt = bpy.context.active_object
    assign(lnt, m_beacon); link_to_col(lnt, col)

    # 13. Prop_Lighthouse (base grounded at z=0)
    col = new_col("Prop_Lighthouse")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1.35, location=(0, 0, -0.35))
    rk = bpy.context.active_object
    rk.scale = (1.3, 1.2, 0.65)
    assign(rk, m_rock); link_to_col(rk, col)
    for si in range(4):
        z0 = 0.2 + si * 0.95
        r1 = 0.56 - si * 0.065
        r2 = r1 - 0.065
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r1, radius2=r2, depth=0.98, location=(0, 0, z0 + 0.48))
        st = bpy.context.active_object
        assign(st, m_cream if si % 2 == 0 else m_red_brick); smooth(st); link_to_col(st, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.40, depth=0.10, location=(0, 0, 4.02))
    dk = bpy.context.active_object
    assign(dk, m_iron); smooth(dk); link_to_col(dk, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.28, depth=0.58, location=(0, 0, 4.35))
    lr = bpy.context.active_object
    assign(lr, m_glass); smooth(lr); link_to_col(lr, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.20, location=(0, 0, 4.35))
    bn = bpy.context.active_object
    assign(bn, m_beacon); smooth(bn); link_to_col(bn, col)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.38, radius2=0.04, depth=0.52, location=(0, 0, 4.88))
    rf = bpy.context.active_object
    assign(rf, m_iron); smooth(rf); link_to_col(rf, col)

    # 14. Prop_Smartphone (vertical facing -Y, 16:9 YouTube thumb framed nicely inside)
    col = new_col("Prop_Smartphone")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    body = bpy.context.active_object
    body.scale = (1.10, 0.09, 2.22)
    add_bevel(body, 0.06, 4)
    assign(body, m_ti); smooth(body); link_to_col(body, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.052, 0))
    scr = bpy.context.active_object
    scr.scale = (0.98, 0.01, 2.08)
    assign(scr, make_mat("PhoneDarkGlass", (0.04, 0.05, 0.08, 1.0), roughness=0.14, coat=0.8))
    link_to_col(scr, col)
    add_uv_plane("Phone_ThumbScreen", 0.94, 0.54, (0, -0.064, 0.24), (math.pi / 2, 0, 0), m_thumb, col)

    # ── NEW HIGH-POLY MASCOTS ("MONITOS ANIMADOS") & MINIATURE SCHOOL PROPS ──
    m_eye = make_mat("CuteEyeDark", (0.04, 0.05, 0.09, 1.0), roughness=0.06, coat=1.0)
    m_cyan_glow = make_mat("BotCyanGlow", (0.04, 0.88, 1.0, 1.0), emission=(0.04, 0.88, 1.0, 1.0), em_str=2.6)
    m_pink = make_mat("EraserPink", (0.96, 0.45, 0.62, 1.0), roughness=0.58)
    m_visor = make_mat("BotVisor", (0.05, 0.08, 0.16, 1.0), metallic=0.3, roughness=0.08, coat=1.0)

    # 15. Prop_StemKid (chibi high-poly STEM mascot, ~1.0m tall, animatable Kid_Head / Kid_ArmL / Kid_ArmR)
    col = new_col("Prop_StemKid")
    for sx in (-0.11, 0.11):
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.068, depth=0.26, location=(sx, 0, 0.17))
        lg = bpy.context.active_object; assign(lg, m_iron); subsurf(lg, 1); link_to_col(lg, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=(sx, -0.04, 0.05))
        sh = bpy.context.active_object; sh.scale = (0.08, 0.12, 0.055); assign(sh, m_coral); subsurf(sh, 2); link_to_col(sh, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=1.0, location=(0, 0, 0.42))
    tor = bpy.context.active_object; tor.scale = (0.21, 0.16, 0.21); assign(tor, m_cobalt); subsurf(tor, 2); link_to_col(tor, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.032, major_segments=28, minor_segments=12, location=(0, 0, 0.58))
    cll = bpy.context.active_object; assign(cll, m_yellow); subsurf(cll, 1); link_to_col(cll, col)
    # Arms w/ separate pivots
    for side, aname in ((-1, "Kid_ArmL"), (1, "Kid_ArmR")):
        ap = bpy.data.objects.new(aname, None); ap.location = (side * 0.21, 0, 0.51); link_to_col(ap, col)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.048, depth=0.24, location=(side * 0.04, 0, -0.10), rotation=(0, side * 0.28, 0))
        am = bpy.context.active_object; am.parent = ap; assign(am, m_cobalt); subsurf(am, 1); link_to_col(am, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.055, location=(side * 0.08, 0, -0.22))
        hd = bpy.context.active_object; hd.parent = ap; assign(hd, m_skin); subsurf(hd, 2); link_to_col(hd, col)
    # Head pivot facing -Y
    hp = bpy.data.objects.new("Kid_Head", None); hp.location = (0, 0, 0.62); link_to_col(hp, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=26, ring_count=16, radius=0.215, location=(0, 0, 0.19))
    kh = bpy.context.active_object; kh.parent = hp; assign(kh, m_skin); subsurf(kh, 2); link_to_col(kh, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1.0, location=(0, 0.03, 0.24))
    hrc = bpy.context.active_object; hrc.scale = (0.225, 0.215, 0.195); hrc.parent = hp; assign(hrc, m_hair); subsurf(hrc, 2); link_to_col(hrc, col)
    # Cute lab goggles on forehead
    for gx in (-0.085, 0.085):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.068, minor_radius=0.018, major_segments=24, minor_segments=10, location=(gx, -0.17, 0.30), rotation=(math.pi / 2, 0, 0))
        gr = bpy.context.active_object; gr.parent = hp; assign(gr, m_brass); subsurf(gr, 1); link_to_col(gr, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=(gx, -0.175, 0.30))
        gl = bpy.context.active_object; gl.scale = (0.056, 0.022, 0.056); gl.parent = hp; assign(gl, m_cyan_glow); link_to_col(gl, col)
        # Big glossy eyes + catchlight
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.038, location=(gx * 0.92, -0.198, 0.175))
        ey = bpy.context.active_object; ey.parent = hp; assign(ey, m_eye); subsurf(ey, 1); link_to_col(ey, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.013, location=(gx * 0.92 - 0.012, -0.228, 0.190))
        ec = bpy.context.active_object; ec.parent = hp; assign(ec, m_white); link_to_col(ec, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.012, major_segments=18, minor_segments=8, location=(0, -0.195, 0.105), rotation=(math.pi / 2 + 0.25, 0, 0))
    sm = bpy.context.active_object; sm.scale = (1.0, 0.55, 0.55); sm.parent = hp; assign(sm, m_coral); link_to_col(sm, col)

    # 16. Prop_MiniBot (cute high-poly hovering AI STEMBot mascot, animatable Bot_Head / Bot_ArmL / Bot_ArmR)
    col = new_col("Prop_MiniBot")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(0, 0, 0.24))
    bb = bpy.context.active_object; bb.scale = (0.19, 0.17, 0.20); assign(bb, m_white); subsurf(bb, 2); link_to_col(bb, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.024, major_segments=28, minor_segments=10, location=(0, 0, 0.20))
    bt = bpy.context.active_object; assign(bt, m_cobalt); subsurf(bt, 1); link_to_col(bt, col)
    for side, aname in ((-1, "Bot_ArmL"), (1, "Bot_ArmR")):
        ap = bpy.data.objects.new(aname, None); ap.location = (side * 0.25, 0, 0.24); link_to_col(ap, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.058, location=(0, 0, 0))
        hd = bpy.context.active_object; hd.parent = ap; assign(hd, m_yellow); subsurf(hd, 2); link_to_col(hd, col)
    bhp = bpy.data.objects.new("Bot_Head", None); bhp.location = (0, 0, 0.44); link_to_col(bhp, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.16))
    bh = bpy.context.active_object; bh.scale = (0.42, 0.30, 0.30); add_bevel(bh, 0.10, 4); bh.parent = bhp
    assign(bh, m_white); subsurf(bh, 2); link_to_col(bh, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.138, 0.16))
    vs = bpy.context.active_object; vs.scale = (0.33, 0.05, 0.19); add_bevel(vs, 0.05, 3); vs.parent = bhp
    assign(vs, m_visor); subsurf(vs, 1); link_to_col(vs, col)
    for ex in (-0.08, 0.08):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.042, location=(ex, -0.168, 0.165))
        be = bpy.context.active_object; be.scale = (1.0, 0.4, 1.15); be.parent = bhp; assign(be, m_cyan_glow); link_to_col(be, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.015, depth=0.14, location=(0, 0, 0.36))
    an = bpy.context.active_object; an.parent = bhp; assign(an, m_steel); link_to_col(an, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.045, location=(0, 0, 0.45))
    ab = bpy.context.active_object; ab.parent = bhp; assign(ab, make_mat("BotAntGlow", (1.0, 0.84, 0.12, 1.0), emission=(1.0, 0.84, 0.12, 1.0), em_str=2.6)); link_to_col(ab, col)

    # 17. Prop_BookStack (3 colorful stacked schoolbooks)
    col = new_col("Prop_BookStack")
    for bi, (bm_mat, rot_z) in enumerate([(m_cobalt, 0.08), (m_coral, -0.12), (m_mint, 0.05)]):
        z0 = 0.06 + bi * 0.115
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, z0), rotation=(0, 0, rot_z))
        bk = bpy.context.active_object; bk.scale = (0.64 - bi * 0.04, 0.48 - bi * 0.02, 0.11); add_bevel(bk, 0.014, 2)
        assign(bk, bm_mat); subsurf(bk, 1); link_to_col(bk, col)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.015, 0, z0), rotation=(0, 0, rot_z))
        pg = bpy.context.active_object; pg.scale = (0.60 - bi * 0.04, 0.44 - bi * 0.02, 0.086)
        assign(pg, m_cream); link_to_col(pg, col)

    # 18. Prop_Pencil (hexagonal #2 yellow school pencil)
    col = new_col("Prop_Pencil")
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.042, depth=0.72, location=(0, 0, 0.042), rotation=(0, math.pi / 2, 0))
    pb = bpy.context.active_object; assign(pb, m_yellow); link_to_col(pb, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.044, depth=0.10, location=(-0.40, 0, 0.042), rotation=(0, math.pi / 2, 0))
    pf = bpy.context.active_object; assign(pf, m_brass); smooth(pf); link_to_col(pf, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.042, depth=0.09, location=(-0.48, 0, 0.042), rotation=(0, math.pi / 2, 0))
    pe = bpy.context.active_object; assign(pe, m_pink); smooth(pe); link_to_col(pe, col)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.042, radius2=0.008, depth=0.16, location=(0.44, 0, 0.042), rotation=(0, math.pi / 2, 0))
    pt = bpy.context.active_object; assign(pt, m_wood); smooth(pt); link_to_col(pt, col)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.014, radius2=0.002, depth=0.045, location=(0.51, 0, 0.042), rotation=(0, math.pi / 2, 0))
    pgt = bpy.context.active_object; assign(pgt, m_iron); link_to_col(pgt, col)

    # 19. Prop_TestTubeRack (dark titanium futuristic rack + 4 opaque luminous test tubes)
    col = new_col("Prop_TestTubeRack")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.03))
    r1 = bpy.context.active_object; r1.scale = (0.78, 0.24, 0.05); add_bevel(r1, 0.01, 2); assign(r1, m_ti); link_to_col(r1, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.30))
    r2 = bpy.context.active_object; r2.scale = (0.78, 0.24, 0.04); add_bevel(r2, 0.01, 2); assign(r2, m_ti); link_to_col(r2, col)
    for sx in (-0.34, 0.34):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.024, depth=0.28, location=(sx, 0, 0.165))
        po = bpy.context.active_object; assign(po, m_brass); smooth(po); link_to_col(po, col)
    t_cols = [(0.04, 0.86, 0.96, 1.0), (0.98, 0.82, 0.10, 1.0), (0.96, 0.28, 0.42, 1.0), (0.10, 0.82, 0.54, 1.0)]
    for ti, col_rgba in enumerate(t_cols):
        tx = -0.22 + ti * 0.145
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.046, depth=0.52, location=(tx, 0, 0.30))
        tt = bpy.context.active_object; assign(tt, m_glass); smooth(tt); link_to_col(tt, col)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.038, depth=0.22 + (ti % 2) * 0.10, location=(tx, 0, 0.18 + (ti % 2) * 0.05))
        tl = bpy.context.active_object
        assign(tl, make_mat(f"TubeLiq_{ti}", col_rgba, roughness=0.08, coat=1.0, alpha=1.0, emission=col_rgba, em_str=1.05)); smooth(tl); link_to_col(tl, col)

    # 20. Prop_AtomModel (high-poly nucleus + 3 glowing cyan orbits + electrons)
    col = new_col("Prop_AtomModel")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=0.14, location=(0, 0, 0.42))
    nuc = bpy.context.active_object; assign(nuc, m_yellow); subsurf(nuc, 1); link_to_col(nuc, col)
    for oi, rot in enumerate([(0.4, 0.2, 0), (-0.4, 0.8, 0.6), (1.1, -0.4, 0.2)]):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.016, major_segments=42, minor_segments=10, location=(0, 0, 0.42), rotation=rot)
        orb = bpy.context.active_object; assign(orb, m_cyan_glow); smooth(orb); link_to_col(orb, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.052, location=(math.cos(oi * 2.1) * 0.38, math.sin(oi * 2.1) * 0.22, 0.42 + (oi - 1) * 0.14))
        el = bpy.context.active_object; assign(el, m_coral if oi == 0 else m_mint); smooth(el); link_to_col(el, col)

    # 21. Prop_Globe (high-poly school globe on brass meridian arc)
    col = new_col("Prop_Globe")
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.20, depth=0.06, location=(0, 0, 0.03))
    gb = bpy.context.active_object; assign(gb, m_wood); smooth(gb); link_to_col(gb, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.032, depth=0.18, location=(0, 0, 0.13))
    gs = bpy.context.active_object; assign(gs, m_brass); smooth(gs); link_to_col(gs, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.022, major_segments=38, minor_segments=12, location=(0, 0, 0.50), rotation=(math.pi / 2, 0.35, 0))
    gm = bpy.context.active_object; assign(gm, m_brass); smooth(gm); link_to_col(gm, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.29, location=(0, 0, 0.50))
    gl = bpy.context.active_object; assign(gl, m_cobalt); subsurf(gl, 1); link_to_col(gl, col)
    for ci, cloc in enumerate([(0.08, -0.22, 0.56), (-0.14, -0.18, 0.44), (0.16, -0.15, 0.42)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.10, location=cloc)
        ct = bpy.context.active_object; ct.scale = (1.1, 0.5, 0.8); assign(ct, m_mint); subsurf(ct, 1); link_to_col(ct, col)

    # 22. Prop_MusicalNote (cute glossy 3D eighth-note ♪)
    col = new_col("Prop_MusicalNote")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.14, location=(-0.06, 0, 0.14))
    nh = bpy.context.active_object; nh.scale = (1.15, 0.65, 0.85); nh.rotation_euler = (0, 0.35, 0)
    assign(nh, m_yellow); subsurf(nh, 1); link_to_col(nh, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.032, depth=0.52, location=(0.06, 0, 0.40))
    ns = bpy.context.active_object; assign(ns, m_yellow); smooth(ns); link_to_col(ns, col)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.16, 0, 0.59), rotation=(0, 0.45, 0))
    nf = bpy.context.active_object; nf.scale = (0.24, 0.05, 0.08); add_bevel(nf, 0.015, 2)
    assign(nf, m_coral); subsurf(nf, 1); link_to_col(nf, col)

    # ── EXTRA ULTRA-DETAIL SCHOOL/LAB PROPS (23–29) ──
    m_lamp_bulb = make_mat("LampBulbGlow", (1.0, 0.92, 0.68, 1.0), emission=(1.0, 0.90, 0.62, 1.0), em_str=3.2)
    m_amber = make_mat("AmberLiquid", (0.98, 0.64, 0.14, 1.0), roughness=0.08, coat=1.0, alpha=1.0, emission=(0.98, 0.62, 0.12, 1.0), em_str=0.85)
    m_p1 = make_img_mat("Poster1Mat", GEN_DIR / "poster_stem_1.png", roughness=0.58)
    m_p2 = make_img_mat("Poster2Mat", GEN_DIR / "poster_stem_2.png", roughness=0.58)

    # 23. Prop_DeskLamp (Pixar-style cobalt & brass articulated study lamp)
    col = new_col("Prop_DeskLamp")
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.22, depth=0.05, location=(0, 0, 0.025))
    lb = bpy.context.active_object; assign(lb, m_cobalt); smooth(lb); link_to_col(lb, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.025, depth=0.52, location=(0.06, 0, 0.28), rotation=(0, 0.28, 0))
    la1 = bpy.context.active_object; assign(la1, m_brass); smooth(la1); link_to_col(la1, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.042, location=(0.13, 0, 0.52))
    lj = bpy.context.active_object; assign(lj, m_yellow); smooth(lj); link_to_col(lj, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.022, depth=0.46, location=(-0.03, 0, 0.68), rotation=(0, -0.78, 0))
    la2 = bpy.context.active_object; assign(la2, m_brass); smooth(la2); link_to_col(la2, col)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.22, radius2=0.075, depth=0.26, location=(-0.22, 0, 0.74), rotation=(0, math.radians(32), 0))
    ls = bpy.context.active_object; assign(ls, m_cobalt); smooth(ls); link_to_col(ls, col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.075, location=(-0.26, 0, 0.66))
    lbb = bpy.context.active_object; assign(lbb, m_lamp_bulb); smooth(lbb); link_to_col(lbb, col)

    # 24. Prop_Beaker (graduated glass lab beaker + amber liquid + stirring rod)
    col = new_col("Prop_Beaker")
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.19, depth=0.46, location=(0, 0, 0.23))
    bk = bpy.context.active_object; assign(bk, m_glass); smooth(bk); link_to_col(bk, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.192, minor_radius=0.015, major_segments=32, minor_segments=10, location=(0, 0, 0.46))
    br = bpy.context.active_object; assign(br, m_glass); smooth(br); link_to_col(br, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.172, depth=0.26, location=(0, 0, 0.14))
    blq = bpy.context.active_object; assign(blq, m_amber); smooth(blq); link_to_col(blq, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=0.58, location=(0.04, 0, 0.30), rotation=(0.12, -0.24, 0))
    rod = bpy.context.active_object; assign(rod, m_steel); smooth(rod); link_to_col(rod, col)

    # 25. Prop_PetriDish (glass dish + colorful agar + tiny 3-leaf sprout)
    col = new_col("Prop_PetriDish")
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.24, depth=0.055, location=(0, 0, 0.028))
    pd = bpy.context.active_object; assign(pd, m_glass); smooth(pd); link_to_col(pd, col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.22, depth=0.032, location=(0, 0, 0.024))
    ag = bpy.context.active_object; assign(ag, m_mint); smooth(ag); link_to_col(ag, col)
    for si in range(3):
        ang = si * (2 * math.pi / 3.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.068,
                                             location=(math.cos(ang) * 0.07, math.sin(ang) * 0.07, 0.09), rotation=(0.35, 0, ang))
        sl = bpy.context.active_object; sl.scale = (1.3, 0.65, 0.18)
        assign(sl, m_leaf); subsurf(sl, 1); link_to_col(sl, col)

    # 26. Prop_PencilCup (ceramic cup filled w/ 6 colorful pencils)
    col = new_col("Prop_PencilCup")
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.14, depth=0.28, location=(0, 0, 0.14))
    cp = bpy.context.active_object; assign(cp, m_white); smooth(cp); link_to_col(cp, col)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.016, major_segments=28, minor_segments=10, location=(0, 0, 0.28))
    cr = bpy.context.active_object; assign(cr, m_coral); smooth(cr); link_to_col(cr, col)
    p_cols = [m_yellow, m_coral, m_cobalt, m_mint, m_pink, m_brass]
    for pi in range(6):
        ang = pi * (2 * math.pi / 6.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=0.44,
                                            location=(math.cos(ang) * 0.06, math.sin(ang) * 0.06, 0.26),
                                            rotation=(math.sin(ang) * 0.22, -math.cos(ang) * 0.22, 0))
        pn = bpy.context.active_object; assign(pn, p_cols[pi]); smooth(pn); link_to_col(pn, col)

    # 27. Prop_StickyCluster (5 colorful sticky notes w/ brass pushpins)
    col = new_col("Prop_StickyCluster")
    scols = [m_yellow, m_coral, m_mint, m_cobalt, m_white]
    for si in range(5):
        ang = (si - 2) * 0.22
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=((si - 2) * 0.12, (si % 2) * 0.08, 0.008 + si * 0.011), rotation=(0, 0, ang))
        sn = bpy.context.active_object; sn.scale = (0.24, 0.24, 0.008); add_bevel(sn, 0.006, 2)
        assign(sn, scols[si]); link_to_col(sn, col)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.018, location=((si - 2) * 0.12, (si % 2) * 0.08 + 0.08, 0.024 + si * 0.011))
        pp = bpy.context.active_object; assign(pp, m_brass); smooth(pp); link_to_col(pp, col)

    # 28 & 29. Prop_FramedPoster1 / Prop_FramedPoster2 (classroom wall posters)
    for pidx, (pname, pmat) in enumerate([("Prop_FramedPoster1", m_p1), ("Prop_FramedPoster2", m_p2)], 1):
        col = new_col(pname)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.03, 0))
        fr = bpy.context.active_object; fr.scale = (1.58, 0.06, 2.08); add_bevel(fr, 0.02, 2)
        assign(fr, m_wood); link_to_col(fr, col)
        add_uv_plane(f"Poster_{pidx}_Art", 1.42, 1.92, (0, -0.014, 0), (math.pi / 2, 0, 0), pmat, col)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))
    print(f"HERO_PROPS_OK: {out_path} ({len(bpy.data.collections)} cols)")


if __name__ == "__main__":
    main()
