# REELS_GOLD_STANDARD.md — Estándar Maestro Definitivo `gold_standard_v2` (JóvenesSTEM®)

Arquitectura y flujo de producción oficiales para **TODOS los Reels futuros (CAP 0–6 · `1080×1920 @ 30 fps`)** y **videos de YouTube (`1920×1080 @ 30 fps`)**.

> **Regla de oro:** **13–15 s de animación 3D REAL y minimalista (limpia, sin subtítulos) → modelo editorial oscuro de cartas → cierre CTA de producción**, con **UNA SOLA capa de HUD, barra de progreso y subtítulos uniformes de `0.00 s` hasta el final**.

### Guías gráficas por capítulo (`gold_standard_v2`)
- **CAP 0 (10 módulos · `0.1`–`0.10` · 20 Reels + 10 YouTube):** [GUIA_GRAFICA_CAP0_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP0_GOLD.md)
- **CAP 1 (41 módulos · `1.1`–`1.41` · 82 Reels + 41 YouTube):** [GUIA_GRAFICA_CAP1_GOLD.md](file:///Users/yepz/yepzDev/reels/docs/GUIA_GRAFICA_CAP1_GOLD.md)
- **Índice estructurado machine-readable (consumido por Blender 16:9 y builders):** [gold_guides_cap0_cap1.json](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json)
- **Generador reproducible:** [build_gold_guides_cap0_cap1.py](file:///Users/yepz/yepzDev/reels/engine/build_gold_guides_cap0_cap1.py)

---

## 1. Arquitectura Oficial para Reels (`1080×1920 @ 30 fps`)

### Acto 1 (`0.00 s → 13–15 s`, primeras 1–2 ideas): Animación 3D REAL en Blender 5.0.1
- **Motor:** Blender 5.0.1 (`BLENDER_EEVEE`) en `yzai-local`.
- **Minimalismo estricto:** máximo **1 a 2 objetos 3D protagonistas por plano** (un solo foco visual).
- **Cámara cinematográfica:** *Dolly In*, *Tilt* o *Orbit* con curvas Bezier Ease In-Out y *Depth of Field* sutil.
- **Atmósfera:** oscura, nocturna o futurista limpia (cero piso/escritorio de madera, cero geometría coplanar, cero flicker / z-fighting).
- **Prohibido en Acto 1:** imágenes estáticas (`hero_*.png`), escenas saturadas de objetos, primitivas sin significado y **subtítulos ASS quemados dentro del render 3D**.
- **Entregable limpio:** `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4` (`1080×1920`, `30 fps`, H.264 `yuv420p`, solo video).

### Transición (`~13–15 s`)
- `xfade` limpio (`0.24 s`) sincronizado a la pausa exacta del `.vtt`.

### Acto 2 (`13–15 s → cierre`): Cartas Editoriales Oscuras en HyperFrames (`gold_standard_v2`)
- **Motor:** [dark_editorial_hybrid_builder.py](file:///Users/yepz/yepzDev/reels/engine/dark_editorial_hybrid_builder.py) (`--profile gold_standard_v2`).
- **Atmósferas oscuras rotativas (`CINEMA_MOODS`):** `midnight-abyss`, `blueprint-teal`, `obsidian-amber`, `amethyst-nebula`, `ruby-indigo`, `cta-cobalt`.
- **Tarjetas:** *dark-glass* limpias, SVGs propios y máximo 1 idea principal por pantalla.
- **Kickers estrictamente SIN números de escena engañosos:** `IDEA CLAVE`, `MITO DEL LABORATORIO`, `EL PROCESO`, `CRITERIO`, `HERRAMIENTA REAL`, `LEY CIENTÍFICA`, `EN LA PRÁCTICA`, `CLASE COMPLETA`. Los números **`01`–`04`** se reservan únicamente para pasos secuenciales reales.
- **Mascotas *edge-peek*:** `v4-bot` (izq.) y `v4-profe` (der.) sobre la zona de subtítulos (`bottom: 515px / 500px`).
- **Cierre CTA oficial de producción:** `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `@jovenesstem`, badges `Bluebook · Alberto Yépiz / NGSS / CSTA / SEP CONOCER`, `Creado por yepzhi.com`.

### Capa unificada y subtítulos de Reels (`0.00 s → fin`)
- `intro_hud.mov` (ProRes 4444 alpha) sobre el Acto 1 3D + mismo CSS exacto en Acto 2.
- **Barra superior (`9 px`):** `#facc15 → #38bdf8` (`0% → 100%`).
- **HUD superior (`top: 185px`):** pill dorado **`MÓDULO {id} · {Título oficial corto}`** + anillo segundero animado (`dur → 0 s`).
- **Subtítulos uniformes (50% más pequeños):** **`42–52 px`** (`52 px` ≤ 12 chars · `46 px` 13–22 chars · `42 px` > 22 chars), 3–4 palabras (`max_chars: 26`), blanco bold con pill amarillo `#facc15` y texto `#070b14` en `bottom: 245px`.
- **Footer visual:** `jovenesstem.com · creado por yepzhi.com` (nunca pronunciado en audio).

```bash
python3 engine/render_reel.py --script exportar/<id>_reel<n>.json --engine hyperframes --fps 30 --profile gold_standard_v2
```

---

## 2. Arquitectura Oficial para YouTube (`1920×1080 @ 30 fps` — `gold_standard_v2`)

La misma lógica exacta de Reels trasladada a formato horizontal widescreen:

### Acto 1 (`0.00 s → 12–16 s`, corte en pausa natural del `.vtt`): Intro 3D REAL 16:9 limpia
- **Motor:** [yt_intro3d_generic.py](file:///Users/yepz/yepzDev/reels/engine/scenes/yt_intro3d_generic.py) + [render_intro_youtube.py](file:///Users/yepz/yepzDev/reels/engine/render_intro_youtube.py).
- **Resolución:** `1920×1080` nativo 16:9, `30 fps`, `16 TAA`, Lanczos upscale + bloom sutil + vignette.
- **Diseño:** 2 planos minimalistas (1–2 objetos reales cada uno, leídos automáticamente de [gold_guides_cap0_cap1.json](file:///Users/yepz/yepzDev/reels/engine/gold_guides_cap0_cap1.json); módulo `0.4` con océano nocturno + luna NASA + brújula de latón dedicados). CERO madera, CERO clutter, CERO PNGs estáticos abarrotados, **CERO texto quemado**.
- **Entregable limpio:** `engine/assets/intros/{id}_youtube_intro3d_clean.mp4`.

### Transición (`xfade 0.45 s`)
- Empalme suave sincronizado a la pausa de oración más cercana a `14 s` (en rango `12–16 s`).

### Acto 2 (`t_intro → fin`): Estudio editorial oscuro `yt_studio_v9_gold`
- **Motor:** [youtube_hyperframes_builder.py](file:///Users/yepz/yepzDev/reels/engine/youtube_hyperframes_builder.py) + [render_youtube.py](file:///Users/yepz/yepzDev/reels/engine/render_youtube.py).
- **Panel izquierdo:** tarjetas rotativas de `CONCEPTO CLAVE` (sin números engañosos), distribuidas exclusivamente de `t_intro → fin` (nunca flotan sobre la intro 3D).
- **Panel derecho:** guiones gráficos SVG sincronizados (`engine/youtube_storyboards/{id}.json`, estampados con `"visual_profile": "gold_standard_v2"`).
- **Mascotas exteriores limpias:** `Profe STEM` (izq.) y `Bot Tutor IA` (der.) + ecualizador discreto de 16 barras.

### Capa unificada y subtítulos de YouTube (`0.00 s → fin`)
- **Pill superior izquierdo continuo:** **`MÓDULO {id} · {Título oficial corto}`**.
- **Barra superior de progreso continua (`#facc15`).**
- **Subtítulos uniformes `54 px` (de `0.00 s` al final):** Noto Sans Bold blanco con contorno limpio y palabra activa en amarillo `#facc15`, idénticos sobre la intro 3D y sobre las cartas oscuras.
- **Audio:** Edge TTS `es-MX-DaliaNeural` (`+6%`), AAC `48 kHz` estéreo `192 kbps`, `+faststart`.

### Comandos manuales (YouTube — no se renderiza automáticamente)
```bash
# Desde UI local: http://yzai.local:8790/local -> botón YouTube (ya usa gold_standard_v2 @ 30fps)
# O por CLI directo en yzai-local:
cd ~/reels && source .venv/bin/activate
python3 engine/render_youtube.py --module 0.4 --fps 30

# Opcional: pre-renderizar solo el intro 3D 16:9 limpio de un módulo
python3 engine/render_intro_youtube.py --module 0.4 --fps 30 --duration 14.5
```

---

## 3. Flujo de Trabajo Estándar en 5 Fases (Reels `0.5+` y futuros)
1. **Guion, Voz y Reloj Maestro:** Edge TTS (`es-MX-DaliaNeural`) + `.vtt` exacto; fijar `t_split` (`13–15 s`) y `t_cta`. Verificar que `yepzhi.com` no esté en el texto hablado.
2. **Intro 3D Minimalista Limpia:** 2 planos de 1–2 objetos reales (consultar `GUIA_GRAFICA_CAP0_GOLD.md` / `GUIA_GRAFICA_CAP1_GOLD.md`), render `1080×1920 @ 30 fps` sin texto → `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4`.
3. **Composición Unificada + Heavy SFX:** HyperFrames `gold_standard_v2` (`intro_hud.mov` transparente + cartas oscuras + `sfx_engine.py` `48 kHz`).
4. **Auditoría Visual (Contact Sheet 4×2):** confirmar 1–2 objetos 3D, cero madera/flicker, subtítulos 100% uniformes de `0.00 s` al final y cero texto cortado.
5. **Entrega Final:** `exportar/{id}_reel{n}.mp4` (`8–12 MB`, `1080×1920`, `30 fps`, H.264 `yuv420p`, AAC `48 kHz`, `+faststart`).

---

## 4. Reglas Inmutables
- **Histórico intacto:** nunca alterar ni borrar videos ya lanzados (`0.1_*`–`0.3_*`).
- **Orden secuencial:** respetar la secuencia de publicación (`0.4 → 0.5 → ...`).
- **Crédito visual:** `yepzhi.com` aparece únicamente en pantalla, **nunca** en audio.
- **Limpieza:** cero madera, cero imágenes saturadas de objetos, cero subtítulos desiguales entre actos.
