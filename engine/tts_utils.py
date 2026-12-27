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


_TTS_REPLACEMENTS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"\bAT&T\b"), "A T y T"),
    (re.compile(r"\s&\s"), " y "),
    (re.compile(r"\bC\+\+"), "C más más"),
    (re.compile(r"\bHSPA\+"), "H S P A plus"),
    (re.compile(r"\bTCP/IP\b"), "T C P I P"),
    (re.compile(r"\bCSMA/CA\b"), "C S M A C A"),
    (re.compile(r"\bHTTP/2\b"), "H T T P 2"),
    (re.compile(r"\bPS/2\b"), "P S 2"),
    (re.compile(r"(?<!\w)\.NET\b"), "punto NET"),
    (re.compile(r"\bNode\.js\b", re.IGNORECASE), "Node J S"),
]

_SUB_RESTORE_REPLACEMENTS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"\bA T y T\b"), "AT&T"),
    (re.compile(r"\bC más más\b", re.IGNORECASE), "C++"),
    (re.compile(r"\bH S P A plus\b", re.IGNORECASE), "HSPA+"),
    (re.compile(r"\bT C P I P\b", re.IGNORECASE), "TCP/IP"),
    (re.compile(r"\bC S M A C A\b", re.IGNORECASE), "CSMA/CA"),
    (re.compile(r"\bH T T P 2\b", re.IGNORECASE), "HTTP/2"),
    (re.compile(r"\bP S 2\b", re.IGNORECASE), "PS/2"),
    (re.compile(r"\bpunto NET\b", re.IGNORECASE), ".NET"),
    (re.compile(r"\bNode J S\b", re.IGNORECASE), "Node.js"),
]


def prepare_tts_text(text: str) -> str:
    """
    Prepara texto para Edge TTS (es-MX-DaliaNeural):
    - Nunca pronuncia stemos.org, stemOS ni yepzhi.com.
    - Separa 'jovenesstem.com' -> 'Jóvenes STEM.com' para que la voz pronuncie
      claramente 'Jóvenes STEM punto com'.
    - Separa 'JóvenesSTEM' -> 'Jóvenes STEM' para mejor dicción.
    - Convierte siglas y símbolos técnicos (C++, TCP/IP, .NET, Node.js, etc.)
      a una forma pronunciable en español.
    """
    t = str(text or "")
    t = _FORBIDDEN_BRAND_RE.sub("", t)
    t = _DOMAIN_VARIANTS_RE.sub("Jóvenes STEM.com", t)
    t = _STANDALONE_BRAND_RE.sub("Jóvenes STEM", t)
    t = _SINGULAR_BRAND_RE.sub("Joven STEM", t)
    for pat, repl in _TTS_REPLACEMENTS:
        t = pat.sub(repl, t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def normalize_subtitle_text(text: str) -> str:
    """
    Normaliza subtítulos VTT generados desde TTS para mostrar 'jovenesstem.com',
    'JóvenesSTEM' y siglas técnicas limpias (C++, TCP/IP, .NET, Node.js) en pantalla.
    """
    t = str(text or "")
    t = _SUB_DOMAIN_RE.sub("jovenesstem.com", t)
    t = _SUB_BRAND_RE.sub("JóvenesSTEM", t)
    t = _SUB_SINGULAR_RE.sub("JovenSTEM", t)
    for pat, repl in _SUB_RESTORE_REPLACEMENTS:
        t = pat.sub(repl, t)
    return t
