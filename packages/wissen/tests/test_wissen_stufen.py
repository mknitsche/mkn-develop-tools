"""Die Kette als Daten: jede Angabe verweist nur auf Angaben, die es gibt."""

from __future__ import annotations

import pytest

from mkn_wissen import notation, stufen

AUSWERTEN = ("kurz", "standard", "umfassend", "impuls")


def test_die_stufen_stehen_in_fester_reihenfolge_und_standard_ist_die_vorgabe():
    assert tuple(stufen.STUFEN) == (*AUSWERTEN, "extrakt")
    assert stufen.VORGABE == "standard"


def test_jede_stufe_hat_satz_ablauf_bekannte_pruefungen_und_eine_bekannte_form():
    for s in stufen.STUFEN.values():
        assert s.leistet.strip() and s.ablauf
        assert set(s.pruefungen) <= set(stufen.PRUEFUNGEN), s.name
        assert len(set(s.pruefungen)) == len(s.pruefungen), s.name
        assert s.form in notation.FORMEN
        assert s.form in notation.FASSUNGS_ARTEN


def test_jede_pruefung_wird_von_einer_stufe_gebraucht():
    gebraucht = {p for s in stufen.STUFEN.values() for p in s.pruefungen}
    assert gebraucht == set(stufen.PRUEFUNGEN)
    assert all(p.satz.strip() for p in stufen.PRUEFUNGEN.values())


def test_nur_die_sichtung_ist_ungeprueft_und_nur_der_extrakt_ohne_modell():
    for name in ("standard", "umfassend", "impuls"):
        assert {"treue", "quellen", "zitatgrenze", "vorderteil"} <= set(stufen.STUFEN[name].pruefungen)
    assert not {"treue", "quellen"} & set(stufen.STUFEN["kurz"].pruefungen)
    assert "links" in stufen.STUFEN["umfassend"].pruefungen
    assert "links" not in stufen.STUFEN["standard"].pruefungen
    assert [s.name for s in stufen.STUFEN.values() if not s.modell] == ["extrakt"]


def test_die_hoehere_fassung_fuehrt_und_der_extrakt_nie():
    assert sorted(stufen.RANG, key=stufen.RANG.get) == ["impuls", "kurz", "standard", "umfassend"]
    assert "extrakt" not in stufen.RANG
    assert set(stufen.RANG) <= set(stufen.STUFEN)


def test_eingangsarten_und_ihre_stufen():
    assert tuple(stufen.EINGANGSARTEN) == ("buch", "video", "pdf", "bild", "webseite", "aufnahme", "eigenes")
    assert stufen.stufen_fuer("buch") == (*AUSWERTEN, "extrakt")
    for name in ("video", "pdf", "bild", "webseite", "aufnahme"):
        assert stufen.stufen_fuer(name) == AUSWERTEN, name
    assert stufen.stufen_fuer("eigenes") == ()
    with pytest.raises(KeyError):
        stufen.stufen_fuer("fax")


def test_jede_eingangsart_verweist_auf_bekannte_fundstellen_stufen_und_klassen():
    for e in stufen.EINGANGSARTEN.values():
        assert e.fundstelle in (*stufen.FUNDSTELLEN, "keine"), e.name
        assert set(e.stufen) <= set(stufen.STUFEN), e.name
        assert set(e.klassen) <= set(stufen.KLASSEN), e.name
        assert all(getattr(e, f).strip() for f in ("erkannt", "kennung", "abschnitt", "original", "ablage"))
    assert stufen.EINGANGSARTEN["video"].fundstelle == "zeitmarke"
    assert stufen.EINGANGSARTEN["eigenes"].klassen == ("synthese", "eigenes")
    quellen = [e.name for e in stufen.EINGANGSARTEN.values() if e.klassen == ("quelle",)]
    assert quellen == ["buch", "video", "pdf", "bild", "webseite", "aufnahme"]


def test_schritte_klassen_und_kanten():
    assert [s.name for s in stufen.SCHRITTE] == [
        "eingang",
        "stufe",
        "lesen",
        "pruefen",
        "dokument",
        "ablage",
        "eintrag",
        "schutzstufe",
    ]
    assert tuple(stufen.KLASSEN) == ("quelle", "eigenes", "synthese", "steckbrief")
    assert {"quelle", "fassung", "urheber", "beruht_auf", "teil_von"} == set(stufen.KANTEN)


def test_die_tabellen_sind_nicht_aenderbar():
    with pytest.raises(TypeError):
        stufen.STUFEN["neu"] = stufen.STUFEN["kurz"]  # type: ignore[index]
    with pytest.raises(AttributeError):
        stufen.STUFEN["kurz"].form = "dossier"  # type: ignore[misc]
