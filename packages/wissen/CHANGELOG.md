# Changelog

## 0.1.0 (2026-12-11)


### Features

* **wissen:** mkn-wissen 0.1.0 - reference of a knowledge chain ([#62](https://github.com/mknitsche/mkn-develop-tools/issues/62)) ([e8bbad4](https://github.com/mknitsche/mkn-develop-tools/commit/e8bbad448f5f7cc42e8e304858f2518fdff8d784))

## 0.1.0 (2026-11-30)

### Features

* **wissen:** Die Wissenskette als Referenz: Eingangsarten (Buch, Video, PDF, Bild, Webseite, Aufnahme, eigene
  Zusammenstellung), Auswertungsstufen (kurz, standard, umfassend, impuls, extrakt), Prüfungen, Schritte, Klassen und
  Kanten als Daten (`mkn_wissen.stufen`) und im README.
* **wissen:** Datei-Notation `jjjj[-mm[-tt]]-autor-kurztitel[-<form>][_vNN].<endung>` bilden, prüfen und zerlegen
  (`mkn_wissen.notation`): Datum nie genauer als bekannt, Slug-Regel, bekannte Formen, Fassungen `_v02` bis `_v99`.
* **wissen:** Zitatgrenze ohne Modell (`mkn_wissen.zitatgrenze`): kein wörtlicher Lauf ab 30 Wörtern zugleich im
  Original und im eigenen Text, mit Fundstelle `K<Kapitel>.<Absatz>`.
