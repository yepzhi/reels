# GUÍA GRÁFICA OFICIAL — CAPÍTULO 1: Génesis Cósmica y Astrofísica (`gold_standard_v4_final` · 60 FPS Permanente)

> **Estándar maestro obligatorio:** [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md)
> 
> **Acto 1 · Intro 3D fotorrealista fiel al guion (`0 → 15–18 s`):** cada sustantivo del audio aparece como objeto 3D real (`Blender 5.0.1` **`1080×1920` nativo @ `24 spp`**, Raytracing, Motion Blur, volumétricos/*god-rays*/nubes reales, `Ocean Modifier` res 16). Alternativa ultrarrápida: **6 skills Three.js/GLSL** (`MengTo/Skills` + `threejs-volumetric-clouds`). Conservar `base_*.mp4` para re-renderizar subtítulos/márgenes con `--reuse-base`.
> 
> - **Reels (`1080×1920 @ 60 fps`):** márgenes seguros reforzados (**−10 % extra** arriba y abajo: `hud-top: 252px`, `captions: bottom 340px / height 190px`, `footer: 248px`, `scrim-t: 390px`, `scrim-b: 580px`, `yt-scene: 310px 62px 460px`, `cta-scene: 310px 46px 430px`), header prominente `MÓDULO {id} · {Título oficial corto}` (`27 px`) + anillo segundero + **subtítulos +30 % más grandes (`68 / 60 / 54 px`) con pill `#facc15` de `0.00 s` al final.**
> - **Cierre obligatorio (Reels y YouTube):** tarjeta YouTube 2.5D con **`youtube.com/@jovenesstem`** + CTA con captura real de `jovenesstem.com`, **click 3D colorido** en `¡Comienza gratis hoy! →`, foto circular de Alberto, **`BASADO EN [Bluebook · Alberto Yépiz]`** y **`ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`**.
> - **YouTube (`1920×1080 @ 60 fps`):** Intro 16:9 Manim (`manim_youtube_generic.py`) o 3D → estudio oscuro `yt_studio_v9_gold` + **subtítulos fluidos ASS `\kf` `76 px` (`MarginV=175`, arriba del ecualizador; `52 px` en CTA)** → cierre 16:9 con click 3D (`youtube_cta_3d_builder.py`).
> - **Regla de audio:** `yepzhi.com` **nunca** se pronuncia (solo crédito visual `creado por yepzhi.com`).

---

## Índice rápido

| Módulo | HUD Oficial | Motor Principal R1 / R2 | Estado |
|---|---|---|---|
| `1.1` | `MÓDULO 1.1 · El Gran Amanecer (Big Bang)` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.2` | `MÓDULO 1.2 · Eras de la Materia (Quarks)` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.3` | `MÓDULO 1.3 · El Dilema de la Antimateria` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.4` | `MÓDULO 1.4 · El Eco del Universo (CBR)` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.5` | `MÓDULO 1.5 · Nacimiento de Galaxias` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.6` | `MÓDULO 1.6 · Discos de Acreción` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.7` | `MÓDULO 1.7 · Enfriamiento y Corteza` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.8` | `MÓDULO 1.8 · Impacto de Theia (Luna)` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.9` | `MÓDULO 1.9 · La Red Espacio-Tiempo` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.10` | `MÓDULO 1.10 · Dilatación Temporal` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.11` | `MÓDULO 1.11 · El Secreto del GPS` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.12` | `MÓDULO 1.12 · La Barrera de la Luz` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.13` | `MÓDULO 1.13 · Universo Observable` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.14` | `MÓDULO 1.14 · El Pálido Punto Azul` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.15` | `MÓDULO 1.15 · Alfa Centauri` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.16` | `MÓDULO 1.16 · Lactómeda` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.17` | `MÓDULO 1.17 · Newton y la Fuerza G` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.18` | `MÓDULO 1.18 · Microgravedad (ISS)` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.19` | `MÓDULO 1.19 · Fisiología Humana en G` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.20` | `MÓDULO 1.20 · Velocidad de Escape` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.21` | `MÓDULO 1.21 · Baricentros` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.22` | `MÓDULO 1.22 · Zona de Habitabilidad` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.23` | `MÓDULO 1.23 · Composición del Aire` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.24` | `MÓDULO 1.24 · Presión Atmosférica` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.25` | `MÓDULO 1.25 · El Infierno de Venus` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.26` | `MÓDULO 1.26 · Magnetósfera` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.27` | `MÓDULO 1.27 · Exósfera y Frontera` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.28` | `MÓDULO 1.28 · Fisión vs Fusión` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.29` | `MÓDULO 1.29 · Ciclo C-N-O` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | REESCRITO_SIMPLE_GOLD_V4 |
| `1.30` | `MÓDULO 1.30 · Gigantes Rojas` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.31` | `MÓDULO 1.31 · Supernovas` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.32` | `MÓDULO 1.32 · El Hierro` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |
| `1.33` | `MÓDULO 1.33 · Estrellas de Neutrones` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.34` | `MÓDULO 1.34 · Pulsares` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.35` | `MÓDULO 1.35 · Agujeros Negros` | Rapier 3D + Three.js / Blender 5.0.1 3D + Manim | PENDIENTE_GOLD_V2 |
| `1.36` | `MÓDULO 1.36 · Hubble y Webb` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.37` | `MÓDULO 1.37 · Materia Oscura` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.38` | `MÓDULO 1.38 · Energía Oscura` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.39` | `MÓDULO 1.39 · E = mc²` | Manim 3B1B (100% cuerpo) / Manim 3B1B (100% cuerpo) | PENDIENTE_GOLD_V2 |
| `1.40` | `MÓDULO 1.40 · Deuterio` | Blender 5.0.1 3D / Manim + Lemo-Opuscar | PENDIENTE_GOLD_V2 |
| `1.41` | `MÓDULO 1.41 · Clima Planetario y…` | Lemo-Opuscar (watercolor / lidar-survey) / Blender 5.0.1 3D | PENDIENTE_GOLD_V2 |

---

## Módulo `1.1` — El Gran Amanecer (Big Bang)
- **HUD:** `MÓDULO 1.1 · El Gran Amanecer (Big Bang)` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.1_reel1` — *El Big Bang no fue una explosión*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Espacio oscuro minimalista con retícula luminosa elástica expandiéndose radialmente; Dolly Out.
  - *Plano 2:* Pequeña esfera de luz blanca-cian aumentando de radio sin fragmentos de explosión.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MITO` No fue una bomba → `REALIDAD` El espacio mismo se estiró → `DATO CLAVE` 13,787 millones de años → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.1_reel2` — *Los primeros 20 minutos del universo*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Núcleo térmico azul-dorado (STAR_CORE) vibrando suavemente en vacío oscuro.
  - *Plano 2:* Dos esferas mínimas (hidrógeno y helio) en órbita limpia sobre halo cian.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `20 MINUTOS` Nucleosíntesis primordial → `RESULTADO` Hidrógeno y helio → `CONEXIÓN` El agua que bebes hoy → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.1_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.1.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Big Bang · Singularidad inicial · Época de Planck · Inflación cósmica.

