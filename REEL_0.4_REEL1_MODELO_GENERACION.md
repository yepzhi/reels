# Reel 0.4 · Reel 1 — Modelo visual y guía de render

**Uso:** guía operativa para Antigravity y referencia visual del tryout de `0.4 Reel 1` solamente. La fuente de verdad de la locución sigue siendo el guion `module_id=0.4, slot=1` en `public/prefilled_scripts_all.json`. La entrada de render preparada está en `exportar/0.4_reel1.json`; el storyboard conectado al generador está en `engine/youtube_storyboards/0.4.json`.

## 1. Diagnóstico del render anterior

- La guía global empuja el Reel a estética oscura, VFX/3D pesado y brillos. Eso no coincide con la referencia adjunta, que se entiende por su espacio claro, colores pastel, tipografía grande, tarjetas tipo interfaz y microanimaciones limpias.
- El storyboard anterior de `0.4.json` introducía causalidad, Pasteur, leyes científicas y campo laboral. Esos conceptos no se explican en la locución del Reel 1; por eso las imágenes se sentían desconectadas y cargadas.
- Las tarjetas genéricas y los íconos aislados no enseñan una secuencia. Este Reel necesita una sola metáfora visual continua: **brújula → pasos conectados → distinguir apariencia de comprobación → continuar aprendiendo**.
- La voz enumera observación, hipótesis, experimentación y validación, pero no desarrolla sus definiciones. El gráfico debe aclarar el orden y la relación entre los pasos sin inventar explicaciones largas ni datos.

## 2. Dirección de arte aprobada para el tryout

### Concepto

**“Tu brújula para pensar con claridad”**. Juvenil, editorial y didáctico. La energía viene de las formas, el color, el movimiento y los ejemplos visuales; no de acelerar los cortes ni saturar la pantalla.

### Paleta clara

| Uso | Color | Hex |
|---|---|---|
| Fondo principal | Marfil frío | `#F7F8FC` |
| Texto principal | Tinta | `#172033` |
| Azul de orientación y enlaces | Azul vivo | `#4F7DF3` |
| Coral para preguntas o contraste | Coral | `#FF6B5E` |
| Verde agua para prueba/validación | Menta | `#35B89A` |
| Acento cálido | Mandarina | `#FF9A4D` |
| Acento secundario ocasional | Violeta | `#9A77E8` |
| Superficie de tarjeta | Blanco | `#FFFFFF` |

Usar fondos blancos o marfil con gradientes muy suaves azul cielo/coral. Mantener el texto en tinta oscura. Reservar cada acento para una función y evitar usar los seis colores a la vez. Evitar glow neón, fondos negros dominantes, oro metálico, ruido y sombras duras.

### Tipografía y composición

- Sans serif redondeada y legible, por ejemplo **Nunito Sans** o **Inter**; usar una sola familia con pesos 600–800.
- Titulares de 64–86 px en lienzo 1080×1920; texto secundario 34–44 px. En tarjetas no superar dos líneas de texto.
- Márgenes laterales de 84 px como mínimo. Mantener textos importantes entre `y=220` y `y=1450`; reservar la franja inferior para subtítulos y la interfaz social.
- Esquinas de tarjetas de 28–40 px, borde tenue, sombra difusa corta y elevación moderada. El fondo puede llevar puntos diminutos o formas orgánicas de baja opacidad, nunca ruido que compita con el gráfico.
- Una idea principal por composición. El arte explica; los subtítulos acompañan y no repiten una segunda explicación extensa.

## 3. Gramática de movimiento

- **Entrada de elementos:** fade + desplazamiento de 16–28 px, 280–420 ms, easing `power2.out` o `power3.out`.
- **Énfasis:** escala suave `0.96 → 1`, 220–320 ms. Sin rebotes elásticos grandes ni temblor.
- **Diagrama:** dibujar la ruta primero; después iluminar cada nodo en sincronía con la palabra narrada. Mantener visibles los pasos anteriores para que se entienda el orden.
- **Cambio de escena:** match cut de forma/color o wipe corto de 350–550 ms. Usar zoom-through solo una vez, desde la brújula al diagrama. Evitar transiciones distintas en cada corte.
- **Ritmo:** sostener cada idea el tiempo necesario para leerla. Buscar cambios de estado visual cada 1.5–2.5 s dentro de una escena, y cambios de composición solo cuando cambia el concepto. No imponer un corte fijo por segundo.
- **Progreso:** una cápsula fina y persistente en la parte superior, con número/avance discreto. Debe ayudar a seguir el Reel sin convertirse en contenido protagonista.
- **Accesibilidad:** movimiento suave y sin flashes; contraste alto entre texto y fondo. No comunicar un estado solo por color: acompañar con icono, palabra o forma.

