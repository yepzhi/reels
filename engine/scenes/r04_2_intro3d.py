#!/usr/bin/env python3
"""
engine/scenes/r04_2_intro3d.py — Acto 1 3D REAL y MINIMALISTA para 0.4_reel2 (sin madera, sin clutter, sin texto).

  --part 1 (0.00 -> ~6.60 s): "No arranca en un laboratorio lleno de matraces ni computadoras avanzadas."
    - 1 solo objeto protagonista: Prop_Erlenmeyer flotando en espacio nocturno obsidiana dentro de un
      aro cian minimalista; del 55% al 100% retrocede suavemente hacia niebla azulada ligera.

  --part 2 (~6.35 -> ~13.18 s): "Arranca con la observación: registrar fenómenos con atención usando tus sentidos o instrumentos."
    - Pedestal circular de obsidiana oscura mate (CERO madera).
    - 2 objetos protagonistas: Prop_PottedPlant (sin flicker de tierra) + Prop_Magnifier entrando
      suavemente desde la derecha para enfocar las hojas, con partículas doradas sutiles y Rack Focus.
"""
import argparse
import json
import math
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
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--res-scale", type=int, default=67)
    p.add_argument("--test-frame", type=int, default=-1)
    p.add_argument("--part", choices=["1", "2"], default="1")
    return p.parse_args(argv)


