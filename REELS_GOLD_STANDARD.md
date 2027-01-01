# REELS_GOLD_STANDARD.md — Estándar Maestro Definitivo `gold_standard_v3_final` (JóvenesSTEM®)

Especificación final **bloqueada a `60 FPS` permanentes** para **TODOS los Reels (`1080×1920 @ 60 fps`)** y **videos de YouTube (`1920×1080 @ 60 fps`)**.

> **Principio rector:**
> - **Si la narrativa/hook es física o espacial** (ej. `0.4` océano + brújula, `0.6` globo + faro, espacio, planetas, laboratorio), el Acto 1 usa **Super-3D Blender 5.0.1 PBR real** (`1–2` objetos focales, sin madera, sin texto quemado) antes de pasar al cuerpo editorial/Manim.
> - **Si la narrativa/hook es conceptual, matemática o algorítmica** (ej. `0.5` naturaleza dual / sesgo algorítmico), el cuerpo es **100% Manim v0.22.1 (3Blue1Brown)**.
> - **TODOS** los videos comparten exactamente el mismo **HUD prominente**, **márgenes −15%**, **subtítulos fluidos `60 fps`**, **tarjeta YouTube `youtube.com/@jovenesstem`** y **cierre 3D colorido con captura real de `jovenesstem.com`, foto circular de Alberto y los 4 estándares de alineación**.

### Guías gráficas por capítulo
- **CAP 0 (`0.1`–`0.10` · 10 módulos · 20 Reels + 10 YouTube):** [GUIA_GRAFICA_CAP0_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md)
- **CAP 1 (`1.1`–`1.41` · 41 módulos · 82 Reels + 41 YouTube):** [GUIA_GRAFICA_CAP1_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md)
- **Índice estructurado machine-readable:** [gold_guides_cap0_cap1.json](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)
- **Generador reproducible:** [build_gold_guides_cap0_cap1.py](file:///Users/yepz/yepzDev/reels/engine/build_gold_guides_cap0_cap1.py)

---

## 1. Reglas Visuales Inmutables (`gold_standard_v3_final`)

### Reels (`1080×1920 @ 60 fps` permanente)
- **Márgenes −15% (mayor aire vertical):**
  - `.hud-top`: `top: 156px`
  - `.yt-scene`: `padding: 216px 62px 374px`
  - `.cta-scene`: `padding: 216px 46px 344px`
  - `.captions-box`: `bottom: 208px`
  - `.footer-brand`: `bottom: 154px`
- **Header superior prominente:** pill **`MÓDULO {id} · {Título oficial corto}`** (`27 px`, negrita, borde dorado `#facc15`, número en amarillo + título en blanco) + anillo segundero animado (`dur → 0 s`).
- **Subtítulos uniformes de `0.00 s` al final:** **`42–52 px`**, máx. 4 palabras, blanco bold + pill amarillo `#facc15` (`#070b14` ink).
- **Tarjeta YouTube 2.5D (`CLASE COMPLETA`):** incluye **`youtube.com/@jovenesstem`** debajo de `Módulo completo en YouTube`.
- **Cierre CTA 3D oficial (obligatorio en TODOS los Reels):**
  - Ventana 2.5D real de `jovenesstem.com` (`engine/brand_assets/jovenesstem_hero.jpg`) con aura iridiscente multicolor.
  - **Animación de click 3D táctil** (cursor SVG brillante directo al botón `¡Comienza gratis hoy! →`, hundimiento 3D + rebote elástico, 3 ondas expansivas multicolor, 12 chispas radiales, etiqueta **`¡GRATIS! ✨`** y SFX `pop` + `chime`).
  - **Foto circular de Alberto** (`engine/brand_assets/alberto_portrait.jpg`) con anillo degradado amarillo-cian-rosa.
  - **Estándares oficiales en 2 filas:**
    - **`BASADO EN`** → `Bluebook · Alberto Yépiz`
    - **`ALINEADO A`** → `NGSS` · `CSTA K-12` · `SEP CONOCER · EC0049` · `Open Badges 3.0 · W3C`
  - Crédito visual: `jovenesstem.com · creado por yepzhi.com` (**nunca** pronunciar `yepzhi.com` en audio).

### YouTube (`1920×1080 @ 60 fps` permanente)
- **Acto 1 (`0 → 10–15 s`):** Intro 16:9 **100% Manim 3Blue1Brown** ([manim_youtube_generic.py](file:///Users/yepz/yepzDev/reels/engine/scenes/manim_youtube_generic.py), sin Blender) o Super-3D si el guion lo amerita.
- **Acto 2 (`t_intro → t_outro`):** `yt_studio_v9_gold` con `CONCEPTO CLAVE`, storyboards SVG y mascotas exteriores.
- **Subtítulos fluidos 60 fps (karaoke nativo ASS `\kf`):**
  - Cuerpo (`MarginV=175`, arriba del ecualizador): **`76 px`** con barrido suave blanco → `#facc15` + `\move` + `\fad(85,65)` (cero saltos horizontales).
  - Cierre 3D (`MarginV=30`): **`52 px`**.
- **Acto 3 (`t_outro → fin`):** Cierre 16:9 con click 3D colorido ([youtube_cta_3d_builder.py](file:///Users/yepz/yepzDev/reels/engine/youtube_cta_3d_builder.py)) + `youtube.com/@jovenesstem` + foto circular de Alberto + `BASADO EN` / `ALINEADO A` (4 estándares).

---

## 2. Arsenal de 7 Herramientas Open-Source en `yzai-local`
1. **Blender 5.0.1 + MCP for Blender** — Intro **Super-3D PBR** cuando la narrativa es física/espacial (como `0.4` mar y brújula).
2. **Manim Community v0.22.1** (`~/reels/.venv_motion`) — Explicadores vectoriales estilo **3Blue1Brown** (100% cuerpo en guiones conceptuales como `0.5` e intros 16:9 de YouTube).
3. **Video Shotcraft** (`engine/tools/video-shotcraft`) — Tarjeta YouTube 2.5D y showcase real de `jovenesstem.com`.
4. **Lemo-Opuscar** (`engine/tools/lemo-opuscar`) — Estilos cinematográficos en Canvas/WebGL (`lidar-survey`, `blueprint`, `watercolor`, `dark-documentary`).
5. **Rapier 3D** (`engine/tools/rapier_lab`) — Física rígida real determinística (colisiones, gravedad, balanzas, órbitas).
6. **PixelFX v0.3.1** (`engine/tools/pixelfx`) — 244 FX 16-bit en spritesheets PNG (especiales retro/programación).
7. **Librosa 1.0.1** ([librosa_beats.py](file:///Users/yepz/yepzDev/reels/engine/librosa_beats.py)) — Beats/cadencia en todos los Reels.

---

## 3. Reglas de Prohibición
- Cero madera o escritorios realistas.
- Cero imágenes estáticas saturadas de objetos.
- Cero subtítulos pequeños o desiguales entre actos.
- Cero cierres viejos con solo ícono de diploma (siempre el cierre **3D colorido con `jovenesstem.com` real + foto circular + 4 estándares**).
- Nunca pronunciar `yepzhi.com` en el audio.
- Nunca alterar ni borrar el histórico lanzado (`0.1_*`–`0.3_*`).
