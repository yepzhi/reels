# ESTILO.md

## 🎯 Objetivo
Guía de estilo técnica y creativa para la producción de Reels educativos STEM (Ciencia, Tecnología, Ingeniería, Matemáticas) de **45-60 segundos**. El objetivo es maximizar la retención mediante un ritmo visual alto, claridad conceptual y una narrativa estructurada.

---

## 1. Formato Técnico y Configuración de Salida

*   **Resolución:** 1080x1920 px (Full HD Vertical).
*   **Relación de Aspecto:** 9:16.
*   **Frame Rate:** 30 fps (estándar para redes sociales, optimiza tamaño sin perder fluidez).
*   **Códec de Video:** H.264 (MP4).
*   **Códec de Audio:** AAC-LC, 48kHz, 128-192 kbps.
*   **Herramientas de Procesamiento:**
    *   Generación/Edición: FFmpeg.
    *   Subtitulado/Transcripción: Whisper.
    *   Voz en off: Edge TTS (Microsoft Azure).

---

## 2. Estructura Narrativa y Hook (0-3s)

El primer tercio de segundo es crítico. No se permite introducción lenta.

*   **0s - 1s: Gancho Visual (Visual Hook)**
    *   Mostrar el resultado final impactante o el error común inmediatamente.
    *   *Ejemplo:* Una reacción química explosiva, un código fallando, o un gráfico matemático complejo.
*   **1s - 3s: Gancho Verbal (Verbal Hook)**
    *   Frase corta, directa y provocativa.
    *   *Estructura:* "¿Sabías que [dato contraintuitivo]? Hoy te explico por qué [solución]."
    *   *Voz:* Edge TTS debe usar una voz enérgica, clara y rápida (velocidad +10% a +20%).

---

## 3. Ritmo de Cortes y Transiciones (HyperFrames)

Basado en el análisis de los reels de referencia, se establece un ritmo dinámico pero no caótico.

*   **Duración Total del Reel:** 45-60 segundos.
*   **Cortes por Segundo (Ritmo):**
    *   Promedio objetivo: **1 corte cada 4-6 segundos** (similar a `Video-26512.mp4` con ~5.8s promedio).
    *   *Evitar:* Cortes cada 0.7s (demasiado rápido, causa fatiga visual) o quedarse en plano fijo por más de 10s (pérdida de atención).
*   **Tipos de Transición:**
    *   **Cortes Directos (Hard Cuts):** 80% del video. Mantienen el ritmo.
    *   **Zoom In/Out (Ken Burns Effect):** Implementado vía FFmpeg para enfatizar detalles técnicos.
    *   **Transiciones Suaves (Dissolve):** Solo al cambiar de concepto mayor (ej. de teoría a práctica).
*   **Regla de los "HyperFrames":**
    *   Cada frame debe contener una nueva información visual o un cambio de ángulo.
    *   No dejar "tiempo muerto" visual.

---

## 4. Tipografía y Subtítulos Dinámicos

Los subtítulos no son opcionales; son el 70% de la experiencia de consumo.

*   **Fuente:** Sans-serif, gruesa y legible (ej. Montserrat Bold, Roboto Black).
*   **Posición:** Centro-inferior (zona segura, evitando la UI de Instagram/TikTok).
*   **Estilo Visual:**
    *   Fondo semitransparente negro (opacidad 50%) detrás del texto para contraste.
    *   Palabras clave resaltadas en color (Amarillo #FFD700 o Azul Eléctrico #00FFFF).
*   **Animación:**
    *   Aparecen palabra por palabra o frase por frase.
    *   Sincronización exacta con la salida de audio de Edge TTS.
*   **Herramienta:** Whisper para generar el `.srt` preciso, luego procesado con FFmpeg/ass para aplicar estilos.

---

## 5. Mezcla de Audio y Voz (Edge TTS)

*   **Voz en Off (Narrador):**
    *   Usar Edge TTS con voz masculina/femenina neutra y profesional (ej. `es-ES-AlvaroNeural` o `es-MX-DaliaNeural`).
    *   Velocidad: 1.1x - 1.2x para mantener dinamismo.
    *   Pausas estratégicas: 0.5s después de cada punto clave.
*   **Música de Fondo:**
    *   Género: Lo-fi hip hop, synthwave suave o música electrónica minimalista.
    *   Volumen: -15dB a -20dB respecto a la voz.
    *   *Regla:* La música debe bajar automáticamente (ducking) cuando hay voz.
*   **Efectos de Sonido (SFX):**
    *   Añadir sonidos sutiles en cada corte visual (whoosh, click, pop) para reforzar la percepción de movimiento.
    *
