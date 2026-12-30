#!/usr/bin/env python3
"""
engine/scenes/manim_05_reel1.py — Explicador vectorial estilo 3Blue1Brown (Manim Community)
para `0.5_reel1` ("La misma fórmula que salva vidas puede destruirlas").

Soporta `MANIM_TIMING_JSON` con `start_offset` opcional (p. ej. 6.60 s para el blend
80% Manim + 20% Blender 3D & Shotcraft 2.5D) para cubrir exactamente el tramo pedido
sin desperdiciar la escena inicial.

Render vertical nativo 1080×1920 @ 30 fps (sin subtítulos; la capa HyperFrames
añade HUD, anillo segundero, subtítulos uniformes 42-52 px, YouTube y CTA).
"""
import json
import os
from pathlib import Path

from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.fps = 30
config.background_color = "#050914"

CYAN = "#38bdf8"
EMERALD = "#34d399"
CRIMSON = "#ff5c6c"
GOLD = "#facc15"
VIOLET = "#a78bfa"
SLATE = "#cbd5e1"


def _load_timing():
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "start_offset": 0.0,
        "t_dual": 6.60,
        "t_etica": 13.75,
        "t_limite": 23.22,
        "t_pregunta": 29.01,
        "t_yt": 37.50,
    }


def _hex_ring(radius=1.25, color=CYAN):
    hex_poly = RegularPolygon(n=6, radius=radius, color=color, stroke_width=6)
    inner = RegularPolygon(n=6, radius=radius * 0.72, color=color, stroke_width=3, stroke_opacity=0.55)
    return VGroup(hex_poly, inner)


class EthicsManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 0.0))
        t_dual = max(0.0, float(tm.get("t_dual", 6.60)) - offset)
        t_etica = max(t_dual + 2.0, float(tm.get("t_etica", 13.75)) - offset)
        t_limite = max(t_etica + 2.0, float(tm.get("t_limite", 23.22)) - offset)
        t_pregunta = max(t_limite + 2.0, float(tm.get("t_pregunta", 29.01)) - offset)
        t_end = max(t_pregunta + 2.0, float(tm.get("t_yt", 37.50)) - offset)

        # Sutil grilla vectorial de fondo (estilo 3Blue1Brown)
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

        # ── ESCENA 1 (solo si start_offset < 1.0): Fórmula dual completa ──
        if offset < 1.0:
            kicker1 = Text("NATURALEZA DUAL", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.35, 0])
            hex_core = _hex_ring(1.28, CYAN).move_to([0, 1.55, 0])
            formula = Text("NH₃", font="Noto Sans", font_size=72, color=WHITE, weight=BOLD).move_to(hex_core.get_center())
            core_grp = VGroup(hex_core, formula)
            path_life = CubicBezier([0, 0.25, 0], [-1.0, -0.45, 0], [-2.1, -0.85, 0], [-2.25, -1.75, 0], color=EMERALD, stroke_width=8)
            path_risk = CubicBezier([0, 0.25, 0], [1.0, -0.45, 0], [2.1, -0.85, 0], [2.25, -1.75, 0], color=CRIMSON, stroke_width=8)
            node_life = VGroup(
                RoundedRectangle(width=3.2, height=1.75, corner_radius=0.25, color=EMERALD, fill_color="#06281f", fill_opacity=0.92, stroke_width=4),
                Text("VIDA", font="Noto Sans", font_size=40, color=EMERALD, weight=BOLD).shift(UP * 0.28),
                Text("Fertilizantes", font="Noto Sans", font_size=24, color=WHITE).shift(DOWN * 0.30),
            ).move_to([-2.15, -2.75, 0])
            node_risk = VGroup(
                RoundedRectangle(width=3.2, height=1.75, corner_radius=0.25, color=CRIMSON, fill_color="#2a0d14", fill_opacity=0.92, stroke_width=4),
                Text("RIESGO", font="Noto Sans", font_size=40, color=CRIMSON, weight=BOLD).shift(UP * 0.28),
                Text("Armas químicas", font="Noto Sans", font_size=24, color=WHITE).shift(DOWN * 0.30),
            ).move_to([2.15, -2.75, 0])
            self.play(FadeIn(kicker1, shift=DOWN * 0.3), Create(hex_core), Write(formula), run_time=1.15)
            self.play(hex_core.animate.rotate(PI / 6), run_time=0.9, rate_func=smooth)
            self.play(Create(path_life), FadeIn(node_life, shift=UP * 0.25), run_time=1.0)
            self.play(Create(path_risk), FadeIn(node_risk, shift=UP * 0.25), run_time=1.0)
            sync_to(t_dual - 0.35)
            self.play(FadeOut(VGroup(kicker1, core_grp, path_life, path_risk, node_life, node_risk)), run_time=0.35)

        # ── ESCENA 2: Método neutral + balanza matemática oscilante (t_dual -> t_etica) ──
        kicker2 = Text("MÉTODO NEUTRAL", font="Noto Sans", font_size=28, color=CYAN, weight=BOLD).move_to([0, 4.35, 0])
        title2 = Text("No decide el uso", font="Noto Sans", font_size=50, color=WHITE, weight=BOLD).move_to([0, 3.35, 0])

        # Mini hexágono NH3 breve en blend mode para dar continuidad directa desde el matraz 3D
        if offset >= 1.0:
            mini_hex = _hex_ring(0.76, CYAN).move_to([0, 1.95, 0])
            mini_f = Text("NH₃", font="Noto Sans", font_size=40, color=WHITE, weight=BOLD).move_to(mini_hex.get_center())
            mini_grp = VGroup(mini_hex, mini_f)
            self.play(FadeIn(kicker2, shift=DOWN * 0.2), Write(title2), Create(mini_hex), Write(mini_f), run_time=0.85)
            self.play(FadeOut(mini_grp, scale=0.65), run_time=0.4)
        else:
            self.play(FadeIn(kicker2, shift=DOWN * 0.2), Write(title2), run_time=0.65)

        fulcrum = Polygon([0, 0.35, 0], [-0.55, -0.75, 0], [0.55, -0.75, 0], color=GOLD, fill_color=GOLD, fill_opacity=0.28, stroke_width=5)
        base_line = Line([-1.6, -0.78, 0], [1.6, -0.78, 0], color=SLATE, stroke_width=5)
        beam = Line([-3.0, 0.45, 0], [3.0, 0.45, 0], color=WHITE, stroke_width=9)
        pan_l = VGroup(
            Line([-2.8, 0.45, 0], [-2.8, -0.55, 0], color=EMERALD, stroke_width=3.5),
            Circle(radius=0.84, color=EMERALD, fill_color="#062e23", fill_opacity=0.95, stroke_width=5).move_to([-2.8, -1.34, 0]),
            Text("PROGRESO", font="Noto Sans", font_size=17, color=EMERALD, weight=BOLD).move_to([-2.8, -1.34, 0]),
        )
        pan_r = VGroup(
            Line([2.8, 0.45, 0], [2.8, -0.55, 0], color=CRIMSON, stroke_width=3.5),
            Circle(radius=0.84, color=CRIMSON, fill_color="#2e0c14", fill_opacity=0.95, stroke_width=5).move_to([2.8, -1.34, 0]),
            Text("PELIGRO", font="Noto Sans", font_size=17, color=CRIMSON, weight=BOLD).move_to([2.8, -1.34, 0]),
        )
        scale_arm = VGroup(beam, pan_l, pan_r)
        eq_label = Text("Método = Herramienta", font="Noto Sans", font_size=34, color=GOLD, weight=BOLD).move_to([0, -3.25, 0])

        self.play(Create(fulcrum), Create(base_line), Create(beam), FadeIn(pan_l), FadeIn(pan_r), run_time=0.85)
        self.play(Rotate(scale_arm, angle=0.26, about_point=[0, 0.45, 0]), run_time=0.75, rate_func=smooth)
        self.play(Rotate(scale_arm, angle=-0.46, about_point=[0, 0.45, 0]), run_time=0.85, rate_func=smooth)
        self.play(Rotate(scale_arm, angle=0.20, about_point=[0, 0.45, 0]), FadeIn(eq_label, shift=UP * 0.2), run_time=0.80, rate_func=smooth)

        sync_to(t_etica - 0.35)
        self.play(FadeOut(VGroup(kicker2, title2, fulcrum, base_line, scale_arm, eq_label)), run_time=0.35)

        # ── ESCENA 3: Grafo Ética (Diseña -> Realiza -> Comunica) (t_etica -> t_limite) ──
        kicker3 = Text("ÉTICA EN LA CIENCIA", font="Noto Sans", font_size=28, color=EMERALD, weight=BOLD).move_to([0, 4.55, 0])
        title3 = Text("Código moral estricto", font="Noto Sans", font_size=46, color=WHITE, weight=BOLD).move_to([0, 3.55, 0])

        n_pts = [[-2.15, 0.70, 0], [0.0, -0.80, 0], [2.15, 0.70, 0]]
        n_labels = ["DISEÑA", "REALIZA", "COMUNICA"]
        n_cols = [CYAN, GOLD, VIOLET]
        nodes = VGroup()
        for pt, lbl, col in zip(n_pts, n_labels, n_cols):
            c = Circle(radius=0.88, color=col, fill_color="#0b1528", fill_opacity=0.95, stroke_width=6).move_to(pt)
            t = Text(lbl, font="Noto Sans", font_size=19, color=col, weight=BOLD).move_to(pt)
            nodes.add(VGroup(c, t))

        a1 = Arrow([-1.42, 0.18, 0], [-0.66, -0.35, 0], color=CYAN, buff=0.08, stroke_width=6)
        a2 = Arrow([0.66, -0.35, 0], [1.42, 0.18, 0], color=GOLD, buff=0.08, stroke_width=6)
        shield = RegularPolygon(n=6, radius=3.05, color=EMERALD, stroke_width=5, stroke_opacity=0.72).move_to([0, 0.05, 0])
        caption_node = Text("Protege derechos y biósfera", font="Noto Sans", font_size=30, color=SLATE).move_to([0, -3.40, 0])

        self.play(FadeIn(kicker3), Write(title3), run_time=0.8)
        self.play(FadeIn(nodes[0], scale=0.8), run_time=0.6)
        self.play(Create(a1), FadeIn(nodes[1], scale=0.8), run_time=0.75)
        self.play(Create(a2), FadeIn(nodes[2], scale=0.8), run_time=0.75)
        self.play(Create(shield), FadeIn(caption_node, shift=UP * 0.2), run_time=1.0)
        sync_to(t_limite - 0.35)
        self.play(shield.animate.set_stroke(color=CRIMSON, opacity=0.92), run_time=0.45)
        self.play(shield.animate.set_stroke(color=EMERALD, opacity=0.85), run_time=0.55)
        sync_to(t_pregunta - 0.35)
        self.play(FadeOut(VGroup(kicker3, title3, nodes, a1, a2, shield, caption_node)), run_time=0.35)

        # ── ESCENA 4: Árbol de decisión ¿PUEDE? vs ¿DEBE? (t_pregunta -> t_yt) ──
        kicker4 = Text("INTELIGENCIA TÉCNICA", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.35, 0])
        root_box = VGroup(
            RoundedRectangle(width=5.4, height=1.25, corner_radius=0.28, color=CYAN, fill_color="#0a162b", fill_opacity=0.95, stroke_width=5),
            Text("¿Qué preguntamos?", font="Noto Sans", font_size=36, color=WHITE, weight=BOLD),
        ).move_to([0, 2.55, 0])

        l_arr = Arrow([-1.1, 1.9, 0], [-2.0, 0.35, 0], color=SLATE, stroke_width=6)
        r_arr = Arrow([1.1, 1.9, 0], [2.0, 0.35, 0], color=GOLD, stroke_width=7)

        box_can = VGroup(
            RoundedRectangle(width=3.25, height=1.85, corner_radius=0.26, color=SLATE, fill_color="#0f172a", fill_opacity=0.92, stroke_width=4),
            Text("¿PUEDE", font="Noto Sans", font_size=36, color=SLATE, weight=BOLD).shift(UP * 0.25),
            Text("hacerse?", font="Noto Sans", font_size=28, color=SLATE).shift(DOWN * 0.30),
        ).move_to([-2.05, -0.70, 0])

        box_should = VGroup(
            RoundedRectangle(width=3.45, height=2.0, corner_radius=0.28, color=GOLD, fill_color="#2a1f05", fill_opacity=0.96, stroke_width=6),
            Text("¿DEBE", font="Noto Sans", font_size=44, color=GOLD, weight=BOLD).shift(UP * 0.30),
            Text("hacerse?", font="Noto Sans", font_size=30, color=WHITE, weight=BOLD).shift(DOWN * 0.30),
        ).move_to([2.05, -0.70, 0])

        cost_txt = Text("¿A qué costo para el mundo?", font="Noto Sans", font_size=31, color=EMERALD, weight=BOLD).move_to([0, -2.85, 0])

        self.play(FadeIn(kicker4), FadeIn(root_box, shift=DOWN * 0.2), run_time=0.8)
        self.play(Create(l_arr), FadeIn(box_can, shift=UP * 0.2), run_time=0.75)
        self.play(Create(r_arr), FadeIn(box_should, scale=0.88), run_time=0.9)
        self.play(
            box_can.animate.set_opacity(0.45),
            box_should.animate.scale(1.08),
            Write(cost_txt),
            run_time=1.0,
        )
        sync_to(t_end)
