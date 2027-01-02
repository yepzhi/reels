#!/usr/bin/env python3
"""
engine/scenes/manim_reel_generic.py — Explicador vectorial 100% Manim 3Blue1Brown
con 5 plantillas visuales vivas (`1080×1920 @ 60 fps`, `gold_standard_v4_final`).

Plantillas (`manim_template` en MANIM_TIMING_JSON o inferida semánticamente):
  1. wave_filter    — Onda ruidosa filtrada en señal pura (ideal: sesgos, ruido, señales, ondas)
  2. three_gates    — 3 compuertas secuenciales atravesadas por un haz de luz (ideal: 3 filtros, 3 puertas, 3 pasos)
  3. scale_compare  — Barras comparativas animadas + indicador de magnitud (ideal: física, cosmos, escalas)
  4. cycle_flow     — Ciclo de nodos vivos con pulso viajero (ideal: sistemas, método, economía, ciclos)
  5. split_contrast — Mito/Ruido (rojo) vs. Evidencia/Ciencia (esmeralda/oro) con transformación viva
"""
import json
import math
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


def _load_timing() -> dict:
    tp = os.environ.get("MANIM_TIMING_JSON", "")
    if tp and Path(tp).exists():
        return json.loads(Path(tp).read_text(encoding="utf-8"))
    return {
        "module_id": "0.0",
        "slot": 1,
        "title": "Ciencia en acción",
        "hook": "Entender cómo funciona el mundo.",
        "manim_template": "",
        "act2_cards": [
            {"kicker": "IDEA CLAVE", "label": "Observa con rigor"},
            {"kicker": "CRITERIO", "label": "Evidencia sobre ruido"},
            {"kicker": "EN LA PRÁCTICA", "label": "Pensamiento STEM"},
        ],
        "start_offset": 16.0,
        "t_mid": 26.0,
        "t_yt": 38.0,
    }


def _wrap(text: str, width: int = 24, max_lines: int = 2) -> str:
    clean = " ".join(str(text or "").split())
    lines = textwrap.wrap(clean, width=width)[:max_lines]
    if lines and len(clean) > width * max_lines and not lines[-1].endswith("…"):
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return "\n".join(lines) if lines else "Concepto clave"


def _pick_template(tm: dict) -> str:
    explicit = str(tm.get("manim_template") or "").strip().lower()
    if explicit in ("wave_filter", "three_gates", "scale_compare", "cycle_flow", "split_contrast"):
        return explicit
    blob = f"{tm.get('title', '')} {tm.get('hook', '')} {json.dumps(tm.get('act2_cards', []), ensure_ascii=False)}".lower()
    if any(k in blob for k in ("3 ", "tres ", "filtro", "puerta", "patentar", "pasos", "motor", "01 ")):
        return "three_gates"
    if any(k in blob for k in ("sesgo", "ruido", "señal", "onda", "eco", "antivirus", "niebla", "claridad")):
        return "wave_filter"
    if any(k in blob for k in ("mito", "vs", "≠", "falso", "examen", "petróleo", "dogma", "no fue")):
        return "split_contrast"
    if any(k in blob for k in ("agujero", "sol", "escala", "temperatura", "kelvin", "eficiente", "millones", "90%")):
        return "scale_compare"
    return "cycle_flow"


