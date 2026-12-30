# ESTILO.md — Guía Oficial VFX / 3D Cinema / Heavy SFX (JóvenesSTEM®)

## Objetivo
Estándar técnico y creativo para producir Reels educativos STEM (**45–60 s**, vertical `1080×1920`) con estética cinematográfica/videojuego **sin aspecto de plantilla plana**.

---

## 1. Motores de Render (Arquitectura Dual)

1. **`--engine blender3d` (Modo Ultra-Premium por defecto)**
   - **Motor:** Blender 5.0.1 Python (`bpy`) + **Cycles CPU** (`OPENIMAGEDENOISE`, adaptive sampling `0.045`, color `AgX - High Contrast`, compositor `FOG_GLOW`).
   - **Hardware objetivo:** Mini PC `yzai-local` (AMD Ryzen AI 9 HX 370 · 24 hilos CPU · Radeon 890M).
   - **Resolución / FPS:** `1080×1920` (9:16), `30 fps` cinematográfico, H.264 High (`crf 18`, `yuv420p`).
   - **4 Mundos 3D PBR Reales por Reel** (vuelo de cámara con *Depth of Field* `f/2.8` y `TRACK_TO`):
     - **Acto 1 (`0 s → t1`):** Océano 3D subdividido (`56×56`) con olas animadas (`DISPLACE`), reflejos especulares de luna llena cálida, 14 capas de nubes 3D translúcidas, estrellas y **brújula hero de oro cepillado, obsidiana, cristal refractivo (`IOR 1.52`) y aguja rubí amortiguada**.
     - **Acto 2 (`t1 → t2`):** Núcleo holográfico científico con 3 giroscopios neón contrarrotatorios, 4 nodos orbitales y partículas 3D flotantes.
     - **Acto 3 (`t2 → t_cta`):** Prisma triangular de cristal refractivo (`IOR 1.54`) separando caos carmesí de 3 haces láser paralelos (oro, cian y esmeralda).
     - **Acto 4 (`t_cta → fin`):** Emblema dorado JovenSTEM flotante con aro hexagonal cian y partículas bokeh cálidas.
2. **`--engine hyperframes` (Modo Rápido v4 Cinema, 60 fps)**
   - Escenas *full-canvas* sin tarjetas repetitivas, 5 atmósferas de color, 4 transiciones (`circle()` iris, `polygon()` diagonal blade, zoom-through, curtain lift), ilustraciones SVG multicapa (`compass_ocean`, `scientific_lab`, `truth_vs_rumor`, `cosmos_warp`, `quantum_atom`, `cyber_network`, `stem_rocket`) y mascotas v4 con coreografía *edge-peek*.

---

## 2. Tipografía Cinética y Zona Segura
- **Encabezado minimalista:** pill flotante `JÓVENESSTEM · MÓDULO {id}` (`MarginV: 175`) + etiqueta sutil de acto (`01 · LA BRÚJULA`, etc.).
- **Subtítulos *Highlight-Pop* palabra por palabra:** bloques cortos (3–4 palabras), alineación inferior segura (`MarginV: 355`), blanco puro con palabra activa resaltada en dorado `#facc15` (`\fscx114\fscy114`).
- **Cierre CTA:** `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `@jovenesstem`, badges `Bluebook · Alberto Yépiz · NGSS · CSTA · SEP CONOCER` y pie luminoso `jovenesstem.com · creado por yepzhi.com`.
- **Sincronización exacta:** Edge TTS `es-MX-DaliaNeural` (`+0%`) con `--write-subtitles` (VTT exacto, cero errores fonéticos).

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
