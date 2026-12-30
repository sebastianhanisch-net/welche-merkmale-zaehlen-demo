"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen."""

import wmz_constants as C
import wmz_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_slider_steps():
    for preset in C.PRESETS.values():
        assert preset["unterschied"] in C.UNTERSCHIEDE and C.GEWICHT_MIN <= preset["gewicht"] <= C.GEWICHT_MAX


def test_default_preset_equals_the_default_settings():
    assert C.PRESETS[C.STANDARD_PRESET] == {"gewicht": C.STANDARD_GEWICHT, "unterschied": C.STANDARD_UNTERSCHIED}


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_slider_steps_are_exact_quarters():
    assert C.UNTERSCHIEDE == (0.0, 0.25, 0.5, 0.75, 1.0)