---

## Módulo `1.2` — Eras de la Materia (Quarks)
- **HUD:** `MÓDULO 1.2 · Eras de la Materia (Quarks)` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.2_reel1` — *Cuando el universo fluía como líquido*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera translúcida única de plasma líquido brillante (WAVE_FIELD) fluyendo en espacio oscuro.
  - *Plano 2:* Tres puntos luminosos internos agrupándose en equilibrio; Dolly In lento.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ESTADO EXTREMO` Plasma quark-gluón → `COMPORTAMIENTO` Fluido casi perfecto → `EN LA PRÁCTICA` Aceleradores de partículas → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.2_reel2` — *Las piezas invisibles del primer segundo*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Modelo atómico minimalista (Prop_AtomModel) rotando con rim violeta.
  - *Plano 2:* Aro dorado separando suavemente una escala macro de un núcleo subatómico.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `PRIMER SEGUNDO` Quarks y gluones → `EVOLUCIÓN` Protones y neutrones → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.2_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_AtomModel`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.2.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Quark · Plasma Quark-Gluón · Hadrón · Leptón.

---

## Módulo `1.3` — El Dilema de la Antimateria
- **HUD:** `MÓDULO 1.3 · El Dilema de la Antimateria` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.3_reel1` — *Por qué no nos borramos al nacer*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos esferas simétricas (cian y carmesí) acercándose suavemente en vacío obsidiana.
  - *Plano 2:* Un destello dorado limpio al centro dejando solo una esfera remanente.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DILEMA` Materia vs. antimateria → `ASIMETRÍA` 1 parte en mil millones → `RESULTADO` Por qué existimos → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.3_reel2` — *La ecuación que predijo un gemelo espejo*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Aro espejo minimalista (WAVE_FIELD) reflejando un único punto brillante.
  - *Plano 2:* Libro/cuaderno (Prop_Notebook) bajo luz fría con halo cian.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ECUACIÓN` Paul Dirac (1928) → `HALLAZGO` Positrón: gemelo espejo → `APLICACIÓN` Tomografía PET médica → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.3_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_Notebook`, acento `violet`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.3.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Antimateria · Aniquilación par-antipar · Simetría CPT · Bariogénesis.

---

## Módulo `1.4` — El Eco del Universo (CBR)
- **HUD:** `MÓDULO 1.4 · El Eco del Universo (CBR)` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.4_reel1` — *El universo fue una niebla opaca*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Niebla densa cálida (Principled Volume) iluminada suavemente por dentro; Tilt lento.
  - *Plano 2:* La niebla se abre revelando un cielo estelar nítido; transición suave 0.24 s.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `380,000 AÑOS` El universo era opaco → `RECOMBINACIÓN` La luz se liberó → `CONSECUENCIA` El fondo cósmico → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.4_reel2` — *El ruido que reveló el eco del Big Bang*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Telescopio/antena minimalista (Prop_Telescope) apuntando al cielo estelar.
  - *Plano 2:* Esfera cósmica con patrón térmico suave azul-ámbar girando lentamente.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `HALLAZGO 1964` Penzias y Wilson → `DATO CLAVE` Eco a 2.7 K (-270 °C) → `EVIDENCIA` Huella del Big Bang → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.4_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Telescope` → `PLANET_RING`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.4.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Fondo cósmico de microondas · Recombinación cósmica · Radiación de cuerpo negro · Anisotropías térmicas.

---

## Módulo `1.5` — Nacimiento de Galaxias
- **HUD:** `MÓDULO 1.5 · Nacimiento de Galaxias` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.5_reel1` — *Vivimos dentro de una telaraña gigante*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Filamentos luminosos minimalistas convergentes hacia un solo nodo cósmico; Dolly In.
  - *Plano 2:* Disco espiral limpio rotando suavemente en vacío negro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ESCALA` Telaraña cósmica → `MOTOR` Gravedad y materia oscura → `EN LA PRÁCTICA` Dónde vive la Vía Láctea → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.5_reel2` — *El truco para pesar millones de galaxias*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Aro luminoso gravitacional (WAVE_FIELD) curvando un punto de luz lejano.
  - *Plano 2:* Telescopio minimalista (Prop_Telescope) sobre pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MÉTODO` Lentes gravitacionales → `DATO CLAVE` Pesar galaxias con luz → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.5_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `Prop_Telescope`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.5.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Red cósmica · Halo de materia oscura · Inestabilidad de Jeans · Galaxia espiral.

---

## Módulo `1.6` — Discos de Acreción
- **HUD:** `MÓDULO 1.6 · Discos de Acreción` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.6_reel1` — *Más eficiente que una bomba nuclear*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Agujero negro minimalista con disco de acreción dorado (BLACKHOLE); Orbit 25°.
  - *Plano 2:* Acercamiento suave al borde luminoso del disco con rim ámbar limpio.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `CONTRASTE` Fusión (0.7%) vs. Acreción (hasta 40%) → `FÍSICA` Fricción relativista → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.6_reel2` — *El motor que enciende los cuásares*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Disco brillante emitiendo dos chorros polares verticales finos en vacío negro.
  - *Plano 2:* Esfera estelar lejana iluminándose como un faro limpio.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `CUÁSARES` Los faros más brillantes → `MOTOR` Agujeros negros supermasivos → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.6_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `BLACKHOLE` → `STAR_CORE`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.6.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Disco de acreción · Momento angular · Viscosidad magnetorrotacional · Cuásar.

---

