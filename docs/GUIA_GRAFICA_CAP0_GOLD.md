# GUÍA GRÁFICA OFICIAL — CAPÍTULO 0: Mindset STEM & Fundamentos (`gold_standard_v4_final` · 60 FPS Permanente)

> **Estándar maestro obligatorio:** [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md)
> 
> **Acto 1 · Intro 3D fotorrealista fiel al guion (`0 → 15–18 s`):** cada sustantivo del audio aparece como objeto 3D real (`Blender 5.0.1` **`1080×1920` nativo @ `24 spp`**, Raytracing, Motion Blur, volumétricos/*god-rays*/nubes reales, `Ocean Modifier` res 16, **interpolación óptica `minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`**). Alternativa ultrarrápida: **6 skills Three.js/GLSL** (`MengTo/Skills` + `threejs-volumetric-clouds`). Conservar `base_*.mp4` para re-renderizar subtítulos/márgenes con `--reuse-base`.
> 
> - **Reels (`1080×1920 @ 60 fps`):** márgenes seguros reforzados (**−10 % extra** arriba y abajo: `hud-top: 252px`, `captions: bottom 340px / height 190px`, `footer: 248px`, `scrim-t: 390px`, `scrim-b: 580px`, `yt-scene: 310px 62px 460px`, `cta-scene: 310px 46px 430px`), header prominente `MÓDULO {id} · {Título oficial corto}` (`27 px`) + anillo segundero + **subtítulos +30 % más grandes (`68 / 60 / 54 px`) con pill `#facc15` de `0.00 s` al final.**
> - **Cierre obligatorio (Reels y YouTube):** tarjeta YouTube 2.5D con **`youtube.com/@jovenesstem`** + CTA con captura real de `jovenesstem.com`, **click 3D colorido** en `¡Comienza gratis hoy! →`, foto circular de Alberto, **`BASADO EN [Bluebook · Alberto Yépiz]`** y **`ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`**.
> - **YouTube (`1920×1080 @ 60 fps`):** **Acto 1 Intro 3D fotorrealista 16:9** fiel al guion (`Blender 5.0.1 PBR 1920×1080 @ 24 spp` + **`minterpolate` 30→60 fps** o `Three.js+GLSL 60 fps`, auto-detectado por `render_youtube.py` vía `--intro3d-video`, `engine/assets/intros/<id>_youtube_intro3d*.mp4` o `engine/scenes/yt_<id>_intro3d.py`, fallback Manim 16:9) → estudio oscuro `yt_studio_v9_gold` + **subtítulos fluidos ASS `\kf` `76 px` (`MarginV=175`, arriba del ecualizador; `52 px` en CTA)** + **encuadre hablado automático de Industrias/Campo laboral y Preguntas de reflexión** → cierre 16:9 con click 3D (`youtube_cta_3d_builder.py`).
> - **Regla de audio:** `yepzhi.com` **nunca** se pronuncia (solo crédito visual `creado por yepzhi.com`).

---

## Índice rápido

| Módulo | HUD Oficial | Motor Principal R1 / R2 | Estado |
|---|---|---|---|
| `0.1` | `MÓDULO 0.1 · ¿Por qué estudiar carreras STEM?` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | PUBLICADO_HISTORICO |
| `0.2` | `MÓDULO 0.2 · 101` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | PUBLICADO_HISTORICO |
| `0.3` | `MÓDULO 0.3 · World of Standards` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | PUBLICADO_HISTORICO |
| `0.4` | `MÓDULO 0.4 · El Método Científico` | Blender 5.0.1 Super-3D (mar + brújula) / Blender 5.0.1 Super-3D | GOLD_V2_COMPLETADO (Reels) · LISTO_YOUTUBE |
| `0.5` | `MÓDULO 0.5 · Ética en la Ciencia` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V4 |
| `0.6` | `MÓDULO 0.6 · Agente de Cambio STEM` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | GOLD_V4_FINAL_COMPLETADO |
| `0.7` | `MÓDULO 0.7 · Neosys Aeon` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V4 |
| `0.8` | `MÓDULO 0.8 · English STEM Literacy` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | PENDIENTE_GOLD_V4 |
| `0.9` | `MÓDULO 0.9 · The Patent World` | Video Shotcraft 2.5D UI / Blender 5.0.1 3D / Manim | PENDIENTE_GOLD_V4 |
| `0.10` | `MÓDULO 0.10 · Los 10 Mandamientos de la…` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V4 |

