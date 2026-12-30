# REELS_GOLD_STANDARD.md — Modelo Oficial `gold_standard_v2` (JóvenesSTEM®)

Arquitectura y flujo de producción oficiales y definitivos para **Reels (`1080×1920` @ `30 fps`)** y **YouTube (`1920×1080`)**.

> **Regla de oro:** **13–15 s de animación 3D REAL y minimalista (limpia, sin subtítulos) → modelo editorial oscuro de cartas → cierre CTA de producción**, con **UNA SOLA capa de HUD, segundero y subtítulos uniformes (`42–52 px`) de `0.00 s` hasta el final**.

---

## 1. Arquitectura Obligatoria en 2 Actos + Cierre (Reels `1080×1920` @ `30 fps`)

### Acto 1 (`0.00 s → 13–15 s`, primeras 1–2 ideas): Animación 3D REAL en Blender 5.0.1
- **Motor:** Blender 5.0.1 (`BLENDER_EEVEE`) en `yzai-local`.
- **Minimalismo estricto:** máximo **1 a 2 objetos 3D protagonistas por plano** (un solo foco visual a la vez).
- **Cámara cinematográfica:** movimiento suave (*Dolly In*, *Tilt*, *Orbit*) con curvas Bezier Ease In-Out y *Depth of Field* sutil.
- **Atmósfera:** oscura, nocturna o futurista limpia (cero piso/escritorio de madera, cero geometría coplanar, cero flicker / z-fighting).
- **Estrictamente prohibido en Acto 1:**
  - Imágenes estáticas (`hero_*.png`) sustituyendo animación 3D.
  - Escenas abarrotadas de muchos objetos (estilo `hero_04_instruments.png`).
  - Primitivas abstractas sin significado narrativo.
  - **Quemar subtítulos ASS o texto dentro del render 3D.**
- **Entregable del Acto 1:** clip limpio de **solo video** guardado en:
  `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4` (`1080×1920`, `30 fps`, H.264 `yuv420p`, **sin texto ni subtítulos**).

### Transición (`~13–15 s`)
- Corte o disolución limpia (`0.22–0.35 s`) sincronizada a la pausa exacta del `.vtt` entre la última frase del Acto 1 y el inicio del Acto 2.

