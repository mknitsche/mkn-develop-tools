# mkn-wissen

Die **Wissenskette** als Referenz: wie aus einer Quelle — Buch, Video, PDF, Bild, Webseite, Aufnahme — ein geprüftes
Dokument und ein Eintrag in einem persönlichen Wissensspeicher wird, und wie eigene Zusammenstellungen danebenliegen.
Dieses Paket beschreibt die Kette genau und liefert die Bausteine, die ohne Modell, ohne Netz und ohne Datenbank
laufen:

| Modul | leistet |
|---|---|
| `mkn_wissen.notation` | Dateinamen der Ablage bilden, prüfen und zerlegen (`ablage_name`, `kurzname`, `dateiname`, `zerlege`, `fassungsart`, `slug`, `Datum`) |
| `mkn_wissen.stufen` | Eingangsarten, Auswertungsstufen, Prüfungen, Schritte, Klassen und Kanten als Daten |
| `mkn_wissen.zitatgrenze` | kein wörtlicher Lauf ab 30 Wörtern zugleich im Original und im eigenen Text (`Zitatgrenze`, `normal`, `auszug_steht_im_text`) |

Die Kette selbst — Lesen mit Modellen, Suche, Ablage, Datenbank — ist nicht Teil des Pakets. Sie hängt an der
Umgebung, in der sie läuft; was hier steht, gilt für jede.

## Die Kette

Jede Quelle läuft durch dieselben Schritte (`stufen.SCHRITTE`):

1. **Eingang** — die Quelle wird erkannt, ihre Kennung gebildet und gegen vorhandene Einträge geprüft.
   Eine Quelle hat einen Eintrag; eine zweite Auswertung derselben Quelle hängt als weitere Fassung daran.
2. **Stufe** — sie kommt aus der Ansage („kurz sichten“, „umfassend“, „Impulse“), ohne Ansage `standard`.
3. **Lesen** — die Vorlage entsteht mit Fundstellen: Mitschrift mit Zeitmarken, Kapitel und Absätze, Seiten oder
   Abschnitte.
4. **Prüfen** — die Prüfungen der Stufe laufen. Eine, die nicht besteht, wird einmal neu versucht; dann bricht die
   Kette laut ab, nie still.
5. **Dokument** — aus dem geprüften Inhalt entstehen ein PDF und eine Markdown-Lesefassung in derselben Gliederung.
6. **Ablage** — beide Dateien liegen nach der Datei-Notation, nie überschrieben, mit Prüfsumme auf beiden Seiten.
7. **Eintrag** — ein Eintrag je Quelle mit Klasse, Kanten zu Original und Fassungen, Urhebern und Schlagworten.
8. **Schutzstufe** — Eintrag und Dateien bekommen dieselbe Stufe; sie wird nie aus Dateien geerbt.

### Eingangsarten

| Eingang | erkannt an | Kennung | Fundstelle (Abschnitt) | Original | abgelegt | Stufen |
|---|---|---|---|---|---|---|
| Buch | EPUB-Datei | ISBN-13, sonst `sha256:<hex16>` | `K<Kapitel>.<Absatz>` | das EPUB | neben dem Original | kurz, standard, umfassend, impuls, extrakt |
| Video | Video-Adresse | Video-Kennung (jede Adressform gleich) | `H:MM:SS` (Mitschrift) | keines, die Adresse | eigener Ordner | kurz, standard, umfassend, impuls |
| PDF | PDF-Datei | `sha256:<hex16>` | `K<Seite>.<Absatz>` (Textschicht, sonst Texterkennung) | die Datei | neben dem Original | kurz, standard, umfassend, impuls |
| Bild | Bild oder Screenshot eines Textes | `sha256:<hex16>` | `K1.<Absatz>` (Texterkennung) | die Datei | neben dem Original | kurz, standard, umfassend, impuls |
| Webseite | `https://`-Adresse | Endadresse nach allen Weiterleitungen | `K<Abschnitt>.<Absatz>`, Abschnitt = 10 Absätze | der abgerufene Lesetext als `…-original.md` | eigener Ordner | kurz, standard, umfassend, impuls |
| Aufnahme | Video- oder Tondatei | `sha256:<hex16>` | `K<Zeitbereich>.<Absatz>`, Zeitbereich = 30 Minuten der Tonspur | die Datei | neben dem Original | kurz, standard, umfassend, impuls |
| Eigene Zusammenstellung | selbst geschriebener Markdown-Text, oder ein vorhandener Eintrag ohne Datei | der Ablageordner | — | keines, der Text ist das Dokument | eigener Ordner | — (Klasse synthese oder eigenes) |