---

## Módulo `0.1` — ¿Por qué estudiar carreras STEM?
- **HUD:** `MÓDULO 0.1 · ¿Por qué estudiar carreras STEM?` · **Estado:** `PUBLICADO_HISTORICO`

### Reel `0.1_reel1` — *Nadie nace genio: el mito que frena tu innovación*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Bombilla/chispa dorada de alto detalle PBR flotando en escenario real 3D PBR con aro cian; Dolly In suave.
  - *Plano 2:* Modelo atómico limpio rotando lentamente mientras la cámara hace Orbit de 25° hacia niebla azul.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `MITO` Nadie nace genio → `REALIDAD` La curiosidad entrenada → `EN LA PRÁCTICA` Pensar como ingeniero → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.1_reel2` — *Los 3 sectores que definen si un país crea o compra*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Globo terráqueo oscuro de alto detalle PBR con 3 pulsos luminosos dorados; Tilt suave 35 mm.
  - *Plano 2:* Un solo micro-chip / engranaje metálico cepillado con rim cian; Dolly In controlado.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `CONTRASTE` Crear vs. comprar → `TRES SECTORES` 01 Ciencia · 02 Ingeniería · 03 Tecnología → `EN LA PRÁCTICA` Tu rol en el futuro → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.1_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Bombilla/chispa dorada de alto detalle PBR flotando en escenario real 3D PBR con aro cian; Dolly In suave.` → `Modelo atómico limpio rotando lentamente mientras la cámara hace Orbit de 25° hacia niebla azul.`; ref. assets `Prop_AtomModel` → `Prop_Globe`, acento `cyan`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.1_youtube_intro3d*.mp4` → `engine/scenes/yt_0_1_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.1.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Innovación · Modelo STEM · Trinomio Ciencia, Tecnología y Código · Clústers Tecnológicos de Vanguardia.

---

## Módulo `0.2` — 101: Estructura del Curso JóvenesSTEM — El Universo a tu Alcance
- **HUD:** `MÓDULO 0.2 · 101` · **Estado:** `PUBLICADO_HISTORICO`

### Reel `0.2_reel1` — *Por qué tu celular empieza en el Big Bang*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Esfera cósmica de alto detalle PBR en expansión suave sobre fondo estelar oscuro; Dolly Out lento.
  - *Plano 2:* Smartphone oscuro flotando con pantalla de silicio luminosa; Match Cut suave desde la estrella.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `IDEA CLAVE` Del Big Bang a tu bolsillo → `EL RECORRIDO` Átomo → Hardware → IA → `EN LA PRÁCTICA` Estructura del curso → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.2_reel2` — *El ingrediente oculto en tu bocina viene de una estrella*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Estrella/núcleo incandescente de alto detalle PBR en espacio negro con halo ámbar; Dolly In.
  - *Plano 2:* Altavoz de alto detalle PBR (Prop_Speaker) en entorno realista detallado mostrando un imán brillante.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `ORIGEN` Elementos forjados en estrellas → `APLICACIÓN` Neodimio en tu bocina → `CONEXIÓN STEM` Astrofísica cotidiana → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.2_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Esfera cósmica de alto detalle PBR en expansión suave sobre fondo estelar oscuro; Dolly Out lento.` → `Smartphone oscuro flotando con pantalla de silicio luminosa; Match Cut suave desde la estrella.`; ref. assets `PLANET_RING` → `Prop_Smartphone`, acento `gold`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.2_youtube_intro3d*.mp4` → `engine/scenes/yt_0_2_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.2.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Ciencia · Tecnología · Código · Estructura Curricular.

