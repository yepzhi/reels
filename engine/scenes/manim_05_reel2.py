#!/usr/bin/env python3
"""
engine/scenes/manim_05_reel2.py — Explicador vectorial 100% Manim 3Blue1Brown
para `0.5_reel2` ("Cuando un algoritmo hereda prejuicios humanos").

Lee `MANIM_TIMING_JSON` para sincronizar cada transición exactamente con el VTT:
  - Escena 1 (0.00 -> t_sesgo):      ÉTICA EN EL CÓDIGO (hexágono lab -> </>)
  - Escena 2 (t_sesgo -> t_escudos): SESGO ALGORÍTMICO (red neuronal 3->4->2 con pulsos carmesí)
  - Escena 3 (t_escudos -> t_responsable): TRES ESCUDOS CLAVE (Integridad, Precaución, Bioética)
  - Escena 4 (t_responsable -> t_yt): TECNOLOGÍA RESPONSABLE (Fórmulas + Consecuencias -> Personas reales)

Render vertical nativo 1080×1920 @ 30 fps (sin subtítulos; la capa HyperFrames
agrega HUD prominente, límites -15%, subtítulos 42-52 px, YouTube @jovenesstem y CTA 3D).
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
        "t_sesgo": 6.50,
        "t_escudos": 15.50,
        "t_integridad": 19.00,
        "t_precaucion": 26.00,
        "t_bioetica": 31.00,
        "t_responsable": 35.00,
        "t_yt": 40.60,
    }


def _shield_card(num: str, title: str, subtitle: str, color: str, fill: str, y_pos: float) -> VGroup:
    box = RoundedRectangle(
        width=7.3, height=1.85, corner_radius=0.28,
        color=color, fill_color=fill, fill_opacity=0.94, stroke_width=5,
    ).move_to([0, y_pos, 0])
    badge = Circle(radius=0.46, color=color, fill_color="#050914", fill_opacity=0.95, stroke_width=4).move_to([-2.85, y_pos, 0])
    num_txt = Text(num, font="Noto Sans", font_size=32, color=color, weight=BOLD).move_to(badge.get_center())
    t_txt = Text(title, font="Noto Sans", font_size=26, color=color, weight=BOLD).move_to([0.55, y_pos + 0.30, 0])
    s_txt = Text(subtitle, font="Noto Sans", font_size=22, color=WHITE).move_to([0.55, y_pos - 0.30, 0])
    return VGroup(box, badge, num_txt, t_txt, s_txt)


class AlgorithmicEthicsManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        t_sesgo = float(tm.get("t_sesgo", 6.50))
        t_escudos = max(t_sesgo + 2.5, float(tm.get("t_escudos", 15.50)))
        t_integridad = max(t_escudos + 0.4, float(tm.get("t_integridad", t_escudos + 2.0)))
        t_precaucion = max(t_integridad + 1.4, float(tm.get("t_precaucion", t_integridad + 5.0)))
        t_bioetica = max(t_precaucion + 1.4, float(tm.get("t_bioetica", t_precaucion + 4.5)))
        t_responsable = max(t_bioetica + 1.5, float(tm.get("t_responsable", t_bioetica + 4.0)))
        t_end = max(t_responsable + 2.2, float(tm.get("t_yt", t_responsable + 5.0)))

        # Grilla sutil 3Blue1Brown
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

        # ── ESCENA 1: Ética en el código (0.00 -> t_sesgo) ──
        kicker1 = Text("ÉTICA EN EL CÓDIGO", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        title1 = Text("No solo en laboratorios", font="Noto Sans", font_size=40, color=WHITE, weight=BOLD).move_to([0, 3.50, 0])

        lab_hex = RegularPolygon(n=6, radius=1.25, color=EMERALD, stroke_width=6, fill_color="#06281f", fill_opacity=0.88).move_to([-2.0, 0.45, 0])
        lab_lbl = Text("LAB", font="Noto Sans", font_size=42, color=EMERALD, weight=BOLD).move_to(lab_hex.get_center())
        lab_sub = Text("Hospitales · Química", font="Noto Sans", font_size=21, color=SLATE).move_to([-2.0, -1.25, 0])

        arr1 = Arrow([-0.62, 0.45, 0], [0.62, 0.45, 0], color=GOLD, stroke_width=7, buff=0.05)

        code_box = RoundedRectangle(width=2.55, height=2.2, corner_radius=0.32, color=CYAN, fill_color="#0a162b", fill_opacity=0.92, stroke_width=6).move_to([2.0, 0.45, 0])
        code_lbl = Text("</>", font="Noto Sans", font_size=56, color=CYAN, weight=BOLD).move_to(code_box.get_center())
        code_sub = Text("Algoritmos · IA", font="Noto Sans", font_size=21, color=SLATE).move_to([2.0, -1.25, 0])

        foot1 = Text("Hoy también vive en el software", font="Noto Sans", font_size=28, color=CYAN, weight=BOLD).move_to([0, -2.75, 0])

        self.play(FadeIn(kicker1, shift=DOWN * 0.2), Write(title1), run_time=0.85)
        self.play(Create(lab_hex), Write(lab_lbl), FadeIn(lab_sub, shift=UP * 0.15), run_time=0.95)
        self.play(GrowArrow(arr1), Create(code_box), Write(code_lbl), FadeIn(code_sub, shift=UP * 0.15), run_time=1.0)
        self.play(FadeIn(foot1, shift=UP * 0.2), code_box.animate.set_stroke(color=GOLD), run_time=0.75)
        self.play(code_box.animate.set_stroke(color=CYAN), run_time=0.55)
        sync_to(t_sesgo - 0.35)
        self.play(FadeOut(VGroup(kicker1, title1, lab_hex, lab_lbl, lab_sub, arr1, code_box, code_lbl, code_sub, foot1)), run_time=0.35)

        # ── ESCENA 2: Sesgo algorítmico — red neuronal (t_sesgo -> t_escudos) ──
        kicker2 = Text("SESGO ALGORÍTMICO", font="Noto Sans", font_size=28, color=CRIMSON, weight=BOLD).move_to([0, 4.45, 0])
        title2 = Text("Prejuicios en los datos", font="Noto Sans", font_size=42, color=WHITE, weight=BOLD).move_to([0, 3.50, 0])

        xs = [-2.55, 0.0, 2.55]
        in_pts = [[xs[0], y, 0] for y in [1.45, 0.15, -1.15]]
        hid_pts = [[xs[1], y, 0] for y in [1.80, 0.65, -0.50, -1.65]]
        out_pts = [[xs[2], y, 0] for y in [0.90, -0.60]]

        edges = VGroup()
        for p1 in in_pts:
            for p2 in hid_pts:
                edges.add(Line(p1, p2, color="#334155", stroke_width=2.6, stroke_opacity=0.7))
        for p1 in hid_pts:
            for p2 in out_pts:
                edges.add(Line(p1, p2, color="#334155", stroke_width=2.6, stroke_opacity=0.7))

        bias_edges = VGroup(
            Line(in_pts[0], hid_pts[0], color=CRIMSON, stroke_width=5.5),
            Line(in_pts[1], hid_pts[1], color=CRIMSON, stroke_width=5.5),
            Line(hid_pts[0], out_pts[0], color=CRIMSON, stroke_width=6.0),
            Line(hid_pts[1], out_pts[0], color=CRIMSON, stroke_width=6.0),
        )

        in_nodes = VGroup(*[Circle(radius=0.38, color=GOLD if i == 0 else CYAN, fill_color="#0b1528", fill_opacity=0.95, stroke_width=5).move_to(p) for i, p in enumerate(in_pts)])
        hid_nodes = VGroup(*[Circle(radius=0.34, color=VIOLET, fill_color="#111827", fill_opacity=0.95, stroke_width=4).move_to(p) for p in hid_pts])
        out_top = Circle(radius=0.44, color=CRIMSON, fill_color="#2e0c14", fill_opacity=0.95, stroke_width=6).move_to(out_pts[0])
        out_bot = Circle(radius=0.36, color=EMERALD, fill_color="#06281f", fill_opacity=0.95, stroke_width=4).move_to(out_pts[1])
        out_nodes = VGroup(out_top, out_bot)

        lbl_in = Text("Datos\nhistóricos", font="Noto Sans", font_size=20, color=GOLD, weight=BOLD).move_to([-2.55, -2.35, 0])
        lbl_mid = Text("Modelo IA", font="Noto Sans", font_size=20, color=VIOLET, weight=BOLD).move_to([0.0, -2.35, 0])
        lbl_out = Text("Decisión\nsesgada", font="Noto Sans", font_size=20, color=CRIMSON, weight=BOLD).move_to([2.55, -2.35, 0])

        warn_pill = VGroup(
            RoundedRectangle(width=6.4, height=0.85, corner_radius=0.25, color=CRIMSON, fill_color="#2e0c14", fill_opacity=0.92, stroke_width=4),
            Text("Aprende y repite el prejuicio", font="Noto Sans", font_size=26, color=CRIMSON, weight=BOLD),
        ).move_to([0, -3.55, 0])

        self.play(FadeIn(kicker2, shift=DOWN * 0.2), Write(title2), run_time=0.75)
        self.play(Create(edges), FadeIn(in_nodes), FadeIn(hid_nodes), FadeIn(out_nodes), FadeIn(lbl_in), FadeIn(lbl_mid), FadeIn(lbl_out), run_time=1.05)
        self.play(Create(bias_edges), out_top.animate.scale(1.22), FadeIn(warn_pill, shift=UP * 0.2), run_time=1.0)
        # Pulso sutil de repetición
        pulse_dot = Dot(in_pts[0], color=GOLD, radius=0.14)
        self.add(pulse_dot)
        self.play(MoveAlongPath(pulse_dot, Line(in_pts[0], hid_pts[0])), run_time=0.65)
        self.play(MoveAlongPath(pulse_dot, Line(hid_pts[0], out_pts[0])), run_time=0.65)
        self.play(FadeOut(pulse_dot), out_top.animate.scale(1.0 / 1.22), run_time=0.45)

        sync_to(t_escudos - 0.35)
        self.play(FadeOut(VGroup(kicker2, title2, edges, bias_edges, in_nodes, hid_nodes, out_nodes, lbl_in, lbl_mid, lbl_out, warn_pill)), run_time=0.35)

        # ── ESCENA 3: Tres escudos clave (t_escudos -> t_responsable) ──
        kicker3 = Text("TRES ESCUDOS CLAVE", font="Noto Sans", font_size=28, color=EMERALD, weight=BOLD).move_to([0, 4.45, 0])
        title3 = Text("Proteger a las personas", font="Noto Sans", font_size=42, color=WHITE, weight=BOLD).move_to([0, 3.50, 0])
        c1 = _shield_card("1", "INTEGRIDAD CIENTÍFICA", "Honestidad absoluta en datos", CYAN, "#081c2e", 1.50)
        c2 = _shield_card("2", "PRINCIPIO DE PRECAUCIÓN", "Detener riesgo irreversible", GOLD, "#261d05", -0.75)
        c3 = _shield_card("3", "BIOÉTICA", "Medicina y biotecnología", EMERALD, "#06281f", -3.00)

        self.play(FadeIn(kicker3, shift=DOWN * 0.2), Write(title3), run_time=0.75)
        sync_to(t_integridad - 0.20)
        self.play(FadeIn(c1, shift=RIGHT * 0.45), run_time=0.75)
        sync_to(t_precaucion - 0.20)
        self.play(FadeIn(c2, shift=RIGHT * 0.45), run_time=0.75)
        sync_to(t_bioetica - 0.20)
        self.play(FadeIn(c3, shift=RIGHT * 0.45), run_time=0.75)
        self.play(
            c1[0].animate.set_stroke(width=6.5),
            c2[0].animate.set_stroke(width=6.5),
            c3[0].animate.set_stroke(width=6.5),
            run_time=0.6,
        )
        sync_to(t_responsable - 0.35)
        self.play(FadeOut(VGroup(kicker3, title3, c1, c2, c3)), run_time=0.35)

        # ── ESCENA 4: Tecnología responsable (t_responsable -> t_yt) ──
        kicker4 = Text("TECNOLOGÍA RESPONSABLE", font="Noto Sans", font_size=28, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        b_form = VGroup(
            RoundedRectangle(width=3.35, height=1.75, corner_radius=0.26, color=CYAN, fill_color="#0a162b", fill_opacity=0.95, stroke_width=5),
            Text("FÓRMULAS", font="Noto Sans", font_size=30, color=CYAN, weight=BOLD).shift(UP * 0.22),
            Text("Y algoritmos", font="Noto Sans", font_size=22, color=SLATE).shift(DOWN * 0.28),
        ).move_to([-2.0, 1.55, 0])

        b_cons = VGroup(
            RoundedRectangle(width=3.35, height=1.75, corner_radius=0.26, color=GOLD, fill_color="#2a1f05", fill_opacity=0.95, stroke_width=5),
            Text("IMPACTOS", font="Noto Sans", font_size=30, color=GOLD, weight=BOLD).shift(UP * 0.22),
            Text("Consecuencias", font="Noto Sans", font_size=22, color=SLATE).shift(DOWN * 0.28),
        ).move_to([2.0, 1.55, 0])

        al = Arrow([-1.55, 0.58, 0], [-0.65, -0.58, 0], color=CYAN, stroke_width=6)
        ar = Arrow([1.55, 0.58, 0], [0.65, -0.58, 0], color=GOLD, stroke_width=6)

        result_box = VGroup(
            RoundedRectangle(width=6.4, height=1.85, corner_radius=0.32, color=EMERALD, fill_color="#062e23", fill_opacity=0.96, stroke_width=6),
            Text("PERSONAS REALES", font="Noto Sans", font_size=40, color=EMERALD, weight=BOLD).shift(UP * 0.24),
            Text("Revisar ambos antes de desplegar", font="Noto Sans", font_size=24, color=WHITE).shift(DOWN * 0.34),
        ).move_to([0, -1.75, 0])

        self.play(FadeIn(kicker4, shift=DOWN * 0.2), FadeIn(b_form, shift=DOWN * 0.2), FadeIn(b_cons, shift=DOWN * 0.2), run_time=0.85)
        self.play(Create(al), Create(ar), FadeIn(result_box, scale=0.88), run_time=0.95)
        self.play(result_box.animate.scale(1.06), run_time=0.55)
        sync_to(t_end)
