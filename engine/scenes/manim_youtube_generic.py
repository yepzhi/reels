#!/usr/bin/env python3
"""
engine/scenes/manim_youtube_generic.py — Intro / Explicador vectorial 16:9 (1920×1080 @ 60 fps)
estilo 3Blue1Brown (Manim Community) para YouTube de JóvenesSTEM (`gold_standard_v4_final`).

Extrapola las 5 plantillas visuales dinámicas de Reels al formato panorámico 16:9:
  - wave_filter, three_gates, scale_compare, cycle_flow, split_contrast
Lee `MANIM_YT_SPEC_JSON` (module_id, title, chapter, key_points, duration, manim_template).
"""
import json
import math
import os
import textwrap
from pathlib import Path

from manim import *

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 16.0
config.frame_height = 9.0
config.fps = 60
config.background_color = "#050914"

CYAN = "#38bdf8"
EMERALD = "#34d399"
GOLD = "#facc15"
VIOLET = "#a78bfa"
CORAL = "#fb7185"
SLATE = "#cbd5e1"


def _load_spec() -> dict:
    sp = os.environ.get("MANIM_YT_SPEC_JSON", "")
    if sp and Path(sp).exists():
        return json.loads(Path(sp).read_text(encoding="utf-8"))
    return {
        "module_id": "0.5",
        "title": "Ética en la Ciencia",
        "chapter": "Capítulo 0 · Introducción STEM",
        "manim_template": "",
        "key_points": [
            "Naturaleza dual de la ciencia",
            "Integridad y precaución",
            "Bioética en tecnología real",
        ],
        "duration": 10.0,
    }


def _short_label(text: str, width: int = 26, max_lines: int = 2) -> str:
    clean = " ".join(str(text or "").split())
    lines = textwrap.wrap(clean, width=width)[:max_lines]
    if lines and len(clean) > width * max_lines and not lines[-1].endswith("…"):
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return "\n".join(lines) if lines else "Concepto clave"


def _pick_template(spec: dict) -> str:
    exp = str(spec.get("manim_template") or "").strip().lower()
    if exp in ("wave_filter", "three_gates", "scale_compare", "cycle_flow", "split_contrast"):
        return exp
    blob = f"{spec.get('title', '')} {' '.join(spec.get('key_points') or [])}".lower()
    if any(k in blob for k in ("sesgo", "ruido", "onda", "claridad", "eco", "niebla")):
        return "wave_filter"
    if any(k in blob for k in ("patente", "puerta", "filtro", "pasos", "inglés", "estándar")):
        return "three_gates"
    if any(k in blob for k in ("mito", "falso", "vs", "≠", "dogma")):
        return "split_contrast"
    if any(k in blob for k in ("agujero", "sol", "escala", "energía", "eficiente", "temperatura")):
        return "scale_compare"
    return "cycle_flow"