---

## Módulo `0.3` — World of Standards
- **HUD:** `MÓDULO 0.3 · World of Standards` · **Estado:** `PUBLICADO_HISTORICO`

### Reel `0.3_reel1` — *La regla invisible que evita que el mundo colapse*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Regla metálica de precisión (Prop_Ruler) suspendida sobre plano obsidiana con líneas guía cian.
  - *Plano 2:* Globo de alto detalle PBR con dos arcos de luz alineándose exactamente al centro; Rack Focus.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `IDEA CLAVE` Estándares invisibles → `CONTRASTE` Sin norma vs. con norma → `EN LA PRÁCTICA` Interoperabilidad global → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.3_reel2` — *Por qué un foco de otro continente siempre entra en tu casa*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Bombilla/rosca estándar flotando sola en luz cálida sobre fondo oscuro; giro lento 40°.
  - *Plano 2:* Dos mitades de conector geométrico encajando con precisión en entorno realista detallado.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `ESTÁNDAR GLOBAL` Rosca Edison E27/E26 → `POR QUÉ FUNCIONA` Tolerancias exactas → `EJEMPLO REAL` USB-C · Wi-Fi · ISO → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.3_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Regla metálica de precisión (Prop_Ruler) suspendida sobre plano obsidiana con líneas guía cian.` → `Globo de alto detalle PBR con dos arcos de luz alineándose exactamente al centro; Rack Focus.`; ref. assets `Prop_Ruler` → `Prop_Globe`, acento `gold`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.3_youtube_intro3d*.mp4` → `engine/scenes/yt_0_3_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.3.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Estándar técnico · Compatibilidad · Interoperabilidad · Control de calidad.

---

## Módulo `0.4` — El Método Científico: La Brújula de la Razón
- **HUD:** `MÓDULO 0.4 · El Método Científico` · **Estado:** `GOLD_V2_COMPLETADO (Reels) · LISTO_YOUTUBE`

### Reel `0.4_reel1` — *La brújula para navegar cuando no ves el horizonte*
- **Herramientas:** Principal: **`Blender 5.0.1 Super-3D (mar + brújula)`** · Apoyo: `HyperFrames dark-glass + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Océano 3D nocturno (Ocean Modifier) + luna NASA + silueta explorador y MiniBot; Dolly In + niebla volumétrica.
  - *Plano 2:* Mano con brújula náutica de latón (tapa con bisagra) → carta náutica con ruta roja dibujándose.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `EL PROCESO` 01 Observación · 02 Hipótesis · 03 Experimentación · 04 Validación → `CRITERIO` Parece vs. Se comprueba → `HERRAMIENTA REAL` Investigar con dirección → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.4_reel2` — *El método científico no empieza con matraces de laboratorio*
- **Herramientas:** Principal: **`Blender 5.0.1 Super-3D`** · Apoyo: `HyperFrames dark-glass + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Matraz Erlenmeyer único dentro de aro cian delgado retrocediendo suavemente hacia niebla azulada.
  - *Plano 2:* Planta sobre pedestal circular obsidiana + lupa de latón flotando limpia con partículas doradas.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `EL PROCESO` 01 Observación activa · 02 Hipótesis · 03 Experimentación · 04 Validación → `LEY CIENTÍFICA` Modelos precisos (F=m·a, v=d/t) → `EN LA PRÁCTICA` Decidir · Diseñar · Resolver → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.4_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Océano 3D nocturno (Ocean Modifier) + luna NASA + silueta explorador y MiniBot; Dolly In + niebla volumétrica.` → `Mano con brújula náutica de latón (tapa con bisagra) → carta náutica con ruta roja dibujándose.`; ref. assets `Prop_Compass` → `Prop_Compass`, acento `gold`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.4_youtube_intro3d*.mp4` → `engine/scenes/yt_0_4_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.4.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Observación · Hipótesis · Experimentación · Método científico.

