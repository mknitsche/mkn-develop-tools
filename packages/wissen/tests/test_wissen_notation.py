"""Die Datei-Notation: bilden, pruefen, zerlegen. Alle Namen und Titel sind erfunden."""

from __future__ import annotations

import re
from datetime import date, datetime

import pytest

from mkn_wissen import notation
from mkn_wissen.notation import Datum, ablage_name, dateiname, fassungsart, kurzname, slug, zerlege

# --- slug -----------------------------------------------------------------------------------------


def test_slug_schreibt_umlaute_aus_und_haelt_dezimalpunkte():
    assert slug("Käse-Sahne Torte 3,5 h") == "kaese-sahne-torte-3.5-h"
    assert slug("  ") == ""


def test_slug_laesst_nur_a_z_0_9_punkt_bindestrich_uebrig():
    s = slug("Äpfel & Öl \u2013 100 % ünd ß! (Dr. Beispiel)")
    assert s == "aepfel-oel-100-uend-ss-dr-beispiel"
    assert re.fullmatch(r"[a-z0-9.-]+", s)


def test_slug_nimmt_akzente_weg_und_kennt_keinen_punkt_ausser_zwischen_ziffern():
    assert slug("Crème brûlée") == "creme-brulee"
    assert slug("v. 2.0 ...ende.") == "v-2.0-ende"
    assert slug("Ein--Titel__mit   Luecken") == "ein-titel-mit-luecken"


# --- Datum ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("wert", "kennung", "anzeige"),
    [
        ("2019", "2019", "2019"),
        ("2019-03", "2019-03", "03.2019"),
        ("2019-03-14", "2019-03-14", "14.03.2019"),
        (date(2019, 3, 14), "2019-03-14", "14.03.2019"),
        (Datum(7), "0007", "0007"),
    ],
)
def test_datum_ist_nie_genauer_als_bekannt(wert, kennung, anzeige):
    d = Datum.lies(wert)
    assert d.kennung() == kennung
    assert d.anzeige() == anzeige


@pytest.mark.parametrize(
    ("wert", "grund"),
    [
        (datetime(2019, 3, 14, 12, 0), "datetime"),
        ("2019-13", "unmoeglich"),
        ("2019-02-30", "unmoeglich"),
        ("19", "erwartet"),
        ("2019-3", "erwartet"),
        (2019, "erwartet"),
    ],
)
def test_datum_weist_ab_was_kein_datum_ist(wert, grund):
    with pytest.raises(ValueError, match=grund):
        Datum.lies(wert)


def test_datum_kennt_keinen_tag_ohne_monat_und_kein_jahr_null():
    with pytest.raises(ValueError, match="Tag ohne Monat"):
        Datum(2019, None, 3)
    with pytest.raises(ValueError, match="Jahr"):
        Datum(0)


# --- Ablagename -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("datum", "erwartet"),
    [
        ("2019", "2019-meier-gartenteich-im-jahreslauf"),
        ("2019-03", "2019-03-meier-gartenteich-im-jahreslauf"),
        ("2019-03-14", "2019-03-14-meier-gartenteich-im-jahreslauf"),
    ],
)
def test_ablagename_nie_genauer_als_bekannt(datum, erwartet):
    assert ablage_name(datum, "Meier", "Gartenteich im Jahreslauf") == erwartet


def test_ablagename_schreibt_umlaute_aus_und_bricht_bei_leerem_teil():
    assert ablage_name("2020", "Möwenstein", "Größe & Maß") == "2020-moewenstein-groesse-mass"
    with pytest.raises(ValueError, match="autor"):
        ablage_name("2020", "!!!", "Titel")
    with pytest.raises(ValueError, match="kurztitel"):
        ablage_name("2020", "Meier", " \u2013 ")


# --- Kurzname -------------------------------------------------------------------------------------


