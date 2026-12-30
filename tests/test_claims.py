"""Jede Zahl aus App und README: aus der Datendatei, und die Datei selbst stichprobenweise neu gerechnet (Schwellen und fünf Läufe)."""

import pytest

import nsc_constants as C
import nsc_erzeugen as E
import nsc_evaluation as ev
import nsc_masse as M
import nsc_welt as W

# (Treppe, Ziel, nur Treppe, nur Ziel, beide, keine): Läufe von 100, in denen die Welt über ihrem Schatten liegt
TABELLE = {
    ("lang", "5%"): (32, 0, 32, 0, 0, 68),
    ("lang", "1%"): (11, 73, 3, 65, 8, 24),
    ("lang", "0,1%"): (3, 100, 0, 97, 3, 0),
    ("jung", "5%"): (98, 0, 98, 0, 0, 2),
    ("jung", "1%"): (100, 100, 0, 0, 100, 0),
    ("jung", "0,1%"): (100, 100, 0, 0, 100, 0),
}
SCHWELLEN = {"treppe": {"5%": (16, 7), "1%": (30, 13), "0,1%": (53, 23)}, "ziel": {"5%": (16, 7), "1%": (31, 13), "0,1%": (53, 23)}}


def test_haupteinstellung_wie_im_text():
    p = W.HAUPT
    assert (p.n, p.u, p.s, p.bits, p.t, p.wechsel, W.TREPPE_BITS, M.AB, C.LAEUFE) == (200, 0.1, 0.1, 32, 2000, 20, 32, 1000, 100)


@pytest.mark.parametrize("schluessel", list(TABELLE))
def test_tabelle_aller_masse_und_schwellen(schluessel):
    z = ev.zaehlung(*schluessel)
    assert (z.treppe, z.ziel, z.nur_treppe, z.nur_ziel, z.beide, z.keine) == TABELLE[schluessel]


def test_ziel_liegt_bei_jung_haeufig_1_prozent_meist_weiter_ueber_seinem_schatten():
    assert ev.zaehlung("jung", "1%").ziel_hoeher == 98


# (Treppe, Ziel): Läufe von 100, in denen ein Schatten über einem zweiten Schatten liegt
OHNE_AUSLESE = {("lang", "5%"): (57, 48), ("lang", "1%"): (52, 37), ("lang", "0,1%"): (42, 50),
                ("jung", "5%"): (49, 50), ("jung", "1%"): (56, 42), ("jung", "0,1%"): (59, 52)}


def test_vergleich_ohne_auslese_wie_in_der_readme():
    assert {s: ev.ohne_auslese(*s) for s in OHNE_AUSLESE} == OHNE_AUSLESE


@pytest.mark.parametrize("welt", list(ev.WELTEN))
def test_vergleich_ohne_auslese_neu_gerechnet(welt):
    zweite = [E.leerlauf((welt, i, W.HAUPT, SCHWELLEN[welt])) for i in range(1, C.LAEUFE + 1)]
    paare = [{"welt": a, "schatten": r["schatten"]} for a, r in zip(zweite, ev.daten()["laeufe"][welt])]
    assert E.zaehle(paare) == ev.daten()["ohne_auslese"][welt]


def test_blosse_zaehlung():
    laeufe = ev.daten()["laeufe"]
    ueber = {w: [sum(r["welt"]["zahl"][j] > r["schatten"]["zahl"][j] for r in laeufe[w]) for j in range(3)] for w in ev.WELTEN}
    assert ueber == {"treppe": [14, 6, 3], "ziel": [0, 4, 100]}


def test_fortschritt_mediane():
    t, z = ev.fortschritt_mediane("treppe"), ev.fortschritt_mediane("ziel")
    wie = lambda x: (x["bei200"], x["ende"], x["zuwachs"], x["zuwachs_min"], x["zuwachs_max"])
    assert wie(t["welt"]) == (8, 74, 37, 30, 45)
    assert wie(t["schatten"]) == (2, 7, 3, 0, 7)
    assert wie(z["welt"]) == (30, 31, 0, 0, 0)
    assert wie(z["schatten"]) == (19, 21, 1, 0, 6)


def test_ziel_erreicht_in_jedem_lauf_32_vor_generation_1000():
    decken = [r["welt"]["decke_ab"] + 1 for r in ev.daten()["laeufe"]["ziel"]]
    assert (min(decken), max(decken)) == (145, 830)        # Generationen von 1 gezählt, wie auf der x-Achse


@pytest.mark.parametrize("welt", list(ev.WELTEN))
def test_schwellen_neu_gerechnet(welt):
    eich = [M.verlauf(welt + "_schatten", C.EICH_SEED + i) for i in range(C.LAEUFE)]
    neu = M.schwellen(eich)
    assert neu == SCHWELLEN[welt]
    assert {s: ev.schwelle(welt, s) for s in M.STUFEN} == SCHWELLEN[welt]


@pytest.mark.parametrize("welt", list(ev.WELTEN))
@pytest.mark.parametrize("lauf", [1, 2, 46, 77, 100])
def test_lauf_neu_gerechnet_wie_in_der_datei(welt, lauf):
    welt_neu, schatten_neu = E.paar((welt, lauf, W.HAUPT, SCHWELLEN[welt]))
    datei = ev.daten()["laeufe"][welt][lauf - 1]
    assert welt_neu == datei["welt"]
    assert schatten_neu == datei["schatten"]


@pytest.mark.parametrize("welt", list(ev.WELTEN))
def test_kurven_der_app_passen_zur_datei(welt):
    kurve = ev.fortschrittskurve(welt, C.DEFAULT_LAUF)
    datei = ev.daten()["laeufe"][welt][C.DEFAULT_LAUF - 1]
    assert (kurve.welt[-1], kurve.welt[199], kurve.schatten[-1]) == (datei["welt"]["ende"], datei["welt"]["bei200"], datei["schatten"]["ende"])
    assert len(kurve.welt) == len(kurve.schatten) == W.HAUPT.t


# Andere Einstellungen (README): je (Jung häufig 5 %, Jung häufig 1 %, Lange überleben 1 %)
GEGENPROBEN = {
    '100 Lebewesen': {'treppe': (84, 93, 22), 'ziel': (2, 100, 86)},
    '400 Lebewesen': {'treppe': (99, 100, 1), 'ziel': (0, 100, 96)},
    'Änderungsrate 0,02': {'treppe': (86, 100, 12), 'ziel': (16, 100, 13)},
    'Änderungsrate 0,5': {'treppe': (88, 90, 35), 'ziel': (98, 100, 100)},
    'Vorteil 0,05': {'treppe': (74, 87, 31), 'ziel': (4, 100, 72)},
    'Vorteil 0,3': {'treppe': (100, 100, 0), 'ziel': (0, 100, 1)},
    '8 Bit': {'ziel': (0, 100, 100)},
    '64 Bit': {'ziel': (0, 100, 18)},
    'Zielwechsel alle 5': {'ziel': (99, 100, 50)},
    'Zielwechsel alle 100': {'ziel': (0, 36, 68)},
}


def test_andere_einstellungen_wie_in_der_readme():
    stellen = (("gl6", 0), ("gl6", 1), ("gl3", 1))
    datei = ev.daten()["gegenproben"]
    assert set(datei) == set(GEGENPROBEN) == set(C.GEGENPROBEN)
    for name, welten in GEGENPROBEN.items():
        assert {w: tuple(datei[name][w][m][j] for m, j in stellen) for w in datei[name]} == welten, name