class YouTubeManimIntro(Scene):
    def construct(self):
        spec = _load_spec()
        mod_id = str(spec.get("module_id") or "0.0")
        title = str(spec.get("title") or "JóvenesSTEM")
        chapter = str(spec.get("chapter") or "Clase Completa")
        raw_kps = list(spec.get("key_points") or [])[:3]
        while len(raw_kps) < 3:
            raw_kps.append(["Fundamento científico", "Pensamiento crítico", "Aplicación práctica"][len(raw_kps)])
        dur = max(4.5, float(spec.get("duration") or 10.0))
        tpl = _pick_template(spec)

        plane = NumberPlane(
            x_range=[-9, 9, 1],
            y_range=[-5, 5, 1],
            background_line_style={"stroke_color": "#1e3a5f", "stroke_width": 1.6, "stroke_opacity": 0.28},
            axis_config={"stroke_color": "#38bdf8", "stroke_width": 1.2, "stroke_opacity": 0.22},
        )
        self.add(plane)

        def sync_to(target_t: float):
            dt = target_t - self.renderer.time
            if dt > 0.04:
                self.wait(dt)

        pill_txt = Text(f"MÓDULO {mod_id}  ·  {chapter[:42]}", font="Noto Sans", font_size=24, color=GOLD, weight=BOLD)
        pill_bg = RoundedRectangle(
            width=max(6.2, pill_txt.width + 0.9), height=0.70, corner_radius=0.35,
            color=GOLD, fill_color="#070b14", fill_opacity=0.90, stroke_width=3.5,
        )
        top_pill = VGroup(pill_bg, pill_txt).move_to([0, 3.65, 0])
        main_title = Text(
            _short_label(title, width=42, max_lines=2),
            font="Noto Sans", font_size=48, color=WHITE, weight=BOLD, line_spacing=1.08,
        ).move_to([0, 2.55, 0])
        self.play(FadeIn(top_pill, shift=DOWN * 0.22), Write(main_title), run_time=0.85)

        if tpl == "wave_filter":
            ax = Axes(x_range=[0, 6.28, 1.57], y_range=[-2, 2, 1], x_length=6.6, y_length=3.4, axis_config={"color": "#334155"}).move_to([-3.2, -0.8, 0])
            noisy = ax.plot(lambda x: 0.85 * math.sin(2 * x) + 0.45 * math.sin(10 * x), color=CORAL, stroke_width=4)
            clean = ax.plot(lambda x: 1.25 * math.sin(2 * x), color=EMERALD, stroke_width=5.5)
            self.play(Create(ax), Create(noisy), run_time=1.0)
            self.play(Transform(noisy, clean), run_time=1.0)
            self._show_right_points(raw_kps, dur, x_center=3.6)
        elif tpl == "scale_compare":
            vals = [0.32, 0.66, 0.95]
            cols = [SLATE, CYAN, GOLD]
            xs = [-5.0, -3.1, -1.2]
            base_y = -2.6
            self.play(Create(Line([-6.2, base_y, 0], [0.1, base_y, 0], color=SLATE, stroke_width=3)), run_time=0.35)
            for v, col, x in zip(vals, cols, xs):
                h = 3.6 * v
                r = RoundedRectangle(width=1.15, height=h, corner_radius=0.14, color=col, fill_color=col, fill_opacity=0.85).move_to([x, base_y + h / 2 + 0.04, 0])
                self.play(GrowFromEdge(r, DOWN), run_time=0.55)
            self._show_right_points(raw_kps, dur, x_center=3.8)
        elif tpl == "split_contrast":
            b1 = VGroup(
                RoundedRectangle(width=5.8, height=2.9, corner_radius=0.28, color=CORAL, fill_color="#300e19", fill_opacity=0.94, stroke_width=4.5),
                Text("✕  MITO / RUIDO", font="Noto Sans", font_size=24, color=CORAL, weight=BOLD).shift(UP * 0.8),
                Text(_short_label(raw_kps[0], 24, 2), font="Noto Sans", font_size=26, color=WHITE, weight=BOLD).shift(DOWN * 0.2),
            ).move_to([-3.6, -0.85, 0])
            b2 = VGroup(
                RoundedRectangle(width=5.8, height=2.9, corner_radius=0.28, color=EMERALD, fill_color="#062d22", fill_opacity=0.96, stroke_width=5),
                Text("✓  EVIDENCIA STEM", font="Noto Sans", font_size=24, color=EMERALD, weight=BOLD).shift(UP * 0.8),
                Text(_short_label(raw_kps[1], 24, 2), font="Noto Sans", font_size=26, color=WHITE, weight=BOLD).shift(DOWN * 0.2),
            ).move_to([3.6, -0.85, 0])
            arr = Arrow([-0.55, -0.85, 0], [0.55, -0.85, 0], color=GOLD, stroke_width=6)
            self.play(FadeIn(b1, shift=LEFT * 0.3), run_time=0.75)
            self.play(GrowArrow(arr), FadeIn(b2, shift=RIGHT * 0.3), run_time=0.85)
            self.play(Indicate(b2[0], color=GOLD, scale_factor=1.03), run_time=0.65)
        elif tpl == "three_gates":
            cols = [CYAN, VIOLET, GOLD]
            fills = ["#081f33", "#1f1438", "#2a2006"]
            xs = [-4.6, 0.0, 4.6]
            beam = Dot(radius=0.18, color=GOLD).move_to([-6.8, -0.85, 0])
            self.play(FadeIn(beam), run_time=0.25)
            for idx, (kp, col, fl, x) in enumerate(zip(raw_kps, cols, fills, xs), start=1):
                g = VGroup(
                    RoundedRectangle(width=3.85, height=3.1, corner_radius=0.26, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=4.5),
                    Text(f"0{idx}", font="Noto Sans", font_size=40, color=col, weight=BOLD).shift(UP * 0.9),
                    Text(_short_label(kp, 18, 3), font="Noto Sans", font_size=23, color=WHITE, weight=BOLD, line_spacing=1.08).shift(DOWN * 0.35),
                ).move_to([x, -0.85, 0])
                self.play(FadeIn(g, scale=0.9), beam.animate.move_to([x, -2.75, 0]), run_time=0.78)
        else:
            # cycle_flow 16:9: emblema hexagonal + 3 nodos conectados con pulso orbital
            outer_hex = RegularPolygon(n=6, radius=1.45, color=CYAN, stroke_width=6, fill_color="#08162c", fill_opacity=0.92).move_to([-4.2, -0.85, 0])
            inner_hex = RegularPolygon(n=6, radius=0.98, color=GOLD, stroke_width=3.5, stroke_opacity=0.78).move_to(outer_hex.get_center())
            mod_num = Text(mod_id, font="Noto Sans", font_size=60, color=WHITE, weight=BOLD).move_to(outer_hex.get_center())
            self.play(Create(outer_hex), Create(inner_hex), Write(mod_num), run_time=0.85)
            self.play(inner_hex.animate.rotate(PI / 6), run_time=0.65, rate_func=smooth)
            self._show_right_points(raw_kps, dur, x_center=2.6, anchor_left=outer_hex.get_right())

        sync_to(dur)

    def _show_right_points(self, raw_kps, dur, x_center=2.6, anchor_left=None):
        cols = [CYAN, GOLD, EMERALD]
        fills = ["#081c2e", "#261d05", "#06281f"]
        ys = [0.65, -0.85, -2.35]
        for idx, (kp, col, fl, y) in enumerate(zip(raw_kps, cols, fills, ys), start=1):
            box = RoundedRectangle(width=6.8, height=1.12, corner_radius=0.22, color=col, fill_color=fl, fill_opacity=0.94, stroke_width=4).move_to([x_center, y, 0])
            num = Text(f"0{idx}", font="Noto Sans", font_size=26, color=col, weight=BOLD).move_to([x_center - 2.85, y, 0])
            txt = Text(_short_label(kp, width=30, max_lines=2), font="Noto Sans", font_size=23, color=WHITE, line_spacing=1.05).move_to([x_center + 0.35, y, 0])
            card = VGroup(box, num, txt)
            if self.renderer.time + 0.55 < dur:
                if anchor_left is not None:
                    arr = Arrow(anchor_left + UP * ((idx - 2) * -0.22), box.get_left() + LEFT * 0.08, color=col, stroke_width=4.2, buff=0.05)
                    self.play(GrowArrow(arr), FadeIn(card, shift=RIGHT * 0.30), run_time=0.62)
                else:
                    self.play(FadeIn(card, shift=RIGHT * 0.30), run_time=0.60)
