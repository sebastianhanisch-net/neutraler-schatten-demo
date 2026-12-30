"""Presets: vollständig, gültig, und jedes zeigt das Bild, das sein Name verspricht."""

import pytest

import nsc_constants as C
import nsc_evaluation as ev
import nsc_masse as M
import nsc_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert preset["mass"] in C.MASSE and preset["stufe"] in M.STUFEN and 1 <= preset["lauf"] <= C.LAEUFE


def test_standard_preset_sind_die_standardeinstellungen():
    assert ev.Settings(**next(iter(C.PRESETS.values()))) == ev.Settings()


def test_setting_specs_decken_jeden_preset_schluessel():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


@pytest.mark.parametrize("name, art", [("Trennt die Welten (Voreinstellung)", "success"), ("Meldet beide", "warning"), ("Zeigt auf die falsche", "error")])
def test_preset_zeigt_das_versprochene_bild(name, art):
    assert ev.verdict_lauf(**C.PRESETS[name])[0] == art


def test_lauf_46_folgt_in_allen_sechs_faellen_der_mehrheit():
    for mass in C.MASSE:
        for stufe in M.STUFEN:
            z = ev.zaehlung(mass, stufe)
            anteile = {"treppe": z.nur_treppe, "ziel": z.nur_ziel, "beide": z.beide, "keine": z.keine}
            (t_w, t_s), (z_w, z_s) = (ev.werte(w, mass, stufe)[C.DEFAULT_LAUF - 1] for w in ev.WELTEN)
            assert ev.fall(t_w > t_s, z_w > z_s) == max(anteile, key=anteile.get), (mass, stufe)


@pytest.mark.parametrize("text, wert", [("5", "5%"), ("1", "1%"), ("0.1", "0,1%"), ("2", None), ("", None)])
def test_schwelle_aus_der_adresszeile(text, wert):
    assert P.aus_url(P.SETTING_SPECS["stufe_radio"], text) == wert


@pytest.mark.parametrize("text, wert", [("7", 7), ("0", 1), ("500", 100), ("x", None), ("3.5", None)])
def test_lauf_aus_der_adresszeile(text, wert):
    assert P.aus_url(P.SETTING_SPECS["lauf_slider"], text) == wert
