#!/usr/bin/env python3
"""
engine/scenes/manim_06_reel2.py — Explicador vectorial 100% Manim 3Blue1Brown
para el Acto 2 de `0.6_reel2` ("4 habilidades para pasar del aula a soluciones reales").

Lee `MANIM_TIMING_JSON` con:
  start_offset, t_p1, t_p2, t_p3, t_p4, t_impacto, t_yt
Render vertical nativo 1080×1920 @ 60 fps.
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
ROSE = "#fb7185"
SLATE = "#cbd5e1"


def _load_timing():
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "start_offset": 10.5,
        "t_p1": 10.5,
        "t_p2": 17.5,
        "t_p3": 24.5,
        "t_p4": 31.5,
        "t_impacto": 37.5,
        "t_yt": 42.0,
    }


class FourPillarsManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 10.5))
        t_p2 = max(3.5, float(tm.get("t_p2", offset + 6.5)) - offset)
        t_p3 = max(t_p2 + 3.0, float(tm.get("t_p3", offset + 13.0)) - offset)
        t_p4 = max(t_p3 + 3.0, float(tm.get("t_p4", offset + 19.5)) - offset)
        t_imp = max(t_p4 + 2.8, float(tm.get("t_impacto", offset + 25.0)) - offset)
        t_end = max(t_imp + 2.2, float(tm.get("t_yt", offset + 29.5)) - offset)

        plane = NumberPlane(
            x_range=[-5, 5, 1],
            y_range=[-9, 9, 1],
            background_line_style={"stroke_color": "#1e3a5f", "stroke_width": 1.6, "stroke_opacity": 0.28},
            axis_config={"stroke_color": "#38bdf8", "stroke_width": 1.2, "stroke_opacity": 0.20},
        )
        self.add(plane)

        def sync_to(target_t: float):
            dt = target_t - self.renderer.time
            if dt > 0.04:
                self.wait(dt)

        # ── PILAR 1: Resiliencia ante el fallo ──
        k1 = Text("01 · RESILIENCIA", font="Noto Sans", font_size=30, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        h1 = Text("Diseño iterativo real", font="Noto Sans", font_size=40, color=WHITE, weight=BOLD).move_to([0, 3.55, 0])
        s1_a = VGroup(RoundedRectangle(width=2.1, height=1.2, corner_radius=0.2, color=ROSE, fill_color="#35111b", fill_opacity=0.95, stroke_width=4.5),
                      Text("ERROR", font="Noto Sans", font_size=24, color=ROSE, weight=BOLD)).move_to([-2.4, 0.85, 0])
        s1_b = VGroup(RoundedRectangle(width=2.1, height=1.2, corner_radius=0.2, color=GOLD, fill_color="#2a2006", fill_opacity=0.95, stroke_width=4.5),
                      Text("AJUSTE", font="Noto Sans", font_size=24, color=GOLD, weight=BOLD)).move_to([0.0, 2.05, 0])
        s1_c = VGroup(RoundedRectangle(width=2.3, height=1.2, corner_radius=0.2, color=EMERALD, fill_color="#062e23", fill_opacity=0.95, stroke_width=5),
                      Text("SOLUCIÓN", font="Noto Sans", font_size=24, color=EMERALD, weight=BOLD)).move_to([2.4, 0.85, 0])
        a12 = CurvedArrow([-1.4, 1.45, 0], [-0.95, 2.05, 0], color=GOLD, stroke_width=5, angle=-0.45)
        a23 = CurvedArrow([0.95, 2.05, 0], [1.4, 1.45, 0], color=EMERALD, stroke_width=5, angle=-0.45)
        a31 = CurvedArrow([1.8, 0.12, 0], [-1.8, 0.12, 0], color=CYAN, stroke_width=4, angle=-0.65)
        cap1 = Text("Cada fallo acerca la solución", font="Noto Sans", font_size=26, color=SLATE).move_to([0, -1.65, 0])

        self.play(FadeIn(k1, shift=DOWN * 0.2), Write(h1), run_time=0.65)
        self.play(FadeIn(s1_a, scale=0.85), run_time=0.45)
        self.play(Create(a12), FadeIn(s1_b, scale=0.85), run_time=0.55)
        self.play(Create(a23), FadeIn(s1_c, scale=0.85), run_time=0.55)
        self.play(Create(a31), FadeIn(cap1), run_time=0.65)
        sync_to(t_p2 - 0.30)
        self.play(FadeOut(VGroup(k1, h1, s1_a, s1_b, s1_c, a12, a23, a31, cap1)), run_time=0.30)

        # ── PILAR 2: Pensamiento sistémico ──
        k2 = Text("02 · PENSAMIENTO SISTÉMICO", font="Noto Sans", font_size=28, color=CYAN, weight=BOLD).move_to([0, 4.45, 0])
        h2 = Text("Todo está conectado", font="Noto Sans", font_size=40, color=WHITE, weight=BOLD).move_to([0, 3.55, 0])
        net_specs = [
            ([0.0, 2.05, 0], "ENERGÍA", GOLD, "#261d05"),
            ([-2.3, 0.15, 0], "AGUA", CYAN, "#081c2e"),
            ([2.3, 0.15, 0], "CLIMA", VIOLET, "#1e1238"),
            ([0.0, -1.65, 0], "COMUNIDAD", EMERALD, "#062e23"),
        ]
        n2 = VGroup()
        pts = []
        for pt, lbl, col, fl in net_specs:
            pts.append(pt)
            c = Circle(radius=0.92, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=5).move_to(pt)
            t = Text(lbl, font="Noto Sans", font_size=18, color=col, weight=BOLD).move_to(pt)
            n2.add(VGroup(c, t))
        edges = VGroup(
            Line(pts[0], pts[1], color=CYAN, stroke_width=4),
            Line(pts[0], pts[2], color=VIOLET, stroke_width=4),
            Line(pts[1], pts[3], color=EMERALD, stroke_width=4),
            Line(pts[2], pts[3], color=EMERALD, stroke_width=4),
            Line(pts[1], pts[2], color=GOLD, stroke_width=3.5),
            Line(pts[0], pts[3], color=GOLD, stroke_width=3.5),
        )
        self.play(FadeIn(k2, shift=DOWN * 0.2), Write(h2), run_time=0.60)
        self.play(Create(edges), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(node, scale=0.82) for node in n2], lag_ratio=0.18), run_time=1.05)
        sync_to(t_p3 - 0.30)
        self.play(FadeOut(VGroup(k2, h2, edges, n2)), run_time=0.30)

        # ── PILAR 3: Emprendimiento social tecnológico ──
        k3 = Text("03 · EMPRENDIMIENTO SOCIAL", font="Noto Sans", font_size=28, color=EMERALD, weight=BOLD).move_to([0, 4.45, 0])
        h3 = Text("Proyectos que protegen vidas", font="Noto Sans", font_size=36, color=WHITE, weight=BOLD).move_to([0, 3.55, 0])
        b3_top = VGroup(RoundedRectangle(width=6.6, height=1.55, corner_radius=0.28, color=CYAN, fill_color="#082038", fill_opacity=0.95, stroke_width=5),
                        Text("CIENCIA + TECNOLOGÍA", font="Noto Sans", font_size=30, color=CYAN, weight=BOLD)).move_to([0, 1.55, 0])
        plus_t = Text("+", font="Noto Sans", font_size=54, color=GOLD, weight=BOLD).move_to([0, 0.45, 0])
        b3_mid = VGroup(RoundedRectangle(width=6.6, height=1.55, corner_radius=0.28, color=EMERALD, fill_color="#062e23", fill_opacity=0.95, stroke_width=5),
                        Text("MODELO SOSTENIBLE", font="Noto Sans", font_size=30, color=EMERALD, weight=BOLD)).move_to([0, -0.65, 0])
        arr3 = Arrow([0, -1.50, 0], [0, -2.35, 0], color=GOLD, stroke_width=7)
        b3_out = Text("Ecosistemas sanos y bienestar", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, -2.85, 0])

        self.play(FadeIn(k3, shift=DOWN * 0.2), Write(h3), run_time=0.60)
        self.play(FadeIn(b3_top, shift=RIGHT * 0.2), run_time=0.55)
        self.play(Write(plus_t), FadeIn(b3_mid, shift=LEFT * 0.2), run_time=0.65)
        self.play(GrowArrow(arr3), Write(b3_out), run_time=0.65)
        sync_to(t_p4 - 0.30)
        self.play(FadeOut(VGroup(k3, h3, b3_top, plus_t, b3_mid, arr3, b3_out)), run_time=0.30)

        # ── PILAR 4: Soluciones escalables ──
        k4 = Text("04 · SOLUCIONES ESCALABLES", font="Noto Sans", font_size=28, color=VIOLET, weight=BOLD).move_to([0, 4.45, 0])
        h4 = Text("De 1 prototipo a miles", font="Noto Sans", font_size=40, color=WHITE, weight=BOLD).move_to([0, 3.55, 0])
        bar1 = VGroup(RoundedRectangle(width=1.45, height=0.85, corner_radius=0.14, color=CYAN, fill_color="#082438", fill_opacity=0.95, stroke_width=4),
                      Text("1", font="Noto Sans", font_size=34, color=CYAN, weight=BOLD)).move_to([-2.4, -0.95, 0])
        bar2 = VGroup(RoundedRectangle(width=1.45, height=2.15, corner_radius=0.14, color=GOLD, fill_color="#2a2006", fill_opacity=0.95, stroke_width=4),
                      Text("10×", font="Noto Sans", font_size=34, color=GOLD, weight=BOLD)).move_to([0.0, -0.30, 0])
        bar3 = VGroup(RoundedRectangle(width=1.65, height=3.85, corner_radius=0.14, color=EMERALD, fill_color="#062e23", fill_opacity=0.96, stroke_width=5),
                      Text("1,000+", font="Noto Sans", font_size=30, color=EMERALD, weight=BOLD)).move_to([2.45, 0.55, 0])
        cap4 = Text("Fabricar y aplicar a gran escala", font="Noto Sans", font_size=26, color=SLATE).move_to([0, -2.05, 0])

        self.play(FadeIn(k4, shift=DOWN * 0.2), Write(h4), run_time=0.60)
        self.play(FadeIn(bar1, shift=UP * 0.25), run_time=0.45)
        self.play(FadeIn(bar2, shift=UP * 0.35), run_time=0.55)
        self.play(FadeIn(bar3, shift=UP * 0.45), FadeIn(cap4), run_time=0.70)
        sync_to(t_imp - 0.30)
        self.play(FadeOut(VGroup(k4, h4, bar1, bar2, bar3, cap4)), run_time=0.30)

        # ── CIERRE MANIM: Impacto real para miles ──
        kf = Text("TU IMPACTO STEM", font="Noto Sans", font_size=30, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        ring_o = RegularPolygon(n=8, radius=1.80, color=GOLD, stroke_width=6).move_to([0, 0.95, 0])
        ring_i = Circle(radius=1.22, color=EMERALD, fill_color="#06281f", fill_opacity=0.94, stroke_width=5).move_to([0, 0.95, 0])
        center_t = Text("4 PILARES", font="Noto Sans", font_size=34, color=WHITE, weight=BOLD).move_to([0, 0.95, 0])
        fin_h = Text("Idea estudiantil →\nImpacto para miles", font="Noto Sans", font_size=44, color=GOLD, weight=BOLD, line_spacing=1.18).move_to([0, -1.95, 0])

        self.play(FadeIn(kf), Create(ring_o), Create(ring_i), Write(center_t), run_time=0.85)
        self.play(ring_o.animate.rotate(PI / 4), Write(fin_h), run_time=0.95)
        sync_to(t_end)
