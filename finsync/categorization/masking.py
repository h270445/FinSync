"""Mask people's names in a record's text before it is sent to a language model.

Bank texts can carry a person's name: a sole trader's card terminal ("KOVACS JANOS EV",
"SumUp *Minta Anna") or the payee of a transfer ("-12 000 Ft, Minta Anna Beata"). The live LLM call
sends a record's merchant and description ([ADR 0013](../../docs/architecture/decisions/0013-llm-in-the-live-flow.md)
point 5), so the supervisor asked to think through masking such names first (2026-12-01). The rules,
the alternatives and what they cannot catch are in
[ADR 0015](../../docs/architecture/decisions/0015-mask-names-before-the-llm-call.md).

The rules are deterministic and need no dependency:

1. **Known given names.** A run of Hungarian given names from a fixed list (accents and case ignored),
   with one adjacent surname-like word (left first, as Hungarian puts the family name first, otherwise
   right), becomes ``[NAME]``. "Minta Anna Beata" and "Anna Minta" both become ``[NAME]``.
2. **Sole-trader marker.** When the text has ``e.v.``/``ev``/``egyéni vállalkozó`` and rule 1 found
   nothing, the two words before the marker (after it, when it comes first) become ``[NAME]``;
   "KOVACS J. EV" becomes "[NAME] EV".

Words that describe the business (legal forms, payment-terminal prefixes, common shop words such as
"FODRASZAT") are never taken as a surname, so the part of the text that tells the category stays. When
in doubt the rules mask more rather than less: a shop named after a given name ("ANNA CUKRASZDA")
loses the name but keeps "CUKRASZDA". Given names that are also common Hungarian nouns (Virág, Rózsa,
Ibolya, Hajnal) are left out of the list, so a flower shop stays a flower shop.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

MASK = "[NAME]"
MASKING_VERSION = "mask-1"

# Common Hungarian given names (male and female), written without accents in upper case; matched
# after the same folding. Names that are also everyday nouns are left out on purpose (see above).
GIVEN_NAMES = frozenset("""
ADAM AKOS ANDRAS ANTAL ARON ARPAD ATTILA BALAZS BALINT BARNABAS BELA BENCE BENEDEK BERTALAN BOTOND
CSABA DANIEL DAVID DENES DEZSO DOMINIK ELEMER ENDRE ERIK ERNO ERVIN FERENC FULOP GABOR GELLERT GERGELY
GERGO GEZA GYORGY GYOZO GYULA HENRIK HUNOR IMRE ISTVAN IVAN JANOS JENO JOZSEF KALMAN KAROLY KORNEL
KRISTOF KRISZTIAN LAJOS LASZLO LEVENTE LORINC MARCELL MARK MARTIN MATE MATYAS MIHALY MIKLOS MILAN
NANDOR NORBERT OLIVER OTTO PAL PATRIK PETER RICHARD ROBERT ROLAND RUDOLF SANDOR SZABOLCS SZILARD
TAMAS TIBOR TIVADAR VIKTOR VILMOS VINCE ZALAN ZOLTAN ZSOLT ZSOMBOR
ADRIENN AGNES ALEXANDRA ANDREA ANITA ANNA ARANKA BARBARA BEATA BIANKA BOGLARKA BRIGITTA CSILLA DORA
DORINA EDIT EMESE EMMA ENIKO ERIKA ERZSEBET ESZTER ETELKA EVA FANNI FLORA GABRIELLA GIZELLA GRETA
HAJNALKA HANNA ILDIKO ILONA IREN JOLAN JUDIT JULIANNA KATA KATALIN KINGA KITTI KLARA KRISZTINA LAURA
LENA LILI LILLA LUCA MAGDOLNA MARGIT MARIA MELINDA MONIKA NIKOLETT NOEMI NORA ORSOLYA PANNA PETRA
PIROSKA REKA RENATA ROZALIA SARA SZILVIA TEREZ TEREZIA TIMEA VERONIKA VIKTORIA VIVIEN ZOE ZSOFIA
ZSUZSANNA
""".split())

# Words that are never taken as a surname: legal forms, sole-trader markers, payment-terminal prefixes,
# common shop words and the words banks put around a payee. Folded like the given names.
NOT_A_SURNAME = frozenset("""
TO FROM FOR BY PAYMENT CARD TRANSFER RESZERE RESZEROL ATUTALAS UTALAS KARTYAS VASARLAS FIZETES BEFIZETES
JOVAIRAS TERHELES KOZLEMENY DR DR. IFJ IFJ. ID ID. OZV OZV.
KFT BT ZRT NYRT KKT EV E.V. EGYENI VALLALKOZO VALLALKOZAS ES A AZ
SUMUP MYPOS SQ ZETTLE IZ PAYPAL SIMPLEPAY BARION POS
ABC BOLT UZLET ARUHAZ PIAC PEKSEG PEK CUKRASZDA KAVEZO BUFE ETTEREM VENDEGLO CSARDA PIZZERIA BISZTRO
HUS HENTES ZOLDSEG GYUMOLCS DOHANYBOLT TRAFIK PATIKA GYOGYSZERTAR FODRASZAT FODRASZ SZALON KOZMETIKA
MANIKUR MASSZAZS SZERVIZ AUTOSZERVIZ GUMIS VIRAGBOLT KONYVESBOLT PAPIRBOLT OPTIKA FOTO NYOMDA MOSODA
TAXI SZALLITAS FUVAR APARTMAN PANZIO VENDEGHAZ SZALLAS HAZ OTTHON STUDIO MUHELY KFT. BT. ZRT.
""".split())

# "e.v." and "egyéni vállalkozó" anywhere; a bare "ev" only at the end of the text or before a comma,
# so "MOL EV TOLTES" (electric-vehicle charging) is not read as a sole trader.
_MARKER = re.compile(
    r"(?<!\w)(?:e\.\s?v\.|egy[ée]ni\s+v[áa]llalkoz[óo]|ev\.?(?=\s*(?:[,;]|$)))", re.IGNORECASE
)
_MARKER_WORDS = frozenset({"EV", "E.V", "E.V.", "EGYENI", "VALLALKOZO"})
_TOKEN = re.compile(r"\S+")
_EDGE_PUNCTUATION = "*.,;:!?()[]\"'/-"


@dataclass(frozen=True)
class Masked:
    text: str | None
    names: int  # how many names were masked


def fold(word: str) -> str:
    """Upper case without accents and edge punctuation: "Józsefné," -> "JOZSEFNE"."""
    plain = unicodedata.normalize("NFKD", word.strip(_EDGE_PUNCTUATION))
    return "".join(ch for ch in plain if not unicodedata.combining(ch)).upper()


def _is_given_name(word: str) -> bool:
    return fold(word) in GIVEN_NAMES


def _is_surname_like(word: str) -> bool:
    """A capitalised word of letters (an initial like "J." counts) that does not describe the business."""
    core = word.strip(_EDGE_PUNCTUATION)
    if not core or not core[0].isupper() or not core.replace("-", "").isalpha():
        return False
    folded = fold(word)
    return folded not in NOT_A_SURNAME and folded not in GIVEN_NAMES and folded not in _MARKER_WORDS


def mask_names(text: str | None) -> Masked:
    """The text with people's names replaced by ``[NAME]``, and how many names were replaced."""
    if not text:
        return Masked(text, 0)
    tokens = [(match.start(), match.end()) for match in _TOKEN.finditer(text)]
    words = [text[start:end] for start, end in tokens]
    spans: list[tuple[int, int]] = []  # token index ranges [first, last]

    index = 0
    while index < len(words):
        if not _is_given_name(words[index]):
            index += 1
            continue
        first = last = index
        while last + 1 < len(words) and _is_given_name(words[last + 1]):
            last += 1
        if first > 0 and _is_surname_like(words[first - 1]) and not _covered(spans, first - 1):
            first -= 1
        elif last + 1 < len(words) and _is_surname_like(words[last + 1]):
            last += 1
        spans.append((first, last))
        index = last + 1

    if not spans:
        marker = _find_marker(text, tokens)
        if marker is not None:
            first_marker, last_marker = marker
            before = [i for i in range(max(0, first_marker - 2), first_marker) if _is_surname_like(words[i])]
            after = [i for i in range(last_marker + 1, min(len(words), last_marker + 3)) if _is_surname_like(words[i])]
            chosen = before or after
            if chosen:
                spans.append((chosen[0], chosen[-1]))

    if not spans:
        return Masked(text, 0)
    pieces, cursor = [], 0
    for first, last in sorted(spans):
        start, end = tokens[first][0], tokens[last][1]
        # Sentence punctuation after the name stays: "Anna Minta," -> "[NAME],". A dot stays masked ("J.").
        end -= len(words[last]) - len(words[last].rstrip(",;:"))
        pieces.append(text[cursor:start] + _prefix(words[first]) + MASK)
        cursor = end
    pieces.append(text[cursor:])
    return Masked("".join(pieces), len(spans))


def _find_marker(text: str, tokens: list[tuple[int, int]]) -> tuple[int, int] | None:
    """The first and last token index of the first sole-trader marker, or None."""
    match = _MARKER.search(text)
    if match is None:
        return None
    inside = [i for i, (start, end) in enumerate(tokens) if start < match.end() and end > match.start()]
    return inside[0], inside[-1]


def _prefix(word: str) -> str:
    """Keeps a payment-terminal star: "*Minta" -> "*[NAME]"."""
    return word[: len(word) - len(word.lstrip("*"))]


def _covered(spans: list[tuple[int, int]], index: int) -> bool:
    return any(first <= index <= last for first, last in spans)