## 4. Secuencia del Reel 1

Los límites temporales se calculan desde el VTT real de Edge TTS. Los rangos siguientes son objetivos de montaje y deben ajustarse a las frases exactas del audio, nunca retrasar o adelantar el significado respecto de la voz.

| Beat | Parte de la voz | Visual que enseña | Movimiento / salida |
|---|---|---|---|
| 1 · Incertidumbre | “Imagina pararte frente a un océano a medianoche… dónde empieza el cielo” | Campo claro con dos capas curvas azul cielo que se mezclan en un horizonte ambiguo. Texto corto: **“¿Dónde termina?”** | Una ola suave revela la pregunta. Mantener el plano para leer. |
| 2 · La brújula | “Pero alguien pone una brújula en tu mano… en qué dirección avanzar” | Brújula ilustrada, simple y amable; la aguja deja una ruta azul. Texto: **“No te da el destino. Te da dirección.”** | Acercamiento lento a la aguja; su ruta se prolonga y se convierte en la línea del diagrama siguiente. |
| 3 · El proceso | “esa brújula es el método científico… observación, hipótesis, experimentación y validación” | Cuatro nodos conectados en este orden: **Observación → Hipótesis → Experimentación → Validación**. Cada nodo tiene un icono distinto y un verbo corto. | Activar cada nodo justo al oírlo. Mantener el diagrama completo visible al final; insinuar retorno al inicio con una flecha sutil. |
| 4 · Criterio | “separa lo que solo parece cierto de lo que realmente podemos comprobar” | Dos tarjetas: **“Parece”** con una burbuja de afirmación y **“Se comprueba”** con checklist/instrumento. La segunda aparece después, como respuesta a la primera. | Wipe de izquierda a derecha. No añadir cifras ni afirmar que una hipótesis ya fue demostrada. |
| 5 · Herramienta, no ritual | “No es un ritual aburrido… no perderse en la oscuridad de los rumores y suposiciones” | Un cuaderno rígido se transforma en una ruta clara que atraviesa burbujas desordenadas y llega a una pregunta comprobable. | Las burbujas se ordenan; el fondo toma un poco más de contraste, pero sigue siendo claro. No pasar a una estética oscura completa. |
| 6 · YouTube | “Escucha este módulo completo en YouTube” | Tarjeta tipo reproductor con icono de YouTube y rótulo **“Módulo completo”**. | Entrada sencilla, un solo acento coral. Mantener legible y no simular interfaz real de YouTube. |
| 7 · CTA | “Valida lo que aprendiste hoy y certifícate como JovenSTEM… jovenesstem.com” | Tarjeta final con distintivo/certificado ilustrativo, **“Certifícate como JovenSTEM”**, tutor de IA gratis y URL. | Progreso llega a 100%; salida limpia. No añadir logos que no estén disponibles en el proyecto. |

### Reglas didácticas para los gráficos

1. La ruta siempre conserva el orden de los cuatro pasos. No intercambiar hipótesis y experimentación.
2. “Validación” representa revisar evidencia; no usar un sello de “verdad absoluta”.
3. La comparación visual es **afirmación sin comprobar → idea que se somete a prueba**, no “malo → bueno” ni “falso → verdadero” de forma automática.
4. Mantener toda la información del gráfico dentro de la idea presente en el guion. No insertar causalidad, Pasteur, leyes, empleos STEM, resultados experimentales ni cifras en esta pieza.
5. Repetir el motivo de la brújula como hilo visual: aguja, ruta, conexión y progreso.

## 5. Sonido y subtítulos

- Conservar la voz y el texto del guion de `0.4 Reel 1`. Usar el VTT generado desde esa misma locución para sincronizar estados y subtítulos.
- Subtítulos en frases de 2–5 palabras, máximo dos líneas, con palabra activa resaltada en azul o coral. Fondo de lectura blanco translúcido solo si el plano lo necesita.
- Mantener subtítulos centrados en la zona inferior segura, aproximadamente `y=1450–1610` en 1080×1920; nunca tapar CTA o etiquetas importantes.
- Música instrumental alegre y ligera, volumen bajo y ducking bajo la voz. Usar pequeños pops, ticks y whooshes en entradas y transiciones, sin golpes de tráiler ni SFX en cada palabra.
- No alterar la pronunciación de `JovenSTEM` ni leer el dominio de crédito `yepzhi.com`; conservar el criterio de voz ya documentado en el proyecto.

## 6. Assets y dependencias

