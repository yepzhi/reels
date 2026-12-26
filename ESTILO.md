# ESTILO.md — Hoja de Estilo Viral (Yepzhi Reels · JSweb)

## 1. Formato técnico
- Resolución: 1080×1920 (9:16 vertical)
- Cuadros por segundo: 30 fps
- Duración objetivo: 42–58 segundos (110–145 palabras)
- Codec: H.264 (libx264, crf 20, yuv420p) + AAC 128 kbps

## 2. Identidad visual (stemOS Daylight Aurora)
- Fondo base: #f3f7fc con auroras suaves sky (#0ea5e9), indigo (#6366f1) y emerald (#10b981)
- Tarjetas: cristal esmerilado blanco rgba(255,255,255,0.88), borde fino rgba(15,23,42,0.12)
- Tipografía titular / hook: Outfit ExtraBold, texto #0f172a
- Tipografía subtítulos: Inter Bold, máximo 3–4 palabras por bloque, palabra activa resaltada en #0284c7

## 3. Ritmo y transiciones (HyperFrames + FFmpeg)
- 0–3s (Hook): entrada rápida (spring 220ms) + pregunta o dato contraintuitivo
- Cambio visual cada 2.5–4.0 segundos (zoom suave 1.0 → 1.06, tarjeta de concepto o diagrama)
- Cierre (últimos 4s): llamada a la acción clara hacia jovenesstem.com / stemos.org

## 4. Audio y voz (Edge TTS + Whisper)
- Voz principal: es-MX-DaliaNeural (rate +6%) o es-MX-JorgeNeural (rate +4%)
- Subtítulos sincronizados desde Whisper (--language es)
- Música de fondo opcional a -20 dB respecto a la voz
