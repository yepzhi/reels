# REELS_GOLD_STANDARD.md — Estándar Maestro Definitivo `gold_standard_v4_final` (JóvenesSTEM®)

Especificación final **bloqueada a `60 FPS` permanentes** para **TODOS los Reels (`1080×1920 @ 60 fps`)** y **videos de YouTube (`1920×1080 @ 60 fps`)**.

> **Principio rector (`gold_standard_v4_final`):**
> - **Acto 1 · Intro 3D fotorrealista fiel al guion (`0 → 15–18 s`):** cada sustantivo importante de la voz debe aparecer como **objeto 3D real, reconocible y de alto poligonaje** — prohibido reciclar primitivas, aros o props decorativos que no expliquen lo que se dice.
>   - **Motor principal (Blender 5.0.1 PBR):** resolución nativa **`1080×1920` (`--res-scale 100`)**, **`24 samples`**, EEVEE Next Raytracing + `AgX - Punchy` + **Motion Blur** + iluminación volumétrica (*god-rays* / nubes 3D reales) + `Ocean Modifier` res 16 con espuma + `Subdivision`/`Bevel` + texturas PBR 2K + **interpolación óptica real 30→60 fps (`minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`)** en Reels y YouTube.
>   - **Motor alternativo / complemento rápido (Three.js + GLSL a 60 fps):** 6 skills instaladas (`MengTo/Skills` + `threejs-volumetric-clouds`) para agua Gerstner ultrarrealista, cielos, rayos de sol y nubes *raymarched* a ~10–15 ms/frame.
>   - **Caché de iteración rápida (`--reuse-base`):** conservar `base_*.mp4` al terminar para re-renderizar subtítulos, HUD o márgenes en **~2 min** sin repetir el 3D.
> - **Acto 2 · Cuerpo explicativo (`t_intro → t_yt`):** **100% Manim v0.22.1 (3Blue1Brown)** a `60 fps` nativos (o cartas oscuras editoriales cuando el guion sea breve).
> - **TODOS** los videos comparten exactamente el mismo **HUD prominente**, **márgenes seguros reforzados (−25% acumulado / −10% extra)**, **subtítulos +30% más grandes y elevados**, **tarjeta YouTube `youtube.com/@jovenesstem`** y **cierre 3D colorido con captura real de `jovenesstem.com`, foto circular de Alberto y los 4 estándares de alineación**.

