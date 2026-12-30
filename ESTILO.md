# ESTILO.md — Guía Oficial Multi-Motor (`gold_standard_v3` · 7 Herramientas)

> **Estándar maestro completo:** [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md)
>
> **Guías por módulo:** [CAP 0 (`0.1`–`0.10`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md) · [CAP 1 (`1.1`–`1.41`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md) · [Índice JSON](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)

## Arsenal Oficial (7 herramientas open-source en `yzai-local`)
1. **Manim v0.22.1** (`~/reels/.venv_motion`) — ecuaciones, vectores, diagramas y demostraciones estilo 3Blue1Brown.
2. **Lemo-Opuscar** (`engine/tools/lemo-opuscar`) — 99 estilos cinematográficos en Canvas/WebGL (`lidar-survey`, `blueprint`, `watercolor`, `dark-documentary`, `oscilloscope-math`, `ink-wash`).
3. **Blender 5.0.1 + MCP for Blender** (`engine/tools/mcp-for-blender`) — 3D PBR minimalista (1–2 objetos por plano, sin madera, sin texto quemado).
4. **Video Shotcraft** (`engine/tools/video-shotcraft`) — planos 2.5D con perspectiva y showcase real de UI (`jovenesstem.com`).
5. **React Three Rapier / Rapier3D** (`engine/tools/rapier_lab`) — física rígida real determinística (gravedad, colisiones, balanzas, órbitas).
6. **PixelFX v0.3.1** (`engine/tools/pixelfx`) — 244 efectos procedurales 16-bit en spritesheets PNG (especiales retro/arcade/programación).
7. **Librosa 1.0.1** ([librosa_beats.py](file:///Users/yepz/yepzDev/reels/engine/librosa_beats.py)) — análisis de cadencia y beats musicales para sincronizar pulsos y micro-SFX en todos los Reels.

## Reglas Comunes e Inmutables
- **Reels (`1080×1920 @ 30 fps`):** HUD `MÓDULO {id} · {Título oficial corto}`, anillo segundero, **subtítulos uniformes `42–52 px` con pill `#facc15` de `0.00 s` al final**, AAC `48 kHz`, `+faststart`.
- **YouTube (`1920×1080 @ 30 fps`):** intro 3D real 16:9 limpia (`12–16 s`) → `xfade 0.45 s` → estudio oscuro `yt_studio_v9_gold` + **subtítulos uniformes `54 px` de `0.00 s` al final**.
- **Prohibiciones:** cero madera, cero imágenes saturadas de objetos, cero subtítulos desiguales entre actos, nunca pronunciar `yepzhi.com` en audio, nunca tocar `0.1_*`–`0.3_*`.
