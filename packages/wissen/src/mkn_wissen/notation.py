"""Die Datei-Notation der Wissensablage: bilden, pruefen, zerlegen.

Ein Dokument der Kette heisst::

    jjjj[-mm[-tt]]-autor-kurztitel[-<form>][_vNN].<endung>

- **Datum** (``Datum``): nie genauer als bekannt — nur das Jahr, Jahr und Monat oder der ganze Tag. Ein Buch, von
  dem nur das Jahr bekannt ist, bekommt kein erfundenes Tagesdatum.
- **Autor und Kurztitel** gehen durch ``slug``: Kleinbuchstaben, Umlaute ausgeschrieben (ä → ae, ß → ss), andere
  Zeichen ohne Akzent, Ziffern bleiben, ein Komma zwischen Ziffern wird zum Dezimalpunkt; jedes andere Zeichen wird
  ein Bindestrich, nie zwei hintereinander, keiner am Rand. Bleibt nach dem Slug nichts, bricht die Bildung ab.
  Datum, Autor und Kurztitel zusammen sind der **Ablagename** (``ablage_name``), unter dem eine Quelle abgelegt wird.
- **Form** (``FORMEN``): welches Dokument zur Quelle es ist — ``auswertung``, ``impulse``, ``extrakt``, ``dossier``,
  ``briefing``, ``recherche``, ``original``, ``eintrag``.
- **Fassung**: die erste Fassung hat keine Angabe, jede weitere den naechsten freien Namen ``_v02`` bis
  ``_v99``. Eine Datei wird nie ueberschrieben.

``kurzname`` bildet Autor und Titel in einem, gekuerzt an einer Wortgrenze (fuer Quellen ohne eigenen Kurztitel,
etwa ein Video: Kanal und Titel). ``fassungsart`` erkennt an einem Dateinamen, ob er ein Dokument der Kette ist.
``zerlege`` liest einen Namen zurueck in seine Teile und weist alles ab, was nicht der Notation folgt.

Reine Funktionen: kein Dateisystem, kein Netz, keine Datenbank.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime

#: Die Formen eines Dokuments im Namen. Eine neue Form ist hier eine Zeile (und eine Zeile im README).
FORMEN = (
    "auswertung",
    "impulse",
    "extrakt",
    "dossier",
    "briefing",
    "recherche",
    "original",
    "eintrag",
)

#: Die Formen, deren Datei eine **Fassung** eines Eintrags ist (vom System geschrieben, kein Original): die
#: Dokumentarten der Kette und die Formen eigener Zusammenstellungen. ``original`` (das Original selbst) und
#: ``eintrag`` (eine Ansicht des Eintrags, keine abgelegte Datei) gehoeren nicht dazu.
FASSUNGS_ARTEN = ("auswertung", "impulse", "dossier", "extrakt", "briefing", "recherche")

#: Hoechstlaenge eines Kurznamens aus Autor und Titel (``kurzname``).
KURZNAME_MAX = 60

#: Hoechste Fassung im Namen (``_v99``).
FASSUNG_MAX = 99

_UMLAUTE = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "ae", "Ö": "oe", "Ü": "ue", "ß": "ss"})
_DATUM = re.compile(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?")
_FASSUNG = re.compile(rf"-({'|'.join(FASSUNGS_ARTEN)})(?:_v\d{{2}})?\.[A-Za-z0-9]+")
_ENDUNG = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_STAMM = re.compile(r"[a-z0-9.]+(?:-[a-z0-9.]+)+")
_PUNKT_OHNE_ZIFFERN = re.compile(r"(?<!\d)\.|\.(?!\d)")
_ABLAGENAME = re.compile(r"(?P<datum>\d{4}(?:-\d{2}(?:-\d{2})?)?)-(?P<stamm>.+)")
_NAME = re.compile(r"(?P<datum>\d{4}(?:-\d{2}(?:-\d{2})?)?)-(?P<rest>.+?)(?:_v(?P<fassung>\d{2}))?\.(?P<endung>[^.]+)")


def slug(text: str) -> str:
    """Kleinbuchstaben, a-z 0-9 . - ; Umlaute ausgeschrieben; nur Dezimalpunkte bleiben Punkte."""
    t = unicodedata.normalize("NFC", text).translate(_UMLAUTE)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii").lower()
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    t = re.sub(r"[^a-z0-9.]+|(?<!\d)\.|\.(?!\d)", "-", t)
    t = re.sub(r"-{2,}", "-", t)
    return t.strip("-")


@dataclass(frozen=True)
class Datum:
    """Ein Datum mit Genauigkeit: nur Jahr, Jahr und Monat, oder der ganze Tag."""

    jahr: int
    monat: int | None = None
    tag: int | None = None

    def __post_init__(self) -> None:
        if self.monat is None and self.tag is not None:
            raise ValueError("Datum: Tag ohne Monat")
        if not 1 <= self.jahr <= 9999:
            raise ValueError(f"Datum: Jahr ausser Bereich: {self.jahr}")
        if self.monat is not None:
            try:
                date(self.jahr, self.monat, self.tag or 1)
            except ValueError as fehler:
                raise ValueError(f"Datum: unmoegliches Datum ({fehler})") from fehler

    @classmethod
    def lies(cls, wert: object) -> Datum:
        """Aus `date` (Tag), `Datum` oder Text `JJJJ`, `JJJJ-MM`, `JJJJ-MM-TT`; sonst `ValueError`."""
        if isinstance(wert, Datum):
            return wert
        if isinstance(wert, datetime):
            raise ValueError("Datum: datetime statt date")
        if isinstance(wert, date):
            return cls(wert.year, wert.month, wert.day)
        m = _DATUM.fullmatch(wert) if isinstance(wert, str) else None
        if m is None:
            raise ValueError(f"Datum: JJJJ, JJJJ-MM oder JJJJ-MM-TT erwartet: {wert!r}")
        return cls(*(int(g) if g else None for g in m.groups()))

    def kennung(self) -> str:
        """`JJJJ`, `JJJJ-MM` oder `JJJJ-MM-TT` (fuer Ablagenamen)."""
        return "-".join(f"{n:0{w}d}" for n, w in ((self.jahr, 4), (self.monat, 2), (self.tag, 2)) if n is not None)

    def anzeige(self) -> str:
        """`JJJJ`, `MM.JJJJ` oder `TT.MM.JJJJ`."""
        return ".".join(f"{n:0{w}d}" for n, w in ((self.tag, 2), (self.monat, 2), (self.jahr, 4)) if n is not None)


def ablage_name(datum: object, autor: str, kurztitel: str) -> str:
    """`jjjj[-mm[-tt]]-autor-kurztitel`; `datum` als `date`, `Datum` oder Text `JJJJ[-MM[-TT]]`."""
    teile = {"autor": slug(autor), "kurztitel": slug(kurztitel)}
    for feld_name, wert in teile.items():
        if not wert:
            raise ValueError(f"{feld_name}: nach dem Slug leer")
    return f"{Datum.lies(datum).kennung()}-{teile['autor']}-{teile['kurztitel']}"


def kurzname(autor: str, titel: str, max_len: int = KURZNAME_MAX) -> str:
    """`<autor>-<titel>` als Slug, hoechstens `max_len` Zeichen, an einer Wortgrenze gekuerzt.

    Bleibt nichts (beide nur aus Satzzeichen, oder schon das erste Wort laenger als `max_len`): `ValueError`."""
    teile = [w for w in f"{slug(autor)}-{slug(titel)}".split("-") if w]
    aus = ""
    for w in teile:
        kandidat = f"{aus}-{w}" if aus else w
        if len(kandidat) > max_len:
            break
        aus = kandidat
    if not aus:
        raise ValueError(f"kein Kurzname aus Autor und Titel bildbar: {autor!r}, {titel!r}")
    return aus


def dateiname(ablagename: str, form: str | None, endung: str, fassung: int = 1) -> str:
    """`<ablagename>[-<form>][_vNN].<endung>`; Fassung 1 ohne Angabe, 2 bis 99 als `_v02` … `_v99`.

    Jeder Teil wird geprueft (`ValueError`): der Ablagename muss der Notation folgen (``zerlege``), die Form eine der
    ``FORMEN`` sein, die Endung mit einem Buchstaben beginnen."""
    if form is not None and form not in FORMEN:
        raise ValueError(f"Form {form!r} unbekannt (bekannt: {', '.join(FORMEN)})")
    if not _ENDUNG.fullmatch(endung):
        raise ValueError(f"Endung {endung!r} ungueltig (Buchstabe, dann Buchstaben oder Ziffern)")
    if isinstance(fassung, bool) or not isinstance(fassung, int) or not 1 <= fassung <= FASSUNG_MAX:
        raise ValueError(f"Fassung {fassung!r} ausser Bereich (1 bis {FASSUNG_MAX})")
    m = _ABLAGENAME.fullmatch(ablagename)
    if m is None:
        raise ValueError(f"Ablagename {ablagename!r} folgt nicht der Notation jjjj[-mm[-tt]]-autor-kurztitel")
    Datum.lies(m["datum"])
    _stamm_pruefen(m["stamm"], ablagename)
    if form is None and any(m["stamm"].endswith(f"-{f}") for f in FORMEN):
        raise ValueError(
            f"Ablagename {ablagename!r} endet auf eine Form; ohne eigene Form waere der Name nicht eindeutig"
        )
    name = ablagename if form is None else f"{ablagename}-{form}"
    if fassung > 1:
        name = f"{name}_v{fassung:02d}"
    return f"{name}.{endung}"


def fassungsart(dateiname: str) -> str | None:
    """Die Form einer Fassung im Dateinamen (eine der ``FASSUNGS_ARTEN``) oder ``None``.

    Nachsichtig wie die Ablage selbst: geprueft wird nur das Ende ``-<form>[_vNN].<endung>``, nicht der ganze Name
    (dafuer ``zerlege``)."""
    m = _FASSUNG.search(dateiname)
    return m.group(1) if m is not None and m.end() == len(dateiname) else None


@dataclass(frozen=True)
class Dateiname:
    """Die Teile eines Namens nach der Notation. `stamm` ist `autor-kurztitel` in einem: beide sind Slugs mit
    Bindestrichen, die Grenze zwischen ihnen steht im Namen nicht."""

    datum: Datum
    stamm: str
    form: str | None
    fassung: int
    endung: str

    @property
    def ablagename(self) -> str:
        return f"{self.datum.kennung()}-{self.stamm}"

    @property
    def name(self) -> str:
        return dateiname(self.ablagename, self.form, self.endung, self.fassung)


def zerlege(name: str) -> Dateiname:
    """Liest einen Dateinamen nach der Notation in seine Teile; alles andere ist `ValueError`.

    Eindeutig gelesen wird so: nach dem Jahr gilt ein zweistelliger Teil als Monat und danach als Tag (das Datum muss
    es geben); eine bekannte Form am Ende des Stamms ist die Form; ``_v02`` bis ``_v99`` ist die Fassung (``_v00``
    und ``_v01`` gibt es nicht — die erste Fassung traegt keine Angabe). Der Stamm muss ein Slug aus mindestens zwei
    Teilen sein (Autor und Kurztitel)."""
    m = _NAME.fullmatch(name)
    if m is None:
        raise ValueError(f"{name!r} folgt nicht der Notation jjjj[-mm[-tt]]-autor-kurztitel[-form][_vNN].endung")
    if not _ENDUNG.fullmatch(m["endung"]):
        raise ValueError(f"{name!r}: Endung {m['endung']!r} ungueltig")
    datum = Datum.lies(m["datum"])
    rest = m["rest"]
    form = next((f for f in FORMEN if rest.endswith(f"-{f}")), None)
    stamm = rest[: -len(form) - 1] if form is not None else rest
    _stamm_pruefen(stamm, name)
    fassung = int(m["fassung"]) if m["fassung"] is not None else 1
    if m["fassung"] is not None and fassung < 2:
        raise ValueError(f"{name!r}: Fassung _v{m['fassung']} gibt es nicht (die erste traegt keine Angabe)")
    return Dateiname(datum, stamm, form, fassung, m["endung"])


def _stamm_pruefen(stamm: str, name: str) -> None:
    if not _STAMM.fullmatch(stamm) or _PUNKT_OHNE_ZIFFERN.search(stamm):
        raise ValueError(f"{name!r}: Stamm {stamm!r} ist kein Slug aus Autor und Kurztitel")