### Acto 2 (`13–15 s → cierre`): Modelo Editorial Oscuro de Cartas (`gold_standard_v2`)
- **Motor:** HyperFrames (`--profile gold_standard_v2`, [dark_editorial_hybrid_builder.py](file:///Users/yepz/yepzDev/reels/engine/dark_editorial_hybrid_builder.py)).
- **Atmósferas oscuras rotativas (`CINEMA_MOODS`):**
  - Apertura / Brújula: `midnight-abyss` (`#17306b → #091229 → #04070f`)
  - Proceso: `blueprint-teal` (`#0e5a6e → #062235 → #030b14`)
  - Comparativa / Leyes: `obsidian-amber` (`#5a3808 → #1f1407 → #070503`)
  - Aplicación / Herramienta: `amethyst-nebula` (`#4c1d95 → #1e103d → #070512`)
  - YouTube: `ruby-indigo` (`#4f1d2e → #170d1f → #05060e`)
  - CTA Final: `cta-cobalt` (`#1d4ed8 → #0f172a → #04070f`)
- **Tarjetas:** estilo *dark-glass* limpias, ilustraciones SVG propias, tipografía legible y máximo 1 idea principal por pantalla.
- **Regla estricta de kickers:**
  - **SIN números de escena** (`03 ·`, `04 ·`, `05 ·`, `06 ·` prohibidos).
  - Solo etiquetas temáticas: `IDEA CLAVE`, `MITO DEL LABORATORIO`, `EL PROCESO`, `CRITERIO`, `HERRAMIENTA REAL`, `LEY CIENTÍFICA`, `EN LA PRÁCTICA`, `CLASE COMPLETA`.
  - Los números **`01`–`04`** se reservan **únicamente** para pasos secuenciales reales (ej.: `01 Observación → 02 Hipótesis → 03 Experimentación → 04 Validación`).
- **Mascotas *edge-peek*:** `v4-bot` (izquierda) y `v4-profe` (derecha) elevadas sobre la zona de subtítulos (`bottom: 515px / 500px`).
- **Tarjeta YouTube (`CLASE COMPLETA`) + Cierre CTA oscuro oficial de producción:**
  - Diploma halo, `Certifícate como JovenSTEM`, `jovenesstem.com ↗`, `@jovenesstem`, badges `Bluebook · Alberto Yépiz / NGSS / CSTA / SEP CONOCER` y `Creado por yepzhi.com`.

---

## 2. Capa Unificada y Subtítulos 100% Idénticos (`0.00 s → fin`)

No debe haber **ningún cambio visual de HUD ni de subtítulos** al pasar del Acto 1 (3D) al Acto 2 (cartas).

- **Composición unificada:** el clip limpio `intro3d_clean.mp4` entra como fondo del Acto 1 dentro de la misma composición HyperFrames (o se compone con una sola capa transparente de HUD + subtítulos desde `0.00 s` hasta `dur`).
- **HUD continuo (`0.00 s → fin`):**
  - **Barra superior de progreso:** `9 px`, gradiente `#facc15 → #38bdf8` (`0% → 100%`).
  - **Pill superior izquierdo (`top: 185px`):** **`MÓDULO {id} · {Título oficial corto}`** (cargado automáticamente desde `public/jsweb_catalog.json`, parte antes de `:`).
  - **Anillo segundero animado (derecha):** cuenta regresiva continua (`dur → 0 s`).
  - **Footer visual:** `jovenesstem.com · creado por yepzhi.com` (nunca pronunciado en voz).
- **Subtítulos cinéticos uniformes (50% más pequeños que los `78–104 px` anteriores):**
  - **Estilo único en todo el video (`0.00 s → fin`):** idéntico al de la sección de cartas — texto blanco bold (`#ffffff`) con sombra nítida y palabra activa resaltada dentro de un pill amarillo `#facc15` con texto `#070b14` (`border-radius: 12px`, `padding: 2px 10px`, escala sutil `1.05`).
  - **Tamaño exacto (reducción 50%):** **`42–52 px`**:
    - `52 px` si el bloque tiene `≤ 12` caracteres.
    - `46 px` si tiene `13–22` caracteres.
    - `42 px` si tiene `> 22` caracteres.
  - **Ritmo y ubicación:** bloques de `3–4` palabras (`max_chars: 26`), centrados en zona segura inferior (`bottom: 245px`, libre de la UI de Reels/TikTok).
  - **Prohibido mezclar subtítulos ASS distintos en el Acto 1.**

---

## 3. Flujo de Trabajo Estándar para TODOS los Reels (`0.4_reel1`, `0.4_reel2`, `0.5+`)

Cada nuevo Reel sigue exactamente estas **5 fases** en orden:

1. **Fase 1 — Guion, Voz y Reloj Maestro**
   - Generar `audio.mp3` y `audio.vtt` con Edge TTS (`es-MX-DaliaNeural`).
   - Verificar que `yepzhi.com` **nunca** aparezca en el guion hablado (solo crédito visual).
   - Leer el `.vtt` para fijar el punto exacto de corte `t_split` del Acto 1 (**entre `13` y `15 s`**, en pausa natural de frase) y `t_cta`.

2. **Fase 2 — Guion Visual Minimalista + Render 3D Limpio (Acto 1)**
   - Diseñar **2 planos 3D minimalistas** (1–2 objetos reales cada uno, reutilizando `engine/assets/models/hero_props.blend` o scripts `engine/scenes/*.py`, cero clutter, cero madera).
   - Renderizar en Blender 5.0.1 (`BLENDER_EEVEE`, `1080×1920`, `30 fps`) **sin texto, sin HUD y sin subtítulos**.
   - Guardar en `engine/assets/intros/{id}_reel{n}_intro3d_clean.mp4`.

3. **Fase 3 — Composición Unificada en HyperFrames + Heavy SFX**
   - Ensamblar en [dark_editorial_hybrid_builder.py](file:///Users/yepz/yepzDev/reels/engine/dark_editorial_hybrid_builder.py) (`--profile gold_standard_v2`):
     - Fondo `0 → t_split`: `intro3d_clean.mp4`
     - Fondo `t_split → t_cta`: tarjetas oscuras *dark-glass* (`CINEMA_MOODS`, kickers sin números engañosos, SVGs propios)
     - Fondo `t_cta → dur`: cierre CTA oscuro oficial
     - Capa única `0.00 s → dur`: barra superior, HUD `MÓDULO {id} · {Título oficial corto}`, anillo segundero, mascotas *edge-peek*, footer y **subtítulos uniformes `42–52 px`**
   - Mezclar voz broadcast + música ambient con *sidechain ducking* + SFX sincronizados a `48 kHz` estéreo con [sfx_engine.py](file:///Users/yepz/yepzDev/reels/engine/sfx_engine.py).

4. **Fase 4 — Auditoría Visual Obligatoria (Contact Sheet)**
   - Extraer cuadros clave (Acto 1 plano 1 y plano 2, transición 3D→cartas, cada carta del Acto 2, YouTube y CTA).
   - Revisar visualmente antes de aprobar:
     - ¿Hay solo 1–2 objetos protagonistas en el 3D (cero clutter, cero madera)?
     - ¿Cero parpadeos/z-fighting?
     - ¿Los subtítulos son **100% iguales en estilo y tamaño (`42–52 px`)** desde el segundo `0` hasta el final?
     - ¿No hay texto cortado ni números de escena engañosos?

5. **Fase 5 — Entrega y Compresión Final**
   - Exportar `exportar/{id}_reel{n}.mp4`: `1080×1920`, `30 fps`, H.264 `yuv420p`, peso objetivo **`8–12 MB`**, AAC `48 kHz` estéreo, `+faststart`.

### Comando de referencia (Reels)
```bash
python3 engine/render_reel.py --script exportar/<id>_reel<n>.json --engine hyperframes --fps 30 --profile gold_standard_v2
```

---

## 4. Transferencia al Generador de YouTube (`1920×1080` — `yt_studio_v9_gold`)

El generador de YouTube adopta el mismo principio de diseño en formato horizontal:
- **Intro (`12–15 s`):** animación 3D REAL y minimalista (1–2 objetos focales, sin texto quemado ni imágenes estáticas abarrotadas).
- **Cuerpo (`12–15 s → fin`):** diseño editorial oscuro tranquilo en [youtube_hyperframes_builder.py](file:///Users/yepz/yepzDev/reels/engine/youtube_hyperframes_builder.py) y [render_youtube.py](file:///Users/yepz/yepzDev/reels/engine/render_youtube.py) — GSAP local (cero CDN), pill **`MÓDULO {id} · {Título oficial corto}`**, etiqueta `CONCEPTO CLAVE` (sin numeración engañosa) y solo 2 mascotas exteriores (`Profe STEM` izq. + `Bot Tutor IA` der.).
- **Estado:** **mantener sin renderizar** hasta que el usuario lo autorice explícitamente.

```bash
python3 engine/render_youtube.py --module <id> --fps 60
```

---

## 5. Reglas Inmutables
- **Histórico intacto:** nunca alterar ni borrar videos ya lanzados (`0.1_*`–`0.3_*`).
- **Orden secuencial:** respetar la secuencia de publicación (`0.4_reel1 → 0.4_reel2 → 0.5_reel1 → ...`).
- **Crédito visual:** `yepzhi.com` aparece únicamente en pantalla (`creado por yepzhi.com`), **nunca** se pronuncia en el audio.
- **Limpieza:** cero madera, cero imágenes saturadas de objetos, cero subtítulos duplicados o desiguales entre actos.
