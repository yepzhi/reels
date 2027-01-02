#!/usr/bin/env python3
"""
engine/scenes/r06_2_intro3d.py — Intro SUPER-3D fotorrealista para `0.6_reel2` (Blender 5.0.1).

Sincronizado con el nuevo guion de `0.6_reel2` (The Ocean Cleanup):
  "¿Crees que para cambiar el mundo necesitas un laboratorio millonario y cuarenta años de carrera?
   En dos mil trece, un joven de apenas dieciocho años miró un mar lleno de plástico y diseñó una
   barrera flotante usando las propias corrientes oceánicas. Hoy ese proyecto, The Ocean Cleanup,
   ha retirado millones de kilos de basura del Pacífico."

Escena cinematográfica 1080×1920 @ 24 spp + Motion Blur:
  - Cielo HDRI `twilight_clouds.hdr` + sol dorado bajo + 5 bancos de nubes volumétricas 3D
  - Océano de alta resolución (`Ocean Modifier` res 16 + espuma real + micro-ondas PBR)
  - Barrera flotante curva en forma de U (`The Ocean Cleanup`): pontones industriales
    amarillo-ámbar articulados, faldón sumergido de polímero oscuro, balizas de navegación LED
  - Residuos plásticos flotantes de colores arrastrados suavemente por la corriente hacia el arco
  - Cámara 32mm f/3.8: Crane Up + Dolly Forward sobre las olas hacia el horizonte al atardecer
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
import r06_1_intro3d as r061


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--res-scale", type=int, default=100)
    p.add_argument("--test-frame", type=int, default=-1)
    return p.parse_args(argv)


def _build_ocean_cleanup_barrier(f_count: int):
    """Barrera flotante curva en U tipo The Ocean Cleanup con pontones, faldón, balizas y plástico."""
    boom_root = bpy.data.objects.new("OceanCleanupBarrier", None)
    bpy.context.collection.objects.link(boom_root)
    boom_root.location = (0.0, 4.2, 0.14)

    yellow_hdpe = cm.make_pbr_mat(
        "R062_BoomYellow", (0.98, 0.72, 0.08, 1.0), metallic=0.06, roughness=0.34, coat=0.40
    )
    dark_skirt = cm.make_pbr_mat(
        "R062_BoomSkirt", (0.05, 0.06, 0.08, 1.0), metallic=0.10, roughness=0.58
    )
    collar_steel = cm.make_pbr_mat(
        "R062_BoomSteel", (0.58, 0.62, 0.68, 1.0), metallic=0.90, roughness=0.28
    )
    beacon_mat = cm.make_pbr_mat(
        "R062_BoomBeacon", (1.0, 0.86, 0.24, 1.0),
        emission=(1.0, 0.84, 0.20, 1.0), emission_strength=8.0,
    )

    n_seg = 22
    radius_x = 4.9
    radius_y = 3.2
    for i in range(n_seg):
        u = i / (n_seg - 1)
        ang = math.radians(-118.0 + 236.0 * u)
        px = math.sin(ang) * radius_x
        py = -math.cos(ang) * radius_y + 1.8
        yaw = math.atan2(math.cos(ang) * radius_x, math.sin(ang) * radius_y)

        # Pontón cilíndrico principal amarillo-ámbar
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=0.34, depth=0.86,
            location=(px, py, 0.12),
            rotation=(math.pi / 2, 0.0, yaw + math.pi / 2),
        )
        seg = bpy.context.active_object
        seg.parent = boom_root
        cm.smooth(seg)
        cm.assign_mat(seg, yellow_hdpe)

        # Anillo metálico de unión cada segmento
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20, radius=0.37, depth=0.12,
            location=(px, py, 0.12),
            rotation=(math.pi / 2, 0.0, yaw + math.pi / 2),
        )
        col = bpy.context.active_object
        col.parent = boom_root
        cm.smooth(col)
        cm.assign_mat(col, collar_steel)

        # Faldón oscuro sumergido debajo del pontón
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(px, py, -0.34),
            rotation=(0.0, 0.0, yaw),
        )
        skirt = bpy.context.active_object
        skirt.scale = (0.82, 0.11, 0.68)
        skirt.parent = boom_root
        cm.assign_mat(skirt, dark_skirt)

        # Balizas LED en extremos y centro de la barrera
        if i in (0, 7, 11, 14, n_seg - 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.04, depth=0.58, location=(px, py, 0.56))
            pole = bpy.context.active_object
            pole.parent = boom_root
            cm.assign_mat(pole, collar_steel)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.09, location=(px, py, 0.88))
            lamp = bpy.context.active_object
            lamp.parent = boom_root
            cm.assign_mat(lamp, beacon_mat)

    # Vaivén orgánico de la barrera sobre el oleaje
    for fi in range(1, f_count + 1, 18):
        t = (fi - 1) / 30.0
        cm.kf_loc(boom_root, fi, (0.0, 4.2, 0.14 + math.sin(t * 1.15) * 0.11))
        cm.kf_rot(boom_root, fi, (math.sin(t * 0.85) * 0.032, math.cos(t * 0.72) * 0.025, 0.0))
    cm.set_bezier_ease(boom_root, "BEZIER", "EASE_IN_OUT")

    # Residuos plásticos flotantes siendo atrapados dentro del arco en U
    debris_mats = [
        cm.make_pbr_mat("R062_DebrisCyan", (0.14, 0.66, 0.92, 1.0), roughness=0.32),
        cm.make_pbr_mat("R062_DebrisWhite", (0.86, 0.88, 0.90, 1.0), roughness=0.40),
        cm.make_pbr_mat("R062_DebrisCoral", (0.94, 0.34, 0.24, 1.0), roughness=0.35),
        cm.make_pbr_mat("R062_DebrisGreen", (0.18, 0.74, 0.46, 1.0), roughness=0.38),
    ]
    rng = random.Random(620)
    debris_root = bpy.data.objects.new("FloatingPlasticCluster", None)
    bpy.context.collection.objects.link(debris_root)
    for i in range(68):
        dx = rng.uniform(-3.6, 3.6)
        dy = rng.uniform(1.8, 5.4)
        dz = rng.uniform(0.06, 0.22)
        if i % 3 == 0:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=12, radius=rng.uniform(0.06, 0.11), depth=rng.uniform(0.22, 0.36),
                location=(dx, dy, dz), rotation=(rng.uniform(0.8, 1.5), rng.uniform(0, 3.1), rng.uniform(0, 3.1)),
            )
        else:
            bpy.ops.mesh.primitive_cube_add(
                size=1.0, location=(dx, dy, dz),
                rotation=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3.1)),
            )
            bpy.context.active_object.scale = (
                rng.uniform(0.14, 0.38), rng.uniform(0.12, 0.30), rng.uniform(0.08, 0.18)
            )
        obj = bpy.context.active_object
        obj.parent = debris_root
        cm.smooth(obj)
        cm.assign_mat(obj, debris_mats[i % len(debris_mats)])

    # La corriente empuja los residuos hacia el interior del arco colector
    cm.kf_loc(debris_root, 1, (0.0, -1.65, 0.04))
    cm.kf_loc(debris_root, f_count, (0.0, 0.38, 0.10))
    cm.set_bezier_ease(debris_root, "BEZIER", "EASE_IN_OUT")


def _build_ocean_cleanup_scene(f_count: int, pivot_u: float = 0.52):
    pivot_f = max(16, min(f_count - 16, int(round(f_count * max(0.25, min(0.78, pivot_u))))))
    # Sky HDRI twilight_clouds.hdr real
    world = bpy.data.worlds.new("OceanCleanupWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.40
    hp = cm.ASSETS_DIR / "hdris" / "twilight_clouds.hdr"
    if hp.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hp), check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.14, 0.24, 0.38, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Sol bajo dramático que intensifica su brillo cálido justo en el pivote narrativo del VTT
    sun_d = bpy.data.lights.new("SunsetSun", type="SUN")
    sun_d.energy = 5.2
    sun_d.color = (1.0, 0.72, 0.40)
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("SunsetSun", sun_d)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(74.0), math.radians(10.0), math.radians(146.0))
    for fk, en in [(1, 4.8), (max(2, pivot_f - 10), 5.0), (min(f_count, pivot_f + 16), 7.2), (f_count, 6.4)]:
        sun_d.energy = en
        sun_d.keyframe_insert(data_path="energy", frame=fk)
    cm.add_light("OceanSkyFill", "AREA", (-7.0, -5.0, 12.0), 460, (0.58, 0.80, 1.0),
                 size=11.0, target=(0.0, 4.5, 0.5), glossy=False)

    r061._build_real_ocean(f_count)
    r061._build_volumetric_clouds(f_count)
    _build_ocean_cleanup_barrier(f_count)

    # Panel holográfico 2K flotante sincronizado al pivote ("The Ocean Cleanup · 18 años")
    try:
        import cinema_archetypes_3d as arch3d
        tex = arch3d._make_2k_panel_texture(
            "0.6_r2_ocean",
            "INGENIERÍA REAL · 18 AÑOS",
            "THE OCEAN CLEANUP",
            ["Barrera en U con corrientes", "Millones de kg retirados", "De idea joven a escala"],
            accent_rgb=(56, 189, 248),
            secondary_rgb=(250, 204, 21),
            badge="PACÍFICO · LIVE",
        )
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(1.45, 5.2, 2.55), rotation=(math.pi / 2, 0.0, math.radians(-16)))
        hud = bpy.context.active_object
        cm.assign_mat(hud, arch3d._make_screen_mat("R062_OceanHUD", tex, 2.6))
        cm.kf_scale(hud, 1, (0.01, 0.01, 1.0))
        cm.kf_scale(hud, max(2, pivot_f - 10), (0.01, 0.01, 1.0))
        cm.kf_scale(hud, min(f_count, pivot_f + 16), (2.25, 1.35, 1.0))
        cm.kf_scale(hud, f_count, (2.35, 1.41, 1.0))
        cm.set_bezier_ease(hud, "BEZIER", "EASE_IN_OUT")
    except Exception:
        pass

    # Cámara 32mm f/3.8: Crane Up + Dolly Forward desde las olas hacia el arco flotante al atardecer
    cam, tgt = cm.make_camera(lens=32.0, fstop=3.8, loc=(-2.2, -3.8, 1.55), target=(0.0, 4.4, 0.45))
    cm.kf_loc(cam, 1, (-2.8, -4.4, 1.38))
    cm.kf_loc(cam, pivot_f, (-0.8, -2.2, 3.10))
    cm.kf_loc(cam, f_count, (1.1, -0.4, 5.25))
    cm.kf_loc(tgt, 1, (0.0, 3.8, 0.28))
    cm.kf_loc(tgt, f_count, (0.2, 5.4, 0.95))
    cm.set_bezier_ease(cam, "BEZIER", "EASE_IN_OUT")
    cm.set_bezier_ease(tgt, "BEZIER", "EASE_IN_OUT")


def main():
    args = parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    f_count = max(18, int(spec.get("frame_count", 420)))
    pivot_u = float(spec.get("pivot_u", 0.52))

    cm.clear_scene()
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = f_count
    r061._configure_cinema_eevee(
        scene,
        fps=args.fps,
        samples=args.samples,
        res_scale=args.res_scale,
        out_path=args.out,
        test_frame=args.test_frame,
    )
    _build_ocean_cleanup_scene(f_count, pivot_u=pivot_u)
    cm.finish_render(scene, args.test_frame, args.out)


if __name__ == "__main__":
    main()
