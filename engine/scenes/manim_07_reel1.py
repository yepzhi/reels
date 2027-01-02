#!/usr/bin/env python3
"""
engine/scenes/manim_07_reel1.py — Explicador vectorial 100% Manim 3Blue1Brown rediseñado
para el Acto 2 de `0.7_reel1` (*Neosys Aeon*: "Por qué tener más información puede nublar tu mente").

Render vertical nativo 1080×1920 @ 60 fps:
  - Escena 1: FILTRO DEL EGO + ráfaga de 6 cápsulas concretas (las que confirman pasan,
              las pruebas en contra rebotan) + medidores animados SESGO 92% vs. CLARIDAD 18%.
  - Escena 2: Consola `DEBUG // TU_MENTE.py` con 3 checks animados (FUENTE, PRUEBA, BRÚJULA ÉTICA)
              y transformación en vivo de onda caótica roja → onda sinusoidal limpia esmeralda-dorada.
"""
import json
import math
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
        "start_offset": 18.4,
        "t_mid": 30.6,
        "t_yt": 41.2,
    }


def _make_capsule(label: str, color: str, fill_c: str, pos) -> VGroup:
    box = RoundedRectangle(
        width=2.85, height=0.72, corner_radius=0.34,
        color=color, fill_color=fill_c, fill_opacity=0.95, stroke_width=4,
    )
    txt = Text(label, font="Noto Sans", font_size=21, color=WHITE, weight=BOLD)
    return VGroup(box, txt).move_to(pos)


class NeosysBiasManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 18.4))
        t_mid = max(5.5, float(tm.get("t_mid", offset + 12.0)) - offset)
        t_end = max(t_mid + 5.0, float(tm.get("t_yt", offset + 22.8)) - offset)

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

        # ── ESCENA 1: RAZONAMIENTO MOTIVADO (Filtro del ego + medidores en vivo) ──
        k1 = Text("TRAMPA DEL ALGORITMO", font="Noto Sans", font_size=25, color=CORAL, weight=BOLD).move_to([0, 4.75, 0])
        h1 = Text("Razonamiento motivado", font="Noto Sans", font_size=39, color=WHITE, weight=BOLD).move_to([0, 3.85, 0])

        shield = RoundedRectangle(
            width=7.4, height=0.86, corner_radius=0.22,
            color=VIOLET, fill_color="#231238", fill_opacity=0.95, stroke_width=5,
        ).move_to([0, 0.95, 0])
        shield_lbl = Text("🛡  FILTRO DEL EGO", font="Noto Sans", font_size=24, color=VIOLET, weight=BOLD).move_to(shield.get_center())

        # Medidores animados abajo
        g_bg1 = RoundedRectangle(width=6.8, height=0.44, corner_radius=0.18, color="#334155", fill_color="#0f172a", fill_opacity=0.9, stroke_width=2).move_to([0, -2.55, 0])
        g_fill1 = RoundedRectangle(width=0.6, height=0.38, corner_radius=0.16, color=CORAL, fill_color=CORAL, fill_opacity=0.95, stroke_width=0)
        g_fill1.align_to(g_bg1, LEFT).shift(RIGHT * 0.04)
        g_lbl1 = Text("SESGO DE CONFIRMACIÓN", font="Noto Sans", font_size=19, color=CORAL, weight=BOLD).next_to(g_bg1, UP, aligned_edge=LEFT, buff=0.10)
        g_val1 = Text("92%", font="Noto Sans", font_size=22, color=CORAL, weight=BOLD).next_to(g_bg1, UP, aligned_edge=RIGHT, buff=0.10)

        g_bg2 = RoundedRectangle(width=6.8, height=0.44, corner_radius=0.18, color="#334155", fill_color="#0f172a", fill_opacity=0.9, stroke_width=2).move_to([0, -3.65, 0])
        g_fill2 = RoundedRectangle(width=5.4, height=0.38, corner_radius=0.16, color=CYAN, fill_color=CYAN, fill_opacity=0.95, stroke_width=0)
        g_fill2.align_to(g_bg2, LEFT).shift(RIGHT * 0.04)
        g_lbl2 = Text("CLARIDAD REAL", font="Noto Sans", font_size=19, color=CYAN, weight=BOLD).next_to(g_bg2, UP, aligned_edge=LEFT, buff=0.10)
        g_val2 = Text("18%", font="Noto Sans", font_size=22, color=CYAN, weight=BOLD).next_to(g_bg2, UP, aligned_edge=RIGHT, buff=0.10)

        self.play(FadeIn(k1, shift=DOWN * 0.16), Write(h1), run_time=0.65)
        self.play(FadeIn(shield, scale=0.94), FadeIn(shield_lbl), run_time=0.50)
        self.play(FadeIn(g_bg1), FadeIn(g_fill1), FadeIn(g_lbl1), FadeIn(g_bg2), FadeIn(g_fill2), FadeIn(g_lbl2), run_time=0.45)

        # Ráfaga de 6 cápsulas: doradas pasan; cian/rojas con evidencia rebotan
        pass_caps = [
            ("Tienes razón", [-1.9, 2.55, 0], [-1.9, -0.35, 0]),
            ("Viral · 1M", [0.0, 2.55, 0], [0.0, -1.25, 0]),
            ("Confirma mi idea", [1.9, 2.55, 0], [1.9, -0.35, 0]),
        ]
        bounce_caps = [
            ("Dato medible", [-2.1, 2.55, 0], [-3.75, 2.15, 0]),
            ("Prueba en contra", [0.0, 2.55, 0], [3.55, 2.95, 0]),
            ("Fuente real", [2.1, 2.55, 0], [3.75, 1.95, 0]),
        ]

        kept_mobs = VGroup()
        bounced_mobs = VGroup()
        for idx in range(3):
            plbl, pstart, pend = pass_caps[idx]
            blbl, bstart, bend = bounce_caps[idx]
            cp = _make_capsule(plbl, GOLD, "#2b2106", pstart)
            cb = _make_capsule(blbl, CYAN, "#082038", bstart)
            kept_mobs.add(cp)
            bounced_mobs.add(cb)
            self.play(FadeIn(cp, shift=DOWN * 0.25), FadeIn(cb, shift=DOWN * 0.25), run_time=0.35)
            self.play(
                cp.animate.move_to(pend).scale(0.92),
                cb.animate.move_to(bend).rotate(-0.26 if idx == 0 else 0.26).set_opacity(0.32),
                shield.animate.set_stroke(CORAL if idx == 1 else VIOLET, width=7),
                run_time=0.62,
            )

        target_fill1 = RoundedRectangle(width=6.22, height=0.38, corner_radius=0.16, color=CORAL, fill_color=CORAL, fill_opacity=0.95, stroke_width=0)
        target_fill1.align_to(g_bg1, LEFT).shift(RIGHT * 0.04)
        target_fill2 = RoundedRectangle(width=1.24, height=0.38, corner_radius=0.16, color=CYAN, fill_color=CYAN, fill_opacity=0.95, stroke_width=0)
        target_fill2.align_to(g_bg2, LEFT).shift(RIGHT * 0.04)

        self.play(
            Transform(g_fill1, target_fill1),
            Transform(g_fill2, target_fill2),
            FadeIn(g_val1),
            FadeIn(g_val2),
            run_time=0.75,
        )
        sync_to(t_mid)

        # ── ESCENA 2: DEBUG // TU_MENTE.py + onda caótica → señal limpia ──
        s1_all = VGroup(k1, h1, shield, shield_lbl, kept_mobs, bounced_mobs, g_bg1, g_fill1, g_lbl1, g_val1, g_bg2, g_fill2, g_lbl2, g_val2)
        self.play(FadeOut(s1_all, shift=LEFT * 0.55), run_time=0.45)

        console_bg = RoundedRectangle(
            width=7.8, height=5.45, corner_radius=0.28,
            color=CYAN, fill_color="#071324", fill_opacity=0.95, stroke_width=5,
        ).move_to([0, 1.35, 0])
        c_bar = RoundedRectangle(width=7.8, height=0.70, corner_radius=0.22, color=CYAN, fill_color="#0c2544", fill_opacity=0.95, stroke_width=0).move_to([0, 3.74, 0])
        c_title = Text("DEBUG // TU_MENTE.py", font="Noto Sans", font_size=26, color=CYAN, weight=BOLD).move_to(c_bar.get_center())
        dots = VGroup(
            Dot([-3.35, 3.74, 0], radius=0.09, color=CORAL),
            Dot([-3.02, 3.74, 0], radius=0.09, color=GOLD),
            Dot([-2.69, 3.74, 0], radius=0.09, color=EMERALD),
        )
        self.play(FadeIn(console_bg, scale=0.94), FadeIn(c_bar), FadeIn(c_title), FadeIn(dots), run_time=0.60)

        checks = [
            (2.55, "FUENTE", "¿Quién lo dice y con qué datos?", CYAN),
            (1.15, "PRUEBA", "¿Se puede medir y refutar?", GOLD),
            (-0.25, "BRÚJULA ÉTICA", "Verdad por encima del ego", EMERALD),
        ]
        # Onda caótica roja abajo
        ax = Axes(x_range=[0, 6.28, 1.57], y_range=[-1.4, 1.4, 1], x_length=7.2, y_length=1.7, tips=False,
                  axis_config={"stroke_color": "#1e3a5f", "stroke_width": 2, "include_ticks": False}).move_to([0, -2.55, 0])
        noisy_wave = ax.plot(
            lambda x: 0.55 * math.sin(3.5 * x) + 0.42 * math.cos(8.2 * x) + 0.28 * math.sin(13.0 * x),
            color=CORAL, stroke_width=5,
        )
        clean_wave = ax.plot(
            lambda x: 0.92 * math.sin(2.0 * x),
            color=EMERALD, stroke_width=6,
        )
        w_lbl_bad = Text("RUIDO ALGORÍTMICO", font="Noto Sans", font_size=22, color=CORAL, weight=BOLD).next_to(ax, DOWN, buff=0.18)
        w_lbl_ok = Text("SEÑAL LIMPIA · 96%", font="Noto Sans", font_size=24, color=GOLD, weight=BOLD).next_to(ax, DOWN, buff=0.18)

        self.play(Create(ax), Create(noisy_wave), FadeIn(w_lbl_bad), run_time=0.70)

        for yp, label, sub, col in checks:
            row_bg = RoundedRectangle(width=6.9, height=1.10, corner_radius=0.18, color=col, fill_color="#0b1d35", fill_opacity=0.92, stroke_width=3).move_to([0, yp, 0])
            chk = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.12, color=col, fill_color=col, fill_opacity=0.25, stroke_width=4).move_to([-2.85, yp, 0])
            mark = Text("✓", font="Noto Sans", font_size=34, color=col, weight=BOLD).move_to(chk.get_center())
            lt = Text(label, font="Noto Sans", font_size=27, color=col, weight=BOLD).move_to([-1.15, yp + 0.22, 0])
            lt.align_to([-2.28, 0, 0], LEFT)
            st = Text(sub, font="Noto Sans", font_size=20, color=SLATE).move_to([-1.15, yp - 0.24, 0])
            st.align_to([-2.28, 0, 0], LEFT)
            self.play(FadeIn(row_bg, shift=UP * 0.18), FadeIn(chk), FadeIn(mark, scale=1.4), FadeIn(lt), FadeIn(st), run_time=0.58)

        self.play(
            Transform(noisy_wave, clean_wave),
            Transform(w_lbl_bad, w_lbl_ok),
            console_bg.animate.set_stroke(EMERALD, width=6),
            run_time=1.05,
        )
        sync_to(t_end)
