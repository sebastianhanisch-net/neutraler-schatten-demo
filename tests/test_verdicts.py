"""Urteile: alle 600 Kombinationen aus Lauf, Maß und Schwelle, jeder der vier Fälle, jede Zahl im Text."""

import pytest

import nsc_constants as C
import nsc_evaluation as ev
import nsc_masse as M

ALLE = [(m, s, lauf) for m in C.MASSE for s in M.STUFEN for lauf in range(1, C.LAEUFE + 1)]


def test_fall_wahrheitstafel():
    assert [ev.fall(True, False), ev.fall(False, True), ev.fall(True, True), ev.fall(False, False)] == ["treppe", "ziel", "beide", "keine"]


def test_alle_600_urteile_passen_zu_den_werten():
    gesehen = set()
    for mass, stufe, lauf in ALLE:
        t_w, t_s = ev.werte("treppe", mass, stufe)[lauf - 1]
        z_w, z_s = ev.werte("ziel", mass, stufe)[lauf - 1]
        art_soll = ev.fall(t_w > t_s, z_w > z_s)
        gesehen.add(art_soll)
        art, text = ev.verdict_lauf(mass, stufe, lauf)
        assert art == ev.FALL_ART[art_soll]
        assert text.startswith(ev.FALL_SATZ[art_soll])
        zahl = sum(ev.fall(a > b, c > d) == art_soll for (a, b), (c, d) in zip(ev.werte("treppe", mass, stufe), ev.werte("ziel", mass, stufe)))
        assert f"in {zahl} von 100 Läufen" in text
        assert ("sogar weiter über" in text) == (art_soll == "beide" and z_w - z_s > t_w - t_s)
    assert gesehen == {"treppe", "ziel", "beide", "keine"}


@pytest.mark.parametrize("x, text", [(0.0, "0"), (0.0004, "0,0004"), (0.012, "0,012"), (0.25, "0,25"), (1.5, "1,50"), (12.34, "12,3"), (-0.5, "−0,50")])
def test_zahl_text(x, text):
    assert ev.zahl_text(x) == text


def test_rohwert_hoeher_aber_abstand_kleiner_ergibt_keinen_zusatz():
    """Lauf 29, „jung schon häufig“, 1 %: Ziel hat den höheren Wert, die Treppe den größeren Abstand zu ihrem Schatten."""
    (t_w, t_s), (z_w, z_s) = (ev.werte(w, "jung", "1%")[28] for w in ev.WELTEN)
    assert z_w > t_w and z_w - z_s < t_w - t_s
    assert "sogar" not in ev.verdict_lauf("jung", "1%", 29)[1]


def test_verschiedene_werte_stehen_nie_gleich_da():
    for mass, stufe, lauf in ALLE:
        for welt in ev.WELTEN:
            w, s = ev.werte(welt, mass, stufe)[lauf - 1]
            a, b = ev.zahl_paar(w, s)
            assert (a == b) == (w == s), (mass, stufe, lauf, welt, a, b)


def test_zaehlung_ist_vollstaendig():
    for mass in C.MASSE:
        for stufe in M.STUFEN:
            z = ev.zaehlung(mass, stufe)
            assert z.nur_treppe + z.nur_ziel + z.beide + z.keine == 100
            assert z.treppe == z.nur_treppe + z.beide and z.ziel == z.nur_ziel + z.beide


def test_kennzahl_je_lauf():
    for lauf in range(1, 101):
        assert ev.kennzahl("treppe", lauf).startswith("+")
        assert ev.kennzahl("ziel", lauf).startswith("Alle 32 erreicht in Generation ")
