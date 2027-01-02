#!/usr/bin/env python3
"""
engine/build_gold_guides_cap0_cap1.py — Genera las guías gráficas definitivas `gold_standard_v4_final`
para TODOS los módulos de CAP 0 (0.1–0.10) y CAP 1 (1.1–1.41):
  - docs/GUIA_GRAFICA_CAP0_GOLD.md
  - docs/GUIA_GRAFICA_CAP1_GOLD.md
  - engine/gold_guides_cap0_cap1.json

Además, estampa `"visual_profile": "gold_standard_v4_final"` en todos los storyboards de YouTube
de CAP 0 y CAP 1 (sin alterar sus escenas existentes).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "public" / "jsweb_catalog.json"
PREFILLED_PATH = ROOT / "public" / "prefilled_scripts_all.json"
MODULES_PATH = Path("/Users/yepz/yepzDev/JSweb/data/modules.json")
SB_DIR = ROOT / "engine" / "youtube_storyboards"

OUT_CAP0_MD = ROOT / "docs" / "GUIA_GRAFICA_CAP0_GOLD.md"
OUT_CAP1_MD = ROOT / "docs" / "GUIA_GRAFICA_CAP1_GOLD.md"
OUT_JSON = ROOT / "engine" / "gold_guides_cap0_cap1.json"


# Curación individual para los 51 módulos (0.1–0.10 y 1.1–1.41).
# Tupla:
#   r1_p1, r1_p2: Acto 1 3D minimalista del Reel 1 (Plano 1, Plano 2; 1–2 objetos reales)
#   r1_beats:     Acto 2 cartas oscuras del Reel 1 (kickers temáticos SIN números engañosos)
#   r2_p1, r2_p2: Acto 1 3D minimalista del Reel 2 (Plano 1, Plano 2; 1–2 objetos reales)
#   r2_beats:     Acto 2 cartas oscuras del Reel 2
#   yt_assets:    (part1_asset, part2_asset, accent) para yt_intro3d_generic.py
CURATED = {
    # ──────────────── CAPÍTULO 0 (10 módulos · 20 Reels · 10 YouTube) ────────────────
    "0.1": {
        "status": "PUBLICADO_HISTORICO",
        "r1_p1": "Bombilla/chispa dorada minimalista flotando sobre pedestal obsidiana con aro cian; Dolly In suave.",
        "r1_p2": "Modelo atómico limpio rotando lentamente mientras la cámara hace Orbit de 25° hacia niebla azul.",
        "r1_beats": [("MITO", "Nadie nace genio"), ("REALIDAD", "La curiosidad entrenada"), ("EN LA PRÁCTICA", "Pensar como ingeniero"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Globo terráqueo oscuro minimalista con 3 pulsos luminosos dorados; Tilt suave 35 mm.",
        "r2_p2": "Un solo micro-chip / engranaje metálico cepillado con rim cian; Dolly In controlado.",
        "r2_beats": [("CONTRASTE", "Crear vs. comprar"), ("TRES SECTORES", "01 Ciencia · 02 Ingeniería · 03 Tecnología"), ("EN LA PRÁCTICA", "Tu rol en el futuro"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_AtomModel", "Prop_Globe", "cyan"),
    },
    "0.2": {
        "status": "PUBLICADO_HISTORICO",
        "r1_p1": "Esfera cósmica minimalista en expansión suave sobre fondo estelar oscuro; Dolly Out lento.",
        "r1_p2": "Smartphone oscuro flotando con pantalla de silicio luminosa; Match Cut suave desde la estrella.",
        "r1_beats": [("IDEA CLAVE", "Del Big Bang a tu bolsillo"), ("EL RECORRIDO", "Átomo → Hardware → IA"), ("EN LA PRÁCTICA", "Estructura del curso"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Estrella/núcleo incandescente minimalista en espacio negro con halo ámbar; Dolly In.",
        "r2_p2": "Altavoz minimalista (Prop_Speaker) sobre pedestal obsidiana mostrando un imán brillante.",
        "r2_beats": [("ORIGEN", "Elementos forjados en estrellas"), ("APLICACIÓN", "Neodimio en tu bocina"), ("CONEXIÓN STEM", "Astrofísica cotidiana"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Smartphone", "gold"),
    },
    "0.3": {
        "status": "PUBLICADO_HISTORICO",
        "r1_p1": "Regla metálica de precisión (Prop_Ruler) suspendida sobre plano obsidiana con líneas guía cian.",
        "r1_p2": "Globo minimalista con dos arcos de luz alineándose exactamente al centro; Rack Focus.",
        "r1_beats": [("IDEA CLAVE", "Estándares invisibles"), ("CONTRASTE", "Sin norma vs. con norma"), ("EN LA PRÁCTICA", "Interoperabilidad global"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Bombilla/rosca estándar flotando sola en luz cálida sobre fondo oscuro; giro lento 40°.",
        "r2_p2": "Dos mitades de conector geométrico encajando con precisión sobre pedestal obsidiana.",
        "r2_beats": [("ESTÁNDAR GLOBAL", "Rosca Edison E27/E26"), ("POR QUÉ FUNCIONA", "Tolerancias exactas"), ("EJEMPLO REAL", "USB-C · Wi-Fi · ISO"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Ruler", "Prop_Globe", "gold"),
    },
    "0.4": {
        "status": "GOLD_V2_COMPLETADO (Reels) · LISTO_YOUTUBE",
        "r1_p1": "Océano 3D nocturno (Ocean Modifier) + luna NASA + silueta explorador y MiniBot; Dolly In + niebla volumétrica.",
        "r1_p2": "Mano con brújula náutica de latón (tapa con bisagra) → carta náutica con ruta roja dibujándose.",
        "r1_beats": [("EL PROCESO", "01 Observación · 02 Hipótesis · 03 Experimentación · 04 Validación"), ("CRITERIO", "Parece vs. Se comprueba"), ("HERRAMIENTA REAL", "Investigar con dirección"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Matraz Erlenmeyer único dentro de aro cian delgado retrocediendo suavemente hacia niebla azulada.",
        "r2_p2": "Planta sobre pedestal circular obsidiana + lupa de latón flotando limpia con partículas doradas.",
        "r2_beats": [("EL PROCESO", "01 Observación activa · 02 Hipótesis · 03 Experimentación · 04 Validación"), ("LEY CIENTÍFICA", "Modelos precisos (F=m·a, v=d/t)"), ("EN LA PRÁCTICA", "Decidir · Diseñar · Resolver"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Compass", "Prop_Compass", "gold"),
    },
    "0.5": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Matraz translúcido único en luz fría azul dividiendo su reflejo hacia tono ámbar cálido; Dolly In.",
        "r1_p2": "Balanza minimalista metálica en equilibrio delicado sobre pedestal obsidiana; Orbit suave 25°.",
        "r1_beats": [("NATURALEZA DUAL", "Salvar vidas vs. destruir"), ("CRITERIO", "Comités e integridad"), ("PRINCIPIO", "Precaución ante riesgo grave"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Smartphone/pantalla minimalista en fondo violeta-obsidiana proyectando un prisma limpio.",
        "r2_p2": "MiniBot AI frente a un aro dorado calibrándose suavemente; Rack Focus limpio.",
        "r2_beats": [("SESGO EN IA", "Datos sesgados vs. auditoría"), ("INTEGRIDAD", "Código transparente"), ("EN LA PRÁCTICA", "Bioética y compliance"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Erlenmeyer", "Prop_MiniBot", "violet"),
    },
    "0.6": {
        "status": "GOLD_V4_FINAL_COMPLETADO",
        "r1_p1": "Salón de clases fotorrealista (Blender 5.0.1 1080×1920 @ 24 spp): muro de yeso PBR, ventana alta con god-rays volumétricos, pizarrón 2K con fórmulas de tiza y escritorio de laboratorio con matraz/tubos de vidrio y motas de polvo.",
        "r1_p2": "Exterior real al atardecer: nubes volumétricas 3D (twilight_clouds.hdr), océano Ocean Modifier res 16 con espuma, terreno costero, 3 aerogeneradores girando con Motion Blur y 6 paneles solares.",
        "r1_beats": [("AGENTE DE CAMBIO", "Ciencia + Tecnología + Diseño"), ("HERRAMIENTAS", "De fórmulas a soluciones reales"), ("HUELLA REAL", "Impacto fuera del cuaderno"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Océano abierto al atardecer (Blender 5.0.1 PBR 1080×1920 @ 24 spp): nubes volumétricas 3D + Ocean Modifier res 16 con espuma real y barrera flotante curva tipo The Ocean Cleanup (pontones amarillo-ámbar articulados con faldón oscuro y balizas).",
        "r2_p2": "Residuos plásticos flotando hacia el arco colector mientras la cámara hace Crane Up + Dolly Forward con Motion Blur e interpolación óptica a 60 fps reales.",
        "r2_beats": [("THE OCEAN CLEANUP", "18 años → millones de kilos retirados"), ("AGENTE DE CAMBIO", "Agua · Basura · Calor · Energía"), ("DE IDEA A ESCALA", "Prototipo → Fallar rápido → Datos → Escalar"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Lighthouse", "Prop_Globe", "emerald"),
    },
    "0.7": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Niebla azulada espesa envolviendo una sola esfera de cristal; Dolly In lento.",
        "r1_p2": "Un haz de luz dorado atraviesa la niebla y despeja la esfera; transición limpia 0.24 s.",
        "r1_beats": [("PARADOJA", "Más datos ≠ más claridad"), ("CRITERIO", "Ruido vs. evidencia verificable"), ("HERRAMIENTA", "Filtrar sesgos"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Brújula minimalista (Prop_Compass) calibrándose sobre pedestal obsidiana con aro violeta.",
        "r2_p2": "Lupa limpia (Prop_Magnifier) enfocando un cristal translúcido en fondo oscuro.",
        "r2_beats": [("NEOSYS AEON", "Marco abierto de evidencia"), ("EL PROCESO", "01 Fuente · 02 Contexto · 03 Prueba · 04 Conclusión"), ("EN LA PRÁCTICA", "Decidir con rigor"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Compass", "Prop_Magnifier", "violet"),
    },
    "0.8": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Smartphone minimalista (Prop_Smartphone) flotando en aro cian con ondas limpias; Orbit 30°.",
        "r1_p2": "Pila limpia de libros (Prop_BookStack) sobre pedestal obsidiana bajo luz dorada focal.",
        "r1_beats": [("IDEA CLAVE", "No es un examen"), ("CONEXIÓN", "Tu sistema operativo técnico"), ("EN LA PRÁCTICA", "Documentación y papers"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Globo terráqueo oscuro minimalista con 3 anillos cian girando suavemente.",
        "r2_p2": "MiniBot AI flotando en halo esmeralda con giro sutil; Rack Focus.",
        "r2_beats": [("TRES PUERTAS", "01 Investigación · 02 Software global · 03 Becas"), ("VENTAJA STEM", "Leer la fuente original"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Smartphone", "Prop_BookStack", "cyan"),
    },
    "0.9": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Cubo/prisma de cristal iluminado por dentro flotando sobre pedestal obsidiana; Dolly In.",
        "r1_p2": "Cuaderno de ingeniería (Prop_Notebook) con trazo dorado sobre fondo azul noche.",
        "r1_beats": [("IDEA CLAVE", "Riqueza intangible"), ("CONTRASTE", "Recurso finito vs. invención"), ("EN LA PRÁCTICA", "Propiedad intelectual"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Lupa de latón (Prop_Magnifier) inspeccionando un prototipo geométrico simple.",
        "r2_p2": "Telescopio/instrumento (Prop_Telescope) en luz cálida sobre fondo oscuro limpio.",
        "r2_beats": [("LOS 3 FILTROS", "01 Novedad · 02 Actividad inventiva · 03 Aplicación industrial"), ("CRITERIO", "¿Es patentable tu idea?"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Notebook", "Prop_Magnifier", "gold"),
    },
    "0.10": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Brújula de latón única (Prop_Compass) con aguja oscilando hacia el norte verdadero.",
        "r1_p2": "Pila de libros minimalista (Prop_BookStack) abriendo luz cálida en pedestal obsidiana.",
        "r1_beats": [("IDEA CLAVE", "Un decálogo vivo"), ("HUMILDAD", "Cambiar con evidencia"), ("HERRAMIENTA", "Rigurosidad sin dogma"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Núcleo estelar incandescente minimalista en espacio oscuro profundo; Dolly Out.",
        "r2_p2": "Modelo atómico limpio (Prop_AtomModel) elevándose desde un halo dorado.",
        "r2_beats": [("ORIGEN", "Polvo de estrellas"), ("PROPÓSITO", "Constructor de soluciones"), ("EN LA PRÁCTICA", "Actitud científica diaria"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "gold"),
    },

    # ──────────────── CAPÍTULO 1 (41 módulos · 82 Reels · 41 YouTube) ────────────────
    "1.1": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Espacio oscuro minimalista con retícula luminosa elástica expandiéndose radialmente; Dolly Out.",
        "r1_p2": "Pequeña esfera de luz blanca-cian aumentando de radio sin fragmentos de explosión.",
        "r1_beats": [("MITO", "No fue una bomba"), ("REALIDAD", "El espacio mismo se estiró"), ("DATO CLAVE", "13,787 millones de años"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Núcleo térmico azul-dorado (STAR_CORE) vibrando suavemente en vacío oscuro.",
        "r2_p2": "Dos esferas mínimas (hidrógeno y helio) en órbita limpia sobre halo cian.",
        "r2_beats": [("20 MINUTOS", "Nucleosíntesis primordial"), ("RESULTADO", "Hidrógeno y helio"), ("CONEXIÓN", "El agua que bebes hoy"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "cosmic"),
    },
    "1.2": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera translúcida única de plasma líquido brillante (WAVE_FIELD) fluyendo en espacio oscuro.",
        "r1_p2": "Tres puntos luminosos internos agrupándose en equilibrio; Dolly In lento.",
        "r1_beats": [("ESTADO EXTREMO", "Plasma quark-gluón"), ("COMPORTAMIENTO", "Fluido casi perfecto"), ("EN LA PRÁCTICA", "Aceleradores de partículas"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Modelo atómico minimalista (Prop_AtomModel) rotando con rim violeta.",
        "r2_p2": "Aro dorado separando suavemente una escala macro de un núcleo subatómico.",
        "r2_beats": [("PRIMER SEGUNDO", "Quarks y gluones"), ("EVOLUCIÓN", "Protones y neutrones"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_AtomModel", "cosmic"),
    },
    "1.3": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos esferas simétricas (cian y carmesí) acercándose suavemente en vacío obsidiana.",
        "r1_p2": "Un destello dorado limpio al centro dejando solo una esfera remanente.",
        "r1_beats": [("DILEMA", "Materia vs. antimateria"), ("ASIMETRÍA", "1 parte en mil millones"), ("RESULTADO", "Por qué existimos"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Aro espejo minimalista (WAVE_FIELD) reflejando un único punto brillante.",
        "r2_p2": "Libro/cuaderno (Prop_Notebook) bajo luz fría con halo cian.",
        "r2_beats": [("ECUACIÓN", "Paul Dirac (1928)"), ("HALLAZGO", "Positrón: gemelo espejo"), ("APLICACIÓN", "Tomografía PET médica"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_Notebook", "violet"),
    },
    "1.4": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Niebla densa cálida (Principled Volume) iluminada suavemente por dentro; Tilt lento.",
        "r1_p2": "La niebla se abre revelando un cielo estelar nítido; transición suave 0.24 s.",
        "r1_beats": [("380,000 AÑOS", "El universo era opaco"), ("RECOMBINACIÓN", "La luz se liberó"), ("CONSECUENCIA", "El fondo cósmico"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Telescopio/antena minimalista (Prop_Telescope) apuntando al cielo estelar.",
        "r2_p2": "Esfera cósmica con patrón térmico suave azul-ámbar girando lentamente.",
        "r2_beats": [("HALLAZGO 1964", "Penzias y Wilson"), ("DATO CLAVE", "Eco a 2.7 K (-270 °C)"), ("EVIDENCIA", "Huella del Big Bang"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Telescope", "PLANET_RING", "amber"),
    },
    "1.5": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Filamentos luminosos minimalistas convergentes hacia un solo nodo cósmico; Dolly In.",
        "r1_p2": "Disco espiral limpio rotando suavemente en vacío negro.",
        "r1_beats": [("ESCALA", "Telaraña cósmica"), ("MOTOR", "Gravedad y materia oscura"), ("EN LA PRÁCTICA", "Dónde vive la Vía Láctea"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Aro luminoso gravitacional (WAVE_FIELD) curvando un punto de luz lejano.",
        "r2_p2": "Telescopio minimalista (Prop_Telescope) sobre pedestal obsidiana.",
        "r2_beats": [("MÉTODO", "Lentes gravitacionales"), ("DATO CLAVE", "Pesar galaxias con luz"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Telescope", "cosmic"),
    },
    "1.6": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Agujero negro minimalista con disco de acreción dorado (BLACKHOLE); Orbit 25°.",
        "r1_p2": "Acercamiento suave al borde luminoso del disco con rim ámbar limpio.",
        "r1_beats": [("CONTRASTE", "Fusión (0.7%) vs. Acreción (hasta 40%)"), ("FÍSICA", "Fricción relativista"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Disco brillante emitiendo dos chorros polares verticales finos en vacío negro.",
        "r2_p2": "Esfera estelar lejana iluminándose como un faro limpio.",
        "r2_beats": [("CUÁSARES", "Los faros más brillantes"), ("MOTOR", "Agujeros negros supermasivos"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("BLACKHOLE", "STAR_CORE", "amber"),
    },
    "1.7": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera planetaria incandescente (roca/magma ámbar) enfriándose suavemente a azul noche.",
        "r1_p2": "Toma cenital limpia de una corteza oscura con vetas cálidas atenuándose.",
        "r1_beats": [("HÁDICO", "Tierra como mar de magma"), ("CAMBIO", "Enfriamiento y océanos"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Globo minimalista (Prop_Globe) con aro magnético azul fino apareciendo alrededor.",
        "r2_p2": "Corte limpio conceptual con esfera metálica brillante en el núcleo.",
        "r2_beats": [("DIFERENCIACIÓN", "Hierro y níquel al centro"), ("ESCUDO", "Origen del campo magnético"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_Globe", "amber"),
    },
    "1.8": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos esferas planetarias (Tierra joven + Theia) aproximándose en espacio negro.",
        "r1_p2": "Aro brillante de escombros condensándose en una luna NASA limpia.",
        "r1_beats": [("IMPACTO", "Colisión oblicua brutal"), ("RESULTADO", "Estabilidad del eje terrestre"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Toroide cálido minimalista (tipo synestia) girando alrededor de un núcleo brillante.",
        "r2_p2": "Luna con textura NASA real flotando serena frente a la Tierra oscura.",
        "r2_beats": [("SINESTIA", "La rosquilla de roca"), ("ORIGEN", "Material común Tierra–Luna"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Globe", "gold"),
    },
    "1.9": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Plano reticular cian fino curvándose suavemente bajo una sola esfera masiva.",
        "r1_p2": "Segunda esfera pequeña rodando limpiamente sobre la curvatura; Dolly In.",
        "r1_beats": [("EINSTEIN 1915", "Relatividad General"), ("CONTRASTE", "Fuerza vs. curvatura"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Haz de luz dorado rectilíneo desviándose al rozar una esfera oscura masiva.",
        "r2_p2": "Anillo de luz fino (WAVE_FIELD) enmarcado en vacío negro.",
        "r2_beats": [("PRUEBA 1919", "Eclipse solar de Eddington"), ("EVIDENCIA", "La masa curva la luz"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "PLANET_RING", "cyan"),
    },
    "1.10": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos anillos-reloj minimalistas paralelos girando a distinta velocidad angular.",
        "r1_p2": "Uno acelera suavemente dentro de halo cian; Rack Focus limpio.",
        "r1_beats": [("RELATIVIDAD", "El tiempo es elástico"), ("EFECTO", "A mayor velocidad, más lento"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Esfera planetaria oscura con dos relojes flotantes: uno bajo y uno alto.",
        "r2_p2": "Diferencia visual de ritmo bajo luz dorada vs. cian.",
        "r2_beats": [("GRAVEDAD", "Frena tus relojes"), ("EJEMPLO REAL", "Tu cabeza envejece distinto"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_Compass", "cyan"),
    },
    "1.11": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Smartphone minimalista (Prop_Smartphone) recibiendo un pulso cian desde arriba.",
        "r1_p2": "Globo terráqueo oscuro (Prop_Globe) con un solo anillo orbital fino.",
        "r1_beats": [("DATO CLAVE", "GPS = física espacial"), ("SIN CORRECCIÓN", "Error de ~11 km diarios"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Tres pulsos orbitales convergiendo suavemente sobre un punto en el globo.",
        "r2_p2": "Reloj/aro dorado de alta precisión sobre pedestal obsidiana.",
        "r2_beats": [("31 SATÉLITES", "Relojes atómicos"), ("DOS EFECTOS", "Velocidad (-7 µs) · Gravedad (+45 µs)"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Smartphone", "Prop_Globe", "cyan"),
    },
    "1.12": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Un haz láser dorado limpio viajando en línea recta junto a un aro de referencia.",
        "r1_p2": "Esfera metálica aumentando energía al acercarse al límite c; Dolly Out.",
        "r1_beats": [("LÍMITE CÓSMICO", "c = 299,792 km/s"), ("POR QUÉ", "Energía infinita para masa"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Smartphone/fibra óptica minimalista con un pulso luminoso cian continuo.",
        "r2_p2": "Globo terráqueo oscuro cruzado por una única línea de luz.",
        "r2_beats": [("INTERNET", "Fibra y latencia real"), ("IMPACTO", "Gaming, finanzas y espacio"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_Smartphone", "gold"),
    },
    "1.13": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Telescopio minimalista (Prop_Telescope) apuntando hacia un punto de luz lejano.",
        "r1_p2": "Esfera estelar (STAR_CORE) con un aro de distancia temporal.",
        "r1_beats": [("IDEA CLAVE", "Mirar lejos = mirar atrás"), ("EJEMPLO", "Sol: 8 min · Andrómeda: 2.5 M años"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Esfera translúcida azul marcando el horizonte observable en vacío oscuro.",
        "r2_p2": "La esfera crece suavemente mostrando expansión espacial.",
        "r2_beats": [("DATO CLAVE", "93,000 millones de años luz"), ("PARADOJA", "Mayor que la edad (13.8 Ga)"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Telescope", "PLANET_RING", "cosmic"),
    },
    "1.14": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera terrestre diminuta azul flotando sola en un haz de luz diagonal sutil.",
        "r1_p2": "Dolly Out lento dejando el punto pálido rodeado de inmensidad oscura.",
        "r1_beats": [("1990 · VOYAGER 1", "A 6,000 millones de km"), ("DATO CLAVE", "0.12 píxeles"), ("PERSPECTIVA", "Nuestro único hogar"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Modelo minimalista dorado de sonda espacial alejándose con antena parabólica.",
        "r2_p2": "Disco dorado minimalista girando bajo luz cálida sobre pedestal obsidiana.",
        "r2_beats": [("VOYAGER 1", "La nave más lejana"), ("LEGADO", "Disco de Oro en el espacio interestelar"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "STAR_CORE", "cyan"),
    },
    "1.15": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Tres esferas estelares (dos cálidas + una enana roja) en órbita limpia.",
        "r1_p2": "Enfoque suave sobre la enana roja con su planeta Próxima b.",
        "r1_beats": [("SISTEMA TRIPLE", "A, B y Próxima Centauri"), ("DISTANCIA", "4.24 años luz"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Vela de luz ultrafina plateada iluminada por un haz cian limpio.",
        "r2_p2": "Planeta rocoso oscuro iluminado lateralmente por luz rojiza.",
        "r2_beats": [("STARSHOT", "Minisondas con vela láser"), ("META", "20% de la velocidad de la luz"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "PLANET_RING", "amber"),
    },
    "1.16": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos discos espirales translúcidos (cian y violeta) aproximándose en espacio negro.",
        "r1_p2": "Atraviesan limpiamente fusionando sus halos sin colisión puntual.",
        "r1_beats": [("4,500 M AÑOS", "Fusión Vía Láctea + Andrómeda"), ("SORPRESA", "Casi ninguna estrella chocará"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Esfera/halo azul viajando por una trayectoria limpia con rim dorado.",
        "r2_p2": "Telescopio minimalista (Prop_Telescope) midiendo corrimiento al azul.",
        "r2_beats": [("DATO CLAVE", "110 km/s hacia nosotros"), ("RESULTADO", "Nace Lactómeda"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Telescope", "cosmic"),
    },
    "1.17": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera terrestre oscura (Prop_Globe) con luna NASA en órbita circular limpia.",
        "r1_p2": "Una pequeña esfera cayendo suavemente hacia el horizonte curvo; Dolly In.",
        "r1_beats": [("1665 · NEWTON", "Cielo y Tierra: la misma ley"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Dos esferas unidas por un fino vector dorado gravitacional (F = G m₁m₂/r²).",
        "r2_p2": "Trayectoria orbital parabólica limpia rodeando al planeta oscuro.",
        "r2_beats": [("VIGENCIA", "Aún guía sondas reales"), ("EN LA PRÁCTICA", "Asistencia gravitacional"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "WAVE_FIELD", "gold"),
    },
    "1.18": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Planeta Tierra oscuro con una estación mínima orbitando a 400 km de altura.",
        "r1_p2": "Línea punteada curva mostrando caída libre constante sin tocar el suelo.",
        "r1_beats": [("MITO", "Cero gravedad en órbita"), ("REALIDAD", "~90% de la gravedad terrestre"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Gota translúcida única flotando esférica en vacío oscuro con rim cian.",
        "r2_p2": "MiniBot AI flotando en equilibrio junto a la gota.",
        "r2_beats": [("CAÍDA LIBRE", "Estación Espacial Internacional"), ("CIENCIA", "Laboratorios sin peso aparente"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "Prop_MiniBot", "cyan"),
    },
    "1.19": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Silueta humana minimalista (Prop_YouthSilhouette) flotando en halo azul suave.",
        "r1_p2": "Dos barras minimalistas de densidad ósea descendiendo suavemente en luz ámbar.",
        "r1_beats": [("EFECTO", "Pérdida muscular y ósea"), ("CUIDADO", "2 horas de ejercicio diario"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Globo terráqueo oscuro con aro horario rodeándolo en espacio limpio.",
        "r2_p2": "Frasco/matraz médico translúcido (Prop_Erlenmeyer) en pedestal obsidiana.",
        "r2_beats": [("DATO CLAVE", "1–1.5% óseo por mes"), ("RETO", "Viajes largos a Marte"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_YouthSilhouette", "Prop_Erlenmeyer", "emerald"),
    },
    "1.20": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Agujero negro minimalista (BLACKHOLE) con disco cálido y aro de luz cian.",
        "r1_p2": "Un punto luminoso curvándose sin lograr salir del horizonte de sucesos.",
        "r1_beats": [("DEFINICIÓN", "Velocidad de escape"), ("EXTREMO", "Cuando supera la luz"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Tierra oscura (11.2 km/s) pasando a halo galáctico (550 km/s).",
        "r2_p2": "Vector luminoso dorado escapando limpiamente en diagonal.",
        "r2_beats": [("COMPARATIVA", "Tierra: 11.2 · Vía Láctea: 550 km/s"), ("EN LA PRÁCTICA", "Salir de nuestra galaxia"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("BLACKHOLE", "Prop_Globe", "amber"),
    },
    "1.21": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos esferas (estrella dorada y planeta azul) girando alrededor de un punto central común.",
        "r1_p2": "Zoom suave mostrando el pequeño círculo que describe el Sol mismo.",
        "r1_beats": [("MITO", "El centro fijo es el Sol"), ("REALIDAD", "Todo gira en torno al baricentro"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Júpiter minimalista con halo ámbar desplazando sutilmente a una esfera solar.",
        "r2_p2": "Telescopio (Prop_Telescope) detectando ese bamboleo estelar.",
        "r2_beats": [("JÚPITER", "Saca el baricentro del Sol"), ("APLICACIÓN", "Cazar exoplanetas"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Telescope", "gold"),
    },
    "1.22": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Estrella dorada (STAR_CORE) con un delgado anillo verde translúcido (zona Ricitos de Oro).",
        "r1_p2": "Planeta rocoso azul oscuro cruzando suavemente ese anillo.",
        "r1_beats": [("HABITABILIDAD", "Agua líquida posible"), ("MATIZ", "Distancia no basta (atmósfera y campo)"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Planeta con atmósfera sutil azul filtrando un haz de luz espectroscópico.",
        "r2_p2": "Matraz minimalista (Prop_Erlenmeyer) con brillo esmeralda sobre pedestal.",
        "r2_beats": [("BIOFIRMAS", "Oxígeno, metano y vapor"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "Prop_Erlenmeyer", "emerald"),
    },
    "1.23": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Globo terráqueo oscuro (Prop_Globe) rodeado de halo atmosférico azul sutil.",
        "r1_p2": "Tres proporciones minimalistas en capas (78% N₂, 21% O₂, 1% otros).",
        "r1_beats": [("MITO", "Respiramos puro oxígeno"), ("REALIDAD", "78% nitrógeno · 21% oxígeno"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Planta minimalista (Prop_PottedPlant) sobre pedestal obsidiana con aura esmeralda.",
        "r2_p2": "Matraz (Prop_Erlenmeyer) limpio ilustrando fijación de nitrógeno (Haber-Bosch).",
        "r2_beats": [("VIDA Y ALIMENTO", "Bacterias y proceso Haber-Bosch"), ("IMPACTO", "Fertiliza cultivos globales"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "Prop_PottedPlant", "emerald"),
    },
    "1.24": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Columna vertical translúcida cian descendiendo suavemente sobre una superficie obsidiana.",
        "r1_p2": "Esfera/cubo indicando equilibrio interno y externo limpio; Dolly In.",
        "r1_beats": [("DATO CLAVE", "10 toneladas sobre tu espalda"), ("POR QUÉ NO LO NOTAS", "Presión interna equilibrada"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Tubo de vidrio minimalista (Prop_Beaker) sobre pedestal obsidiana con líquido plateado.",
        "r2_p2": "Indicador limpio marcando 760 mmHg con luz cálida.",
        "r2_beats": [("1643 · TORRICELLI", "El mercurio que pesó el aire"), ("EN LA PRÁCTICA", "Clima y altitud"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Beaker", "Prop_Globe", "cyan"),
    },
    "1.25": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Dos esferas gemelas (azul Tierra y ámbar denso Venus) comparándose lado a lado.",
        "r1_p2": "Niebla espesa dorada envolviendo lentamente a Venus; Dolly In.",
        "r1_beats": [("EFECTO INVERNADERO", "CO₂ descontrolado"), ("DATO CLAVE", "465 °C en superficie"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Cápsula geométrica plateada descendiendo en atmósfera densa ámbar.",
        "r2_p2": "Sombra cálida comprimiendo suavemente el entorno (92 atmósferas).",
        "r2_beats": [("SONDAS VENERA", "Sobrevivieron minutos"), ("FACTORES", "Presión, calor y ácido sulfúrico"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("PLANET_RING", "STAR_CORE", "amber"),
    },
    "1.26": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Tierra oscura (Prop_Globe) protegida por dos elegantes arcos magnéticos cian.",
        "r1_p2": "Brillo sutil desviando partículas solares alrededor sin tocar el planeta.",
        "r1_beats": [("MAGNETÓSFERA", "A 65,000 km de distancia"), ("FUNCIÓN", "Desvía el viento solar"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Frente brillante cálido chocando suavemente contra el escudo cian polar.",
        "r2_p2": "Destello verde-violeta minimalista simulando una aurora boreal limpia.",
        "r2_beats": [("TORMENTA SOLAR", "Hasta 3,000 km/s"), ("RIESGO", "Satélites y redes eléctricas"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "WAVE_FIELD", "cyan"),
    },
    "1.27": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Horizonte curvo de la Tierra con una línea sutil dorada a 100 km (línea de Kármán).",
        "r1_p2": "Tilt Up suave atravesando el azul profundo hacia el negro estelar.",
        "r1_beats": [("FRONTERA", "No hay pared abrupta"), ("CONVENCIÓN", "100 km: línea de Kármán"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Cinco anillos translúcidos delgados rodeando el globo oscuro secuencialmente.",
        "r2_p2": "Enfoque limpio en el escudo de ozono y la exósfera.",
        "r2_beats": [("LAS 5 CAPAS", "Tropo · Estrato · Meso · Termo · Exósfera"), ("ESCUDO", "Protección diaria"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "PLANET_RING", "cyan"),
    },
    "1.28": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Modelo atómico minimalista (Prop_AtomModel) dividiéndose limpio en dos núcleos menores.",
        "r1_p2": "Dos núcleos ligeros fusionándose en uno con pulso dorado breve.",
        "r1_beats": [("CONTRASTE", "Fisión (romper) vs. Fusión (unir)"), ("PRINCIPIO", "Energía de enlace nuclear"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Toroide tipo tokamak luminoso violeta-dorado (WAVE_FIELD) conteniendo un anillo brillante.",
        "r2_p2": "Giro orbital suave de cámara mostrando el confinamiento magnético.",
        "r2_beats": [("100 M °C", "Confinamiento magnético"), ("META", "Energía limpia del futuro"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_AtomModel", "WAVE_FIELD", "gold"),
    },
    "1.29": {
        "status": "REESCRITO_SIMPLE_GOLD_V4",
        "r1_p1": "Comparativa cinematográfica 3D fiel al guion: estrella amarilla tranquila (Sol, 'modo normal') junto a estrella gigante azul brillante ('modo turbo').",
        "r1_p2": "Animación simple en Manim: un núcleo de Carbono actúa como llave/herramienta reutilizable que convierte 4 hidrógenos en 1 Helio-4 y sale intacto para repetir.",
        "r1_beats": [("DOS MODOS", "Sol tranquilo vs. Estrella gigante turbo"), ("EL TRUCO", "El carbono se usa y se reutiliza"), ("RESULTADO", "4 H → 1 Helio-4 + energía"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Primera estrella joven sin carbono (solo H y He) vs. estrella enriquecida por una supernova previa.",
        "r2_p2": "Detector subterráneo minimalista (Borexino, 2020) captando un pulso azul (neutrino solar).",
        "r2_beats": [("PISTA DE EDAD", "Solo estrellas con carbono previo usan el turbo"), ("BORE XINO 2020", "Confirmado también dentro del Sol"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "cyan"),
    },
    "1.30": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera solar dorada equilibrada expandiéndose suavemente en una esfera roja gigante.",
        "r1_p2": "Halo cálido atenuado envolviendo su antigua órbita; Dolly Out.",
        "r1_beats": [("EQUILIBRIO", "Gravedad vs. presión de radiación"), ("5,000 M AÑOS", "El Sol será gigante roja"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Pequeña enana roja serena junto a una enorme estrella azul intensa.",
        "r2_p2": "Enfoque calmo sobre la enana roja de combustión lenta.",
        "r2_beats": [("LONGEVIDAD", "Estrellas pequeñas viven billones de años"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "PLANET_RING", "crimson"),
    },
    "1.31": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Núcleo estelar colapsando brevemente antes de liberar una onda expansiva luminosa limpia.",
        "r1_p2": "Nebulosa sutil azul-ámbar dispersándose en vacío negro.",
        "r1_beats": [("SUPERNOVA", "Más brillo que toda una galaxia"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Aro dorado dispersando puntos brillantes hacia un planeta oscuro.",
        "r2_p2": "Modelo atómico minimalista (Prop_AtomModel) brillando en oro.",
        "r2_beats": [("FORJA CÓSMICA", "Oro, plata y uranio"), ("CONEXIÓN", "Origen de elementos pesados"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "gold"),
    },
    "1.32": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera metálica oscura de hierro dentro de un núcleo estelar ámbar apagándose.",
        "r1_p2": "Contracción suave con rim frío; transición limpia 0.24 s.",
        "r1_beats": [("EL HIERRO", "No libera energía al fusionarse"), ("EFECTO", "Apaga el horno estelar"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Núcleo rojo-hierro conectándose por luz suave con una esfera atómica limpia.",
        "r2_p2": "Gota minimalista carmesí translúcida flotando sobre pedestal obsidiana.",
        "r2_beats": [("EN TU SANGRE", "Hierro en la hemoglobina"), ("CONEXIÓN", "Polvo de estrellas en ti"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "crimson"),
    },
    "1.33": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Cubo metálico diminuto de alta densidad posado sobre pedestal obsidiana.",
        "r1_p2": "Pequeña esfera hiperdensa azul brillando intensamente en vacío oscuro.",
        "r1_beats": [("DENSIDAD EXTREMA", "Humanidad en un cubo de azúcar"), ("ESCALA", "20 km con más masa que el Sol"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Capas geométricas onduladas translúcidas (WAVE_FIELD) en tono violeta-cian.",
        "r2_p2": "Orbit suave mostrando la corteza exótica ultradensa.",
        "r2_beats": [("PASTA NUCLEAR", "El material más fuerte conocido"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "STAR_CORE", "cyan"),
    },
    "1.34": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Estrella pequeña azul girando con dos haces finos de luz tipo faro.",
        "r1_p2": "Un faro terrestre (Prop_Lighthouse) haciendo Match Cut visual del mismo principio.",
        "r1_beats": [("1967 · JOCELYN BELL", "Señal LGM-1"), ("REALIDAD", "Un púlsar cósmico"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Esfera azul con dos haces girando rítmicamente en vacío oscuro.",
        "r2_p2": "Aro cian calibrado ilustrando un reloj cósmico preciso.",
        "r2_beats": [("716 HZ", "716 giros por segundo"), ("APLICACIÓN", "Relojes naturales del universo"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Lighthouse", "STAR_CORE", "cyan"),
    },
    "1.35": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Agujero negro minimalista (BLACKHOLE) con disco de acreción dorado girando.",
        "r1_p2": "Dolly In cauteloso al borde de la sombra del horizonte de sucesos.",
        "r1_beats": [("HORIZONTE", "Punto sin retorno"), ("FÍSICA", "Gravedad extrema"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Esfera brillante estirándose suavemente en dirección radial hacia el disco oscuro.",
        "r2_p2": "Anillo gravitacional fino cerrándose en silencio obsidiana.",
        "r2_beats": [("ESPAGUETIZACIÓN", "Fuerza de marea extrema"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("BLACKHOLE", "WAVE_FIELD", "amber"),
    },
    "1.36": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Telescopio minimalista (Prop_Telescope) enfocando una ventana oscura llena de estrellas.",
        "r1_p2": "Aumento gradual de puntos luminosos lejanos en un campo profundo limpio.",
        "r1_beats": [("HUBBLE", "10,000 galaxias en un punto"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Espejo hexagonal dorado minimalista flotando sobre un escudo plateado delgado.",
        "r2_p2": "Separación limpia entre lado cálido (Sol) y lado frío (espacio).",
        "r2_beats": [("JAMES WEBB", "Escudo de 5 capas"), ("META", "Infrarrojo a -223 °C"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Telescope", "PLANET_RING", "gold"),
    },
    "1.37": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Anillo circular partido: 5% dorado brillante frente a 95% azul oscuro translúcido.",
        "r1_p2": "Dolly In suave al segmento invisible que sostiene el disco galáctico.",
        "r1_beats": [("5% VISIBLE", "Estrellas, planetas y nosotros"), ("27% OSCURA", "Andamiaje invisible"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Haz de luz curvo (WAVE_FIELD) rodeando un centro completamente vacío.",
        "r2_p2": "Telescopio (Prop_Telescope) midiendo esa distorsión óptica.",
        "r2_beats": [("LENTE GRAVITACIONAL", "Pesar lo invisible"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_Telescope", "cosmic"),
    },
    "1.38": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Cuatro puntos galácticos separándose con aceleración progresiva en espacio negro.",
        "r1_p2": "Aro expansivo violeta empujando suavemente el volumen.",
        "r1_beats": [("68% ENERGÍA OSCURA", "Expansión acelerada"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Estrella blanca tipo vela estándar brillando limpia en vacío oscuro.",
        "r2_p2": "Escala curva ilustrando el posible destino cósmico.",
        "r2_beats": [("SUPERNOVA IA", "Regla cósmica de distancia"), ("HIPÓTESIS", "Gran Desgarro / Big Freeze"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "WAVE_FIELD", "violet"),
    },
    "1.39": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Esfera metálica sólida transmutándose limpiamente en un pulso de luz dorada.",
        "r1_p2": "Aro cian enmarcando la equivalencia entre masa y energía.",
        "r1_beats": [("E = mc²", "Einstein (1905)"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Sol minimalista (STAR_CORE) irradiando calor constante sobre fondo estelar.",
        "r2_p2": "Partículas doradas suaves escapando radialmente del disco solar.",
        "r2_beats": [("4 M TONELADAS/S", "Masa convertida en luz"), ("EN LA PRÁCTICA", "Motor de la vida terrestre"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("STAR_CORE", "Prop_AtomModel", "gold"),
    },
    "1.40": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Gota translúcida de agua iluminada internamente por un brillo azul-dorado.",
        "r1_p2": "Núcleo simple de deuterio (protón + neutrón) girando sobre pedestal obsidiana.",
        "r1_beats": [("DEUTERIO", "Abundante en el agua de mar"), ("POTENCIAL", "Combustible limpio de fusión"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Toroide tokamak limpio (WAVE_FIELD) en tono cian-oro con rotación pausada.",
        "r2_p2": "Globo terráqueo oscuro (Prop_Globe) simbolizando 35 países colaborando.",
        "r2_beats": [("ITER", "23,000 toneladas · 35 países"), ("META", "Replicar una estrella en Tierra"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("WAVE_FIELD", "Prop_Globe", "cyan"),
    },
    "1.41": {
        "status": "PENDIENTE_GOLD_V4",
        "r1_p1": "Globo terráqueo oscuro (Prop_Globe) con fina capa atmosférica dorada protectora.",
        "r1_p2": "Haz de luz cálida entrando y quedando parcialmente retenido con suavidad.",
        "r1_beats": [("EFECTO INVERNADERO", "Sin él: -18 °C (bola de hielo)"), ("EQUILIBRIO", "El exceso altera el clima"), ("CLASE COMPLETA", "YouTube")],
        "r2_p1": "Casquete blanco minimalista reduciéndose lentamente sobre esfera azul oscura.",
        "r2_p2": "Mayor absorción cálida sobre la superficie oscura (retroalimentación albedo).",
        "r2_beats": [("ALBEDO", "El efecto dominó del hielo"), ("EN LA PRÁCTICA", "Sostenibilidad humana"), ("CLASE COMPLETA", "YouTube")],
        "yt_assets": ("Prop_Globe", "Prop_PottedPlant", "emerald"),
    },
}


def short_title(title: str) -> str:
    s = str(title or "JóvenesSTEM").strip()
    if ":" in s:
        s = s.split(":", 1)[0].strip()
    if len(s) > 32:
        s = s[:31].rsplit(" ", 1)[0].rstrip(",;:-·") + "…"
    return s


def fmt_beats(beats: list[tuple[str, str]]) -> str:
    return " → ".join(f"`{k}` {v}" for k, v in beats)


def assign_tools(mid: str, title: str, r1_text: str, r2_text: str) -> dict:
    """Asigna inteligentemente la herramienta principal y secundaria de las 7 disponibles según el guion."""
    import re as _re
    low = f"{title} {r1_text} {r2_text}".lower().replace("tutor de ia", "")
    has = lambda pat: bool(_re.search(pat, low))
    if mid == "0.4":
        r1_tool = ("Blender 5.0.1 Super-3D (mar + brújula)", "HyperFrames dark-glass + Librosa")
        r2_tool = ("Blender 5.0.1 Super-3D", "HyperFrames dark-glass + Librosa")
    elif mid in ("0.5", "0.7", "0.10", "1.1", "1.2", "1.3", "1.10", "1.11", "1.12", "1.29", "1.39"):
        r1_tool = ("Manim 3B1B (100% cuerpo)", "Librosa + CTA 3D")
        r2_tool = ("Manim 3B1B (100% cuerpo)", "Librosa + CTA 3D")
    elif mid in ("1.6", "1.8", "1.9", "1.17", "1.18", "1.20", "1.21", "1.24", "1.28", "1.33", "1.34", "1.35"):
        r1_tool = ("Rapier 3D + Three.js", "Blender 5.0.1 3D")
        r2_tool = ("Blender 5.0.1 3D + Manim", "Librosa")
    elif mid in ("0.1", "0.2", "0.3", "0.6", "0.8", "0.9") or has(r"\b(algoritmo|software|programaci[oó]n|inteligencia artificial)\b"):
        r1_tool = ("Video Shotcraft 2.5D UI", "Lemo-Opuscar (dark-documentary / blueprint)")
        r2_tool = ("Blender 5.0.1 3D / Manim", "Librosa")
    elif has(r"\b(clima|sostenibilidad|aire|p[aá]lido punto|eco del universo|habitabilidad|venus|enfriamiento|corteza|supernova|hierro|gigantes rojas|magnet[oó]sfera|ex[oó]sfera)\b"):
        r1_tool = ("Lemo-Opuscar (watercolor / lidar-survey)", "Blender 5.0.1 3D")
        r2_tool = ("Blender 5.0.1 3D", "Manim + Librosa")
    else:
        r1_tool = ("Blender 5.0.1 3D", "Lemo-Opuscar (blueprint)")
        r2_tool = ("Manim + Lemo-Opuscar", "Librosa")
    # Especiales donde PixelFX encaja genial como variante energética / retro
    if mid in ("0.5", "1.26", "1.28", "1.31", "1.34", "1.40"):
        r2_tool = (r2_tool[0], "PixelFX v0.3.1 (energía/retro) + Librosa")
    return {
        "r1_primary": r1_tool[0],
        "r1_secondary": r1_tool[1],
        "r2_primary": r2_tool[0],
        "r2_secondary": r2_tool[1],
        "always": "Librosa 1.0.1 (beat/cadence SFX) + HyperFrames HUD uniforme",
    }


def _v4_clean_scene(text: str) -> str:
    """Elimina frases heredadas de prototipos ('pedestal obsidiana', 'minimalista') para alinearlas a gold_standard_v4_final."""
    s = str(text or "")
    s = s.replace("sobre pedestal obsidiana con", "en escenario real 3D PBR con")
    s = s.replace("sobre pedestal obsidiana bajo", "en escenario real 3D PBR bajo")
    s = s.replace("sobre pedestal obsidiana", "en entorno realista detallado")
    s = s.replace(" minimalista", " de alto detalle PBR")
    s = s.replace("Minimalista", "De alto detalle PBR")
    s = s.replace("mínima", "detallada")
    s = s.replace("mínimo", "detallado")
    return s


def _v4_engine_note(mid: str, p1: str, p2: str, title: str) -> str:
    """Asigna el motor de Acto 1 fotorrealista ideal según los elementos físicos del módulo."""
    low = f"{title} {p1} {p2}".lower()
    if any(k in low for k in ("océano", "oceano", "mar ", "agua", "nube", "atmósfera", "atmosfera", "lluvia", "clima", "costa", "hielo", "viento", "niebla")):
        return "Three.js + GLSL 60 fps (`MengTo/Skills` + `threejs-volumetric-clouds`) o Blender 5.0.1 PBR (`Ocean Modifier` res 16 + volumétricos, `1080×1920 @ 24 spp` + `minterpolate` 30→60 fps)"
    if mid in ("0.5", "0.7", "0.10", "1.1", "1.2", "1.3", "1.10", "1.11", "1.12", "1.29", "1.39"):
        return "Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, Motion Blur, `minterpolate` 30→60 fps, fiel al guion) + Manim v0.22.1 60 fps"
    return "Blender 5.0.1 PBR (`1080×1920 @ 24 spp`, EEVEE Next Raytracing + Motion Blur + `AgX - Punchy` + `minterpolate` 30→60 fps)"


def render_chapter_md(ch_num: str, ch_label: str, mods: list[dict], by_script: dict, by_kp: dict) -> str:
    lines = [
        f"# GUÍA GRÁFICA OFICIAL — CAPÍTULO {ch_num}: {ch_label} (`gold_standard_v4_final` · 60 FPS Permanente)",
        "",
        "> **Estándar maestro obligatorio:** [REELS_GOLD_STANDARD.md](file:///Users/yepz/yepzDev/reels/REELS_GOLD_STANDARD.md)",
        "> ",
        "> **Acto 1 · Intro 3D fotorrealista fiel al guion (`0 → 15–18 s`):** cada sustantivo del audio aparece como objeto 3D real (`Blender 5.0.1` **`1080×1920` nativo @ `24 spp`**, Raytracing, Motion Blur, volumétricos/*god-rays*/nubes reales, `Ocean Modifier` res 16, **interpolación óptica `minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1`**). Alternativa ultrarrápida: **6 skills Three.js/GLSL** (`MengTo/Skills` + `threejs-volumetric-clouds`). Conservar `base_*.mp4` para re-renderizar subtítulos/márgenes con `--reuse-base`.",
        "> ",
        "> - **Reels (`1080×1920 @ 60 fps`):** márgenes seguros reforzados (**−10 % extra** arriba y abajo: `hud-top: 252px`, `captions: bottom 340px / height 190px`, `footer: 248px`, `scrim-t: 390px`, `scrim-b: 580px`, `yt-scene: 310px 62px 460px`, `cta-scene: 310px 46px 430px`), header prominente `MÓDULO {id} · {Título oficial corto}` (`27 px`) + anillo segundero + **subtítulos +30 % más grandes (`68 / 60 / 54 px`) con pill `#facc15` de `0.00 s` al final.**",
        "> - **Cierre obligatorio (Reels y YouTube):** tarjeta YouTube 2.5D con **`youtube.com/@jovenesstem`** + CTA con captura real de `jovenesstem.com`, **click 3D colorido** en `¡Comienza gratis hoy! →`, foto circular de Alberto, **`BASADO EN [Bluebook · Alberto Yépiz]`** y **`ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`**.",
        f"> - **YouTube (`1920×1080 @ 60 fps`):** **Acto 1 Intro 3D fotorrealista 16:9** fiel al guion (`Blender 5.0.1 PBR 1920×1080 @ 24 spp` + **`minterpolate` 30→60 fps** o `Three.js+GLSL 60 fps`, auto-detectado por `render_youtube.py` vía `--intro3d-video`, `engine/assets/intros/<id>_youtube_intro3d*.mp4` o `engine/scenes/yt_<id>_intro3d.py`, fallback Manim 16:9) → estudio oscuro `yt_studio_v9_gold` + **subtítulos fluidos ASS `\\kf` `76 px` (`MarginV=175`, arriba del ecualizador; `52 px` en CTA)** + **encuadre hablado automático de Industrias/Campo laboral y Preguntas de reflexión** → cierre 16:9 con click 3D (`youtube_cta_3d_builder.py`).",
        "> - **Regla de audio:** `yepzhi.com` **nunca** se pronuncia (solo crédito visual `creado por yepzhi.com`).",
        "",
        "---",
        "",
        "## Índice rápido",
        "",
        "| Módulo | HUD Oficial | Motor Principal R1 / R2 | Estado |",
        "|---|---|---|---|",
    ]
    for m in mods:
        mid = m["id"]
        c = CURATED[mid]
        r1 = by_script.get(mid, {}).get(1, {})
        r2 = by_script.get(mid, {}).get(2, {})
        tl = assign_tools(mid, m["title"], r1.get("script", ""), r2.get("script", ""))
        lines.append(f"| `{mid}` | `MÓDULO {mid} · {short_title(m['title'])}` | {tl['r1_primary']} / {tl['r2_primary']} | {c['status']} |")

    lines.extend(["", "---", ""])
    for m in mods:
        mid = m["id"]
        title = m["title"]
        st = short_title(title)
        c = CURATED[mid]
        r1 = by_script.get(mid, {}).get(1, {})
        r2 = by_script.get(mid, {}).get(2, {})
        tl = assign_tools(mid, title, r1.get("script", ""), r2.get("script", ""))
        kps = by_kp.get(mid, [])[:4]
        yt_p1, yt_p2, yt_acc = c["yt_assets"]

        r1_p1 = _v4_clean_scene(c["r1_p1"])
        r1_p2 = _v4_clean_scene(c["r1_p2"])
        r2_p1 = _v4_clean_scene(c["r2_p1"])
        r2_p2 = _v4_clean_scene(c["r2_p2"])
        r1_eng = _v4_engine_note(mid, r1_p1, r1_p2, title)
        r2_eng = _v4_engine_note(mid, r2_p1, r2_p2, title)

        lines.extend([
            f"## Módulo `{mid}` — {title}",
            f"- **HUD:** `MÓDULO {mid} · {st}` · **Estado:** `{c['status']}`",
            "",
            f"### Reel `{mid}_reel1` — *{r1.get('title', 'Slot 1')}*",
            f"- **Herramientas:** Principal: **`{tl['r1_primary']}`** · Apoyo: `{tl['r1_secondary']}` · Base: `{tl['always']}`",
            f"- **Motor Acto 1 (`gold_standard_v4_final`):** {r1_eng} · caché `--reuse-base`.",
            f"- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**",
            f"  - *Plano 1:* {r1_p1}",
            f"  - *Plano 2:* {r1_p2}",
            f"- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** {fmt_beats(c['r1_beats'])}",
            f"- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.",
            "",
            f"### Reel `{mid}_reel2` — *{r2.get('title', 'Slot 2')}*",
            f"- **Herramientas:** Principal: **`{tl['r2_primary']}`** · Apoyo: `{tl['r2_secondary']}` · Base: `{tl['always']}`",
            f"- **Motor Acto 1 (`gold_standard_v4_final`):** {r2_eng} · caché `--reuse-base`.",
            f"- **Acto 1 (visual protagonista fiel al guion `0 → 15–18 s`, cero primitivas desconectadas):**",
            f"  - *Plano 1:* {r2_p1}",
            f"  - *Plano 2:* {r2_p2}",
            f"- **Acto 2 (Manim 60 fps / cartas + subtítulos `68 / 60 / 54 px` en `bottom: 340px`, márgenes `hud: 252px` / `footer: 248px`):** {fmt_beats(c['r2_beats'])}",
            f"- **Cierre:** Tarjeta YouTube 2.5D (`youtube.com/@jovenesstem`) + CTA **click 3D colorido** en `jovenesstem.com` real + foto circular + `BASADO EN [Bluebook · Alberto Yépiz]` + `ALINEADO A [NGSS] [CSTA K-12] [SEP CONOCER · EC0049] [Open Badges 3.0 · W3C]`.",
            "",
            f"### YouTube `{mid}_youtube` (`1920×1080 @ 60 fps` · `gold_standard_v4_final`)",
            f"- **Acto 1 · Intro 3D fotorrealista 16:9 (`0 → 12–18 s`, obligatorio):** adaptar en panorámico `1920×1080` la escena única del módulo (`{r1_p1}` → `{r1_p2}`; ref. assets `{yt_p1}` → `{yt_p2}`, acento `{yt_acc}`). Auto-detección en `render_youtube.py`: `--intro3d-video` → `engine/assets/intros/{mid}_youtube_intro3d*.mp4` → `engine/scenes/yt_{mid.replace('.', '_')}_intro3d.py` (fallback Manim 16:9).",
            f"- **Acto 2 (`yt_studio_v9_gold`):** storyboard `engine/youtube_storyboards/{mid}.json` (`visual_profile: gold_standard_v4_final`), etiqueta `CONCEPTO CLAVE`, subtítulos fluidos **ASS `\\kf` `76 px` (`MarginV=175`)**.",
            f"- **Encuadre hablado final (automático en `render_youtube.py`):**",
            f"  - *Conexiones profesionales / Campo laboral:* explica dónde podría trabajar el estudiante e industrias reales donde aplica el módulo.",
            f"  - *Preguntas de reflexión:* explica para qué sirven (poner a prueba el criterio, conectar con problemas reales y prepararse para el tutor de IA en `jovenesstem.com`).",
            f"- **Acto 3 (Cierre 16:9 CTA 3D):** `engine/youtube_cta_3d_builder.py` (click 3D en `jovenesstem.com`, foto circular, `youtube.com/@jovenesstem` y 4 estándares).",
        ])
        if kps:
            kp_short = " · ".join(k.split("(", 1)[0].split(":", 1)[0].strip() for k in kps)
            lines.append(f"- **Conceptos clave:** {kp_short}.")
        lines.extend(["", "---", ""])
    return "\n".join(lines).rstrip() + "\n"


def main():
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    pf = json.loads(PREFILLED_PATH.read_text(encoding="utf-8"))
    by_script: dict[str, dict[int, dict]] = {}
    for row in pf:
        mid = str(row.get("module_id") or "")
        if mid.startswith(("0.", "1.")):
            by_script.setdefault(mid, {})[int(row.get("slot") or 1)] = row

    by_kp: dict[str, list[str]] = {}
    if MODULES_PATH.exists():
        mraw = json.loads(MODULES_PATH.read_text(encoding="utf-8"))
        for ch in mraw.get("chapters", []):
            for m in ch.get("modules", []):
                mid = str(m.get("id") or "")
                if mid.startswith(("0.", "1.")):
                    by_kp[mid] = [str(x).strip() for x in (m.get("keyPoints") or []) if str(x).strip()]

    cap0_mods = [m for m in cat.get("modules", []) if str(m.get("id", "")).startswith("0.")]
    cap1_mods = [m for m in cat.get("modules", []) if str(m.get("id", "")).startswith("1.")]
    assert len(cap0_mods) == 10, f"Esperaba 10 módulos CAP 0, obtuve {len(cap0_mods)}"
    assert len(cap1_mods) == 41, f"Esperaba 41 módulos CAP 1, obtuve {len(cap1_mods)}"
    missing = [m["id"] for m in cap0_mods + cap1_mods if m["id"] not in CURATED]
    assert not missing, f"Faltan módulos en CURATED: {missing}"

    OUT_CAP0_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_CAP0_MD.write_text(
        render_chapter_md("0", "Mindset STEM & Fundamentos", cap0_mods, by_script, by_kp),
        encoding="utf-8",
    )
    OUT_CAP1_MD.write_text(
        render_chapter_md("1", "Génesis Cósmica y Astrofísica", cap1_mods, by_script, by_kp),
        encoding="utf-8",
    )

    json_payload = {
        "visual_profile": "gold_standard_v4_final",
        "fps_default": 60,
        "reels_layout": {
            "hud_top_px": 252,
            "captions_bottom_px": 340,
            "captions_height_px": 190,
            "captions_sizes_px": [68, 60, 54],
            "footer_bottom_px": 248,
            "scrim_top_px": 390,
            "scrim_bottom_px": 580,
            "yt_padding_px": [310, 62, 460],
            "cta_padding_px": [310, 46, 430],
        },
        "chapters": {"0": "Mindset STEM & Fundamentos", "1": "Génesis Cósmica y Astrofísica"},
        "modules": {},
    }
    for m in cap0_mods + cap1_mods:
        mid = m["id"]
        c = CURATED[mid]
        r1 = by_script.get(mid, {}).get(1, {})
        r2 = by_script.get(mid, {}).get(2, {})
        yt_p1, yt_p2, yt_acc = c["yt_assets"]
        tl = assign_tools(mid, m["title"], r1.get("script", ""), r2.get("script", ""))
        r1_p1 = _v4_clean_scene(c["r1_p1"])
        r1_p2 = _v4_clean_scene(c["r1_p2"])
        r2_p1 = _v4_clean_scene(c["r2_p1"])
        r2_p2 = _v4_clean_scene(c["r2_p2"])
        r1_eng = _v4_engine_note(mid, r1_p1, r1_p2, m["title"])
        r2_eng = _v4_engine_note(mid, r2_p1, r2_p2, m["title"])
        json_payload["modules"][mid] = {
            "id": mid,
            "title": m["title"],
            "hud_title": f"MÓDULO {mid} · {short_title(m['title'])}",
            "status": c["status"],
            "tools": tl,
            "reel1": {
                "title": r1.get("title", ""),
                "primary_tool": tl["r1_primary"],
                "secondary_tool": tl["r1_secondary"],
                "act1_engine": r1_eng,
                "act1_3d": [r1_p1, r1_p2],
                "act2_cards": [{"kicker": k, "label": v} for k, v in c["r1_beats"]],
            },
            "reel2": {
                "title": r2.get("title", ""),
                "primary_tool": tl["r2_primary"],
                "secondary_tool": tl["r2_secondary"],
                "act1_engine": r2_eng,
                "act1_3d": [r2_p1, r2_p2],
                "act2_cards": [{"kicker": k, "label": v} for k, v in c["r2_beats"]],
            },
            "youtube_intro_3d": {
                "required_3d_16x9": True,
                "engine": r1_eng,
                "scenes_16x9": [r1_p1, r1_p2],
                "part1_asset": yt_p1,
                "part2_asset": yt_p2,
                "accent": yt_acc,
                "auto_discovery": [
                    "--intro3d-video",
                    f"engine/assets/intros/{mid}_youtube_intro3d.mp4",
                    f"engine/scenes/yt_{mid.replace('.', '_')}_intro3d.py",
                ],
                "spoken_framing": ["conexiones_profesionales", "preguntas_reflexion"],
            },
        }
    OUT_JSON.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Estampar visual_profile="gold_standard_v2" en todos los storyboards CAP 0 y CAP 1 (sin perder escenas)
    stamped = 0
    for m in cap0_mods + cap1_mods:
        sb_path = SB_DIR / f"{m['id']}.json"
        if not sb_path.exists():
            continue
        raw = json.loads(sb_path.read_text(encoding="utf-8"))
        raw["visual_profile"] = "gold_standard_v4_final"
        raw["version"] = "gold_standard_v4_final"
        sb_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stamped += 1

    print(f"OK: CAP0={len(cap0_mods)} CAP1={len(cap1_mods)} | stamped_storyboards={stamped}")
    print(f"  -> {OUT_CAP0_MD}")
    print(f"  -> {OUT_CAP1_MD}")
    print(f"  -> {OUT_JSON}")


if __name__ == "__main__":
    main()