class GenericGoldManimReel(Scene):
    def construct(self):
        tm = _load_timing()
        offset = float(tm.get("start_offset", 16.0))
        t_mid = max(4.2, float(tm.get("t_mid", offset + 10.0)) - offset)
        t_end = max(t_mid + 4.2, float(tm.get("t_yt", offset + 22.0)) - offset)
        tpl = _pick_template(tm)

        raw_cards = [
            c for c in (tm.get("act2_cards") or [])
            if isinstance(c, dict) and "youtube" not in str(c.get("label", "")).lower()
        ]
        while len(raw_cards) < 3:
            defaults = [
                {"kicker": "CONCEPTO", "label": str(tm.get("title") or "Pensamiento STEM")},
                {"kicker": "EVIDENCIA", "label": "Validar con método real"},
                {"kicker": "ACCIÓN", "label": "Construir soluciones"},
            ]
            raw_cards.append(defaults[len(raw_cards)])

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

        k_top = Text(f"MÓDULO {tm.get('module_id', '0.0')}", font="Noto Sans", font_size=26, color=GOLD, weight=BOLD).move_to([0, 4.45, 0])
        h_top = Text(_wrap(tm.get("title", "JóvenesSTEM"), width=24, max_lines=2), font="Noto Sans", font_size=36, color=WHITE, weight=BOLD, line_spacing=1.10).move_to([0, 3.35, 0])
        self.play(FadeIn(k_top, shift=DOWN * 0.18), Write(h_top), run_time=0.68)

        if tpl == "wave_filter":
            self._run_wave_filter(raw_cards, t_mid, t_end, sync_to)
        elif tpl == "three_gates":
            self._run_three_gates(raw_cards, t_mid, t_end, sync_to)
        elif tpl == "scale_compare":
            self._run_scale_compare(raw_cards, t_mid, t_end, sync_to)
        elif tpl == "split_contrast":
            self._run_split_contrast(raw_cards, t_mid, t_end, sync_to)
        else:
            self._run_cycle_flow(raw_cards, t_mid, t_end, sync_to)

    def _run_wave_filter(self, cards, t_mid, t_end, sync_to):
        ax = Axes(
            x_range=[0, 6.28, 1.57], y_range=[-2.2, 2.2, 1],
            x_length=7.4, y_length=3.6,
            axis_config={"color": "#334155", "stroke_width": 2.5},
        ).move_to([0, 0.45, 0])
        noisy = ax.plot(lambda x: 0.9 * math.sin(2 * x) + 0.55 * math.sin(9 * x) + 0.35 * math.cos(15 * x), color=CORAL, stroke_width=4.5)
        clean = ax.plot(lambda x: 1.35 * math.sin(2 * x), color=EMERALD, stroke_width=6.0)
        lbl_a = Text(_wrap(cards[0].get("label", "Ruido y sesgo"), 26, 1), font="Noto Sans", font_size=26, color=CORAL, weight=BOLD).move_to([0, -1.95, 0])
        self.play(Create(ax), Create(noisy), FadeIn(lbl_a), run_time=1.15)
        sync_to(t_mid)

        gate_line = DashedLine([0, 2.25, 0], [0, -1.35, 0], color=GOLD, stroke_width=4)
        lbl_b = Text(_wrap(cards[1].get("label", "Filtro de evidencia"), 26, 2), font="Noto Sans", font_size=30, color=EMERALD, weight=BOLD).move_to([0, -2.05, 0])
        pill = VGroup(
            RoundedRectangle(width=6.8, height=1.25, corner_radius=0.26, color=GOLD, fill_color="#241c05", fill_opacity=0.94, stroke_width=4.5),
            Text(_wrap(cards[2].get("label", "Claridad verificable"), 28, 2), font="Noto Sans", font_size=26, color=GOLD, weight=BOLD),
        ).move_to([0, -3.55, 0])
        self.play(Create(gate_line), Transform(noisy, clean), ReplacementTransform(lbl_a, lbl_b), run_time=1.10)
        self.play(FadeIn(pill, shift=UP * 0.25), run_time=0.65)
        sync_to(t_end)

    def _run_three_gates(self, cards, t_mid, t_end, sync_to):
        cols = [CYAN, VIOLET, GOLD]
        fills = ["#081f33", "#1e1338", "#2a2006"]
        ys = [1.55, -0.45, -2.45]
        gates = VGroup()
        checks = VGroup()
        for idx, (c, col, fl, y) in enumerate(zip(cards[:3], cols, fills, ys), start=1):
            box = RoundedRectangle(width=7.3, height=1.55, corner_radius=0.24, color=col, fill_color=fl, fill_opacity=0.95, stroke_width=4.5)
            num = Text(f"0{idx}", font="Noto Sans", font_size=36, color=col, weight=BOLD).move_to([-2.85, 0, 0])
            k_t = Text(str(c.get("kicker", f"PASO {idx}")).upper()[:24], font="Noto Sans", font_size=20, color=col, weight=BOLD).move_to([0.35, 0.34, 0])
            l_t = Text(_wrap(c.get("label", ""), 24, 2), font="Noto Sans", font_size=26, color=WHITE, weight=BOLD, line_spacing=1.08).move_to([0.35, -0.18, 0])
            g = VGroup(box, num, k_t, l_t).move_to([0, y, 0])
            gates.add(g)
            chk = Text("✓", font="Noto Sans", font_size=38, color=EMERALD, weight=BOLD).move_to([3.05, y, 0])
            checks.add(chk)

        beam = Dot(radius=0.18, color=GOLD).move_to([0, 2.55, 0])
        self.play(FadeIn(beam, scale=0.5), run_time=0.30)
        for idx in range(3):
            self.play(FadeIn(gates[idx], shift=RIGHT * 0.35), beam.animate.move_to([0, ys[idx], 0]), run_time=0.72)
            self.play(FadeIn(checks[idx], scale=1.4), run_time=0.28)
            if idx == 1:
                sync_to(t_mid)
        self.play(beam.animate.move_to([0, -3.65, 0]).scale(1.5).set_color(EMERALD), run_time=0.55)
        sync_to(t_end)

    def _run_scale_compare(self, cards, t_mid, t_end, sync_to):
        bars_spec = [
            (cards[0].get("label", "Nivel base"), 0.28, SLATE, -1.8),
            (cards[1].get("label", "Nivel STEM"), 0.68, CYAN, 0.0),
            (cards[2].get("label", "Impacto real"), 0.96, GOLD, 1.8),
        ]
        base_y = -2.35
        base_line = Line([-3.6, base_y, 0], [3.6, base_y, 0], color=SLATE, stroke_width=3)
        self.play(Create(base_line), run_time=0.45)

        bars = VGroup()
        for idx, (lbl, h_frac, col, x_pos) in enumerate(bars_spec):
            h = 4.4 * h_frac
            rect = RoundedRectangle(width=1.45, height=h, corner_radius=0.18, color=col, fill_color=col, fill_opacity=0.85, stroke_width=3)
            rect.move_to([x_pos, base_y + h / 2.0 + 0.04, 0])
            pct = Text(f"{int(h_frac * 100)}%", font="Noto Sans", font_size=28, color=col, weight=BOLD).next_to(rect, UP, buff=0.18)
            cap = Text(_wrap(lbl, 11, 2), font="Noto Sans", font_size=20, color=WHITE, weight=BOLD, line_spacing=1.05).move_to([x_pos, base_y - 0.58, 0])
            grp = VGroup(rect, pct, cap)
            bars.add(grp)
            self.play(GrowFromEdge(rect, DOWN), FadeIn(pct), FadeIn(cap), run_time=0.75)
            if idx == 1:
                sync_to(t_mid)

        arrow = CurvedArrow([-1.8, 0.2, 0], [1.8, 2.3, 0], color=EMERALD, stroke_width=5, angle=-0.35)
        self.play(Create(arrow), run_time=0.70)
        sync_to(t_end)

    def _run_split_contrast(self, cards, t_mid, t_end, sync_to):
        top_box = RoundedRectangle(width=7.3, height=2.45, corner_radius=0.28, color=CORAL, fill_color="#300e19", fill_opacity=0.94, stroke_width=5).move_to([0, 1.05, 0])
        top_tag = Text(f"✕  {str(cards[0].get('kicker', 'MITO')).upper()[:22]}", font="Noto Sans", font_size=24, color=CORAL, weight=BOLD).move_to([0, 1.72, 0])
        top_txt = Text(_wrap(cards[0].get("label", "Suposición"), 24, 2), font="Noto Sans", font_size=31, color=WHITE, weight=BOLD, line_spacing=1.12).move_to([0, 0.72, 0])
        g_top = VGroup(top_box, top_tag, top_txt)

        self.play(FadeIn(g_top, shift=DOWN * 0.25), run_time=0.80)
        sync_to(t_mid)

        arr = Arrow([0, -0.25, 0], [0, -0.95, 0], color=GOLD, stroke_width=6, buff=0.05)
        bot_box = RoundedRectangle(width=7.3, height=2.65, corner_radius=0.28, color=EMERALD, fill_color="#062d22", fill_opacity=0.96, stroke_width=5.5).move_to([0, -2.35, 0])
        bot_tag = Text(f"✓  {str(cards[1].get('kicker', 'REALIDAD STEM')).upper()[:22]}", font="Noto Sans", font_size=25, color=EMERALD, weight=BOLD).move_to([0, -1.55, 0])
        bot_txt = Text(_wrap(cards[1].get("label", "Evidencia real"), 24, 2), font="Noto Sans", font_size=32, color=WHITE, weight=BOLD, line_spacing=1.12).move_to([0, -2.55, 0])
        g_bot = VGroup(bot_box, bot_tag, bot_txt)

        self.play(g_top.animate.set_opacity(0.45), GrowArrow(arr), FadeIn(g_bot, scale=0.90), run_time=0.95)
        self.play(Indicate(bot_box, color=GOLD, scale_factor=1.03), run_time=0.65)
        sync_to(t_end)

    def _run_cycle_flow(self, cards, t_mid, t_end, sync_to):
        rad = 2.35
        center = [0, -0.45, 0]
        angles = [math.pi / 2, -math.pi / 6, -5 * math.pi / 6]
        cols = [CYAN, GOLD, EMERALD]
        fills = ["#081f33", "#2b2106", "#062e23"]
        nodes = VGroup()
        pts = []
        for idx, (c, ang, col, fl) in enumerate(zip(cards[:3], angles, cols, fills)):
            px = center[0] + math.cos(ang) * rad
            py = center[1] + math.sin(ang) * rad
            pts.append([px, py, 0])
            circ = RoundedRectangle(width=3.25, height=1.55, corner_radius=0.28, color=col, fill_color=fl, fill_opacity=0.96, stroke_width=4.5).move_to([px, py, 0])
            tk = Text(str(c.get("kicker", f"0{idx + 1}")).upper()[:16], font="Noto Sans", font_size=19, color=col, weight=BOLD).move_to([px, py + 0.34, 0])
            tl = Text(_wrap(c.get("label", ""), 16, 2), font="Noto Sans", font_size=22, color=WHITE, weight=BOLD, line_spacing=1.06).move_to([px, py - 0.20, 0])
            nodes.add(VGroup(circ, tk, tl))

        ring = Circle(radius=rad * 0.72, color=CYAN, stroke_width=3.5, stroke_opacity=0.55).move_to(center)
        hub = Text("STEM", font="Noto Sans", font_size=34, color=GOLD, weight=BOLD).move_to(center)
        self.play(Create(ring), Write(hub), run_time=0.65)
        for idx in range(3):
            self.play(FadeIn(nodes[idx], scale=0.85), run_time=0.62)
            if idx == 1:
                sync_to(t_mid)

        orb = Dot(radius=0.14, color=GOLD).move_to(ring.point_at_angle(0))
        self.play(FadeIn(orb), MoveAlongPath(orb, ring), run_time=1.8, rate_func=smooth)
        sync_to(t_end)
