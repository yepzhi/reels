#!/usr/bin/env python3
"""Generador de captions cortos y directos para Instagram Reels / YouTube."""
import re
import unicodedata

_CHAPTER_META = {
    0: ("⚡", ["#EducacionSTEM", "#FuturoSTEM", "#CienciaYTecnologia"]),
    1: ("🌌", ["#Astrofisica", "#Universo", "#Cosmos"]),
    2: ("⚛️", ["#Fisica", "#Quimica", "#Biologia"]),
    3: ("📡", ["#Redes", "#Telecomunicaciones", "#Tecnologia"]),
    4: ("🔌", ["#Electronica", "#Hardware", "#Ingenieria"]),
    5: ("💻", ["#Programacion", "#InteligenciaArtificial", "#Codigo"]),
    6: ("🚀", ["#NuevasTecnologias", "#Innovacion", "#Futuro"]),
}

_STOPWORDS = {
    "para", "como", "sobre", "entre", "desde", "hasta", "donde", "cuando",
    "porque", "quien", "esta", "este", "estos", "estas", "todo", "toda",
    "todos", "todas", "unos", "unas", "pero", "sino", "mas", "menos",
    "muy", "solo", "aqui", "alla", "mundo", "guia", "modulo", "parte",
    "capitulo", "intro", "curso", "clase", "completa", "jovenesstem",
}


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _ch_num(module_id: str) -> int:
    try:
        return int(str(module_id).split(".")[0])
    except Exception:
        return 0


def _title_hashtags(title: str, limit: int = 2) -> list[str]:
    clean = _strip_accents(str(title or ""))
    tokens = re.findall(r"[A-Za-z0-9]{4,}", clean)
    tags = []
    seen = set()
    for tok in tokens:
        low = tok.lower()
        if low in _STOPWORDS or low in seen:
            continue
        seen.add(low)
        tag = f"#{tok[:1].upper()}{tok[1:].lower()}" if not tok.isupper() else f"#{tok}"
        tags.append(tag)
        if len(tags) >= limit:
            break
    return tags


def _shorten(text: str, max_len: int = 135) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    # Avoid accidentally mentioning stemos
    clean = re.sub(r"\b(?:stemos\.org|stemos)\b", "", clean, flags=re.IGNORECASE).strip()
    clean = re.sub(r"\s+", " ", clean)
    if len(clean) <= max_len:
        return clean
    cut = clean[:max_len].rsplit(" ", 1)[0].rstrip(" ,.;:")
    return f"{cut}…"


def build_ig_caption(
    module_id: str,
    title: str,
    hook: str = "",
    slot: str | int = 1,
) -> str:
    ch = _ch_num(module_id)
    emoji, ch_tags = _CHAPTER_META.get(ch, _CHAPTER_META[0])
    lead = _shorten(hook or title or f"Módulo {module_id}", max_len=135)
    is_yt = str(slot) == "youtube"
    cta = (
        "📺 Clase completa 1080p en YouTube · Aprende gratis con tutor IA en 👉 jovenesstem.com"
        if is_yt
        else "🎬 Clase completa en YouTube · Aprende gratis con tutor IA en 👉 jovenesstem.com"
    )

    tags = ["#JovenesSTEM", "#STEM"]
    seen = {t.lower() for t in tags}
    for candidate in ch_tags:
        if candidate.lower() not in seen:
            seen.add(candidate.lower())
            tags.append(candidate)
        if len(tags) >= 5:
            break

    return (
        f"{emoji} {lead}\n\n"
        f"{cta}\n\n"
        f"Creado por @yepzhi · Síguenos en @jovenesstem\n"
        f"{' '.join(tags)}"
    )