## Módulo `1.7` — Enfriamiento y Corteza
- **HUD:** `MÓDULO 1.7 · Enfriamiento y Corteza` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.7_reel1` — *Cuando la Tierra era un mar de magma*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera planetaria incandescente (roca/magma ámbar) enfriándose suavemente a azul noche.
  - *Plano 2:* Toma cenital limpia de una corteza oscura con vetas cálidas atenuándose.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `HÁDICO` Tierra como mar de magma → `CAMBIO` Enfriamiento y océanos → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.7_reel2` — *El escudo que nació del hierro hundido*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Globo minimalista (Prop_Globe) con aro magnético azul fino apareciendo alrededor.
  - *Plano 2:* Corte limpio conceptual con esfera metálica brillante en el núcleo.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DIFERENCIACIÓN` Hierro y níquel al centro → `ESCUDO` Origen del campo magnético → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.7_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_Globe`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.7.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Diferenciación planetaria · Núcleo terrestre · Manto · Corteza terrestre.

---

## Módulo `1.8` — Impacto de Theia (Luna)
- **HUD:** `MÓDULO 1.8 · Impacto de Theia (Luna)` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.8_reel1` — *La Luna nació de un choque brutal*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos esferas planetarias (Tierra joven + Theia) aproximándose en espacio negro.
  - *Plano 2:* Aro brillante de escombros condensándose en una luna NASA limpia.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `IMPACTO` Colisión oblicua brutal → `RESULTADO` Estabilidad del eje terrestre → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.8_reel2` — *La rosquilla de roca que creó la Luna*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Toroide cálido minimalista (tipo synestia) girando alrededor de un núcleo brillante.
  - *Plano 2:* Luna con textura NASA real flotando serena frente a la Tierra oscura.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `SINESTIA` La rosquilla de roca → `ORIGEN` Material común Tierra–Luna → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.8_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `Prop_Globe`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.8.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Hipótesis del Gran Impacto · Theia · Firma isotópica · Sinestia.

---

## Módulo `1.9` — La Red Espacio-Tiempo
- **HUD:** `MÓDULO 1.9 · La Red Espacio-Tiempo` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.9_reel1` — *La gravedad no es una fuerza invisible*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Plano reticular cian fino curvándose suavemente bajo una sola esfera masiva.
  - *Plano 2:* Segunda esfera pequeña rodando limpiamente sobre la curvatura; Dolly In.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EINSTEIN 1915` Relatividad General → `CONTRASTE` Fuerza vs. curvatura → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.9_reel2` — *Cuando la masa dobla hasta la luz*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Haz de luz dorado rectilíneo desviándose al rozar una esfera oscura masiva.
  - *Plano 2:* Anillo de luz fino (WAVE_FIELD) enmarcado en vacío negro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `PRUEBA 1919` Eclipse solar de Eddington → `EVIDENCIA` La masa curva la luz → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.9_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `PLANET_RING`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.9.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Espacio-tiempo · Teoría de la Relatividad General · Curvatura del espacio-tiempo · Experimento mental.

---

## Módulo `1.10` — Dilatación Temporal
- **HUD:** `MÓDULO 1.10 · Dilatación Temporal` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.10_reel1` — *El tiempo no corre igual para todos*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos anillos-reloj minimalistas paralelos girando a distinta velocidad angular.
  - *Plano 2:* Uno acelera suavemente dentro de halo cian; Rack Focus limpio.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `RELATIVIDAD` El tiempo es elástico → `EFECTO` A mayor velocidad, más lento → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.10_reel2` — *La gravedad también frena tus relojes*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera planetaria oscura con dos relojes flotantes: uno bajo y uno alto.
  - *Plano 2:* Diferencia visual de ritmo bajo luz dorada vs. cian.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `GRAVEDAD` Frena tus relojes → `EJEMPLO REAL` Tu cabeza envejece distinto → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.10_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_Compass`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.10.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Dilatación temporal · Factor de Lorentz · Paradoja de los gemelos · Dilatación gravitacional.

---

## Módulo `1.11` — El Secreto del GPS
- **HUD:** `MÓDULO 1.11 · El Secreto del GPS` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.11_reel1` — *Tu celular usa física espacial cada segundo*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Smartphone minimalista (Prop_Smartphone) recibiendo un pulso cian desde arriba.
  - *Plano 2:* Globo terráqueo oscuro (Prop_Globe) con un solo anillo orbital fino.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DATO CLAVE` GPS = física espacial → `SIN CORRECCIÓN` Error de ~11 km diarios → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.11_reel2` — *31 relojes atómicos sobre tu cabeza*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Tres pulsos orbitales convergiendo suavemente sobre un punto en el globo.
  - *Plano 2:* Reloj/aro dorado de alta precisión sobre pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `31 SATÉLITES` Relojes atómicos → `DOS EFECTOS` Velocidad (-7 µs) · Gravedad (+45 µs) → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.11_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Smartphone` → `Prop_Globe`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.11.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Sistema de Posicionamiento Global · Triangulación satelital · Agricultura de precisión · Sincronización de redes.

---

