#!/usr/bin/env python3
"""
engine/scenes/manim_07_reel1.py — Explicador vectorial 100% Manim 3Blue1Brown
para el Acto 2 de `0.7_reel1` (*Neosys Aeon*: "Por qué tener más información puede nublar tu mente").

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
CORAL = "#fb7185"
SLATE = "#cbd5e1"


def _load_timing() -> dict:
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "start_offset": 17.5,
        "t_mid": 29.0,
        "t_yt": 40.5,
    }


class NeosysBiasManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 17.5))
        t_mid = max(4.5, float(tm.get("t_mid", offset + 11.0)) - offset)
        t_end = max(t_mid + 4.0, float(tm.get("t_yt", offset + 22.0)) - offset)

        plane = NumberPlane(
            x_range=[-5, 5, 1],
            y_range=[-9, 9, 1],
            background_line_style={"stroke_color": "#1e3a5f", "stroke_width": 1.6, "stroke_opacity": 0.28},
            axis_config={"stroke_color": "#a78bfa", "stroke_width": 1.2, "stroke_opacity": 0.20},
        )
        self.add(plane)

        def sync_to(target_t: float):
            dt = target_t - self.renderer.time
            if dt > 0.04:
                self.wait(dt)

        # ── ESCENA 1: RAZONAMIENTO MOTIVADO (embudo sesgado) ──
        k1 = Text("TRAMPA SILENCIOSA", font="Noto Sans", font_size=26, color=CORAL, weight=BOLD).move_to([0, 4.5, 0])
        h1 = Text("Razonamiento\nmotivado", font="Noto Sans", font_size=44, color=WHITE, weight=BOLD, line_spacing=1.1).move_to([0, 3.25, 0])

        funnel = Polygon(
            [-3.2, 1.85, 0], [3.2, 1.85, 0], [0.85, -0.35, 0], [-0.85, -0.35, 0],
            color=VIOLET, fill_color="#1a1230", fill_opacity=0.88, stroke_width=5,
        )
        f_lbl = Text("FILTRO DEL EGO", font="Noto Sans", font_size=21, color=VIOLET, weight=BOLD).move_to([0, 0.78, 0])

        # Bloques entrantes: dorados ("confirma") pasan; corales ("contradice") rebotan
        good_in = RoundedRectangle(width=2.8, height=0.85, corner_radius=0.18, color=GOLD, fill_color="#2b2106", fill_opacity=0.95, stroke_width=4).move_to([-1.65, 2.35, 0])
        good_t = Text("Confirma mi idea", font="Noto Sans", font_size=20, color=GOLD, weight=BOLD).move_to(good_in.get_center())
        bad_in = RoundedRectangle(width=2.8, height=0.85, corner_radius=0.18, color=CORAL, fill_color="#33121b", fill_opacity=0.95, stroke_width=4).move_to([1.65, 2.35, 0])
        bad_t = Text("Evidencia en contra", font="Noto Sans", font_size=19, color=CORAL, weight=BOLD).move_to(bad_in.get_center())

        g_grp = VGroup(good_in, good_t)
        b_grp = VGroup(bad_in, bad_t)

        out_box = RoundedRectangle(width=5.8, height=1.45, corner_radius=0.26, color=GOLD, fill_color="#261d06", fill_opacity=0.94, stroke_width=5).move_to([0, -2.05, 0])
        out_t = Text("Defendemos el ego\npor encima de la verdad", font="Noto Sans", font_size=28, color=WHITE, weight=BOLD, line_spacing=1.15).move_to(out_box.get_center())

        self.play(FadeIn(k1, shift=DOWN * 0.18), Write(h1), run_time=0.72)
        self.play(Create(funnel), FadeIn(f_lbl), run_time=0.65)
        self.play(FadeIn(g_grp, shift=DOWN * 0.2), FadeIn(b_grp, shift=DOWN * 0.2), run_time=0.55)
        self.play(
            g_grp.animate.move_to([0, -1.0, 0]).scale(0.88),
            b_grp.animate.move_to([3.0, 0.9, 0]).rotate(-0.28).set_opacity(0.32),
            run_time=1.05,
        )
        self.play(FadeIn(out_box, scale=0.9), FadeIn(out_t), run_time=0.65)
        sync_to(t_mid)

        # ── ESCENA 2: BRÚJULA METODOLÓGICA + ÉTICA (3 filtros verificables) ──
        s1_all = VGroup(k1, h1, funnel, f_lbl, g_grp, b_grp, out_box, out_t)
        self.play(FadeOut(s1_all, shift=LEFT * 0.55), run_time=0.45)

        k2 = Text("NEOSYS AEON", font="Noto Sans", font_size=26, color=CYAN, weight=BOLD).move_to([0, 4.45, 0])
        h2 = Text("Antes de programar:\ndepura cómo piensas", font="Noto Sans", font_size=38, color=WHITE, weight=BOLD, line_spacing=1.15).move_to([0, 3.2, 0])

        steps = [
            (1.15, "01  FUENTE", "¿Quién lo dice y con qué datos?", CYAN, "#081f33"),
            (-0.95, "02  EVIDENCIA", "¿Se puede medir y refutar?", GOLD, "#2b2106"),
            (-3.05, "03  CRITERIO", "Ética y brújula metodológica", EMERALD, "#062e23"),
        ]
        s_cards = VGroup()
        self.play(FadeIn(k2, shift=DOWN * 0.16), Write(h2), run_time=0.68)
        for idx, (yp, title_s, sub_s, col, fl) in enumerate(steps):
            box = RoundedRectangle(width=7.4, height=1.55, corner_radius=0.26, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=5)
            tt = Text(title_s, font="Noto Sans", font_size=30, color=col, weight=BOLD).shift(UP * 0.24)
            ts = Text(sub_s, font="Noto Sans", font_size=22, color=SLATE).shift(DOWN * 0.30)
            cg = VGroup(box, tt, ts).move_to([0, yp, 0])
            s_cards.add(cg)
            self.play(FadeIn(cg, shift=UP * 0.30), run_time=0.58)
            if idx < 2:
                arr = Arrow([0, yp - 0.80, 0], [0, yp - 1.28, 0], color=col, stroke_width=5, buff=0.05)
                self.play(GrowArrow(arr), run_time=0.30)

        sync_to(t_end)