### Guías gráficas por capítulo
- **CAP 0 (`0.1`–`0.10` · 10 módulos · 20 Reels + 10 YouTube):** [GUIA_GRAFICA_CAP0_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md)
- **CAP 1 (`1.1`–`1.41` · 41 módulos · 82 Reels + 41 YouTube):** [GUIA_GRAFICA_CAP1_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md)
- **Índice estructurado machine-readable:** [gold_guides_cap0_cap1.json](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)
- **Generador reproducible:** [build_gold_guides_cap0_cap1.py](file:///Users/yepz/yepzDev/reels/engine/build_gold_guides_cap0_cap1.py)

---

## 1. Reglas Visuales Inmutables (`gold_standard_v4_final`)

### Reels (`1080×1920 @ 60 fps` permanente)
- **Márgenes seguros reforzados (−10 % extra arriba y abajo respecto a v3, lejos de bordes e interfaz de IG/TikTok):**
  - `.scrim-t`: `height: 390px`
  - `.scrim-b`: `height: 580px`
  - `.hud-top`: `top: 252px`
  - `.captions-box`: `bottom: 340px; height: 190px;`
  - `.footer-brand`: `bottom: 248px`
  - `.yt-scene`: `padding: 310px 62px 460px`
  - `.cta-scene`: `padding: 310px 46px 430px`
- **Header superior prominente:** pill **`MÓDULO {id} · {Título oficial corto}`** (`27 px`, negrita, borde dorado `#facc15`, número en amarillo + título en blanco) + anillo segundero animado (`dur → 0 s`).
- **Subtítulos uniformes +30 % más grandes de `0.00 s` al final:** **`68 / 60 / 54 px`** (`line-height: 1.16`, máx. 4 palabras, blanco bold + pill amarillo `#facc15` con tinta `#070b14`), ubicados más arriba (`bottom: 340px`).
- **Tarjeta YouTube 2.5D (`CLASE COMPLETA`):** incluye **`youtube.com/@jovenesstem`** debajo de `Módulo completo en YouTube`.
- **Cierre CTA 3D oficial (obligatorio en TODOS los Reels):**
  - Ventana 2.5D real de `jovenesstem.com` (`engine/brand_assets/jovenesstem_hero.jpg`, viewport `420 px`) con aura iridiscente multicolor.
  - **Animación de click 3D táctil** (cursor SVG brillante directo al botón `¡Comienza gratis hoy! →` en `left: 252px; top: 397px`, hundimiento 3D + rebote elástico, 3 ondas expansivas multicolor, 12 chispas radiales, etiqueta **`¡GRATIS! ✨`** y SFX `pop` + `chime`).
  - **Foto circular de Alberto** (`engine/brand_assets/alberto_portrait.jpg`) con anillo degradado amarillo-cian-rosa.
  - **Estándares oficiales en 2 filas:**
    - **`BASADO EN`** → `Bluebook · Alberto Yépiz`
    - **`ALINEADO A`** → `NGSS` · `CSTA K-12` · `SEP CONOCER · EC0049` · `Open Badges 3.0 · W3C`
  - Crédito visual: `jovenesstem.com · creado por yepzhi.com` (**nunca** pronunciar `yepzhi.com` en audio).

### YouTube (`1920×1080 @ 60 fps` permanente · `gold_standard_v4_final`)
- **Acto 1 (`0 → 12–18 s` · 3D fotorrealista obligatorio):** animación **3D 16:9 fiel al guion** (`Blender 5.0.1 PBR 1920×1080 @ 24 spp` + Raytracing + Motion Blur + volumétricos + **interpolación óptica `minterpolate` 30→60 fps**, o `Three.js + GLSL 60 fps` con `MengTo/Skills` + `threejs-volumetric-clouds`). `render_youtube.py` la auto-detecta en este orden: `--intro3d-video <ruta.mp4>` → `engine/assets/intros/<id>_youtube_intro3d*.mp4` → `engine/scenes/yt_<id>_intro3d.py` → fallback [manim_youtube_generic.py](file:///Users/yepz/yepzDev/reels/engine/scenes/manim_youtube_generic.py).
- **Acto 2 (`t_intro → t_outro`):** `yt_studio_v9_gold` con `CONCEPTO CLAVE`, storyboards SVG y mascotas exteriores.
- **Encuadre hablado automático al cierre ([render_youtube.py](file:///Users/yepz/yepzDev/reels/engine/render_youtube.py)):**
  - **Industrias / Campo laboral:** antes de `Conexiones profesionales`, explica **dónde podrías trabajar** e industrias reales donde aplica el módulo.
  - **Preguntas de reflexión:** antes de `Preguntas de reflexión`, explica **para qué sirven** (criterio propio, conexión con problemas reales y preparación para el tutor de IA en `jovenesstem.com`).
- **Subtítulos fluidos 60 fps (karaoke nativo ASS `\kf`):**
  - Cuerpo (`MarginV=175`, arriba del ecualizador): **`76 px`** con barrido suave blanco → `#facc15` + `\move` + `\fad(85,65)` (cero saltos horizontales).
  - Cierre 3D (`MarginV=30`): **`52 px`**.
- **Acto 3 (`t_outro → fin`):** Cierre 16:9 con click 3D colorido ([youtube_cta_3d_builder.py](file:///Users/yepz/yepzDev/reels/engine/youtube_cta_3d_builder.py)) + `youtube.com/@jovenesstem` + foto circular de Alberto + `BASADO EN` / `ALINEADO A` (4 estándares).

---

## 2. Arsenal Creativo (Blender 5.0.1 + 7 Herramientas + 6 Skills Three.js/GLSL)
1. **Blender 5.0.1 + EEVEE Next Raytracing** — Intro **Super-3D fotorrealista** nativa `1080×1920 @ 24 spp` + Motion Blur + volumétricos (*god-rays*, nubes 3D) + `Ocean Modifier` res 16 con espuma + PBR 2K (referencia aprobada: `0.6_reel1` salón + pizarrón + lab → costa con nubes, turbinas y paneles solares).
2. **Manim Community v0.22.1** (`~/reels/.venv_motion`) — Explicadores vectoriales estilo **3Blue1Brown** a `60 fps` nativos (cuerpo principal e intros 16:9 de YouTube).
3. **6 Skills Three.js / GLSL (`~/.gemini/config/skills/`)** — Alternativa ultrarrápida (~10–15 ms/frame en Chromium/HyperFrames) para entornos naturales: `3d-ultra-realistic-water`, `3d-harbour-water`, `3d-underwater-god-rays`, `3d-sky-background`, `3d-sky-rays` (`MengTo/Skills`) y `threejs-volumetric-clouds`.
4. **Video Shotcraft** (`engine/tools/video-shotcraft`) — Tarjeta YouTube 2.5D y showcase real de `jovenesstem.com`.
5. **Lemo-Opuscar** (`engine/tools/lemo-opuscar`) — Estilos cinematográficos en Canvas/WebGL (`lidar-survey`, `blueprint`, `watercolor`, `dark-documentary`).
6. **Rapier 3D** (`engine/tools/rapier_lab`) — Física rígida real determinística.
7. **PixelFX v0.3.1** (`engine/tools/pixelfx`) — 244 FX 16-bit en spritesheets PNG (especiales retro/programación).
8. **Librosa 1.0.1** ([librosa_beats.py](file:///Users/yepz/yepzDev/reels/engine/librosa_beats.py)) — Beats/cadencia en todos los Reels.

---

## 3. Flujo de Producción Bloqueado + Enfoque Humano (`gold_standard_v4_final`)
**Único flujo oficial de producción** (confirmado tras pruebas comparativas — no sustituir por reels 2D puros):
- **Acto 1 · Pro 3D fotorrealista** (`Blender 5.0.1 PBR`, `1080×1920 @ 24 spp`, Motion Blur, volumétricos, `Ocean Modifier` res 16, **interpolación óptica `minterpolate` 30→60 fps**).
- **Acto 2 · Explicador vectorial STEM** (`Manim Community v0.22.1` Estilo 3Blue1Brown @ `60 fps` nativos).
- **Acto 3 / Capa global · HyperFrames** (`HUD MÓDULO`, subtítulos `+30%` `68/60/54 px` @ `bottom: 340px`, márgenes `-10%`, YouTube 2.5D `youtube.com/@jovenesstem`, CTA click 3D colorido, foto circular y 4 estándares).

Toques humanos integrados en ese mismo stack:
1. **Escenas humanas en 3D:** incluir personajes/manos/escritorios/cuartos reales (MPFB / MakeHuman en Blender 5.0.1) cuando aplique a la historia.
2. **Guion y voz conversacionales (`+3%` por defecto):** de tú a tú conservando términos técnicos clave precisos, ritmo natural **`--rate=+3%`** y soporte para **`--voice-audio <tu_audio.mp3>`**.
3. **Presencia real de Alberto en cámara (opcional):** soporte para **`--founder-clip <tu_clip.mp4>`** al inicio o cierre.
4. **Look cálido y cercano:** iluminación cálida natural (lámpara, ventana, atardecer) sobre atmósfera oscura cinematográfica, evitando exceso de neón frío sci-fi.

---

## 4. Reglas de Prohibición
- Cero primitivas o props desconectados de lo que dice el audio.
- Cero imágenes estáticas saturadas de objetos.
- Cero subtítulos pequeños o pegados a las orillas superior/inferior.
- Cero cierres viejos con solo ícono de diploma (siempre el cierre **3D colorido con `jovenesstem.com` real + foto circular + 4 estándares**).
- Nunca pronunciar `yepzhi.com` en el audio.
- Nunca alterar ni borrar el histórico lanzado (`0.1_*`–`0.3_*`).


---

## Actualización Gold v4.2 — 8 Arquetipos 3D Cinematográficos + VTT Pivot Sync + YouTube Extrapolado

Reglas permanentes aplicadas tanto a **Reels (9:16)** como a **YouTube (16:9)**:
1. **Motor 3D Cinematográfico Universal (`engine/scenes/cinema_archetypes_3d.py`):**
   - Cero props solitarios en fondo negro vacío. Todo reel y todo video de YouTube sin escena dedicada renderiza uno de los **8 Arquetipos Cinematográficos PBR** (`01_data_ai_corridor`, `02_deep_cosmos`, `03_quantum_atom_lab`, `04_warm_study_desk`, `05_prototype_vault`, `06_global_network`, `07_ocean_earth_epic`, `08_bio_nanolab`) con **texturas holográficas 2K dinámicas** generadas desde el título/guion real y diferenciación automática entre Reel 1 y Reel 2.
2. **Sincronía al VTT (`pivot_u`):**
   - `render_reel_gold_v4.py` y `render_youtube.py` detectan el segundo exacto de la palabra pivote narrativa en el VTT y pasan `pivot_u` a Blender para que el giro de luz/cámara/revelación ocurra exactamente cuando lo dice la voz.
3. **5 Plantillas Visuales Manim 3Blue1Brown (`manim_reel_generic.py` y `manim_youtube_generic.py`):**
   - `wave_filter`, `three_gates`, `scale_compare`, `cycle_flow`, `split_contrast` @ 60 fps nativos.
4. **Caché TTS/VTT con auto-invalidación SHA-256:**
   - Editar un guion en `yepzhi.com/reels` invalida automáticamente `.mp3`/`.vtt`/`_beats.json` y regenera voz + subtítulos exactos.
5. **Preview 3D rápido (3 cuadros en ~12 s) y `--founder-clip`:**
   - Endpoint `POST /api/preview-3d` en Mini PC + botón en `yepzhi.com/reels` para validar el Acto 1 3D antes de lanzar renders de 45 min, y soporte real de burbuja PiP circular de Alberto (`--founder-clip`) tanto en Reels como en YouTube.