No bajar paquetes de iconos, fotos ni plantillas para este tryout. La referencia funciona por ilustración vectorial/UI. Dibujar las escenas con SVG/CSS/HTML y usar formas propias; así se conserva el mismo estilo, se anima cada pieza con precisión y se evitan licencias y descargas innecesarias.

Usar como assets existentes solo:

- El renderer tiene integración opcional con Iconify, pero `engine/icons/node_modules/@iconify-json/` no existe en el checkout revisado. Para este tryout, no depender de que esa ruta esté disponible: dibujar brújula, lupa, pregunta, tubo de ensayo, check y play como SVG propios y simples.
- Marca o miniatura de JovenSTEM únicamente si ya está presente y el CTA realmente la necesita.

No ejecutar `engine/fetch_reel04_assets.py` para esta dirección de arte: ese script prepara una biblioteca de props 3D, texturas CC0 y capturas web para el tratamiento cinematográfico anterior, no para las tarjetas claras de esta propuesta. El renderer debe generar los SVG y las tarjetas de esta guía sin requerir nuevos archivos binarios.

## 7. Instrucciones exactas para Antigravity

1. Limitar cambios al tryout `0.4 Reel 1`. No modificar Reel 2, otros módulos, el guion fuente ni la guía global del canal.
2. Leer esta guía, `exportar/0.4_reel1.json` y `engine/youtube_storyboards/0.4.json` antes de generar. Confirmar que el contenido de la entrada de render coincide con el registro `module_id=0.4`, `slot=1` en `public/prefilled_scripts_all.json`.
3. Usar la locución existente o generar el audio/VTT de ese registro. No escribir una narración alternativa. Tomar el VTT como reloj maestro para palabras, escenas y subtítulos.
4. Cambiar el look del renderer solo para este caso a `light_editorial_youth_v1`: lienzo vertical 1080×1920, 30 fps, paleta clara definida arriba, gráficos SVG/UI y tipografía grande.
5. Convertir el storyboard en siete beats descritos en la sección 4. Usar una composición dominante por beat; no meter más etiquetas o props decorativos que los necesarios para entender la idea.
6. Implementar entradas y transiciones con la gramática de la sección 3. Sin transiciones aleatorias, parpadeos, glitch o whip-pan fuerte.
7. Conservar las palabras exactas de la locución. Corregir el `trigger` de una escena solo si la frase existe con otra forma literal en el guion; no inventar texto para lograr una coincidencia. Los `visual_note` son instrucciones de arte, no texto para voz ni subtítulos.
8. Construir los elementos de método científico como una secuencia única de cuatro pasos. Sincronizar el énfasis por palabra del VTT y mantener los cuatro nodos visibles al terminar la frase.
9. Exportar primero un preview de baja resolución y un storyboard/contact sheet; después renderizar el MP4 final únicamente tras revisar legibilidad, sincronía, continuidad de la ruta y zona segura.
10. Entregar `exportar/0.4_reel1_redesign.mp4`, VTT/SRT sincronizado y una hoja de preview. Mantener archivos intermedios aislados en `exportar/_0.4_reel1_redesign/`.

## 8. Lista de revisión antes de dar el render por listo

- [ ] El primer segundo ya muestra la pregunta del horizonte y un elemento visual reconocible.
- [ ] Se lee cada pantalla en móvil sin pausar.
- [ ] Los cuatro pasos se ven conectados y aparecen con la voz en el orden correcto.
- [ ] Ningún elemento contradice o amplía de forma engañosa el guion.
- [ ] El tono es juvenil por color, ilustración y claridad, no por exceso de zooms o rebotes.
- [ ] El texto no cae bajo la UI de Reels/TikTok ni tapa la ilustración principal.
- [ ] No hay flashes, cortes involuntarios, palabras recortadas o saltos de estilo.
- [ ] Audio, VTT y duración final coinciden; CTA y URL se alcanzan a leer.

## 9. Estado del proyecto al preparar esta guía

La entrada `exportar/0.4_reel1.json` quedó preparada desde el registro correcto (`module_id=0.4`, `slot=1`). No están todavía `exportar/0.4_reel1.mp3` ni `.vtt`; `engine/render_reel.py` puede generarlos junto con el render. El `visual_profile` nuevo y las notas de arte del storyboard son una especificación de diseño: el renderer actual no los aplica todavía. Antigravity debe implementar el tratamiento claro indicado aquí antes de lanzar el render final. No usar el VTT de Reel 2 ni disparar el antiguo render A–K como si ya produjera este look.

Después de implementar el perfil visual, el comando de entrada del render será:

```bash
python3 engine/render_reel.py --script exportar/0.4_reel1.json --engine hyperframes --out-name 0.4_reel1_redesign
```