def test_kurzname_verbindet_autor_und_titel_als_slug():
    assert kurzname("Teich-Kanal", "Der Teich im Winter!") == "teich-kanal-der-teich-im-winter"


def test_kurzname_kuerzt_an_einer_wortgrenze_auf_hoechstens_60_zeichen():
    titel = " ".join(["wasserpflanze"] * 10)
    aus = kurzname("kanal", titel)
    assert len(aus) <= notation.KURZNAME_MAX
    assert aus == "kanal-" + "-".join(["wasserpflanze"] * 3)  # 47 Zeichen; das vierte Wort ergaebe 61
    genau = "a" * 54  # "kanal-" + 54 = 60
    assert kurzname("kanal", genau) == "kanal-" + genau
    assert kurzname("kanal", genau + "b") == "kanal"


def test_kurzname_ohne_wort_bricht():
    with pytest.raises(ValueError, match="kein Kurzname"):
        kurzname("!!!", "???")
    with pytest.raises(ValueError, match="kein Kurzname"):
        kurzname("x" * 61, "titel")


# --- Dateiname ------------------------------------------------------------------------------------


def test_dateiname_erste_fassung_ohne_angabe_weitere_mit_vnn():
    stamm = "2019-meier-gartenteich"
    assert dateiname(stamm, "auswertung", "pdf") == "2019-meier-gartenteich-auswertung.pdf"
    assert dateiname(stamm, "impulse", "md", 2) == "2019-meier-gartenteich-impulse_v02.md"
    assert dateiname(stamm, "extrakt", "json", 99) == "2019-meier-gartenteich-extrakt_v99.json"
    assert dateiname(stamm, None, "pdf") == "2019-meier-gartenteich.pdf"


@pytest.mark.parametrize(
    ("ablagename", "form", "endung", "fassung", "grund"),
    [
        ("2019-meier-gartenteich", "notiz", "pdf", 1, "Form"),
        ("2019-meier-gartenteich", "auswertung", ".pdf", 1, "Endung"),
        ("2019-meier-gartenteich", "auswertung", "7z", 1, "Endung"),
        ("2019-meier-gartenteich", "auswertung", "pdf", 0, "Fassung"),
        ("2019-meier-gartenteich", "auswertung", "pdf", 100, "Fassung"),
        ("2019-meier-gartenteich", "auswertung", "pdf", True, "Fassung"),
        ("meier-gartenteich", "auswertung", "pdf", 1, "Notation"),
        ("2019-gartenteich", "auswertung", "pdf", 1, "Stamm"),
        ("2019-Meier-Teich", "auswertung", "pdf", 1, "Stamm"),
        ("2019-13-meier-teich", "auswertung", "pdf", 1, "unmoeglich"),
        ("2019-meier-das-original", None, "pdf", 1, "nicht eindeutig"),
    ],
)
def test_dateiname_prueft_jeden_teil(ablagename, form, endung, fassung, grund):
    with pytest.raises(ValueError, match=grund):
        dateiname(ablagename, form, endung, fassung)


def test_dateiname_mit_form_bleibt_eindeutig_auch_wenn_der_titel_auf_eine_form_endet():
    name = dateiname("2019-meier-das-original", "auswertung", "pdf")
    assert name == "2019-meier-das-original-auswertung.pdf"
    assert zerlege(name).stamm == "meier-das-original"


# --- fassungsart ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("dateiname", "art"),
    [
        ("2018-autor-titel-auswertung.pdf", "auswertung"),
        ("2018-autor-titel-auswertung_v02.md", "auswertung"),
        ("2018-autor-titel-impulse.pdf", "impulse"),
        ("2026-thema-dossier.pdf", "dossier"),
        ("2026-11-29-autor-teich-briefing.pdf", "briefing"),
        ("2026-11-29-autor-teich-recherche.md", "recherche"),
        ("2026-11-29-autor-teich-extrakt.json", "extrakt"),
        ("dossier-ueber-ein-thema.pdf", None),
        ("2018-autor-titel.epub", None),
        ("auswertung-eines-buchs.pdf", None),
        ("2018-autor-titel-original.md", None),
        ("2018-autor-titel-eintrag.pdf", None),
        ("2018-autor-titel-auswertung.pdf.bak", None),
    ],
)
def test_fassungsart_erkennt_die_dokumentarten_der_kette(dateiname, art):
    assert fassungsart(dateiname) == art