## Módulo `1.12` — La Barrera de la Luz
- **HUD:** `MÓDULO 1.12 · La Barrera de la Luz` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.12_reel1` — *Por qué nunca alcanzarás a la luz*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Un haz láser dorado limpio viajando en línea recta junto a un aro de referencia.
  - *Plano 2:* Esfera metálica aumentando energía al acercarse al límite c; Dolly Out.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `LÍMITE CÓSMICO` c = 299,792 km/s → `POR QUÉ` Energía infinita para masa → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.12_reel2` — *El internet viaja por la misma regla*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Smartphone/fibra óptica minimalista con un pulso luminoso cian continuo.
  - *Plano 2:* Globo terráqueo oscuro cruzado por una única línea de luz.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `INTERNET` Fibra y latencia real → `IMPACTO` Gaming, finanzas y espacio → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.12_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_Smartphone`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.12.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Velocidad de la luz · Masa en reposo · Años luz · Próxima Centauri.

---

## Módulo `1.13` — Universo Observable
- **HUD:** `MÓDULO 1.13 · Universo Observable` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.13_reel1` — *Mirar al cielo es viajar al pasado*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Telescopio minimalista (Prop_Telescope) apuntando hacia un punto de luz lejano.
  - *Plano 2:* Esfera estelar (STAR_CORE) con un aro de distancia temporal.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `IDEA CLAVE` Mirar lejos = mirar atrás → `EJEMPLO` Sol: 8 min · Andrómeda: 2.5 M años → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.13_reel2` — *Más grande que la edad del cosmos*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera translúcida azul marcando el horizonte observable en vacío oscuro.
  - *Plano 2:* La esfera crece suavemente mostrando expansión espacial.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DATO CLAVE` 93,000 millones de años luz → `PARADOJA` Mayor que la edad (13.8 Ga) → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.13_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Telescope` → `PLANET_RING`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.13.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Universo Observable · Candelas Estándar Tipo Ia · Radiación cósmica de microondas · Horizonte de eventos cósmico.

---

## Módulo `1.14` — El Pálido Punto Azul
- **HUD:** `MÓDULO 1.14 · El Pálido Punto Azul` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.14_reel1` — *Todo tu mundo en 0.12 píxeles*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera terrestre diminuta azul flotando sola en un haz de luz diagonal sutil.
  - *Plano 2:* Dolly Out lento dejando el punto pálido rodeado de inmensidad oscura.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `1990 · VOYAGER 1` A 6,000 millones de km → `DATO CLAVE` 0.12 píxeles → `PERSPECTIVA` Nuestro único hogar → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.14_reel2` — *La nave más lejana que hemos construido*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Modelo minimalista dorado de sonda espacial alejándose con antena parabólica.
  - *Plano 2:* Disco dorado minimalista girando bajo luz cálida sobre pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `VOYAGER 1` La nave más lejana → `LEGADO` Disco de Oro en el espacio interestelar → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.14_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `STAR_CORE`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.14.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Sonda Voyager 1 · Pálido Punto Azul · Heliopausa · Disco de Oro.

---

## Módulo `1.15` — Alfa Centauri
- **HUD:** `MÓDULO 1.15 · Alfa Centauri` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.15_reel1` — *Nuestro vecino estelar no es uno, son tres*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Tres esferas estelares (dos cálidas + una enana roja) en órbita limpia.
  - *Plano 2:* Enfoque suave sobre la enana roja con su planeta Próxima b.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `SISTEMA TRIPLE` A, B y Próxima Centauri → `DISTANCIA` 4.24 años luz → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.15_reel2` — *Cómo planean llegar a Próxima b*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Vela de luz ultrafina plateada iluminada por un haz cian limpio.
  - *Plano 2:* Planeta rocoso oscuro iluminado lateralmente por luz rojiza.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `STARSHOT` Minisondas con vela láser → `META` 20% de la velocidad de la luz → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.15_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `PLANET_RING`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.15.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Sistema Alfa Centauri · Enana Roja Próxima Centauri · Próxima b · Vela solar.

---

## Módulo `1.16` — Lactómeda
- **HUD:** `MÓDULO 1.16 · Lactómeda` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.16_reel1` — *Dos galaxias chocarán y casi nada tocará*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos discos espirales translúcidos (cian y violeta) aproximándose en espacio negro.
  - *Plano 2:* Atraviesan limpiamente fusionando sus halos sin colisión puntual.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `4,500 M AÑOS` Fusión Vía Láctea + Andrómeda → `SORPRESA` Casi ninguna estrella chocará → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.16_reel2` — *Andrómeda viene a 110 km por segundo*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera/halo azul viajando por una trayectoria limpia con rim dorado.
  - *Plano 2:* Telescopio minimalista (Prop_Telescope) midiendo corrimiento al azul.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DATO CLAVE` 110 km/s hacia nosotros → `RESULTADO` Nace Lactómeda → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.16_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `Prop_Telescope`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.16.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Lactómeda · Galaxia elíptica · Halo Gravitacional Galáctico · Agujeros negros supermasivos.

---

## Módulo `1.17` — Newton y la Fuerza G
- **HUD:** `MÓDULO 1.17 · Newton y la Fuerza G` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.17_reel1` — *La cuarentena que unió cielo y Tierra*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera terrestre oscura (Prop_Globe) con luna NASA en órbita circular limpia.
  - *Plano 2:* Una pequeña esfera cayendo suavemente hacia el horizonte curvo; Dolly In.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `1665 · NEWTON` Cielo y Tierra: la misma ley → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.17_reel2` — *La fórmula que aún guía naves espaciales*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos esferas unidas por un fino vector dorado gravitacional (F = G m₁m₂/r²).
  - *Plano 2:* Trayectoria orbital parabólica limpia rodeando al planeta oscuro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `VIGENCIA` Aún guía sondas reales → `EN LA PRÁCTICA` Asistencia gravitacional → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.17_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `WAVE_FIELD`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.17.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Gravedad newtoniana · Cálculo diferencial · Órbitas elípticas · Puntos de Lagrange.

---

## Módulo `1.18` — Microgravedad (ISS)
- **HUD:** `MÓDULO 1.18 · Microgravedad (ISS)` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.18_reel1` — *Los astronautas SÍ sienten mucha gravedad*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Planeta Tierra oscuro con una estación mínima orbitando a 400 km de altura.
  - *Plano 2:* Línea punteada curva mostrando caída libre constante sin tocar el suelo.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MITO` Cero gravedad en órbita → `REALIDAD` ~90% de la gravedad terrestre → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.18_reel2` — *El truco de caer para investigar en órbita*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Gota translúcida única flotando esférica en vacío oscuro con rim cian.
  - *Plano 2:* MiniBot AI flotando en equilibrio junto a la gota.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `CAÍDA LIBRE` Estación Espacial Internacional → `CIENCIA` Laboratorios sin peso aparente → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.18_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `Prop_MiniBot`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.18.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Microgravedad · Cristales de proteínas · Redistribución de fluidos · Arrastre aerodinámico.

---

## Módulo `1.19` — Fisiología Humana en G
- **HUD:** `MÓDULO 1.19 · Fisiología Humana en G` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.19_reel1` — *Tu cuerpo se desarma si quitas la gravedad*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Silueta humana minimalista (Prop_YouthSilhouette) flotando en halo azul suave.
  - *Plano 2:* Dos barras minimalistas de densidad ósea descendiendo suavemente en luz ámbar.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EFECTO` Pérdida muscular y ósea → `CUIDADO` 2 horas de ejercicio diario → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.19_reel2` — *El costo mensual de vivir en órbita*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Globo terráqueo oscuro con aro horario rodeándolo en espacio limpio.
  - *Plano 2:* Frasco/matraz médico translúcido (Prop_Erlenmeyer) en pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DATO CLAVE` 1–1.5% óseo por mes → `RETO` Viajes largos a Marte → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.19_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_YouthSilhouette` → `Prop_Erlenmeyer`, acento `emerald`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.19.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Ingravidez orbital · Atrofia muscular antigravitatoria · Desmineralización ósea · Fuerza G.

