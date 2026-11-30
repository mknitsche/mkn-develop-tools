"""Die Zitatgrenze ohne Modell. Die Texte sind erfunden."""

from __future__ import annotations

import pytest

from mkn_wissen.zitatgrenze import (
    WOERTER,
    Zitatgrenze,
    absaetze,
    auszug_steht_im_text,
    normal,
    vergleichswoerter,
)


def _woerter(anfang: int, anzahl: int) -> list[str]:
    return [f"wort{chr(97 + (i // 26) % 26)}{chr(97 + i % 26)}" for i in range(anfang, anfang + anzahl)]


#: Zwei Kapitel; Kapitel 1 hat zwei Absaetze, Kapitel 2 einen. Jedes Wort kommt im Buch genau einmal vor.
KAP1_A1 = " ".join(_woerter(0, 40))
KAP1_A2 = " ".join(_woerter(40, 40))
KAP2_A1 = " ".join(_woerter(80, 40))
KAPITEL = [f"{KAP1_A1}\n\n{KAP1_A2}", f"\n\n{KAP2_A1}\n\n  \n\n"]


@pytest.fixture
def grenze() -> Zitatgrenze:
    return Zitatgrenze(absaetze(KAPITEL))


def test_absaetze_zaehlen_kapitel_und_absatz_ab_eins_ohne_leere_bloecke():
    assert [f for f, _ in absaetze(KAPITEL)] == ["K1.1", "K1.2", "K2.1"]


def test_ein_lauf_von_30_woertern_trifft_und_nennt_die_fundstelle_seines_anfangs(grenze):
    lauf = " ".join(_woerter(45, WOERTER))
    assert grenze.treffer(f"Eigener Satz. {lauf} und weiter.") == ["K1.2"]


def test_29_woerter_treffen_nicht(grenze):
    assert grenze.treffer(" ".join(_woerter(45, WOERTER - 1))) == []


def test_ein_lauf_ueber_eine_absatzgrenze_zaehlt_mit_der_fundstelle_des_ersten_worts(grenze):
    assert grenze.treffer(" ".join(_woerter(30, WOERTER))) == ["K1.1"]
    assert grenze.treffer(" ".join(_woerter(39, WOERTER))) == ["K1.1"]  # nur das letzte Wort steht in K1.1


def test_treffer_stehen_in_reihenfolge_ohne_doppel(grenze):
    b = " ".join(_woerter(85, WOERTER))
    a = " ".join(_woerter(5, WOERTER))
    assert grenze.treffer(f"{b} … {a} … {b}") == ["K2.1", "K1.1"]


def test_marken_und_fussnoten_unterbrechen_keinen_lauf(grenze):
    w = _woerter(45, WOERTER)
    mit_marke = " ".join(w[:10]) + " [K1.2] " + " ".join(w[10:20]) + " (K3.4) " + " ".join(w[20:])
    assert grenze.treffer(mit_marke) == ["K1.2"]
    mit_fussnote = " ".join(w[:10]) + "12 [3] " + " ".join(w[10:])
    assert grenze.treffer(mit_fussnote) == ["K1.2"]


def test_schreibweise_und_satzzeichen_unterbrechen_keinen_lauf(grenze):
    w = _woerter(45, WOERTER)
    text = "„" + " ".join(x.upper() for x in w[:15]) + "“ \u2013 " + ",\n".join(w[15:])
    assert grenze.treffer(text) == ["K1.2"]


def test_die_grenze_ist_einstellbar():
    g = Zitatgrenze(absaetze(KAPITEL), woerter=5)
    assert g.treffer(" ".join(_woerter(81, 5))) == ["K2.1"]
    assert g.treffer(" ".join(_woerter(81, 4))) == []
    with pytest.raises(ValueError, match="woerter"):
        Zitatgrenze(absaetze(KAPITEL), woerter=0)


def test_ein_kurzes_original_hat_keinen_lauf():
    assert Zitatgrenze([("K1.1", "nur drei worte")]).treffer("nur drei worte") == []


def test_normal_vereinheitlicht_zeichen_trennung_und_leerraum():
    assert normal("„Ein\u2010\n  Satz“ \u2014 mit\u00adWeich\u200bheit \ufb01nal") == '"einsatz" - mitweichheit final'
    assert normal("  A\t\nB  ") == "a b"


def test_vergleichswoerter_ohne_fussnoten_aber_mit_zahlwoertern():
    assert vergleichswoerter("Studie12 zeigt [3] 40 Prozent") == ["studie", "zeigt", "40", "prozent"]


def test_auszug_steht_im_text_nur_wenn_er_woertlich_dort_steht():
    text = "Der Teich friert im Januar zu.\nDann ruhen die Fische."
    assert auszug_steht_im_text("teich friert im januar", text)
    assert auszug_steht_im_text("Januar   zu. Dann RUHEN", text)
    assert not auszug_steht_im_text("Teich friert im Februar", text)
    assert not auszug_steht_im_text("   ", text)
    assert not auszug_steht_im_text(None, text)