def test_fassungs_arten_sind_formen_ohne_original_und_eintrag():
    assert set(notation.FASSUNGS_ARTEN) == set(notation.FORMEN) - {"original", "eintrag"}


# --- zerlege --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "datum", "stamm", "form", "fassung", "endung"),
    [
        ("2019-meier-gartenteich-auswertung.pdf", "2019", "meier-gartenteich", "auswertung", 1, "pdf"),
        ("2019-03-meier-gartenteich-impulse_v02.md", "2019-03", "meier-gartenteich", "impulse", 2, "md"),
        ("2019-03-14-meier-teich-3.5-h-extrakt_v12.json", "2019-03-14", "meier-teich-3.5-h", "extrakt", 12, "json"),
        ("2020-moewenstein-groesse-mass-original.md", "2020", "moewenstein-groesse-mass", "original", 1, "md"),
        ("2026-11-29-autor-teich-eintrag.pdf", "2026-11-29", "autor-teich", "eintrag", 1, "pdf"),
        ("2018-autor-titel.epub", "2018", "autor-titel", None, 1, "epub"),
        ("2018-autor-titel_v03.pdf", "2018", "autor-titel", None, 3, "pdf"),
    ],
)
def test_zerlege_liest_die_teile_und_bildet_denselben_namen_zurueck(name, datum, stamm, form, fassung, endung):
    t = zerlege(name)
    assert (t.datum.kennung(), t.stamm, t.form, t.fassung, t.endung) == (datum, stamm, form, fassung, endung)
    assert t.ablagename == f"{datum}-{stamm}"
    assert t.name == name


@pytest.mark.parametrize(
    "name",
    [
        "autor-titel-auswertung.pdf",  # kein Datum
        "2018-titel-auswertung.pdf",  # nur ein Teil im Stamm
        "2018-autor-titel-auswertung",  # keine Endung
        "2018-autor-titel-auswertung_v01.pdf",  # die erste Fassung traegt keine Angabe
        "2018-autor-titel-auswertung_v00.pdf",
        "2018-autor-titel-auswertung_v1.pdf",
        "2018-Autor-Titel.pdf",  # kein Slug
        "2018-autor--titel.pdf",
        "2018-autor-titel.-x.pdf",  # Punkt ohne Ziffern
        "2018-autor-titel.tar.gz",
        "2018-02-30-autor-titel.pdf",  # den Tag gibt es nicht
        "2018-autor-titel.3gp",  # Endung beginnt mit Ziffer
        "2018-autor titel.pdf",
        "2018-autor-titel.pdf/x",
    ],
)
def test_zerlege_weist_ab_was_nicht_der_notation_folgt(name):
    with pytest.raises(ValueError):
        zerlege(name)


def test_zerlege_liest_einen_zweistelligen_teil_nach_dem_jahr_als_monat():
    t = zerlege("2019-12-autor-titel.pdf")
    assert (t.datum.kennung(), t.stamm) == ("2019-12", "autor-titel")


def test_jeder_gebildete_name_laesst_sich_zerlegen():
    for datum in ("2021", "2021-06", "2021-06-30"):
        stamm = ablage_name(datum, "Erika Beispiel", "Teiche, Tümpel & Weiher 2,5")
        for form in notation.FORMEN:
            for fassung in (1, 2, 99):
                name = dateiname(stamm, form, "pdf", fassung)
                t = zerlege(name)
                assert (t.ablagename, t.form, t.fassung) == (stamm, form, fassung)
