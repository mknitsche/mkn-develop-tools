"""Die Wissenskette als Daten: Eingangsarten, Auswertungsstufen, Pruefungen, Schritte, Klassen.

Hier steht, was die Kette tut, nicht wie ein bestimmtes System sie ausfuehrt. Jede Angabe hat einen Satz, was sie
leistet; das README setzt daraus die Uebersicht. Ein Werkzeug, das selbst eine Kette baut, kann daran pruefen, ob
eine Eingangsart eine Stufe kennt (``stufen_fuer``) und welche Pruefungen eine Stufe verlangt (``Stufe.pruefungen``).
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class Pruefung:
    name: str
    satz: str


@dataclass(frozen=True)
class Stufe:
    """Eine Auswertungsstufe: was sie leistet, aus welchen Schritten sie besteht, welche Pruefungen sie hat und unter
    welcher Form ihr Dokument heisst (``notation.FORMEN``)."""

    name: str
    leistet: str
    ablauf: tuple[str, ...]
    pruefungen: tuple[str, ...]
    form: str
    modell: bool = True


@dataclass(frozen=True)
class Eingangsart:
    """Woher eine Quelle kommt: wie sie erkannt wird, was ihre Fundstelle ist, was als Original bleibt."""

    name: str
    erkannt: str
    kennung: str
    fundstelle: str
    abschnitt: str
    original: str
    ablage: str
    stufen: tuple[str, ...]
    klassen: tuple[str, ...] = ("quelle",)


@dataclass(frozen=True)
class Schritt:
    name: str
    satz: str


@dataclass(frozen=True)
class Klasse:
    name: str
    gegenstand: str


#: Form einer Fundstelle (Kopfmarke in Gedankengang und Impulsen; eine Marke der anderen Form bricht).
FUNDSTELLEN = MappingProxyType(
    {
        "zeitmarke": "H:MM:SS — Stelle in einer Aufzeichnung mit Mitschrift (Video)",
        "buchstelle": "K<Kapitel>.<Absatz> — beide ab 1; beim Dokument ist das Kapitel Seite, Abschnitt oder "
        "Zeitbereich",
    }
)

PRUEFUNGEN = MappingProxyType(
    {
        p.name: p
        for p in (
            Pruefung(
                "fundstelle",
                "Jede Fundstelle im Text muss es in der Vorlage geben; eine unbelegte fuehrt zu einem Neuversuch des "
                "Schritts, bleibt sie, steht bei der Wiedergabe der Vermerk „Wiedergabe nicht bestätigt“.",
            ),
            Pruefung(
                "struktur",
                "Liefert ein Schritt nicht die verlangte Form (Marken, Abschnitte, Satz, Schema), wird er einmal neu "
                "erfragt; dann bricht die Kette ab.",
            ),
            Pruefung(
                "treue",
                "Jede Wiedergabe wird gegen den Originalausschnitt ihrer Fundstelle geprueft: treu, verkuerzt, "
                "verzerrt oder nicht gefunden, mit woertlichem Auszug, der im Original stehen muss.",
            ),
            Pruefung(
                "quellen",
                "Jede Einordnung stuetzt sich nur auf Seiten, die selbst abgerufen und gelesen wurden; ein zweites "
                "Modell prueft jede gemeldete Abweichung, ins Dokument kommt nur eine beurteilte Quelle mit ihrer "
                "Endadresse.",
            ),
            Pruefung(
                "zaehlung",
                "Das Straffen darf keine Aussage verlieren: die Zahl der Aussagen vor und nach dem Straffen wird "
                "verglichen.",
            ),
            Pruefung(
                "vorderteil",
                "Summary und Vorderteil werden gegen die geprueften Teile geprueft; was dort nicht steht, darf vorn "
                "nicht stehen.",
            ),
            Pruefung(
                "zitatgrenze",
                "Kein woertlicher Lauf ab 30 Woertern zugleich im Original und im Text (Buch und Dokument); ein "
                "Treffer wird einmal neu gefasst, dann bricht die Kette ab.",
            ),
            Pruefung(
                "links",
                "Jede weiterfuehrende Adresse im Anhang wird abgerufen; was nicht antwortet, faellt weg.",
            ),
            Pruefung(
                "tragfaehigkeit",
                "Jeder Impuls bekommt seine Beleglage aus selbst abgerufenen Quellen: belegt, teils belegt, unbelegt "
                "oder Befunde sprechen dagegen.",
            ),
            Pruefung(
                "wortlaut",
                "Ein Auszug steht Zelle fuer Zelle im Wortlaut des Originals, mit Fundstelle; was maschinell aus einem "
                "Bild gelesen ist, traegt den Hinweis, dass das Bild gilt.",
            ),
        )
    }
)

#: Die Stufen in fester Reihenfolge. Die Stufe haengt an der Ansage, nicht an der Laenge der Quelle; ohne Ansage
#: gilt ``VORGABE``. Mengen gibt es nicht: wie viele Themen oder Impulse ein Dokument hat, bestimmt der Inhalt.
STUFEN = MappingProxyType(
    {
        s.name: s
        for s in (
            Stufe(
                "kurz",
                "Sichtung: die Themen der Quelle und ein Urteil, ob sich die Vertiefung lohnt — wiedergegeben, nicht "
                "gegengeprueft, und das steht sichtbar oben.",
                ("themen", "fundstellen pruefen", "vorderteil der sichtung"),
                ("fundstelle", "struktur"),
                "auswertung",
            ),
            Stufe(
                "standard",
                "Auswertung: je Thema, was gesagt wird, treu zum Original, eingeordnet gegen selbst abgerufene Quellen "
                "und mit Urteil.",
                (
                    "themen",
                    "treue je thema",
                    "einordnung mit suche",
                    "straffen",
                    "quellenpruefung je thema",
                    "vorderteil",
                ),
                ("fundstelle", "struktur", "treue", "quellen", "zaehlung", "vorderteil", "zitatgrenze"),
                "auswertung",
            ),
            Stufe(
                "umfassend",
                "Wie standard, dazu ein Anhang „Weiter“ mit weiterfuehrenden Adressen, jede abgerufen.",
                (
                    "themen",
                    "treue je thema",
                    "einordnung mit suche",
                    "straffen",
                    "quellenpruefung je thema",
                    "weiter",
                    "vorderteil",
                ),
                ("fundstelle", "struktur", "treue", "quellen", "zaehlung", "vorderteil", "zitatgrenze", "links"),
                "auswertung",
            ),
            Stufe(
                "impuls",
                "Der Gedankengang der Quelle und daraus Impulse — Vorschlag, Grund, kleinster naechster Schritt — mit "
                "ihrer Tragfaehigkeit; beim Buch je Kapitel und mit einem Querschnitt aus den geprueften Impulsen.",
                (
                    "gedankengang",
                    "treue je abschnitt",
                    "impulse",
                    "tragfaehigkeit mit suche",
                    "treue je impuls",
                    "quellenpruefung",
                    "vorderteil",
                ),
                ("fundstelle", "struktur", "treue", "tragfaehigkeit", "quellen", "vorderteil", "zitatgrenze"),
                "impulse",
            ),
            Stufe(
                "extrakt",
                "Auszug im Wortlaut: strukturierte Teile eines Buchs (etwa Wochenplaene in Tabellen) treu "
                "herausgezogen, ohne Modell; haengt als Fassung am vorhandenen Eintrag und fuehrt nie.",
                ("tabellen lesen", "bilder lesen", "auszug setzen"),
                ("wortlaut", "fundstelle"),
                "extrakt",
                modell=False,
            ),
        )
    }
)

VORGABE = "standard"

#: Welche Fassung eines Eintrags fuehrt (Name, Beschreibung, Herkunft): die hoehere. Der Extrakt fuehrt nie.
RANG = MappingProxyType({"impuls": 0, "kurz": 1, "standard": 2, "umfassend": 3})

_AUSWERTEN = ("kurz", "standard", "umfassend", "impuls")
_ABLAGE_NEBEN = "neben dem Original in seinem Ordner"
_ABLAGE_EIGEN = "im Wissensbereich unter einem eigenen Ordner <ablagename>/"

EINGANGSARTEN = MappingProxyType(
    {
        e.name: e
        for e in (
            Eingangsart(
                "buch",
                "EPUB-Datei",
                "ISBN-13, sonst die Pruefsumme sha256:<hex16>",
                "buchstelle",
                "Kapitel und Absatz",
                "das EPUB (Kante quelle)",
                _ABLAGE_NEBEN,
                (*_AUSWERTEN, "extrakt"),
            ),
            Eingangsart(
                "video",
                "Video-Adresse",
                "die Video-Kennung; jede Adressform derselben Kennung ist dieselbe Quelle",
                "zeitmarke",
                "Zeitmarke der Mitschrift",
                "keines — die Adresse ist die Quelle",
                _ABLAGE_EIGEN,
                _AUSWERTEN,
            ),
            Eingangsart(
                "pdf",
                "PDF-Datei (Artikel, Studie, Bericht)",
                "Pruefsumme sha256:<hex16>",
                "buchstelle",
                "Seite (Textschicht, sonst Texterkennung)",
                "die Datei (Kante quelle)",
                _ABLAGE_NEBEN,
                _AUSWERTEN,
            ),
            Eingangsart(
                "bild",
                "Bild oder Screenshot eines Textes",
                "Pruefsumme sha256:<hex16>",
                "buchstelle",
                "Seite 1 (Texterkennung)",
                "die Datei (Kante quelle)",
                _ABLAGE_NEBEN,
                _AUSWERTEN,
            ),
            Eingangsart(
                "webseite",
                "https-Adresse",
                "die Endadresse nach allen Weiterleitungen (die angefragte als weitere Kennung)",
                "buchstelle",
                "Abschnitt aus je 10 Absaetzen",
                "der abgerufene Lesetext als <ablagename>-original.md (Kante quelle)",
                _ABLAGE_EIGEN,
                _AUSWERTEN,
            ),
            Eingangsart(
                "aufnahme",
                "Video- oder Tondatei",
                "Pruefsumme sha256:<hex16>",
                "buchstelle",
                "Zeitbereich der Mitschrift (Abschnitte zu 30 Minuten; gelesen wird die Tonspur)",
                "die Datei (Kante quelle)",
                _ABLAGE_NEBEN,
                _AUSWERTEN,
            ),
            Eingangsart(
                "eigenes",
                "selbst geschriebener Markdown-Text (Briefing, Recherche-Ergebnis, Synthese) oder ein vorhandener "
                "Eintrag ohne Datei",
                "der Ablageordner",
                "keine",
                "keiner",
                "keines — der Text ist das Dokument",
                _ABLAGE_EIGEN,
                (),
                ("synthese", "eigenes"),
            ),
        )
    }
)

#: Die Schritte jeder Kette, in Reihenfolge.
SCHRITTE = (
    Schritt("eingang", "Die Quelle wird erkannt, ihre Kennung gebildet und gegen vorhandene Eintraege geprueft."),
    Schritt("stufe", "Die Stufe kommt aus der Ansage; ohne Ansage standard."),
    Schritt("lesen", "Die Vorlage entsteht mit Fundstellen: Mitschrift, Kapitel und Absaetze, Seiten oder Abschnitte."),
    Schritt("pruefen", "Die Pruefungen der Stufe laufen; eine, die nicht besteht, bricht laut ab."),
    Schritt("dokument", "Aus dem geprueften Inhalt entstehen PDF und Markdown-Lesefassung in derselben Gliederung."),
    Schritt("ablage", "Beide Dateien liegen nach der Notation in der Ablage, nie ueberschrieben, mit Pruefsumme."),
    Schritt("eintrag", "Ein Eintrag je Quelle mit Klasse, Kanten zu Original und Fassungen, Urhebern, Schlagworten."),
    Schritt("schutzstufe", "Eintrag und Dateien bekommen dieselbe Stufe; sie wird nie aus Dateien geerbt."),
)

#: Die Klassen eines Eintrags. Pruefreihenfolge, die erste zutreffende gilt: Quelle, Eigenes, Synthese, Steckbrief.
KLASSEN = MappingProxyType(
    {
        k.name: k
        for k in (
            Klasse("quelle", "genau ein fremdes Werk, ganz oder ein Teil (Buch, Kapitel, Video, Artikel, Vortrag)"),
            Klasse("eigenes", "eigene Erfahrung, Entscheidung oder Anleitung"),
            Klasse("synthese", "eine Frage, zu der mindestens zwei Werke gegeneinander geprueft werden"),
            Klasse("steckbrief", "eine oeffentliche Person in ihrer oeffentlichen Rolle, ein Ort oder ein Ding"),
        )
    }
)

#: Die Kanten eines Eintrags.
KANTEN = MappingProxyType(
    {
        "quelle": "Eintrag → Original (die Datei der fremden Quelle)",
        "fassung": "Eintrag → jedes Dokument, das die Kette fuer ihn schrieb (PDF und Lesefassung)",
        "urheber": "Quelle → Steckbrief des Urhebers (Autor, Kanal, herausgebende Stelle)",
        "beruht_auf": "Synthese oder Eigenes → Quelle",
        "teil_von": "Quelle (Teil) → Quelle (Werk), eine Ebene",
    }
)


def stufen_fuer(eingangsart: str) -> tuple[str, ...]:
    """Die Stufen, die eine Eingangsart kennt; eine unbekannte Eingangsart ist `KeyError`."""
    return EINGANGSARTEN[eingangsart].stufen
