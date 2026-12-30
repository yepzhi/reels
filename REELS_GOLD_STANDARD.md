# REELS_GOLD_STANDARD.md — Modelo Oficial `gold_standard_v1` (JóvenesSTEM®)

Arquitectura oficial aprobada para **Reels (`1080×1920`)** y transferida al **generador de YouTube (`1920×1080`)**.

## Principio rector
**Graphics-heavy al inicio → beats editoriales oscuros y limpios en el cuerpo → cierre CTA de producción.**

Retiene los primeros segundos con un gancho 3D de alto impacto (sin madera ni parpadeos/z-fighting) y luego guía la comprensión con tarjetas oscuras en *glassmorphism*, tipografía grande, SVGs propios y transiciones suaves.

---

## 1. Esqueleto Visual Oficial (Reels `1080×1920` @ `30 fps`)
- **Perfil:** `--profile gold_standard_v1` ([dark_editorial_hybrid_builder.py](file:///Users/yepz/yepzDev/reels/engine/dark_editorial_hybrid_builder.py))
- **Barra superior:** `9 px` gradiente `#facc15 → #38bdf8` (`0% → 100%`).
- **HUD superior (`top: 185px`):**
  - Izquierda: pill dorado **`MÓDULO {id} · {Título oficial corto}`** (cargado automáticamente desde `public/jsweb_catalog.json`, parte antes de `:`).
  - Derecha: **anillo segundero animado** (`dur → 0 s`).
- **Atmósferas oscuras rotativas (`CINEMA_MOODS`):**
  - Apertura: `midnight-abyss` (`#17306b → #091229 → #04070f`)
  - Proceso: `blueprint-teal` (`#0e5a6e → #062235 → #030b14`)
  - Comparativa / Leyes: `obsidian-amber` (`#5a3808 → #1f1407 → #070503`)
  - Aplicación / Herramienta: `amethyst-nebula` (`#4c1d95 → #1e103d → #070512`)
  - YouTube: `ruby-indigo` (`#4f1d2e → #170d1f → #05060e`)
  - CTA Final: cobalto profundo (`#1d4ed8 → #0f172a → #04070f`)
- **Regla estricta de kickers:**
  - **SIN números de escena** (`03 ·`, `04 ·`, `05 ·`, `06 ·` prohibidos).
  - Solo etiquetas temáticas: `IDEA CLAVE`, `MITO DEL LABORATORIO`, `EL PROCESO`, `CRITERIO`, `HERRAMIENTA REAL`, `LEY CIENTÍFICA`, `EN LA PRÁCTICA`, `CLASE COMPLETA`.
  - La numeración **`01`–`04`** se reserva exclusivamente para pasos secuenciales reales (p. ej. Observación → Hipótesis → Experimentación → Validación).
- **Intro 3D (graphics-heavy):**
  - Si existe un clip pre-renderizado limpio en `engine/assets/intros/{id}_reel{n}_intro3d.mp4`, se empalma con un cross-dissolve limpio de `0.22 s` hacia el cuerpo editorial.
  - Si no, se usa la tarjeta 3D futurista `engine/assets/studio_3d/{id}/hero_*.png` (`48 TAA`, piso obsidiana reflectante, cero madera) con Ken Burns y zoom-through único hacia el cuerpo editorial.
- **Mascotas edge-peek:** `v4-bot` (izq.) y `v4-profe` (der.) elevadas sobre la zona de subtítulos (`bottom: 515px / 500px`).
- **Subtítulos cinéticos:** `2–3` palabras (`78–104 px`), blanco bold con pill amarillo activo `#facc15` (`bottom: 245px`).
- **Footer visual:** `jovenesstem.com · creado por yepzhi.com` (nunca pronunciado en voz).
- **Cierre CTA oscuro de producción:** diploma halo, `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `@jovenesstem`, badges `Bluebook · Alberto Yépiz / NGSS / CSTA / SEP CONOCER` y `Creado por yepzhi.com`.

### Comando oficial (Reels)
```bash
python3 engine/render_reel.py --script exportar/<id>_reel<n>.json --engine hyperframes --fps 30 --profile gold_standard_v1
```

---

## 2. Transferencia al Generador de YouTube (`1920×1080`)
- **[youtube_hyperframes_builder.py](file:///Users/yepz/yepzDev/reels/engine/youtube_hyperframes_builder.py)** (`yt_studio_v9_gold`):
  - GSAP local (`engine/vendor/gsap.min.js`, cero CDN).
  - Fondo radial oscuro tranquilo + dot-grid sutil (sin rejilla pesada ni burbujas flotantes `¡Clave!/¡Wow!/Data`).
  - Solo 2 monitos exteriores limpios (`Profe STEM` izq. + `Bot Tutor IA` der.), paneles *dark-glass* (`CONCEPTOS CLAVE` y `EN VIVO · VISUAL`), ecualizador de 16 barras y pie con glow cian.
- **[render_youtube.py](file:///Users/yepz/yepzDev/reels/engine/render_youtube.py)**:
  - Pill superior: **`MÓDULO {id} · {Título oficial corto}`**.
  - Etiqueta de tarjetas sin numeración engañosa: **`CONCEPTO CLAVE`**.
  - Helper `build_youtube_3d_intro(...)`: antepone automáticamente un intro **graphics-heavy de 12 s** (clip `{id}_youtube_intro3d.mp4` o tarjeta 3D `hero_01_*.png` con zoompan y fondo desenfocado) con `xfade` de `0.45 s` hacia el cuerpo editorial tranquilo (audio continuo sincronizado). Flag opcional `--no-intro3d`.

### Comando oficial (YouTube — ejecutar solo cuando se autorice)
```bash
python3 engine/render_youtube.py --module <id> --fps 60
```

---

## 3. Estándares Técnicos e Inmutables
- **Reels:** `1080×1920`, `30 fps`, H.264 `yuv420p`, objetivo `8–12 MB`, AAC `48 kHz` estéreo, `+faststart`.
- **Voz:** Edge TTS `es-MX-DaliaNeural` con VTT exacto como reloj maestro.
- **Histórico:** Nunca alterar ni borrar videos ya lanzados (`0.1_*`–`0.3_*`).
