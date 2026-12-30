"""Permalink (nur gültige Werte), Presets und Knopf „Anderer Lauf“ (Standardmuster aus dem Demo-Portfolio)."""

import random
from dataclasses import dataclass

import streamlit as st

import nsc_constants as C
import nsc_masse as M


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    default: object
    url_werte: dict | None = None      # Wahl: {Wert im Regler: Text in der Adresszeile}
    lo: int | None = None              # Zahl: Grenzen
    hi: int | None = None


SETTING_SPECS = {
    "mass_radio": SettingSpec("mass", C.DEFAULT_MASS, url_werte={m: m for m in C.MASSE}),
    "stufe_radio": SettingSpec("schwelle", C.DEFAULT_STUFE, url_werte=dict(zip(M.STUFEN, ("5", "1", "0.1")))),
    "lauf_slider": SettingSpec("lauf", C.DEFAULT_LAUF, lo=1, hi=C.LAEUFE),
}
PRESET_KEYS = {"mass": "mass_radio", "stufe": "stufe_radio", "lauf": "lauf_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def aus_url(spec: SettingSpec, text: str):
    """Wert aus der Adresszeile; None, wenn er nicht gilt. Zahlen werden auf die Grenzen gesetzt."""
    if spec.url_werte is not None:
        return next((wert for wert, kurz in spec.url_werte.items() if kurz == text), None)
    try:
        zahl = int(text)
    except (ValueError, TypeError):
        return None
    return min(spec.hi, max(spec.lo, zahl))


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            wert = aus_url(spec, qp[spec.url_param])
            if wert is not None:
                st.session_state[state_key] = wert
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            spec = SETTING_SPECS[state_key]
            st.query_params[spec.url_param] = spec.url_werte[value] if spec.url_werte else str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")


def anderer_lauf():
    alt = st.session_state.get("lauf_slider", C.DEFAULT_LAUF)
    st.session_state["lauf_slider"] = random.choice([i for i in range(1, C.LAEUFE + 1) if i != alt])