---

## Módulo `1.20` — Velocidad de Escape
- **HUD:** `MÓDULO 1.20 · Velocidad de Escape` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.20_reel1` — *Cuando ni la luz logra escapar*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Agujero negro minimalista (BLACKHOLE) con disco cálido y aro de luz cian.
  - *Plano 2:* Un punto luminoso curvándose sin lograr salir del horizonte de sucesos.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DEFINICIÓN` Velocidad de escape → `EXTREMO` Cuando supera la luz → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.20_reel2` — *550 km/s para salir de nuestra galaxia*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Tierra oscura (11.2 km/s) pasando a halo galáctico (550 km/s).
  - *Plano 2:* Vector luminoso dorado escapando limpiamente en diagonal.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `COMPARATIVA` Tierra: 11.2 · Vía Láctea: 550 km/s → `EN LA PRÁCTICA` Salir de nuestra galaxia → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.20_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `BLACKHOLE` → `Prop_Globe`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.20.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Galaxias · Agujeros negros · Horizonte de sucesos · Singularidad Gravitacional Central.

---

## Módulo `1.21` — Baricentros
- **HUD:** `MÓDULO 1.21 · Baricentros` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.21_reel1` — *La Tierra NO gira alrededor del Sol*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos esferas (estrella dorada y planeta azul) girando alrededor de un punto central común.
  - *Plano 2:* Zoom suave mostrando el pequeño círculo que describe el Sol mismo.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MITO` El centro fijo es el Sol → `REALIDAD` Todo gira en torno al baricentro → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.21_reel2` — *El planeta que logra sacar al Sol de su sitio*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Júpiter minimalista con halo ámbar desplazando sutilmente a una esfera solar.
  - *Plano 2:* Telescopio (Prop_Telescope) detectando ese bamboleo estelar.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `JÚPITER` Saca el baricentro del Sol → `APLICACIÓN` Cazar exoplanetas → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.21_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `Prop_Telescope`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.21.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Baricentro · Mecánica celeste · Mareas · Binarias eclipsantes.

---

## Módulo `1.22` — Zona de Habitabilidad
- **HUD:** `MÓDULO 1.22 · Zona de Habitabilidad` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.22_reel1` — *Estar en la zona perfecta no te salva de morir*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Estrella dorada (STAR_CORE) con un delgado anillo verde translúcido (zona Ricitos de Oro).
  - *Plano 2:* Planeta rocoso azul oscuro cruzando suavemente ese anillo.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `HABITABILIDAD` Agua líquida posible → `MATIZ` Distancia no basta (atmósfera y campo) → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.22_reel2` — *El secreto químico que delata vida en otros mundos*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Planeta con atmósfera sutil azul filtrando un haz de luz espectroscópico.
  - *Plano 2:* Matraz minimalista (Prop_Erlenmeyer) con brillo esmeralda sobre pedestal.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `BIOFIRMAS` Oxígeno, metano y vapor → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.22_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `Prop_Erlenmeyer`, acento `emerald`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.22.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Zona de habitabilidad · Campo magnético · Exoplanetas · Biosignaturas.

---

## Módulo `1.23` — Composición del Aire
- **HUD:** `MÓDULO 1.23 · Composición del Aire` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.23_reel1` — *Casi todo lo que respiras NO es oxígeno*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Globo terráqueo oscuro (Prop_Globe) rodeado de halo atmosférico azul sutil.
  - *Plano 2:* Tres proporciones minimalistas en capas (78% N₂, 21% O₂, 1% otros).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MITO` Respiramos puro oxígeno → `REALIDAD` 78% nitrógeno · 21% oxígeno → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.23_reel2` — *La bacteria y el invento que alimentan al planeta*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Planta minimalista (Prop_PottedPlant) sobre pedestal obsidiana con aura esmeralda.
  - *Plano 2:* Matraz (Prop_Erlenmeyer) limpio ilustrando fijación de nitrógeno (Haber-Bosch).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `VIDA Y ALIMENTO` Bacterias y proceso Haber-Bosch → `IMPACTO` Fertiliza cultivos globales → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.23_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `Prop_PottedPlant`, acento `emerald`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.23.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Nitrógeno · Efecto invernadero · Capa de ozono · Protocolo de Montreal.

---

## Módulo `1.24` — Presión Atmosférica
- **HUD:** `MÓDULO 1.24 · Presión Atmosférica` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.24_reel1` — *Cargas diez toneladas de aire y ni lo notas*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Columna vertical translúcida cian descendiendo suavemente sobre una superficie obsidiana.
  - *Plano 2:* Esfera/cubo indicando equilibrio interno y externo limpio; Dolly In.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DATO CLAVE` 10 toneladas sobre tu espalda → `POR QUÉ NO LO NOTAS` Presión interna equilibrada → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.24_reel2` — *El truco con mercurio que probó que el aire pesa*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Tubo de vidrio minimalista (Prop_Beaker) sobre pedestal obsidiana con líquido plateado.
  - *Plano 2:* Indicador limpio marcando 760 mmHg con luz cálida.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `1643 · TORRICELLI` El mercurio que pesó el aire → `EN LA PRÁCTICA` Clima y altitud → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.24_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Beaker` → `Prop_Globe`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.24.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Presión atmosférica · Barómetro · Pascal · Evangelista Torricelli.

---

## Módulo `1.25` — El Infierno de Venus
- **HUD:** `MÓDULO 1.25 · El Infierno de Venus` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.25_reel1` — *El gemelo de la Tierra que se volvió un infierno*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Dos esferas gemelas (azul Tierra y ámbar denso Venus) comparándose lado a lado.
  - *Plano 2:* Niebla espesa dorada envolviendo lentamente a Venus; Dolly In.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EFECTO INVERNADERO` CO₂ descontrolado → `DATO CLAVE` 465 °C en superficie → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.25_reel2` — *Por qué las sondas humanas mueren en Venus*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Cápsula geométrica plateada descendiendo en atmósfera densa ámbar.
  - *Plano 2:* Sombra cálida comprimiendo suavemente el entorno (92 atmósferas).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `SONDAS VENERA` Sobrevivieron minutos → `FACTORES` Presión, calor y ácido sulfúrico → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.25_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `PLANET_RING` → `STAR_CORE`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.25.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Ácido sulfúrico · Efecto invernadero desbocado · Sondas Venera · Presión aplastante.