---

## Módulo `0.5` — Ética en la Ciencia
- **HUD:** `MÓDULO 0.5 · Ética en la Ciencia` · **Estado:** `PENDIENTE_GOLD_V4`

### Reel `0.5_reel1` — *La misma fórmula que salva vidas puede destruirlas*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Matraz translúcido único en luz fría azul dividiendo su reflejo hacia tono ámbar cálido; Dolly In.
  - *Plano 2:* Balanza de alto detalle PBR metálica en equilibrio delicado en entorno realista detallado; Orbit suave 25°.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `NATURALEZA DUAL` Salvar vidas vs. destruir → `CRITERIO` Comités e integridad → `PRINCIPIO` Precaución ante riesgo grave → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.5_reel2` — *Cuando un algoritmo hereda prejuicios humanos*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Smartphone/pantalla de alto detalle PBR en fondo violeta-obsidiana proyectando un prisma limpio.
  - *Plano 2:* MiniBot AI frente a un aro dorado calibrándose suavemente; Rack Focus limpio.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `SESGO EN IA` Datos sesgados vs. auditoría → `INTEGRIDAD` Código transparente → `EN LA PRÁCTICA` Bioética y compliance → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.5_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Matraz translúcido único en luz fría azul dividiendo su reflejo hacia tono ámbar cálido; Dolly In.` → `Balanza de alto detalle PBR metálica en equilibrio delicado en entorno realista detallado; Orbit suave 25°.`; ref. assets `Prop_Erlenmeyer` → `Prop_MiniBot`, acento `violet`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.5_youtube_intro3d*.mp4` → `engine/scenes/yt_0_5_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.5.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Ética en la ciencia · Integridad científica · Principio de precaución · Bioética.

---

## Módulo `0.6` — Agente de Cambio STEM
- **HUD:** `MÓDULO 0.6 · Agente de Cambio STEM` · **Estado:** `GOLD_V4_FINAL_COMPLETADO`

### Reel `0.6_reel1` — *La ciencia no nació para quedarse en un pizarrón*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Salón de clases fotorrealista (Blender 5.0.1 1080×1920 @ 24 spp): muro de yeso PBR, ventana alta con god-rays volumétricos, pizarrón 2K con fórmulas de tiza y escritorio de laboratorio con matraz/tubos de vidrio y motas de polvo.
  - *Plano 2:* Exterior real al atardecer: nubes volumétricas 3D (twilight_clouds.hdr), océano Ocean Modifier res 16 con espuma, terreno costero, 3 aerogeneradores girando con Motion Blur y 6 paneles solares.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `AGENTE DE CAMBIO` Ciencia + Tecnología + Diseño → `HERRAMIENTAS` De fórmulas a soluciones reales → `HUELLA REAL` Impacto fuera del cuaderno → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.6_reel2` — *Con 18 años diseñó una barrera para limpiar el océano*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Océano abierto al atardecer (Blender 5.0.1 PBR 1080×1920 @ 24 spp): nubes volumétricas 3D + Ocean Modifier res 16 con espuma real y barrera flotante curva tipo The Ocean Cleanup (pontones amarillo-ámbar articulados con faldón oscuro y balizas).
  - *Plano 2:* Residuos plásticos flotando hacia el arco colector mientras la cámara hace Crane Up + Dolly Forward con Motion Blur e interpolación óptica a 60 fps reales.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `THE OCEAN CLEANUP` 18 años → millones de kilos retirados → `AGENTE DE CAMBIO` Agua · Basura · Calor · Energía → `DE IDEA A ESCALA` Prototipo → Fallar rápido → Datos → Escalar → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.6_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Salón de clases fotorrealista (Blender 5.0.1 1080×1920 @ 24 spp): muro de yeso PBR, ventana alta con god-rays volumétricos, pizarrón 2K con fórmulas de tiza y escritorio de laboratorio con matraz/tubos de vidrio y motas de polvo.` → `Exterior real al atardecer: nubes volumétricas 3D (twilight_clouds.hdr), océano Ocean Modifier res 16 con espuma, terreno costero, 3 aerogeneradores girando con Motion Blur y 6 paneles solares.`; ref. assets `Prop_Lighthouse` → `Prop_Globe`, acento `emerald`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.6_youtube_intro3d*.mp4` → `engine/scenes/yt_0_6_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.6.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Agente de cambio STEM · Resiliencia ante el fallo · Pensamiento sistémico · Emprendimiento social tecnológico.

