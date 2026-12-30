"""Permalink (Begrenzen und Einrasten) und Presets (Standardmuster aus dem Demo-Portfolio)."""

import math
from dataclasses import dataclass

import streamlit as st

import wmz_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    stufen: tuple = ()


SETTING_SPECS = {
    "gewicht_wahl": SettingSpec("gewicht", int, C.STANDARD_GEWICHT, C.GEWICHT_MIN, C.GEWICHT_MAX),
    "unterschied_wahl": SettingSpec("unterschied", float, C.STANDARD_UNTERSCHIED, C.UNTERSCHIEDE[0], C.UNTERSCHIEDE[-1], C.UNTERSCHIEDE),
}
PRESET_KEYS = {"gewicht": "gewicht_wahl", "unterschied": "unterschied_wahl"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def einrasten(value: float, spec: SettingSpec):
    """Auf die Reglergrenzen begrenzen und auf die nächste Stufe bzw. ganze Zahl setzen."""
    value = min(spec.hi, max(spec.lo, value))
    if spec.stufen:
        return min(spec.stufen, key=lambda s: abs(s - value))
    return int(round(value))


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = float(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            if math.isfinite(value):
                st.session_state[state_key] = einrasten(value, spec)
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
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
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
