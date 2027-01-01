#!/usr/bin/env python3
"""
engine/scenes/manim_06_reel2.py — Explicador vectorial 100% Manim 3Blue1Brown
para el Acto 2 de `0.6_reel2` ("Con 18 años diseñó una barrera para limpiar el océano").

Lee `MANIM_TIMING_JSON` con: start_offset, t_proto, t_cierre, t_yt.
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


def _load_timing():
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "start_offset": 17.0,
        "t_proto": 27.5,
        "t_cierre": 34.5,
        "t_yt": 40.5,
    }


class OceanChangemakerManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 17.0))
        t_proto = max(3.5, float(tm.get("t_proto", offset + 10.0)) - offset)
        t_cierre = max(t_proto + 3.5, float(tm.get("t_cierre", offset + 17.0)) - offset)
        t_end = max(t_cierre + 2.5, float(tm.get("t_yt", offset + 22.0)) - offset)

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

        # ── ESCENA 1: Agente de cambio STEM + 4 crisis cercanas ──
        k1 = Text("AGENTE DE CAMBIO STEM", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        h1 = Text("No esperar a que\nalguien más lo arregle", font="Noto Sans", font_size=38, color=WHITE, weight=BOLD, line_spacing=1.15).move_to([0, 3.25, 0])

        grid_specs = [
            ([-1.95, 0.75, 0], "AGUA", "Contaminación", CYAN, "#081f33"),
            ([1.95, 0.75, 0], "BASURA", "Plástico y residuos", CORAL, "#33121b"),
            ([-1.95, -1.65, 0], "CALOR", "Extremos térmicos", GOLD, "#2b2106"),
            ([1.95, -1.65, 0], "ENERGÍA", "Desperdicio", EMERALD, "#062e23"),
        ]
        cards = VGroup()
        for pt, lbl, sub, col, fl in grid_specs:
            box = RoundedRectangle(width=3.5, height=1.95, corner_radius=0.26, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=5)
            t_lbl = Text(lbl, font="Noto Sans", font_size=30, color=col, weight=BOLD).shift(UP * 0.26)
            t_sub = Text(sub, font="Noto Sans", font_size=19, color=SLATE).shift(DOWN * 0.34)
            cards.add(VGroup(box, t_lbl, t_sub).move_to(pt))

        self.play(FadeIn(k1, shift=DOWN * 0.2), Write(h1), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(c, scale=0.84) for c in cards], lag_ratio=0.22), run_time=1.35)
        sync_to(t_proto - 0.30)
        self.play(FadeOut(VGroup(k1, h1, cards)), run_time=0.30)

        # ── ESCENA 2: Del prototipo a escala ──
        k2 = Text("DEL PROTOTIPO A ESCALA", font="Noto Sans", font_size=28, color=CYAN, weight=BOLD).move_to([0, 4.45, 0])
        steps = [
            ("01", "PROTOTIPO PEQUEÑO", "Empieza simple y real", CYAN, "#081f33", 2.35),
            ("02", "FALLAR RÁPIDO", "Aprende en cada prueba", CORAL, "#33121b", 0.70),
            ("03", "DATOS REALES", "Mide y mejora el diseño", GOLD, "#2b2106", -0.95),
            ("04", "ESCALAR AL MUNDO", "Multiplica el impacto", EMERALD, "#062e23", -2.60),
        ]
        s_objs = VGroup()
        for num, ttl, sub, col, fl, y in steps:
            box = RoundedRectangle(width=6.9, height=1.22, corner_radius=0.22, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=4.5)
            n_t = Text(num, font="Noto Sans", font_size=32, color=col, weight=BOLD).move_to([-2.75, 0, 0])
            ttl_t = Text(ttl, font="Noto Sans", font_size=28, color=WHITE, weight=BOLD).move_to([0.3, 0.20, 0])
            sub_t = Text(sub, font="Noto Sans", font_size=20, color=SLATE).move_to([0.3, -0.26, 0])
            s_objs.add(VGroup(box, n_t, ttl_t, sub_t).move_to([0, y, 0]))

        self.play(FadeIn(k2, shift=DOWN * 0.2), run_time=0.45)
        self.play(LaggedStart(*[FadeIn(so, shift=RIGHT * 0.28) for so in s_objs], lag_ratio=0.24), run_time=1.45)
        sync_to(t_cierre - 0.30)
        self.play(FadeOut(VGroup(k2, s_objs)), run_time=0.30)

        # ── ESCENA 3: Curiosidad + Código > 1,000 Quejas ──
        k3 = Text("LA FÓRMULA REAL", font="Noto Sans", font_size=30, color=EMERALD, weight=BOLD).move_to([0, 4.45, 0])
        top_box = VGroup(
            RoundedRectangle(width=7.1, height=1.65, corner_radius=0.28, color=GOLD, fill_color="#2a2006", fill_opacity=0.96, stroke_width=5.5),
            Text("CUADERNO + CURIOSIDAD\n+ CÓDIGO", font="Noto Sans", font_size=31, color=GOLD, weight=BOLD, line_spacing=1.18),
        ).move_to([0, 1.55, 0])
        gt_sign = Text(">", font="Noto Sans", font_size=82, color=CYAN, weight=BOLD).move_to([0, -0.15, 0])
        bot_box = VGroup(
            RoundedRectangle(width=6.2, height=1.40, corner_radius=0.26, color=SLATE, fill_color="#0f172a", fill_opacity=0.72, stroke_width=4),
            Text("1,000 QUEJAS", font="Noto Sans", font_size=38, color=SLATE, weight=BOLD),
        ).move_to([0, -1.75, 0])

        self.play(FadeIn(k3, shift=DOWN * 0.2), FadeIn(top_box, scale=0.86), run_time=0.75)
        self.play(Write(gt_sign), FadeIn(bot_box, shift=UP * 0.2), run_time=0.75)
        self.play(top_box.animate.scale(1.06), run_time=0.55)
        sync_to(t_end)