def build_part1(scene, f_count: int, fps: int):
    cm.setup_world_night(bg_strength=0.30, refl_strength=0.45)
    cm.add_starfield_sky(55, y_min=16.0, y_max=28.0, z_min=-2.0, z_max=10.0)

    # 1 objeto protagonista: Matraz Erlenmeyer flotando (encuadre amplio con aire para HUD y subtítulos)
    flask, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Erlenmeyer", loc=(0.0, 0.0, -0.15), scale=1.25)
    f_mid = max(2, int(f_count * 0.55))
    for f in range(1, f_count + 1, 6):
        u = (f - 1) / max(1, f_count - 1)
        bob = math.sin(u * math.pi * 2.2) * 0.08
        if f <= f_mid:
            y_pos = 0.0
            sc = 1.25
        else:
            v = (f - f_mid) / max(1, f_count - f_mid)
            v_e = v * v * (3.0 - 2.0 * v)
            y_pos = 2.60 * v_e
            sc = 1.25 - 0.52 * v_e
        cm.kf_loc(flask, f, (0.0, y_pos, -0.15 + bob))
        cm.kf_scale(flask, f, (sc, sc, sc))
        cm.kf_rot(flask, f, (0.05 * math.sin(u * 3.0), 0.0, math.radians(55.0 * u)))
    cm.set_bezier_ease(flask, 'BEZIER', 'EASE_IN_OUT')

    # Aro minimalista cian detrás del matraz (visible completo dentro del 9:16)
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=16,
        major_radius=1.08, minor_radius=0.015,
        location=(0.0, 0.55, 0.42),
        rotation=(math.pi / 2, 0.0, 0.0),
    )
    ring = bpy.context.active_object
    ring.name = "MinimalCyanRing"
    cm.smooth(ring)
    cm.assign_mat(ring, cm.make_pbr_mat(
        "CyanRingMat", color=(0.22, 0.74, 0.97, 1.0), roughness=0.2,
        emission=(0.22, 0.74, 0.97, 1.0), emission_strength=2.2,
    ))
    cm.kf_rot(ring, 1, (math.pi / 2, 0.0, 0.0))
    cm.kf_rot(ring, f_count, (math.pi / 2, math.radians(22.0), math.radians(10.0)))
    cm.kf_scale(ring, 1, (1.0, 1.0, 1.0))
    cm.kf_scale(ring, f_mid, (1.04, 1.04, 1.04))
    cm.kf_scale(ring, f_count, (0.72, 0.72, 0.72))
    cm.set_bezier_ease(ring, 'BEZIER', 'EASE_IN_OUT')

    # Niebla azulada sutil que envuelve al matraz al retroceder
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.8, 0.8))
    fog_box = bpy.context.active_object
    fog_box.scale = (14.0, 7.0, 8.0)
    fog_mat = bpy.data.materials.new("SubtleDissolveFog")
    fog_mat.use_nodes = True
    nt = fog_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.14, 0.28, 0.52, 1.0)
    pv.inputs["Anisotropy"].default_value = 0.25
    pv.inputs["Density"].default_value = 0.006
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=1)
    pv.inputs["Density"].default_value = 0.012
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=f_mid)
    pv.inputs["Density"].default_value = 0.088
    pv.inputs["Density"].keyframe_insert(data_path="default_value", frame=f_count)
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    cm.assign_mat(fog_box, fog_mat)

    # Iluminación fría futurista + rim cian
    cm.setup_lighting_cool(center=(0.0, 0.0, 0.45), scale=0.85)
    cm.add_light("CyanRim", 'AREA', (2.6, 2.2, 2.0), 520, (0.22, 0.78, 1.0), size=2.4, target=(0, 0, 0.45), glossy=True)

    # Cámara 42 mm con suave Dolly Out / Tilt (margen superior e inferior limpio)
    cam, tgt = cm.make_camera(lens=42.0, fstop=3.2, loc=(0.0, -5.60, 0.72), target=(0.0, 0.0, 0.42))
    cm.kf_loc(cam, 1, (0.12, -5.35, 0.68))
    cm.kf_loc(cam, f_mid, (0.0, -5.85, 0.78))
    cm.kf_loc(cam, f_count, (-0.12, -6.55, 0.96))
    cm.kf_loc(tgt, 1, (0.0, 0.0, 0.42))
    cm.kf_loc(tgt, f_count, (0.0, 0.45, 0.48))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def build_part2(scene, f_count: int, fps: int):
    cm.setup_world_night(bg_strength=0.28, refl_strength=0.42)
    cm.add_starfield_sky(42, y_min=15.0, y_max=25.0, z_min=0.0, z_max=10.0)

    # Pedestal circular minimalista de obsidiana oscura mate (CERO madera)
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=1.06, depth=0.10, location=(-0.38, 0.26, 0.0))
    ped = bpy.context.active_object
    ped.name = "ObsidianPedestal"
    cm.smooth(ped)
    cm.assign_mat(ped, cm.make_pbr_mat("ObsidianPedMat", (0.025, 0.04, 0.07, 1.0), metallic=0.15, roughness=0.24, coat=0.45))

    # Borde emisivo cian muy fino alrededor del pedestal
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=12,
        major_radius=1.065, minor_radius=0.010,
        location=(-0.38, 0.26, 0.048),
    )
    edge = bpy.context.active_object
    edge.name = "PedestalCyanEdge"
    cm.smooth(edge)
    cm.assign_mat(edge, cm.make_pbr_mat(
        "PedCyanEdge", (0.22, 0.74, 0.97, 1.0), roughness=0.2,
        emission=(0.22, 0.74, 0.97, 1.0), emission_strength=1.8,
    ))

    # Objeto 1: Planta en maceta (ya sin parpadeo de tierra en hero_props.blend)
    plant, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_PottedPlant", loc=(-0.38, 0.26, 0.05), scale=1.22)

    # Objeto 2: Lupa flotando suavemente por delante a la derecha (CERO clipping con pedestal ni hojas)
    mag, _ = cm.load_blend_collection(cm.HERO_BLEND, "Prop_Magnifier", loc=(2.15, -1.08, 1.18), scale=1.05)
    f_arrive = max(12, int(f_count * 0.44))
    cm.kf_loc(mag, 1, (2.15, -1.08, 1.18))
    cm.kf_loc(mag, f_arrive, (0.48, -1.04, 0.98))
    cm.kf_loc(mag, f_count, (0.38, -0.98, 1.02))
    cm.kf_rot(mag, 1, (math.radians(82), math.radians(-26), math.radians(-24)))
    cm.kf_rot(mag, f_arrive, (math.radians(78), math.radians(-22), math.radians(-16)))
    cm.kf_rot(mag, f_count, (math.radians(76), math.radians(-18), math.radians(-10)))
    cm.set_bezier_ease(mag, 'BEZIER', 'EASE_OUT')

    # 6 partículas doradas diminutas flotando suavemente alrededor de la planta
    p_mat = cm.make_pbr_mat("GoldSpark", (0.98, 0.80, 0.16, 1.0), roughness=0.2,
                            emission=(0.98, 0.80, 0.16, 1.0), emission_strength=3.2)
    sparks = [
        (-0.88, 0.15, 0.42, 0.022, 0.45),
        (0.16, 0.35, 0.52, 0.019, 0.55),
        (-0.62, 0.45, 0.78, 0.024, 0.48),
        (0.10, -0.25, 0.65, 0.018, 0.60),
        (-0.22, 0.30, 1.05, 0.020, 0.42),
        (0.45, 0.05, 0.85, 0.017, 0.52),
    ]
    for idx, (sx, sy, sz, sr, rise) in enumerate(sparks):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=sr, location=(sx, sy, sz))
        sp = bpy.context.active_object
        sp.name = f"Spark_{idx}"
        cm.assign_mat(sp, p_mat)
        cm.kf_loc(sp, 1, (sx, sy, sz))
        cm.kf_loc(sp, f_count, (sx + (0.08 if idx % 2 == 0 else -0.08), sy, sz + rise))
        cm.set_bezier_ease(sp, 'BEZIER', 'EASE_IN_OUT')

    # Iluminación cálida de conocimiento + rim sutil cian
    cm.setup_lighting_warm(center=(0.0, 0.0, 0.68), scale=0.82)
    cm.add_light("ObsTealRim", 'AREA', (-2.4, 2.5, 1.8), 340, (0.28, 0.78, 0.96), size=2.4, target=(0, 0, 0.62), glossy=False)

    # Cámara 44 mm con Rack Focus (5.8 m -> 4.3 m) + Dolly In y ligero arco horizontal (encuadre amplio sin cortes)
    cam, tgt = cm.make_camera(lens=44.0, fstop=3.2, loc=(0.45, -5.20, 1.55), target=(-0.02, 0.0, 0.62))
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = 5.8
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=1)
    cam.data.dof.focus_distance = 4.3
    cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f_arrive)
    cm.kf_loc(cam, 1, (0.50, -5.35, 1.62))
    cm.kf_loc(cam, f_count, (-0.12, -4.55, 1.38))
    cm.kf_loc(tgt, 1, (-0.02, 0.0, 0.62))
    cm.kf_loc(tgt, f_count, (0.02, -0.05, 0.66))
    cm.set_bezier_ease(cam, 'BEZIER', 'EASE_IN_OUT')
    cm.set_bezier_ease(tgt, 'BEZIER', 'EASE_IN_OUT')


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(12, int(spec.get("frame_count", 198)))
    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    cm.configure_render(scene, fps=args.fps, samples=args.samples, res_scale=args.res_scale,
                        out_path=args.out, test_frame=args.test_frame)
    if args.part == "1":
        build_part1(scene, f_count, args.fps)
    else:
        build_part2(scene, f_count, args.fps)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