„Eigener Ordner“ heißt: im Bereich des Wissensspeichers unter `<ablagename>/`. „Neben dem Original“ heißt: im Ordner,
in dem die Datei schon liegt. `sha256:<hex16>` sind die ersten 16 Hex-Zeichen der SHA-256-Prüfsumme der Datei.

### Stufen

| Stufe | leistet | Prüfungen | Form im Namen |
|---|---|---|---|
| `kurz` | Sichtung: die Themen der Quelle und ein Urteil, ob sich die Vertiefung lohnt — wiedergegeben, nicht gegengeprüft, und das steht sichtbar oben | Fundstelle, Struktur | `auswertung` |
| `standard` | je Thema, was gesagt wird, treu zum Original, eingeordnet gegen selbst abgerufene Quellen und mit Urteil | Fundstelle, Struktur, Treue, Quellen, Zählung, Vorderteil, Zitatgrenze | `auswertung` |
| `umfassend` | wie standard, dazu ein Anhang „Weiter“ mit weiterführenden Adressen, jede abgerufen | wie standard, dazu Links | `auswertung` |
| `impuls` | der Gedankengang der Quelle und daraus Impulse (Vorschlag, Grund, kleinster nächster Schritt) mit ihrer Tragfähigkeit; beim Buch je Kapitel, dazu ein Querschnitt aus den geprüften Impulsen | Fundstelle, Struktur, Treue, Tragfähigkeit, Quellen, Vorderteil, Zitatgrenze | `impulse` |
| `extrakt` | nur Buch, ohne Modell: strukturierte Teile (etwa Wochenpläne in Tabellen) im Wortlaut, je Stück mit Fundstelle | Wortlaut, Fundstelle | `extrakt` |

Wie viele Themen oder Impulse ein Dokument hat, bestimmt der Inhalt, nie eine Vorgabe. Hat eine Quelle mehrere
Fassungen, **führt** die gehaltvollere (`stufen.RANG`: umfassend vor standard vor kurz vor impuls) und gibt dem
Eintrag Name, Beschreibung und Herkunft; ein Extrakt führt nie.

### Prüfungen

| Prüfung | was sie verlangt |
|---|---|
| Fundstelle | Jede Fundstelle im Text gibt es in der Vorlage. Eine unbelegte führt zu einem Neuversuch; bleibt sie, steht bei der Wiedergabe „Wiedergabe nicht bestätigt“. |
| Struktur | Liefert ein Schritt nicht die verlangte Form (Marken, Abschnitte, Satz, Schema), wird er einmal neu erfragt, dann bricht die Kette ab. |
| Treue | Jede Wiedergabe wird gegen den Originalausschnitt ihrer Fundstelle geprüft — treu, verkürzt, verzerrt, nicht gefunden — mit einem wörtlichen Auszug, der im Original stehen muss (`zitatgrenze.auszug_steht_im_text`). Ein erfundener Beleg trägt nie. |
| Quellen | Eine Einordnung stützt sich nur auf Seiten, die selbst abgerufen und gelesen wurden. Ein zweites Modell prüft jede gemeldete Abweichung. Ins Dokument kommt nur eine beurteilte Quelle, mit der Adresse, auf der der Abruf endete — nie eine Weiterleitung der Suche. |
| Zählung | Das Straffen verliert keine Aussage. |
| Vorderteil | Summary und Vorderteil sagen nichts, was die geprüften Teile nicht tragen. |
| Zitatgrenze | Kein wörtlicher Lauf ab 30 Wörtern zugleich im Original und im Text (Buch und Dokument). Ein Treffer wird einmal neu gefasst, dann bricht die Kette ab. |
| Links | Jede weiterführende Adresse im Anhang wird abgerufen; was nicht antwortet, fällt weg. |
| Tragfähigkeit | Jeder Impuls bekommt seine Beleglage aus selbst abgerufenen Quellen: belegt, teils belegt, unbelegt, Befunde sprechen dagegen. |
| Wortlaut | Ein Auszug steht im Wortlaut des Originals; was maschinell aus einem Bild gelesen ist, sagt, dass das Bild gilt. |

