#!/usr/bin/env python3
"""
engine/scenes/manim_06_reel1.py — Explicador vectorial 100% Manim 3Blue1Brown
para el Acto 2 de `0.6_reel1` ("La ciencia no nació para quedarse en un pizarrón").

Lee `MANIM_TIMING_JSON` con `start_offset: 17.61` para cubrir exactamente:
  - Escena 1 (17.61 -> 27.27 s): AGENTE DE CAMBIO STEM (Ciencia + Tecnología + Diseño -> Comunidad)
  - Escena 2 (27.27 -> 34.05 s): DEL AULA A LA ACCIÓN (Memorizar -> Herramientas útiles)
  - Escena 3 (34.05 -> 38.80 s): TU CONOCIMIENTO (Brújula + Deja huella fuera del cuaderno)

Render vertical nativo 1080×1920 @ 60 fps (sin subtítulos; la capa HyperFrames
agrega HUD prominente −15%, subtítulos 42–52 px, YouTube @jovenesstem y CTA 3D).
"""
import json
import os
from pathlib import Path

from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.fps = 60
config.background_color = "#050914"

CYAN = "#38bdf8"
EMERALD = "#34d399"
GOLD = "#facc15"
VIOLET = "#a78bfa"
SLATE = "#cbd5e1"


def _load_timing():
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "start_offset": 17.61,
        "t_herramientas": 27.27,
        "t_huella": 34.05,
        "t_yt": 38.80,
    }


class AgentOfChangeManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 17.61))
        t_herr = max(2.5, float(tm.get("t_herramientas", 27.27)) - offset)
        t_huella = max(t_herr + 2.5, float(tm.get("t_huella", 34.05)) - offset)
        t_end = max(t_huella + 2.0, float(tm.get("t_yt", 38.80)) - offset)

        plane = NumberPlane(
            x_range=[-5, 5, 1],
            y_range=[-9, 9, 1],
            background_line_style={"stroke_color": "#1e3a5f", "stroke_width": 1.6, "stroke_opacity": 0.28},
            axis_config={"stroke_color": "#38bdf8", "stroke_width": 1.2, "stroke_opacity": 0.22},
        )
        self.add(plane)

        def sync_to(target_t: float):
            dt = target_t - self.renderer.time
            if dt > 0.04:
                self.wait(dt)

        # ── ESCENA 1: Agente de cambio STEM (17.61 -> 27.27 s) ──
        kicker1 = Text("AGENTE DE CAMBIO STEM", font="Noto Sans", font_size=28, color=EMERALD, weight=BOLD).move_to([0, 4.45, 0])
        title1 = Text("Ciencia en acción real", font="Noto Sans", font_size=42, color=WHITE, weight=BOLD).move_to([0, 3.45, 0])

        specs = [
            ([-2.55, 1.35, 0], "CIENCIA", CYAN, "#081c2e"),
            ([0.0, 1.95, 0], "TECNOLOGÍA", GOLD, "#261d05"),
            ([2.55, 1.35, 0], "DISEÑO", VIOLET, "#1e1238"),
        ]
        nodes = VGroup()
        for pt, lbl, col, fl in specs:
            c = Circle(radius=0.90, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=5.5).move_to(pt)
            t = Text(lbl, font="Noto Sans", font_size=18, color=col, weight=BOLD).move_to(pt)
            nodes.add(VGroup(c, t))

        core = VGroup(
            RoundedRectangle(width=6.2, height=1.75, corner_radius=0.30, color=EMERALD, fill_color="#062e23", fill_opacity=0.96, stroke_width=6),
            Text("COMUNIDAD REAL", font="Noto Sans", font_size=36, color=EMERALD, weight=BOLD).shift(UP * 0.24),
            Text("Resolver problemas concretos", font="Noto Sans", font_size=24, color=WHITE).shift(DOWN * 0.34),
        ).move_to([0, -1.75, 0])

        arrs = VGroup(
            Arrow([-2.15, 0.50, 0], [-1.05, -0.82, 0], color=CYAN, stroke_width=5.5),
            Arrow([0.0, 1.00, 0], [0.0, -0.82, 0], color=GOLD, stroke_width=6.0),
            Arrow([2.15, 0.50, 0], [1.05, -0.82, 0], color=VIOLET, stroke_width=5.5),
        )

        self.play(FadeIn(kicker1, shift=DOWN * 0.2), Write(title1), run_time=0.80)
        self.play(FadeIn(nodes[0], scale=0.82), run_time=0.55)
        self.play(FadeIn(nodes[1], scale=0.82), run_time=0.55)
        self.play(FadeIn(nodes[2], scale=0.82), run_time=0.55)
        self.play(Create(arrs[0]), Create(arrs[1]), Create(arrs[2]), FadeIn(core, scale=0.86), run_time=0.95)
        self.play(core.animate.scale(1.06), run_time=0.55)
        sync_to(t_herr - 0.35)
        self.play(FadeOut(VGroup(kicker1, title1, nodes, arrs, core)), run_time=0.35)

        # ── ESCENA 2: Del aula a la acción (27.27 -> 34.05 s) ──
        kicker2 = Text("DEL AULA A LA ACCIÓN", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        old_box = VGroup(
            RoundedRectangle(width=6.6, height=1.55, corner_radius=0.26, color=SLATE, fill_color="#0f172a", fill_opacity=0.82, stroke_width=4),
            Text("Memorizar sin propósito", font="Noto Sans", font_size=30, color=SLATE, weight=BOLD),
        ).move_to([0, 1.95, 0])
        down_arr = Arrow([0, 1.08, 0], [0, -0.25, 0], color=GOLD, stroke_width=8, buff=0.05)
        new_box = VGroup(
            RoundedRectangle(width=6.8, height=1.90, corner_radius=0.30, color=EMERALD, fill_color="#062e23", fill_opacity=0.96, stroke_width=6),
            Text("HERRAMIENTAS ÚTILES", font="Noto Sans", font_size=34, color=EMERALD, weight=BOLD).shift(UP * 0.28),
            Text("Ciencia aplicada al mundo real", font="Noto Sans", font_size=25, color=WHITE).shift(DOWN * 0.32),
        ).move_to([0, -1.35, 0])

        self.play(FadeIn(kicker2, shift=DOWN * 0.2), FadeIn(old_box, shift=DOWN * 0.2), run_time=0.80)
        self.play(old_box.animate.set_opacity(0.42), GrowArrow(down_arr), FadeIn(new_box, scale=0.86), run_time=1.0)
        self.play(new_box.animate.scale(1.06), run_time=0.55)
        sync_to(t_huella - 0.35)
        self.play(FadeOut(VGroup(kicker2, old_box, down_arr, new_box)), run_time=0.35)

        # ── ESCENA 3: Deja huella fuera del cuaderno (34.05 -> 38.80 s) ──
        kicker3 = Text("TU CONOCIMIENTO", font="Noto Sans", font_size=28, color=CYAN, weight=BOLD).move_to([0, 4.45, 0])
        ring_o = RegularPolygon(n=8, radius=1.75, color=GOLD, stroke_width=6).move_to([0, 0.95, 0])
        ring_i = Circle(radius=1.18, color=EMERALD, fill_color="#06281f", fill_opacity=0.92, stroke_width=5).move_to([0, 0.95, 0])
        star_txt = Text("STEM", font="Noto Sans", font_size=52, color=WHITE, weight=BOLD).move_to([0, 0.95, 0])
        headline = Text("Deja huella\nfuera del cuaderno", font="Noto Sans", font_size=46, color=GOLD, weight=BOLD, line_spacing=1.15).move_to([0, -1.95, 0])

        self.play(FadeIn(kicker3, shift=DOWN * 0.2), Create(ring_o), Create(ring_i), Write(star_txt), run_time=0.95)
        self.play(ring_o.animate.rotate(PI / 4), Write(headline), run_time=1.05)
        sync_to(t_end)
