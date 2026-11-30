"""Die Zitatgrenze: kein woertlicher Lauf ab N Woertern zugleich im Original und im eigenen Text.

Eine Auswertung gibt wieder, sie schreibt nicht ab. Geprueft wird ohne Modell: beide Texte gehen in dieselbe
Vergleichsform (``normal``), werden in Woerter zerlegt (``vergleichswoerter``), und jeder Lauf von ``woerter``
aufeinanderfolgenden Woertern des eigenen Texts wird im Original gesucht. Ein Treffer nennt die **Fundstelle** des
Absatzes, in dem der Lauf im Original beginnt.

**Vergleichsform** (``normal``): Unicode NFKC (Ligaturen), Trennstrich am Zeilenende entfernt, unsichtbare
Formatzeichen (Kategorie Cf: weiches Trennzeichen, Null-Breite-Zeichen, Wortverbinder, BOM) entfernt, typografische
Anfuehrungszeichen, Apostrophe und Striche vereinheitlicht, Leerraum zu einem Leerzeichen, Gross- und
Kleinschreibung ignoriert. Dieselbe Form taugt fuer die Frage, ob ein woertlicher Beleg im Original steht
(``auszug_steht_im_text``).

**Woerter** (``vergleichswoerter``): die Wortzeichen-Folgen der Vergleichsform; Fussnotenzeichen (``[12]`` und an
ein Wort gehaengte Ziffern wie ``Studie12``) fallen auf beiden Seiten weg, sonst risse ein Zitat ohne die Ziffer den
Lauf. Fundstellen-Marken ``K<k>.<a>`` im eigenen Text unterbrechen keinen Lauf (sie werden vorher entfernt).

**Fundstellen** (``absaetze``): Absatz = Block zwischen Leerzeilen, gezaehlt ``K<Kapitel>.<Absatz>``, beide ab 1.

Reine Funktionen: kein Dateisystem, kein Netz, kein Modell.
"""

from __future__ import annotations

import functools
import re
import sys
import unicodedata
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

#: Vorgabe der Grenze in Woertern.
WOERTER = 30

_TRENNSTRICH = re.compile("(?<=\\w)[-\u00ad\u2010\u2011][ \\t]*\\n\\s*(?=\\w)")
_WEICH = re.compile("\u00ad")
_ZEICHEN = str.maketrans(
    {
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u201f": '"',
        "\u00ab": '"',
        "\u00bb": '"',
        "\u2039": "'",
        "\u203a": "'",
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u00b4": "'",
        "`": "'",
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2015": "-",
        "\u2212": "-",
    }
)
_LEER = re.compile(r"\s+")
_WORT = re.compile(r"\w+")
#: Eine Marke im eigenen Text unterbricht keinen woertlichen Lauf (sie wird vor dem Vergleich entfernt).
_MARKE_IM_TEXT = re.compile(r"[\[(]?(?<![\w.])K\d+\.\d+(?!\d)[\])]?")
_FUSSNOTE_KLAMMER = re.compile(r"\[\d+\]")
_FUSSNOTE_ANGEHAENGT = re.compile(r"(?<=[^\W\d])\d+\b")


@functools.cache
def _formatzeichen() -> dict[int, None]:
    """Uebersetzungstabelle: jedes Zeichen der Unicode-Kategorie Cf wird entfernt (einmal je Prozess gebaut)."""
    return {c: None for c in range(sys.maxunicode + 1) if unicodedata.category(chr(c)) == "Cf"}


def normal(text: str) -> str:
    """Die Vergleichsform eines Textes (Modulkopf); dieselbe fuer Auszug und Original."""
    t = unicodedata.normalize("NFKC", text)
    t = _TRENNSTRICH.sub("", t)
    t = _WEICH.sub("", t)
    t = t.translate(_formatzeichen())
    t = t.translate(_ZEICHEN)
    return _LEER.sub(" ", t).strip().casefold()


def auszug_steht_im_text(auszug: str | None, text: str) -> bool:
    """Steht der Auszug (nicht leer) nach `normal` woertlich im Text? Ein erfundener Beleg traegt nie."""
    if not isinstance(auszug, str):
        return False
    a = normal(auszug)
    return bool(a) and a in normal(text)


def vergleichswoerter(text: str) -> list[str]:
    """Die Woerter eines Textes nach `normal`, ohne Fussnotenzeichen — dieselbe Form fuer Original und Text."""
    t = _FUSSNOTE_KLAMMER.sub(" ", normal(text))
    return _WORT.findall(_FUSSNOTE_ANGEHAENGT.sub("", t))


def absaetze(kapitel: Sequence[str]) -> list[tuple[str, str]]:
    """Je Kapiteltext seine Absaetze (Bloecke zwischen Leerzeilen, leere fallen weg) mit Fundstelle `K<k>.<a>`."""
    aus: list[tuple[str, str]] = []
    for k, text in enumerate(kapitel, start=1):
        bloecke = [a for a in text.split("\n\n") if a.strip()]
        aus += [(f"K{k}.{a}", block) for a, block in enumerate(bloecke, start=1)]
    return aus


class Zitatgrenze:
    """Das Original als Folge `(fundstelle, absatz)`; `treffer` prueft einen Text gegen die Grenze.

    Der Index aller Laeufe des Originals entsteht einmal beim Anlegen; danach ist das Objekt nur lesend und darf
    von mehreren Threads zugleich gefragt werden."""

    def __init__(self, original: Sequence[tuple[str, str]], *, woerter: int = WOERTER) -> None:
        if woerter < 1:
            raise ValueError(f"woerter: mindestens 1, nicht {woerter}")
        self.woerter = woerter
        alle: list[str] = []
        stelle: list[str] = []
        for fundstelle, text in original:
            neu = vergleichswoerter(text)
            alle += neu
            stelle += [fundstelle] * len(neu)
        laeufe: dict[tuple[str, ...], str] = {}
        for i in range(len(alle) - woerter + 1):
            laeufe.setdefault(tuple(alle[i : i + woerter]), stelle[i])
        self._laeufe = laeufe

    def treffer(self, text: str) -> list[str]:
        """Die Fundstellen jedes woertlichen Laufs von mindestens `woerter` Woertern, der zugleich im Text und im
        Original steht, in Reihenfolge und ohne Doppel; leer, wenn keiner."""
        woerter = vergleichswoerter(_MARKE_IM_TEXT.sub(" ", text))
        n = self.woerter
        gefunden = (self._laeufe.get(tuple(woerter[i : i + n])) for i in range(len(woerter) - n + 1))
        return list(dict.fromkeys(t for t in gefunden if t is not None))