---

## Módulo `1.26` — Magnetósfera
- **HUD:** `MÓDULO 1.26 · Magnetósfera` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.26_reel1` — *El escudo invisible a 65 mil kilómetros de tu cabeza*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Tierra oscura (Prop_Globe) protegida por dos elegantes arcos magnéticos cian.
  - *Plano 2:* Brillo sutil desviando partículas solares alrededor sin tocar el planeta.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `MAGNETÓSFERA` A 65,000 km de distancia → `FUNCIÓN` Desvía el viento solar → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.26_reel2` — *Cuando el Sol golpea a 3,000 kilómetros por segundo*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Frente brillante cálido chocando suavemente contra el escudo cian polar.
  - *Plano 2:* Destello verde-violeta minimalista simulando una aurora boreal limpia.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `TORMENTA SOLAR` Hasta 3,000 km/s → `RIESGO` Satélites y redes eléctricas → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.26_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `WAVE_FIELD`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.26.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Magnetósfera · Tormentas geomagnéticas · Inversión de polos · Magnetopausa.

---

## Módulo `1.27` — Exósfera y Frontera
- **HUD:** `MÓDULO 1.27 · Exósfera y Frontera` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.27_reel1` — *¿Dónde diablos empieza el espacio exterior?*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Horizonte curvo de la Tierra con una línea sutil dorada a 100 km (línea de Kármán).
  - *Plano 2:* Tilt Up suave atravesando el azul profundo hacia el negro estelar.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `FRONTERA` No hay pared abrupta → `CONVENCIÓN` 100 km: línea de Kármán → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.27_reel2` — *Las cinco capas invisibles que te salvan cada noche*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Cinco anillos translúcidos delgados rodeando el globo oscuro secuencialmente.
  - *Plano 2:* Enfoque limpio en el escudo de ozono y la exósfera.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `LAS 5 CAPAS` Tropo · Estrato · Meso · Termo · Exósfera → `ESCUDO` Protección diaria → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.27_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `PLANET_RING`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.27.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Línea de Kármán · Exósfera · Termósfera · Mesósfera.

---

## Módulo `1.28` — Fisión vs Fusión
- **HUD:** `MÓDULO 1.28 · Fisión vs Fusión` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.28_reel1` — *Romper y unir átomos produce energía por la misma razón*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Modelo atómico minimalista (Prop_AtomModel) dividiéndose limpio en dos núcleos menores.
  - *Plano 2:* Dos núcleos ligeros fusionándose en uno con pulso dorado breve.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `CONTRASTE` Fisión (romper) vs. Fusión (unir) → `PRINCIPIO` Energía de enlace nuclear → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.28_reel2` — *Cómo encerrar un plasma de 100 millones de grados*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Toroide tipo tokamak luminoso violeta-dorado (WAVE_FIELD) conteniendo un anillo brillante.
  - *Plano 2:* Giro orbital suave de cámara mostrando el confinamiento magnético.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `100 M °C` Confinamiento magnético → `META` Energía limpia del futuro → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.28_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_AtomModel` → `WAVE_FIELD`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.28.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Energía de enlace nuclear · Fusión nuclear · Fisión nuclear inducida · Defecto de masa.

---

## Módulo `1.29` — Ciclo C-N-O
- **HUD:** `MÓDULO 1.29 · Ciclo C-N-O` · **Estado:** `REESCRITO_SIMPLE_GOLD_V4`

### Reel `1.29_reel1` — *El modo turbo secreto de las estrellas gigantes*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Comparativa cinematográfica 3D fiel al guion: estrella amarilla tranquila (Sol, 'modo normal') junto a estrella gigante azul brillante ('modo turbo').
  - *Plano 2:* Animación simple en Manim: un núcleo de Carbono actúa como llave/herramienta reutilizable que convierte 4 hidrógenos en 1 Helio-4 y sale intacto para repetir.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DOS MODOS` Sol tranquilo vs. Estrella gigante turbo → `EL TRUCO` El carbono se usa y se reutiliza → `RESULTADO` 4 H → 1 Helio-4 + energía → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.29_reel2` — *La pista que delata si una estrella es joven o antigua*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Primera estrella joven sin carbono (solo H y He) vs. estrella enriquecida por una supernova previa.
  - *Plano 2:* Detector subterráneo minimalista (Borexino, 2020) captando un pulso azul (neutrino solar).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `PISTA DE EDAD` Solo estrellas con carbono previo usan el turbo → `BORE XINO 2020` Confirmado también dentro del Sol → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.29_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.29.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Ciclo C-N-O · Catalizador estelar · Cadena protón-protón · Helio-4.

---

## Módulo `1.30` — Gigantes Rojas
- **HUD:** `MÓDULO 1.30 · Gigantes Rojas` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.30_reel1` — *El día en que el Sol pierda su equilibrio*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera solar dorada equilibrada expandiéndose suavemente en una esfera roja gigante.
  - *Plano 2:* Halo cálido atenuado envolviendo su antigua órbita; Dolly Out.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EQUILIBRIO` Gravedad vs. presión de radiación → `5,000 M AÑOS` El Sol será gigante roja → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.30_reel2` — *Por qué las estrellas pequeñas viven mil veces más*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Pequeña enana roja serena junto a una enorme estrella azul intensa.
  - *Plano 2:* Enfoque calmo sobre la enana roja de combustión lenta.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `LONGEVIDAD` Estrellas pequeñas viven billones de años → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.30_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `PLANET_RING`, acento `crimson`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.30.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Secuencia principal · Gigante roja · Nebulosa planetaria · Enana blanca.

---