### Eintrag, Klassen und Kanten

Jeder Eintrag hat genau eine **Klasse** (`stufen.KLASSEN`); die erste zutreffende gilt:

| Klasse | Gegenstand |
|---|---|
| `quelle` | genau ein fremdes Werk, ganz oder ein Teil (Buch, Kapitel, Video, Artikel, Vortrag) |
| `eigenes` | eigene Erfahrung, Entscheidung oder Anleitung |
| `synthese` | eine Frage, zu der mindestens zwei Werke gegeneinander geprüft werden |
| `steckbrief` | eine öffentliche Person in ihrer öffentlichen Rolle, ein Ort oder ein Ding |

Kanten (`stufen.KANTEN`): `quelle` (Eintrag → Original), `fassung` (Eintrag → jedes Dokument, das die Kette für ihn
schrieb), `urheber` (Quelle → Steckbrief des Urhebers), `beruht_auf` (Synthese oder Eigenes → Quelle), `teil_von`
(Teil → Werk, eine Ebene).

### Schutzstufe

Eintrag und Dateien tragen dieselbe Stufe nach dem Traffic Light Protocol. Eine öffentliche Quelle (Video, Webseite,
Buch mit ISBN) ist ohne andere Ansage GREEN, eine Datei (PDF, Bild, Aufnahme) AMBER, außer sie wird ausdrücklich
als öffentlich angesagt; eine eigene Zusammenstellung
bekommt die Stufe, die ihr Auftrag nennt. RED wird nie abgelegt. Eine Stufe wird nie still geändert: weicht die
vorhandene ab, bricht die Kette ab. Ein Eintrag beruht nie auf einer Quelle über seiner eigenen Stufe.

## Datei-Notation

```
jjjj[-mm[-tt]]-autor-kurztitel[-<form>][_vNN].<endung>
```

- **Datum** nie genauer als bekannt: `2019`, `2019-03` oder `2019-03-14`. Ein Buch, von dem nur das Jahr bekannt ist,
  bekommt kein erfundenes Tagesdatum.
- **Autor** und **Kurztitel** als Slug: Kleinbuchstaben, Umlaute ausgeschrieben (`ä` → `ae`, `ß` → `ss`), Akzente
  weg, ein Komma zwischen Ziffern wird zum Dezimalpunkt, jedes andere Zeichen ein Bindestrich — nie zwei, keiner am
  Rand. Bleibt nach dem Slug nichts, bricht die Bildung ab.
- **Form**: `auswertung`, `impulse`, `extrakt`, `dossier`, `briefing`, `recherche`, `original`, `eintrag`. Die ersten
  sechs sind Fassungen eines Eintrags (`notation.FASSUNGS_ARTEN`), `original` ist der abgerufene Text einer Webseite,
  `eintrag` die PDF-Ansicht eines Eintrags ohne eigenes Dokument.
- **Fassung**: die erste ohne Angabe, jede weitere unter dem nächsten freien Namen `_v02` … `_v99`. Eine Datei wird
  nie überschrieben.

