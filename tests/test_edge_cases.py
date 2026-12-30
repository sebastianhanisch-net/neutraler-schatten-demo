"""Ränder: jede Wahl der Regler, erster und letzter Lauf, Adresszeile, Geburten in der ersten Generation, Fortschrittskennzahlen."""

import os
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import nsc_constants as C
import nsc_masse as M

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**params):
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in params.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


@pytest.mark.parametrize("mass", list(C.MASSE))
@pytest.mark.parametrize("stufe", list(M.STUFEN))
def test_jede_wahl_bei_erstem_und_letztem_lauf(mass, stufe):
    at = _app()
    for lauf in (1, C.LAEUFE):
        at.sidebar.radio(key="mass_radio").set_value(mass)
        at.sidebar.radio(key="stufe_radio").set_value(stufe)
        at.sidebar.slider(key="lauf_slider").set_value(lauf)
        at.run()
        assert not at.exception, [str(e) for e in at.exception]
        assert len(at.success) + len(at.error) + len(at.warning) + len(at.info) == 1


def test_adresszeile_wird_uebernommen():
    at = _app(mass="lang", schwelle="0.1", lauf="7")
    assert (at.sidebar.radio(key="mass_radio").value, at.sidebar.radio(key="stufe_radio").value, at.sidebar.slider(key="lauf_slider").value) == (
        "lang", "0,1%", 7)


def test_unsinn_in_der_adresszeile_ergibt_den_standard():
    at = _app(mass="nichts", schwelle="99", lauf="abc")
    assert (at.sidebar.radio(key="mass_radio").value, at.sidebar.radio(key="stufe_radio").value, at.sidebar.slider(key="lauf_slider").value) == (
        C.DEFAULT_MASS, C.DEFAULT_STUFE, C.DEFAULT_LAUF)


def test_anderer_lauf_waehlt_nie_denselben():
    at = _app()
    for _ in range(5):
        alt = at.sidebar.slider(key="lauf_slider").value
        next(b for b in at.sidebar.button if b.label.startswith("🎲")).click().run()
        assert at.sidebar.slider(key="lauf_slider").value != alt


def test_was_am_anfang_da_war_zaehlt_nicht_als_neu():
    v = M.verlauf_aus((np.array([1], dtype=np.uint64), np.array([4]), 0) for _ in range(6))
    assert M.gl3(v, 3, ab=0) == 0 and M.zaehlung(v, 3, ab=0) == 0
    assert M.gl6(v, 3, 1, ab=0) * 6 == 2                       # Alter 1 und 2 sind jünger als 3


def test_fortschritt_decke_und_zuwachs():
    f = M.fortschritt(np.array([1, 3, 2, 4, 4, 4]), bits=4, ab=5)
    assert f == {"bei200": 4, "ende": 4, "zuwachs": 0, "decke_ab": 3}
    g = M.fortschritt(np.array([0, 1, 1, 5]), ab=2)
    assert g == {"bei200": 5, "ende": 5, "zuwachs": 4, "decke_ab": None}