## Módulo `1.31` — Supernovas
- **HUD:** `MÓDULO 1.31 · Supernovas` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.31_reel1` — *La explosión que brilla más que toda su galaxia*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Núcleo estelar colapsando brevemente antes de liberar una onda expansiva luminosa limpia.
  - *Plano 2:* Nebulosa sutil azul-ámbar dispersándose en vacío negro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `SUPERNOVA` Más brillo que toda una galaxia → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.31_reel2` — *De dónde salieron los elementos más pesados del cosmos*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Aro dorado dispersando puntos brillantes hacia un planeta oscuro.
  - *Plano 2:* Modelo atómico minimalista (Prop_AtomModel) brillando en oro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `FORJA CÓSMICA` Oro, plata y uranio → `CONEXIÓN` Origen de elementos pesados → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.31_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.31.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Supernova · Límite de Chandrasekhar · Nucleosíntesis rápida · Núcleo Neutrónico Colapsado.

---

## Módulo `1.32` — El Hierro: El Asesino
- **HUD:** `MÓDULO 1.32 · El Hierro` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.32_reel1` — *El metal común que apaga estrellas gigantes*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera metálica oscura de hierro dentro de un núcleo estelar ámbar apagándose.
  - *Plano 2:* Contracción suave con rim frío; transición limpia 0.24 s.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EL HIERRO` No libera energía al fusionarse → `EFECTO` Apaga el horno estelar → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.32_reel2` — *Por qué tu sangre lleva el cadáver del horno estelar*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Núcleo rojo-hierro conectándose por luz suave con una esfera atómica limpia.
  - *Plano 2:* Gota minimalista carmesí translúcida flotando sobre pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EN TU SANGRE` Hierro en la hemoglobina → `CONEXIÓN` Polvo de estrellas en ti → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.32_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `crimson`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.32.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Hierro atómico · Curva de energía de enlace · Colapso gravitacional · Barrera de fisión-fusión.

---

## Módulo `1.33` — Estrellas de Neutrones
- **HUD:** `MÓDULO 1.33 · Estrellas de Neutrones` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.33_reel1` — *Toda la humanidad comprimida en un cubo de azúcar*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Cubo metálico diminuto de alta densidad posado sobre pedestal obsidiana.
  - *Plano 2:* Pequeña esfera hiperdensa azul brillando intensamente en vacío oscuro.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DENSIDAD EXTREMA` Humanidad en un cubo de azúcar → `ESCALA` 20 km con más masa que el Sol → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.33_reel2` — *El material más raro del universo se llama pasta nuclear*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Capas geométricas onduladas translúcidas (WAVE_FIELD) en tono violeta-cian.
  - *Plano 2:* Orbit suave mostrando la corteza exótica ultradensa.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `PASTA NUCLEAR` El material más fuerte conocido → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.33_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `STAR_CORE`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.33.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Estrella de neutrones · Repulsión Nuclear a Corto Alcance · Pasta nuclear · Densidad extrema.

---

## Módulo `1.34` — Pulsares: Faros
- **HUD:** `MÓDULO 1.34 · Pulsares` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.34_reel1` — *La señal extraterrestre que resultó ser un faro cósmico*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Estrella pequeña azul girando con dos haces finos de luz tipo faro.
  - *Plano 2:* Un faro terrestre (Prop_Lighthouse) haciendo Match Cut visual del mismo principio.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `1967 · JOCELYN BELL` Señal LGM-1 → `REALIDAD` Un púlsar cósmico → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.34_reel2` — *La estrella que gira 716 veces en un solo segundo*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera azul con dos haces girando rítmicamente en vacío oscuro.
  - *Plano 2:* Aro cian calibrado ilustrando un reloj cósmico preciso.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `716 HZ` 716 giros por segundo → `APLICACIÓN` Relojes naturales del universo → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.34_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Lighthouse` → `STAR_CORE`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.34.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Púlsar · Efecto faro · Conservación del momento angular · Relojes cósmicos.

---

## Módulo `1.35` — Agujeros Negros
- **HUD:** `MÓDULO 1.35 · Agujeros Negros` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.35_reel1` — *El lugar donde el espacio-tiempo se rompe por completo*
- **Herramientas:** Principal: **`Rapier 3D + Three.js`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Agujero negro minimalista (BLACKHOLE) con disco de acreción dorado girando.
  - *Plano 2:* Dolly In cauteloso al borde de la sombra del horizonte de sucesos.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `HORIZONTE` Punto sin retorno → `FÍSICA` Gravedad extrema → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.35_reel2` — *Qué le pasa a tu cuerpo cerca de un agujero negro*
- **Herramientas:** Principal: **`Blender 5.0.1 3D + Manim`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera brillante estirándose suavemente en dirección radial hacia el disco oscuro.
  - *Plano 2:* Anillo gravitacional fino cerrándose en silencio obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ESPAGUETIZACIÓN` Fuerza de marea extrema → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.35_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `BLACKHOLE` → `WAVE_FIELD`, acento `amber`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.35.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Agujero negro · Singularidad · Horizonte de eventos · Espaguetización.

---

## Módulo `1.36` — Hubble y Webb
- **HUD:** `MÓDULO 1.36 · Hubble y Webb` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.36_reel1` — *Diez mil galaxias escondidas en un grano de arroz*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Telescopio minimalista (Prop_Telescope) enfocando una ventana oscura llena de estrellas.
  - *Plano 2:* Aumento gradual de puntos luminosos lejanos en un campo profundo limpio.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `HUBBLE` 10,000 galaxias en un punto → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.36_reel2` — *Por qué el James Webb necesitó un escudo congelado*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Espejo hexagonal dorado minimalista flotando sobre un escudo plateado delgado.
  - *Plano 2:* Separación limpia entre lado cálido (Sol) y lado frío (espacio).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `JAMES WEBB` Escudo de 5 capas → `META` Infrarrojo a -223 °C → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.36_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Telescope` → `PLANET_RING`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.36.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Telescopio Espacial Hubble · Telescopio Espacial James Webb · Luz infrarroja · Desplazamiento al rojo cosmológico.

---