```python
from datetime import date
from mkn_wissen.notation import ablage_name, dateiname, kurzname, zerlege

ablage_name("2019", "Meier", "Gartenteich im Jahreslauf")
# '2019-meier-gartenteich-im-jahreslauf'
ablage_name(date(2020, 5, 1), "Möwenstein", "Größe & Maß")
# '2020-05-01-moewenstein-groesse-mass'
kurzname("Teich-Kanal", "Der Teich im Winter!")  # Video: Kanal und Titel, höchstens 60 Zeichen
# 'teich-kanal-der-teich-im-winter'
dateiname("2019-meier-gartenteich-im-jahreslauf", "impulse", "pdf", fassung=2)
# '2019-meier-gartenteich-im-jahreslauf-impulse_v02.pdf'
zerlege("2019-03-meier-teich-3.5-h-extrakt.md")
# Dateiname(datum=Datum(jahr=2019, monat=3, tag=None), stamm='meier-teich-3.5-h', form='extrakt', fassung=1, endung='md')
```

Weitere Beispiele (alle erfunden):

| Datei | ist |
|---|---|
| `2017-erika-beispiel-stille-teiche-auswertung.pdf` | Auswertung eines Buchs, von dem nur das Jahr bekannt ist |
| `2017-erika-beispiel-stille-teiche-impulse.md` | Impulse zum selben Buch, Lesefassung |
| `2024-06-12-teichkanal-algen-im-sommer-auswertung_v02.pdf` | zweite Fassung der Auswertung eines Videos |
| `2025-03-gartenblatt-seerosen-teilen-original.md` | abgerufener Lesetext einer Webseite |
| `2026-01-15-autor-teichpflege-im-vergleich-briefing.pdf` | eigene Zusammenstellung |

`zerlege` liest eindeutig: nach dem Jahr gilt ein zweistelliger Teil als Monat und danach als Tag (das Datum muss es
geben); eine bekannte Form am Ende ist die Form; `_v00` und `_v01` gibt es nicht. Autor und Kurztitel kommen als ein
`stamm` zurück — beide sind Slugs mit Bindestrichen, ihre Grenze steht im Namen nicht. Endet ein Kurztitel selbst auf
eine Form, braucht der Name eine eigene Form, sonst weist `dateiname` ihn ab.

## Fundstellen

| Form | steht für |
|---|---|
| `H:MM:SS` | Stelle in einer Aufzeichnung mit Mitschrift (Video); belegt, wenn sie in der Dauer liegt und die Mitschrift dort eine Zeile hat |
| `K<k>.<a>` | Kapitel und Absatz, beide ab 1; beim Dokument ist das „Kapitel“ Seite, Abschnitt oder Zeitbereich. Absatz = Block zwischen Leerzeilen |

Eine Kopfmarke der anderen Form bricht. Im Dokument steht jede Wiedergabe mit ihrer Fundstelle, damit sie am Original
nachgeprüft werden kann.

## Zitatgrenze

```python
from mkn_wissen.zitatgrenze import Zitatgrenze, absaetze

grenze = Zitatgrenze(absaetze(["Erster Absatz …\n\nZweiter Absatz …", "Kapitel zwei …"]))
grenze.treffer(eigener_text)  # ['K1.2'] — die Fundstellen jedes wörtlichen Laufs ab 30 Wörtern
```

Beide Texte gehen in dieselbe Vergleichsform (`normal`): Unicode NFKC, Trennstrich am Zeilenende und unsichtbare
Formatzeichen entfernt, Anführungszeichen, Apostrophe und Striche vereinheitlicht, Leerraum zu einem Leerzeichen,
Groß- und Kleinschreibung ignoriert. Fußnotenzeichen (`[12]`, `Studie12`) und Fundstellen-Marken im eigenen Text
unterbrechen keinen Lauf. Die Grenze ist einstellbar (`woerter=`); der Index entsteht einmal, danach darf das Objekt
von mehreren Threads zugleich gefragt werden.

## Installation und Tests

```bash
uv pip install -e packages/wissen
uv run pytest packages/wissen
```

Keine Abhängigkeit außer der Standardbibliothek; Python 3.12 oder neuer.

## Lizenz

AGPL-3.0-or-later.
