# REELS_GOLD_STANDARD.md — Estándar Maestro Multi-Motor `gold_standard_v3` (JóvenesSTEM®)

Arquitectura y matriz de selección de las **7 herramientas open-source** instaladas en `yzai-local` para **TODOS los Reels futuros (CAP 0–6 · `1080×1920 @ 30 fps`)** y **videos de YouTube (`1920×1080 @ 30 fps`)**.

> **Principio rector:** **Elegir el motor visual que mejor explica cada guion**, manteniendo una identidad unificada: **HUD oficial `MÓDULO {id} · {Título oficial corto}`**, barra de progreso superior, anillo segundero (Reels), **subtítulos uniformes (`42–52 px` Reels · `54 px` YouTube) de `0.00 s` al final**, audio broadcast `48 kHz` con **beats de `Librosa`** y cierre CTA oficial.

### Guías gráficas por capítulo
- **CAP 0 (`0.1`–`0.10` · 10 módulos · 20 Reels + 10 YouTube):** [GUIA_GRAFICA_CAP0_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md)
- **CAP 1 (`1.1`–`1.41` · 41 módulos · 82 Reels + 41 YouTube):** [GUIA_GRAFICA_CAP1_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md)
- **Índice estructurado machine-readable:** [gold_guides_cap0_cap1.json](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)
- **Generador reproducible:** [build_gold_guides_cap0_cap1.py](file:///Users/yepz/yepzDev/reels/engine/build_gold_guides_cap0_cap1.py)

---

## 1. Arsenal de 7 Herramientas Open-Source en `yzai-local`

| # | Herramienta | Ubicación en `yzai-local` | Cuándo se usa según el guion | Rol en la producción |
|---|---|---|---|---|
| 1 | **Manim Community v0.22.1** | `~/reels/.venv_motion` | Ecuaciones, demostraciones, gráficas, flujos lógicos, vectores, relatividad, `E=mc²`, ciclos y árboles de decisión. | Explicador vectorial estilo **3Blue1Brown** (alta claridad conceptual). |
| 2 | **Lemo-Opuscar** | `~/reels/engine/tools/lemo-opuscar` | Narrativas documentales, historia científica, biografías, clima, espacio y ecología (`lidar-survey`, `blueprint`, `watercolor`, `dark-documentary`, `oscilloscope-math`, `ink-wash`). | Estética cinematográfica en HTML5 `<canvas>` / WebGL para que cada capítulo tenga personalidad propia. |
| 3 | **Blender 5.0.1 + MCP for Blender** | `blender` + `~/reels/engine/tools/mcp-for-blender` | Escenas **3D PBR reales** (océano, luna NASA, brújula, planetas, agujeros negros, matraces, telescopios). `mcp-for-blender` disponible para prototipado interactivo cuando se edite en escritorio. | Acto 1 cinematográfico minimalista (**1–2 objetos focales, cero madera, cero ASS quemados**). |
| 4 | **Video Shotcraft** | `~/reels/engine/tools/video-shotcraft` | Promos de producto, demos de UI real, cierres con `jovenesstem.com`, Tutor IA Socrático y certificados en **2.5D con perspectiva**. | Planos 2.5D (`perspective(1300px) rotateX/Y`) y capturas reales animadas. |
| 5 | **React Three Rapier / Rapier3D** | `~/reels/engine/tools/rapier_lab` | Colisiones, gravedad, balanzas, baricentros, microgravedad, velocidad de escape, órbitas y presión física. | Simulación de **cuerpos rígidos real** pre-calculada determinísticamente para `Three.js` / HyperFrames. |
| 6 | **PixelFX v0.3.1 (244 FX)** | `~/reels/engine/tools/pixelfx` | Especiales retro/gamer, programación, algoritmos, CAP 5, o ganchos de energía/electricidad con estética **16-bit** (`image-rendering: pixelated`). | Spritesheets PNG transparentes reales (`holy/heal-aoe`, `fire/flame-pillar`, `lightning/tesla-coil`, etc.). |
| 7 | **Librosa 1.0.1** | `~/reels/.venv_motion` + [librosa_beats.py](file:///Users/yepz/yepzDev/reels/engine/librosa_beats.py) | **Transversal en TODOS los Reels.** | Detecta cadencia rítmica/beats para clavar pulsos de luz, transiciones y micro-SFX (sin tapar la voz). |

---

## 2. Reglas de Identidad Visual (Inmutables en TODOS los motores)

### Reels (`1080×1920 @ 30 fps`)
- **Barra superior (`9 px`):** `#facc15 → #38bdf8` (o paleta acorde en estilos editoriales claros como `watercolor`).
- **HUD superior (`top: 185px`):** pill **`MÓDULO {id} · {Título oficial corto}`** + anillo segundero animado (`dur → 0 s`).
- **Subtítulos uniformes de `0.00 s` al final (50% más pequeños):** **`42–52 px`**, 3–4 palabras (`max_chars: 26`), blanco bold + pill amarillo `#facc15` (`#070b14` ink; o tinta + bermellón en `watercolor`), ubicados en `bottom: 245px`.
- **Prohibido:** quemar subtítulos ASS distintos en Blender/Manim, usar imágenes estáticas saturadas de objetos (`hero_04_instruments.png`), pisos/escritorios de madera o numeración engañosa en kickers (`01–04` solo para pasos reales secuenciales).
- **Footer visual:** `jovenesstem.com · creado por yepzhi.com` (**nunca** pronunciado en audio).
- **Cierre:** tarjeta YouTube (`CLASE COMPLETA`) + CTA oscuro `Certifícate como JovenSTEM` · `jovenesstem.com ↗` · `Bluebook · Alberto Yépiz / NGSS / CSTA / SEP CONOCER` · `Creado por yepzhi.com`.

### YouTube (`1920×1080 @ 30 fps`)
- **Acto 1 (`0 → 12–16 s`, corte en pausa natural del `.vtt`):** Intro 3D real **16:9** limpia (`engine/scenes/yt_intro3d_generic.py` + `engine/render_intro_youtube.py`), 1–2 objetos por plano, sin texto quemado.
- **Acto 2 (`t_intro → fin`):** `yt_studio_v9_gold` con panel izq. (`CONCEPTO CLAVE`, sin números engañosos), panel der. (storyboards SVG en `engine/youtube_storyboards/{id}.json`), 2 mascotas exteriores y **subtítulos uniformes `54 px` de `0.00 s` al final**.
- **Audio:** Edge TTS `es-MX-DaliaNeural` (`+6%`), AAC `48 kHz` estéreo `192 kbps`, `+faststart`.

---

## 3. Flujo de Trabajo Estándar en 5 Fases
1. **Guion, Voz y Beats (`Librosa`):** Edge TTS `es-MX-DaliaNeural` + `.vtt` exacto + `engine/librosa_beats.py`. Confirmar que `yepzhi.com` no esté en el audio.
2. **Selección de Motor según el Guion:** consultar la asignación en `GUIA_GRAFICA_CAP0_GOLD.md` / `GUIA_GRAFICA_CAP1_GOLD.md` (o `gold_guides_cap0_cap1.json`).
3. **Render de Capa Visual + Composición HyperFrames:** renderizar escena principal (Manim / Lemo Canvas / PixelFX / Rapier / Blender+Shotcraft) y componer bajo **una sola capa continua de HUD, segundero y subtítulos uniformes**.
4. **Auditoría Visual Obligatoria (Contact Sheet 4×2):** verificar legibilidad, cero pantallas negras/clipping/flicker y subtítulos idénticos de principio a fin.
5. **Entrega Final:** `exportar/{id}_reel{n}.mp4` (`6–12 MB`, `1080×1920`, `30 fps`, H.264 `yuv420p`, AAC `48 kHz`, `+faststart`).

---

## 4. Comandos Rápidos
```bash
# 6 demos comparativas de 0.5_reel1 (una por motor/efecto)
python3 engine/render_05_reel1_demos.py

# Render estándar gold_standard_v2 (Reels y YouTube)
python3 engine/render_reel.py --script exportar/<id>_reel<n>.json --engine hyperframes --fps 30 --profile gold_standard_v2
python3 engine/render_youtube.py --module <id> --fps 30
```

## 5. Reglas Inmutables
- Nunca alterar ni borrar el histórico lanzado (`0.1_*`–`0.3_*`).
- Respetar el orden secuencial de publicación.
- Nunca pronunciar `yepzhi.com` en el audio (solo crédito visual).
