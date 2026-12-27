"""Utilidades compartidas de pronunciación TTS y normalización de subtítulos."""
import re

_FORBIDDEN_BRAND_RE = re.compile(
    r"\b(?:https?://)?(?:www\.)?(?:stemos\.org|stemos|yepzhi\.com)\b",
    re.IGNORECASE,
)
_DOMAIN_VARIANTS_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:j[oó]venes\s*stem)\.com\b",
    re.IGNORECASE,
)
_STANDALONE_BRAND_RE = re.compile(
    r"\b(j[oó]venes)(?:stem)\b(?!\.com)",
    re.IGNORECASE,
)
_SINGULAR_BRAND_RE = re.compile(
    r"\bjoven\s*stem\b(?!\.com)",
    re.IGNORECASE,
)
_SUB_DOMAIN_RE = re.compile(
    r"\bj[oó]venes\s+stem\s*(?:\.\s*com|punto\s+com)\b",
    re.IGNORECASE,
)
_SUB_BRAND_RE = re.compile(
    r"\bj[oó]venes\s+stem\b(?!\.com)",
    re.IGNORECASE,
)
_SUB_SINGULAR_RE = re.compile(
    r"\bjoven\s+stem\b(?!\.com)",
    re.IGNORECASE,
)


def prepare_tts_text(text: str) -> str:
    """
    Prepara texto para Edge TTS (es-MX-DaliaNeural):
    - Nunca pronuncia stemos.org, stemOS ni yepzhi.com.
    - Separa 'jovenesstem.com' -> 'Jóvenes STEM.com' para que la voz pronuncie
      claramente 'Jóvenes STEM punto com'.
    - Separa 'JóvenesSTEM' -> 'Jóvenes STEM' para mejor dicción.
    """
    t = str(text or "")
    t = _FORBIDDEN_BRAND_RE.sub("", t)
    t = _DOMAIN_VARIANTS_RE.sub("Jóvenes STEM.com", t)
    t = _STANDALONE_BRAND_RE.sub("Jóvenes STEM", t)
    t = _SINGULAR_BRAND_RE.sub("Joven STEM", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def normalize_subtitle_text(text: str) -> str:
    """
    Normaliza subtítulos VTT generados desde TTS para mostrar 'jovenesstem.com'
    y 'JóvenesSTEM' limpios en pantalla.
    """
    t = str(text or "")
    t = _SUB_DOMAIN_RE.sub("jovenesstem.com", t)
    t = _SUB_BRAND_RE.sub("JóvenesSTEM", t)
    t = _SUB_SINGULAR_RE.sub("JovenSTEM", t)
    return t
