#!/usr/bin/env python3
"""
engine/scenes/manim_reel_generic.py — Explicador vectorial universal 100% Manim 3Blue1Brown
para el Acto 2 de CUALQUIER Reel (`1080×1920 @ 60 fps`, `gold_standard_v4_final`).

Lee `MANIM_TIMING_JSON` con:
  - module_id, title, hook, act2_cards ([{kicker, label}, ...])
  - start_offset, t_mid, t_yt
"""
import json
import os
import textwrap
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
PALETTE = [
    (CYAN, "#081f33"),
    (GOLD, "#2b2106"),
    (EMERALD, "#062e23"),
    (VIOLET, "#1f1438"),
]


def _load_timing() -> dict:
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "module_id": "0.0",
        "title": "Ciencia en acción",
        "hook": "Entender cómo funciona el mundo.",
        "act2_cards": [
            {"kicker": "IDEA CLAVE", "label": "Observa con rigor"},
            {"kicker": "CRITERIO", "label": "Evidencia sobre ruido"},
            {"kicker": "EN LA PRÁCTICA", "label": "Pensamiento STEM"},
        ],
        "start_offset": 16.0,
        "t_mid": 26.0,
        "t_yt": 38.0,
    }


def _wrap(text: str, width: int = 24, max_lines: int = 3) -> str:
    clean = " ".join(str(text or "").split())
    lines = textwrap.wrap(clean, width=width)[:max_lines]
    if lines and len(clean) > width * max_lines and not lines[-1].endswith("…"):
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return "\n".join(lines) if lines else "Concepto clave"


class GenericGoldManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 16.0))
        t_mid = max(4.0, float(tm.get("t_mid", offset + 10.0)) - offset)
        t_end = max(t_mid + 4.0, float(tm.get("t_yt", offset + 22.0)) - offset)

        raw_cards = [c for c in (tm.get("act2_cards") or []) if "youtube" not in str(c.get("label", "")).lower()]
        if not raw_cards:
            raw_cards = [
                {"kicker": "IDEA CLAVE", "label": str(tm.get("title") or "Concepto STEM")},
                {"kicker": "EN LA PRÁCTICA", "label": str(tm.get("hook") or "Aplicar con criterio")},
            ]
        cards_p1 = raw_cards[:2]
        cards_p2 = raw_cards[2:4] if len(raw_cards) > 2 else raw_cards[-1:]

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

        def make_card(kicker: str, label: str, col: str, fill_c: str, y_pos: float, width: float = 7.4):
            box = RoundedRectangle(
                width=width, height=2.25, corner_radius=0.28,
                color=col, fill_color=fill_c, fill_opacity=0.94, stroke_width=5,
            )
            tk = Text(str(kicker).upper()[:28], font="Noto Sans", font_size=24, color=col, weight=BOLD)
            tl = Text(_wrap(label, width=26, max_lines=2), font="Noto Sans", font_size=32, color=WHITE, weight=BOLD, line_spacing=1.12)
            inner = VGroup(tk, tl).arrange(DOWN, buff=0.22)
            return VGroup(box, inner).move_to([0, y_pos, 0])

        # ── FASE 1: Concepto central del módulo ──
        k1 = Text(f"MÓDULO {tm.get('module_id', '0.0')}", font="Noto Sans", font_size=26, color=GOLD, weight=BOLD).move_to([0, 4.35, 0])
        h1 = Text(_wrap(tm.get("title", "JóvenesSTEM"), width=22, max_lines=2), font="Noto Sans", font_size=40, color=WHITE, weight=BOLD, line_spacing=1.12).move_to([0, 3.15, 0])
        self.play(FadeIn(k1, shift=DOWN * 0.18), Write(h1), run_time=0.72)

        phase1_group = VGroup()
        y_slots = [0.65, -2.05] if len(cards_p1) >= 2 else [-0.55]
        for idx, c in enumerate(cards_p1):
            col, fl = PALETTE[idx % len(PALETTE)]
            card = make_card(c.get("kicker", "IDEA"), c.get("label", ""), col, fl, y_slots[idx])
            phase1_group.add(card)
            self.play(FadeIn(card, shift=UP * 0.35), run_time=0.65)
            if idx == 0 and len(cards_p1) >= 2:
                arr = Arrow([0, -0.52, 0], [0, -0.90, 0], color=GOLD, stroke_width=5, buff=0.05)
                phase1_group.add(arr)
                self.play(GrowArrow(arr), run_time=0.35)

        sync_to(t_mid)

        # ── FASE 2: Síntesis / aplicación práctica ──
        self.play(FadeOut(phase1_group, shift=LEFT * 0.5), FadeOut(k1), FadeOut(h1), run_time=0.45)

        k2 = Text("APLICACIÓN REAL", font="Noto Sans", font_size=26, color=EMERALD, weight=BOLD).move_to([0, 4.25, 0])
        self.play(FadeIn(k2, shift=DOWN * 0.18), run_time=0.45)

        phase2_group = VGroup()
        y_slots2 = [1.2, -1.65] if len(cards_p2) >= 2 else [0.1]
        for idx, c in enumerate(cards_p2):
            col, fl = PALETTE[(idx + 2) % len(PALETTE)]
            card = make_card(c.get("kicker", "CLAVE"), c.get("label", ""), col, fl, y_slots2[idx])
            phase2_group.add(card)
            self.play(FadeIn(card, scale=0.92), run_time=0.65)

        # Anillo final de validación STEM
        ring = Circle(radius=0.65, color=GOLD, stroke_width=5).move_to([0, -3.55, 0])
        lbl = Text("CRITERIO STEM", font="Noto Sans", font_size=22, color=GOLD, weight=BOLD).next_to(ring, DOWN, buff=0.18)
        self.play(Create(ring), FadeIn(lbl, shift=UP * 0.12), run_time=0.60)
        sync_to(t_end)
