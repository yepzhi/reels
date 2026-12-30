#!/usr/bin/env python3
"""
engine/scenes/manim_youtube_generic.py — Intro vectorial nativa 16:9 (1920×1080 @ 30 fps)
estilo 3Blue1Brown (Manim Community) para TODOS los videos de YouTube de JóvenesSTEM.

Reemplaza el intro 3D pesado de Blender con el método Gold oficial:
  - Fondo `#050914` + `NumberPlane` sutil
  - Header prominente `MÓDULO <id> · <title>`
  - Emblema geométrico central STEM + 3 nodos radiales con los primeros keyPoints del módulo
  - Lee `MANIM_YT_SPEC_JSON` (path a JSON con module_id, title, chapter, key_points, duration)
"""
import json
import os
import textwrap
from pathlib import Path

from manim import *

config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 16.0
config.frame_height = 9.0
config.fps = 30
config.background_color = "#050914"

CYAN = "#38bdf8"
EMERALD = "#34d399"
GOLD = "#facc15"
VIOLET = "#a78bfa"
SLATE = "#cbd5e1"


def _load_spec() -> dict:
    sp = os.environ.get("MANIM_YT_SPEC_JSON", "")
    if sp and Path(sp).exists():
        return json.loads(Path(sp).read_text(encoding="utf-8"))
    return {
        "module_id": "0.5",
        "title": "Ética en la Ciencia",
        "chapter": "Capítulo 0 · Introducción STEM",
        "key_points": [
            "Naturaleza dual de la ciencia",
            "Integridad y precaución",
            "Bioética en tecnología real",
        ],
        "duration": 10.0,
    }


def _short_label(text: str, width: int = 24, max_lines: int = 2) -> str:
    clean = " ".join(str(text or "").split())
    lines = textwrap.wrap(clean, width=width)[:max_lines]
    if lines and len(clean) > width * max_lines and not lines[-1].endswith("…"):
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return "\n".join(lines) if lines else "Concepto clave"


class YouTubeManimIntro(Scene):
    def construct(self):
        spec = _load_spec()
        mod_id = str(spec.get("module_id") or "0.0")
        title = str(spec.get("title") or "JóvenesSTEM")
        chapter = str(spec.get("chapter") or "Clase Completa")
        raw_kps = list(spec.get("key_points") or [])[:3]
        while len(raw_kps) < 3:
            raw_kps.append(["Fundamento científico", "Pensamiento crítico", "Aplicación práctica"][len(raw_kps)])
        dur = max(4.0, float(spec.get("duration") or 10.0))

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

        # Header prominente estilo Gold (arriba, centrado)
        pill_txt = Text(f"MÓDULO {mod_id}  ·  {chapter[:40]}", font="Noto Sans", font_size=24, color=GOLD, weight=BOLD)
        pill_bg = RoundedRectangle(
            width=max(5.8, pill_txt.width + 0.9), height=0.72, corner_radius=0.36,
            color=GOLD, fill_color="#070b14", fill_opacity=0.88, stroke_width=3.5,
        )
        top_pill = VGroup(pill_bg, pill_txt).move_to([0, 3.45, 0])

        main_title = Text(
            _short_label(title, width=38, max_lines=2),
            font="Noto Sans", font_size=52, color=WHITE, weight=BOLD, line_spacing=1.08,
        ).move_to([0, 2.25, 0])

        # Emblema hexagonal central
        outer_hex = RegularPolygon(n=6, radius=1.35, color=CYAN, stroke_width=6, fill_color="#08162c", fill_opacity=0.92).move_to([-4.2, -0.75, 0])
        inner_hex = RegularPolygon(n=6, radius=0.92, color=GOLD, stroke_width=3.5, stroke_opacity=0.75).move_to(outer_hex.get_center())
        mod_num = Text(mod_id, font="Noto Sans", font_size=62, color=WHITE, weight=BOLD).move_to(outer_hex.get_center())
        emblem = VGroup(outer_hex, inner_hex, mod_num)

        # 3 nodos de ruta a la derecha (mapa mental del módulo)
        cols = [CYAN, GOLD, EMERALD]
        fills = ["#081c2e", "#261d05", "#06281f"]
        ys = [0.65, -0.75, -2.15]
        cards = VGroup()
        arrows = VGroup()
        for idx, (kp, col, fl, y) in enumerate(zip(raw_kps, cols, fills, ys), start=1):
            box = RoundedRectangle(width=7.1, height=1.10, corner_radius=0.22, color=col, fill_color=fl, fill_opacity=0.93, stroke_width=4).move_to([2.45, y, 0])
            num = Text(f"0{idx}", font="Noto Sans", font_size=26, color=col, weight=BOLD).move_to([-0.55, y, 0])
            txt = Text(_short_label(kp, width=32, max_lines=2), font="Noto Sans", font_size=24, color=WHITE, line_spacing=1.05).move_to([2.75, y, 0])
            cards.add(VGroup(box, num, txt))
            arrows.add(Arrow(outer_hex.get_right() + UP * ((idx - 2) * -0.25), box.get_left() + LEFT * 0.08, color=col, stroke_width=4.5, buff=0.05))

        t_step = min(1.0, dur * 0.14)
        self.play(FadeIn(top_pill, shift=DOWN * 0.25), Write(main_title), run_time=min(1.05, t_step * 1.1))
        self.play(Create(outer_hex), Create(inner_hex), Write(mod_num), run_time=min(0.95, t_step))
        self.play(inner_hex.animate.rotate(PI / 6), run_time=min(0.75, t_step * 0.8), rate_func=smooth)
        for arr, card in zip(arrows, cards):
            if self.renderer.time + 0.55 < dur:
                self.play(GrowArrow(arr), FadeIn(card, shift=RIGHT * 0.35), run_time=min(0.68, max(0.35, (dur - self.renderer.time) * 0.24)))
        sync_to(dur)