---

## Módulo `0.7` — Neosys Aeon: Pensar con Evidencia
- **HUD:** `MÓDULO 0.7 · Neosys Aeon` · **Estado:** `PENDIENTE_GOLD_V4`

### Reel `0.7_reel1` — *Por qué tener más información puede nublar tu mente*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Niebla azulada espesa envolviendo una sola esfera de cristal; Dolly In lento.
  - *Plano 2:* Un haz de luz dorado atraviesa la niebla y despeja la esfera; transición limpia 0.24 s.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `PARADOJA` Más datos ≠ más claridad → `CRITERIO` Ruido vs. evidencia verificable → `HERRAMIENTA` Filtrar sesgos → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.7_reel2` — *Neosys Aeon: el marco abierto para pensar con evidencia*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Brújula de alto detalle PBR (Prop_Compass) calibrándose en escenario real 3D PBR con aro violeta.
  - *Plano 2:* Lupa limpia (Prop_Magnifier) enfocando un cristal translúcido en fondo oscuro.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `NEOSYS AEON` Marco abierto de evidencia → `EL PROCESO` 01 Fuente · 02 Contexto · 03 Prueba · 04 Conclusión → `EN LA PRÁCTICA` Decidir con rigor → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.7_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Niebla azulada espesa envolviendo una sola esfera de cristal; Dolly In lento.` → `Un haz de luz dorado atraviesa la niebla y despeja la esfera; transición limpia 0.24 s.`; ref. assets `Prop_Compass` → `Prop_Magnifier`, acento `violet`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.7_youtube_intro3d*.mp4` → `engine/scenes/yt_0_7_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.7.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Neosys Aeon · Los 10 Principios del Cosmos · Búsqueda de la verdad · Rigor metodológico.

---

## Módulo `0.8` — English STEM Literacy
- **HUD:** `MÓDULO 0.8 · English STEM Literacy` · **Estado:** `PENDIENTE_GOLD_V4`

### Reel `0.8_reel1` — *El inglés técnico no es un examen, es tu sistema operativo*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Smartphone de alto detalle PBR (Prop_Smartphone) flotando en aro cian con ondas limpias; Orbit 30°.
  - *Plano 2:* Pila limpia de libros (Prop_BookStack) en escenario real 3D PBR bajo luz dorada focal.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `IDEA CLAVE` No es un examen → `CONEXIÓN` Tu sistema operativo técnico → `EN LA PRÁCTICA` Documentación y papers → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.8_reel2` — *3 puertas que se abren al dominar el inglés STEM*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Globo terráqueo oscuro de alto detalle PBR con 3 anillos cian girando suavemente.
  - *Plano 2:* MiniBot AI flotando en halo esmeralda con giro sutil; Rack Focus.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `TRES PUERTAS` 01 Investigación · 02 Software global · 03 Becas → `VENTAJA STEM` Leer la fuente original → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.8_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Smartphone de alto detalle PBR (Prop_Smartphone) flotando en aro cian con ondas limpias; Orbit 30°.` → `Pila limpia de libros (Prop_BookStack) en escenario real 3D PBR bajo luz dorada focal.`; ref. assets `Prop_Smartphone` → `Prop_BookStack`, acento `cyan`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.8_youtube_intro3d*.mp4` → `engine/scenes/yt_0_8_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.8.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** English STEM Literacy · Comunicación Técnica · Lectura de Documentación · Colaboración en Código Abierto.