## Módulo `1.37` — Materia Oscura
- **HUD:** `MÓDULO 1.37 · Materia Oscura` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.37_reel1` — *Casi todo lo que ves en el universo es apenas el cinco por ciento*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Anillo circular partido: 5% dorado brillante frente a 95% azul oscuro translúcido.
  - *Plano 2:* Dolly In suave al segmento invisible que sostiene el disco galáctico.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `5% VISIBLE` Estrellas, planetas y nosotros → `27% OSCURA` Andamiaje invisible → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.37_reel2` — *Cómo pesar algo totalmente invisible usando la luz*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Haz de luz curvo (WAVE_FIELD) rodeando un centro completamente vacío.
  - *Plano 2:* Telescopio (Prop_Telescope) midiendo esa distorsión óptica.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `LENTE GRAVITACIONAL` Pesar lo invisible → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.37_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_Telescope`, acento `cosmic`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.37.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Materia oscura · Curvas de rotación galáctica · Lente gravitatoria · WIMPs.

---

## Módulo `1.38` — Energía Oscura
- **HUD:** `MÓDULO 1.38 · Energía Oscura` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.38_reel1` — *El universo no se frena: está pisando el acelerador*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Cuatro puntos galácticos separándose con aceleración progresiva en espacio negro.
  - *Plano 2:* Aro expansivo violeta empujando suavemente el volumen.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `68% ENERGÍA OSCURA` Expansión acelerada → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.38_reel2` — *La explosión que sirvió de regla cósmica y halló el Gran Desgarro*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Estrella blanca tipo vela estándar brillando limpia en vacío oscuro.
  - *Plano 2:* Escala curva ilustrando el posible destino cósmico.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `SUPERNOVA IA` Regla cósmica de distancia → `HIPÓTESIS` Gran Desgarro / Big Freeze → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.38_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `WAVE_FIELD`, acento `violet`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.38.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Energía oscura · Constante cosmológica · Expansión acelerada · Supernovas Tipo Ia.

---

## Módulo `1.39` — E = mc²: Equivalencia Masa-Energía
- **HUD:** `MÓDULO 1.39 · E = mc²` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.39_reel1` — *La masa y la energía son exactamente la misma cosa*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Esfera metálica sólida transmutándose limpiamente en un pulso de luz dorada.
  - *Plano 2:* Aro cian enmarcando la equivalencia entre masa y energía.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `E = mc²` Einstein (1905) → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.39_reel2` — *Así es como el Sol pierde peso para iluminarte*
- **Herramientas:** Principal: **`Manim 3B1B (100% cuerpo)`** · Apoyo: `Librosa + CTA 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Sol minimalista (STAR_CORE) irradiando calor constante sobre fondo estelar.
  - *Plano 2:* Partículas doradas suaves escapando radialmente del disco solar.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `4 M TONELADAS/S` Masa convertida en luz → `EN LA PRÁCTICA` Motor de la vida terrestre → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.39_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `STAR_CORE` → `Prop_AtomModel`, acento `gold`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.39.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Equivalencia masa-energía · E=mc² · Factor c² de conversión · Aniquilación electrón-positrón.

---

## Módulo `1.40` — Deuterio: El Fuego Estelar
- **HUD:** `MÓDULO 1.40 · Deuterio` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.40_reel1` — *El agua de mar guarda fuego para miles de millones de años*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Lemo-Opuscar (blueprint)` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Gota translúcida de agua iluminada internamente por un brillo azul-dorado.
  - *Plano 2:* Núcleo simple de deuterio (protón + neutrón) girando sobre pedestal obsidiana.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `DEUTERIO` Abundante en el agua de mar → `POTENCIAL` Combustible limpio de fusión → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.40_reel2` — *El gigante de 23,000 toneladas que construyen 35 países*
- **Herramientas:** Principal: **`Manim + Lemo-Opuscar`** · Apoyo: `PixelFX v0.3.1 (energía/retro) + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Toroide tokamak limpio (WAVE_FIELD) en tono cian-oro con rotación pausada.
  - *Plano 2:* Globo terráqueo oscuro (Prop_Globe) simbolizando 35 países colaborando.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ITER` 23,000 toneladas · 35 países → `META` Replicar una estrella en Tierra → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.40_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `WAVE_FIELD` → `Prop_Globe`, acento `cyan`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.40.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** ITER · Confinamiento del Plasma · Niobio-Estaño · ELMs.

---

## Módulo `1.41` — Clima Planetario y Sostenibilidad Humana
- **HUD:** `MÓDULO 1.41 · Clima Planetario y…` · **Estado:** `PENDIENTE_GOLD_V2`

### Reel `1.41_reel1` — *Sin efecto invernadero la Tierra sería una bola de hielo*
- **Herramientas:** Principal: **`Lemo-Opuscar (watercolor / lidar-survey)`** · Apoyo: `Blender 5.0.1 3D` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Globo terráqueo oscuro (Prop_Globe) con fina capa atmosférica dorada protectora.
  - *Plano 2:* Haz de luz cálida entrando y quedando parcialmente retenido con suavidad.
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `EFECTO INVERNADERO` Sin él: -18 °C (bola de hielo) → `EQUILIBRIO` El exceso altera el clima → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### Reel `1.41_reel2` — *El efecto dominó del hielo que acelera el calentamiento*
- **Herramientas:** Principal: **`Blender 5.0.1 3D`** · Apoyo: `Manim + Librosa` · Base: `Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme`
- **Acto 1 (visual protagonista `0 → 13–15 s`, sin ASS quemados):**
  - *Plano 1:* Casquete blanco minimalista reduciéndose lentamente sobre esfera azul oscura.
  - *Plano 2:* Mayor absorción cálida sobre la superficie oscura (retroalimentación albedo).
- **Acto 2 (cartas/animación + subtítulos `68 / 60 / 54 px`):** `ALBEDO` El efecto dominó del hielo → `EN LA PRÁCTICA` Sostenibilidad humana → `CLASE COMPLETA` YouTube
- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.

### YouTube `1.41_youtube` (`1920×1080 @ 60 fps`)
- **Intro 16:9 Manim 3B1B (10–15 s, sin Blender):** `engine/scenes/manim_youtube_generic.py` (ref. assets `Prop_Globe` → `Prop_PottedPlant`, acento `emerald`).
- **Cuerpo editorial (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/1.41.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\kf` `76 px` (`MarginV=175`)**.
- **Cierre 16:9 CTA 3D:** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).
- **Conceptos clave:** Balance Radiativo y Efecto Invernadero · Retroalimentación Climática y Albedo · Modelado Climático Computacional · Transición Energética y Economía Circular.

---
