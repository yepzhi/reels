# ESTILO.md — Guía Oficial VFX / 3D Cinema / Heavy SFX (JóvenesSTEM®)

> **Estándar maestro definitivo (`gold_standard_v2`):** ver [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md) — **Acto 1 (`0 → 13–15 s`): animación 3D REAL minimalista y limpia (sin subtítulos) → Acto 2: cartas editoriales oscuras en HyperFrames**, bajo **una sola capa continua de HUD (`MÓDULO {id} · {Título oficial}`), barra de progreso y subtítulos uniformes de `0.00 s` al final**.
>
> **Guías por módulo:** [CAP 0 (`0.1`–`0.10`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md) · [CAP 1 (`1.1`–`1.41`)](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md) · [Índice JSON](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)

## Objetivo
Estándar técnico y creativo unificado para **Reels (`1080×1920 @ 30 fps`, 45–60 s)** y **YouTube (`1920×1080 @ 30 fps`, clase completa)** con apertura cinematográfica 3D limpia y cuerpo editorial oscuro legible.

---

## 1. Arquitectura Oficial en 2 Actos (Reels y YouTube)

1. **Acto 1 (`0.00 s → 12–15 s`): Blender 5.0.1 (`BLENDER_EEVEE`) — 3D REAL Minimalista y Limpio**
   - **Hardware:** Mini PC `yzai-local` (AMD Ryzen AI 9 HX 370 · Radeon 890M).
   - **Reels:** `1080×1920`, `30 fps`, H.264 `yuv420p` → `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4`.
   - **YouTube:** `1920×1080` nativo 16:9, `30 fps` → `engine/assets/intros/{id}_youtube_intro3d_clean.mp4` ([yt_intro3d_generic.py](file:///Users/yepz/yepzDev/reels/engine/scenes/yt_intro3d_generic.py)).
   - **Encuadre:** **1 a 2 objetos protagonistas por plano**, cámara Bezier Ease In-Out (*Dolly In / Tilt / Orbit*), *Depth of Field* sutil, atmósfera oscura/nocturna/espacial o pedestal obsidiana.
   - **Prohibido:** imágenes estáticas sustituyendo el 3D, escenas abarrotadas (`hero_04_instruments.png`), piso/escritorio de madera, z-fighting y **subtítulos ASS quemados en el render 3D**.

2. **Acto 2 (`12–15 s → cierre`): Cartas Editoriales Oscuras**
   - **Reels:** HyperFrames `gold_standard_v2` (`CINEMA_MOODS`, tarjetas *dark-glass*, kickers temáticos **sin números engañosos**, mascotas *edge-peek* `v4-bot`/`v4-profe`, CTA oscuro oficial).
   - **YouTube:** `yt_studio_v9_gold` (`CONCEPTO CLAVE` sin números engañosos en panel izq. + storyboards SVG en panel der. + 2 mascotas exteriores).

---

## 2. Tipografía, HUD y Subtítulos Uniformes (`0.00 s → fin`)
- **Reels (`1080×1920`):**
  - Barra superior `9 px` (`#facc15 → #38bdf8`), HUD `MÓDULO {id} · {Título oficial corto}` + anillo segundero animado (`dur → 0 s`).
  - Subtítulos uniformes **`42–52 px`** (`intro_hud.mov` transparente sobre 3D + mismo CSS en cartas): `3–4` palabras (`max_chars: 26`), blanco bold + pill amarillo `#facc15` (`#070b14` ink), `bottom: 245px`.
- **YouTube (`1920×1080`):**
  - Pill superior continuo `MÓDULO {id} · {Título oficial corto}` + barra de progreso `#facc15`.
  - Subtítulos uniformes **`54 px`**: blanco bold con contorno nítido y palabra activa amarilla `#facc15`, idénticos sobre intro 3D y sobre cartas (`MarginV: 148`).
- **Sincronización:** Edge TTS `es-MX-DaliaNeural` con VTT exacto como reloj maestro.

---

## 3. Estándar **Heavy Cinema SFX** (Reels, `48 kHz` Estéreo)
Sintetizados localmente en `engine/sfx/` por [sfx_engine.py](file:///Users/yepz/yepzDev/reels/engine/sfx_engine.py):
- **Voz broadcast:** `highpass=80 Hz` + `acompressor` (`-18 dB`, `3:1`) + `alimiter`.
- **Música ambient STEM:** loop 32 s (`Dm7 → Fmaj7 → Cmaj9 → Am7`) con *sidechain ducking*.
- **Salida de audio:** AAC-LC **48 kHz estéreo, 192 kbps**, `+faststart`.

---

## 4. Reglas Inmutables
- Nunca alterar ni re-renderizar videos ya lanzados (`0.1_*`, `0.2_*`, `0.3_*`).
- Respetar el orden secuencial de publicación.
- Nunca pronunciar `yepzhi.com` en el audio (solo crédito visual).
- Nunca usar madera, imágenes abarrotadas ni subtítulos desiguales entre actos.
