# ESTILO.md — Guía Oficial Definitiva (`gold_standard_v4_final` · 60 FPS Permanente)

> **Estándar maestro completo:** [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md)
>
> **Guías por módulo:** [CAP 0 (`0.1`–`0.10`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md) · [CAP 1 (`1.1`–`1.41`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md) · [Índice JSON](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)

## Reglas Bloqueadas (`60 FPS` siempre)
- **Acto 1 · Intro 3D fotorrealista fiel al guion (`0 → 15–18 s`):**
  - Cada sustantivo clave del audio aparece como objeto 3D real y detallado (cero primitivas o props sin sentido).
  - **Blender 5.0.1 PBR:** `1080×1920` nativo (`--res-scale 100`), `24 samples`, EEVEE Next Raytracing + `AgX - Punchy` + Motion Blur + volumétricos (*god-rays* / nubes 3D) + `Ocean Modifier` res 16 con espuma.
  - **Alternativa rápida Three.js/GLSL:** 6 skills (`MengTo/Skills` + `threejs-volumetric-clouds`) para océano Gerstner, cielos, rayos y nubes *raymarched*.
  - Conservar `base_*.mp4` para iterar subtítulos/márgenes en ~2 min con `--reuse-base`.
- **Reels (`1080×1920 @ 60 fps`):**
  - Márgenes seguros reforzados (**−10 % extra** arriba y abajo): `hud-top: 252px`, `captions: bottom 340px (height 190px)`, `footer: 248px`, `scrim-t: 390px`, `scrim-b: 580px`, `yt-scene: 310px 62px 460px`, `cta-scene: 310px 46px 430px`.
  - Header superior prominente: **`MÓDULO {id} · {Título oficial corto}`** (`27 px`, borde dorado `#facc15`).
  - Subtítulos uniformes **+30 % más grandes**: **`68 / 60 / 54 px`** (`line-height: 1.16`) con pill `#facc15` de `0.00 s` al final.
  - Tarjeta YouTube 2.5D con **`youtube.com/@jovenesstem`**.
  - Cierre CTA **3D colorido** con captura real de `jovenesstem.com`, click en `¡Comienza gratis hoy! →`, foto circular de Alberto y **`BASADO EN [Bluebook · Alberto Yépiz]`** + **`ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`**.
- **YouTube (`1920×1080 @ 60 fps`):**
  - **Acto 1 (`0 → 12–18 s`):** Intro **3D fotorrealista 16:9** fiel al guion (`Blender 5.0.1 PBR 1920×1080 @ 24 spp` o `Three.js+GLSL 60 fps`, auto-detectada vía `--intro3d-video`, `engine/assets/intros/<id>_youtube_intro3d*.mp4` o `engine/scenes/yt_<id>_intro3d.py`, fallback Manim 16:9) + `yt_studio_v9_gold` + subtítulos fluidos **ASS `\kf` `76 px`** (`MarginV=175`, arriba del ecualizador; **`52 px`** en CTA) + **encuadre hablado automático de Industrias/Campo laboral y Preguntas de reflexión** + cierre 16:9 con click 3D colorido, foto circular y 4 estándares.
- **Prohibiciones:** cero props desconectados del audio, cero imágenes saturadas, cero subtítulos pequeños o pegados a la orilla, cero cierre viejo sin sitio real, nunca pronunciar `yepzhi.com` en audio, nunca tocar `0.1_*`–`0.3_*`.