---

## Módulo `0.9` — The Patent World
- **HUD:** `MÓDULO 0.9 · The Patent World` · **Estado:** `PENDIENTE_GOLD_V4`

### Reel `0.9_reel1` — *La riqueza más valiosa del siglo XXI no está bajo tierra*
- **Herramientas:** Principal: **`Video Shotcraft 2.5D UI`** · Apoyo: `Lemo-Opuscar (dark-documentary / blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Cubo/prisma de cristal iluminado por dentro flotando en entorno realista detallado; Dolly In.
  - *Plano 2:* Cuaderno de ingeniería (Prop_Notebook) con trazo dorado sobre fondo azul noche.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `IDEA CLAVE` Riqueza intangible → `CONTRASTE` Recurso finito vs. invención → `EN LA PRÁCTICA` Propiedad intelectual → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.9_reel2` — *Los 3 filtros para saber si tu invento se puede patentar*
- **Herramientas:** Principal: **`Blender 5.0.1 3D / Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps) · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Lupa de latón (Prop_Magnifier) inspeccionando un prototipo geométrico simple.
  - *Plano 2:* Telescopio/instrumento (Prop_Telescope) en luz cálida sobre fondo oscuro limpio.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `LOS 3 FILTROS` 01 Novedad · 02 Actividad inventiva · 03 Aplicación industrial → `CRITERIO` ¿Es patentable tu idea? → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.9_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Cubo/prisma de cristal iluminado por dentro flotando en entorno realista detallado; Dolly In.` → `Cuaderno de ingeniería (Prop_Notebook) con trazo dorado sobre fondo azul noche.`; ref. assets `Prop_Notebook` → `Prop_Magnifier`, acento `gold`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.9_youtube_intro3d*.mp4` → `engine/scenes/yt_0_9_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.9.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Propiedad Intelectual · Novedad · Actividad Inventiva · Aplicación Industrial.

---

## Módulo `0.10` — Los 10 Mandamientos de la Ciencia
- **HUD:** `MÓDULO 0.10 · Los 10 Mandamientos de la…` · **Estado:** `PENDIENTE_GOLD_V4`

### Reel `0.10_reel1` — *Un decálogo que sí te deja cambiar de opinión*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Brújula de latón única (Prop_Compass) con aguja oscilando hacia el norte verdadero.
  - *Plano 2:* Pila de libros de alto detalle PBR (Prop_BookStack) abriendo luz cálida en pedestal obsidiana.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `IDEA CLAVE` Un decálogo vivo → `HUMILDAD` Cambiar con evidencia → `HERRAMIENTA` Rigurosidad sin dogma → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `0.10_reel2` — *De polvo de estrellas a constructor de soluciones*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Motor Acto 1 (`gold_standard_v4_final`):** Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps · caché `--reuse-base`.
- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**
  - *Plano 1:* Núcleo estelar incandescente de alto detalle PBR en espacio oscuro profundo; Dolly Out.
  - *Plano 2:* Modelo atómico limpio (Prop_AtomModel) elevándose desde un halo dorado.
- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** `ORIGEN` Polvo de estrellas → `PROPÓSITO` Constructor de soluciones → `EN LA PRÁCTICA` Actitud científica diaria → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `0.10_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)
- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`Brújula de latón única (Prop_Compass) con aguja oscilando hacia el norte verdadero.` → `Pila de libros de alto detalle PBR (Prop_BookStack) abriendo luz cálida en pedestal obsidiana.`; ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `gold`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/0.10_youtube_intro3d*.mp4` → `engine/scenes/yt_0_10_intro3d.py` (fallback Manim 16:9).
- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/0.10.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Encuadre hablado final (automático en `render_youtube.py`):**
  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.
  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).
- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Honrar la Verdad y Defender la Evidencia · Curiosidad como Virtud y Humildad Cósmica · Pertenencia Estelar y Misterio como Invitación · Responsabilidad Planetaria y Respeto a la Vida.

---
