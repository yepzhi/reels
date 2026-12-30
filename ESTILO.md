# ESTILO.md — Guía Oficial VFX / 3D Cinema / Heavy SFX (JóvenesSTEM®)

> **Modelo de producción vigente (`gold_standard_v2`):** ver [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md) — **Acto 1 (`0 → 13–15 s`): animación 3D REAL minimalista y limpia (sin subtítulos) → Acto 2: cartas editoriales oscuras en HyperFrames**, bajo **una sola capa continua de HUD (`MÓDULO {id} · {Título oficial}`), segundero circular y subtítulos uniformes (`42–52 px`) de `0.00 s` al final**.

## Objetivo
Estándar técnico y creativo para producir Reels educativos STEM (**45–60 s**, vertical `1080×1920`, `30 fps`) con apertura cinematográfica 3D limpia y cuerpo editorial claro, **sin aspecto de plantilla plana ni escenas abarrotadas**.

---

## 1. Arquitectura Oficial en 2 Actos (Flujo Unificado)

1. **Acto 1 (`0.00 s → 13–15 s`): Blender 5.0.1 (`BLENDER_EEVEE`) — 3D REAL Minimalista y Limpio**
   - **Hardware objetivo:** Mini PC `yzai-local` (AMD Ryzen AI 9 HX 370 · 24 hilos CPU · Radeon 890M).
   - **Resolución / FPS:** `1080×1920` (9:16), `30 fps`, H.264 `yuv420p`, *raytracing*, `AgX - Punchy`, librerías **CC0 Poly Haven** cacheadas en `engine/assets/`.
   - **Regla de encuadre:** **1 a 2 objetos protagonistas por plano** (un solo foco visual), cámara suave (*Dolly In / Tilt / Orbit*, Bezier Ease In-Out, *Depth of Field*), atmósfera oscura/nocturna/futurista.
   - **Prohibiciones:** cero imágenes estáticas sustituyendo el 3D, cero escenas saturadas de objetos (`hero_04_instruments.png`), cero piso/escritorio de madera, cero geometría coplanar/z-fighting y **cero subtítulos ASS quemados en el render 3D**.
   - **Salida:** `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4` (solo video, limpio).

2. **Acto 2 (`13–15 s → cierre`): HyperFrames (`gold_standard_v2`) — Cartas Editoriales Oscuras**
   - Gradientes oscuros rotativos (`CINEMA_MOODS`), tarjetas *dark-glass* con ilustraciones SVG propias y **kickers temáticos sin numeración engañosa** (números `01–04` solo para pasos secuenciales reales).
   - Mascotas `v4-bot` y `v4-profe` con coreografía *edge-peek* sobre la zona de subtítulos.
   - Tarjeta YouTube (`CLASE COMPLETA`) y cierre CTA oscuro oficial de producción.

---

## 2. Tipografía, HUD y Subtítulos Uniformes (`0.00 s → fin`)
- **Capa única continua en HyperFrames** (idéntica sobre el 3D del Acto 1 y sobre las cartas del Acto 2):
  - **Barra superior:** `9 px`, gradiente `#facc15 → #38bdf8`.
  - **HUD superior (`top: 185px`):** pill dorado **`MÓDULO {id} · {Título oficial corto}`** (desde `public/jsweb_catalog.json`) + anillo segundero (`dur → 0 s`).
  - **Subtítulos cinéticos uniformes (50% más pequeños que `78–104 px`):**
    - **Tamaño exacto:** **`42–52 px`** (`52 px` ≤ 12 chars · `46 px` 13–22 chars · `42 px` > 22 chars).
    - **Estilo único:** bloques de `3–4` palabras (`max_chars: 26`), blanco bold (`#ffffff`) con sombra nítida y palabra activa dentro de pill amarillo `#facc15` con texto `#070b14` (`border-radius: 12px`, `padding: 2px 10px`).
    - **Zona segura:** `bottom: 245px` (libre de la UI de Reels/TikTok).
    - **Prohibido mezclar subtítulos ASS distintos en el Acto 1.**
  - **Cierre CTA:** `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `@jovenesstem`, badges `Bluebook · Alberto Yépiz · NGSS · CSTA · SEP CONOCER` y pie `jovenesstem.com · creado por yepzhi.com`.
- **Sincronización exacta:** Edge TTS `es-MX-DaliaNeural` (`+0%`) con `--write-subtitles` (VTT exacto como reloj maestro).

---

## 3. Estándar **Heavy Cinema SFX** (48 kHz Estéreo)
Sintetizados localmente en `engine/sfx/` por [sfx_engine.py](file:///Users/yepz/yepzDev/reels/engine/sfx_engine.py) (cero licencias externas):
- **Cadena broadcast de voz:** `highpass=80 Hz` + `acompressor` (`-18 dB`, `3:1`) + `alimiter`.
- **Cama musical ambient STEM:** loop 32 s (`Dm7 → Fmaj7 → Cmaj9 → Am7`) a `volume=0.105` con *sidechain ducking* (`threshold=0.025`, `ratio=4.5`) controlado por la voz de Dalia.
- **10 Efectos sincronizados:** `boom` (sub-drop de tráiler en Hook/CTA), `impact`, `whoosh`, `laser` (barrido sci-fi en transiciones), `sparkle` (arpegio cristalino), `pop`, `tick`, `riser`, `chime`.
- **Salida de audio:** AAC-LC **48 kHz estéreo, 192 kbps**.

---

## 4. Reglas Inmutables
- Nunca alterar ni re-renderizar videos ya lanzados (`0.1_*`, `0.2_*`, `0.3_*`) salvo instrucción explícita.
- Respetar el orden secuencial de publicación (`0.4_reel1 → 0.4_reel2 → ...`).
- Nunca pronunciar `yepzhi.com` en el audio (solo crédito visual).
- Nunca usar imágenes abarrotadas de objetos, piso/escritorio de madera ni subtítulos desiguales entre actos.
